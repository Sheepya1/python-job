"""Statistical analyses for the GenAI x education bibliometric pipeline."""

from __future__ import annotations

import itertools
import math
import random
from collections import Counter
from typing import Iterable, Mapping, Sequence

import networkx as nx
import pandas as pd

from .keywords import KeywordLexicon
from .models import Paper

VALID_METRICS = {"cosine", "jaccard", "raw"}


def yearly_counts(papers: Sequence[Paper], years: Sequence[int] | None = None) -> pd.DataFrame:
    """Return paper counts and shares per publication year."""
    papers = list(papers)
    n = len(papers)
    counts = Counter(paper.year for paper in papers if paper.year is not None)
    year_list = list(years) if years is not None else sorted(counts)
    rows = [
        {"year": int(year), "n_papers": int(counts.get(year, 0)), "share": round(counts.get(year, 0) / n, 4) if n else 0.0}
        for year in year_list
    ]
    return pd.DataFrame(rows, columns=["year", "n_papers", "share"])


def yearly_type_counts(
    papers: Sequence[Paper], keep_types: Sequence[str], years: Sequence[int]
) -> pd.DataFrame:
    """Return a year x document-type count matrix (including zero cells)."""
    counts = Counter((paper.year, paper.type) for paper in papers)
    rows = []
    for year in years:
        row: dict[str, int | object] = {"year": int(year)}
        for doc_type in keep_types:
            row[doc_type] = int(counts.get((year, doc_type), 0))
        row["total"] = sum(int(row[t]) for t in keep_types)
        rows.append(row)
    return pd.DataFrame(rows, columns=["year", *keep_types, "total"])


def topic_profile(papers: Sequence[Paper], top_n: int = 15) -> pd.DataFrame:
    """Return the most frequent OpenAlex primary topics."""
    papers = list(papers)
    n = len(papers)
    counts = Counter(paper.primary_topic for paper in papers if paper.primary_topic)
    rows = [
        {"primary_topic": topic, "n_papers": count, "share": round(count / n, 4) if n else 0.0}
        for topic, count in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:top_n]
    ]
    return pd.DataFrame(rows, columns=["primary_topic", "n_papers", "share"])


def document_frequency(
    papers: Sequence[Paper], min_df: int, context_terms: Iterable[str] = ()
) -> pd.DataFrame:
    """Return keyword document frequency, share, inclusion flag and role."""
    papers = list(papers)
    n = len(papers)
    context = {term.lower() for term in context_terms}
    counts = Counter(keyword for paper in papers for keyword in set(paper.keywords))
    ordered = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0].lower()))
    rows = [
        {
            "rank": rank,
            "keyword": keyword,
            "df": int(count),
            "share": round(count / n, 4) if n else 0.0,
            "included": bool(count >= min_df),
            "role": "context" if keyword.lower() in context else "concept",
        }
        for rank, (keyword, count) in enumerate(ordered, start=1)
    ]
    return pd.DataFrame(rows, columns=["rank", "keyword", "df", "share", "included", "role"])


def select_network_keywords(
    freq_df: pd.DataFrame, min_df: int, exclude_context: bool = True
) -> list[str]:
    """Select keywords for the co-occurrence network, deterministically ordered."""
    frame = freq_df[freq_df["df"] >= min_df]
    if exclude_context:
        frame = frame[frame["role"] != "context"]
    frame = frame.assign(_sort_key=frame["keyword"].str.lower())
    frame = frame.sort_values(["df", "_sort_key"], ascending=[False, True], kind="mergesort")
    return frame["keyword"].tolist()


def keyword_year_long(
    papers: Sequence[Paper], keywords: Sequence[str], years: Sequence[int]
) -> pd.DataFrame:
    """Return long-format counts and shares of keywords per year."""
    papers = list(papers)
    keyword_set = set(keywords)
    n_by_year = Counter(paper.year for paper in papers)
    counts: Counter[tuple[str, int]] = Counter()
    for paper in papers:
        if paper.year is None:
            continue
        for keyword in set(paper.keywords):
            if keyword in keyword_set:
                counts[(keyword, paper.year)] += 1
    rows = []
    for keyword in keywords:
        for year in years:
            n_year = int(n_by_year.get(year, 0))
            count = int(counts.get((keyword, year), 0))
            rows.append(
                {
                    "keyword": keyword,
                    "year": int(year),
                    "n_papers": n_year,
                    "count": count,
                    "share": round(count / n_year, 4) if n_year else float("nan"),
                }
            )
    return pd.DataFrame(rows, columns=["keyword", "year", "n_papers", "count", "share"])


def period_comparison(
    papers: Sequence[Paper],
    keywords: Sequence[str],
    early: Sequence[int],
    late: Sequence[int],
) -> pd.DataFrame:
    """Compare keyword shares (percentage points) between two periods."""
    papers = list(papers)
    early_set, late_set = set(early), set(late)
    early_docs = [p for p in papers if p.year in early_set]
    late_docs = [p for p in papers if p.year in late_set]
    n_early, n_late = len(early_docs), len(late_docs)
    keyword_set = set(keywords)
    df_total = Counter(k for p in papers for k in set(p.keywords) if k in keyword_set)
    count_early = Counter(k for p in early_docs for k in set(p.keywords) if k in keyword_set)
    count_late = Counter(k for p in late_docs for k in set(p.keywords) if k in keyword_set)
    rows = []
    for keyword in keywords:
        share_e = count_early.get(keyword, 0) / n_early if n_early else 0.0
        share_l = count_late.get(keyword, 0) / n_late if n_late else 0.0
        rows.append(
            {
                "keyword": keyword,
                "df_total": int(df_total.get(keyword, 0)),
                "n_early": n_early,
                "n_late": n_late,
                "count_early": int(count_early.get(keyword, 0)),
                "share_early": round(share_e, 4),
                "count_late": int(count_late.get(keyword, 0)),
                "share_late": round(share_l, 4),
                "diff_pp": round((share_l - share_e) * 100, 2),
            }
        )
    frame = pd.DataFrame(
        rows,
        columns=[
            "keyword",
            "df_total",
            "n_early",
            "n_late",
            "count_early",
            "share_early",
            "count_late",
            "share_late",
            "diff_pp",
        ],
    )
    return frame.sort_values(["diff_pp", "keyword"], ascending=[False, True]).reset_index(drop=True)


def cooccurrence(
    papers: Sequence[Paper],
    keywords: Sequence[str],
    min_count: int = 3,
    metric: str = "cosine",
    min_association: float = 0.0,
) -> pd.DataFrame:
    """Compute keyword co-occurrence edges with an association strength.

    Args:
        papers: corpus with normalised keyword tuples.
        keywords: node vocabulary; only these keywords are counted.
        min_count: minimum raw co-occurrence count required for an edge.
        metric: ``cosine`` (Salton cosine), ``jaccard`` or ``raw``.
        min_association: minimum association strength required for an edge.

    Raises:
        ValueError: for an unknown metric or invalid thresholds.
    """
    if metric not in VALID_METRICS:
        raise ValueError(f"unknown association metric: {metric!r}")
    if min_count < 1:
        raise ValueError(f"min_count must be >= 1, got {min_count}")
    if min_association < 0:
        raise ValueError(f"min_association must be >= 0, got {min_association}")
    keyword_list = list(keywords)
    if len(set(keyword_list)) != len(keyword_list):
        raise ValueError("keywords must be unique")
    index = {keyword: position for position, keyword in enumerate(keyword_list)}
    df = Counter()
    pairs: Counter[tuple[int, int]] = Counter()
    for paper in papers:
        present = sorted({index[keyword] for keyword in paper.keywords if keyword in index})
        for position in present:
            df[keyword_list[position]] += 1
        for first, second in itertools.combinations(present, 2):
            pairs[(first, second)] += 1
    rows = []
    for (first, second), count in pairs.items():
        if count < min_count:
            continue
        df_first = df[keyword_list[first]]
        df_second = df[keyword_list[second]]
        if metric == "cosine":
            association = count / math.sqrt(df_first * df_second) if df_first and df_second else 0.0
        elif metric == "jaccard":
            union = df_first + df_second - count
            association = count / union if union else 0.0
        else:
            association = float(count)
        if association < min_association:
            continue
        rows.append(
            {
                "keyword_a": keyword_list[first],
                "keyword_b": keyword_list[second],
                "cooccurrence": int(count),
                "association": round(float(association), 6),
            }
        )
    frame = pd.DataFrame(
        rows, columns=["keyword_a", "keyword_b", "cooccurrence", "association"]
    )
    if not frame.empty:
        frame = frame.sort_values(
            ["association", "cooccurrence", "keyword_a", "keyword_b"],
            ascending=[False, False, True, True],
        ).reset_index(drop=True)
    return frame


def build_graph(
    edges: pd.DataFrame,
    nodes: Sequence[str],
    df_map: Mapping[str, int],
) -> nx.Graph:
    """Build an undirected weighted keyword graph from an edge table."""
    graph = nx.Graph()
    for node in nodes:
        graph.add_node(node, df=int(df_map.get(node, 0)))
    for row in edges.itertuples(index=False):
        if row.keyword_a in graph and row.keyword_b in graph:
            graph.add_edge(
                row.keyword_a,
                row.keyword_b,
                weight=float(row.association),
                count=int(row.cooccurrence),
            )
    return graph


def detect_communities(
    graph: nx.Graph, seed: int = 42, resolution: float = 1.0
) -> dict[str, int]:
    """Detect Louvain communities; label them 1..k by descending size then name.

    Raises:
        ValueError: if resolution is not positive.
    """
    if resolution <= 0:
        raise ValueError(f"resolution must be positive, got {resolution}")
    if graph.number_of_nodes() == 0:
        return {}
    raw = nx.community.louvain_communities(graph, weight="weight", resolution=resolution, seed=seed)
    ordered = sorted((set(block) for block in raw), key=lambda block: (-len(block), sorted(block)))
    mapping: dict[str, int] = {}
    for cluster_id, block in enumerate(ordered, start=1):
        for node in block:
            mapping[node] = cluster_id
    return mapping


def community_summary(
    graph: nx.Graph,
    communities: Mapping[str, int],
    df_map: Mapping[str, int],
) -> pd.DataFrame:
    """Summarise communities and compute Callon-style centrality and density."""
    groups: dict[int, list[str]] = {}
    for node, cluster_id in communities.items():
        groups.setdefault(int(cluster_id), []).append(node)
    rows = []
    for cluster_id in sorted(groups):
        members = sorted(groups[cluster_id], key=lambda node: (-df_map.get(node, 0), node.lower()))
        member_set = set(members)
        internal = [
            float(data.get("weight", 0.0))
            for u, v, data in graph.edges(data=True)
            if u in member_set and v in member_set
        ]
        external = [
            float(data.get("weight", 0.0))
            for u, v, data in graph.edges(data=True)
            if (u in member_set) != (v in member_set)
        ]
        rows.append(
            {
                "cluster": int(cluster_id),
                "n_concepts": len(members),
                "df_sum": int(sum(df_map.get(node, 0) for node in members)),
                "density": round(sum(internal) / len(internal), 4) if internal else 0.0,
                "centrality": round(sum(external), 4),
                "concepts": "; ".join(members),
                "top_concepts": "; ".join(members[:3]),
                "label": " / ".join(members[:2]),
            }
        )
    return pd.DataFrame(
        rows,
        columns=[
            "cluster",
            "n_concepts",
            "df_sum",
            "density",
            "centrality",
            "concepts",
            "top_concepts",
            "label",
        ],
    )


def thematic_map(cluster_df: pd.DataFrame, min_concepts: int = 2) -> pd.DataFrame:
    """Add median-split quadrants to communities with enough concepts.

    Quadrants follow the Callon convention: high centrality + high density =
    motor themes; high centrality + low density = basic/transversal; low
    centrality + high density = niche; low + low = emerging/declining.
    """
    columns = [
        "cluster",
        "n_concepts",
        "df_sum",
        "density",
        "centrality",
        "top_concepts",
        "label",
        "centrality_median",
        "density_median",
        "quadrant",
    ]
    subset = cluster_df[cluster_df["n_concepts"] >= min_concepts].copy()
    if subset.empty:
        return pd.DataFrame(columns=columns)
    centrality_median = float(subset["centrality"].median())
    density_median = float(subset["density"].median())

    def _quadrant(row: pd.Series) -> str:
        """Return the Callon quadrant label for one cluster row."""
        high_centrality = float(row["centrality"]) >= centrality_median
        high_density = float(row["density"]) >= density_median
        if high_centrality and high_density:
            return "Motor themes"
        if high_centrality and not high_density:
            return "Basic / transversal"
        if not high_centrality and high_density:
            return "Niche themes"
        return "Emerging or declining"

    subset["centrality_median"] = round(centrality_median, 4)
    subset["density_median"] = round(density_median, 4)
    subset["quadrant"] = subset.apply(_quadrant, axis=1)
    return subset[columns].reset_index(drop=True)


def adjusted_rand_index(labels_a: Sequence[object], labels_b: Sequence[object]) -> float:
    """Adjusted Rand index for two labelings of the same items.

    Raises:
        ValueError: if the labelings have different lengths or are empty.
    """
    first, second = list(labels_a), list(labels_b)
    if len(first) != len(second):
        raise ValueError("labelings must have the same length")
    if not first:
        raise ValueError("labelings must not be empty")
    n = len(first)
    if n == 1:
        return 1.0
    contingency = Counter(zip(first, second))
    sum_comb_cells = sum(math.comb(value, 2) for value in contingency.values())
    rows = Counter(first)
    cols = Counter(second)
    sum_comb_rows = sum(math.comb(value, 2) for value in rows.values())
    sum_comb_cols = sum(math.comb(value, 2) for value in cols.values())
    total_pairs = math.comb(n, 2)
    expected = sum_comb_rows * sum_comb_cols / total_pairs
    maximum = 0.5 * (sum_comb_rows + sum_comb_cols)
    denominator = maximum - expected
    if denominator == 0:
        return 1.0 if sum_comb_cells == maximum else 0.0
    return (sum_comb_cells - expected) / denominator


def sensitivity_analysis(
    papers: Sequence[Paper],
    lexicon: KeywordLexicon,
    min_df_grid: Sequence[int],
    min_assoc_grid: Sequence[float],
    resolution_grid: Sequence[float],
    base: tuple[int, float, float] = (20, 0.08, 1.0),
    min_count: int = 3,
    metric: str = "cosine",
    seed: int = 42,
) -> pd.DataFrame:
    """Run the network pipeline over a parameter grid and track stability (ARI)."""

    def _partition(min_df: int, min_assoc: float, resolution: float):
        """Build communities for one (min_df, min_association, resolution) setting."""
        freq = document_frequency(papers, min_df, lexicon.context_terms)
        nodes = select_network_keywords(freq, min_df, exclude_context=True)
        edges = cooccurrence(
            papers,
            nodes,
            min_count=min_count,
            metric=metric,
            min_association=min_assoc,
        )
        df_map = dict(zip(freq["keyword"], freq["df"]))
        graph = build_graph(edges, nodes, df_map)
        labels = detect_communities(graph, seed=seed, resolution=resolution)
        return nodes, edges, graph, labels

    base_nodes, _, _, base_labels = _partition(*base)
    rows = []
    for min_df in min_df_grid:
        for min_assoc in min_assoc_grid:
            for resolution in resolution_grid:
                nodes, edges, graph, labels = _partition(min_df, min_assoc, resolution)
                groups: dict[int, int] = Counter(labels.values())
                modularity = 0.0
                if graph.number_of_edges() > 0 and groups:
                    partition = [{n for n, c in labels.items() if c == cid} for cid in sorted(groups)]
                    modularity = float(nx.community.modularity(graph, partition, weight="weight"))
                common = [node for node in nodes if node in base_labels]
                ari = (
                    adjusted_rand_index([base_labels[n] for n in common], [labels[n] for n in common])
                    if len(common) >= 2
                    else float("nan")
                )
                rows.append(
                    {
                        "min_df": int(min_df),
                        "min_association": float(min_assoc),
                        "resolution": float(resolution),
                        "n_nodes": len(nodes),
                        "n_edges": int(graph.number_of_edges()),
                        "n_communities": len(groups),
                        "n_substantive_communities": int(sum(1 for size in groups.values() if size >= 2)),
                        "largest_community": int(max(groups.values())) if groups else 0,
                        "n_isolates": int(sum(1 for node in graph.nodes if graph.degree(node) == 0)),
                        "modularity": round(modularity, 4),
                        "ari_vs_base": round(float(ari), 4) if not math.isnan(ari) else float("nan"),
                    }
                )
    frame = pd.DataFrame(rows)
    return frame.sort_values(["min_df", "min_association", "resolution"]).reset_index(drop=True)


def negative_control(
    papers: Sequence[Paper],
    keywords: Sequence[str],
    early: Sequence[int],
    late: Sequence[int],
    n_permutations: int = 200,
    seed: int = 42,
) -> tuple[pd.DataFrame, dict[str, float | int]]:
    """Permutation test: shuffle period labels and recompute share changes.

    Returns a long table (observed + permutations) and a summary dictionary.
    """
    if n_permutations < 1:
        raise ValueError("n_permutations must be >= 1")
    papers = list(papers)
    keyword_set = set(keywords)
    early_set, late_set = set(early), set(late)
    included = [paper for paper in papers if paper.year in early_set or paper.year in late_set]
    if not included:
        raise ValueError("no papers in the requested periods")
    true_labels = [paper.year in early_set for paper in included]
    keyword_sets = [set(paper.keywords) & keyword_set for paper in included]

    def _stats(labels: Sequence[bool]) -> tuple[float, float]:
        """Return the mean and maximum absolute share shift for one label vector."""
        n_early = sum(labels)
        n_late = len(labels) - n_early
        early_counts: Counter[str] = Counter()
        late_counts: Counter[str] = Counter()
        for flag, present in zip(labels, keyword_sets):
            if flag:
                early_counts.update(present)
            else:
                late_counts.update(present)
        diffs = []
        for keyword in keywords:
            share_e = early_counts.get(keyword, 0) / n_early if n_early else 0.0
            share_l = late_counts.get(keyword, 0) / n_late if n_late else 0.0
            diffs.append((share_l - share_e) * 100)
        return (sum(abs(d) for d in diffs) / len(diffs), max(abs(d) for d in diffs)) if diffs else (0.0, 0.0)

    observed_mean, observed_max = _stats(true_labels)
    rng = random.Random(seed)
    labels = list(true_labels)
    rows = [{"kind": "observed", "permutation": 0, "mean_abs_pp": round(observed_mean, 3), "max_abs_pp": round(observed_max, 3)}]
    null_means: list[float] = []
    null_maxes: list[float] = []
    for index in range(1, n_permutations + 1):
        rng.shuffle(labels)
        mean_abs, max_abs = _stats(labels)
        null_means.append(mean_abs)
        null_maxes.append(max_abs)
        rows.append(
            {
                "kind": "permutation",
                "permutation": index,
                "mean_abs_pp": round(mean_abs, 3),
                "max_abs_pp": round(max_abs, 3),
            }
        )
    sorted_means = sorted(null_means)
    p95_index = min(len(sorted_means) - 1, int(math.ceil(0.95 * len(sorted_means))) - 1)
    summary = {
        "n_permutations": int(n_permutations),
        "n_keywords": len(keywords),
        "observed_mean_abs_pp": round(observed_mean, 3),
        "observed_max_abs_pp": round(observed_max, 3),
        "null_mean_of_mean_abs_pp": round(sum(null_means) / len(null_means), 3),
        "null_p95_mean_abs_pp": round(sorted_means[p95_index], 3),
        "null_p95_max_abs_pp": round(sorted(null_maxes)[p95_index], 3),
        "permutation_p": round(
            (1 + sum(1 for value in null_means if value >= observed_mean)) / (n_permutations + 1), 4
        ),
    }
    return pd.DataFrame(rows), summary


def synonym_impact(
    raw_keyword_lists: Sequence[Sequence[str]],
    normalised_keyword_lists: Sequence[Sequence[str]],
    top_n: int = 20,
) -> pd.DataFrame:
    """Side-by-side top-N keywords before and after synonym merging."""
    raw_counts = Counter(keyword for words in raw_keyword_lists for keyword in set(words))
    norm_counts = Counter(keyword for words in normalised_keyword_lists for keyword in set(words))
    raw_top = sorted(raw_counts.items(), key=lambda kv: (-kv[1], kv[0].lower()))[:top_n]
    norm_top = sorted(norm_counts.items(), key=lambda kv: (-kv[1], kv[0].lower()))[:top_n]
    rows = []
    for position in range(top_n):
        before = raw_top[position] if position < len(raw_top) else ("", 0)
        after = norm_top[position] if position < len(norm_top) else ("", 0)
        rows.append(
            {
                "rank": position + 1,
                "before_keyword": before[0],
                "before_df": int(before[1]),
                "after_keyword": after[0],
                "after_df": int(after[1]),
            }
        )
    return pd.DataFrame(
        rows, columns=["rank", "before_keyword", "before_df", "after_keyword", "after_df"]
    )
