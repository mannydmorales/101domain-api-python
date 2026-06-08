from __future__ import annotations
from typing import Optional, TYPE_CHECKING
from ..models.tld import Tld

if TYPE_CHECKING:
    from ..client import Client


class TldsResource:
    """Access TLD-related API endpoints."""

    def __init__(self, client: "Client") -> None:
        self._client = client

    def get(self, tld_name: str, pricing_terms: Optional[str] = None) -> Tld:
        """
        Retrieve detailed information for a specific TLD.

        Args:
            tld_name: TLD name, with or without a leading dot (e.g. ``'.com'``, ``'net.au'``).
            pricing_terms: Comma-separated years (e.g. ``'1,5,10'``) or ``'all'``.

        Returns:
            :class:`Tld` with availability terms and pricing.
        """
        params: dict = {}
        if pricing_terms:
            params["pricing_terms"] = pricing_terms

        name = tld_name.lstrip(".")
        response = self._client.get("tlds", name, params=params)
        return Tld.from_dict(response["data"])

    def bulk_lookup(
        self,
        tlds: list[str],
        pricing_term: Optional[int] = None,
    ) -> dict:
        """
        Retrieve details for multiple TLDs in a single request (up to 50).

        Args:
            tlds: List of TLD names (up to 50).
            pricing_term: Single-year term filter (1–10).

        Returns:
            Dict with keys ``'results'`` (:class:`Tld` list) and
            ``'invalid'`` (list of unrecognised TLD strings).
        """
        body: dict = {"tlds": tlds}
        if pricing_term is not None:
            body["pricing_term"] = pricing_term

        response = self._client.post("tlds", "bulk-lookup", body=body)
        return {
            "results": [Tld.from_dict(t) for t in response["data"]],
            "invalid": response.get("invalid", []),
        }
