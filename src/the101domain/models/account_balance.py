from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class AccountBalance:
    """Account balance information."""

    amount_due: str
    """Sum of any current open invoices."""

    credit_balance: str
    """Available credit balance."""

    currency: str
    """Currency of the account balance."""

    @classmethod
    def from_dict(cls, data: dict) -> "AccountBalance":
        return cls(
            amount_due=data["amount_due"],
            credit_balance=data["credit_balance"],
            currency=data["currency"],
        )

    def to_dict(self) -> dict:
        return {
            "amount_due": self.amount_due,
            "credit_balance": self.credit_balance,
            "currency": self.currency,
        }
