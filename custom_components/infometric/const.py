"""Constants for the Infometric integration."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "infometric"
DEFAULT_NAME: Final = "Infometric"
DEFAULT_URL: Final = "https://lgh.infometric.se"
PLATFORMS: Final[list[str]] = ["sensor"]

CONF_SCAN_INTERVAL: Final = "scan_interval"
DEFAULT_SCAN_INTERVAL_MINUTES: Final = 60
MIN_SCAN_INTERVAL_MINUTES: Final = 15
MAX_SCAN_INTERVAL_MINUTES: Final = 24 * 60

DEFAULT_SCAN_INTERVAL = timedelta(minutes=DEFAULT_SCAN_INTERVAL_MINUTES)

GROUP_ENERGY: Final = "energy"
GROUP_HOTWATER: Final = "hotwater"
GROUP_COLDWATER: Final = "coldwater"
METER_GROUPS: Final[tuple[str, ...]] = (
    GROUP_ENERGY,
    GROUP_HOTWATER,
    GROUP_COLDWATER,
)

COUNTER_TOTAL: Final = "total"
COUNTER_AVERAGE: Final = "monthly_average"
COUNTER_PROGNOSIS: Final = "monthly_prognosis"
SENSOR_COUNTERS: Final[tuple[str, ...]] = (
    COUNTER_TOTAL,
    COUNTER_AVERAGE,
    COUNTER_PROGNOSIS,
)

MANUFACTURER: Final = "Infometric AB"
