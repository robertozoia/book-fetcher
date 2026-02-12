from book_fetcher.merger import merge_metadata
from book_fetcher.models import BookMetadata


class TestMergeMetadata:
    def test_merge_prefers_first_source(self):
        a = BookMetadata(title="Title A", page_count=200)
        b = BookMetadata(title="Title B", page_count=300, publisher="Pub B")

        result = merge_metadata(a, b)
        assert result.title == "Title A"
        assert result.page_count == 200
        assert result.publisher == "Pub B"

    def test_merge_lists_prefer_first_nonempty(self):
        a = BookMetadata(authors=[], categories=["Fiction"])
        b = BookMetadata(authors=["Author B"], categories=["Nonfiction"])

        result = merge_metadata(a, b)
        assert result.authors == ["Author B"]
        assert result.categories == ["Fiction"]

    def test_merge_all_none(self):
        assert merge_metadata(None, None) is None

    def test_merge_single_source(self):
        a = BookMetadata(title="Solo", isbn_13="9780385480017")
        result = merge_metadata(a)
        assert result.title == "Solo"
        assert result.isbn_13 == "9780385480017"

    def test_merge_three_sources(self):
        a = BookMetadata(title="A")
        b = BookMetadata(publisher="Pub B")
        c = BookMetadata(title="C", publisher="Pub C", page_count=100)

        result = merge_metadata(a, b, c)
        assert result.title == "A"
        assert result.publisher == "Pub B"
        assert result.page_count == 100
