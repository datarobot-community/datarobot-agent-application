# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## Unreleased Changes

## 11.12.12
- Added a `cve-sync` workflow that keeps `core`, `fastapi_server` and `infra` on the CVE floors from `datarobot-oss/cve-sync`, and applied the current floors. `core` no longer caps `fsspec` below 2025.6
- Fixed 39 of 44 `npm audit` findings in `frontend_web`, all 4 critical among them, by updating `vite`, `concurrently`, `react-router-dom`, `axios`, `streamdown`, `katex`, `zod`, `i18next` and `i18next-cli`, and removing the unused `i18next-parser`. The 5 left come from `@ag-ui/client` 0.0.47, which pins `zod` 3
- Switched Dependabot from `pip`, which never found a manifest, to weekly grouped `npm` updates for `frontend_web`
- *Breaking changes*: `core` now requires Python 3.11 or later
- Updated `pandas` to 3.1.2 in `core`, `fastapi_server` and `infra`
- Updated `agent` component from 11.11.134 to 11.11.136:
  - Updated `pandas` from 2.3.3 to 3.1.2 with an override, because `nvidia-nat-core` pins `pandas~=2.2`
  - Updated `datarobot-genai` from 0.34.3 to 0.34.5 and `datarobot-moderations` from 11.5.0 to 11.5.8, the first release that works on `pandas` 3
- Removed `google-cloud-aiplatform` and 14 packages only it needed from `infra`; `google-auth` is now a direct dependency
- Removed dependencies nothing imports: 20 packages from `core`, 44 from `fastapi_server` and 25 from `infra`
  - `core`: dropped `openai` and the `auth-authlib` and `core` extras of `datarobot`
  - `fastapi_server`: replaced `fastapi[standard]` with `fastapi`, `jinja2` and `uvicorn[standard]`, dropped `aiohttp` and `ipdb`, and moved `ruff` to the `dev` extra. The `fastapi` CLI, `python-multipart` and `email-validator` are no longer installed
  - `infra`: dropped `ipdb`, `rpdb`, `jinja2` and the Jupyter packages (`ipykernel`, `nbclient`)
- Updated `datarobot-mlops` from 11.1.28 to 11.15.4, `langsmith` to 0.17.0 and `langgraph-sdk` to 0.4.17 in `agent`, so `orjson`, which has unpatched critical vulnerabilities, is replaced by its maintained fork `meteorjson`
- Removed the unused `pdf2image`, `pillow`, `pymupdf`, `python-docx` and `python-pptx` dependencies from `core`, matching `af-component-base`. `pymupdf` is AGPL-3.0 (or a commercial license), and its 2.x releases also pull in `pymupdf-layout` and `pymupdf4llm`, which declare no license
- Updated `agent` component from 11.11.129 to 11.11.131:
  - Stored `EXTERNAL_MCP_HEADERS` as a DataRobot `ApiTokenCredential` and passed it as a `credential` runtime parameter instead of a plaintext string, and stopped logging its value during deployment
  - Fixed OpenTelemetry tracing setup in `agent/run_agent.py` to keep preset `OTEL_EXPORTER_OTLP_ENDPOINT` or `OTEL_EXPORTER_OTLP_HEADERS` while still adding DataRobot authentication headers and `X-DataRobot-Entity-Id` when missing
- Updated `fastapi_server` component:
  - Updated OpenTelemetry to `opentelemetry-sdk` 1.46 and instrumentation 0.67, and moved the backend's log export off the deprecated `opentelemetry.sdk._logs` handler

## 11.12.11
- Added `chat.requests`, `chat.active` and `chat.response.duration` metrics, and started exporting FastAPI HTTP metrics
- Raised the minimum DataRobot XP plugin (`xp`) to 2.4.0
- Updated `cryptography` to 50.0.2 in `core` and `fastapi_server`, and `grpcio` to 1.85.1 in `infra`, so they build against OpenSSL 4 on FIPS environments
- Updated `agent` component from 11.11.118 to 11.11.129:
  - Updated `datarobot-genai` from 0.31.2 to 0.34.3
    - *Breaking changes*: Removed the deprecated `/.well-known/agent.json` and `/agent/authenticatedExtendedCard` routes; use `/.well-known/agent-card.json` and the JSON-RPC method `agent/getAuthenticatedExtendedCard`
    - *Breaking changes*: Moved to `mem0ai` 2.x; agent memory on the DataRobot memory service requires DataRobot 11.10 or later
    - *Breaking changes*: Moved A2A to `a2a-sdk` 1.x; custom code using `a2a-sdk` 0.3 types needs updating. Agents still answer v0.3 callers and can now call v1.0 agents
    - Fixed Okta MCP tool calls hanging after about an hour; sessions now use the caller's latest token and reconnect after an MCP server restart
    - Fixed agent card lookups with the caller's token failing when DataRobot rejects the agent's API key
    - Fixed CrewAI overlapping requests failing with HTTP 422 "Executor is already running"; runs are now queued per event loop
    - Fixed CrewAI spans reporting cumulative token usage
    - Fixed moderation not reporting guard counters, scores and violation counts for non-streaming requests and blocked prompts
    - Changed the `nat eval` task adherence result to the score alone, with the reason in `reasoning`
  - Updated `datarobot-moderations` from 11.4.2 to 11.5.0:
    - With `timeout_action: block`, a guard now also blocks when it is unavailable (network error, error response or other failure), not only on timeout
    - A `model` guard whose deployment the token can't read is scored by deployment ID instead of failing
    - Moderation events and custom metrics now always use `DATAROBOT_API_TOKEN`, never the caller's token
    - Added `workload_id` to `model` guards for a guard model served as a DataRobot workload
  - Added `MCP_SERVER_URL` for [MCP servers that require Okta XAA](docs/agent/mcp.md#mcp-servers-that-require-okta-xaa); when `workflow.yaml` uses it, the deployed agent no longer sends its DataRobot API token to that server
  - Locked grpcio 1.85.1 so the agent installs on FIPS execution environments
  - Raised the minimum Python version to 3.11.5
  - Excluded `aioboto3` to allow CVE-patched `litellm`
  - Updated CVE dependencies: authlib, joserfc, langgraph, litellm, mistune, nltk, pyasn1, soupsieve, tornado

## 11.12.10
- Stopped storing the visitor's DataRobot API key in the FastAPI session cookie. The cookie is signed but not encrypted, so the key could be read by decoding the cookie. The session now keeps an HMAC of the key to detect a changed key. Existing sessions are rebuilt once on the next request, and visitors do not need to sign in again. Copies of cookies issued by earlier versions still contain the key, so if you think cookies from your application were exposed (for example in shared HAR files or logs), ask the affected users to rotate their DataRobot API keys.
- The FastAPI server now forwards `TEST_USER_API_KEY` to the agent as `X-DATAROBOT-API-KEY` during local development when the request has no visitor API key, because the agent can no longer read the key from the authorization context.
- Updated `llm` component from 11.11.24 to 11.11.25:
  - Moved the LLM custom model execution environment from `[GenAI] Python 3.12 with Moderations` to `[GenAI] Python 3.14 with Moderations` for the blueprint and registered model LLM options. On existing stacks, the next deploy rebuilds the LLM custom model on the new environment.
  - Updated CVE dependencies: hpack, oauthlib, uv, mcp, tinytag, banks, fsspec, h2, langgraph-sdk, litellm, multidict, pypdf, pytest
- Updated `agent` component from 11.11.115 to 11.11.118:
  - Updated `datarobot-genai` to 0.31.x and loosened its pin to `>=0.31.2,<0.32.0`, so CVE fixes can be picked up without a template update. Moderation guards can now authenticate with the request's access token.
  - Added the DISABLE_MODERATION and MODERATION_ALLOW_EXTERNAL_ACCESS_TOKENS runtime parameters, set from .env (false when unset). DISABLE_MODERATION was documented before but had no effect from .env; it now turns every guard off locally and on deployments. If your .env already sets DISABLE_MODERATION=true, guards are disabled after you upgrade and redeploy. MODERATION_ALLOW_EXTERNAL_ACCESS_TOKENS lets guards authenticate with the caller’s access token.
  - Agent runs now automatically record every LLM call's request and response as an OpenTelemetry trace (via `tensile`), with no agent code changes required. Set `TENSILE_OTEL_DISABLED=1` to turn this off.
  - Updated CVE dependencies: pypdf, virtualenv

## 11.12.9
- *Breaking changes*: Removed the bundled MCP server (`mcp_server/`) from the template. The agent still uses MCP tools, but now loads them from the DataRobot Global MCP (for the built-in DataRobot tools) or from a standalone MCP server that you set in `.env` with `MCP_DEPLOYMENT_ID`, `MCP_WORKLOAD_ID` or `EXTERNAL_MCP_URL`. See [Connect your agent to MCP tools](docs/mcp-server.md).
  - Pulling this version deletes `mcp_server/` from existing apps, and the agent loses the old server's tools until you point it at a new MCP server.
  - For an app that is already deployed, `dr run deploy` stops and lists the old MCP server resources it would delete, until you confirm with `MCP_MIGRATION_CONFIRMED=1` (in `.env` or in your CI environment). See [Move your MCP server out of the Agentic Starter](docs/mcp-migration.md).
  - Removed the MCP server questions from `dr start` and `dr dotenv setup`, its settings from `.env.template`, and the `mcp_server` tasks. `dr run dev` no longer starts an MCP server, and port 9000 is no longer used.
- Raised the minimum DataRobot Pulumi provider (`pulumi-datarobot`) to 0.13.0. Run `task infra:install` in existing apps.
- Updated `agent` component from 11.11.107 to 11.11.115:
  - Added `MCP_WORKLOAD_ID` to connect a deployed agent to an MCP server on the Workload API. When no MCP server is set, the deploy now says that the agent runs without MCP tools. See [MCP tools](docs/agent/mcp.md).
  - Added workload tags: when you deploy the agent on the Workload API runtime (experimental), you can tag the workload in `infra/infra/<agent_app_name>_infra/workload.py`. See [Tagging the workload](docs/agent/deployment-runtimes.md#tagging-the-workload).
  - Updated dependencies with security fixes: aiohttp, certifi, gitpython, hpack, mako, mcp, oauthlib, pillow, sentence-transformers, tinytag, uv.
- Updated `react-frontend` component from 95792e1 to dc87270:
  - Declared the supported Node.js versions (20.19+, 22.12+, 24) and pinned `.nvmrc` to Node 22.

## 11.12.8
- Fixed the chat showing no response when an agent took more than 15 seconds to send its first event; keep-alive activity is now sent only while a run is in progress, and no longer after a run has finished or failed
- Fixed chat failures that appeared with a blank message; an error that carries no text now shows the error type instead
- Fixed the chat waiting on an agent endpoint it cannot reach; it now reports the failure after 30 seconds instead of holding the connection open
- Updated `agent` component from 11.11.105 to 11.11.107:
  - Updated CVE dependencies: banks, hydra-core
- Updated `mcp_server` component from 0.0.70 to 0.0.72:
  - Defaulted the MCP server to the Python 3 MCP environment

## 11.12.7
- Updated `agent` component from 11.11.103 to 11.11.105:
  - Updated CVE dependencies: fsspec, langgraph-sdk, multidict, pymongo, virtualenv, werkzeug
  - Set application traces `ALWAYS_ON`

## 11.12.6
- Updated `agent` component from 11.11.93 to 11.11.103:
  - Moved the default execution environment to `[DataRobot] Python 3 GenAI Agents` (Python 3.13, no pre-installed agent framework; the agent installs its own `uv.lock` at start). `[DataRobot] Python 3.11 GenAI Agents` still resolves when set explicitly.
  - Added a fallback to `[DataRobot] Python 3.11 GenAI Agents` when the DataRobot installation does not have the Python 3 environment yet; the version pin is ignored on fallback
  - Updated `datarobot-genai` from 0.29.53 to 0.29.54
  - Updated CVE dependency: langchain-nvidia-ai-endpoints
  - Updated CVE dependency: tornado
  - Updated CVE dependency: pyjwt, urllib3
  - Updated CVE dependency: jupyterlab, litellm, notebook, pypdf
  - Updated CVE dependency: openai, pytest, requests
- Updated `mcp_server` component from 0.0.69 to 0.0.70
  - Made enclave entitlement test fixture mypy-clean and type-check infra in CI

## 11.12.5
- Updated `agent` component from 11.11.85 to 11.11.93:
  - Updated `datarobot-genai` from 0.29.45 to 0.29.53
    - Fixed agents seeing only unscoped tools on user MCP servers; MCP servers now publish their XAA scopes
    - Fixed agent card background refresh never starting with a shared card cache; it now runs every soft TTL / 2 (min 60s)
    - Updated `nemoguardrails` from 0.21.0 to 0.24.1
  - Enabled use case / enclaves placement support (`WORKLOAD_ENCLAVE_SELECTION_POLICY`); deploy fails if the entitlement check errors
  - Added `AGENT_CARD_REGISTRY_SOFT_CACHE_TTL` to refresh agent cards sooner without shortening the stale-card fallback
  - Updated CVE dependency: anyio
  - Excluded pip (vendored msgpack/setuptools)
- Updated `mcp_server` component from 0.0.66 to 0.0.69
  - Added OAuth resource server authentication documentation
  - Documented the MCP Workload API deployment mode (opt-in preview)
  - Fixed workload use case linking bug
- Updated `base` component from e80aaa2 to dcc1ce0: `dr` now requires `pulumi-datarobot` plugin 0.12.3 or later
- Updated `llm` component from 11.11.17 to 11.11.19:
  - *Breaking changes*: `USE_DATAROBOT_LLM_GATEWAY` and `NIM_DEPLOYMENT_ID` are no longer exported. LLM options now export `<LLM>_USE_DATAROBOT_LLM_GATEWAY` and/or `<LLM>_NIM_DEPLOYMENT_ID` (`LLM_…` for the default app name). Consumers need datarobot-genai 0.28.0 or later. Older versions read the old names, find nothing, and route through the LLM Gateway without raising an error.

## 11.12.4
- Updated `agent` component from 11.11.76 to 11.11.85:
  - Updated `datarobot-genai` from 0.29.40 to 0.29.45
    - Use ORM from `datarobot>=3.19.0` for memory service KV store for L2 agent card cache
    - Updated crewai to resolve CVE
    - Added support for a custom mount path (`a2a.mount_path`) for the agent-to-agent (A2A) server
    - User-mcp static discovery routes no longer gated on `ENABLE_MCP_TOOLS_GALLERY_SUPPORT`
    - Behaviour-affecting: the caller's IdP access token for agent-to-agent (A2A) calls is now read only from `x-datarobot-external-access-token`, not `authorization`
    - Fixed dragent crash-looping under `use_gunicorn: true` on Python 3.12+ (gunicorn's worker was silently landing on uvloop, incompatible with `nest_asyncio2`)
  - Removed Pulumi provisioning of the MemorySpace behind the remote [A2A](docs/agent/agent2agent.md) agent-card cache, and the now-unused `AGENT_CARD_REGISTRY_MEMORY_SPACE_ID` runtime parameter
  - Bumped lib dependency
  - Updated CVE dependencies: gitpython, jupyter-server, pydantic-settings, soupsieve
  - Stopped asking about low-code agent type during configuration
- Updated `llm` component from 11.11.11 to 11.11.17:
  - Restricted the E2E harness `mcp` dependency to versions `>=1.28.1,<2` to exclude known CVEs
  - Enabled full automation for CVE-sync PRs
  - Updated GitHub Actions dependencies
  - Added CVE sync, dependabot, and automerge automation
  - Updated CVE dependencies: pydantic-settings, soupsieve
- Updated `base` component from 403c3b3 to e80aaa2:
  - Bumped pulumi library dependency

## 11.12.3
- Management of dependencies:
  - Declared the `dev` plugin (`drdev`) in `versions.yaml`; `task install` no longer installs `datarobot[core]` itself
  - Updated `dr-cli` to 0.5.1 to ensure deterministic dependencies installation
  - Added `copier` and `pulumi-datarobot` as template dependencies to `versions.yaml`
  - Added dependencies installation command to `task install` to ensure all of the necessary dependencies are in place before running the template
  - Reworked dependency management in devcontainer: use `versions.yaml` and `dr` to unify with bare-metal experience
  - Updated default pulumi-datarobot plugin version in taskfile
  - Bumped up pulumi version
- Updated `llm` component from 11.11.7 to 11.11.10:
  - Added a "DataRobot NIM Deployed LLM" setup flow (`NIM_DEPLOYMENT_ID`, model name) and its `infra/configurations/llm/nim_deployed_llm.py` config, selectable via `INFRA_ENABLE_LLM=nim_deployed_llm.py`
  - Added a "LLM from a Registered Model" setup flow (`TEXTGEN_REGISTERED_MODEL_ID`, timeout)
  - Added OpenAI-compatible external provider support (Nebius, Groq, xAI, DeepSeek, self-hosted vLLM, ...)
  - Changed external/Bedrock/Anthropic/Cohere API key and token CLI prompts to `secret_string`
  - Moved LLM smoke tests, gateway catalog validation, `ensure_datarobot_prefix`, and credential runtime-parameter handling out of `infra/infra/libllm.py` and into `datarobot-pulumi-utils`
  - Removed the now-unused local `infra/infra/libllm.py`
- Updated af-component-react, fixed vulnerabilities
- Updated `agent` component from 11.11.67 to 11.11.76:
  - Removed Pulumi provisioning of the MemorySpace behind the remote [A2A](docs/agent/agent2agent.md) agent-card cache, and the now-unused `AGENT_CARD_REGISTRY_MEMORY_SPACE_ID` runtime parameter
  - Bumped `datarobot-genai` from 0.29.31 to 0.29.40 to resolve crewai CVEs
  - Added support for a custom mount path (`a2a.mount_path`) for the agent-to-agent (A2A) server
- Updated `mcp_server` component from 0.0.60 to 0.0.65:
  - Support datarobot-workload deployment type
  - CI improvements for uv.lock staleness regeneration
  - Refactored user runtime parameters and fixed workload environment propagation
  - Updated drmcp dependency and added uv lock generator pipeline
  - Replaced MCP_DEPLOYMENT_TYPE with user driven boolean flag

## 11.12.2
- Added `DATAROBOT_PUBLIC_API_ENDPOINT` as a runtime parameter for the application when application memory is enabled (required on-prem, where `DATAROBOT_ENDPOINT` is internal nginx).
- Updated `mcp_server` component from 0.0.59 to 0.0.60:
  - Added the opt-in `MCP_ENABLE_OAUTH_CLAIM_VALIDATION` runtime parameter/env wiring for OAuth JWT audience claim validation.
  - Updated the `datarobot-genai[drmcp]` dependency to the `>=0.29.30,<0.30.0` range and refreshed `uv.lock` to `0.29.31`.
- Enabled dependency installation commands on Windows
- Updated `agent` component from 11.11.63 to 11.11.67:
  - Stopped the generated image artifact's `.drignore` autogeneration from overriding `agent/.drignore`, since the app root already ships its own reviewed copy
  - Bumped `datarobot-genai` from 0.29.15 to 0.29.31:
    - Added support for mounting A2A under a configurable path, with a path-agnostic well-known discovery fallback
    - Validated A2A mount paths and fail fast on startup route collisions
    - Fixed `HEAD` requests returning 405 on health and agent-card routes
    - Fixed unauthenticated agent-card requests leaking which agents exist
    - Routed agent memory-space traffic through the enclave gateway when configured
    - Fixed the A2A agent card URL to honor the API gateway route
    - Fixed the model-monitoring response header not being set behind a root path
    - Added agent name and session id to agent tracing spans
  - Raised constraint-dependencies: `banks>=2.4.5`, `mistune>=3.3.3`, `langchain-core>=1.3.3`, `mako>=1.3.12`, `ujson>=5.13.0`, `datasets>=5.0.1`, `gitpython>=3.1.59`

## 11.12.0
- Updated README.md prerequisites documentation:
  - Added a cross-platform "C++ build tools" row to the prerequisite tools table (Xcode Command Line Tools for macOS, `build-essential` for Linux, Visual Studio Build Tools for Windows), and added the corresponding install commands to the macOS and Linux tabs for parity with the existing Windows-only guidance
  - Removed the duplicate C++ build tools callout that repeated the Windows tab's instructions
  - Retitled two collapsible section summaries to avoid "Click here" phrasing
  - Tightened wording in a few places shared with docs.datarobot.com's Get started guide (Windows prerequisites options, the Use Case ID wizard step, and the individual-services note) for consistency across both
- Removed ag-ui emitting events in fastapi
- Application start script adopted changes necessary for custom environments
- Updated `fastapi_server` component:
  - Dropped support for Python 3.10
  - Output logs in JSON format by default (integration with `dr xp`)
  - Added internal telemetry implementation
  - Allowed setting up custom execution environment with `DATAROBOT_DEFAULT_APPLICATION_EXECUTION_ENVIRONMENT`
- Updated `agent` component from 11.11.45 to 11.11.63:
  - Split the monolithic `infra/infra/agent.py` template into an entry router plus an `agent_infra` package (`base.py`, `deployment.py`, `workload.py`)
  - Included `start_server.sh` and `run_agent.py` files necessary to run agent in Agentic Playground, Custom Model Deployment, and Workload API
  - Added an experimental Workload API runtime for agent deployments, behind the `ENABLE_AGENT_ON_WORKLOAD_API` toggle
  - Added [Deployment runtimes](docs/agent/deployment-runtimes.md) covering runtime choice, Workload API configuration, and switching later
  - Added `agent/.drignore` controlling which agent files are uploaded to DataRobot when the Workload API builds the image from source
  - Added forwarding of `OTEL_EXPORTER_OTLP_ENDPOINT` into Workload API containers when set in `.env`, required for moderation guard telemetry
  - Raised the `nltk` constraint to `>=3.10.3` (CVE update)
  - Updated `datarobot-genai` from 0.28.3 to 0.29.15
    - Added support of emitting agent name in langgraph, llamaIndex, dragent telemetry
    - Fixed dragent's legacy tool-name attribute
    - Used external public API url for memory space
    - Added support for agent card registry lookups for workloads
    - Remote agent card cache using memory space
    - Fixed: A2A maintain separate agent_card copies when sharing auth_provider
    - Added audience validation middleware for agent
    - Fixed stale keep-alive connections failing memory space cache reads
- Updated `mcp_server` component from 0.0.50 to 0.0.59:
  - Added `start_server.sh` file necessary to run MCP in Custom Model Deployment and Workload API
  - Added support for Workload API deployments
  - Added OAuth config fixes
- Updated `base` component:
  - Bumped `pulumi-datarobot` to `>=0.11.1` and `pulumi` to `>=3.252.0` in `infra` to support Workload API deployments
  - Bumped `datarobot-pulumi-utils` to `>=0.1.8` with the `llm` extra

## 11.11.6
- Fixed the `fastapi_server` AG-UI stream emitting a `RunFinishedEvent` after a `RunErrorEvent` forwarded from the DRAgent server, which violated the AG-UI single-terminal-event invariant and made the frontend AG-UI client reject the trailing event and mask the underlying agent error

## 11.11.5
- Updated `mcp_server` `datarobot-genai[drmcp]` from 0.26.x to 0.27.13
- Added the `accessibility` skill under `.agents/skills/` for WCAG 2.2 AA review and authoring of React UI
- Updated `agent` component from 11.11.37 to 11.11.43:
  - Pinned the latest execution environment image
  - Improved configuration flow for the LLM used with the DataRobot memory service
  - Bumped `datarobot-genai` from 0.26.24 to 0.27.10:
    - Unified LiteLLM logs with dragent logs
    - Added an optional `target` field on `DataRobotModerationConfig`
    - Agent card always includes `securitySchemes`
    - Unauthenticated agent card access is opt in
    - Fixed multi-node LangGraph agents concatenating every node's output into one response instead of returning only the final message
- Error handling & validation improvements for username
- Implemented support for using the application starter template in Windows
- Bumped `uv` version to 0.10.3

## 11.11.4
- Updated `agent` component from 11.11.22 to 11.11.37:
  - Dropped {chat_history} parameter from langgraph prompt for structured history
  - Updated datarobot-genai version with new moderations and ragas removal
  - Documented chat history
  - Removed DRUM references
  - Fixed .env files
  - Added back the `datarobot-app-framework-agent-local-evaluation` skill and its evaluation docs
  - Fixed `task lint` on Windows
  - Introduced `cve-sync` integration to keep packages up to date with CVE fixes
  - Required `uv >= 0.10.0`
  - Bumped `datarobot-genai` from 0.26.12 to 0.26.24
    - Made unhandled streaming errors terminal AG-UI `RUN_ERROR` events
    - Fixed CrewAI agents when calling Azure provided LLMs
    - Fixed chat span nesting for deployed agent tracing
    - Fixed intermittent AG-UI event ordering bug when using `datarobot-moderation-middleware`
    - Redacted agent card when accessed without authentication
    - Integrated `cve-sync` to keep packages up to date with CVE fixes
- Do not install `drdev` if its present
- If `APPLICATION_TEMPLATE_GIT_BASE_URL` is set, rewrite repositories urls in `.datarobot/answers` during `task start` to use GitHub mirrors in restricted environments
- Added `agent:eval` task to run NAT batch evaluation via `nat eval`
- Fixed `frontend_web` ESLint config, which scoped every rule to a `client/` directory that does not exist and so linted no source files, and added `eslint-plugin-jsx-a11y` accessibility linting

## 11.11.3
- Bumped DR CLI version to 0.2.77
- Added `xp` plugin for DR CLI
- Updated README with instructions for `dr xp` local tracing

## 11.11.2
- Updated `agent` component from 11.11.17 to 11.11.22:
  - Updated `datarobot-genai` from 0.24.0 to 0.26.2:
    - Deprecated subpackage `datarobot-genai.nat`: it is merged with `datarobot-genai.dragent` now.
    - Fixed issue with NAT having no active tool call event
  - Add parmeter `AGENT_GUNICORN_WORKER_TIMEOUT` to control timeout in deployments
- Updated external LLM configuration to include required runtime parameter
- Upgraded MCP execution environment version ID and VDB tools in MCP server

## 11.11.1
- Updated `llm` component to correct issues with LLM Blueprint
- Updated `agent` component from 11.11.9 to 11.11.17:
  - Configured the LLM model name on the agent memory space when the DataRobot memory service is selected.
  - Fixed docker build flows.
  - Raised the DRAgent gunicorn worker timeout to 600s (from gunicorn's 30s default), tunable via the `AGENT_GUNICORN_WORKER_TIMEOUT` runtime parameter.
  - Updated `datarobot-genai` from 0.23.0 to 0.24.0:
    - Bumped `litellm` to 1.91.1 to fix `IndexError` when streaming.

## 11.11.0
- Enabled selection of the agent memory provider when running `dr start`.
- Updated `agent` component from 11.11.2 to 11.11.9:
  - Updated the development server entry point, `agent/dev.py` to use `dragent` instead of `drum`.
  - Added overrides to the agent `pyproject.toml` to enforce CVE fixes.
  - Updated `datarobot-genai` from 0.22.0 to 0.23.0:
    - Added AG-UI `ToolCall*` events and per-agent `Step*` boundaries for CrewAI agents.
    - Switched `AGENT_MEMORY_TTL_SECONDS -> AGENT_MEMORY_TTL_DAYS` for agent memory configuration.
  - Removed remaining `drum` frontserver leftovers from CLI and dotenv templates.
  - Agent runtimes now use only the `dragent` frontserver.

## 11.10.7
- Hotfix to remove enable_dragent_server from the fastapi config

## 11.10.6
- Updated `agent` component from 11.10.45 to 11.11.2:
  - Removed deprecated option to use a deprecated frontserver `drum`
  - Fix wide CLI prompts
  - Fixed deployed-LLM memory space routing.
  - Updated `datarobot-genai` from 0.19.3 to 0.22.0:
    - Implemented CrewAI instrumentation for `akickoff`
    - Fixed issue with `dragent` not setting expected attributes in OpenTelemetry Traces
    - Fixed CrewAI agents stalling when a local MCP server is unreachable; the adapter is now skipped with a warning
    - Fixed CVEs in transitive dependencies (`cryptography`, `PyJWT`, and `starlette`)

## 11.10.5
- Updated `agent` component from 11.10.42 to 11.10.45:
  - Updated `task agent:dev` to support the DR experimentation plugin.
  - Added configuration of the LLM for agent memory when selecting `datarobot_memory_service`.
- Updated `base` component:
  - DataRobot agent skills are available for use by the coding agent.
  - Pre-deploy checklist step added to `AGENTS.md`.
  - Optional local OpenTelemetry tracing enabled.
  - The DataRobot experimentation plugin (dr xp) is installed for all users. Enables a local dashboard for visualizing DataRobot tracing and run data.

## 11.10.4
- Updated `agent` component from 11.10.41 to 11.10.42:
  - Updated `datarobot-genai` from 0.18.9 to 0.19.3:
    - Fix missing agent traces in Deployments

## 11.10.3
- DRAgent front server enabled by default for agent component (read more in [docs/agent/README.md#front-server](docs/agent/README.md#front-server)).
- `dr start` does not prompt for an agent memory provider during local project setup.
- Updated `agent` component from 11.10.27 to 11.10.41:
  - dragent front server enabled by default.
  - Configured smalled resource bundles by default for `dragent`: `xlarge` in default mode, and `3xlarge` in HA mode.
  - Fixed resolution of external URLs in airgapped environments.
  - Updated the default agents execution environment, including security fixes that remove a vulnerable transitive `transformers` dependency (CVE-2026-1839) and upgrade `pyarrow` to a patched version (CVE-2026-25087).
  - Upgraded `datarobot-genai` from 0.15.125 to 0.18.9:
    - Fixed tool calls in chat history across agent frameworks.
    - Folded assistant reasoning into chat history.
    - Echoed the requested model in dragent chat completions.
    - Fixed passing retrieved memories to LlamaIndex agent.
    - CrewAI agents now use native async kickoff (`akickoff`), with streaming and ReAct tool-loop fixes.
    - Fixed issues with CrewAI tool calling for Claude Sonnet models.
    - Fixed gpt-5-mini tool looping and constraint violations in agent template.

## 11.10.2
- Added a prompt for choosing whether to enable agent memory when the dragent server is enabled.
- Added a prompt for `MEM0_API_KEY` when Mem0 is selected as the agent memory provider and the key is not set in `.env`.
- Updated `agent` component from 11.10.17 to 11.10.27:
  - Exported `AGENT_MEMORY_SPACE_ID` when agent memory provider "Datarobot Memory Service" is selected
  - NemoAgentToolkit `workflow.yaml` unconditionally uses `streaming_memory_agent` since it is a passthrough when memory is not configured.
  - Added documentation for DataRobot moderations.
  - Added documentation for agent memory integration.
  - Switched the tool example from `generate_objectid` to `word_counter`.
  - Upgraded `datarobot-genai` from 0.15.113 to 0.15.125
    - Made `streaming_memory_agent` a passthrough when memory is not configured.
    - Skipped `datarobot_moderation_middleware` when loading the NeMo Agent Toolkit `workflow.yaml` when running the agent from drum.

## 11.10.1
- Batched chat-history database writes during streaming in the FastAPI backend, reducing DataRobot Files API calls and improving streaming performance and persistence reliability under load.
- Updated `agent` component from 11.10.11 to 11.10.15:
  - Changed `AGENT_MEMORY_TTL_SECONDS` runtime parameter type from `numeric` to `string`
  - Renamed `MEMORY_SPACE_ID` to `AGENT_MEMORY_SPACE_ID`
  - Upgraded `datarobot-genai` from 0.15.105 to 0.15.113:
    - Instrumented `DRMem0Editor` for otel tracing.
    - Renamed `memory_space_id` to `agent_memory_space_id` and set it from the environment or runtime parameters.
    - Upgraded `datarobot-moderations` from 11.2.30 to 11.2.33.

## 11.10.0
- Updated `agent` component from 11.10.0 to 11.10.11:
  - Upgraded `datarobot-genai` from 0.15.78 to 0.15.105
    - Added telemetry tracing support for `dragent` agents. Generated workflows now include `datarobot_otelcollector` collector configuration so framework spans get exported correctly.
    - `DataRobotModerationMiddleware` can now be included unconditionally in `workflow.yaml`; it no-ops when moderation guards are not configured.
    - Fixed LlamaIndex `DataRobotLiteLLM` requests for Azure/GPT backends by stripping tool-calling fields when no tools are provided.
    - Improved memory support: `dr_mem0_memory` now supports default TTL, and `streaming_memory_agent` now resolves per-user inner agents while preserving AG-UI events.
    - Added `drmcpbase` package for shared DataRobot API client and feature flag helpers; removed unused DRMCP memory-management/S3 support.
    - LLM thinking/reasoning mode support for agents; surfacing reasoning events for Langgraph and llamaindex agents.
  - Generated agent templates now use per-user registration across frameworks, enabling per-user MCP/function groups in memory-wrapped workflows.
  - Enabled DataRobot Memory Service workflow configuration in the same paths that previously supported `mem0`.
  - Disabled NeMo Agent Toolkit anonymous CLI telemetry by default (`NAT_TELEMETRY_ENABLED=false`) so `task agent:dev` no longer blocks on NAT's interactive consent prompt.
- Renamed FastAPI application memory-space runtime parameters from `USE_MEMORY_SPACE` / `MEMORY_SPACE_ID` to `USE_APPLICATION_MEMORY_SPACE` / `APPLICATION_MEMORY_SPACE_ID`, keeping application persistence separate from agent memory runtime parameters.
- Stand up memory spaces, if any, during `task deploy-dev`.

## 11.9.4
- Updated `agent` component from 11.9.10 to 11.10.0:
  - Upgraded `datarobot-genai` from 0.15.71 to 0.15.78
    - A non-existent deployment_id or external_id in the agent card registry now returns an actionable error message instead of a generic JSON-RPC -32603 Internal error.
    - Upgrade to nvidia-nat 1.7.0, and pin starlette>=1.0.1 to mitigate CVE-2026-48710
    - Fixed datarobot_api_key auth provider not forwarding Authorization: Bearer header on A2A RPC calls when the agent card has no security_schemes.
    - Fixed asyncio.isasyncgenfunction error on Python 3.12+
    - Unhandled exceptions in A2A remote calls (auth failures, network errors, timeouts) no longer crash the agent. Errors are caught and sanitised.
    - Fixed agent card registry returning at most 25 cards by adding pagination support.

## 11.9.3
- Updated `agent` component from 11.9.2 to 11.9.10:
  - *Breaking changes*: moved `workflow.yaml` from `agent/agent/workflow.yaml` to `agent/workflow.yaml` (agent component root). NAT agents load this file on DRUM as well as DRAgent; see [workflow.yaml path migration](docs/agent/migration-workflow-yaml-path.md).
  - Allow running agent with `dragent` in Agentic Playground.
  - Upgraded `datarobot-genai` from 0.15.53 to 0.15.71
    - Fixed `extra_body` passthrough for workflow.yaml LLM configs
    - A2A: Added agent card registry support
    - A2A: Fixes to XAA token exchange flow; added `okta_sdk`/`http` implementations; renamed XAA env vars
    - `dr_mem0_memory`: added DataRobot Memory Service routing and config fields
    - Improved user identity resolution in `dragent`
    - mem0 client User ID is now per-user
    - Registered `datarobot_moderation` NAT middleware; updated moderation config structure in `workflow.yaml`
    - DR FS checkpointing is now opt-in; checkpoint files use length-prefixed binary format
    - Fixed `pulumi up` memory space when the user opts in.
    - Fixed issue with CrewAI streaming when model returns an empty chunk.
- [Experimental] Added optional DataRobot Memory Space persistence for chat history, OAuth identities, and user profiles in the FastAPI backend. Set `USE_MEMORY_SPACE=true` in `.env` and run `task deploy-dev` to provision a Memory Space via Pulumi and wire `USE_MEMORY_SPACE` / `MEMORY_SPACE_ID` on the custom application (not the agent deployment). Rerun `task deploy-dev` after changing `USE_MEMORY_SPACE` before `task dev`. Stores chats, messages, identities, and users as memory-service sessions and events instead of SQLite. Requires agentic memory API access on the organization (`ENABLE_AGENTIC_MEMORY_API`). See `docs/fastapi_server/README.md` and `.env.template`.
- Updated `@dr-ui/chat` component
  - Added start, end time for tool
  - Improved tool rendering on UI
  - Improved Chat performance on UI
- Added user display settings: theme and language preferences

## 11.9.2
- Upgraded `agent` component from 11.9.0 to 11.9.2
  - Upgraded `datarobot-genai` from 0.15.47 to 0.15.53
    - FilesAPI implementation for Langgraph Checkpointer
    - Fix the invalid message event crashes for Langgraph Agents
    - Fix crewai agent failure to read MCP tools
- Fixed order of ag-ui events

## 11.9.1
- Upgraded `agent` component from 11.8.36 to 11.9.0:
  - Fixed issue with executing agents in Agentic Playground
  - Fixed assistant message prefill for Anthropic models
  - Excluded unnecessary dependencies
  - Support cross-application access (XAA) in A2A
- Upgraded MCP `datarobot-genai` from 0.15.32 to 0.15.46:
  - Improved predictive drtools for MCP by avoiding blocking calls.

## 11.9.0
- Bumped `agent` component from 11.8.30 to 11.8.36
  - Added documentation for NAT tools
  - Upgraded `datarobot-genai` from 0.15.34 to 0.15.43:
    - Fixed per user workflow for A2A
    - Added `datarobot_mem0_memory` to NAT to be used with `auto_memory_agent`
    - Added A2A agent card support
    - Added documentation for configuring auth options for A2A agents
    - Fixed NAT tool calls
    - Added named parameters for agent class initialization
    - Fixed AG-UI tool call lifecycle
    - Added support for Okta cross-application access (XAA) in A2A

## 11.8.5
- Bumped `agent` component from 11.8.27 to 11.8.30
  - Upgraded `datarobot-genai` from 0.15.24 to 0.15.34:
    - Added `DataRobotLLMRouterConfig` (`datarobot-llm-router`) to NAT, plus `get_router_llm` for CrewAI and `RouterLLM` support for LangGraph and LlamaIndex, exposing `litellm.Router`-backed primary/fallback LLM behavior across all frameworks.
  - Added new skill and documentation for configuring moderations for agent evaluation support
  - Added LLM provider fallback support powered by `litellm.Router`: `workflow.yaml` snippets gain a `datarobot-llm-router` block with `primary` + `fallbacks`, and DRUM agents can use `get_router_llm()` in place of `get_llm()`. New doc page: `docs/agent/llm-fallback.md`.
  - Added TTL to memory only if agent memory is enabled
  - Streaming chat completion wrapper now emits a dedicated chunk for the `RUN_FINISHED` AG-UI event before the final stop chunk; agents asserting on streaming chunk counts must expect one extra chunk.
- Upgraded MCP `datarobot-genai` from 0.15.2 to 0.15.32
  - Improved predictive drtools for MCP agents: rich tool_metadata descriptions, robust batch download polling and async-safe waits, safer CSV/JSON parsing for realtime predict, and more resilient deployment CSV validation (importance + whitespace/empty rows).
  - Categorized ToolErrors, OAuth access tokens with x-datarobot-*-access-token fallback, MCP logging that surfaces kinds to FastMCP, SDK ClientError → tool errors in predictive tools and improved third party APIs tool_metadata descriptions.
  - Implemented pagination for predictive data MCP tools
  - Improved MCP lineage sync logic and made it always run during user MCP startup.
  - Implemented pagination for predictive model MCP tool

## 11.8.4
- Bumped `agent` component from 11.8.11 to 11.8.22
  - Upgraded `datarobot-genai` from 0.14.4 to 0.15.15:
    - Migrated NAT dependencies from 1.4.1 to 1.6.0.
    - Relaxed `langgraph`/`langgraph-prebuilt` version constraints from `<1.1.0` to `<2.0.0`.
    - Fixed NAT text extraction for DRAgentEventResponse objects.
    - Fixed input converter to handle tool and reasoning role messages during conversation replay.
    - Removed unnecessary custom chat completions route (now generated by default workflow config).
  - Migrated dragent CLI frontend from Python to shell: `agent:dev` switched to `nat dragent serve`, and `agent:cli` forwarded commands to `nat dragent run`/`nat dragent query`.
  - Removed DRAgent HTTP/SSE streaming implementation from `cli.py` and its associated tests.
  - Added documentation on how to submit custom metrics.
  - Fixed MCP URL in copier module configuration.

## 11.8.3
- Added documentation build setup using `properdocs` + `mkdocs-material` with DataRobot-branded styling.
- Added 'task start-non-interactive' which runs 'task start' non interactively.
- Improved lineage feature flag error handling.

## 11.8.2
- Bumped `agent` component from 11.8.8 to 11.8.11
  - Used the 5XL resource bundle when `ENABLE_AGENT_HA_MODE` was enabled.
  - Pinned `ag-ui-protocol` to 0.1.15.
  - Reworked `agent/AGENTS.md` to reflect architecture changes.
  - Removed `annoy` from agent dependencies as unnecessary.
- Pinned the `ag-ui-protocol` version for the `fastapi_server` to the same version as the agent to prevent application errors from a version mismatch.
- Bumped `mcp` component from 0.0.26 to 0.0.27:
  - Upgraded `datarobot-genai[drmcp]` to `>=0.15.0,<0.16.0` (lockfile resolved to 0.15.2).
  - CLI: cleared the `MCP_CLI_CONFIGS` interactive default, made the prompt optional, and stopped pre-selecting tool integrations.
  - Expanded `docs/mcp_client_setup.md` with API token security practices, Cursor env interpolation for deployed servers, VS Code top-level `servers` layout with input variables for secrets, Claude Desktop guidance to keep tokens out of `args`, and related troubleshooting notes.

## 11.8.1
- Bumped `agent` component from 11.7.13 to 11.8.8:
  - *Breaking changes*: agent templates (except `base`) no longer require to define agents within class `MyAgent`. They are now converted from their native framework primitives to `MyAgent` with a helper function. Documentation includes a migration guide.
  - Decoupled agent and MCP adaptor.
  - Decoupled agent and LLM.
    - Unified and tested all LLM options: DataRobot LLM Gateway, DataRobot Deployed LLM, DataRobot Deployed NIM, External LLM
  - Added `DRUM_CLIENT_REQUEST_TIMEOUT` runtime parameter.
  - Upgrade libraries to fix CVEs.
  - Bumped moderations library for asyncio fix.
- Bumped `mcp` component from 0.0.20 to 0.0.26:
  - Upgraded `datarobot-genai` to >=0.13.0 (fastmcp 3.2.0).
  - Updated default execution environment version.
  - Added `SESSION_SECRET_KEY` configuration for session cookie signing.
  - Refreshed MCP documentation.
  - Add AGENTS.md file with MCP server instructions
- Updated component `llm` from 11.4.17 to 11.4.20
  - Fixed deployed LLM configuration: exported `USE_DATAROBOT_LLM_GATEWAY=0` to prevent gateway routing when using a deployed model
  - Renamed `TEXTGEN_DEPLOYMENT_ID` to `LLM_DEPLOYMENT_ID` for consistent naming
  - Corrected name of LLM Blueprint with LLM Gateway option
  - Exported URLs for RAG Playground and Deployment Console
  - Added component documentation (`docs/llm.md`)
- Fixed tracing setup so traces are configured and visible in the DataRobot app traces
- Improved performance of application tool call processing.
- Added AGENTS.md instructions for mcp server & improved instructions for frontend
- Fixed Microsoft OAuth authlib configuration by moving to OIDC discovery (server_metadata_url) and adding missing openid email profile scopes required for reliable user identity retrieval.
- Added environment variable overrides for OAuth endpoint URLs and expanded OAuth integration test coverage.
- Updated triggers for frontend rebuild on deploy: now executed only when files change to not redeploy application every time
- Added warnings about long deployment time for agents with custom docker context

## 11.8.0
- Updated `AGENTS.md` file with the frontend & fastapi server instructions

## 11.7.2
- Updated components `base`, `llm`, `agent`, `mcp_server` to allow injecting existing prediction environment
- Component `llm` updated from 11.4.12 to 11.4.17:
  - Allow selecting specific model from LLM gateway catalog
  - Offer option using LLM gateway with an external model. This requires the minimal version of CLI 0.2.55
- Component `mcp_server` updated from 0.0.15 to 0.0.19:
  - Added saving MCP metadata and lineage through pulumi after deployment
- `dr` minimal version updated 0.2.50->0.2.55
  - Added support for pulumi login during start and dotenv setup
  - Auto generation of global pulumi config pass-phrase

## 11.7.1
- Excluded LiteLLM releases `1.82.7` and `1.82.8` from resolution (security issue mitigation) for ALL components: agent, llm, fastapi_server, infra
- Bumped `agent` component from 11.7.5 to 11.7.11:
  - Bumped `datarobot-genai[langgraph, dragent]` from 0.8.6 to 0.8.8
  - UV: multi-platform `environments` and overrides to drop unused transitive packages (`gevent`, `onnxruntime`, `fastembed`)
  - Dynamic lock files for all agent types for strict control of dependencies
- Bumped `llm` component from 11.4.6 to 11.4.12:
  - Added error help to invalid provider for llm gateway
  - Corrected naming for LLM credentials
- Bumped `base` component
- Bumped `fastapi_server` component
- Bumped `ag-ui-protocol` in `fastapi_server`: aligned LiteLLM constraints with the agent stack
- Removed authlib from CLI interactive setup
- Updated @dr-ui components: replaced deprecated i18next-parser with i18next-cli, updated Markdown
- Migratet Chat to @dr-ui/chat and used it as reusable component

## 11.7.0
- Bumped `agent` component from 11.6.20 to 11.7.5
  - Support for NAT A2A
  - Register function for CrewAI
  - Use forwarded headers and authorization context when running agents with dragent
  - Allow agents to be exposed via A2A and allow them to connect to A2A agents
  - Fix issues of LangGraph MCP tools when working with `dragent`
  - Disable step adaptor reporting LLM events twice for custom agents
  - Enable `dragent` for `base` and `crewai` agents
  - A2A Auth integration with `dragent`
  - Pin compatible versions for `fastapi` and `starlette`
  - Add event streaming to `llamaindex`
- Added `install` as a prerequisite to `deploy` and `deploy-dev` tasks to ensure dependencies are up-to-date before deployment.

## 11.6.4
- Renamed `datarobot-agent-application` to Agentic Starter application template.
- Bumped `agent` component from 11.6.20 to 11.6.30
  - Upgraded `datarobot-genai` from 0.5.7 to 0.6.17
    - Dropped `pydantic-ai-slim` dependency (CVE fix)
    - All agents now emit AG-UI lifecycle events; removed raw string streaming code path
    - Restructured tools from `drmcp.tools` to `drtools`
    - Added MCP tool `deploy_custom_model` for deploying custom inference models to DataRobot MLOps
  - Set agents to use the latest execution environment version to fix issues with pyarrow in Agentic Playground.
  - Allowed forwarding all `x-datarobot-` headers to subcomponents
  - [Feature in Development] `dragent` as a frontserver:
    - Added register.py and workflow.yaml to all agent examples to support running agents with `dragent`
    - Added environment variable `ENABLE_DRAGENT_SERVER` to enable running agent with `dragent` locally and in deployment (experimental option)
- Updated `mcp_server` component from 0.0.13 to 0.0.15:
  - Fixed loading JSON schemas from the package directory in DRUM adapter to work from wheel or source
  - Fixed dynamic tool deployment registration to filter deployments with tool tag name and value using strict AND logic
  - Fixed configuration parsing to correctly disable predictive tools when MCP_CLI_CONFIGS is empty
  - Added always_prompt option to the MCP CLI config.
- Improved App Settings page, changed UI routes for chats.
- Fixed multi-turn conversations with tool calling.

## 11.6.3
-Updated `agent` component from 11.6.18 to 11.6.20:
  - Update Moderations library to 11.2.20
    - NaN bugfix for NeMo Evaluators
    - Guideline adherence iterator update
    - Otel metric support for streaming completions
    - update llama-index-llms-langchain from 0.7.1 to 0.7.2


## 11.6.2
- Added reasoning event types support to agentic playground
- Fixed markdown styles, scroll issue, minor layout fixes for Playground Chat component
- Fixed frontend dependencies installation for task dev and `fastapi_server:test`
- Updated `agent` component from 11.6.11 to 11.6.18:
  - Added execution environment version fallback via resolve_execution_environment_version utility
  - Added chat history example (example-chat-history-completion.json) and per-framework CLI docs
  - Bumped datarobot-genai from 0.5.3 to 0.5.7 (MCP is no longer required for NAT)
  - Fixed `nltk` CVE (nltk>=3.9.3)
  - Simplified CLI chat history docstrings (unified across frameworks)
- Updated `mcp_server` component from 0.0.5 to 0.0.13:
  - Updated server startup to handle exceptions
  - Added Lineage support
  - Bumped up the datarobot-genai[drmcp] Sub Package (dependencies clean up)
- Updated `dr-cli` minimum version to 0.2.50

## 11.6.1
- Renamed `datarobot-agent-application` to Agentic Starter Application Template.
- Theme changed to match corporate DataRobot design. This includes colors, fonts, paddings, and typography. Reusable shadcn components from `@dr-ui` registry are installed.
- Inject full stored chat history into `RunAgentInput` so downstream agents receive conversation context
- Bump agent component from 11.6.3 to 11.6.10
  - Migrate to new interface
  - Refactor agent infra concurrency configuration
  - Fix header forwarding in LangGraph
  - Add debugpy for debugging
  - Bump moderations version
- Upgrade `datarobot-genai` from 0.4.0 to 0.5.3
  - Chat history support across all agents
  - Converted library extras into dependency groups
  - MCP tool decorator improvements
  - DataRobot client for tools
  - MCP CLI config support
- Force opentelemetry-semantic-conventions-ai==0.4.13 for incompatiblity with crewai==1.9.3

## 11.6.0
- Pin `pyarrow==20.0.0` to avoid an error in codespaces
- Added support for alternative OAuth flow using Authlib
- NAT 1.4, Langgraph 1.x, and llamaindex 0.14.x
- New env var ENABLE_AGENT_HA_MODE to configure DRUM runtime params for agent custom model deployment HA concurrency with defaults

## 11.5.1
- Use model "unknown" in the request when running the agent

## 11.5.0
- Remove `preferred_model` argument from `MyAgent.llm` method
- Lower `datarobot-drum` version upper limit to avoid `asyncio` errors in the playground
- Add crew function to crewai
- Stop testing Python 3.10 in CI
- Improve `MyAgent` initialization to fall back to the configured default model when the provided model is `"unknown"` or `"datarobot-deployed-llm"`, avoiding invalid model selection.
- Pin `anyio` and `packaging` to avoid import errors in the playground runtime.
- Forward the identity header to `ChatLiteLLM` as `default_headers` when not using DataRobot LLM Gateway so direct LLM calls preserve identity context.

## 11.4.9
- Updated `agent/AGENTS.md` and added root level `AGENTS.md` file with the instructions on how to implement/deploy agents using supported AI frameworks

## 11.4.8
- Make agent package flat
- Configuration of the local development port of the agent is done via the AGENT_PORT instead of the AGENT_ENDPOINT environment variable
- Add `agent/AGENTS.md` documentation describing how to customize and extend the default LangGraph agent
- Introduce Pulumi LLM infrastructure options for both LLM Gateway–backed models and existing registered LLM deployments
- Open source MCP server AF component
- Move the Gdrive tools to the DR GEN AI library.
- Upgrade drmcp dependency to include integration tools: Gdrive, Microsoft SharePoint, Jira and Confluence
- Add Microsoft OAuth support

## 11.4.7
- Fix empty last name validation issue in user create for fastapi_server backend
- Fix for Taskfile removed in derived repositories
- Fix missing trailing slash for URL service links in terminal print for task dev
- Fix broken link for prompt management in README
- Removed shortcuts for frontend dev server
- Fix task agent:dev-stop
- UI: Added confirmation dialog when removing chat
- Removed Chainlit ui
- Switch root `task dev` to use shared `drdev` from `datarobot`
- Added MCP configuration options to select specific tools

## 11.4.6
- Fix for task dev in codespaces
- Fix for dr start procedure
- UI: Fix active send button when user input is empty

## 11.4.5
- Add release pipeline overrides
- MCP Server migrate to use GenAI Agents image by default
- `task dev` tracks start of all processes, and only shows status after all processes actually started
- `task dev` shows only URL of a frontend service
- Several README improvements
  - Install prerequisite tools: add version check note and link to new "Detailed installation commands" section.
  - New "Detailed installation commands": copy‑paste commands for macOS (Homebrew) and Linux (apt/curl) for dr-cli, git, uv, Pulumi, Taskfile, and node.
  - Setup guidance: note for DataRobot codespaces to expose ports; expanded wizard walkthrough (Use Case ID instructions; Pulumi stack name constraint); bolded Chainlit playground section title.
  - Troubleshooting: add "DataRobot codespace port configuration" subsection with explanation and image; clarify fixed vs configurable ports.
  - Minor copy/clarity edits and reorganization of tips/notes.

## 11.4.4
- Fix not publishing fastapi_server/static directory

## 11.4.3
- Fix devcontainers configuration

## 11.4.2
- Rename custom_model to agentic_workflow
- Rename web to fastapi_server
- Fix tracing when using threading
- Display tool invocations and results on the UI
- Implement background chats
- Fix mapping for chat history endpoint

## 11.4.0
- Reduce agents to just planner and writer
- Fix the default model used everywhere to be a non-deprecated model
- Fix issues related to docker_context usage in infra and move logic to fixed pulumi for version pinning
- Fix NAT streaming
- Event streaming for langgraph
- Add parameter DATABASE_URI to setup wizard
- Fix devcontainer configuration
- Fix execution environment pinning in edge case with blank version id
- Fix CVEs
- Remove temperature from NAT workflow.yaml

## 11.3.4
- Add versions file

## 11.3.3
- Fix the root Taskfile

## 11.3.2
- Improvements to dev containers and start experience

## 11.3.1
- Fix error handling in UI
- Remove mastra dependencies
- Full dr start experience
- Fix autoscroll behavior
- OAuth fixes

## 11.3.0
- Fix devcontainer not compiling Dockerfile
- Restore missing chainlit lit.py
- Pin pulumi version so that it doesn't encounter github rate limiting
- Show an error message in case agent response is empty
- Fix migrations in task start

## 0.0.6

## 0.0.5

## 0.0.4

## 0.0.3

## 0.0.2

## 0.0.1
- Auto-select (and create) pulumi stack if env variable is present
- Upgrade datarobot in pyproject.toml
- Append pulumi stack name from environment if present to all pulumi commands
- Simplify all pulumi local and remote naming
- Initial implementation
