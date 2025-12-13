"""
Custom exceptions for Splunk SOAR REST API client.
"""

import requests


class SoarAPIError(Exception):
    """Base exception for SOAR API errors."""

    def __init__(self, message: str, response: requests.Response = None):
        self.message = message
        self.response = response
        self.status_code = response.status_code if response else None
        self.url = response.url if response else None
        super().__init__(self.message)


class SoarAuthenticationError(SoarAPIError):
    """Raised when authentication fails (401)."""

    pass


class SoarAuthorizationError(SoarAPIError):
    """Raised when authorization fails (403)."""

    pass


class SoarNotFoundError(SoarAPIError):
    """Raised when a resource is not found (404)."""

    pass


class SoarValidationError(SoarAPIError):
    """Raised when request validation fails (400)."""

    pass


class SoarServerError(SoarAPIError):
    """Raised when server error occurs (500+)."""

    pass


class SoarConnectionError(SoarAPIError):
    """Raised when connection to SOAR fails."""

    pass


class SoarTimeoutError(SoarAPIError):
    """Raised when request times out."""

    pass
