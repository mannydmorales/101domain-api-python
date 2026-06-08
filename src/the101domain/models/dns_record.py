from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class DnsRecord:
    """A single DNS record."""

    name: str
    """Host/subdomain name (e.g. 'www', '@')."""

    type: str
    """Record type (A, CNAME, MX, TXT, …)."""

    ttl: str
    """Time-to-live in seconds."""

    value: str
    """Destination/target value of the record."""

    @classmethod
    def from_dict(cls, data: dict) -> "DnsRecord":
        return cls(
            name=data["name"],
            type=data["type"],
            ttl=data["ttl"],
            value=data["value"],
        )

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "type": self.type,
            "ttl": self.ttl,
            "value": self.value,
        }
