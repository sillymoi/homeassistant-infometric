"""Data models for Infometric Panorama."""

from __future__ import annotations

from dataclasses import dataclass
import logging

from .const import GROUP_COLDWATER, GROUP_ENERGY, GROUP_HOTWATER
from .infometric import InfometricMeter

_LOGGER = logging.getLogger(__name__)


@dataclass(slots=True, frozen=True)
class DataEntry:
    """Stores a single meter group."""

    id: str
    name: str
    total: float
    monthly_prognosis: float
    monthly_average: float


@dataclass(slots=True, frozen=True)
class InfometricData:
    """Stores data retrieved from Panorama.

    Some meter types may be absent; fields can be None.
    """

    energy: DataEntry | None
    hotwater: DataEntry | None
    coldwater: DataEntry | None

    @staticmethod
    def from_meters(meters: list[InfometricMeter]) -> InfometricData:
        """Map API meters into typed energy / water groups."""
        energy: DataEntry | None = None
        hotwater: DataEntry | None = None
        coldwater: DataEntry | None = None

        for meter in meters:
            _LOGGER.debug(
                "Updating Infometric meters. Got meter id=%s name=%s",
                meter.id,
                meter.name,
            )

            daily = 0.0
            if meter.last_values:
                try:
                    daily_raw = meter.last_values[0].get("value")
                    daily = (
                        float(daily_raw) if daily_raw not in (None, "") else 0.0
                    )
                except (ValueError, TypeError):
                    _LOGGER.warning("Invalid daily value for meter %s", meter.id)
            if len(meter.last_values) > 1:
                _LOGGER.debug(
                    "Meter %s has multiple series values; using first.", meter.id
                )

            entry = DataEntry(
                id=str(meter.id),
                name=meter.name,
                total=daily,
                monthly_prognosis=float(meter.prognosis),
                monthly_average=float(meter.average),
            )

            if meter.name.startswith("El"):
                energy = entry
            elif meter.name.startswith("Varmvatten"):
                hotwater = entry
            elif meter.name.startswith("Kallvatten"):
                coldwater = entry
            else:
                _LOGGER.warning(
                    "Infometric sensor with unknown name pattern: %s", meter.name
                )

        return InfometricData(
            energy=energy, hotwater=hotwater, coldwater=coldwater
        )

    def get_group(self, group: str) -> DataEntry | None:
        """Return the meter group by constant name."""
        if group == GROUP_ENERGY:
            return self.energy
        if group == GROUP_HOTWATER:
            return self.hotwater
        if group == GROUP_COLDWATER:
            return self.coldwater
        return None
