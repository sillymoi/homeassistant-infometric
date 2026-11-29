"""Data update coordinator for Infometric Panorama."""

from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_PASSWORD, CONF_URL, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import (
    TimestampDataUpdateCoordinator,
    UpdateFailed,
)

from .const import (
    CONF_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL_MINUTES,
    DOMAIN,
)
from .infometric import InfometricAuthError, InfometricClient, InfometricException
from .models import InfometricData

_LOGGER = logging.getLogger(__name__)

type InfometricConfigEntry = ConfigEntry[InfometricCoordinator]


class InfometricCoordinator(TimestampDataUpdateCoordinator[InfometricData]):
    """Fetch Infometric meter data for all sensors."""

    config_entry: InfometricConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: InfometricConfigEntry,
        client: InfometricClient,
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            update_interval=_scan_interval_from_entry(config_entry),
            always_update=False,
        )
        self.client = client

    async def _async_update_data(self) -> InfometricData:
        """Fetch the latest meter readings."""
        try:
            if not self.client.authenticated:
                await self.client.authenticate(async_get_clientsession(self.hass))
            meters = await self.client.get_meters()
            return InfometricData.from_meters(meters)
        except InfometricAuthError as err:
            raise ConfigEntryAuthFailed("Authentication with Infometric failed") from err
        except InfometricException as err:
            raise UpdateFailed(f"Error communicating with Infometric: {err}") from err


def _scan_interval_from_entry(entry: ConfigEntry) -> timedelta:
    """Resolve the configured poll interval."""
    minutes = entry.options.get(
        CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL_MINUTES
    )
    try:
        minutes_int = int(minutes)
    except (TypeError, ValueError):
        return DEFAULT_SCAN_INTERVAL
    return timedelta(minutes=max(minutes_int, 1))


async def async_create_coordinator(
    hass: HomeAssistant, entry: InfometricConfigEntry
) -> InfometricCoordinator:
    """Create an authenticated coordinator for a config entry."""
    client = InfometricClient(
        entry.data[CONF_URL],
        entry.data[CONF_USERNAME],
        entry.data[CONF_PASSWORD],
    )
    await client.authenticate(async_get_clientsession(hass))
    return InfometricCoordinator(hass, entry, client)
