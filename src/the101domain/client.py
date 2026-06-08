"""
101domain Python SDK
~~~~~~~~~~~~~~~~~~~~

A Python 3.10+ SDK for the `101domain Client API v1 <https://api.101domain.com/api/documentation>`_.

Basic usage::

    from the101domain import Client

    client = Client("your-bearer-token")

    balance = client.account().balance()
    print(f"Credit: {balance.credit_balance} {balance.currency}")

    page = client.domains().list(page=1, per_page=25)
    for domain in page.items:
        print(f"{domain.domain_name} — {domain.status}")

:copyright: 2026 Manny D Morales
:license: MIT
"""

from __future__ import annotations

from typing import Optional

import requests
from requests import Response

from .exceptions import (
    ApiException,
    AuthenticationException,
    ForbiddenException,
    NotFoundException,
    RateLimitException,
    ValidationException,
)
from .resources.account import AccountResource
from .resources.dns import DnsResource
from .resources.domains import DomainsResource
from .resources.products import ProductsResource
from .resources.tlds import TldsResource

_BASE_URI = "https://api.101domain.com"
_API_VERSION = "v1"
_DEFAULT_TIMEOUT = 30
_SDK_VERSION = "1.0.0"


class Client:
    """
    101domain API client.

    Args:
        token: Bearer token issued by 101domain.
        timeout: Request timeout in seconds (default: 30).
        session: Optional :class:`requests.Session` to use instead of creating a new one.
                 Useful for testing or custom transport configuration.
    """

    def __init__(
        self,
        token: str,
        timeout: int = _DEFAULT_TIMEOUT,
        session: Optional[requests.Session] = None,
    ) -> None:
        self._token = token
        self._timeout = timeout

        self._session = session or requests.Session()
        self._session.headers.update(
            {
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
                "Content-Type": "application/json",
                "User-Agent": f"mannydmorales-101domain-python-sdk/{_SDK_VERSION}",
            }
        )

        # Lazily-instantiated resources
        self._account: Optional[AccountResource] = None
        self._dns: Optional[DnsResource] = None
        self._domains: Optional[DomainsResource] = None
        self._products: Optional[ProductsResource] = None
        self._tlds: Optional[TldsResource] = None

    # ------------------------------------------------------------------
    # Resource accessors
    # ------------------------------------------------------------------

    def account(self) -> AccountResource:
        """Access account-related endpoints (e.g. balance)."""
        if self._account is None:
            self._account = AccountResource(self)
        return self._account

    def dns(self) -> DnsResource:
        """Access DNS-related endpoints (e.g. nameservers, records)."""
        if self._dns is None:
            self._dns = DnsResource(self)
        return self._dns

    def domains(self) -> DomainsResource:
        """Access domain-related endpoints (e.g. list, search, forwarding)."""
        if self._domains is None:
            self._domains = DomainsResource(self)
        return self._domains

    def products(self) -> ProductsResource:
        """Access product-related endpoints."""
        if self._products is None:
            self._products = ProductsResource(self)
        return self._products

    def tlds(self) -> TldsResource:
        """Access TLD-related endpoints (e.g. get, bulk_lookup)."""
        if self._tlds is None:
            self._tlds = TldsResource(self)
        return self._tlds

    # ------------------------------------------------------------------
    # HTTP helpers (used internally by resource classes)
    # ------------------------------------------------------------------

    def get(self, *segments: str, params: Optional[dict] = None) -> dict:
        """Perform a GET request and return the decoded JSON body."""
        return self._request("GET", self._path(*segments), params=params)

    def post(self, *segments: str, body: Optional[dict] = None) -> dict:
        """Perform a POST request and return the decoded JSON body."""
        return self._request("POST", self._path(*segments), json=body)

    def patch(self, *segments: str, body: Optional[dict] = None) -> dict:
        """Perform a PATCH request and return the decoded JSON body."""
        return self._request("PATCH", self._path(*segments), json=body)

    def delete(self, *segments: str) -> dict:
        """Perform a DELETE request and return the decoded JSON body."""
        return self._request("DELETE", self._path(*segments))

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _path(*segments: str) -> str:
        """Build a versioned URL path from path segments."""
        parts = [s for s in segments if s]
        return f"{_BASE_URI}/{_API_VERSION}/" + "/".join(parts)

    def _request(
        self,
        method: str,
        url: str,
        params: Optional[dict] = None,
        json: Optional[dict] = None,
    ) -> dict:
        # Strip None / empty values from query params
        if params:
            params = {k: v for k, v in params.items() if v is not None and v != "" and v != []}

        try:
            response: Response = self._session.request(
                method,
                url,
                params=params or None,
                json=json,
                timeout=self._timeout,
            )
            response.raise_for_status()
            return response.json()
        except requests.HTTPError as exc:
            self._handle_http_error(exc)

    def _handle_http_error(self, exc: requests.HTTPError) -> None:
        response = exc.response
        status_code: int = response.status_code

        try:
            body: dict = response.json()
        except Exception:
            body = {}

        message: str = body.get("message", "An error occurred")
        code: str = body.get("code", "UNKNOWN_ERROR")
        errors: Optional[dict] = body.get("errors")

        exception_map = {
            401: lambda: AuthenticationException(message, code, status_code, exc),
            403: lambda: ForbiddenException(message, code, status_code, exc),
            404: lambda: NotFoundException(message, code, status_code, exc),
            422: lambda: ValidationException(message, code, status_code, errors, exc),
            429: lambda: RateLimitException(message, code, status_code, exc),
        }

        factory = exception_map.get(status_code)
        if factory:
            raise factory()
        raise ApiException(message, code, status_code, exc)
