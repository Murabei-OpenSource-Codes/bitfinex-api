"""Aggregate Bitfinex ``conf`` mixins for the HTTP client."""
import pandas as pd
from bitfinex_api.aux.config.config_info import BitfinexAPIConfigInfoMixin
from bitfinex_api.aux.config.config_list import BitfinexAPIConfigListMixin
from bitfinex_api.aux.config.config_map import BitfinexAPIConfigMapMixin


class BitfinexAPIConfigMixin(
        BitfinexAPIConfigMapMixin,
        BitfinexAPIConfigListMixin,
        BitfinexAPIConfigInfoMixin):
    """All config endpoint mixins composed for ``BitfinexAPI``."""

    def list_pair_with_info(self) -> pd.DataFrame:
        """List pairs with information from the map tables."""
        pairs = self.list_api_pairs()
        api_symbol_info = self.map_api_symbol_all()

        base_symbol_info = api_symbol_info.add_prefix("base_")
        quote_symbol_info = api_symbol_info.add_prefix("quote_")

        return pairs\
            .merge(
                base_symbol_info, on="base_api_symbol",
                how="left")\
            .merge(
                quote_symbol_info, on="quote_api_symbol",
                how="left")
