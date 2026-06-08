from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class TldPrice:
    """Pricing for a TLD at a specific registration term."""

    term_years: int
    """Number of years for the registration term (e.g. 1, 2, 5)."""

    register: str
    """Price for registering the domain."""

    renew: str
    """Price for renewing the domain."""

    transfer: str
    """Price for transferring the domain."""

    currency: str
    """Currency code (e.g. 'USD')."""

    @classmethod
    def from_dict(cls, data: dict) -> "TldPrice":
        return cls(
            term_years=int(data["term_years"]),
            register=data["register"],
            renew=data["renew"],
            transfer=data["transfer"],
            currency=data["currency"],
        )

    def to_dict(self) -> dict:
        return {
            "term_years": self.term_years,
            "register": self.register,
            "renew": self.renew,
            "transfer": self.transfer,
            "currency": self.currency,
        }
