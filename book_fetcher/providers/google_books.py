import re

import requests

from book_fetcher.models import BookMetadata
from book_fetcher.providers.base import BookProvider

API_URL = "https://www.googleapis.com/books/v1/volumes"

_HTML_TAG_RE = re.compile(r"<[^>]+>")
_JUNK_TITLE_RE = re.compile(
    r"\b(summary|summaries|resumen|analysis|analyzing|workbook|overview|synopsis|book\s+of)\b",
    re.IGNORECASE,
)


def _strip_html(text: str | None) -> str | None:
    if not text:
        return text
    return _HTML_TAG_RE.sub("", text)


def _is_summary(item: dict) -> bool:
    """Check if a Google Books result is a summary/analysis knockoff."""
    info = item.get("volumeInfo", {})
    title = info.get("title", "")
    subtitle = info.get("subtitle", "")
    return bool(_JUNK_TITLE_RE.search(title) or _JUNK_TITLE_RE.search(subtitle))


class GoogleBooksProvider(BookProvider):
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key

    def search_by_isbn(self, isbn: str) -> BookMetadata | None:
        return self._search(f"isbn:{isbn}")

    def search_by_title(self, title: str) -> BookMetadata | None:
        return self._search(title)

    def _search(self, query: str) -> BookMetadata | None:
        params: dict = {"q": query, "maxResults": 10, "langRestrict": "en"}
        if self.api_key:
            params["key"] = self.api_key

        try:
            resp = requests.get(API_URL, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
        except (requests.RequestException, ValueError):
            return None

        items = data.get("items")
        if not items:
            return None

        # Filter to English, excluding summary knockoffs
        english = [
            i for i in items
            if i.get("volumeInfo", {}).get("language") == "en"
            and not _is_summary(i)
        ]
        if english:
            return self._parse_volume(english[0])

        # Fall back to first result if no good English match
        return self._parse_volume(items[0])

    @staticmethod
    def _parse_volume(item: dict) -> BookMetadata:
        info = item.get("volumeInfo", {})

        # Build full title with subtitle
        title = info.get("title")
        if title and (subtitle := info.get("subtitle")):
            title = f"{title}: {subtitle}"

        # Extract ISBNs
        isbn_10 = isbn_13 = None
        for ident in info.get("industryIdentifiers", []):
            if ident["type"] == "ISBN_13":
                isbn_13 = ident["identifier"]
            elif ident["type"] == "ISBN_10":
                isbn_10 = ident["identifier"]

        # Cover image
        cover_url = None
        if images := info.get("imageLinks"):
            cover_url = images.get("thumbnail")

        return BookMetadata(
            title=title,
            authors=info.get("authors", []),
            isbn_13=isbn_13,
            isbn_10=isbn_10,
            publisher=info.get("publisher"),
            published_date=info.get("publishedDate"),
            page_count=info.get("pageCount"),
            categories=info.get("categories", []),
            description=_strip_html(info.get("description")),
            rating=info.get("averageRating"),
            rating_count=info.get("ratingsCount"),
            language=info.get("language"),
            cover_url=cover_url,
            link=info.get("canonicalVolumeLink"),
        )
