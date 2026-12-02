"""Bitfinex public candle history endpoints."""
import datetime
import pandas as pd
from pandas import Timestamp
from operator import itemgetter
from loguru import logger

# Local imports
from bitfinex_api.aux.misc import (
    datetime_to_epoch_ms, epoch_ms_to_timestamp)
from bitfinex_api.exceptions import (
    BitfinexAPIInvalidParametersError)


class BitfinexAPICandlesMixin:
    """Fetch trade candles from Bitfinex REST API v2."""

    TRADING_PAIR_SYMBOL_TEMPLATE = "t{base_symbol}{quote_symbol}"
    """REST pair prefix for candle ``trade:{period}:{symbol}`` paths."""

    AVAILABLE_CANDLE_PERIODS = [
        "1m", "5m", "15m", "30m", "1h", "3h", "6h", "12h", "1D", "1W",
        "14D", "1M"]
    """Available candle aggregation periods."""

    CANDLE_RESPONSE_COLUMNS = [
        "mts", "open", "close", "high", "low", "volume",]
    """Columns in the candle response."""

    CANDLE_COLUMNS = [
        "time", "open", "close", "high", "low", "volume",]
    """Columns in the candle response."""

    def validate_time_args(self, start_delta: datetime.timedelta | None,
                           start_datetime: Timestamp | datetime.datetime | str | None, # NOQA
                           end_datetime: Timestamp | datetime.datetime | str | None
                           ) -> dict[str, datetime.datetime]: # NOQA
        """Resolve and validate candle window datetimes (UTC)."""
        # Validate the time arguments
        if start_delta is not None and start_datetime is not None:
            message = (
                "Only one of start_delta or start_datetime can be provided. "
                "start_delta [{start_delta}]; "
                "start_datetime [{start_datetime}]")
            raise BitfinexAPIInvalidParametersError(
                message=message,
                payload={
                    "start_delta": start_delta,
                    "start_datetime": start_datetime})
        if start_delta is None and start_datetime is None:
            message = (
                "One of start_delta or start_datetime must be provided.")
            raise BitfinexAPIInvalidParametersError(message=message)

        # If time are passed as strings, convert them to pandas Timestamps
        if isinstance(start_datetime, str):
            start_datetime = pd.to_datetime(start_datetime)
        if isinstance(end_datetime, str):
            end_datetime = pd.to_datetime(end_datetime)

        if start_datetime is None:
            start_datetime = (
                datetime.datetime.now(datetime.timezone.utc) - start_delta)
        if end_datetime is None:
            end_datetime = datetime.datetime.now(datetime.timezone.utc)

        # Convert the time arguments to epoch milliseconds, as it is
        # used by Bitfinex API.
        return {
            "start_datetime": datetime_to_epoch_ms(start_datetime),
            "end_datetime": datetime_to_epoch_ms(end_datetime),
        }

    def validate_period(self, period: str) -> str:
        """Validate the candle period."""
        if period not in self.AVAILABLE_CANDLE_PERIODS:
            message = (
                "Invalid candle period [{period}]. Must be one of: "
                "{available_periods}")
            raise BitfinexAPIInvalidParametersError(
                message=message,
                payload={
                    "period": period,
                    "available_periods": self.AVAILABLE_CANDLE_PERIODS})
        return period

    def get_trade_candles(self, base_symbol: str, quote_symbol: str,
                          period: str = "1h",
                          start_delta: datetime.timedelta | None = None,
                          start_datetime: datetime.datetime | str | None = None, # NOQA
                          end_datetime: datetime.datetime | str | None = None,
                          limit: int = 10000) -> pd.DataFrame:
        """Fetch trade candles for a trading pair over a time window."""
        path_template = "candles/trade:{period}:{symbol}/hist"

        # Validate and correct the time arguments
        time_args = self.validate_time_args(
            start_delta=start_delta,
            start_datetime=start_datetime,
            end_datetime=end_datetime)
        start_ms, end_ms = itemgetter(
            "start_datetime", "end_datetime")(time_args)
        period = self.validate_period(period=period)

        # Build the request parameters
        trading_symbol = self.TRADING_PAIR_SYMBOL_TEMPLATE\
            .format(base_symbol=base_symbol, quote_symbol=quote_symbol)
        path = path_template.format(
            period=period, symbol=trading_symbol)

        return self._fetch_candles_paginated(
            path=path, start_ms=start_ms,
            end_ms=end_ms, limit=limit)

    def _fetch_candles_paginated(self, path: str,
                                 start_ms: int, end_ms: int, limit: int,
                                 ) -> pd.DataFrame:
        """Fetch all candle bars between ``start_ms`` and ``end_ms``."""
        all_candles: list = []
        cursor = start_ms
        i_pages = 0
        while cursor <= end_ms:
            body = self.get(
                endpoint=path,
                query_params={
                    "sort": 1, "start": cursor,
                    "end": end_ms, "limit": limit})

            # If the body is empty, break the loop
            if len(body) == 0:
                break

            pd_body = pd.DataFrame(
                body, columns=self.CANDLE_RESPONSE_COLUMNS)
            all_candles.append(pd_body)

            # Check if it passed the end_ms, if so, break the loop
            cursor = int(pd_body["mts"].max() + 1)
            if end_ms < cursor:
                all_candles.append(pd_body)
                break

            last_call_dt = datetime.datetime.fromtimestamp(
                cursor / 1000, tz=datetime.timezone.utc).isoformat()
            msg = (
                "Page [{i_pages}] of [{path}]: last time [{last_call_dt}] "
                "collected [{n}] candles")
            logger.info(
                msg, i_pages=i_pages, path=path, last_call_dt=last_call_dt,
                n=len(pd_body))
            i_pages = i_pages + 1

        frames = [frame for frame in all_candles if not frame.empty]
        if len(frames) == 0:
            return pd.DataFrame(columns=self.CANDLE_COLUMNS)

        # Remove candles after the end_ms
        all_data = pd.concat(frames, ignore_index=True)
        is_after_end_ms = end_ms < all_data["mts"]
        all_data = all_data.loc[~is_after_end_ms, :].reset_index(drop=True)

        # Convert the mts to a timestamp
        all_data["time"] = epoch_ms_to_timestamp(all_data["mts"])

        # Return the data in the correct columns
        return all_data.loc[:, self.CANDLE_COLUMNS]
