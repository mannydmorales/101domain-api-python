"""
101domain Python SDK — Demo
===========================
Run

    python demo.py

Set your bearer token via the DOMAIN_API_TOKEN environment variable,
or replace the placeholder string below.
"""

import os
import sys

# ---------------------------------------------------------------------------
# Use the local source tree instead of an installed package
# ---------------------------------------------------------------------------
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../src"))

from the101domain import (
    Client,
    ApiException,
    AuthenticationException,
    ForbiddenException,
    NotFoundException,
    RateLimitException,
    ValidationException,
)

TOKEN = os.getenv("DOMAIN_API_TOKEN", "YOUR_API_TOKEN_HERE")


def section(title: str) -> None:
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print("=" * 60)


def main() -> None:
    client = Client(TOKEN)

    # ------------------------------------------------------------------
    # Account balance
    # ------------------------------------------------------------------
    section("Account Balance")
    try:
        balance = client.account().balance()
        print(f"  Credit balance : {balance.credit_balance} {balance.currency}")
        print(f"  Amount due     : {balance.amount_due} {balance.currency}")
    except ApiException as e:
        print(f"  [!] {e.status_code} {e.api_code}: {e}")

    # ------------------------------------------------------------------
    # Domain list (first page)
    # ------------------------------------------------------------------
    section("Domains (page 1, 5 per page)")
    try:
        page = client.domains().list(page=1, per_page=5)
        print(f"  Total domains  : {page.total}")
        print(f"  Total pages    : {page.total_pages}")
        print(f"  More pages?    : {page.has_more_pages()}")
        print()
        for domain in page.items:
            flags = []
            if domain.is_active():
                flags.append("ACTIVE")
            if domain.is_expired():
                flags.append("EXPIRED")
            if domain.is_transferring():
                flags.append("TRANSFERRING")
            flag_str = ", ".join(flags) if flags else domain.status
            print(f"  • {domain.domain_name:<30} {flag_str}")
            print(f"    Expires : {domain.expires_at or 'N/A'}")
            print(f"    Auto-renew: {domain.auto_renew}")
            if domain.nameservers:
                print(f"    Nameservers: {', '.join(domain.nameservers)}")
    except ApiException as e:
        print(f"  [!] {e.status_code} {e.api_code}: {e}")

    # ------------------------------------------------------------------
    # Domain availability search
    # ------------------------------------------------------------------
    section("Domain Availability Search")
    search_domains = ["example.com", "my-startup-idea-xyz123.io", "openai.com"]
    for name in search_domains:
        try:
            result = client.domains().search(name, pricing_terms="1,2")
            status = "✓ Available" if result.available else "✗ Taken"
            price_str = ""
            if result.available and result.first_price():
                p = result.first_price()
                price_str = f"  — from {p.register} {p.currency}/yr"
            print(f"  {name:<35} {status}{price_str}")
        except ApiException as e:
            print(f"  {name:<35} [!] {e.status_code}: {e}")

    # ------------------------------------------------------------------
    # Bulk domain search
    # ------------------------------------------------------------------
    section("Bulk Domain Search (up to 50 at once)")
    bulk_domains = ["example.com", "example.net", "example.org"]
    try:
        result = client.domains().bulk_search(bulk_domains, pricing_term=1)
        for r in result["results"]:
            status = "✓ Available" if r.available else "✗ Taken"
            print(f"  {r.domain_name:<35} {status}")
        if result["invalid"]:
            print(f"\n  Invalid entries: {result['invalid']}")
    except ApiException as e:
        print(f"  [!] {e.status_code} {e.api_code}: {e}")

    # ------------------------------------------------------------------
    # Single domain detail
    # ------------------------------------------------------------------
    section("Single Domain Detail")
    if page.items:  # reuse first domain from the list above
        target = page.items[0].domain_name
        try:
            domain = client.domains().get(target)
            print(f"  Domain     : {domain.domain_name}")
            print(f"  Status     : {domain.status}")
            print(f"  Registered : {domain.registered_at or 'N/A'}")
            print(f"  Expires    : {domain.expires_at or 'N/A'}")
            print(f"  Contacts:")
            print(f"    Registrant : {domain.contacts.registrant or 'N/A'}")
            print(f"    Admin      : {domain.contacts.admin or 'N/A'}")
            print(f"    Tech       : {domain.contacts.tech or 'N/A'}")
            if domain.web_forwarding:
                wf = domain.web_forwarding
                print(f"  Forwarding : {wf.destination} ({wf.type})")
        except ApiException as e:
            print(f"  [!] {e.status_code} {e.api_code}: {e}")
    else:
        print("  (no domains in account to detail)")

    # ------------------------------------------------------------------
    # DNS nameservers & records
    # ------------------------------------------------------------------
    section("DNS — Nameservers & Records")
    if page.items:
        target = page.items[0].domain_name
        try:
            ns = client.dns().nameservers(target)
            print(f"  Nameservers for {target}:")
            for n in ns:
                print(f"    • {n}")
        except ApiException as e:
            print(f"  [!] Nameservers: {e.status_code} {e.api_code}: {e}")

        try:
            records = client.dns().records(target)
            print(f"\n  DNS records for {target} ({len(records)} total):")
            for r in records[:10]:  # show first 10
                print(f"    {r.name:<20} {r.type:<8} {r.value}  (TTL {r.ttl})")
            if len(records) > 10:
                print(f"    … and {len(records) - 10} more")
        except ApiException as e:
            print(f"  [!] Records: {e.status_code} {e.api_code}: {e}")
    else:
        print("  (no domains in account)")

    # ------------------------------------------------------------------
    # TLD info
    # ------------------------------------------------------------------
    section("TLD Info")
    for tld_name in [".com", ".io", ".ai"]:
        try:
            tld = client.tlds().get(tld_name, pricing_terms="1,2,3")
            p = tld.price_for_term(1)
            price_str = f"{p.register} {p.currency}/yr" if p else "N/A"
            print(f"  .{tld.tld_name:<10} zone={tld.zone:<12} type={tld.type:<12} 1yr={price_str}")
            print(f"             available terms: {tld.available_terms}")
            print(f"             requirements: {tld.has_requirements}")
        except ApiException as e:
            print(f"  {tld_name}: [!] {e.status_code} {e.api_code}: {e}")

    # ------------------------------------------------------------------
    # Bulk TLD lookup
    # ------------------------------------------------------------------
    section("Bulk TLD Lookup")
    try:
        result = client.tlds().bulk_lookup([".com", ".net", ".org", ".xyz"], pricing_term=1)
        for tld in result["results"]:
            p = tld.price_for_term(1)
            price_str = f"{p.register} {p.currency}" if p else "N/A"
            print(f"  .{tld.tld_name:<10} 1yr register = {price_str}")
        if result["invalid"]:
            print(f"\n  Invalid: {result['invalid']}")
    except ApiException as e:
        print(f"  [!] {e.status_code} {e.api_code}: {e}")

    # ------------------------------------------------------------------
    # Error handling demo
    # ------------------------------------------------------------------
    section("Error Handling Demo")
    print("  Fetching a domain that doesn't exist in your account...")
    try:
        client.domains().get("this-domain-definitely-does-not-exist-xyzabc123.com")
    except NotFoundException as e:
        print(f"  ✓ NotFoundException caught — {e.status_code}: {e}")
    except ApiException as e:
        print(f"  ApiException — {e.status_code} {e.api_code}: {e}")

    print("\nDemo complete.")


if __name__ == "__main__":
    main()
