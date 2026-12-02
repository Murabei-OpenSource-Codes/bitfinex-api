"""Live tests for composed config helpers."""
import unittest

from bitfinex_api import BitfinexAPI


class TestConfigMixin(unittest.TestCase):
    """Merged list + map config calls."""

    def test_list_pair_with_info(self) -> None:
        """Exchange pairs include base and quote map metadata."""
        client = BitfinexAPI()
        frame = client.list_pair_with_info()
        self.assertIn("pair", frame.columns)
        self.assertIn("base_api_symbol", frame.columns)
        self.assertIn("quote_api_symbol", frame.columns)
        self.assertIn("base_name", frame.columns)
        self.assertIn("quote_name", frame.columns)
        self.assertGreater(len(frame), 0)
