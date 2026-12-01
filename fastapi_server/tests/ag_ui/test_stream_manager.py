# Copyright 2026 DataRobot, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import asyncio
from typing import Any, AsyncGenerator, Generator
from unittest.mock import MagicMock, patch
from uuid import UUID

import pytest
from ag_ui.core import BaseEvent, RunAgentInput, RunFinishedEvent, RunStartedEvent
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import InMemoryMetricReader

from app.ag_ui.base import AGUIAgent
from app.ag_ui.dragent import DRAgentAGUIAgent
from app.ag_ui.storage import AGUIAgentWithStorage
from app.ag_ui.stream_manager import AGUIStreamManager, create_storage_dr_agent
from app.config import Config
from app.telemetry import metrics as chat_metrics


class StubAgent(AGUIAgent):
    def __init__(self, name: str):
        self._events: list[BaseEvent] = []
        super().__init__(name)

    def set_events(self, *events: BaseEvent) -> None:
        self._events = list(events)

    async def run(self, input: RunAgentInput) -> AsyncGenerator[BaseEvent, None]:
        for e in self._events:
            yield e


@pytest.fixture(scope="function")
def stub_agent() -> StubAgent:
    return StubAgent("stub-agent")


@pytest.fixture()
def stream_manager(stub_agent: StubAgent) -> AGUIStreamManager[[]]:
    return AGUIStreamManager(lambda: stub_agent)


async def test_returns_output(
    stub_agent: StubAgent, stream_manager: AGUIStreamManager[[]]
) -> None:
    events = [
        RunStartedEvent(thread_id="abc", run_id="123"),
        RunFinishedEvent(thread_id="abc", run_id="123"),
    ]
    stub_agent.set_events(*events)

    actual = []
    async for event in await stream_manager.run(
        input=RunAgentInput(
            thread_id="abc",
            run_id="123",
            state=None,
            messages=[],
            tools=[],
            context=[],
            forwarded_props=None,
        )
    ):
        actual.append(event)

    assert actual == events


def test_create_storage_dr_agent_uses_nat_agent(config: Config) -> None:
    agent = create_storage_dr_agent(
        name="test",
        chat_repo=MagicMock(),
        message_repo=MagicMock(),
        config=config,
        user_id=UUID("00000000-0000-0000-0000-000000000001"),
        headers={},
    )
    assert isinstance(agent, AGUIAgentWithStorage)
    assert isinstance(agent._inner, DRAgentAGUIAgent)


def _run_input() -> RunAgentInput:
    return RunAgentInput(
        thread_id="abc",
        run_id="123",
        state=None,
        messages=[],
        tools=[],
        context=[],
        forwarded_props=None,
    )


def _clear_chat_metric_caches() -> None:
    chat_metrics._chat_requests_counter.cache_clear()
    chat_metrics._chat_active_counter.cache_clear()
    chat_metrics._chat_duration_histogram.cache_clear()


@pytest.fixture
def metric_reader() -> Generator[InMemoryMetricReader, None, None]:
    """Route the chat metrics through a real SDK reader so the exported values are observable."""
    reader = InMemoryMetricReader()
    provider = MeterProvider(metric_readers=[reader])
    _clear_chat_metric_caches()
    with patch.object(
        chat_metrics.otel, "get_meter", return_value=provider.get_meter("chat")
    ):
        yield reader
    _clear_chat_metric_caches()


def _exported(reader: InMemoryMetricReader, name: str) -> Any:
    data = reader.get_metrics_data()
    for resource_metrics in data.resource_metrics if data else []:
        for scope_metrics in resource_metrics.scope_metrics:
            for metric in scope_metrics.metrics:
                if metric.name == name:
                    return metric.data.data_points[0]
    return None


async def _drain(stream_manager: AGUIStreamManager[[]]) -> None:
    async for _ in await stream_manager.run(input=_run_input()):
        pass


async def test_a_run_is_counted_and_timed(
    stub_agent: StubAgent,
    stream_manager: AGUIStreamManager[[]],
    metric_reader: InMemoryMetricReader,
) -> None:
    stub_agent.set_events(
        RunStartedEvent(thread_id="abc", run_id="123"),
        RunFinishedEvent(thread_id="abc", run_id="123"),
    )

    await _drain(stream_manager)

    requests = _exported(metric_reader, "chat.requests")
    assert requests.value == 1
    assert dict(requests.attributes) == {"agent": "stub-agent"}
    assert _exported(metric_reader, "chat.response.duration").count == 1
    assert _exported(metric_reader, "chat.active").value == 0


async def test_a_run_in_flight_counts_as_active_until_it_ends(
    metric_reader: InMemoryMetricReader,
) -> None:
    release = asyncio.Event()

    class GatedAgent(AGUIAgent):
        async def run(self, input: RunAgentInput) -> AsyncGenerator[BaseEvent, None]:
            yield RunStartedEvent(thread_id="abc", run_id="123")
            await release.wait()
            yield RunFinishedEvent(thread_id="abc", run_id="123")

    stream = await AGUIStreamManager(lambda: GatedAgent("gated")).run(
        input=_run_input()
    )

    first = await anext(stream)
    assert isinstance(first, RunStartedEvent)
    assert _exported(metric_reader, "chat.active").value == 1

    release.set()
    async for _ in stream:
        pass
    assert _exported(metric_reader, "chat.active").value == 0


async def test_a_failing_run_still_records_its_duration_and_releases_the_active_count(
    metric_reader: InMemoryMetricReader,
) -> None:
    class FailingAgent(AGUIAgent):
        async def run(self, input: RunAgentInput) -> AsyncGenerator[BaseEvent, None]:
            yield RunStartedEvent(thread_id="abc", run_id="123")
            raise RuntimeError("agent crashed")

    manager: AGUIStreamManager[[]] = AGUIStreamManager(lambda: FailingAgent("failing"))

    await _drain(manager)

    assert _exported(metric_reader, "chat.requests").value == 1
    assert _exported(metric_reader, "chat.response.duration").count == 1
    assert _exported(metric_reader, "chat.active").value == 0
