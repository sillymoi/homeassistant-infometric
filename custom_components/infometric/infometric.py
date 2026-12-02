"""Lightweight Infometric Panorama API client."""

from __future__ import annotations

from dataclasses import dataclass
import logging
from typing import Any

from aiohttp import ClientError, ClientSession

_LOGGER = logging.getLogger(__name__)


class InfometricException(Exception):
    """Base exception for Infometric client errors."""


class InfometricAuthError(InfometricException):
    """Raised when credentials are rejected or the session expired."""


@dataclass
class InfometricMeter:
    """Represents a single meter returned by the API."""

    id: str
    name: str
    label: str
    average: float
    prognosis: float
    last_values: list[dict[str, Any]]


class InfometricClient:
    """Client handling authentication and data retrieval."""

    def __init__(self, url: str, username: str, password: str) -> None:
        self._base_url = url.rstrip("/")
        self._username = username
        self._password = password
        self._session: ClientSession | None = None
        self._authenticated = False

    @property
    def base_url(self) -> str:
        """Return the normalized Panorama base URL."""
        return self._base_url

    @property
    def authenticated(self) -> bool:
        """Return whether the client believes it is authenticated."""
        return self._authenticated

    async def authenticate(self, session: ClientSession) -> bool:
        """Authenticate against the Panorama site.

        NOTE: This is a simplified form login. It may need enhancement
        with hidden token parsing if the site introduces anti-forgery tokens.
        """
        self._session = session
        login_payload = {
            "UserName": self._username,
            "Password": self._password,
            "RememberMe": "true",
            "commit": "Logga in",
        }
        try:
            resp = await self._session.post(
                url=self._base_url,
                data=login_payload,
                allow_redirects=True,
            )
        except ClientError as err:
            raise InfometricException(
                f"Network error during authenticate: {err}"
            ) from err

        if not (200 <= resp.status < 300):
            text = await resp.text()
            raise InfometricAuthError(
                f"Authentication failed (status {resp.status}): {text[:120]}"
            )

        self._authenticated = True
        _LOGGER.debug("Authenticated to Infometric (status %s)", resp.status)
        return True

    async def get_meters(self, *, _retried: bool = False) -> list[InfometricMeter]:
        """Retrieve and parse meters data.

        If the API returns an auth-related error payload, one re-auth attempt
        is made automatically.
        """
        if not self._session:
            raise InfometricException(
                "Session not initialized. Call authenticate first."
            )

        try:
            resp = await self._session.post(
                url=f"{self._base_url}/Consumption/GetMeasureTypes"
            )
        except ClientError as err:
            raise InfometricException(
                f"Network error during get_meters: {err}"
            ) from err

        if resp.status in (401, 403):
            return await self._reauth_once_or_raise(
                InfometricAuthError(
                    f"GetMeasureTypes unauthorized (status {resp.status})"
                ),
                _retried=_retried,
                reason=f"HTTP {resp.status}",
            )

        if resp.status != 200:
            body = await resp.text()
            raise InfometricException(
                f"GetMeasureTypes failed (status {resp.status}): {body[:120]}"
            )

        try:
            data = await resp.json(content_type=None)
        except Exception as err:
            # Stale session often returns an HTML login page instead of JSON.
            # After a silent re-login this must be AuthError so HA opens reauth
            # (not UpdateFailed, which would keep retrying the old password).
            return await self._reauth_once_or_raise(
                InfometricAuthError(
                    f"GetMeasureTypes returned non-JSON body: {err}"
                ),
                _retried=_retried,
                reason="non-JSON response",
            )

        # Handle potential error structure {"result": false, "message": "5004"}
        if isinstance(data, dict) and data.get("result") is False:
            code = data.get("message")
            return await self._reauth_once_or_raise(
                InfometricAuthError(f"API returned error code {code}"),
                _retried=_retried,
                reason=f"API error {code}",
            )

        if not isinstance(data, list):
            return await self._reauth_once_or_raise(
                InfometricException(
                    f"Unexpected GetMeasureTypes payload type: {type(data).__name__}"
                ),
                _retried=_retried,
                reason="unexpected payload",
            )

        meters: list[InfometricMeter] = []
        for raw in data:
            try:
                last_values_raw = raw.get("LastOKValues") or []
                last_values = [
                    {
                        "series": lv.get("SeriesId"),
                        "time": lv.get("Date"),
                        "value": lv.get("Value"),
                    }
                    for lv in last_values_raw
                ]
                average = raw.get("AverageConsumption") or 0
                prognosis = raw.get("PrognosConsumption") or 0
                meters.append(
                    InfometricMeter(
                        id=str(raw.get("UnitId")),
                        label=str(raw.get("UnitLabel")),
                        name=str(raw.get("Name")),
                        average=float(average) if str(average).strip() else 0.0,
                        prognosis=(
                            float(prognosis) if str(prognosis).strip() else 0.0
                        ),
                        last_values=last_values,
                    )
                )
            except (ValueError, TypeError, AttributeError) as parse_err:
                _LOGGER.warning(
                    "Skipping malformed meter entry %s: %s", raw, parse_err
                )

        _LOGGER.debug("Parsed %d Infometric meters", len(meters))
        return meters

    async def _reauth_once_or_raise(
        self,
        error: InfometricException,
        *,
        _retried: bool,
        reason: str,
    ) -> list[InfometricMeter]:
        """Silently re-login once on a stale session; otherwise raise ``error``."""
        if _retried or not self._session:
            raise error
        _LOGGER.warning(
            "Infometric session looks stale (%s); attempting re-auth once", reason
        )
        self._authenticated = False
        await self.authenticate(self._session)
        return await self.get_meters(_retried=True)
