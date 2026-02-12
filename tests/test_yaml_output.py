import yaml

from book_fetcher.models import BookMetadata
from book_fetcher.yaml_output import format_yaml


def _parse(yaml_str: str) -> dict:
    """Parse our YAML output (which has --- delimiters) into a dict."""
    return next(yaml.safe_load_all(yaml_str))


class TestFormatYaml:
    def test_basic_output(self):
        book = BookMetadata(
            title="Bird by Bird: Some Instructions on Writing and Life",
            authors=["Anne Lamott"],
            isbn_13="9780385480017",
            page_count=272,
            published_date="1995-09-01",
            rating=4.0,
        )
        result = format_yaml(book)
        parsed = _parse(result)

        assert parsed["category"] == "book-recommendations"
        assert parsed["book-title"] == "Bird by Bird: Some Instructions on Writing and Life"
        assert parsed["book-author"] == "Anne Lamott"
        assert parsed["pages"] == 272
        assert parsed["published"] == 1995
        assert parsed["average-rating"] == 4.0

    def test_document_markers(self):
        book = BookMetadata(title="Test")
        result = format_yaml(book)
        assert result.startswith("---\n")
        assert result.endswith("---\n")

    def test_none_fields_are_empty(self):
        book = BookMetadata(title="Test")
        result = format_yaml(book)
        assert "null" not in result

    def test_long_comment_uses_folded_style(self):
        long_text = "This is a very long description. " * 10
        book = BookMetadata(title="Test", comment=long_text.strip())
        result = format_yaml(book)
        assert ">" in result

    def test_multiple_authors_joined(self):
        book = BookMetadata(authors=["Author A", "Author B"])
        result = format_yaml(book)
        parsed = _parse(result)
        assert parsed["book-author"] == "Author A, Author B"

    def test_categories_as_genre_string(self):
        book = BookMetadata(categories=["Self-Help", "Psychology"])
        result = format_yaml(book)
        parsed = _parse(result)
        assert parsed["genre"] == "Self-Help, Psychology"

    def test_published_extracts_year(self):
        book = BookMetadata(published_date="2018-10-16")
        result = format_yaml(book)
        parsed = _parse(result)
        assert parsed["published"] == 2018

    def test_field_order(self):
        book = BookMetadata(
            title="Test",
            authors=["Author"],
            categories=["Fiction"],
            comment="A comment.",
            published_date="2020",
            page_count=100,
        )
        result = format_yaml(book)
        lines = [l for l in result.strip().split("\n") if ": " in l]
        keys = [l.split(":")[0] for l in lines]
        assert keys.index("category") < keys.index("book-title")
        assert keys.index("book-title") < keys.index("book-author")
        assert keys.index("comments") < keys.index("published")
        assert keys.index("published") < keys.index("pages")
