"""Support for Infometric AB Panorama as Home Assistant sensors."""

from __future__ import annotations

import logging

from homeassistant.const import CONF_URL, CONF_USERNAME, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .const import DOMAIN, METER_GROUPS, PLATFORMS, SENSOR_COUNTERS
from .coordinator import InfometricConfigEntry, async_create_coordinator
from .infometric import InfometricAuthError, InfometricException
from .models import InfometricData
from .util import entry_unique_id, normalize_url

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass: HomeAssistant, entry: InfometricConfigEntry) -> bool:
    """Set up Infometric from a config entry."""
    _async_normalize_entry_identity(hass, entry)

    try:
        coordinator = await async_create_coordinator(hass, entry)
    except InfometricAuthError as err:
        raise ConfigEntryAuthFailed("Authentication failed") from err
    except InfometricException as err:
        raise ConfigEntryNotReady(f"Unable to connect to Infometric: {err}") from err

    try:
        await coordinator.async_config_entry_first_refresh()
    except Exception:
        await coordinator.async_shutdown()
        raise
    entry.runtime_data = coordinator

    await _async_migrate_unique_ids(hass, entry, coordinator.data)
    await _async_clear_legacy_entity_names(hass, entry)

    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: InfometricConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        coordinator = getattr(entry, "runtime_data", None)
        if coordinator is not None:
            await coordinator.async_shutdown()
    return unload_ok


async def async_reload_entry(hass: HomeAssistant, entry: InfometricConfigEntry) -> None:
    """Reload the config entry when options change."""
    await hass.config_entries.async_reload(entry.entry_id)


def _async_normalize_entry_identity(
    hass: HomeAssistant, entry: InfometricConfigEntry
) -> None:
    """Align stored URL + unique_id with ``normalize_url`` (trailing-slash safe)."""
    raw_url = entry.data[CONF_URL]
    normalized_url = normalize_url(raw_url) or str(raw_url).strip().rstrip("/")
    desired_uid = entry_unique_id(normalized_url, entry.data[CONF_USERNAME])

    data_updates = None
    if entry.data.get(CONF_URL) != normalized_url:
        data_updates = {**entry.data, CONF_URL: normalized_url}

    old_uid = entry.unique_id
    if old_uid == desired_uid and data_updates is None:
        return

    update_kwargs: dict = {"unique_id": desired_uid}
    if data_updates is not None:
        update_kwargs["data"] = data_updates
    hass.config_entries.async_update_entry(entry, **update_kwargs)

    if old_uid and old_uid != desired_uid:
        dev_reg = dr.async_get(hass)
        device = dev_reg.async_get_device(identifiers={(DOMAIN, old_uid)})
        if device:
            _LOGGER.info(
                "Migrating device identifier from %s to %s", old_uid, desired_uid
            )
            dev_reg.async_update_device(
                device.id, new_identifiers={(DOMAIN, desired_uid)}
            )


async def _async_migrate_unique_ids(
    hass: HomeAssistant, entry: InfometricConfigEntry, data: InfometricData
) -> None:
    """Migrate pre-0.0.3 unique IDs that included the meter name."""
    registry = er.async_get(hass)

    for group in METER_GROUPS:
        meter = data.get_group(group) if data else None
        if meter is None:
            continue

        for counter in SENSOR_COUNTERS:
            new_uid = f"{meter.id}_{group}_{counter}"
            # Historical pattern from early releases: "{UnitId}-{Name}_{group}_{counter}"
            legacy_uid = f"{meter.id}-{meter.name}_{group}_{counter}"
            if registry.async_get_entity_id(Platform.SENSOR, DOMAIN, new_uid):
                continue
            entity_id = registry.async_get_entity_id(
                Platform.SENSOR, DOMAIN, legacy_uid
            )
            if entity_id:
                _LOGGER.info(
                    "Migrating unique_id for %s from %s to %s",
                    entity_id,
                    legacy_uid,
                    new_uid,
                )
                registry.async_update_entity(entity_id, new_unique_id=new_uid)


async def _async_clear_legacy_entity_names(
    hass: HomeAssistant, entry: InfometricConfigEntry
) -> None:
    """Drop pre-has_entity_name overrides that duplicated the device name.

    Older releases set entity names like \"Infometric total energy\". With
    ``has_entity_name=True`` HA prepends the device title (\"Infometric\"),
    producing \"Infometric Infometric …\". Clearing the override restores the
    translated entity name (e.g. \"El total\").
    """
    registry = er.async_get(hass)
    for entity in er.async_entries_for_config_entry(registry, entry.entry_id):
        if not entity.name:
            continue
        if not entity.name.startswith("Infometric"):
            continue
        _LOGGER.info("Clearing legacy entity name override on %s", entity.entity_id)
        registry.async_update_entity(entity.entity_id, name=None)
