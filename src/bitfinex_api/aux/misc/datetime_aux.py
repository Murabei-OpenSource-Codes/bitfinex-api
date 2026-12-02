"""Datetime conversions for Bitfinex API (epoch ms and pandas timestamps)."""
import datetime
import pandas as pd
from pandas import Timestamp


def datetime_to_epoch_ms(value: datetime.datetime | Timestamp) -> int:
    """UTC epoch milliseconds for Bitfinex ``start`` / ``end`` query params.

    Args:
        value (datetime.datetime | Timestamp):
            Instant converted to UTC before scaling to milliseconds.

    Returns:
        int:
            Epoch milliseconds.
    """
    # Convert the value to a datetime.datetime object if it is a Timestamp
    # to latter extract the milliseconds.
    if isinstance(value, Timestamp):
        value = value.to_pydatetime()

    # Convert the value to UTC timezone if it is not already.
    if value.tzinfo is None:
        value = value.replace(tzinfo=datetime.timezone.utc)
    else:
        value = value.astimezone(datetime.timezone.utc)
    return int(value.timestamp() * 1000)


def epoch_ms_to_timestamp(value: int | pd.Series) -> Timestamp | pd.Series:
    """UTC pandas ``timestamp`` from Bitfinex candle ``mts`` (epoch ms)."""
    return pd.to_datetime(value, unit="ms", utc=True)
