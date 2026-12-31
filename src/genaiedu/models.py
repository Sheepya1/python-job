"""Core data structures for the GenAI x education bibliometric pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable, Mapping, Sequence

REQUIRED_FIELDS: tuple[str, ...] = (
    "openalex_id",
    "title",
    "publication_year",
    "type",
    "primary_topic",
    "keywords",
)


class DataSchemaError(ValueError):
    """Raised when an input record does not match the expected schema."""


def _to_int(value: Any, *, default: int = 0) -> int:
    """Convert a raw cell to int, falling back to ``default`` on blank values."""
    if value is None:
        return default
    text = str(value).strip()
    if not text or text.lower() in {"nan", "none", "null"}:
        return default
    try:
        return int(float(text))
    except (TypeError, ValueError) as exc:
        raise DataSchemaError(f"cannot parse integer from {value!r}") from exc


def _to_optional_int(value: Any) -> int | None:
    """Convert a raw cell to int or ``None`` when blank or non-numeric."""
    if value is None:
        return None
    text = str(value).strip()
    if not text or text.lower() in {"nan", "none", "null"}:
        return None
    try:
        return int(float(text))
    except (TypeError, ValueError) as exc:
        raise DataSchemaError(f"cannot parse year from {value!r}") from exc


def _to_optional_float(value: Any) -> float | None:
    """Convert a raw cell to float or ``None`` when blank or non-numeric."""
    if value is None:
        return None
    text = str(value).strip()
    if not text or text.lower() in {"nan", "none", "null"}:
        return None
    try:
        return float(text)
    except (TypeError, ValueError) as exc:
        raise DataSchemaError(f"cannot parse float from {value!r}") from exc


def _to_bool(value: Any) -> bool:
    """Convert common truthy / falsy spreadsheet strings to bool."""
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def parse_raw_keywords(raw: Any) -> tuple[str, ...]:
    """Split an OpenAlex keyword string on ``|`` and normalise whitespace.

    Lower-cases, collapses internal whitespace and removes duplicates while
    preserving order. Empty tokens are dropped.
    """
    if raw is None:
        return ()
    if isinstance(raw, str):
        tokens = raw.split("|")
    else:
        tokens = list(raw)
    seen: set[str] = set()
    out: list[str] = []
    for token in tokens:
        text = " ".join(str(token).lower().split())
        if not text or text in seen:
            continue
        seen.add(text)
        out.append(text)
    return tuple(out)


@dataclass(frozen=True)
class Paper:
    """One bibliographic record from the OpenAlex snapshot."""

    openalex_id: str
    title: str
    year: int | None
    type: str
    primary_topic: str
    keywords: tuple[str, ...] = ()
    doi: str = ""
    publication_date: str = ""
    language: str = ""
    venue: str = ""
    publisher: str = ""
    subfield: str = ""
    field: str = ""
    n_authors: int = 0
    first_author: str = ""
    countries: str = ""
    is_oa: bool = False
    cited_by_count: int = 0
    fwci: float | None = None
    query_groups: str = ""
    landing_page_url: str = ""

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> "Paper":
        """Build a :class:`Paper` from a raw snapshot row.

        Raises:
            DataSchemaError: if a required field is missing or a numeric field
                cannot be parsed.
        """
        missing = [field for field in REQUIRED_FIELDS if field not in row]
        if missing:
            raise DataSchemaError(f"missing required columns: {', '.join(missing)}")
        title = str(row.get("title") or "").strip()
        if not title:
            raise DataSchemaError(f"empty title for record {row.get('openalex_id')!r}")
        openalex_id = str(row.get("openalex_id") or "").strip()
        if not openalex_id:
            raise DataSchemaError("empty openalex_id")
        year = _to_optional_int(row.get("publication_year"))
        if year is not None and not 1900 <= year <= 2100:
            raise DataSchemaError(f"year out of range for {openalex_id}: {year}")
        return cls(
            openalex_id=openalex_id,
            title=title,
            year=year,
            type=str(row.get("type") or "").strip(),
            primary_topic=str(row.get("primary_topic") or "").strip(),
            keywords=parse_raw_keywords(row.get("keywords")),
            doi=str(row.get("doi") or "").strip(),
            publication_date=str(row.get("publication_date") or "").strip(),
            language=str(row.get("language") or "").strip(),
            venue=str(row.get("venue") or "").strip(),
            publisher=str(row.get("publisher") or "").strip(),
            subfield=str(row.get("subfield") or "").strip(),
            field=str(row.get("field") or "").strip(),
            n_authors=_to_int(row.get("n_authors")),
            first_author=str(row.get("first_author") or "").strip(),
            countries=str(row.get("countries") or "").strip(),
            is_oa=_to_bool(row.get("is_oa")),
            cited_by_count=_to_int(row.get("cited_by_count")),
            fwci=_to_optional_float(row.get("fwci")),
            query_groups=str(row.get("query_groups") or "").strip(),
            landing_page_url=str(row.get("landing_page_url") or "").strip(),
        )


@dataclass
class Corpus:
    """An ordered collection of :class:`Paper` records."""

    papers: list[Paper]

    def __post_init__(self) -> None:
        """Validate that the corpus holds only :class:`Paper` instances."""
        self.papers = list(self.papers)

    def __len__(self) -> int:
        """Number of papers in the corpus."""
        return len(self.papers)

    def __iter__(self):
        """Iterate over papers in insertion order."""
        return iter(self.papers)

    def __getitem__(self, item):
        """Return one paper or a slice of papers."""
        return self.papers[item]

    @classmethod
    def from_rows(cls, rows: Iterable[Mapping[str, Any]]) -> "Corpus":
        """Convert an iterable of raw rows into a corpus.

        Raises:
            DataSchemaError: if any row fails validation (with row index).
        """
        papers: list[Paper] = []
        for index, row in enumerate(rows):
            try:
                papers.append(Paper.from_row(row))
            except DataSchemaError as exc:
                raise DataSchemaError(f"row {index}: {exc}") from exc
        return cls(papers)

    def filter(self, predicate) -> "Corpus":
        """Return a new corpus containing papers for which ``predicate`` is true."""
        return Corpus([paper for paper in self.papers if predicate(paper)])

    def year_counts(self) -> dict[int, int]:
        """Map publication year to number of papers, skipping missing years."""
        counts: dict[int, int] = {}
        for paper in self.papers:
            if paper.year is not None:
                counts[paper.year] = counts.get(paper.year, 0) + 1
        return dict(sorted(counts.items()))

    def type_counts(self) -> dict[str, int]:
        """Map document type to number of papers."""
        counts: dict[str, int] = {}
        for paper in self.papers:
            counts[paper.type] = counts.get(paper.type, 0) + 1
        return dict(sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))

    def with_keywords(self, keywords_by_id: Mapping[str, Sequence[str]]) -> "Corpus":
        """Return a copy with replaced keyword tuples (keyed by openalex_id)."""
        from dataclasses import replace

        return Corpus(
            [
                replace(paper, keywords=tuple(keywords_by_id.get(paper.openalex_id, paper.keywords)))
                for paper in self.papers
            ]
        )
