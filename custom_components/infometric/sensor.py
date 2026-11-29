"""Infometric sensor platform."""

from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import UnitOfEnergy, UnitOfVolume
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.typing import StateType
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    COUNTER_TOTAL,
    DOMAIN,
    GROUP_ENERGY,
    MANUFACTURER,
    METER_GROUPS,
    SENSOR_COUNTERS,
)
from .coordinator import InfometricConfigEntry, InfometricCoordinator

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: InfometricConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Infometric sensors from a config entry."""
    coordinator = entry.runtime_data
    entities: list[InfometricSensor] = []

    for group in METER_GROUPS:
        if coordinator.data.get_group(group) is None:
            continue
        for counter in SENSOR_COUNTERS:
            entities.append(InfometricSensor(coordinator, entry, group, counter))

    async_add_entities(entities)


class InfometricSensor(
    CoordinatorEntity[InfometricCoordinator], SensorEntity
):
    """Representation of a sensor entity for Infometric."""

    _attr_has_entity_name = True
    _attr_suggested_display_precision = 2

    def __init__(
        self,
        coordinator: InfometricCoordinator,
        entry: InfometricConfigEntry,
        group: str,
        counter: str,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._group = group
        self._counter = counter

        meter = coordinator.data.get_group(group)
        prefix = meter.id if meter else f"{group}_unknown"
        self._attr_unique_id = f"{prefix}_{group}_{counter}"
        self._attr_translation_key = f"{group}_{counter}"

        # Device title comes from the config entry; entity names come only from
        # translation_key (no \"Infometric …\" prefix — that caused doubled names).
        device_id = entry.unique_id or entry.entry_id
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            manufacturer=MANUFACTURER,
            name=entry.title or "Infometric",
            configuration_url=coordinator.client.base_url,
        )

        if counter == COUNTER_TOTAL:
            if group == GROUP_ENERGY:
                self._attr_device_class = SensorDeviceClass.ENERGY
                self._attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
            else:
                self._attr_device_class = SensorDeviceClass.WATER
                self._attr_native_unit_of_measurement = UnitOfVolume.CUBIC_METERS
            # Cumulative meter reading — suitable for the Energy dashboard.
            self._attr_state_class = SensorStateClass.TOTAL_INCREASING
        else:
            if group == GROUP_ENERGY:
                self._attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
            else:
                self._attr_native_unit_of_measurement = UnitOfVolume.CUBIC_METERS
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self) -> StateType:
        """Return the sensor value."""
        data = self.coordinator.data
        if data is None:
            return None
        entry = data.get_group(self._group)
        if entry is None:
            return None
        return getattr(entry, self._counter, None)
