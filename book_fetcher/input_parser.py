import re
from dataclasses import dataclass


@dataclass
class ParsedInput:
    """Result of parsing user input."""
    title: str | None = None
    isbn: str | None = None
    asin: str | None = None
    url: str | None = None
    recommended_by: str | None = None


# Match Amazon URLs and extract the ASIN/ISBN from /dp/XXXX
_AMAZON_URL_RE = re.compile(
    r"https?://(?:www\.)?amazon\.[a-z.]+/(?:.*/)?dp/([A-Z0-9]{10})"
)

# Match "recommended by X" at the end of input
_RECOMMENDED_BY_RE = re.compile(
    r"\s+recommended\s+by\s+(.+)$", re.IGNORECASE
)

# Match "by Author" at the end (after removing "recommended by")
_BY_AUTHOR_RE = re.compile(
    r"\s+by\s+(.+)$", re.IGNORECASE
)


def parse_input(raw: str) -> ParsedInput:
    """Parse a book reference string into structured components.

    Handles:
    - Amazon URLs (extracts ASIN from /dp/XXXX)
    - "Title by Author" format
    - "Title recommended by Person" format
    - Plain title strings
    """
    raw = raw.strip()
    result = ParsedInput()

    # Check for Amazon URL
    m = _AMAZON_URL_RE.search(raw)
    if m:
        result.asin = m.group(1)
        result.url = raw
        return result

    # Check for "recommended by X"
    m = _RECOMMENDED_BY_RE.search(raw)
    if m:
        result.recommended_by = m.group(1).strip()
        raw = raw[: m.start()].strip()

    # What remains is the title (possibly with "by Author")
    result.title = raw
    return result


def isbn_from_asin(asin: str) -> str | None:
    """If an ASIN looks like an ISBN-10 (all digits), return it."""
    if asin and asin.isdigit() and len(asin) == 10:
        return asin
    return None
