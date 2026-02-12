from abc import ABC, abstractmethod

from book_fetcher.models import BookMetadata


class BookProvider(ABC):
    """Abstract base class for book metadata providers."""

    @abstractmethod
    def search_by_isbn(self, isbn: str) -> BookMetadata | None:
        """Search for a book by ISBN (10 or 13)."""

    @abstractmethod
    def search_by_title(self, title: str) -> BookMetadata | None:
        """Search for a book by title string."""
