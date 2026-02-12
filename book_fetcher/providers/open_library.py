import requests

from book_fetcher.models import BookMetadata
from book_fetcher.providers.base import BookProvider

SEARCH_URL = "https://openlibrary.org/search.json"
ISBN_URL = "https://openlibrary.org/isbn/{isbn}.json"
WORKS_URL = "https://openlibrary.org{key}.json"
COVER_URL = "https://covers.openlibrary.org/b/isbn/{isbn}-L.jpg"


class OpenLibraryProvider(BookProvider):
    def search_by_isbn(self, isbn: str) -> BookMetadata | None:
        try:
            resp = requests.get(ISBN_URL.format(isbn=isbn), timeout=10)
            resp.raise_for_status()
            data = resp.json()
        except (requests.RequestException, ValueError):
            return None

        return self._parse_edition(data, isbn)

    def search_by_title(self, title: str) -> BookMetadata | None:
        try:
            resp = requests.get(
                SEARCH_URL, params={"q": title, "limit": 1}, timeout=10
            )
            resp.raise_for_status()
            data = resp.json()
        except (requests.RequestException, ValueError):
            return None

        docs = data.get("docs", [])
        if not docs:
            return None

        return self._parse_search_doc(docs[0])

    def _parse_edition(self, data: dict, isbn: str) -> BookMetadata:
        # Get description from the work if available
        description = None
        if works := data.get("works"):
            work_key = works[0].get("key")
            if work_key:
                description = self._fetch_work_description(work_key)

        # Determine ISBN type
        isbn_10 = isbn_13 = None
        if len(isbn) == 13:
            isbn_13 = isbn
        elif len(isbn) == 10:
            isbn_10 = isbn

        return BookMetadata(
            title=data.get("title"),
            authors=[],  # Edition data doesn't include author names directly
            isbn_13=isbn_13,
            isbn_10=isbn_10,
            publisher=(data.get("publishers") or [None])[0],
            published_date=data.get("publish_date"),
            page_count=data.get("number_of_pages"),
            description=description,
            cover_url=COVER_URL.format(isbn=isbn),
            language=self._extract_language(data),
        )

    def _fetch_work_description(self, work_key: str) -> str | None:
        try:
            resp = requests.get(WORKS_URL.format(key=work_key), timeout=10)
            resp.raise_for_status()
            work = resp.json()
        except (requests.RequestException, ValueError):
            return None

        desc = work.get("description")
        if isinstance(desc, dict):
            return desc.get("value")
        return desc

    @staticmethod
    def _parse_search_doc(doc: dict) -> BookMetadata:
        isbn_13 = isbn_10 = None
        for isbn in doc.get("isbn", []):
            if len(isbn) == 13 and not isbn_13:
                isbn_13 = isbn
            elif len(isbn) == 10 and not isbn_10:
                isbn_10 = isbn

        cover_isbn = isbn_13 or isbn_10
        cover_url = COVER_URL.format(isbn=cover_isbn) if cover_isbn else None

        return BookMetadata(
            title=doc.get("title"),
            authors=doc.get("author_name", []),
            isbn_13=isbn_13,
            isbn_10=isbn_10,
            publisher=(doc.get("publisher") or [None])[0],
            published_date=str(doc["first_publish_year"]) if doc.get("first_publish_year") else None,
            page_count=(doc.get("number_of_pages_median")),
            categories=doc.get("subject", [])[:5],
            description=None,  # Search results don't include descriptions
            language=(doc.get("language") or [None])[0],
            cover_url=cover_url,
        )

    @staticmethod
    def _extract_language(data: dict) -> str | None:
        langs = data.get("languages", [])
        if langs:
            # Format: {"key": "/languages/eng"}
            key = langs[0].get("key", "")
            return key.rsplit("/", 1)[-1] if "/" in key else None
        return None
