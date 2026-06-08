from __future__ import annotations
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class DomainContacts:
    """Contact IDs associated with a domain registration."""

    registrant: Optional[str] = None
    """Contact ID for the registrant."""

    admin: Optional[str] = None
    """Contact ID for the administrative contact."""

    tech: Optional[str] = None
    """Contact ID for the technical contact."""

    billing: Optional[str] = None
    """Contact ID for the billing contact."""

    @classmethod
    def from_dict(cls, data: dict) -> "DomainContacts":
        return cls(
            registrant=data.get("registrant"),
            admin=data.get("admin"),
            tech=data.get("tech"),
            billing=data.get("billing"),
        )

    def to_dict(self) -> dict:
        return {
            "registrant": self.registrant,
            "admin": self.admin,
            "tech": self.tech,
            "billing": self.billing,
        }
