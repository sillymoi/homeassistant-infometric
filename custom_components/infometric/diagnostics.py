"""Diagnostics support for Infometric Panorama integration."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant

from .const import METER_GROUPS
from .coordinator import InfometricConfigEntry

TO_REDACT = {CONF_PASSWORD, CONF_USERNAME}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: InfometricConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    coordinator = entry.runtime_data

    data: dict[str, Any] = {
        "entry": {
            "title": entry.title,
            "unique_id": entry.unique_id,
            "data": async_redact_data(dict(entry.data), TO_REDACT),
            "options": dict(entry.options),
        },
        "coordinator": {
            "last_update_success": coordinator.last_update_success,
            "last_update_time": (
                coordinator.last_update_time.isoformat()
                if coordinator.last_update_time
                else None
            ),
            "update_interval_seconds": (
                coordinator.update_interval.total_seconds()
                if coordinator.update_interval
                else None
            ),
        },
    }

    if coordinator.data:
        meters = []
        for meter_type in METER_GROUPS:
            meter = coordinator.data.get_group(meter_type)
            if meter:
                meters.append(
                    {
                        "type": meter_type,
                        "id": meter.id,
                        "name": meter.name,
                        "total": meter.total,
                        "monthly_average": meter.monthly_average,
                        "monthly_prognosis": meter.monthly_prognosis,
                    }
                )
        data["meters"] = meters

    return data
