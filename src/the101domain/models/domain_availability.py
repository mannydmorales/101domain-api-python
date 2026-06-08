from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional
from .domain_availability_pricing import DomainAvailabilityPricing


@dataclass(frozen=True)
class DomainAvailability:
    """Availability and pricing information for a domain name."""

    domain_name: str
    """The full domain name (e.g. 'example.com')."""

    extension: str
    """The domain extension (e.g. 'com', 'net')."""

    available: bool
    """Whether the domain is available for registration."""

    pricing: Optional[list[DomainAvailabilityPricing]] = None
    """Pricing information for the domain, if available."""

    @classmethod
    def from_dict(cls, data: dict) -> "DomainAvailability":
        pricing = None
        if isinstance(data.get("pricing"), list):
            pricing = [DomainAvailabilityPricing.from_dict(p) for p in data["pricing"]]

        return cls(
            domain_name=data["domain_name"],
            extension=data.get("extension") or data.get("tld") or "",
            available=bool(data["available"]),
            pricing=pricing,
        )

    def to_dict(self) -> dict:
        return {
            "domain_name": self.domain_name,
            "extension": self.extension,
            "available": self.available,
            "pricing": [p.to_dict() for p in self.pricing] if self.pricing else None,
        }

    def first_price(self) -> Optional[DomainAvailabilityPricing]:
        """Return the first pricing entry, or None if unavailable."""
        return self.pricing[0] if self.pricing else None

    def is_available(self) -> bool:
        """Return True if the domain is available for registration."""
        return self.available
