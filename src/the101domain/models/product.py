from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional
from .product_price import ProductPrice


@dataclass(frozen=True)
class Product:
    """A 101domain product with pricing information."""

    product_id: int
    """The product ID."""

    product_name: str
    """The product name."""

    pricing: list[ProductPrice] = field(default_factory=list)
    """Pricing information for available term lengths."""

    @classmethod
    def from_dict(cls, data: dict) -> "Product":
        return cls(
            product_id=int(data["product_id"]),
            product_name=data["product_name"],
            pricing=[ProductPrice.from_dict(p) for p in data.get("pricing", [])],
        )

    def to_dict(self) -> dict:
        return {
            "product_id": self.product_id,
            "product_name": self.product_name,
            "pricing": [p.to_dict() for p in self.pricing],
        }

    def price_for_term(self, months: int) -> Optional[ProductPrice]:
        """Return the pricing entry for the given term length in months, or None."""
        for price in self.pricing:
            if price.term_months == months:
                return price
        return None
