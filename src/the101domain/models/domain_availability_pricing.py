from __future__ import annotations
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class DomainAvailabilityPricing:
    """Pricing details for a domain availability result."""

    register: str
    """Price for registering the domain."""

    renew: str
    """Price for renewing the domain."""

    transfer: str
    """Price for transferring the domain."""

    currency: str
    """Currency code (e.g. 'USD')."""

    premium: bool
    """Whether the domain is considered premium."""

    term_years: Optional[int] = None
    """Optional term length in years, if applicable."""

    @classmethod
    def from_dict(cls, data: dict) -> "DomainAvailabilityPricing":
        return cls(
            register=data["register"],
            renew=data["renew"],
            transfer=data["transfer"],
            currency=data["currency"],
            premium=bool(data.get("premium", False)),
            term_years=int(data["term_years"]) if "term_years" in data and data["term_years"] is not None else None,
        )

    def to_dict(self) -> dict:
        return {
            "register": self.register,
            "renew": self.renew,
            "transfer": self.transfer,
            "currency": self.currency,
            "premium": self.premium,
            "term_years": self.term_years,
        }
