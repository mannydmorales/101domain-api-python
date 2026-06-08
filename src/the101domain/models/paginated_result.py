from __future__ import annotations
from dataclasses import dataclass
from typing import Generic, Optional, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class PaginatedResult(Generic[T]):
    """Wraps a paginated API response."""

    items: list[T]
    """Items for the current page."""

    total: int
    """Total number of items across all pages."""

    current_page: int
    """Current page number (1-based)."""

    per_page: int
    """Number of items per page."""

    total_pages: int
    """Total number of pages."""

    def has_more_pages(self) -> bool:
        """Return True if there are additional pages available."""
        return self.current_page < self.total_pages

    def next_page(self) -> Optional[int]:
        """Return the next page number, or None if this is the last page."""
        return self.current_page + 1 if self.has_more_pages() else None
