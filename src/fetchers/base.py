"""Abstract interface for product review fetchers."""

from __future__ import annotations

from abc import ABC, abstractmethod

from src.models import ParsedProductURL, ProductBundle


class FetchError(RuntimeError):
    """Raised when a review fetcher cannot retrieve reviews for a product URL."""


class ReviewFetcher(ABC):
    """Common contract for all review-data backends."""

    @abstractmethod
    def fetch(self, parsed: ParsedProductURL) -> ProductBundle:
        """Fetch product metadata and reviews for a validated product URL."""
