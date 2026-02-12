from book_fetcher.models import BookMetadata


def merge_metadata(*sources: BookMetadata | None) -> BookMetadata | None:
    """Merge multiple BookMetadata objects, with earlier sources taking priority.

    For scalar fields, the first non-None value wins.
    For list fields, the first non-empty list wins.
    """
    valid = [s for s in sources if s is not None]
    if not valid:
        return None

    merged = BookMetadata()
    for source in valid:
        for field_name in merged.__dataclass_fields__:
            current = getattr(merged, field_name)
            candidate = getattr(source, field_name)

            if isinstance(current, list):
                if not current and candidate:
                    setattr(merged, field_name, list(candidate))
            else:
                if not current and candidate:
                    setattr(merged, field_name, candidate)

    return merged
