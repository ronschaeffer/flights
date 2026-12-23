# Changelog

All notable changes to this project will be documented in this file.

## [0.6.2] - 2026-12-23

### Added
- `ANTHROPIC_API_KEY_FILE` and `GEMINI_API_KEY_FILE`: read the key from a file
  instead of the environment. The file is re-read on each use, so replacing the
  key needs no restart.
- `scripts/refresh-anthropic-key.sh` fills that file from Vaultwarden.

## [0.6.0] - 2026-06-20

### Added
- **On-demand logo generation.** A `/logos/{icao}` request for an airline with
  no static logo now triggers a one-off AI generation, rasterised to PNG and
  cached in `LOGO_CACHE_DIR` so subsequent requests are served from disk. The
  full serving order is: static asset -> AI-generated cache -> on-demand
  generation -> `_NONE` placeholder. An unknown ICAO with generation disabled
  still resolves to the `_NONE` placeholder (200), never a broken-image 404, so
  the Home Assistant dashboard `picture:` field always renders.
- `LOGO_CACHE_DIR` environment variable (default `cache/logos/`) for the
  AI-generated PNG cache; bind-mount in Docker to persist across restarts.

### Changed
- **Claude is now the default logo AI provider.** When `LOGO_AI_PROVIDER` is
  unset, the provider defaults to `claude` if `ANTHROPIC_API_KEY` is present
  (falling back to `gemini` when only `GEMINI_API_KEY` is set). An explicit
  `LOGO_AI_PROVIDER` always wins.
- Claude logo generation model bumped from the pinned `claude-sonnet-4-20250514`
  to `claude-sonnet-4-6` via a new centralised `DEFAULT_CLAUDE_MODEL` constant,
  aligning the in-use Claude model with Stopover (`config.ai_model`) and Ticked
  (`internal/ai/claude/claude.go` `DefaultModel`).

## [0.5.4] - 2026-04-25

### Fixed
- Receiver polling now uses a shared `requests.Session` with HTTP keep-alive
  instead of creating a new TCP connection on every 15s cycle. Previously
  pfclient (the Planefinder ADS-B receiver) was leaving a fraction of these
  short-lived connections in `CLOSE-WAIT`, accumulating to 190+ zombie
  sockets after ~17 days of uptime. Both `_get_receiver_data` (aircraft
  endpoint) and `_check_receiver` (stats endpoint) are now wrapped in `with`
  context managers so responses are explicitly closed and the underlying
  connection is returned to the session pool.
- Bumped `flights/__init__.py` `__version__` to match `pyproject.toml`
  (was stuck at 0.5.0 since v0.5.x bumps only updated pyproject).

## [0.5.3] - 2026-04-08

### Fixed
- Lint cleanup: ruff format on `tests/test_server.py` and import-sort on
  `src/flights/__main__.py`. CI on main was red since v0.5.0 because the
  v0.5.0 health-tracker commit didn't run `make ci-check` before pushing.

## [0.5.2] - 2026-04-07

### Fixed
- `.claude/settings.json` accidentally committed by `git add -A`; now
  gitignored.

## [0.5.1] - skipped

Tag existed on the remote pointing at an older commit before the v0.5.x
health-tracker work; jumped to v0.5.2.

## [0.5.0] - 2026-04-07

### Added
- `/health/mqtt` endpoint via `ha_mqtt_publisher` v0.4.0's shared
  `HealthTracker`. The endpoint returns 200 only when the MQTT publisher
  is connected AND has published successfully in the last 5 minutes,
  otherwise 503. The Docker `HEALTHCHECK` now probes this instead of
  plain `/health`, so a real broker outage actually marks the container
  unhealthy.
- `attach_health_router(tracker)` function in `server.py` that mounts the
  shared FastAPI router with route precedence over the catch-all
  `/{file_name}` route.

### Changed
- Bumped `ha-mqtt-publisher` to `>=0.4.0`.
- Dockerfile `HEALTHCHECK` switched from `/health` to `/health/mqtt` and
  asserts HTTP 200 (was: any successful response).
- `cmd_service` now creates and attaches a `HealthTracker` before starting
  the web server, so `/health/mqtt` is reachable from the moment uvicorn
  begins serving.

### Why
Addresses the failure mode observed on 2026-04-07 where the EMQX broker
crash-looped for hours and the `flights` container kept reporting healthy
because `/health` only verified the FastAPI process was up, not whether
MQTT was actually working. See
https://github.com/ronschaeffer/ha_mqtt_publisher/blob/main/CHANGELOG.md#040--2026-04-07.

## [0.3.0] - 2026-04-01

### Breaking Changes
- Config format changed from flat YAML to nested structure (see config.yaml.example)
- MQTT topics changed from `dev/flights/*` to `flights/*`
- License changed from GPL v3 to MIT
- Old `src/*.py` flat layout replaced with `src/flights/` package

### Added
- `ha-mqtt-publisher` integration (replaces custom MQTT wrapper)
- Stable HA device identifiers (fixes device duplication on restart)
- LWT (Last Will and Testament) for device availability
- `AvailabilityPublisher` for online/offline status
- Configurable external URL for web server (`WEB_SERVER_EXTERNAL_URL`)
- `/health` endpoint for Docker HEALTHCHECK
- Environment variable overrides for all config (`MQTT_BROKER_URL`, etc.)
- Multi-stage Dockerfile with Poetry
- Unraid Docker template (`unraid/flights.xml`)
- `icon.png` at repo root for Unraid template
- Makefile with standard targets (check/fix/test/ci-check)
- pytest test suite (36 tests)
- Pre-commit hooks (ruff, codespell, pre-commit-hooks)
- Docker entrypoint script with config seeding
- GitHub Actions: docker-publish workflow
- `CLAUDE.md` project documentation

### Changed
- Config system: nested YAML with dot-notation access and env var overrides
- MQTT: uses `ha_mqtt_publisher.MQTTPublisher` instead of raw paho-mqtt
- Discovery: uses `ha_mqtt_publisher.Device`/`Sensor` with deterministic IDs
- Web server URLs use configured external URL instead of container-internal IP
- Flight count persistence changed from pickle to JSON
- Ruff config: line-length 88 (was 120), expanded rules including G004
- CI: Poetry-based, tests on Python 3.11 + 3.12

### Fixed
- Device duplication/abandonment in HA (random UUIDs replaced with stable IDs)
- Device not recreated after deletion in HA
- Web server URLs unreachable from outside Docker container
- Deprecated `datetime.utcnow()` replaced with `datetime.now(UTC)`
- Unused computed values in flight_counts removed
- paho-mqtt v2 deprecation warnings

### Removed
- `docker-compose.yml` (use Unraid template or plain docker run)
- `docker_run_flights.sh`
- Custom `MQTTService` class
- Template-based discovery payload generation (`${PLACEHOLDER}` system)
- `generate_unique_id()` (root cause of device duplication)

## [0.2.0] - 2025-08-27

### Highlights
- Home Assistant MQTT discovery now always publishes (ignores existing-file check).
- Centralized configuration via `src/config_manager.py` with lowercase-normalized keys and uppercase fallback.
- Major cleanup of imports/formatting with Ruff; repo-wide pre-commit hooks added.
- FastAPI server hardening and endpoint docs improvements.
- MQTT service reliability improvements and clearer logging.

### Added
- GitHub Actions CI to run Ruff format check and lint on push/PR.
- `.pre-commit-config.yaml` with `ruff` and `ruff-format` hooks.
- `MQTT_HTTP_API_DOCUMENTATION.md` with detailed MQTT/HTTP analysis.

### Changed
- Always publish HA MQTT discovery payload; discovery file presence no longer blocks publishing.
- Standardized config access to lowercase keys in code; uppercase values still supported via fallback.
- Refactored `src/flights.py`, `src/flights_server.py`, `src/mqtt_service.py`, and `src/ha_mqtt_discovery.py` for clarity, error handling, and consistency.
- Normalized import order and whitespace across the repo; enforced by Ruff.

### Fixed
- Various lint issues (unused imports/vars, formatting, path handling).
- More robust favicon/file handling and safer endpoint listings in the server.

### Upgrade notes
- Python 3.11 required (as specified in `pyproject.toml`).
- If you have a local clone, run:
  - `pip install pre-commit && pre-commit install` to enable local hooks.
- Config: continue using your existing YAML; the code now prefers lowercase keys but tolerates uppercase.
- The static discovery JSON file (`config/ha_mqtt_disc_payload.json`) is no longer required and may be regenerated.

[0.2.0]: https://github.com/ronschaeffer/flights/releases/tag/0.2.0