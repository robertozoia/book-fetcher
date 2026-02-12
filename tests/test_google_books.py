import json
from pathlib import Path
from unittest.mock import MagicMock, patch

from book_fetcher.providers.google_books import GoogleBooksProvider

FIXTURES = Path(__file__).parent / "fixtures"


def _mock_response(fixture_name: str) -> MagicMock:
    data = json.loads((FIXTURES / fixture_name).read_text())
    mock = MagicMock()
    mock.json.return_value = data
    mock.raise_for_status.return_value = None
    return mock


class TestGoogleBooksProvider:
    @patch("book_fetcher.providers.google_books.requests.get")
    def test_search_by_isbn(self, mock_get):
        mock_get.return_value = _mock_response("google_books_response.json")
        provider = GoogleBooksProvider()
        result = provider.search_by_isbn("9780385480017")

        assert result is not None
        assert result.title == "Bird by Bird: Some Instructions on Writing and Life"
        assert result.authors == ["Anne Lamott"]
        assert result.isbn_13 == "9780385480017"
        assert result.isbn_10 == "0385480016"
        assert result.page_count == 272
        assert result.rating == 4.0

    @patch("book_fetcher.providers.google_books.requests.get")
    def test_search_by_title(self, mock_get):
        mock_get.return_value = _mock_response("google_books_response.json")
        provider = GoogleBooksProvider()
        result = provider.search_by_title("Bird by Bird")

        assert result is not None
        assert result.title == "Bird by Bird: Some Instructions on Writing and Life"

    @patch("book_fetcher.providers.google_books.requests.get")
    def test_no_results(self, mock_get):
        mock = MagicMock()
        mock.json.return_value = {"totalItems": 0}
        mock.raise_for_status.return_value = None
        mock_get.return_value = mock

        provider = GoogleBooksProvider()
        assert provider.search_by_isbn("0000000000") is None

    @patch("book_fetcher.providers.google_books.requests.get")
    def test_network_error_returns_none(self, mock_get):
        import requests
        mock_get.side_effect = requests.ConnectionError()

        provider = GoogleBooksProvider()
        assert provider.search_by_isbn("9780385480017") is None

    @patch("book_fetcher.providers.google_books.requests.get")
    def test_api_key_passed_in_params(self, mock_get):
        mock_get.return_value = _mock_response("google_books_response.json")
        provider = GoogleBooksProvider(api_key="test-key")
        provider.search_by_isbn("9780385480017")

        _, kwargs = mock_get.call_args
        assert kwargs["params"]["key"] == "test-key"

    @patch("book_fetcher.providers.google_books.requests.get")
    def test_lang_restrict_en(self, mock_get):
        mock_get.return_value = _mock_response("google_books_response.json")
        provider = GoogleBooksProvider()
        provider.search_by_title("Atomic Habits")

        _, kwargs = mock_get.call_args
        assert kwargs["params"]["langRestrict"] == "en"

    @patch("book_fetcher.providers.google_books.requests.get")
    def test_html_stripped_from_description(self, mock_get):
        data = {
            "items": [{
                "volumeInfo": {
                    "title": "Test",
                    "description": "First paragraph.<br>Second paragraph.",
                }
            }]
        }
        mock = MagicMock()
        mock.json.return_value = data
        mock.raise_for_status.return_value = None
        mock_get.return_value = mock

        provider = GoogleBooksProvider()
        result = provider.search_by_title("Test")
        assert result.description == "First paragraph.Second paragraph."

    @patch("book_fetcher.providers.google_books.requests.get")
    def test_subtitle_included_in_title(self, mock_get):
        mock_get.return_value = _mock_response("google_books_response.json")
        provider = GoogleBooksProvider()
        result = provider.search_by_isbn("9780385480017")
        assert result.title == "Bird by Bird: Some Instructions on Writing and Life"
