from __future__ import annotations
from typing import TYPE_CHECKING
from ..models.account_balance import AccountBalance

if TYPE_CHECKING:
    from ..client import Client


class AccountResource:
    """Access account-related API endpoints."""

    def __init__(self, client: "Client") -> None:
        self._client = client

    def balance(self) -> AccountBalance:
        """
        Retrieve account balance information, including available credit and amount due.

        Requires: ``account_read`` scope.

        Returns:
            AccountBalance: The account balance information.
        """
        response = self._client.get("account", "balance")
        return AccountBalance.from_dict(response["data"])
