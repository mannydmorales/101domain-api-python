from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional
from .tld_price import TldPrice


@dataclass(frozen=True)
class Tld:
    """Detailed information about a top-level domain."""

    tld_name: str
    """The TLD name (e.g. 'com', 'net', 'org')."""

    punycode: Optional[str]
    """Punycode representation of the TLD, if applicable (e.g. 'xn--p1ai' for '.рф')."""

    zone: str
    """Zone/category of the TLD (e.g. 'generic', 'country-code', 'new')."""

    type: str
    """Type of the TLD (e.g. 'open', 'restricted')."""

    country: Optional[str]
    """Country associated with the TLD, if applicable (e.g. 'US' for '.us')."""

    available_terms: list[int] = field(default_factory=list)
    """Available registration terms (in years)."""

    pricing: list[TldPrice] = field(default_factory=list)
    """Pricing information for available registration terms."""

    has_requirements: bool = False
    """Whether the TLD has specific registration requirements."""

    technical_info_url: str = ""
    """URL for technical information about the TLD."""

    min_char_length: int = 2
    """Minimum character length for domain names under this TLD."""

    max_char_length: int = 63
    """Maximum character length for domain names under this TLD."""

    available_product_ids: list[int] = field(default_factory=list)
    """List of product IDs that can be used to register this TLD."""

    @classmethod
    def from_dict(cls, data: dict) -> "Tld":
        return cls(
            tld_name=data["tld_name"],
            punycode=data.get("punycode"),
            zone=data["zone"],
            type=data["type"],
            country=data.get("country"),
            available_terms=data.get("available_terms", []),
            pricing=[TldPrice.from_dict(p) for p in data.get("pricing", [])],
            has_requirements=bool(data.get("has_requirements", False)),
            technical_info_url=data.get("technical_info_url", ""),
            min_char_length=int(data.get("min_char_length", 2)),
            max_char_length=int(data.get("max_char_length", 63)),
            available_product_ids=data.get("available_product_ids", []),
        )

    def to_dict(self) -> dict:
        return {
            "tld_name": self.tld_name,
            "punycode": self.punycode,
            "zone": self.zone,
            "type": self.type,
            "country": self.country,
            "available_terms": self.available_terms,
            "pricing": [p.to_dict() for p in self.pricing],
            "has_requirements": self.has_requirements,
            "technical_info_url": self.technical_info_url,
            "min_char_length": self.min_char_length,
            "max_char_length": self.max_char_length,
            "available_product_ids": self.available_product_ids,
        }

    def price_for_term(self, years: int) -> Optional[TldPrice]:
        """Return the pricing entry for the given registration term length, or None."""
        for price in self.pricing:
            if price.term_years == years:
                return price
        return None
