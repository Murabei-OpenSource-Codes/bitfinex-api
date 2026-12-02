"""Unit tests for HTTP error mapping."""
import unittest
from unittest.mock import Mock

from bitfinex_api.exceptions import BitfinexAPITooManyRequestsError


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