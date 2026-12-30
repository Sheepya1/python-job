"""Tests for synonym merging, stop-words and lexicon validation."""

from __future__ import annotations

import pytest

from genaiedu import analyze, keywords
from genaiedu.keywords import KeywordLexicon, LexiconError, load_lexicon


def test_normalise_merges_synonyms_and_drops_stopwords(lexicon):
    result = lexicon.normalise(
        "LLMs|GenAI|machine learning|ChatGPT-4|AI ethics in education|large language model"
    )
    assert result == (
        "Large language models",
        "Generative AI",
        "ChatGPT / GPT",
        "AI ethics",
    )


def test_normalise_handles_missing_and_duplicates(lexicon):
    assert lexicon.normalise(None) == ()
    assert lexicon.normalise("") == ()
    assert lexicon.normalise("Generative AI|generative ai|GENAI") == ("Generative AI",)


def test_role_context_versus_concept(lexicon):
    assert lexicon.role("Generative AI") == "context"
    assert lexicon.role("AI literacy") == "concept"
    assert lexicon.role("Unknown term") == "concept"


def test_load_lexicon_rejects_conflicting_aliases(tmp_path):
    synonyms = tmp_path / "synonyms.yaml"
    synonyms.write_text(
        "version: 1\ngroups:\n"
        "  - canonical: A\n    aliases: [shared]\n"
        "  - canonical: B\n    aliases: [shared]\n",
        encoding="utf-8",
    )
    stopwords = tmp_path / "stopwords.yaml"
    stopwords.write_text("version: 1\nremoved: []\ncontext_terms: []\n", encoding="utf-8")
    with pytest.raises(LexiconError, match="assigned to both"):
        load_lexicon(synonyms, stopwords)


def test_load_lexicon_rejects_missing_groups(tmp_path):
    synonyms = tmp_path / "synonyms.yaml"
    synonyms.write_text("version: 1\n", encoding="utf-8")
    stopwords = tmp_path / "stopwords.yaml"
    stopwords.write_text("version: 1\nremoved: []\ncontext_terms: []\n", encoding="utf-8")
    with pytest.raises(LexiconError, match="non-empty 'groups'"):
        load_lexicon(synonyms, stopwords)


def test_synonym_impact_table_known_answer():
    raw = [["llm", "chatgpt"], ["llm", "education"], ["generative ai", "chatgpt"]]
    normalised = [
        ["Large language models", "ChatGPT / GPT"],
        ["Large language models", "education"],
        ["Generative AI", "ChatGPT / GPT"],
    ]
    table = analyze.synonym_impact(raw, normalised, top_n=2)
    assert table.shape == (2, 5)
    assert table.loc[0, "before_df"] == 2 and table.loc[0, "after_df"] == 2
    assert set(table["before_keyword"]) == {"llm", "chatgpt"}
