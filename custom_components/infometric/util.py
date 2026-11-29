"""Shared helpers for the Infometric integration."""

from __future__ import annotations

from urllib.parse import urlparse


def normalize_url(url: str) -> str | None:
    """Validate and normalize a Panorama URL."""
    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return None
    path = parsed.path.rstrip("/")
    return f"{parsed.scheme}://{parsed.netloc}{path}"


def entry_unique_id(url: str, username: str) -> str:
    """Build a stable config-entry unique id.

    Always runs the URL through ``normalize_url`` so migrated entries that
    still store a trailing slash match new setups.
    """
    normalized = normalize_url(url) or url.strip().rstrip("/")
    return f"{username.strip().lower()}@{normalized.lower()}"
