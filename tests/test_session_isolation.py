"""Guards for per-entry HTTP sessions (no shared cookie jar)."""

from __future__ import annotations

import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
COORDINATOR = ROOT / "custom_components" / "infometric" / "coordinator.py"
CONFIG_FLOW = ROOT / "custom_components" / "infometric" / "config_flow.py"


class SessionIsolationSourceTests(unittest.TestCase):
    def test_coordinator_uses_private_clientsession(self) -> None:
        source = COORDINATOR.read_text(encoding="utf-8")
        self.assertIn("async_create_clientsession", source)
        self.assertNotIn("async_get_clientsession", source)
        self.assertIn("self._session", source)
        self.assertIn("async_shutdown", source)

    def test_config_flow_uses_private_clientsession(self) -> None:
        source = CONFIG_FLOW.read_text(encoding="utf-8")
        self.assertIn("async_create_clientsession", source)
        self.assertNotIn("async_get_clientsession", source)


if __name__ == "__main__":
    unittest.main()
