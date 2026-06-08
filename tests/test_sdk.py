"""
Tests for the 101domain Python SDK.

Run with:  pytest tests/
"""

from __future__ import annotations

import json
import pytest
import responses as rsps
from requests import Session

from the101domain import (
    Client,
    AccountBalance,
    DnsRecord,
    Domain,
    DomainAvailability,
    DomainAvailabilityPricing,
    DomainContacts,
    PaginatedResult,
    Product,
    ProductPrice,
    Tld,
    TldPrice,
    WebForwarding,
    AuthenticationException,
    ForbiddenException,
    NotFoundException,
    RateLimitException,
    ValidationException,
    ApiException,
)

BASE = "https://api.101domain.com/v1"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _client() -> Client:
    return Client("test-token")


def _ok(data, **extra):
    return {"status": "success", "data": data, **extra}


# ---------------------------------------------------------------------------
# Model unit tests
# ---------------------------------------------------------------------------

class TestAccountBalance:
    def test_from_dict(self):
        b = AccountBalance.from_dict({"amount_due": "10.00", "credit_balance": "50.00", "currency": "USD"})
        assert b.amount_due == "10.00"
        assert b.credit_balance == "50.00"
        assert b.currency == "USD"

    def test_to_dict_roundtrip(self):
        data = {"amount_due": "0.00", "credit_balance": "100.00", "currency": "EUR"}
        assert AccountBalance.from_dict(data).to_dict() == data


class TestTldPrice:
    def test_from_dict(self):
        p = TldPrice.from_dict({"term_years": 1, "register": "9.99", "renew": "11.99", "transfer": "8.99", "currency": "USD"})
        assert p.term_years == 1
        assert p.register == "9.99"

    def test_to_dict_roundtrip(self):
        raw = {"term_years": 2, "register": "18.00", "renew": "22.00", "transfer": "16.00", "currency": "USD"}
        assert TldPrice.from_dict(raw).to_dict() == raw


class TestTld:
    def _sample(self):
        return {
            "tld_name": "com",
            "punycode": None,
            "zone": "generic",
            "type": "open",
            "country": None,
            "available_terms": [1, 2, 3],
            "pricing": [
                {"term_years": 1, "register": "9.99", "renew": "11.99", "transfer": "8.99", "currency": "USD"}
            ],
            "has_requirements": False,
            "technical_info_url": "https://example.com",
            "min_char_length": 2,
            "max_char_length": 63,
            "available_product_ids": [1, 2],
        }

    def test_from_dict(self):
        t = Tld.from_dict(self._sample())
        assert t.tld_name == "com"
        assert len(t.pricing) == 1

    def test_price_for_term_found(self):
        t = Tld.from_dict(self._sample())
        price = t.price_for_term(1)
        assert price is not None
        assert price.register == "9.99"

    def test_price_for_term_not_found(self):
        t = Tld.from_dict(self._sample())
        assert t.price_for_term(99) is None


class TestProduct:
    def test_price_for_term(self):
        p = Product.from_dict({
            "product_id": 1,
            "product_name": "SSL Basic",
            "pricing": [
                {"term_months": 12, "new": "29.00", "renew": "35.00", "currency": "USD"}
            ],
        })
        pp = p.price_for_term(12)
        assert pp is not None
        assert pp.new == "29.00"

    def test_price_for_term_missing(self):
        p = Product.from_dict({"product_id": 1, "product_name": "X", "pricing": []})
        assert p.price_for_term(12) is None


class TestDomain:
    def _sample(self):
        return {
            "id": "abc123",
            "domain_name": "example.com",
            "extension": "com",
            "status": "ACTIVE",
            "status_note": None,
            "registry_statuses": ["clientTransferProhibited"],
            "created_at": "2020-01-01T00:00:00Z",
            "registered_at": "2020-01-01T00:00:00Z",
            "expires_at": "2027-01-01T00:00:00Z",
            "nameservers": ["ns1.101domain.com"],
            "auto_renew": True,
            "product_ids": [],
            "web_forwarding": None,
            "contacts": {"registrant": "C001", "admin": None, "tech": None, "billing": None},
        }

    def test_is_active(self):
        assert Domain.from_dict(self._sample()).is_active()

    def test_is_expired(self):
        d = self._sample()
        d["status"] = "EXPIRED"
        assert Domain.from_dict(d).is_expired()

    def test_is_transferring(self):
        d = self._sample()
        d["status"] = "XFER_IN"
        assert Domain.from_dict(d).is_transferring()

    def test_web_forwarding_none_when_all_null(self):
        d = self._sample()
        d["web_forwarding"] = {"domain_name": None, "destination": None, "type": None}
        domain = Domain.from_dict(d)
        assert domain.web_forwarding is None


class TestDomainAvailability:
    def test_available(self):
        a = DomainAvailability.from_dict({
            "domain_name": "example.com",
            "extension": "com",
            "available": True,
            "pricing": [
                {"register": "9.99", "renew": "11.99", "transfer": "8.99", "currency": "USD", "premium": False, "term_years": 1}
            ],
        })
        assert a.is_available()
        assert a.first_price().register == "9.99"

    def test_not_available_no_pricing(self):
        a = DomainAvailability.from_dict({"domain_name": "taken.com", "extension": "com", "available": False})
        assert not a.is_available()
        assert a.first_price() is None


class TestPaginatedResult:
    def test_has_more_pages(self):
        r = PaginatedResult(items=[], total=100, current_page=1, per_page=10, total_pages=10)
        assert r.has_more_pages()
        assert r.next_page() == 2

    def test_last_page(self):
        r = PaginatedResult(items=[], total=10, current_page=1, per_page=10, total_pages=1)
        assert not r.has_more_pages()
        assert r.next_page() is None


# ---------------------------------------------------------------------------
# Integration-style tests (HTTP mocked with responses library)
# ---------------------------------------------------------------------------

@rsps.activate
class TestAccountResource:
    def test_balance(self):
        rsps.add(rsps.GET, f"{BASE}/account/balance", json=_ok({"amount_due": "5.00", "credit_balance": "95.00", "currency": "USD"}))
        b = _client().account().balance()
        assert b.credit_balance == "95.00"


@rsps.activate
class TestDnsResource:
    def test_nameservers(self):
        rsps.add(rsps.GET, f"{BASE}/dns/example.com/nameservers", json=_ok(["ns1.101domain.com", "ns2.101domain.com"]))
        ns = _client().dns().nameservers("example.com")
        assert len(ns) == 2

    def test_records(self):
        rsps.add(rsps.GET, f"{BASE}/dns/example.com/records", json=_ok([
            {"name": "www", "type": "A", "ttl": "3600", "value": "1.2.3.4"}
        ]))
        records = _client().dns().records("example.com")
        assert records[0].type == "A"

    def test_records_with_filters(self):
        rsps.add(rsps.GET, f"{BASE}/dns/example.com/records", json=_ok([]))
        _client().dns().records("example.com", type="MX", name="@")
        assert rsps.calls[0].request.url.endswith("type=MX&name=%40") or "type=MX" in rsps.calls[0].request.url


@rsps.activate
class TestDomainsResource:
    def _domain_payload(self):
        return {
            "id": "1", "domain_name": "example.com", "extension": "com",
            "status": "ACTIVE", "status_note": None, "registry_statuses": [],
            "created_at": None, "registered_at": None, "expires_at": None,
            "nameservers": [], "auto_renew": False, "product_ids": [],
            "web_forwarding": None,
            "contacts": {},
        }

    def test_list(self):
        rsps.add(rsps.GET, f"{BASE}/domains", json={
            "status": "success",
            "data": [self._domain_payload()],
            "meta": {"pagination": {"total": 1, "current_page": 1, "per_page": 10, "total_pages": 1}},
        })
        result = _client().domains().list()
        assert isinstance(result, PaginatedResult)
        assert result.total == 1

    def test_get(self):
        rsps.add(rsps.GET, f"{BASE}/domains/example.com", json=_ok(self._domain_payload()))
        d = _client().domains().get("example.com")
        assert d.domain_name == "example.com"

    def test_search(self):
        rsps.add(rsps.GET, f"{BASE}/domains/search", json=_ok({
            "domain_name": "example.com", "extension": "com", "available": True, "pricing": []
        }))
        avail = _client().domains().search("example.com")
        assert avail.available

    def test_bulk_search(self):
        rsps.add(rsps.POST, f"{BASE}/domains/bulk-search", json=_ok([
            {"domain_name": "a.com", "extension": "com", "available": True},
            {"domain_name": "b.com", "extension": "com", "available": False},
        ], invalid=[]))
        result = _client().domains().bulk_search(["a.com", "b.com"])
        assert len(result["results"]) == 2
        assert result["invalid"] == []

    def test_get_forwarding(self):
        rsps.add(rsps.GET, f"{BASE}/domains/example.com/forwarding", json=_ok({
            "domain_name": "example.com", "destination": "https://target.com", "type": "301"
        }))
        fwd = _client().domains().get_forwarding("example.com")
        assert fwd.type == "301"

    def test_add_forwarding(self):
        rsps.add(rsps.POST, f"{BASE}/domains/example.com/forwarding", json=_ok({
            "domain_name": "example.com", "destination": "https://target.com", "type": "301"
        }))
        fwd = _client().domains().add_forwarding("example.com", "https://target.com")
        assert fwd.destination == "https://target.com"

    def test_update_forwarding(self):
        rsps.add(rsps.PATCH, f"{BASE}/domains/example.com/forwarding", json=_ok({
            "domain_name": "example.com", "destination": "https://new.com", "type": "301"
        }))
        fwd = _client().domains().update_forwarding("example.com", destination="https://new.com")
        assert fwd.destination == "https://new.com"

    def test_remove_forwarding(self):
        rsps.add(rsps.DELETE, f"{BASE}/domains/example.com/forwarding", json={"status": "success"})
        assert _client().domains().remove_forwarding("example.com")


@rsps.activate
class TestTldsResource:
    def _tld_payload(self):
        return {
            "tld_name": "com", "punycode": None, "zone": "generic", "type": "open",
            "country": None, "available_terms": [1], "pricing": [], "has_requirements": False,
            "technical_info_url": "", "min_char_length": 2, "max_char_length": 63,
            "available_product_ids": [],
        }

    def test_get(self):
        rsps.add(rsps.GET, f"{BASE}/tlds/com", json=_ok(self._tld_payload()))
        tld = _client().tlds().get(".com")
        assert tld.tld_name == "com"

    def test_bulk_lookup(self):
        rsps.add(rsps.POST, f"{BASE}/tlds/bulk-lookup", json=_ok([self._tld_payload()], invalid=[]))
        result = _client().tlds().bulk_lookup([".com"])
        assert len(result["results"]) == 1


@rsps.activate
class TestProductsResource:
    def test_get(self):
        rsps.add(rsps.GET, f"{BASE}/products/101", json=_ok({
            "product_id": 101, "product_name": "SSL Basic",
            "pricing": [{"term_months": 12, "new": "29.00", "renew": "35.00", "currency": "USD"}],
        }))
        p = _client().products().get(101)
        assert p.product_name == "SSL Basic"


# ---------------------------------------------------------------------------
# Exception handling tests
# ---------------------------------------------------------------------------

@rsps.activate
class TestExceptions:
    def _err(self, status, code="ERR", message="Error"):
        return rsps.Response(
            method=rsps.GET,
            url=f"{BASE}/account/balance",
            json={"message": message, "code": code},
            status=status,
        )

    def test_authentication_exception(self):
        rsps.add(self._err(401, "UNAUTHORIZED"))
        with pytest.raises(AuthenticationException) as exc_info:
            _client().account().balance()
        assert exc_info.value.status_code == 401

    def test_forbidden_exception(self):
        rsps.add(self._err(403, "FORBIDDEN"))
        with pytest.raises(ForbiddenException):
            _client().account().balance()

    def test_not_found_exception(self):
        rsps.add(self._err(404, "NOT_FOUND"))
        with pytest.raises(NotFoundException):
            _client().account().balance()

    def test_rate_limit_exception(self):
        rsps.add(self._err(429, "RATE_LIMITED"))
        with pytest.raises(RateLimitException):
            _client().account().balance()

    def test_validation_exception(self):
        rsps.add(rsps.GET, f"{BASE}/account/balance", json={
            "message": "Validation failed", "code": "VALIDATION_ERROR",
            "errors": {"field": ["is required"]},
        }, status=422)
        with pytest.raises(ValidationException) as exc_info:
            _client().account().balance()
        assert exc_info.value.errors == {"field": ["is required"]}

    def test_generic_api_exception(self):
        rsps.add(self._err(500, "SERVER_ERROR"))
        with pytest.raises(ApiException) as exc_info:
            _client().account().balance()
        assert exc_info.value.status_code == 500
