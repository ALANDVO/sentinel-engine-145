# Product development plan

Each round completes one feature or repair. Future items are planned, not implemented claims.

## Current round

platform-adapters

## Roadmap

### core-skeleton — Core FastAPI/React skeleton with CLI entry point

Status: done

Acceptance:
- FastAPI server starts and serves health endpoint
- CLI entry point 'sentinel-engine' runs and shows help
- Basic project structure with pyproject.toml, config, and CLI module
- Unit tests for health endpoint and CLI help

Implementation: `pyproject.toml`, `src/sentinel_engine/__init__.py`, `src/sentinel_engine/main.py`, `src/sentinel_engine/cli.py`, `src/sentinel_engine/config.py`, `tests/test_health.py`, `tests/test_cli.py`

Tests: `tests/test_health.py`, `tests/test_cli.py`

### channel-registry — Channel registry and base channel classes

Status: done

Acceptance:
- Base Channel class with search/fetch interface
- Channel registry to manage available channels
- At least one mock channel implementation for testing

Implementation: `src/sentinel_engine/channels/base.py`, `src/sentinel_engine/channels/registry.py`, `src/sentinel_engine/channels/mock.py`, `src/sentinel_engine/channels/__init__.py`, `tests/test_channels.py`

Tests: `tests/test_channels.py`

### search-workflow — End-to-end search workflow (CLI -> API -> Channel -> Results)

Status: done

Acceptance:
- CLI 'search' command queries channels and returns results
- API endpoint '/search' accepts query and returns aggregated results
- Integration test covering full flow

Implementation: `src/sentinel_engine/cli.py`, `src/sentinel_engine/main.py`, `tests/test_search_workflow.py`

Tests: `tests/test_search_workflow.py`

### platform-adapters — Platform adapters (Twitter, Reddit, YouTube, GitHub, Bilibili, XiaoHongShu)

Status: done

Acceptance:
- Adapter base class and registry
- At least 3 platform adapters with mock implementations (Twitter, Reddit, YouTube)
- Adapter health check via doctor command

Implementation: `src/sentinel_engine/adapters/base.py`, `src/sentinel_engine/adapters/__init__.py`, `src/sentinel_engine/adapters/twitter.py`, `src/sentinel_engine/adapters/reddit.py`, `src/sentinel_engine/adapters/youtube.py`

Tests: `tests/test_adapters.py`

### config-management — Configuration management (YAML config, env vars, configure command)

Status: done

Acceptance:
- YAML config file at ~/.sentinel-engine/config.yaml
- CLI 'configure' command to set keys
- Environment variable export command

Implementation: `src/sentinel_engine/config.py`, `src/sentinel_engine/cli.py`

Tests: `tests/test_cli.py`

### doctor-command — Doctor command for health checks

Status: planned

Acceptance:
- Doctor command checks all channels and adapters
- Reports active_backend for each platform
- JSON output option for scripting

---

Alan Vo · [alanvo.net](https://alanvo.net) · [X: @alanvoasi](https://x.com/alanvoasi)
