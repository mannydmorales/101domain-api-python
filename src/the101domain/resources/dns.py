from __future__ import annotations
from typing import Optional, TYPE_CHECKING
from ..models.dns_record import DnsRecord

if TYPE_CHECKING:
    from ..client import Client


class DnsResource:
    """Access DNS-related API endpoints."""

    def __init__(self, client: "Client") -> None:
        self._client = client

    def nameservers(self, domain_name: str) -> list[str]:
        """
        Retrieve the current authoritative nameservers for a domain.

        Requires: ``dns_read`` or ``dns_write`` scope.

        Args:
            domain_name: The domain name to retrieve nameservers for.

        Returns:
            List of nameserver hostnames.
        """
        response = self._client.get("dns", domain_name, "nameservers")
        return response["data"]

    def records(
        self,
        domain_name: str,
        type: Optional[str] = None,
        name: Optional[str] = None,
    ) -> list[DnsRecord]:
        """
        Retrieve all DNS records for a domain (domain must use 101domain nameservers).

        Requires: ``dns_read`` or ``dns_write`` scope.

        Args:
            domain_name: The domain name to retrieve records for.
            type: Optional filter by record type (e.g. 'A', 'CNAME', 'MX', 'TXT').
            name: Optional filter by host/subdomain name (e.g. 'www', '@', 'mail').

        Returns:
            List of :class:`DnsRecord` objects.
        """
        params: dict = {}
        if type is not None:
            params["type"] = type
        if name is not None:
            params["name"] = name

        response = self._client.get("dns", domain_name, "records", params=params)
        return [DnsRecord.from_dict(r) for r in response["data"]]
