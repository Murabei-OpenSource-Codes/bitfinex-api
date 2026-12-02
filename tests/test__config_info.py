"""Live tests for config info mixin."""
import unittest
from bitfinex_api import BitfinexAPI


class TestConfigInfoMixin(unittest.TestCase):
    """Live ``pub:info`` config calls."""

    def test_info_api_pair(self) -> None:
        """``pub:info:pair`` exposes order size limits per pair."""
        client = BitfinexAPI()
        frame = client.info_api_pair()
        cols = BitfinexAPI.API_PAIR_INFO_COLUMNS
        self.assertEqual(list(frame.columns), list(cols))
        self.assertGreater(len(frame), 0)
        aave = frame.loc[frame["pair"] == "AAVE:USD"]
        self.assertFalse(aave.empty)
        self.assertEqual(aave.iloc[0]["min_order_size"], "0.02")

    def test_info_api_pair_futures(self) -> None:
        """``pub:info:pair:futures`` includes margin fields."""
        client = BitfinexAPI()
        frame = client.info_api_pair_futures()
        self.assertGreater(len(frame), 0)
        row = frame.iloc[0]
        self.assertIsNotNone(row["initial_margin"])
        self.assertIsNotNone(row["min_margin"])

    def test_info_api_tx_status(self) -> None:
        """``pub:info:tx:status`` lists withdrawal rail status flags."""
        client = BitfinexAPI()
        frame = client.info_api_tx_status()
        cols = BitfinexAPI.API_TX_STATUS_COLUMNS
        self.assertEqual(list(frame.columns), list(cols))
        self.assertGreater(len(frame), 0)
        bitcoin = frame.loc[frame["withdrawal_method"] == "BITCOIN"]
        self.assertFalse(bitcoin.empty)
        self.assertEqual(bitcoin.iloc[0]["deposit_status"], 1)
