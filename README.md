# 101domain Python SDK

A Python 3.10+ SDK for the [101domain Client API v1](https://api.101domain.com/api/documentation).

## Requirements

- Python 3.10 or higher
- [requests](https://pypi.org/project/requests/)

## Installation
NOTE: pip install is not yet available.
```bash
pip install 101domain-api
```

## Quick Start

```python
from the101domain import Client

client = Client("your-bearer-token")

# Check account balance
balance = client.account().balance()
print(f"Credit: {balance.credit_balance} {balance.currency}")

# List your domains
page = client.domains().list(page=1, per_page=25)
for domain in page.items:
    print(f"{domain.domain_name} — {domain.status}")

# Check domain availability
result = client.domains().search("my-new-domain.com")
if result.available:
    price = result.first_price()
    print(f"Available! Register for {price.register} {price.currency}")
```

## Authentication

All API requests require a Bearer token issued by 101domain. Pass it to the constructor:

```python
client = Client("your-bearer-token")
```

Different endpoints require different [scopes](https://help.101domain.com/kb/101domain-api-and-mcp-server):

| Scope           | Used by                                        |
|-----------------|------------------------------------------------|
| `account_read`  | `account().balance()`                          |
| `domains_read`  | `domains().list()`, `domains().get()`          |
| `domains_write` | `domains().add_forwarding()`, …                |
| `dns_read`      | `dns().nameservers()`, `dns().records()`       |

## Resources

### Account

```python
balance = client.account().balance()
# balance.credit_balance  (str)
# balance.amount_due      (str)
# balance.currency        (str)
```

### Domains

```python
# Paginated list with optional filters
page = client.domains().list(
    page=1,
    per_page=50,
    search="example",
    status=["ACTIVE", "EXPIRED"],
    expires_from="2026-01-01",
    expires_to="2027-01-01",
)

print(page.total)                        # total matching domains
print(page.total_pages)
print("more" if page.has_more_pages() else "done")

# Single domain
domain = client.domains().get("example.com")
domain.is_active()       # bool
domain.is_expired()      # bool
domain.is_transferring() # bool

# Availability check
avail = client.domains().search("example.com", pricing_terms="1,2,5")
avail.available               # bool
avail.first_price().register  # cheapest available term register price

# Bulk search (up to 50 domains)
result = client.domains().bulk_search(["example.com", "another.net"], pricing_term=1)
for r in result["results"]:
    print(r.domain_name, r.available)
```

### Web Forwarding

```python
# Get current config
fwd = client.domains().get_forwarding("example.com")

# Add forwarding (type: "301" or "cloak")
fwd = client.domains().add_forwarding("example.com", "https://target.com", "301")

# Update
fwd = client.domains().update_forwarding("example.com", destination="https://new-target.com")

# Remove
client.domains().remove_forwarding("example.com")
```

### DNS

```python
# Nameservers for a domain
ns = client.dns().nameservers("example.com")
# ["NS1.101DOMAIN.COM", "NS2.101DOMAIN.COM", ...]

# All DNS records (domain must use 101domain nameservers)
records = client.dns().records("example.com")

# Filter by type and/or host
a_records  = client.dns().records("example.com", type="A")
www_records = client.dns().records("example.com", type="A", name="www")

for r in records:
    print(f"{r.name} {r.type} {r.value} (TTL: {r.ttl})")
```

### TLDs

```python
# Single TLD
tld = client.tlds().get(".com", pricing_terms="all")
tld.tld_name          # "com"
tld.type              # "open"
tld.has_requirements  # bool
tld.available_terms   # [1, 2, 3, 4, 5, ...]

price = tld.price_for_term(1)
print(f"{price.register} {price.currency}")

# Bulk lookup (up to 50 TLDs)
result = client.tlds().bulk_lookup([".com", ".net", ".ai"], pricing_term=1)
for tld in result["results"]:
    print(tld.tld_name)
```

### Products

```python
product = client.products().get(101)
# product.product_id    (int)
# product.product_name  (str)
# product.pricing       (list[ProductPrice])

price = product.price_for_term(12)  # 12 months
print(f"{price.new} / {price.renew} {price.currency}")
```

## Error Handling

All exceptions extend `the101domain.ApiException`.

```python
from the101domain import (
    ApiException,
    AuthenticationException,
    ForbiddenException,
    NotFoundException,
    RateLimitException,
    ValidationException,
)

try:
    domain = client.domains().get("example.com")
except AuthenticationException:
    # 401 — token is invalid or expired
    pass
except ForbiddenException:
    # 403 — token lacks the required scope
    pass
except NotFoundException:
    # 404 — domain not found in your account
    pass
except RateLimitException:
    # 429 — slow down!
    pass
except ValidationException as e:
    # 422 — check e.errors for field-level messages
    for field, messages in (e.errors or {}).items():
        print(f"{field}: {', '.join(messages)}")
except ApiException as e:
    # Everything else
    print(f"{e.status_code} {e.api_code}: {e}")
```

## Custom Session / Timeout

Pass a custom timeout or a pre-configured `requests.Session`:

```python
import requests

session = requests.Session()
session.proxies = {"https": "http://localhost:8125"}

client = Client("your-token", timeout=60, session=session)
```

## Running Tests

```bash
pip install -e ".[dev]"
pytest tests/
```

## Contributing

Contributions are welcome! Please fork the repository and create a pull request with your changes.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## Contact

For any questions or suggestions, please contact [mannydmorales@gmail.com](mailto:mannydmorales@gmail.com).
