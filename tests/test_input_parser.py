from book_fetcher.input_parser import isbn_from_asin, parse_input


class TestParseInput:
    def test_amazon_url_extracts_asin(self):
        result = parse_input(
            "https://www.amazon.com.mx/Bird-Instructions-Writing-Life/dp/1786898551/"
        )
        assert result.asin == "1786898551"
        assert result.url is not None
        assert result.title is None

    def test_amazon_url_with_isbn(self):
        result = parse_input("https://www.amazon.com/dp/0385480016")
        assert result.asin == "0385480016"

    def test_plain_title(self):
        result = parse_input("Bird by Bird")
        assert result.title == "Bird by Bird"
        assert result.asin is None
        assert result.url is None

    def test_title_with_recommender(self):
        result = parse_input("Bird by Bird recommended by Seth Godin")
        assert result.title == "Bird by Bird"
        assert result.recommended_by == "Seth Godin"

    def test_title_with_recommender_case_insensitive(self):
        result = parse_input("Atomic Habits Recommended By James Clear")
        assert result.title == "Atomic Habits"
        assert result.recommended_by == "James Clear"

    def test_strips_whitespace(self):
        result = parse_input("  Bird by Bird  ")
        assert result.title == "Bird by Bird"


class TestIsbnFromAsin:
    def test_numeric_asin_is_isbn(self):
        assert isbn_from_asin("0385480016") == "0385480016"

    def test_alphanumeric_asin_is_not_isbn(self):
        assert isbn_from_asin("B08N5WRWNW") is None

    def test_wrong_length(self):
        assert isbn_from_asin("12345") is None
