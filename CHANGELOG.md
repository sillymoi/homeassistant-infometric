# Changelog

All notable changes to this project will be documented in this file.

## [0.0.10] - 2026-12-02

### Added
- Local branding and don't rely on brand repo
- Categories in manifest
### Fixed
- Use latest varsions of python and checkout in test and validation

## [0.0.9] - 2026-12-01

### Fixed
- Non-JSON / HTML responses after a silent re-login raise auth failure so Home Assistant opens reauth (instead of endless `UpdateFailed` retries).
- Each config entry uses a private aiohttp session / cookie jar (`async_create_clientsession`) so multiple accounts on the same host cannot share cookies.

## [0.0.8] - 2026-11-29

### Fixed
- Diagnostics always redacts credentials/`unique_id`, including when `runtime_data` is missing (failed or not-ready setup).

## [0.0.7] - 2026-11-29

### Fixed
- Missing/invalid `LastOKValues` no longer become `total=0.0` (sensor stays unavailable instead of looking like a meter reset under `TOTAL_INCREASING`).
- Stale sessions: silent one-shot re-login on HTTP 401/403, non-JSON/HTML bodies, and unexpected payloads before falling back to reauth.
- Diagnostics redact config-entry `unique_id` (`username@url`) so dumps don’t leak the account name.
- Config-entry `unique_id` and stored URL are normalized the same way for migrated and new setups (trailing-slash safe); device identifiers migrate with the unique_id.

## [0.0.6] - 2026-11-29

### Fixed
- Diagnostics download no longer returns HTTP 500 (`last_update_time` was not a real coordinator attribute). Uses `TimestampDataUpdateCoordinator` + `last_update_success_time`, and redacts credentials in the full payload.
- Clears legacy entity-registry name overrides that produced “Infometric Infometric …” after `has_entity_name` was enabled.

## [0.0.5] - 2026-11-29

### Added
- Dedicated `coordinator.py` using `entry.runtime_data` (Home Assistant best practice).
- Options flow to configure the poll interval (15 minutes–24 hours).
- Reauthentication flow when credentials stop working.
- Config entry `unique_id` based on username + URL.
- Entity name translations (English + Swedish) via `has_entity_name`.
- Automatic migration of pre-0.0.3 entity unique IDs (`{UnitId}-{Name}_…` → `{UnitId}_…`).
- Unit tests for the API client, URL helpers, and meter mapping.

### Changed
- Totals use `SensorStateClass.TOTAL_INCREASING` for Energy dashboard compatibility.
- Sensors are grouped under a stable device keyed by the config entry unique id.
- Config flow validates that the account returns at least one meter.
- API client no longer retries authentication in an infinite loop.
- Docs prefer the built-in **Marketplace** (HA 2026.11+) over HACS; `hacs.json` remains for Marketplace/catalog metadata.

### Fixed
- Diagnostics now read the live coordinator from `entry.runtime_data` (previously looked up entry config dicts and never found meter data).

## [0.0.4] - 2025-10-29

### Added
- Diagnostics support

## [0.0.3] - 2025-10-28

### Added

- Device grouping via `device_info` for sensors.
- New translation keys: `auth_failed`, `already_configured`, `unexpected_response`.
- Constants: `DEFAULT_URL`, `PLATFORMS`.

### Changed

- Stable unique IDs now based solely on `UnitId`.
- Config flow: URL normalization, duplicate prevention, clearer error mapping.
- Sensor state classes: Monthly average & prognosis set to `MEASUREMENT`.
- Improved API client with session reuse and one-time re-auth on API error code.

### Fixed

- Removed incorrect usage of `resp.ok` in API client; now checks HTTP status.
- Guarded against empty/malformed meter value arrays.
- Clean unload of config entry data.

## [0.0.2]

- Small adaptations to the Infometric API.
- Uplift to Home Assistant 2025.5.3.
- Support for hot and cold water.
- Support of HACS installation.
- Removal of hardcoded meters.

## [0.0.1]

- Initial Release.
