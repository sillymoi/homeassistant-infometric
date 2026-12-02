"""Unit tests for the Infometric HTTP client."""

from __future__ import annotations

import unittest
from unittest.mock import AsyncMock, MagicMock

from helpers import load_component_modules

mods = load_component_modules("infometric")
InfometricAuthError = mods["infometric"].InfometricAuthError
InfometricClient = mods["infometric"].InfometricClient
InfometricException = mods["infometric"].InfometricException


def _response(*, status: int = 200, payload=None, text: str = "") -> MagicMock:
    resp = MagicMock()
    resp.status = status
    resp.json = AsyncMock(return_value=payload)
    resp.text = AsyncMock(return_value=text)
    return resp


class InfometricClientTests(unittest.IsolatedAsyncioTestCase):
    async def test_authenticate_success(self) -> None:
        session = MagicMock()
        session.post = AsyncMock(return_value=_response(status=200))
        client = InfometricClient("https://lgh.infometric.se/", "user", "pass")

        self.assertTrue(await client.authenticate(session))
        self.assertTrue(client.authenticated)
        self.assertEqual(client.base_url, "https://lgh.infometric.se")

    async def test_authenticate_failure_raises_auth_error(self) -> None:
        session = MagicMock()
        session.post = AsyncMock(
            return_value=_response(status=401, text="denied")
        )
        client = InfometricClient("https://lgh.infometric.se", "user", "bad")

        with self.assertRaises(InfometricAuthError):
            await client.authenticate(session)

    async def test_get_meters_parses_payload(self) -> None:
        session = MagicMock()
        session.post = AsyncMock(
            side_effect=[
                _response(status=200),
                _response(
                    status=200,
                    payload=[
                        {
                            "UnitId": 717,
                            "UnitLabel": "kWh",
                            "Name": "El",
                            "AverageConsumption": "12.5",
                            "PrognosConsumption": "15",
                            "LastOKValues": [
                                {
                                    "SeriesId": 1,
                                    "Date": "2025-01-01",
                                    "Value": "100.2",
                                }
                            ],
                        }
                    ],
                ),
            ]
        )
        client = InfometricClient("https://lgh.infometric.se", "user", "pass")
        await client.authenticate(session)
        meters = await client.get_meters()

        self.assertEqual(len(meters), 1)
        self.assertEqual(meters[0].id, "717")
        self.assertEqual(meters[0].average, 12.5)
        self.assertEqual(meters[0].prognosis, 15.0)
        self.assertEqual(meters[0].last_values[0]["value"], "100.2")

    async def test_get_meters_reauths_once_on_api_error(self) -> None:
        session = MagicMock()
        session.post = AsyncMock(
            side_effect=[
                _response(status=200),  # initial authenticate
                _response(status=200, payload={"result": False, "message": "5004"}),
                _response(status=200),  # re-auth
                _response(
                    status=200,
                    payload=[
                        {
                            "UnitId": "1",
                            "UnitLabel": "kWh",
                            "Name": "El",
                            "AverageConsumption": 1,
                            "PrognosConsumption": 2,
                            "LastOKValues": [],
                        }
                    ],
                ),
            ]
        )
        client = InfometricClient("https://lgh.infometric.se", "user", "pass")
        await client.authenticate(session)
        meters = await client.get_meters()
        self.assertEqual(len(meters), 1)
        self.assertEqual(session.post.await_count, 4)

    async def test_get_meters_does_not_loop_forever(self) -> None:
        session = MagicMock()
        error_payload = {"result": False, "message": "5004"}
        session.post = AsyncMock(
            side_effect=[
                _response(status=200),
                _response(status=200, payload=error_payload),
                _response(status=200),
                _response(status=200, payload=error_payload),
            ]
        )
        client = InfometricClient("https://lgh.infometric.se", "user", "pass")
        await client.authenticate(session)

        with self.assertRaises(InfometricAuthError):
            await client.get_meters()
        self.assertEqual(session.post.await_count, 4)

    async def test_unexpected_payload_type_reauths_once_then_fails(self) -> None:
        session = MagicMock()
        session.post = AsyncMock(
            side_effect=[
                _response(status=200),
                _response(status=200, payload={"hello": "world"}),
                _response(status=200),  # silent re-auth
                _response(status=200, payload={"hello": "world"}),
            ]
        )
        client = InfometricClient("https://lgh.infometric.se", "user", "pass")
        await client.authenticate(session)
        with self.assertRaises(InfometricException):
            await client.get_meters()
        self.assertEqual(session.post.await_count, 4)

    async def test_get_meters_reauths_once_on_http_401(self) -> None:
        session = MagicMock()
        session.post = AsyncMock(
            side_effect=[
                _response(status=200),  # initial authenticate
                _response(status=401, text="expired"),
                _response(status=200),  # silent re-auth
                _response(
                    status=200,
                    payload=[
                        {
                            "UnitId": "1",
                            "UnitLabel": "kWh",
                            "Name": "El",
                            "AverageConsumption": 1,
                            "PrognosConsumption": 2,
                            "LastOKValues": [
                                {"SeriesId": 1, "Date": "2025-01-01", "Value": "9"}
                            ],
                        }
                    ],
                ),
            ]
        )
        client = InfometricClient("https://lgh.infometric.se", "user", "pass")
        await client.authenticate(session)
        meters = await client.get_meters()
        self.assertEqual(len(meters), 1)
        self.assertEqual(meters[0].last_values[0]["value"], "9")
        self.assertEqual(session.post.await_count, 4)

    async def test_non_json_after_reauth_raises_auth_error(self) -> None:
        """HTML login page after silent re-login must trigger HA reauth."""
        session = MagicMock()
        html1 = _response(status=200, text="<html>login</html>")
        html1.json = AsyncMock(side_effect=ValueError("Unexpected HTML"))
        html2 = _response(status=200, text="<html>login</html>")
        html2.json = AsyncMock(side_effect=ValueError("Unexpected HTML"))
        session.post = AsyncMock(
            side_effect=[
                _response(status=200),  # initial authenticate
                html1,  # get_meters → HTML
                _response(status=200),  # silent re-auth (stored password still accepted)
                html2,  # still HTML / not JSON
            ]
        )
        client = InfometricClient("https://lgh.infometric.se", "user", "pass")
        await client.authenticate(session)
        with self.assertRaises(InfometricAuthError):
            await client.get_meters()
        self.assertEqual(session.post.await_count, 4)


if __name__ == "__main__":
    unittest.main()
