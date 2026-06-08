from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional
from .domain_contacts import DomainContacts
from .web_forwarding import WebForwarding


@dataclass(frozen=True)
class Domain:
    """Detailed information about a registered domain."""

    id: Optional[str]
    """Unique identifier for the domain."""

    domain_name: Optional[str]
    """The full domain name (e.g. 'example.com')."""

    extension: Optional[str]
    """The domain extension (e.g. 'com', 'net')."""

    status: Optional[str]
    """Current status of the domain (e.g. 'ACTIVE', 'EXPIRED')."""

    status_note: Optional[str]
    """Additional notes about the domain's status."""

    registry_statuses: list[str] = field(default_factory=list)
    """List of registry statuses for the domain."""

    created_at: Optional[str] = None
    """ISO 8601 timestamp of when the domain was created."""

    registered_at: Optional[str] = None
    """ISO 8601 timestamp of when the domain was registered."""

    expires_at: Optional[str] = None
    """ISO 8601 timestamp of when the domain expires."""

    nameservers: list[str] = field(default_factory=list)
    """List of nameservers associated with the domain."""

    auto_renew: bool = False
    """Whether auto-renewal is enabled for the domain."""

    product_ids: list[int] = field(default_factory=list)
    """List of product IDs associated with the domain."""

    web_forwarding: Optional[WebForwarding] = None
    """Web forwarding settings for the domain, if any."""

    contacts: DomainContacts = field(default_factory=DomainContacts)
    """Contact information for the domain."""

    @classmethod
    def from_dict(cls, data: dict) -> "Domain":
        raw_wf = data.get("web_forwarding")
        wf = (
            WebForwarding.from_dict(raw_wf)
            if isinstance(raw_wf, dict) and any(v is not None for v in raw_wf.values())
            else None
        )

        return cls(
            id=data.get("id"),
            domain_name=data.get("domain_name"),
            extension=data.get("extension"),
            status=data.get("status"),
            status_note=data.get("status_note"),
            registry_statuses=data.get("registry_statuses", []),
            created_at=data.get("created_at"),
            registered_at=data.get("registered_at"),
            expires_at=data.get("expires_at"),
            nameservers=data.get("nameservers", []),
            auto_renew=bool(data.get("auto_renew", False)),
            product_ids=data.get("product_ids", []),
            web_forwarding=wf,
            contacts=DomainContacts.from_dict(data.get("contacts", {})),
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "domain_name": self.domain_name,
            "extension": self.extension,
            "status": self.status,
            "status_note": self.status_note,
            "registry_statuses": self.registry_statuses,
            "created_at": self.created_at,
            "registered_at": self.registered_at,
            "expires_at": self.expires_at,
            "nameservers": self.nameservers,
            "auto_renew": self.auto_renew,
            "product_ids": self.product_ids,
            "web_forwarding": self.web_forwarding.to_dict() if self.web_forwarding else None,
            "contacts": self.contacts.to_dict(),
        }

    def is_active(self) -> bool:
        """Return True if the domain status is ACTIVE."""
        return self.status == "ACTIVE"

    def is_expired(self) -> bool:
        """Return True if the domain status is EXPIRED."""
        return self.status == "EXPIRED"

    def is_transferring(self) -> bool:
        """Return True if the domain is currently in a transfer process."""
        return bool(self.status and self.status.startswith("XFER"))
