from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class ProductPrice:
    """Pricing for a product at a specific term length."""

    term_months: int
    """Number of months for the term (e.g. 12 for 1 year)."""

    new: str
    """Price for new registrations."""

    renew: str
    """Price for renewals."""

    currency: str
    """Currency code (e.g. 'USD')."""

    @classmethod
    def from_dict(cls, data: dict) -> "ProductPrice":
        return cls(
            term_months=int(data["term_months"]),
            new=data["new"],
            renew=data["renew"],
            currency=data["currency"],
        )

    def to_dict(self) -> dict:
        return {
            "term_months": self.term_months,
            "new": self.new,
            "renew": self.renew,
            "currency": self.currency,
        }
