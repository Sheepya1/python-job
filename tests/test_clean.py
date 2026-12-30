"""Tests for screening rules, title/DOI normalisation and deduplication."""

from __future__ import annotations

import pytest

from genaiedu import clean
from genaiedu.models import Corpus


def test_normalise_doi_and_title():
    assert clean.normalise_doi("https://doi.org/10.1177/ABC123") == "10.1177/abc123"
    assert clean.normalise_doi("doi:10.1/X") == "10.1/x"
    assert clean.normalise_doi(None) == ""
    assert clean.normalise_title("Supermind Ideator: How Scaffolding Works — A Review") == (
        "supermind ideator how scaffolding works a review"
    )
    assert clean.normalise_title("ＡＢＣ：全角") == "abc 全角"


def test_matches_relevance_blocks_machine_learning_topics(make_paper, rules):
    ml_paper = make_paper(
        title="Generative AI for tabular learning",
        primary_topic="Multimodal Machine Learning Applications",
        keywords=("generative ai", "llm"),
    )
    assert clean.matches_relevance(ml_paper, rules) is False

    edu_paper = make_paper(
        title="ChatGPT in the classroom",
        primary_topic="Artificial Intelligence in Education",
        keywords=("chatgpt",),
    )
    assert clean.matches_relevance(edu_paper, rules) is True

    no_genai = make_paper(
        title="A survey of classroom assessment",
        primary_topic="Artificial Intelligence in Education",
        keywords=("assessment", "teaching"),
    )
    assert clean.matches_relevance(no_genai, rules) is False


def test_apply_filters_known_funnel_counts(filtered):
    result, _ = filtered
    counts = [(stage.name, stage.n_in, stage.n_out, stage.n_excluded) for stage in result.stages]
    assert counts == [
        ("year_window", 16443, 15517, 926),
        ("genai_x_education", 15517, 1517, 14000),
        ("document_type", 1517, 1424, 93),
    ]


def test_deduplicate_known_counts_and_years(filtered):
    _, dedup = filtered
    assert len(dedup.removed) == 20
    assert len(dedup.kept) == 1404
    assert dedup.kept.year_counts() == {2023: 49, 2024: 143, 2025: 366, 2026: 846}
    assert {row["reason"] for row in dedup.removed} <= {"doi", "title"}
    assert all(row["duplicate_of_id"] != row["removed_id"] for row in dedup.removed)


def test_deduplicate_keeps_most_cited_and_latest_year_on_ties(make_paper):
    papers = [
        make_paper("W-old", title="Same Study: A Randomized Trial", year=2023, cited_by_count=10, doi="10.1/ABC"),
        make_paper("W-new", title="Same study — a randomized trial", year=2024, cited_by_count=25, doi="https://doi.org/10.1/abc"),
        make_paper("W-tie-old", title="Another Duplicate Title", year=2023, cited_by_count=5, doi=""),
        make_paper("W-tie-new", title="Another duplicate title", year=2024, cited_by_count=5, doi=""),
        make_paper("W-different", title="A completely different paper", year=2024, cited_by_count=99, doi="10.1/zzz"),
    ]
    result = clean.deduplicate(Corpus(papers))
    kept_ids = {paper.openalex_id for paper in result.kept}
    assert kept_ids == {"W-new", "W-tie-new", "W-different"}
    reasons = {row["removed_id"]: row["reason"] for row in result.removed}
    assert reasons["W-old"] == "doi"
    assert reasons["W-tie-old"] == "title"


def test_deduplicate_keeps_distinct_papers(make_paper):
    papers = [
        make_paper("W1", title="Paper one", doi="10.1/a"),
        make_paper("W2", title="Paper two", doi="10.1/b"),
    ]
    result = clean.deduplicate(Corpus(papers))
    assert len(result.kept) == 2
    assert result.removed == []
