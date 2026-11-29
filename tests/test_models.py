"""Unit tests for Infometric data mapping."""

from __future__ import annotations

import unittest

from helpers import load_component_modules

mods = load_component_modules("const", "infometric", "models")
InfometricMeter = mods["infometric"].InfometricMeter
InfometricData = mods["models"].InfometricData


def _meter(
    *,
    unit_id: str,
    name: str,
    average: float = 1.5,
    prognosis: float = 2.5,
    value: float | None = 10.0,
) -> InfometricMeter:
    last_values = []
    if value is not None:
        last_values = [{"series": 1, "time": "2025-01-01", "value": value}]
    return InfometricMeter(
        id=unit_id,
        name=name,
        label=name,
        average=average,
        prognosis=prognosis,
        last_values=last_values,
    )


class InfometricDataTests(unittest.TestCase):
    def test_maps_known_meter_names(self) -> None:
        data = InfometricData.from_meters(
            [
                _meter(unit_id="717", name="El"),
                _meter(unit_id="713", name="Varmvatten", value=3.2),
                _meter(unit_id="714", name="Kallvatten", value=4.1),
            ]
        )

        assert data.energy is not None
        assert data.hotwater is not None
        assert data.coldwater is not None
        self.assertEqual(data.energy.id, "717")
        self.assertEqual(data.energy.total, 10.0)
        self.assertEqual(data.hotwater.total, 3.2)
        self.assertEqual(data.coldwater.total, 4.1)
        self.assertEqual(data.get_group("energy"), data.energy)

    def test_empty_last_values_leaves_total_unavailable(self) -> None:
        data = InfometricData.from_meters(
            [_meter(unit_id="1", name="El", value=None)]
        )
        assert data.energy is not None
        self.assertIsNone(data.energy.total)

    def test_explicit_zero_reading_is_preserved(self) -> None:
        data = InfometricData.from_meters(
            [_meter(unit_id="1", name="El", value=0.0)]
        )
        assert data.energy is not None
        self.assertEqual(data.energy.total, 0.0)

    def test_unknown_meter_name_is_ignored(self) -> None:
        data = InfometricData.from_meters(
            [_meter(unit_id="9", name="Fjärrvärme")]
        )
        self.assertIsNone(data.energy)
        self.assertIsNone(data.hotwater)
        self.assertIsNone(data.coldwater)


if __name__ == "__main__":
    unittest.main()
