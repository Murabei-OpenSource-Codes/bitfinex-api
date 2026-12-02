"""Live tests for config list mixin."""
import unittest
from bitfinex_api import BitfinexAPI
from bitfinex_api.exceptions import BitfinexAPIInvalidParametersError


class TestConfigListMixin(unittest.TestCase):
    """Live ``pub:list`` config calls."""

    def test_list_api_currencies(self) -> None:
        """``pub:list:currency`` returns wallet codes."""
        client = BitfinexAPI()
        frame = client.list_api_currencies()
        self.assertIn("api_symbol", frame.columns)
        self.assertGreater(len(frame), 0)
        self.assertIn("BTC", frame["api_symbol"].values)

    def test_list_api_margin_currencies(self) -> None:
        """``pub:list:currency:margin`` returns collateral codes."""
        client = BitfinexAPI()
        frame = client.list_api_margin_currencies()
        self.assertIn("api_symbol", frame.columns)
        self.assertGreater(len(frame), 0)

    def test_list_api_pairs_exchange(self) -> None:
        """``pub:list:pair:exchange`` returns spot pair symbols."""
        client = BitfinexAPI()
        frame = client.list_api_pairs(market="exchange")
        self.assertIn("base_api_symbol", frame.columns)
        self.assertIn("quote_api_symbol", frame.columns)
        self.assertGreater(len(frame), 0)
        sample = frame.loc[frame["pair"] == "BTC:USD"]
        if not sample.empty:
            row = sample.iloc[0]
            self.assertEqual(row["base_api_symbol"], "BTC")
            self.assertEqual(row["quote_api_symbol"], "USD")

    def test_list_api_pairs_futures(self) -> None:
        """``pub:list:pair:futures`` returns derivative pair symbols."""
        client = BitfinexAPI()
        frame = client.list_api_pairs("futures")
        self.assertGreater(len(frame), 0)

    def test_list_api_pairs_invalid_market(self) -> None:
        """Unknown markets are rejected before the HTTP call."""
        client = BitfinexAPI()
        with self.assertRaises(BitfinexAPIInvalidParametersError):
            client.list_api_pairs("invalid")

    def test_list_api_competitions(self) -> None:
        """``pub:list:competitions`` returns competition id strings."""
        client = BitfinexAPI()
        frame = client.list_api_competitions()
        self.assertIn("competition", frame.columns)
        self.assertGreaterEqual(len(frame), 0)
