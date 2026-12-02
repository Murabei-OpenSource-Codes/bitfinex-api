"""Bitfinex ``conf/pub:info:*`` endpoints."""
import pandas as pd

from bitfinex_api.aux.config.config_base import BitfinexAPIConfigBaseMixin
from bitfinex_api.exceptions import BitfinexAPINoneResponseError


class BitfinexAPIConfigInfoMixin(BitfinexAPIConfigBaseMixin):
    """One HTTP call per ``pub:info`` config key."""

    API_PAIR_INFO_COLUMNS: tuple[str, ...] = (
        "pair",
        "first_trade_ms",
        "min_order_size",
        "max_order_size",
        "initial_margin",
        "min_margin",
    )
    """DataFrame columns for ``conf/pub:info:pair`` and ``pair:futures``."""

    API_TX_STATUS_COLUMNS: tuple[str, ...] = (
        "withdrawal_method",
        "deposit_status",
        "withdrawal_status",
        "payment_id_deposit_allowed",
        "payment_id_withdrawal_allowed",
        "deposit_confirmations_required",
    )
    """DataFrame columns for ``conf/pub:info:tx:status``."""

    def info_api_pair(self) -> pd.DataFrame:
        """``pub:info:pair`` — limits and margin metadata per spot pair."""
        endpoint = "conf/pub:info:pair"
        body = self.unwrap_response(self.get(endpoint=endpoint))
        if body is None:
            raise BitfinexAPINoneResponseError(
                message="No response body from {endpoint}.",
                payload={"endpoint": endpoint})
        rows = [
            {
                "pair": pair,
                "first_trade_ms": fields[0],
                "min_order_size": fields[3],
                "max_order_size": fields[4],
                "initial_margin": fields[8] if len(fields) > 8 else None,
                "min_margin": fields[9] if len(fields) > 9 else None,
            }
            for pair, fields in body
            if isinstance(fields, list)
        ]
        frame = pd.DataFrame(rows, columns=self.API_PAIR_INFO_COLUMNS)
        return frame.sort_values("pair").reset_index(drop=True)

    def info_api_pair_futures(self) -> pd.DataFrame:
        """``pub:info:pair:futures`` — derivative pair limits and margin."""
        endpoint = "conf/pub:info:pair:futures"
        body = self.unwrap_response(self.get(endpoint=endpoint))
        if body is None:
            raise BitfinexAPINoneResponseError(
                message="No response body from {endpoint}.",
                payload={"endpoint": endpoint})
        rows = [
            {
                "pair": pair,
                "first_trade_ms": fields[0],
                "min_order_size": fields[3],
                "max_order_size": fields[4],
                "initial_margin": fields[8],
                "min_margin": fields[9],
            }
            for pair, fields in body
            if isinstance(fields, list) and len(fields) >= 10
        ]
        frame = pd.DataFrame(rows, columns=self.API_PAIR_INFO_COLUMNS)
        return frame.sort_values("pair").reset_index(drop=True)

    def info_api_tx_status(self) -> pd.DataFrame:
        """``pub:info:tx:status`` — deposit/withdrawal status per rail."""
        endpoint = "conf/pub:info:tx:status"
        body = self.unwrap_response(self.get(endpoint=endpoint))
        if body is None:
            raise BitfinexAPINoneResponseError(
                message="No response body from {endpoint}.",
                payload={"endpoint": endpoint})
        rows = [
            {
                "withdrawal_method": row[0],
                "deposit_status": row[1],
                "withdrawal_status": row[2],
                "payment_id_deposit_allowed": row[7],
                "payment_id_withdrawal_allowed": row[8],
                "deposit_confirmations_required": row[11],
            }
            for row in body
            if isinstance(row, list) and len(row) >= 12
        ]
        frame = pd.DataFrame(rows, columns=self.API_TX_STATUS_COLUMNS)
        return frame.sort_values("withdrawal_method").reset_index(drop=True)
