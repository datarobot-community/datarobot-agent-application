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
import importlib
import logging
from typing import Generator
from unittest.mock import MagicMock

import pytest
from fastapi import FastAPI
from opentelemetry import trace
from opentelemetry.instrumentation.logging import LoggingInstrumentor
from opentelemetry.instrumentation.logging.handler import LoggingHandler
from opentelemetry.sdk.trace import TracerProvider

from app.telemetry.logging import RedactingFormatter
from app.telemetry.otel import otel

# `app.telemetry` re-exports the singleton under the name `otel`, which shadows the submodule.
otel_module = importlib.import_module("app.telemetry.otel")


@pytest.fixture
def isolated_otel(monkeypatch: pytest.MonkeyPatch) -> Generator[None, None, None]:
    """Reset the singleton's providers and keep the process-global OTel state untouched."""
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://127.0.0.1:1")
    monkeypatch.setattr(otel, "_meter_provider", None)
    monkeypatch.setattr(otel, "_tracer_provider", None)
    monkeypatch.setattr(otel_module.metrics, "set_meter_provider", MagicMock())
    monkeypatch.setattr(otel_module.trace, "set_tracer_provider", MagicMock())
    monkeypatch.setattr(otel_module.FastAPIInstrumentor, "instrument_app", MagicMock())
    yield
    if otel._meter_provider is not None:
        otel._meter_provider.shutdown()


def test_instrumenting_the_app_configures_the_meter_provider(
    isolated_otel: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The HTTP metrics of the FastAPI instrumentation go nowhere without a meter provider."""
    monkeypatch.setattr(otel, "telemetry_enabled", True)

    otel.instrument_fastapi_app(FastAPI())

    assert otel._meter_provider is not None
    otel_module.metrics.set_meter_provider.assert_called_once_with(otel._meter_provider)


def test_instrumenting_the_app_leaves_the_meter_provider_unset_when_telemetry_is_disabled(
    isolated_otel: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(otel, "telemetry_enabled", False)

    otel.instrument_fastapi_app(FastAPI())

    assert otel._meter_provider is None
    otel_module.metrics.set_meter_provider.assert_not_called()


@pytest.fixture
def isolated_otel_logging(
    isolated_otel: None, monkeypatch: pytest.MonkeyPatch
) -> Generator[None, None, None]:
    """Run configure_logging() against a fresh provider, then restore the root logger."""
    monkeypatch.setattr(otel, "_logger_provider", None)
    monkeypatch.setattr(otel_module, "set_logger_provider", MagicMock())
    root = logging.getLogger()
    handlers = root.handlers[:]
    instrumentor = LoggingInstrumentor()  # type: ignore[no-untyped-call]
    was_instrumented = instrumentor.is_instrumented_by_opentelemetry
    if was_instrumented:
        instrumentor.uninstrument()
    yield
    instrumentor.uninstrument()
    if was_instrumented:
        instrumentor.instrument(
            enable_log_auto_instrumentation=False, inject_trace_context=True
        )
    for handler in root.handlers[:]:
        if handler not in handlers:
            root.removeHandler(handler)
    if otel._logger_provider is not None:
        otel._logger_provider.shutdown()


def _otlp_handlers() -> list[logging.Handler]:
    return [h for h in logging.getLogger().handlers if isinstance(h, LoggingHandler)]


def test_configure_logging_attaches_one_otlp_handler_to_the_root_logger(
    isolated_otel_logging: None,
) -> None:
    """From instrumentation 0.67, LoggingInstrumentor adds its own root handler by default,
    which would export every record twice next to ours."""
    before = len(_otlp_handlers())

    otel.configure_logging()

    added = _otlp_handlers()[before:]
    assert len(added) == 1
    assert added[0].level == logging.INFO
    assert isinstance(added[0].formatter, RedactingFormatter)


def test_configure_logging_injects_the_trace_context_into_log_records(
    isolated_otel_logging: None,
) -> None:
    """From instrumentation 0.67, trace-context injection is opt-in."""
    otel.configure_logging()
    tracer = TracerProvider().get_tracer(__name__)

    with tracer.start_as_current_span("test") as span:
        record = logging.getLogger("test.logger").makeRecord(
            "test.logger", logging.INFO, __file__, 1, "hello", (), None
        )

    assert getattr(record, "otelTraceID", None) == trace.format_trace_id(
        span.get_span_context().trace_id
    )
