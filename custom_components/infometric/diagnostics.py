"""Diagnostics support for Infometric Panorama integration."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant

from .const import METER_GROUPS
from .coordinator import InfometricConfigEntry

# unique_id is username@url — redact it so dumps don't undo username redaction.
TO_REDACT = {CONF_PASSWORD, CONF_USERNAME, "unique_id"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: InfometricConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    coordinator = getattr(entry, "runtime_data", None)

    data: dict[str, Any] = {
        "entry": {
            "title": entry.title,
            "unique_id": entry.unique_id,
            "data": dict(entry.data),
            "options": dict(entry.options),
        },
    }

    if coordinator is None:
        data["coordinator"] = None
        # Always redact — failed/not-ready setup is a common diagnostics case.
        return async_redact_data(data, TO_REDACT)

    # Prefer TimestampDataUpdateCoordinator's stamp; fall back safely.
    last_success_time = getattr(coordinator, "last_update_success_time", None)
    update_interval = getattr(coordinator, "update_interval", None)

    data["coordinator"] = {
        "last_update_success": bool(
            getattr(coordinator, "last_update_success", False)
        ),
        "last_update_success_time": (
            last_success_time.isoformat() if last_success_time else None
        ),
        "update_interval_seconds": (
            update_interval.total_seconds() if update_interval else None
        ),
        "last_exception": (
            str(coordinator.last_exception)
            if getattr(coordinator, "last_exception", None)
            else None
        ),
    }

    meters_data = getattr(coordinator, "data", None)
    if meters_data is not None:
        meters = []
        for meter_type in METER_GROUPS:
            meter = meters_data.get_group(meter_type)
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

    return async_redact_data(data, TO_REDACT)
