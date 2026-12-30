"""Shared pytest fixtures for the genaiedu test-suite."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from genaiedu import clean, io, keywords  # noqa: E402
from genaiedu.models import Corpus, Paper  # noqa: E402


@pytest.fixture(scope="session")
def root() -> Path:
    return ROOT


@pytest.fixture(scope="session")
def rules() -> clean.FilterRules:
    return clean.FilterRules.from_yaml(ROOT / "configs" / "queries.yaml")


@pytest.fixture(scope="session")
def lexicon() -> keywords.KeywordLexicon:
    return keywords.load_lexicon(ROOT / "configs" / "synonyms.yaml", ROOT / "configs" / "stopwords.yaml")


@pytest.fixture(scope="session")
def raw_corpus() -> Corpus:
    rows = io.read_works_csv(ROOT / "data" / "raw" / "works_openalex_hai_2026-11-23.csv.gz")
    return Corpus.from_rows(rows)


@pytest.fixture(scope="session")
def filtered(raw_corpus: Corpus, rules: clean.FilterRules):
    """Screening + dedup result on the shipped snapshot (session-scoped, read-only)."""
    result = clean.apply_filters(raw_corpus, rules)
    dedup = clean.deduplicate(result.kept)
    return result, dedup


@pytest.fixture
def make_paper():
    def _make(
        openalex_id: str = "W1",
        title: str = "A study",
        year: int | None = 2024,
        type: str = "article",
        primary_topic: str = "Artificial Intelligence in Education",
        keywords: tuple[str, ...] = ("generative ai",),
        cited_by_count: int = 0,
        doi: str = "",
    ) -> Paper:
        return Paper(
            openalex_id=openalex_id,
            title=title,
            year=year,
            type=type,
            primary_topic=primary_topic,
            keywords=tuple(keywords),
            cited_by_count=cited_by_count,
            doi=doi,
        )

    return _make
