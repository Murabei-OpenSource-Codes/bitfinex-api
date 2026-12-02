"""Bitfinex REST API client."""
from bitfinex_api.aux import (
    BitfinexAPIBaseMixin, BitfinexAPICandlesMixin, BitfinexAPIConfigMixin)


class BitfinexAPI(
        BitfinexAPIBaseMixin,
        BitfinexAPICandlesMixin,
        BitfinexAPIConfigMixin):
    """Bitfinex REST API v2 client (public endpoints and config metadata).

    Composes HTTP transport (``BitfinexAPIBaseMixin``), trade candles
    (``BitfinexAPICandlesMixin``), and ``conf`` list/map/info helpers
    (``BitfinexAPIConfigMixin``). Public calls need no credentials; signed
    private endpoints are not implemented yet.
    """
    pass
