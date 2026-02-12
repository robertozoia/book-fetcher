import yaml

from book_fetcher.models import BookMetadata


class _BookDumper(yaml.Dumper):
    """Custom YAML dumper for book metadata output."""


def _folded_str_representer(dumper: yaml.Dumper, data: str) -> yaml.ScalarNode:
    """Represent long strings using YAML folded block scalar (>) style."""
    if "\n" in data or len(data) > 80:
        return dumper.represent_scalar("tag:yaml.org,2002:str", data, style=">")
    return dumper.represent_scalar("tag:yaml.org,2002:str", data)


def _none_representer(dumper: yaml.Dumper, _data: None) -> yaml.ScalarNode:
    """Represent None as empty string instead of 'null'."""
    return dumper.represent_scalar("tag:yaml.org,2002:null", "")


_BookDumper.add_representer(str, _folded_str_representer)
_BookDumper.add_representer(type(None), _none_representer)


def _extract_year(published_date: str | None) -> int | None:
    """Extract the year from a date string like '2018-10-16' or '2018'."""
    if not published_date:
        return None
    try:
        return int(published_date[:4])
    except (ValueError, IndexError):
        return None


def format_yaml(book: BookMetadata) -> str:
    """Format BookMetadata as a YAML string matching the expected output schema."""
    data: dict = {
        "category": "book-recommendations",
        "book-title": book.title,
        "book-author": ", ".join(book.authors) if book.authors else None,
        "recommended-by": book.recommended_by,
        "link": book.link,
        "genre": ", ".join(book.categories) if book.categories else None,
        "comments": book.comment,
        "published": _extract_year(book.published_date),
        "pages": book.page_count,
        "average-rating": book.rating,
    }

    body = yaml.dump(
        data,
        Dumper=_BookDumper,
        default_flow_style=False,
        allow_unicode=True,
        sort_keys=False,
        width=80,
    )

    return f"---\n{body}---\n"
