"""Tests for snapshot I/O, schema validation and the Paper/Corpus models."""

from __future__ import annotations

import csv
import hashlib

import pytest

from genaiedu import io
from genaiedu.models import Corpus, DataSchemaError, Paper, parse_raw_keywords


def test_sha256_file_known_value(tmp_path):
    target = tmp_path / "abc.txt"
    target.write_bytes(b"abc")
    assert io.sha256_file(target) == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    assert hashlib.sha256(b"abc").hexdigest() == io.sha256_file(target)


def test_read_works_sample_has_expected_shape(root):
    rows = io.read_works_csv(root / "data" / "sample" / "works_sample_200.csv")
    assert len(rows) == 200
    assert io.REQUIRED_RAW_COLUMNS[0] in rows[0]
    assert {"title", "keywords", "primary_topic"} <= set(rows[0])


def test_read_works_csv_missing_column_raises(tmp_path):
    broken = tmp_path / "broken.csv"
    with broken.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["openalex_id", "title", "publication_year"])
        writer.writerow(["W1", "A title", "2024"])
    with pytest.raises(DataSchemaError, match="missing required columns"):
        io.read_works_csv(broken)


def test_read_works_csv_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        io.read_works_csv(tmp_path / "does_not_exist.csv")


def test_parse_raw_keywords_cleans_and_deduplicates():
    parsed = parse_raw_keywords("Generative AI| LLMs |generative ai|| ChatGPT ")
    assert parsed == ("generative ai", "llms", "chatgpt")
    assert parse_raw_keywords(None) == ()


def test_paper_from_row_parses_types_and_rejects_missing_fields():
    row = {
        "openalex_id": "W123",
        "title": "  A study of ChatGPT  ",
        "publication_year": "2024",
        "type": "article",
        "primary_topic": "Artificial Intelligence in Education",
        "keywords": "Generative AI|ChatGPT",
        "n_authors": "3",
        "is_oa": "True",
        "cited_by_count": "12",
        "fwci": "",
    }
    paper = Paper.from_row(row)
    assert paper.title == "A study of ChatGPT"
    assert paper.year == 2024
    assert paper.keywords == ("generative ai", "chatgpt")
    assert paper.n_authors == 3 and paper.is_oa is True and paper.cited_by_count == 12
    assert paper.fwci is None

    with pytest.raises(DataSchemaError, match="empty title"):
        Paper.from_row({**row, "title": "   "})
    incomplete = {key: value for key, value in row.items() if key != "keywords"}
    with pytest.raises(DataSchemaError, match="missing required columns"):
        Paper.from_row(incomplete)


def test_corpus_from_rows_reports_row_index(make_paper):
    good = {
        "openalex_id": "W1",
        "title": "Good paper",
        "publication_year": "2024",
        "type": "article",
        "primary_topic": "Artificial Intelligence in Education",
        "keywords": "generative ai",
    }
    bad = {**good, "openalex_id": "W2", "publication_year": "not-a-year"}
    with pytest.raises(DataSchemaError, match=r"row 1"):
        Corpus.from_rows([good, bad])
    corpus = Corpus([make_paper("W1"), make_paper("W2", year=2025)])
    assert corpus.year_counts() == {2024: 1, 2025: 1}
