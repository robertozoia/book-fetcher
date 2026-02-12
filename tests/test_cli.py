from unittest.mock import patch

import yaml
from click.testing import CliRunner

from book_fetcher.cli import main
from book_fetcher.models import BookMetadata


def _mock_google_result():
    return BookMetadata(
        title="Bird by Bird: Some Instructions on Writing and Life",
        authors=["Anne Lamott"],
        isbn_13="9780385480017",
        isbn_10="0385480016",
        publisher="Anchor",
        published_date="1995-09-01",
        page_count=272,
        categories=["Language Arts & Disciplines"],
        description="A guide to writing and life.",
        rating=4.0,
        rating_count=42,
        language="en",
        cover_url="http://example.com/cover.jpg",
        link="https://books.google.com/books/about/Bird_by_Bird.html",
    )


def _stdout(result) -> str:
    """Extract stdout-only from CliRunner result (excluding stderr)."""
    return result.output.replace(result.stderr, "")


def _parse(result) -> dict:
    """Parse YAML stdout from a CliRunner result."""
    return next(yaml.safe_load_all(_stdout(result)))


@patch("book_fetcher.cli.load_config", return_value={})
@patch("book_fetcher.cli.OpenLibraryProvider")
@patch("book_fetcher.cli.GoogleBooksProvider")
class TestCli:
    def test_basic_title_search(self, mock_google_cls, mock_ol_cls, mock_config):
        mock_google_cls.return_value.search_by_title.return_value = _mock_google_result()
        mock_google_cls.return_value.search_by_isbn.return_value = None
        mock_ol_cls.return_value.search_by_title.return_value = None
        mock_ol_cls.return_value.search_by_isbn.return_value = None

        runner = CliRunner()
        result = runner.invoke(main, ["Bird by Bird"])

        assert result.exit_code == 0
        parsed = _parse(result)
        assert parsed["book-title"] == "Bird by Bird: Some Instructions on Writing and Life"
        assert parsed["book-author"] == "Anne Lamott"

    def test_amazon_url(self, mock_google_cls, mock_ol_cls, mock_config):
        mock_google_cls.return_value.search_by_isbn.return_value = _mock_google_result()
        mock_ol_cls.return_value.search_by_isbn.return_value = None

        runner = CliRunner()
        url = "https://www.amazon.com.mx/Bird-Instructions-Writing-Life/dp/1786898551/"
        result = runner.invoke(main, [url])

        assert result.exit_code == 0
        parsed = _parse(result)
        assert parsed["book-title"] == "Bird by Bird: Some Instructions on Writing and Life"
        # Link should be the original Amazon URL
        assert "amazon.com.mx" in parsed["link"]

    def test_recommender_flag(self, mock_google_cls, mock_ol_cls, mock_config):
        mock_google_cls.return_value.search_by_title.return_value = _mock_google_result()
        mock_google_cls.return_value.search_by_isbn.return_value = None
        mock_ol_cls.return_value.search_by_title.return_value = None
        mock_ol_cls.return_value.search_by_isbn.return_value = None

        runner = CliRunner()
        result = runner.invoke(main, ["Bird by Bird", "-r", "Seth Godin"])

        assert result.exit_code == 0
        parsed = _parse(result)
        assert parsed["recommended-by"] == "Seth Godin"

    def test_recommender_from_input(self, mock_google_cls, mock_ol_cls, mock_config):
        mock_google_cls.return_value.search_by_title.return_value = _mock_google_result()
        mock_google_cls.return_value.search_by_isbn.return_value = None
        mock_ol_cls.return_value.search_by_title.return_value = None
        mock_ol_cls.return_value.search_by_isbn.return_value = None

        runner = CliRunner()
        result = runner.invoke(main, ["Bird by Bird recommended by Seth Godin"])

        assert result.exit_code == 0
        parsed = _parse(result)
        assert parsed["recommended-by"] == "Seth Godin"

    def test_no_results_exits_with_error(self, mock_google_cls, mock_ol_cls, mock_config):
        mock_google_cls.return_value.search_by_title.return_value = None
        mock_google_cls.return_value.search_by_isbn.return_value = None
        mock_ol_cls.return_value.search_by_title.return_value = None
        mock_ol_cls.return_value.search_by_isbn.return_value = None

        runner = CliRunner()
        result = runner.invoke(main, ["nonexistent book xyz"])

        assert result.exit_code == 1

    def test_output_to_file(self, mock_google_cls, mock_ol_cls, mock_config):
        mock_google_cls.return_value.search_by_title.return_value = _mock_google_result()
        mock_google_cls.return_value.search_by_isbn.return_value = None
        mock_ol_cls.return_value.search_by_title.return_value = None
        mock_ol_cls.return_value.search_by_isbn.return_value = None

        runner = CliRunner()
        with runner.isolated_filesystem():
            result = runner.invoke(main, ["Bird by Bird", "-o", "out.yaml"])
            assert result.exit_code == 0

            with open("out.yaml") as f:
                parsed = next(yaml.safe_load_all(f))
            assert parsed["book-title"] == "Bird by Bird: Some Instructions on Writing and Life"

    def test_no_llm_flag_uses_description(self, mock_google_cls, mock_ol_cls, mock_config):
        mock_config.return_value = {"llm": {"model": "test-model"}}
        mock_google_cls.return_value.search_by_title.return_value = _mock_google_result()
        mock_google_cls.return_value.search_by_isbn.return_value = None
        mock_ol_cls.return_value.search_by_title.return_value = None
        mock_ol_cls.return_value.search_by_isbn.return_value = None

        runner = CliRunner()
        result = runner.invoke(main, ["Bird by Bird", "--no-llm"])

        assert result.exit_code == 0
        parsed = _parse(result)
        assert parsed["comments"] == "A guide to writing and life."
