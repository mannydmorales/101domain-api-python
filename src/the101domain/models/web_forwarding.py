from __future__ import annotations
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class WebForwarding:
    """Web forwarding configuration for a domain."""

    domain_name: Optional[str]
    """The domain name being forwarded."""

    destination: Optional[str]
    """The destination URL. For '301' type this is a valid URL; for 'cloak' it's the masked domain."""

    type: Optional[str]
    """Forwarding type: '301' (permanent redirect) or 'cloak' (URL masking)."""

    @classmethod
    def from_dict(cls, data: dict) -> "WebForwarding":
        return cls(
            domain_name=data.get("domain_name"),
            destination=data.get("destination"),
            type=data.get("type"),
        )

    def to_dict(self) -> dict:
        return {
            "domain_name": self.domain_name,
            "destination": self.destination,
            "type": self.type,
        }
