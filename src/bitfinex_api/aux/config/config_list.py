"""Bitfinex ``conf/pub:list:*`` endpoints (pairs, currencies)."""
import pandas as pd

from bitfinex_api.aux.config.config_base import BitfinexAPIConfigBaseMixin
from bitfinex_api.aux.config.treatment import TreatmentPairSymbols
from bitfinex_api.exceptions import BitfinexAPINoneResponseError


class BitfinexAPIConfigListMixin(BitfinexAPIConfigBaseMixin):
    """One HTTP call per ``pub:list`` config key."""

    API_CURRENCY_LIST_COLUMNS: tuple[str, ...] = ("api_symbol",)
    """DataFrame column for ``conf/pub:list:currency`` codes."""

    API_PAIR_LIST_COLUMNS: tuple[str, ...] = (
        "instrument", "trading_prefix", "pair",
        "base_api_symbol", "quote_api_symbol",
    )
    """Columns for ``conf/pub:list:pair:*`` (``PairSymbolsContract``)."""

    API_COMPETITION_LIST_COLUMNS: tuple[str, ...] = ("competition",)
    """DataFrame column for ``conf/pub:list:competitions``."""

    def list_api_currencies(self) -> pd.DataFrame:
        """``pub:list:currency`` — platform wallet codes."""
        endpoint = "conf/pub:list:currency"
        body = self.unwrap_response(self.get(endpoint=endpoint))
        if body is None:
            raise BitfinexAPINoneResponseError(
                message="No response body from {endpoint}.",
                payload={"endpoint": endpoint})
        frame = pd.DataFrame(body, columns=self.API_CURRENCY_LIST_COLUMNS)
        return frame.sort_values("api_symbol").reset_index(drop=True)

    def list_api_margin_currencies(self) -> pd.DataFrame:
        """``pub:list:currency:margin`` — margin collateral codes."""
        endpoint = "conf/pub:list:currency:margin"
        body = self.unwrap_response(self.get(endpoint=endpoint))
        if body is None:
            raise BitfinexAPINoneResponseError(
                message="No response body from {endpoint}.",
                payload={"endpoint": endpoint})
        frame = pd.DataFrame(body, columns=self.API_CURRENCY_LIST_COLUMNS)
        return frame.sort_values("api_symbol").reset_index(drop=True)

    def list_api_pairs(self, market: str = "exchange") -> pd.DataFrame:
        """``pub:list:pair:{market}`` — tradable pairs for a market."""
        self.validate_market(market)
        endpoint = f"conf/pub:list:pair:{market}"
        body = self.unwrap_response(self.get(endpoint=endpoint))
        if body is None:
            raise BitfinexAPINoneResponseError(
                message="No response body from {endpoint}.",
                payload={"endpoint": endpoint})
        currency_codes = self.list_api_currencies()["api_symbol"].tolist()
        legs = TreatmentPairSymbols.split_pair_list(body, currency_codes)
        return legs.sort_values("pair").reset_index(drop=True)

    def list_api_competitions(self) -> pd.DataFrame:
        """``pub:list:competitions`` — active leaderboard competitions."""
        endpoint = "conf/pub:list:competitions"
        body = self.unwrap_response(self.get(endpoint=endpoint))
        if body is None:
            raise BitfinexAPINoneResponseError(
                message="No response body from {endpoint}.",
                payload={"endpoint": endpoint})
        frame = pd.DataFrame(body, columns=self.API_COMPETITION_LIST_COLUMNS)
        return frame.sort_values("competition").reset_index(drop=True)
