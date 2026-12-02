"""Unit and live tests for candle mixin."""
import datetime
import unittest
import pandas as pd
from bitfinex_api import BitfinexAPI
from bitfinex_api.exceptions import (
    BitfinexAPIBitfinexInvalidParametersError)


class TestCandlesLive(unittest.TestCase):
    """Live candle calls against the public API."""

    def test_get_candles_limit(self) -> None:
        """Fetch one candle bar for tBTCUSD."""
        client = BitfinexAPI()
        frame = client.get_trade_candles(
            base_symbol="BTC", quote_symbol="USD",
            period="1h", start_delta=datetime.timedelta(days=30),
            start_datetime=None, end_datetime=None,
            limit=100)
        self.assertIn("time", frame.columns)
        self.assertGreater(len(frame), 0)

    def test_get_candles_start_end_datetime(self) -> None:
        """Fetch one candle bar for tBTCUSD."""
        client = BitfinexAPI()
        frame = client.get_trade_candles(
            base_symbol="BTC",
            quote_symbol="USD",
            period="1h",
            start_delta=None,
            start_datetime=datetime.datetime(2025, 12, 1),
            end_datetime=datetime.datetime(2026, 1, 1),
            limit=100)
        self.assertIn("time", frame.columns)
        self.assertGreater(len(frame), 0)

        self.assertEqual(
            frame['time'].min(),
            pd.to_datetime("2025-12-01", utc=True))
        self.assertEqual(
            frame['time'].max(),
            pd.to_datetime("2026-01-01", utc=True))

    def test_get_candles_empty(self) -> None:
        """Fetch one candle bar for tBTCUSD."""
        client = BitfinexAPI()
        start_datetime = datetime.datetime.now() + datetime.timedelta(days=1)
        end_datetime = start_datetime + datetime.timedelta(days=1)
        with self.assertRaises(BitfinexAPIBitfinexInvalidParametersError):
            client.get_trade_candles(
                base_symbol="BTC", quote_symbol="USD",
                period="1h", start_delta=None, start_datetime=start_datetime,
                end_datetime=end_datetime, limit=100)
