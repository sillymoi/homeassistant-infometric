"""Sanity checks for diagnostics-related coordinator attributes."""

from __future__ import annotations

import ast
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
DIAGNOSTICS = (
    ROOT / "custom_components" / "infometric" / "diagnostics.py"
)
COORDINATOR = (
    ROOT / "custom_components" / "infometric" / "coordinator.py"
)


class DiagnosticsSourceTests(unittest.TestCase):
    def test_diagnostics_does_not_read_missing_last_update_time(self) -> None:
        source = DIAGNOSTICS.read_text(encoding="utf-8")
        self.assertNotIn("last_update_time", source)
        self.assertIn("last_update_success_time", source)
        self.assertIn("async_redact_data", source)
        self.assertIn("CONF_PASSWORD", source)
        self.assertIn('"unique_id"', source)
        self.assertRegex(
            source,
            r'TO_REDACT\s*=\s*\{[^}]*"unique_id"',
        )
        # Early return when runtime_data is missing must still redact.
        self.assertIn(
            "return async_redact_data(data, TO_REDACT)",
            source,
        )
        none_branch = source.split("if coordinator is None:", 1)[1].split(
            "# Prefer TimestampDataUpdateCoordinator", 1
        )[0]
        self.assertIn("async_redact_data", none_branch)

    def test_coordinator_uses_timestamp_base(self) -> None:
        source = COORDINATOR.read_text(encoding="utf-8")
        tree = ast.parse(source)
        bases: list[str] = []
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and node.name == "InfometricCoordinator":
                for base in node.bases:
                    bases.append(ast.unparse(base))
        self.assertTrue(
            any("TimestampDataUpdateCoordinator" in base for base in bases),
            f"Expected TimestampDataUpdateCoordinator base, got {bases}",
        )


if __name__ == "__main__":
    unittest.main()
