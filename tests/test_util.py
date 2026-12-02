"""Unit tests for shared helpers."""

from __future__ import annotations

import unittest

from helpers import load_component_modules

mods = load_component_modules("util")
entry_unique_id = mods["util"].entry_unique_id
normalize_url = mods["util"].normalize_url


class UtilTests(unittest.TestCase):
    def test_normalize_url_strips_trailing_slash(self) -> None:
        self.assertEqual(
            normalize_url("https://lgh.infometric.se/"),
            "https://lgh.infometric.se",
        )

    def test_normalize_url_rejects_invalid(self) -> None:
        self.assertIsNone(normalize_url("not-a-url"))
        self.assertIsNone(normalize_url("ftp://example.com"))

    def test_entry_unique_id_is_stable(self) -> None:
        self.assertEqual(
            entry_unique_id("https://lgh.infometric.se", "User@Example.com"),
            "user@example.com@https://lgh.infometric.se",
        )

    def test_entry_unique_id_normalizes_trailing_slash(self) -> None:
        self.assertEqual(
            entry_unique_id("https://lgh.infometric.se/", "user@example.com"),
            entry_unique_id("https://lgh.infometric.se", "user@example.com"),
        )


if __name__ == "__main__":
    unittest.main()
