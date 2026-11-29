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
    """Build a stable config-entry unique id."""
    return f"{username.strip().lower()}@{url.lower()}"
