from dataclasses import dataclass, field


@dataclass
class BookMetadata:
    title: str | None = None
    authors: list[str] = field(default_factory=list)
    isbn_13: str | None = None
    isbn_10: str | None = None
    publisher: str | None = None
    published_date: str | None = None
    page_count: int | None = None
    categories: list[str] = field(default_factory=list)
    description: str | None = None
    rating: float | None = None
    rating_count: int | None = None
    language: str | None = None
    cover_url: str | None = None
    link: str | None = None
    recommended_by: str | None = None
    comment: str | None = None
