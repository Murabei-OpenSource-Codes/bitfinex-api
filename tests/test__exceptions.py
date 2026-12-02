"""Unit tests for HTTP error mapping."""
import unittest
from unittest.mock import Mock

from bitfinex_api.exceptions import (
    BitfinexAPIBitfinexInvalidParametersError,
    BitfinexAPIRequestError,
    BitfinexAPIRequestTreatment,
    BitfinexAPITooManyRequestsError,
)


class TestRaiseByCode(unittest.TestCase):
    """``BitfinexAPIRequestError.raise_by_code`` matching rules."""

    def test_non_standard_payload_does_not_raise_unbound_local(self) -> None:
        """Dict or short list bodies fall through without crashing."""
        response = Mock()
        response.status_code = 429
        response.url = "https://api-pub.bitfinex.com/v2/candles"
        for payload in ({}, [], [1, 2], ["error", 11010]):
            with self.subTest(payload=payload):
                BitfinexAPITooManyRequestsError.raise_by_code(
                    response=response, response_payload=payload)

    def test_matching_three_item_list_raises(self) -> None:
        """Standard Bitfinex error array raises the typed exception."""
        response = Mock()
        response.status_code = 429
        response.url = "https://api-pub.bitfinex.com/v2/candles"
        payload = ["error", 11010, "rate limit"]
        with self.assertRaises(BitfinexAPITooManyRequestsError):
            BitfinexAPITooManyRequestsError.raise_by_code(
                response=response, response_payload=payload)


class TestRequestTreatment(unittest.TestCase):
    """``BitfinexAPIRequestTreatment.raise_by_code`` end-to-end."""

    def test_generic_fallback_uses_parsed_json(self) -> None:
        """Unmatched errors expose parsed body, not raw ``response.text``."""
        body = {"unexpected": "shape"}
        response = Mock()
        response.ok = False
        response.status_code = 418
        response.url = "https://api-pub.bitfinex.com/v2/test"
        response.text = '{"ignored": true}'
        response.json.return_value = body
        with self.assertRaises(BitfinexAPIRequestError) as ctx:
            BitfinexAPIRequestTreatment.raise_by_code(response=response)
        exc = ctx.exception
        self.assertEqual(exc.payload["response_body"], body)
        self.assertEqual(exc.payload["error"], str(body))
        self.assertNotIn("ignored", exc.payload["error"])

    def test_invalid_parameters_typed_error(self) -> None:
        """HTTP 500 and Bitfinex code 10020 map to invalid-parameters."""
        response = Mock()
        response.ok = False
        response.status_code = 500
        response.url = "https://api-pub.bitfinex.com/v2/candles"
        response.json.return_value = [
            "error", 10020, "Invalid time range"]
        with self.assertRaises(BitfinexAPIBitfinexInvalidParametersError):
            BitfinexAPIRequestTreatment.raise_by_code(response=response)