"""Exceptions for Bitfinex HTTP client errors."""
import requests
from typing import Any


def _format_api_error_body(response_payload: Any) -> str:
    """Human-readable error text from a parsed Bitfinex HTTP error body.

    Args:
        response_payload (Any):
            JSON body after ``response.json()`` on a failed call.

    Returns:
        str:
            Message suitable for exception templates keyed by ``error``.
    """
    if isinstance(response_payload, list) and len(response_payload) == 3:
        return str(response_payload[2])
    return str(response_payload)


class BitfinexAPIError(Exception):
    """Base exception for Bitfinex API client errors.

    Attributes:
        message (str):
            Human-readable error description.
        payload (dict):
            Optional context returned by the API or client.
    """

    def __repr__(self) -> str:
        """Return the exception representation."""
        template = "{class_name}: {message}"
        message = self.format_message()
        return template.format(
            class_name=self.__class__.__name__,
            message=message)

    def __str__(self) -> str:
        """Return the string representation of the exception."""
        return self.__repr__()

    def __init__(self, message: str, payload: dict | None = None) -> None:
        """Initialize the exception."""
        self.message = message
        if payload is None:
            payload = {}
        self.payload = payload

    def format_message(self) -> str:
        """Fill message placeholders from the payload."""
        try:
            return self.message.format(**self.payload)
        except (KeyError, IndexError, ValueError):
            return self.message

    def to_dict(self) -> dict[str, object]:
        """Serialize the exception to a dictionary."""
        message = self.format_message()
        return {
            "payload": self.payload,
            "type": self.__class__.__name__,
            "message": message}


class BitfinexAPIInvalidParametersError(BitfinexAPIError):
    """Exception for invalid parameters errors."""


class BitfinexAPIDataValidationError(BitfinexAPIError):
    """Exception for data validation errors."""


# Request-related errors
class BitfinexAPIRequestError(BitfinexAPIError):
    """Exception for a failed Bitfinex HTTP response."""

    response_status_code: list[int] | None = None
    """The HTTP status code of the response."""

    bitfinex_error_code: list[int] | None = None
    """The Bitfinex error code of the response."""

    message_template: str = "Error fetching data from {url}: {error}"
    """The message template for the exception."""

    @classmethod
    def raise_by_code(cls, response: requests.Response,
                      response_payload: list | Any | None = None) -> None:
        """Raise this exception when filters match the HTTP response.

        Args:
            response (requests.Response):
                Failed HTTP response (``response.ok`` is false).
            response_payload (list | Any | None):
                Parsed JSON body; defaults to empty list when ``None``.

        Returns:
            None:
                When status or Bitfinex code filters do not match.

        Raises:
            NotImplementedError:
                When the subclass has no status or code filters.
            cls:
                When HTTP status and Bitfinex code filters match the payload.
        """
        is_both_none = (
            cls.response_status_code is None and
            cls.bitfinex_error_code is None)
        if is_both_none:
            msg = (
                "response_status_code and bitfinex_error_code are not set. "
                "It is not possible to use raise_by_code.")
            raise NotImplementedError(msg)

        response_payload = (
            response_payload
            if response_payload is not None
            else [])

        # Check if the request status code matches the expected status codes.
        is_request_status_code = (
            (response.status_code in cls.response_status_code) or
            (cls.response_status_code is None))

        # When Bitfinex code filters are set, require a parsed code to match.
        bitfinex_error_code: int | None = None
        bitfinex_error_message: str | None = None
        is_bitfinex_error_code = cls.bitfinex_error_code is None
        if isinstance(response_payload, list) and len(response_payload) == 3:
            _, bitfinex_error_code, bitfinex_error_message = response_payload
            is_bitfinex_error_code = (
                (bitfinex_error_code in cls.bitfinex_error_code) or
                (cls.bitfinex_error_code is None))

        if is_request_status_code and is_bitfinex_error_code:
            error_payload = {
                'url': response.url,
                'bitfinex_error_message': bitfinex_error_message,
                'bitfinex_error_code': bitfinex_error_code}
            raise cls(
                message=cls.message_template,
                payload=error_payload)


class BitfinexAPIAuthenticationError(BitfinexAPIRequestError):
    """Exception for missing or invalid Bitfinex API credentials."""

    response_status_code = None
    """The HTTP status code of the response."""
    bitfinex_error_code = None
    """The Bitfinex error code of the response."""


class BitfinexAPINoneResponseError(BitfinexAPIRequestError):
    """Exception for response body containing no data."""

    response_status_code = None
    """The HTTP status code of the response."""
    bitfinex_error_code = None
    """The Bitfinex error code of the response."""


class BitfinexAPIJSONDecodeError(BitfinexAPIRequestError):
    """Exception for JSON decode errors."""

    response_status_code = None
    """The HTTP status code of the response."""
    bitfinex_error_code = None
    """The Bitfinex error code of the response."""


class BitfinexAPIBitfinexInvalidParametersError(BitfinexAPIRequestError):
    """Exception for Bitfinex invalid-parameter API errors (500 / 10020)."""

    response_status_code = [500]
    """The HTTP status code of the response."""
    bitfinex_error_code = [10020]
    """The Bitfinex error code of the response."""

    message_template: str = (
        "Invalid parameters for {url}: {bitfinex_error_message}")
    """The message template for the exception."""


class BitfinexAPITooManyRequestsError(BitfinexAPIRequestError):
    """Exception for too many requests errors."""

    response_status_code = [429]
    """The HTTP status code of the response."""
    bitfinex_error_code = [11010]
    """The Bitfinex error code of the response."""

    message_template: str = (
        "Too many requests for {url}: {bitfinex_error_message}")
    """The message template for the exception."""


class BitfinexAPIRequestTreatment:
    """Translate failed HTTP responses into typed client exceptions.

    Invoked from ``BitfinexAPIBaseMixin.get`` / ``post`` after the request
    completes and before the JSON body is returned to callers. Successful
    responses (``response.ok``) are left unchanged.

    Handling order on failure:

    1. **Fixed rules** on this class — ``401`` / ``403`` → auth; non-JSON body
       → ``BitfinexAPIJSONDecodeError``.
    2. **Pluggable rules** — ``list_custom_exceptions``: each
       ``BitfinexAPIRequestError`` subclass may raise via ``raise_by_code``
       when HTTP status and/or Bitfinex ``error.code`` match.
    3. **Generic fallback** — if nothing matched, ``BitfinexAPIRequestError``
       with the parsed JSON payload (so every non-OK response raises).

    Prefer specific subclasses in ``list_custom_exceptions`` over relying on
    the generic error when you need distinct handling (e.g. rate limits).
    """

    list_custom_exceptions = [
        BitfinexAPITooManyRequestsError,
        BitfinexAPIBitfinexInvalidParametersError,
    ]
    """``BitfinexAPIRequestError`` subclasses tried in order after auth.

    Each class implements ``raise_by_code(response, response_payload)`` and
    raises itself when its status / error-code filters match; otherwise it
    returns without raising so the next entry can run.
    """

    @classmethod
    def raise_by_code(cls, response: requests.Response) -> None:
        """Inspect ``response`` and raise when the call failed.

        Args:
            response (requests.Response):
                Raw HTTP response from ``requests``.

        Returns:
            None:
                When ``response.ok`` is true (no exception).

        Raises:
            BitfinexAPIAuthenticationError:
                HTTP ``401`` or ``403``.
            BitfinexAPIJSONDecodeError:
                Body is not valid JSON on an error status.
            BitfinexAPIRequestError:
                A matching entry in ``list_custom_exceptions``, or the
                generic fallback when the JSON error does not match any
                registered rule.
        """
        if response.ok:
            return

        if response.status_code in (401, 403):
            payload = {"url": response.url, "error": response.text}
            raise BitfinexAPIAuthenticationError(
                message="Authentication failed for {url}: {error}",
                payload=payload)

        try:
            response_payload = response.json()
        except requests.JSONDecodeError:
            response_payload = {
                "json_decode_error": True,
                "error": response.text,
                "url": response.url}
            raise BitfinexAPIJSONDecodeError(
                message="Error fetching data from {url}: {error}",
                payload=response_payload)

        for temp_exception in cls.list_custom_exceptions:
            temp_exception.raise_by_code(
                response=response, response_payload=response_payload)

        error_text = _format_api_error_body(response_payload)
        raise BitfinexAPIRequestError(
            message=BitfinexAPIRequestError.message_template,
            payload={
                "url": response.url, "error": error_text,
                "response_body": response_payload})
