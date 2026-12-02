"""Bitfinex REST API HTTP client base."""
import requests
from typing import Any
from loguru import logger
from urllib.parse import urljoin
from tenacity import (
    RetryCallState, retry, retry_if_exception_type, stop_after_attempt)
from tenacity.wait import wait_base


# Local imports
from bitfinex_api.config import (
    BITFINEX__PROXY_URL, BITFINEX__REQUEST_MAX_ATTEMPTS,
    BITFINEX__REQUEST_RATE_LIMIT_RETRY_WAIT, BITFINEX__REQUEST_RETRY_MIN_WAIT,
    BITFINEX__REQUEST_TIMEOUT)
from bitfinex_api.exceptions import (
    BitfinexAPIAuthenticationError, BitfinexAPIRequestTreatment,
    BitfinexAPITooManyRequestsError)


RETRY_ERRORS = (
    requests.ConnectionError,
    requests.Timeout,
    BitfinexAPITooManyRequestsError,
)
"""Exception types that trigger a retried HTTP call."""


class _WaitByExceptionType(wait_base):
    """Network errors use short backoff; rate limits use env wait."""

    def __call__(self, retry_state: RetryCallState) -> float:
        outcome = retry_state.outcome
        if outcome is not None and outcome.failed:
            exc = outcome.exception()
            if isinstance(exc, BitfinexAPITooManyRequestsError):
                return BITFINEX__REQUEST_RATE_LIMIT_RETRY_WAIT
        return BITFINEX__REQUEST_RETRY_MIN_WAIT


def _log_retry_before_sleep(retry_state: RetryCallState) -> None:
    """Log a failure before sleeping for the next attempt."""
    outcome = retry_state.outcome
    if outcome is None or not outcome.failed:
        return
    exc = outcome.exception()
    fn_name = retry_state.fn.__name__
    if isinstance(exc, BitfinexAPITooManyRequestsError):
        wait_s = BITFINEX__REQUEST_RATE_LIMIT_RETRY_WAIT
        reason = "rate limit"
    else:
        wait_s = BITFINEX__REQUEST_RETRY_MIN_WAIT
        reason = "network"
    msg = (
        "Bitfinex API {fn_name} failed ({reason}, {error_type}): {error}. "
        "Attempt {attempt}/{max_attempts}, sleeping {wait_s}s")
    logger.warning(
        msg, fn_name=fn_name, reason=reason, error_type=type(exc).__name__,
        error=exc, attempt=retry_state.attempt_number,
        max_attempts=BITFINEX__REQUEST_MAX_ATTEMPTS, wait_s=wait_s)


_RETRY_ON_NETWORK = retry(
    retry=retry_if_exception_type(RETRY_ERRORS),
    stop=stop_after_attempt(BITFINEX__REQUEST_MAX_ATTEMPTS),
    wait=_WaitByExceptionType(),
    reraise=True,
    before_sleep=_log_retry_before_sleep,
)


class BitfinexAPIBaseMixin:
    """HTTP session and low-level methods for Bitfinex API v2."""

    PUBLIC_BASE_URL = "https://api-pub.bitfinex.com/v2/"
    """Base URL for public Bitfinex endpoints."""

    AUTH_BASE_URL = "https://api.bitfinex.com/v2/"
    """Base URL for authenticated Bitfinex endpoints."""

    _api_key = None
    """Bitfinex API key for authenticated endpoints."""

    _api_secret = None
    """Bitfinex API secret for authenticated endpoints."""

    def __init__(self, api_key: str | None = None,
                 api_secret: str | None = None) -> None:
        """Open a requests session for Bitfinex calls.

        Args:
            api_key (str | None):
                Bitfinex API key for authenticated endpoints.
            api_secret (str | None):
                Bitfinex API secret for authenticated endpoints.
        """
        self._api_key = api_key
        self._api_secret = api_secret

        proxies = None
        if BITFINEX__PROXY_URL is not None:
            proxies = {
                "http": BITFINEX__PROXY_URL,
                "https": BITFINEX__PROXY_URL}

        self.session = requests.Session()
        if proxies is not None:
            self.session.proxies.update(proxies)

    def build_headers(self) -> dict[str, str]:
        """Build default request headers."""
        return {"accept": "application/json"}

    def get_base_url(self, authenticated: bool) -> str:
        """Resolve the REST host for public or authenticated calls.

        Args:
            authenticated (bool):
                When True, credentials must be configured on the client.

        Returns:
            str:
                Base URL ending with ``/v2/``.

        Raises:
            BitfinexAPIAuthenticationError:
                When ``authenticated`` is True and API key or secret is
                missing.
            NotImplementedError:
                When credentials are set but v2 request signing is not
                implemented yet.
        """
        if not authenticated:
            return self.PUBLIC_BASE_URL

        is_auth_not_set = (
            self._api_key is None or self._api_secret is None)
        if is_auth_not_set:
            msg = (
                "Authentication is required but API key and secret "
                "are not set.")
            raise BitfinexAPIAuthenticationError(message=msg)

        msg = (
            "Authenticated Bitfinex API v2 requests are not implemented; "
            "request signing is required.")
        raise NotImplementedError(msg)
        # return self.AUTH_BASE_URL

    @_RETRY_ON_NETWORK
    def get(self, endpoint: str, query_params: dict | None = None,
            authenticated: bool = False) -> Any:
        """Send a GET request and return the JSON body.

        Args:
            endpoint (str):
                Path joined onto the base URL.
            query_params (dict | None):
                Query string parameters.
            authenticated (bool):
                When True, raise until v2 request signing is implemented.

        Returns:
            Any:
                Parsed JSON body (object or array).

        Raises:
            BitfinexAPIAuthenticationError:
                When ``authenticated`` is True and credentials are missing.
            NotImplementedError:
                When ``authenticated`` is True and signing is not implemented.
            BitfinexAPIJSONDecodeError:
                Error body is not JSON.
            BitfinexAPITooManyRequestsError:
                Rate limit (HTTP 429 / Bitfinex code 11010).
            BitfinexAPIBitfinexInvalidParametersError:
                Invalid parameters (HTTP 500 / code 10020).
            BitfinexAPIRequestError:
                Other non-success HTTP responses.
        """
        base = self.get_base_url(authenticated=authenticated)
        request_url = urljoin(base, endpoint)
        headers = self.build_headers()

        response = self.session.get(
            url=request_url, params=query_params,
            headers=headers, timeout=BITFINEX__REQUEST_TIMEOUT)

        # Raise an exception if the response status, using the Bitfinex
        # return to raise the appropriate exception
        BitfinexAPIRequestTreatment.raise_by_code(response=response)
        return response.json()

    @_RETRY_ON_NETWORK
    def post(self, endpoint: str, query_params: dict | None = None,
             data: dict | None = None, authenticated: bool = False) -> Any:
        """Send a POST request and return the JSON body.

        Args:
            endpoint (str):
                Path joined onto the base URL.
            query_params (dict | None):
                Query string parameters.
            data (dict | None):
                JSON request body.
            authenticated (bool):
                When True, raise until v2 request signing is implemented.

        Returns:
            Any:
                Parsed JSON body (object or array).

        Raises:
            BitfinexAPIAuthenticationError:
                When ``authenticated`` is True and credentials are missing.
            NotImplementedError:
                When ``authenticated`` is True and signing is not implemented.
            BitfinexAPIJSONDecodeError:
                Error body is not JSON.
            BitfinexAPITooManyRequestsError:
                Rate limit (HTTP 429 / Bitfinex code 11010).
            BitfinexAPIBitfinexInvalidParametersError:
                Invalid parameters (HTTP 500 / code 10020).
            BitfinexAPIRequestError:
                Other non-success HTTP responses.
        """
        base = self.get_base_url(authenticated=authenticated)
        request_url = urljoin(base, endpoint)
        headers = self.build_headers()

        response = self.session.post(
            url=request_url,
            params=query_params,
            json=data,
            headers=headers,
            timeout=BITFINEX__REQUEST_TIMEOUT)

        # Raise an exception if the response status, using the Bitfinex
        # return to raise the appropriate exception
        BitfinexAPIRequestTreatment.raise_by_code(response=response)
        return response.json()
