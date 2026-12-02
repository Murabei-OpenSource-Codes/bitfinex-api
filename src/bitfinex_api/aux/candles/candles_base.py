# """Shared helpers for Bitfinex candle ``/hist`` endpoints."""
# import datetime
# import re
# from typing import Any

# from bitfinex_api.exceptions import BitfinexAPIError, BitfinexAPIRequestError

# ENDPOINT_CANDLES = "candles"
# CANDLE_HIST_MAX_LIMIT = 10000

# _BITFINEX_PERIOD_RE = re.compile(r"^(\d+)([mDhWM])$")


# def build_hist_query_params(
#         start_ms: int | None = None,
#         end_ms: int | None = None,
#         limit: int | None = None,
#         sort: int | None = None) -> dict | None:
#     """Build query string for Bitfinex ``/hist`` endpoints."""
#     params: dict[str, int] = {}
#     if start_ms is not None:
#         params["start"] = start_ms
#     if end_ms is not None:
#         params["end"] = end_ms
#     if limit is not None:
#         params["limit"] = limit
#     if sort is not None:
#         params["sort"] = sort
#     return params or None


# def bitfinex_candle_period_to_ms(period: str) -> int:
#     """Map a Bitfinex candle period string to bar length in milliseconds."""
#     text = (period or "").strip()
#     match = _BITFINEX_PERIOD_RE.match(text)
#     if not match:
#         msg = "Unsupported Bitfinex candle period: {period}"
#         raise BitfinexAPIError(
#             message=msg,
#             payload={"period": text})
#     count = int(match.group(1))
#     unit = match.group(2)
#     if unit == "m":
#         return count * 60_000
#     if unit == "h":
#         return count * 3_600_000
#     if unit == "D":
#         return count * 86_400_000
#     if unit == "W":
#         return count * 7 * 86_400_000
#     return count * 30 * 86_400_000


# class BitfinexAPICandlesBaseMixin:
#     """Candle error checks and response envelopes."""

#     def _utc_now_iso(self) -> str:
#         """Current UTC timestamp for ``collected_at``."""
#         return datetime.datetime.now(
#             datetime.timezone.utc).isoformat()

#     def _raise_api_body_error(
#             self,
#             body: Any,
#             *,
#             path: str,
#             symbol: str | None) -> None:
#         """Raise when the JSON body carries a Bitfinex error field."""
#         if not isinstance(body, dict) or not body.get("error"):
#             return
#         raise BitfinexAPIRequestError(
#             message="Bitfinex API error for path={path}: {error}",
#             payload={
#                 "path": path,
#                 "par": symbol,
#                 "error": body.get("error"),
#             })

#     def _candle_envelope(
#             self,
#             symbol: str,
#             body: Any,
#             collected_at: str,
#     ) -> dict[str, Any]:
#         """Standard candle response wrapper."""
#         return {
#             "par": symbol,
#             "endpoint": ENDPOINT_CANDLES,
#             "collected_at": collected_at,
#             "body": body,
#         }
