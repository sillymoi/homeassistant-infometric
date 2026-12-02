# Home Assistant Infometric Integration

Custom integration that imports meter data from **Infometric Panorama Home** into Home Assistant.

## Features

Supports these meter types when present on the account:

* Energy (electricity)
* Hot water
* Cold water

For each meter the integration creates three sensors:

* **Total** — cumulative reading with `state_class: total_increasing` (Energy-dashboard friendly)
* **Monthly average**
* **Monthly prognosis**

Also included:

* UI config flow with optional entry name
* **Options flow** to change the poll interval (15 minutes–24 hours; default 60)
* Automatic reauthentication when credentials stop working
* Device grouping under one Infometric device
* **Diagnostics** download with credentials redacted (username/password)
* Entity names via translations (`has_entity_name`); legacy “Infometric Infometric …” registry overrides are cleared on setup
* Stable entity `unique_id`s based on meter `UnitId` (domain remains `infometric`)
* Install via Home Assistant **Marketplace** (2026.11+) or **HACS** on older versions

## Requirements

* Smart meters in your apartment connected to Infometric
* A Panorama Home account
* Home Assistant **2025.5.3** or newer

### Limitations

You can currently have one meter of each type (energy / hot water / cold water).

## Install

### Marketplace (Home Assistant 2026.11+)

Since 2026.11, Home Assistant ships a built-in **Marketplace** that replaces HACS. The old `hacs.json` file is still what the Marketplace reads.

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=sillymoi&repository=homeassistant-infometric&category=integration)

Or add it yourself:

1. **Settings → Marketplace → Add from link**
2. Paste `sillymoi/homeassistant-infometric`
3. Install **Home Assistant Infometric**, then restart if prompted

### HACS (Home Assistant 2026.10 and older)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=sillymoi&repository=homeassistant-infometric&category=integration)

### Manual

1. Copy `custom_components/infometric` into your Home Assistant `config/custom_components/` folder
2. Restart Home Assistant

## Setup

**Settings → Devices & services → Add integration → Infometric Panorama**

You will be asked for:

* **URL** to Panorama Home (usually `https://lgh.infometric.se/`)
* **Username** (usually your email)
* **Password**
* Optional **name** for the integration entry

After setup you can change the poll interval under the integration’s **Configure** options (default: 60 minutes).

## Authors

* Original integration by [@sillymoi](https://github.com/sillymoi/homeassistant-infometric) (2021)
* Updates by [@AndersMarkoff](https://github.com/AndersMarkoff/homeassistant-infometric) (2025)
* Hardening and modernization by [@spiddeer](https://github.com/spiddeer/homeassistant-infometric) (2025–2026)

## Changelog (short)

| Version | Highlights |
| --- | --- |
| **0.0.10** | Local branding |
| **0.0.9** | Reauth on HTML/non-JSON after silent re-login; per-entry HTTP session (no shared cookies) |
| **0.0.8** | Diagnostics always redact credentials even when setup failed / `runtime_data` missing |
| **0.0.7** | No false Energy resets on empty readings; silent session re-login; redact `unique_id` in diagnostics; normalize unique_id/URL |
| **0.0.6** | Diagnostics no longer 500; full credential redaction; clear legacy doubled entity name overrides |
| **0.0.5** | Options flow (poll interval), reauth, coordinator/`runtime_data`, `total_increasing` totals, Marketplace docs, translations |
| **0.0.4** | Diagnostics support |
| **0.0.3** | Hardened auth, UnitId-based unique IDs, device grouping, config-flow improvements |
| **0.0.2** | HA 2025.5.3 uplift, hot/cold water, HACS |
| **0.0.1** | Initial release |

Full details: [CHANGELOG.md](CHANGELOG.md).

## Development

Run the unit tests (no Home Assistant install required):

```bash
python -m unittest discover -s tests -v
```

## Acknowledgments

* [README-Template](https://gist.github.com/DomPizzie/7a5ff55ffa9081f2de27c315f5018afc)
