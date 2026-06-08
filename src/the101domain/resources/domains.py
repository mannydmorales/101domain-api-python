from __future__ import annotations
from typing import Optional, TYPE_CHECKING
from ..models.domain import Domain
from ..models.domain_availability import DomainAvailability
from ..models.paginated_result import PaginatedResult
from ..models.web_forwarding import WebForwarding

if TYPE_CHECKING:
    from ..client import Client


class DomainsResource:
    """Access domain-related API endpoints."""

    def __init__(self, client: "Client") -> None:
        self._client = client

    # ------------------------------------------------------------------
    # Domain listing / retrieval
    # ------------------------------------------------------------------

    def list(
        self,
        page: int = 1,
        per_page: int = 10,
        search: Optional[str] = None,
        status: Optional[list[str]] = None,
        nameservers: Optional[list[str]] = None,
        expires_from: Optional[str] = None,
        expires_to: Optional[str] = None,
    ) -> PaginatedResult[Domain]:
        """
        Retrieve a paginated list of domains in the account portfolio.

        Requires: ``domains_read`` or ``domains_write`` scope.

        Args:
            page: Page number (1-based).
            per_page: Results per page (max 50).
            search: Filter by domain name or TLD.
            status: Filter by one or more status values (e.g. ``['ACTIVE', 'EXPIRED']``).
            nameservers: Filter by nameserver hostnames.
            expires_from: Filter domains expiring on or after this date (YYYY-MM-DD).
            expires_to: Filter domains expiring on or before this date (YYYY-MM-DD).

        Returns:
            :class:`PaginatedResult` of :class:`Domain` objects.
        """
        params: dict = {"page": page, "per_page": per_page}
        if search:
            params["search"] = search
        if status:
            params["status"] = ",".join(status)
        if nameservers:
            params["nameservers"] = ",".join(nameservers)
        if expires_from:
            params["expires_from"] = expires_from
        if expires_to:
            params["expires_to"] = expires_to

        response = self._client.get("domains", params=params)
        pagination = response["meta"]["pagination"]
        items = [Domain.from_dict(d) for d in response["data"]]

        return PaginatedResult(
            items=items,
            total=pagination["total"],
            current_page=pagination["current_page"],
            per_page=pagination["per_page"],
            total_pages=pagination["total_pages"],
        )

    def get(self, domain_name: str) -> Domain:
        """
        Retrieve detailed information for a single domain.

        Requires: ``domains_read`` or ``domains_write`` scope.

        Args:
            domain_name: The domain name to retrieve (e.g. 'example.com').

        Returns:
            :class:`Domain` with registration details, status, nameservers, and expiry.
        """
        response = self._client.get("domains", domain_name)
        return Domain.from_dict(response["data"])

    # ------------------------------------------------------------------
    # Availability / search
    # ------------------------------------------------------------------

    def search(
        self,
        domain_name: str,
        pricing_terms: Optional[str] = None,
    ) -> DomainAvailability:
        """
        Check availability and pricing for a single domain name.

        Args:
            domain_name: The domain name to check (e.g. 'example.com').
            pricing_terms: Optional filter for pricing terms (e.g. ``'1,5,10'`` or ``'all'``).

        Returns:
            :class:`DomainAvailability` with availability status and pricing.
        """
        params: dict = {"domain_name": domain_name}
        if pricing_terms:
            params["pricing_terms"] = pricing_terms

        response = self._client.get("domains", "search", params=params)
        return DomainAvailability.from_dict(response["data"])

    def bulk_search(
        self,
        domains: list[str],
        pricing_term: Optional[int] = None,
    ) -> dict:
        """
        Check availability and pricing for up to 50 domain names in a single request.

        Args:
            domains: Up to 50 domain names to check.
            pricing_term: Optional single-year term filter (1–10).

        Returns:
            Dict with keys ``'results'`` (:class:`DomainAvailability` list) and
            ``'invalid'`` (list of unrecognised domain strings).
        """
        body: dict = {"domains": domains}
        if pricing_term is not None:
            body["pricing_term"] = pricing_term

        response = self._client.post("domains", "bulk-search", body=body)
        return {
            "results": [DomainAvailability.from_dict(d) for d in response["data"]],
            "invalid": response.get("invalid", []),
        }

    # ------------------------------------------------------------------
    # Web forwarding
    # ------------------------------------------------------------------

    def get_forwarding(self, domain_name: str) -> WebForwarding:
        """
        Retrieve the web forwarding configuration for a domain.

        Requires: ``domains_read`` or ``domains_write`` scope.

        Args:
            domain_name: The domain name to retrieve forwarding config for.

        Returns:
            :class:`WebForwarding` configuration.
        """
        response = self._client.get("domains", domain_name, "forwarding")
        return WebForwarding.from_dict(response["data"])

    def add_forwarding(
        self,
        domain_name: str,
        destination: str,
        type: str = "301",
    ) -> WebForwarding:
        """
        Add web forwarding for a domain.

        Requires: ``domains_write`` scope.

        Args:
            domain_name: The domain name to configure forwarding for.
            destination: Target URL (must start with ``http://`` or ``https://``).
            type: Forwarding type — ``'301'`` (permanent redirect) or ``'cloak'`` (URL masking).

        Returns:
            Newly created :class:`WebForwarding` configuration.
        """
        response = self._client.post(
            "domains", domain_name, "forwarding",
            body={"destination": destination, "type": type},
        )
        return WebForwarding.from_dict(response["data"])

    def update_forwarding(
        self,
        domain_name: str,
        destination: Optional[str] = None,
        type: Optional[str] = None,
    ) -> WebForwarding:
        """
        Update an existing web forwarding configuration.

        Requires: ``domains_write`` scope. At least one of *destination* or *type* must be provided.

        Args:
            domain_name: The domain name whose forwarding to update.
            destination: New target URL (must start with ``http://`` or ``https://``).
            type: New forwarding type (``'301'`` or ``'cloak'``).

        Returns:
            Updated :class:`WebForwarding` configuration.
        """
        body = {k: v for k, v in {"destination": destination, "type": type}.items() if v is not None}
        response = self._client.patch("domains", domain_name, "forwarding", body=body)
        return WebForwarding.from_dict(response["data"])

    def remove_forwarding(self, domain_name: str) -> bool:
        """
        Remove web forwarding from a domain.

        Requires: ``domains_write`` scope.

        Args:
            domain_name: The domain name to remove forwarding from.

        Returns:
            ``True`` if successfully removed.
        """
        response = self._client.delete("domains", domain_name, "forwarding")
        return response.get("status") == "success"
