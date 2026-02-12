import json
from pathlib import Path
from unittest.mock import MagicMock, patch

from book_fetcher.providers.open_library import OpenLibraryProvider

FIXTURES = Path(__file__).parent / "fixtures"


def _mock_search_response() -> MagicMock:
    data = json.loads((FIXTURES / "open_library_response.json").read_text())
    mock = MagicMock()
    mock.json.return_value = data
    mock.raise_for_status.return_value = None
    return mock


class TestOpenLibraryProvider:
    @patch("book_fetcher.providers.open_library.requests.get")
    def test_search_by_title(self, mock_get):
        mock_get.return_value = _mock_search_response()
        provider = OpenLibraryProvider()
        result = provider.search_by_title("Bird by Bird")

        assert result is not None
        assert result.title == "Bird by Bird"
        assert result.authors == ["Anne Lamott"]
        assert result.isbn_13 == "9780385480017"
        assert result.isbn_10 == "0385480016"
        assert result.page_count == 239

    @patch("book_fetcher.providers.open_library.requests.get")
    def test_search_no_results(self, mock_get):
        mock = MagicMock()
        mock.json.return_value = {"numFound": 0, "docs": []}
        mock.raise_for_status.return_value = None
        mock_get.return_value = mock

        provider = OpenLibraryProvider()
        assert provider.search_by_title("nonexistent book xyz") is None

    @patch("book_fetcher.providers.open_library.requests.get")
    def test_network_error_returns_none(self, mock_get):
        import requests
        mock_get.side_effect = requests.ConnectionError()

        provider = OpenLibraryProvider()
        assert provider.search_by_title("Bird by Bird") is None

    @patch("book_fetcher.providers.open_library.requests.get")
    def test_search_by_isbn(self, mock_get):
        edition_data = {
            "title": "Bird by Bird",
            "publishers": ["Anchor"],
            "publish_date": "1995",
            "number_of_pages": 272,
            "works": [{"key": "/works/OL123W"}],
            "languages": [{"key": "/languages/eng"}],
        }
        work_data = {
            "description": "A guide to writing and life.",
        }

        def side_effect(url, **kwargs):
            mock = MagicMock()
            mock.raise_for_status.return_value = None
            if "/works/" in url:
                mock.json.return_value = work_data
            else:
                mock.json.return_value = edition_data
            return mock

        mock_get.side_effect = side_effect
        provider = OpenLibraryProvider()
        result = provider.search_by_isbn("0385480016")

        assert result is not None
        assert result.title == "Bird by Bird"
        assert result.description == "A guide to writing and life."
        assert result.isbn_10 == "0385480016"
        assert result.language == "eng"
