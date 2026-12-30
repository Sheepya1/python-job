"""Known-answer and edge-case tests for the statistical analyses."""

from __future__ import annotations

import math

import networkx as nx
import pytest

from genaiedu import analyze
from genaiedu.models import Corpus


def test_adjusted_rand_index_known_values():
    assert analyze.adjusted_rand_index([0, 0, 1, 1], [0, 0, 1, 1]) == pytest.approx(1.0)
    assert analyze.adjusted_rand_index([0, 0, 1, 1], [1, 1, 0, 0]) == pytest.approx(1.0)
    assert analyze.adjusted_rand_index([0, 0, 1, 1], [0, 1, 0, 1]) == pytest.approx(-0.5)
    with pytest.raises(ValueError):
        analyze.adjusted_rand_index([0, 1], [0])
    with pytest.raises(ValueError):
        analyze.adjusted_rand_index([], [])


def test_document_frequency_and_selection():
    papers = Corpus(
        [
            _paper("W1", ("Generative AI", "AI literacy")),
            _paper("W2", ("Generative AI", "AI literacy")),
            _paper("W3", ("Generative AI", "ChatGPT / GPT")),
            _paper("W4", ("AI literacy",)),
        ]
    )
    freq = analyze.document_frequency(papers, min_df=2, context_terms=("generative ai",))
    table = {row.keyword: row for row in freq.itertuples(index=False)}
    assert table["Generative AI"].df == 3 and table["Generative AI"].role == "context"
    assert table["AI literacy"].df == 3 and table["AI literacy"].role == "concept"
    assert table["ChatGPT / GPT"].included is False
    assert analyze.select_network_keywords(freq, min_df=2, exclude_context=True) == ["AI literacy"]
    assert analyze.select_network_keywords(freq, min_df=2, exclude_context=False) == [
        "AI literacy",
        "Generative AI",
    ]


def test_cooccurrence_cosine_known_answer():
    # df(A)=3, df(B)=2, co-occurrence(A,B)=2 -> cosine = 2/sqrt(6) = 0.81649658...
    papers = Corpus(
        [
            _paper("W1", ("A", "B")),
            _paper("W2", ("A", "B")),
            _paper("W3", ("A",)),
            _paper("W4", ("C",)),
        ]
    )
    edges = analyze.cooccurrence(papers, ["A", "B", "C"], min_count=2, metric="cosine")
    assert len(edges) == 1
    row = edges.iloc[0]
    assert (row["keyword_a"], row["keyword_b"]) == ("A", "B")
    assert row["cooccurrence"] == 2
    assert row["association"] == pytest.approx(2 / math.sqrt(6), abs=1e-6)
    # min_count above the observed count removes the edge
    assert analyze.cooccurrence(papers, ["A", "B", "C"], min_count=3, metric="cosine").empty
    # an association threshold above 0.82 also removes it
    assert analyze.cooccurrence(papers, ["A", "B", "C"], min_count=1, metric="cosine", min_association=0.82).empty
    # Jaccard: 2 / (3 + 2 - 2) = 2/3
    jaccard = analyze.cooccurrence(papers, ["A", "B", "C"], min_count=2, metric="jaccard")
    assert jaccard.iloc[0]["association"] == pytest.approx(2 / 3, abs=1e-6)


def test_cooccurrence_rejects_invalid_arguments():
    papers = Corpus([_paper("W1", ("A", "B"))])
    with pytest.raises(ValueError, match="unknown association metric"):
        analyze.cooccurrence(papers, ["A", "B"], metric="pearson")
    with pytest.raises(ValueError, match="min_count"):
        analyze.cooccurrence(papers, ["A", "B"], min_count=0)
    with pytest.raises(ValueError, match="min_association"):
        analyze.cooccurrence(papers, ["A", "B"], min_association=-0.1)
    with pytest.raises(ValueError, match="unique"):
        analyze.cooccurrence(papers, ["A", "A"])


def test_detect_communities_two_cliques_known_structure():
    graph = nx.Graph()
    for left, right in [("A", "B"), ("B", "C"), ("A", "C"), ("D", "E"), ("E", "F"), ("D", "F")]:
        graph.add_edge(left, right, weight=1.0, count=10)
    graph.add_edge("C", "D", weight=0.05, count=1)
    labels = analyze.detect_communities(graph, seed=42, resolution=1.0)
    assert len(set(labels.values())) == 2
    assert labels["A"] == labels["B"] == labels["C"]
    assert labels["D"] == labels["E"] == labels["F"]
    assert labels["A"] != labels["D"]
    with pytest.raises(ValueError):
        analyze.detect_communities(graph, resolution=0.0)


def test_thematic_map_quadrants_known_answer():
    import pandas as pd

    clusters = pd.DataFrame(
        [
            {"cluster": 1, "n_concepts": 3, "df_sum": 100, "density": 0.9, "centrality": 9.0, "top_concepts": "a", "label": "a"},
            {"cluster": 2, "n_concepts": 3, "df_sum": 100, "density": 0.1, "centrality": 9.0, "top_concepts": "b", "label": "b"},
            {"cluster": 3, "n_concepts": 3, "df_sum": 100, "density": 0.9, "centrality": 1.0, "top_concepts": "c", "label": "c"},
            {"cluster": 4, "n_concepts": 3, "df_sum": 100, "density": 0.1, "centrality": 1.0, "top_concepts": "d", "label": "d"},
            {"cluster": 5, "n_concepts": 1, "df_sum": 10, "density": 0.0, "centrality": 0.0, "top_concepts": "e", "label": "e"},
        ]
    )
    result = analyze.thematic_map(clusters, min_concepts=2)
    assert list(result["quadrant"]) == [
        "Motor themes",
        "Basic / transversal",
        "Niche themes",
        "Emerging or declining",
    ]
    assert 5 not in set(result["cluster"])
    assert result["centrality_median"].iloc[0] == pytest.approx(5.0)


def test_period_comparison_known_shares():
    papers = Corpus(
        [
            _paper("W1", ("A", "B"), year=2023),
            _paper("W2", ("A",), year=2024),
            _paper("W3", ("A",), year=2025),
            _paper("W4", ("A", "C"), year=2026),
        ]
    )
    table = analyze.period_comparison(papers, ["A", "B", "C"], early=[2023, 2024], late=[2025, 2026])
    rows = {row.keyword: row for row in table.itertuples(index=False)}
    assert rows["A"].share_early == 1.0 and rows["A"].share_late == 1.0 and rows["A"].diff_pp == 0.0
    assert rows["B"].diff_pp == -50.0
    assert rows["C"].diff_pp == 50.0
    assert rows["A"].n_early == 2 and rows["A"].n_late == 2


def test_negative_control_shape_and_reproducibility():
    papers = Corpus(
        [_paper(f"W{i}", ("A", "B") if i % 2 else ("A",), year=2023 + (i % 4)) for i in range(40)]
    )
    table, summary = analyze.negative_control(papers, ["A", "B"], [2023, 2024], [2025, 2026], n_permutations=9, seed=7)
    assert len(table) == 10
    assert (table["kind"] == "observed").sum() == 1
    assert summary["n_permutations"] == 9
    again, summary_again = analyze.negative_control(papers, ["A", "B"], [2023, 2024], [2025, 2026], n_permutations=9, seed=7)
    assert summary == summary_again
    assert table["mean_abs_pp"].tolist() == again["mean_abs_pp"].tolist()


def _paper(identifier: str, keywords: tuple[str, ...], year: int = 2024):
    from genaiedu.models import Paper

    return Paper(
        openalex_id=identifier,
        title=f"Paper {identifier}",
        year=year,
        type="article",
        primary_topic="Artificial Intelligence in Education",
        keywords=keywords,
    )
