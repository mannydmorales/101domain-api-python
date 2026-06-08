"""
Exceptions raised by the 101domain Python SDK.

All exceptions extend ApiException, which is a RuntimeError subclass.
"""

from __future__ import annotations

from typing import Optional


class ApiException(RuntimeError):
    """Base exception for all 101domain API errors."""

    def __init__(
        self,
        message: str,
        api_code: str,
        status_code: int,
        previous: Optional[Exception] = None,
    ) -> None:
        super().__init__(message)
        self._api_code = api_code
        self._status_code = status_code
        self.__cause__ = previous

    @property
    def status_code(self) -> int:
        """The HTTP status code returned by the API."""
        return self._status_code

    @property
    def api_code(self) -> str:
        """The machine-readable error code returned by the API (e.g. 'NOT_FOUND')."""
        return self._api_code


class AuthenticationException(ApiException):
    """Raised when the bearer token is missing, invalid, or expired (HTTP 401)."""


class ForbiddenException(ApiException):
    """Raised when the token lacks the required scope (HTTP 403)."""


class NotFoundException(ApiException):
    """Raised when the requested resource does not exist (HTTP 404)."""


class ValidationException(ApiException):
    """Raised when the API returns a validation error (HTTP 422)."""

    def __init__(
        self,
        message: str,
        api_code: str,
        status_code: int,
        errors: Optional[dict[str, list[str]]] = None,
        previous: Optional[Exception] = None,
    ) -> None:
        super().__init__(message, api_code, status_code, previous)
        self._errors = errors

    @property
    def errors(self) -> Optional[dict[str, list[str]]]:
        """Field-level validation errors returned by the API."""
        return self._errors


class RateLimitException(ApiException):
    """Raised when the API rate limit is exceeded (HTTP 429)."""
