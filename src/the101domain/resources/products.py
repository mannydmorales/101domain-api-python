from __future__ import annotations
from typing import TYPE_CHECKING
from ..models.product import Product

if TYPE_CHECKING:
    from ..client import Client


class ProductsResource:
    """Access product-related API endpoints."""

    def __init__(self, client: "Client") -> None:
        self._client = client

    def get(self, product_id: int) -> Product:
        """
        Retrieve details and pricing for a specific product by its numeric ID.

        Args:
            product_id: The numeric ID of the product to retrieve.

        Returns:
            :class:`Product` with name and pricing information.
        """
        response = self._client.get("products", str(product_id))
        return Product.from_dict(response["data"])
