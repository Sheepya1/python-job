"""Screening, normalisation and deduplication of bibliographic records."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

from .io import load_yaml
from .models import Corpus, Paper


class ScreeningConfigError(ValueError):
    """Raised when a screening configuration is invalid."""


@dataclass(frozen=True)
class FilterRules:
    """Rules that turn the raw snapshot into the GenAI x education corpus."""

    min_year: int
    max_year: int
    keep_types: frozenset[str]
    genai_regex: re.Pattern[str]
    education_topic_regex: re.Pattern[str]

    @classmethod
    def from_yaml(cls, path: str | Path) -> "FilterRules":
        """Load filter rules from a YAML file.

                Raises:/n            ScreeningConfigError: if required keys are missing or malformed.

        """
        data = load_yaml(path)
        filters = data.get("filters")
        if not isinstance(filters, Mapping):
            raise ScreeningConfigError("queries.yaml must contain a 'filters' mapping")
        try:
            min_year = int(filters["min_year"])
            max_year = int(filters["max_year"])
            keep_types = frozenset(str(item).strip() for item in filters["keep_types"])
            genai = re.compile(str(filters["genai_regex"]), re.IGNORECASE)
            education = re.compile(str(filters["education_topic_regex"]), re.IGNORECASE)
        except KeyError as exc:
            raise ScreeningConfigError(f"missing filter setting: {exc}") from exc
        if min_year > max_year:
            raise ScreeningConfigError(f"min_year {min_year} > max_year {max_year}")
        if not keep_types:
            raise ScreeningConfigError("keep_types must not be empty")
        return cls(
            min_year=min_year,
            max_year=max_year,
            keep_types=keep_types,
            genai_regex=genai,
            education_topic_regex=education,
        )


@dataclass
class ScreeningStage:
    """One step of the screening funnel."""

    name: str
    criterion: str
    n_in: int
    n_out: int

    @property
    def n_excluded(self) -> int:
        """Number of records removed at this stage."""
        return self.n_in - self.n_out


@dataclass
class FilterResult:
    """Result of applying screening rules, with stage counts for the funnel."""

    kept: Corpus
    stages: list[ScreeningStage]


@dataclass
class DedupResult:
    """Result of exact DOI / normalised-title deduplication."""

    kept: Corpus
    removed: list[dict[str, Any]]


def normalise_doi(doi: str | None) -> str:
    """Lower-case a DOI and strip URL / ``doi:`` prefixes."""
    text = (doi or "").strip().lower()
    for prefix in ("https://doi.org/", "http://doi.org/", "https://dx.doi.org/", "http://dx.doi.org/", "doi:"):
        if text.startswith(prefix):
            text = text[len(prefix):]
    return text.strip()


def normalise_title(title: str | None) -> str:
    """Normalise a title for exact-ish matching (case, width, punctuation)."""
    text = unicodedata.normalize("NFKC", title or "").lower()
    text = re.sub(r"[^\w]+", " ", text, flags=re.UNICODE)
    return re.sub(r"\s+", " ", text).strip()


def matches_relevance(paper: Paper, rules: FilterRules) -> bool:
    """Return True iff the paper is about generative AI *and* an education topic.

    Generation-AI terms may occur in the title or in the OpenAlex keywords;
    the education condition is deliberately evaluated on ``primary_topic``
    so that generic mentions of "learning" in machine-learning topics do not
    leak into the corpus.
    """
    text = f"{paper.title} {' '.join(paper.keywords)}".lower()
    if not rules.genai_regex.search(text):
        return False
    return bool(rules.education_topic_regex.search(paper.primary_topic or ""))


def apply_filters(corpus: Corpus, rules: FilterRules) -> FilterResult:
    """Apply year, relevance and document-type filters in that order."""
    stages: list[ScreeningStage] = []

    n0 = len(corpus)
    year_corpus = corpus.filter(
        lambda paper: paper.year is not None and rules.min_year <= paper.year <= rules.max_year
    )
    stages.append(
        ScreeningStage(
            name="year_window",
            criterion=f"publication_year in [{rules.min_year}, {rules.max_year}]",
            n_in=n0,
            n_out=len(year_corpus),
        )
    )

    relevant = year_corpus.filter(lambda paper: matches_relevance(paper, rules))
    stages.append(
        ScreeningStage(
            name="genai_x_education",
            criterion=(
                "GenAI term in (title or keywords) AND education term in primary_topic"
            ),
            n_in=len(year_corpus),
            n_out=len(relevant),
        )
    )

    typed = relevant.filter(lambda paper: paper.type in rules.keep_types)
    stages.append(
        ScreeningStage(
            name="document_type",
            criterion="type in {" + ", ".join(sorted(rules.keep_types)) + "}",
            n_in=len(relevant),
            n_out=len(typed),
        )
    )
    return FilterResult(kept=typed, stages=stages)


def deduplicate(corpus: Corpus) -> DedupResult:
    """Remove duplicate records by normalised DOI or normalised title.

    Records are ordered by (cited_by_count desc, year desc, openalex_id asc);
    the first occurrence of every DOI/title is kept and later duplicates are
    reported with the id of the record they duplicate.
    """
    ordered = sorted(
        corpus.papers,
        key=lambda paper: (-paper.cited_by_count, -(paper.year or 0), paper.openalex_id),
    )
    doi_owner: dict[str, str] = {}
    title_owner: dict[str, str] = {}
    kept: list[Paper] = []
    removed: list[dict[str, Any]] = []
    for paper in ordered:
        doi = normalise_doi(paper.doi)
        title = normalise_title(paper.title)
        duplicate_of: str | None = None
        reason = ""
        if doi and doi in doi_owner:
            duplicate_of = doi_owner[doi]
            reason = "doi"
        elif title and title in title_owner:
            duplicate_of = title_owner[title]
            reason = "title"
        if duplicate_of is not None:
            removed.append(
                {
                    "removed_id": paper.openalex_id,
                    "removed_title": paper.title,
                    "removed_year": paper.year,
                    "duplicate_of_id": duplicate_of,
                    "reason": reason,
                    "doi": paper.doi,
                    "cited_by_count": paper.cited_by_count,
                }
            )
            continue
        kept.append(paper)
        if doi:
            doi_owner[doi] = paper.openalex_id
        if title:
            title_owner[title] = paper.openalex_id
    return DedupResult(kept=Corpus(kept), removed=removed)
