import sys
from urllib.parse import quote_plus

import click

from book_fetcher.config import load_config
from book_fetcher.input_parser import isbn_from_asin, parse_input
from book_fetcher.llm import generate_summary
from book_fetcher.merger import merge_metadata
from book_fetcher.models import BookMetadata
from book_fetcher.providers.google_books import GoogleBooksProvider
from book_fetcher.providers.open_library import OpenLibraryProvider
from book_fetcher.yaml_output import format_yaml


def _build_amazon_link(book: BookMetadata) -> str | None:
    """Build an Amazon link.

    Uses ISBN-10 direct link when available (ISBN-10s reliably map to
    Amazon ASINs). Falls back to an Amazon search URL otherwise.
    """
    if book.isbn_10:
        return f"https://www.amazon.com/dp/{book.isbn_10}"

    # Fall back to search URL
    parts = []
    if book.title:
        parts.append(book.title)
    if book.authors:
        parts.append(book.authors[0])
    if not parts:
        return None
    query = quote_plus(" ".join(parts))
    return f"https://www.amazon.com/s?k={query}"


@click.command()
@click.argument("reference")
@click.option("-o", "--output", type=click.Path(), default=None, help="Output file path")
@click.option("-r", "--recommender", default=None, help="Who recommended this book")
@click.option("--no-llm", is_flag=True, help="Skip LLM summary generation")
def main(reference: str, output: str | None, recommender: str | None, no_llm: bool):
    """Fetch book metadata from a reference (Amazon URL or title)."""
    config = load_config()
    parsed = parse_input(reference)

    # Determine recommender: flag overrides parsed value
    rec = recommender or parsed.recommended_by

    # Determine search query
    isbn = None
    if parsed.asin:
        isbn = isbn_from_asin(parsed.asin) or parsed.asin

    # Set up providers
    google = GoogleBooksProvider(api_key=config.get("google_books_api_key"))
    openlibrary = OpenLibraryProvider()

    # Fetch from providers
    click.echo("Fetching book metadata...", err=True)
    google_result = _fetch_from_provider(google, isbn=isbn, title=parsed.title)
    ol_result = _fetch_from_provider(openlibrary, isbn=isbn, title=parsed.title)

    # Merge results
    book = merge_metadata(google_result, ol_result)
    if book is None:
        click.echo("Error: Could not find book metadata.", err=True)
        sys.exit(1)

    # Set link: prefer original Amazon URL, otherwise construct from ISBN
    if parsed.url:
        book.link = parsed.url
    else:
        book.link = _build_amazon_link(book)

    # Set recommender
    if rec:
        book.recommended_by = rec

    # Generate LLM summary or use raw description
    llm_config = config.get("llm", {})
    if not no_llm and book.description and llm_config.get("model"):
        click.echo("Generating summary...", err=True)
        summary = generate_summary(
            description=book.description,
            title=book.title or "",
            model=llm_config["model"],
            api_key=llm_config.get("api_key"),
        )
        book.comment = summary or book.description
    else:
        book.comment = book.description

    # Output YAML
    yaml_str = format_yaml(book)

    if output:
        with open(output, "w") as f:
            f.write(yaml_str)
        click.echo(f"Written to {output}", err=True)
    else:
        click.echo(yaml_str)


def _fetch_from_provider(provider, isbn: str | None, title: str | None) -> BookMetadata | None:
    """Try ISBN search first, fall back to title search."""
    if isbn:
        result = provider.search_by_isbn(isbn)
        if result:
            return result
    if title:
        return provider.search_by_title(title)
    return None
