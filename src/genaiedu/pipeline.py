"""End-to-end configurable pipeline for the GenAI x education study."""

from __future__ import annotations

import logging
import platform
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import networkx as nx
import pandas as pd

from . import __version__, analyze, clean, io, keywords, viz
from .models import Corpus

LOGGER = logging.getLogger("genaiedu")

CORPUS_COLUMNS = [
    "openalex_id",
    "doi",
    "title",
    "publication_year",
    "publication_date",
    "type",
    "language",
    "venue",
    "publisher",
    "primary_topic",
    "subfield",
    "field",
    "keywords",
    "n_authors",
    "first_author",
    "countries",
    "is_oa",
    "cited_by_count",
    "fwci",
    "query_groups",
    "landing_page_url",
]

FLOW_STEPS = {
    "raw_snapshot": "0. Raw snapshot",
    "year_window": "1. Year 2023–2026",
    "genai_x_education": "2. GenAI × education",
    "document_type": "3. Document types",
    "dedup": "4. DOI/title deduplicated",
}


def _resolve(root: Path, value: str | Path) -> Path:
    """Resolve a config path against the project root unless it is absolute."""
    path = Path(value)
    return path if path.is_absolute() else (root / path).resolve()


def _display_path(path: Path, root: Path) -> str:
    """Return a project-relative POSIX path when possible, else the absolute path."""
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(path)


def _setup_logging(log_path: Path) -> None:
    """Send INFO logs to both the run log file and the console."""
    LOGGER.setLevel(logging.INFO)
    for handler in list(LOGGER.handlers):
        handler.close()
        LOGGER.removeHandler(handler)
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    file_handler = logging.FileHandler(log_path, mode="w", encoding="utf-8")
    file_handler.setFormatter(formatter)
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setFormatter(formatter)
    LOGGER.addHandler(file_handler)
    LOGGER.addHandler(console_handler)
    LOGGER.propagate = False
    for noisy in (
        "matplotlib",
        "matplotlib.font_manager",
        "matplotlib.mathtext",
        "fontTools",
        "fontTools.subset",
        "adjustText",
        "PIL",
    ):
        logging.getLogger(noisy).setLevel(logging.ERROR)


def _paper_rows(papers: list) -> list[dict[str, Any]]:
    """Serialise papers into the column order used by corpus_filtered.csv."""
    rows = []
    for paper in papers:
        rows.append(
            {
                "openalex_id": paper.openalex_id,
                "doi": paper.doi,
                "title": paper.title,
                "publication_year": paper.year,
                "publication_date": paper.publication_date,
                "type": paper.type,
                "language": paper.language,
                "venue": paper.venue,
                "publisher": paper.publisher,
                "primary_topic": paper.primary_topic,
                "subfield": paper.subfield,
                "field": paper.field,
                "keywords": "; ".join(paper.keywords),
                "n_authors": paper.n_authors,
                "first_author": paper.first_author,
                "countries": paper.countries,
                "is_oa": paper.is_oa,
                "cited_by_count": paper.cited_by_count,
                "fwci": "" if paper.fwci is None else paper.fwci,
                "query_groups": paper.query_groups,
                "landing_page_url": paper.landing_page_url,
            }
        )
    return rows


def _modularity(graph: nx.Graph, communities: dict[str, int]) -> float:
    """Weighted Newman modularity of a partition, 0.0 for empty graphs."""
    if graph.number_of_edges() == 0 or not communities:
        return 0.0
    parts = []
    for cluster_id in sorted(set(communities.values())):
        parts.append({node for node, cid in communities.items() if cid == cluster_id})
    return float(nx.community.modularity(graph, parts, weight="weight"))


def run_pipeline(config_path: str | Path, output_root: str | Path | None = None) -> dict[str, Any]:
    """Run the full pipeline described by ``config_path``.

    Args:
        config_path: path to a YAML configuration (e.g. ``config.example.yaml``).
        output_root: optional override for the output directory (used by tests).

    Returns:
        The summary dictionary also written to ``run_summary.json``.
    """
    config_file = Path(config_path).resolve()
    root = config_file.parent
    config = io.load_yaml(config_file)
    seed = int(config.get("seed", 42))
    paths = config.get("paths") or {}
    raw_path = _resolve(root, paths.get("raw", "data/raw/works_openalex_hai_2026-11-23.csv.gz"))
    queries_path = _resolve(root, paths.get("queries", "configs/queries.yaml"))
    synonyms_path = _resolve(root, paths.get("synonyms", "configs/synonyms.yaml"))
    stopwords_path = _resolve(root, paths.get("stopwords", "configs/stopwords.yaml"))
    out_root = _resolve(root, output_root if output_root is not None else paths.get("outputs", "results"))
    tables_dir = io.ensure_dir(out_root / "tables")
    figures_dir = io.ensure_dir(out_root / "figures")
    log_path = out_root / "run.log"
    _setup_logging(log_path)

    started = datetime.now(timezone.utc)
    raw_sha = io.sha256_file(raw_path)
    LOGGER.info("genaiedu %s | python %s | %s", __version__, platform.python_version(), platform.platform())
    LOGGER.info("config: %s | seed: %s", config_file.name, seed)
    LOGGER.info("raw snapshot: %s | sha256=%s", raw_path.name, raw_sha)

    rules = clean.FilterRules.from_yaml(queries_path)
    lexicon = keywords.load_lexicon(synonyms_path, stopwords_path)
    rows = io.read_works_csv(raw_path)
    raw_corpus = Corpus.from_rows(rows)
    LOGGER.info("loaded %d raw records", len(raw_corpus))

    filter_result = clean.apply_filters(raw_corpus, rules)
    for stage in filter_result.stages:
        LOGGER.info("stage %-20s %6d -> %6d (-%d)", stage.name, stage.n_in, stage.n_out, stage.n_excluded)
    dedup = clean.deduplicate(filter_result.kept)
    LOGGER.info("dedup: %d -> %d (-%d duplicates)", len(filter_result.kept), len(dedup.kept), len(dedup.removed))

    raw_keyword_lists = [paper.keywords for paper in dedup.kept]
    normalised_papers = keywords.normalise_corpus_keywords(dedup.kept.papers, lexicon)
    corpus = Corpus(normalised_papers)
    n_papers = len(corpus)
    years = list(range(rules.min_year, rules.max_year + 1))
    LOGGER.info("final corpus: %d papers | by year %s", n_papers, corpus.year_counts())

    # ---------- screening funnel ----------
    flow_rows: list[dict[str, Any]] = [
        {
            "stage": "raw_snapshot",
            "step": FLOW_STEPS["raw_snapshot"],
            "criterion": "all records in the Kaggle/OpenAlex snapshot",
            "n_in": len(raw_corpus),
            "n_out": len(raw_corpus),
            "n_excluded": 0,
        }
    ]
    for stage in filter_result.stages:
        flow_rows.append(
            {
                "stage": stage.name,
                "step": FLOW_STEPS[stage.name],
                "criterion": stage.criterion,
                "n_in": stage.n_in,
                "n_out": stage.n_out,
                "n_excluded": stage.n_excluded,
            }
        )
    flow_rows.append(
        {
            "stage": "dedup",
            "step": FLOW_STEPS["dedup"],
            "criterion": "drop duplicates by normalised DOI or normalised title (keep most cited)",
            "n_in": len(filter_result.kept),
            "n_out": n_papers,
            "n_excluded": len(dedup.removed),
        }
    )
    flow_df = pd.DataFrame(flow_rows, columns=["stage", "step", "criterion", "n_in", "n_out", "n_excluded"])
    io.write_csv(flow_df.to_dict("records"), tables_dir / "screening_flow.csv", list(flow_df.columns))

    duplicate_fields = [
        "removed_id",
        "removed_title",
        "removed_year",
        "duplicate_of_id",
        "reason",
        "doi",
        "cited_by_count",
    ]
    io.write_csv(dedup.removed, tables_dir / "removed_duplicates.csv", duplicate_fields)
    io.write_csv(_paper_rows(corpus.papers), tables_dir / "corpus_filtered.csv", CORPUS_COLUMNS)

    # ---------- trends and keyword tables ----------
    yearly_df = analyze.yearly_counts(corpus, years)
    io.write_csv(yearly_df.to_dict("records"), tables_dir / "yearly_counts.csv", list(yearly_df.columns))
    yearly_type_df = analyze.yearly_type_counts(corpus, sorted(rules.keep_types), years)
    io.write_csv(yearly_type_df.to_dict("records"), tables_dir / "yearly_type_counts.csv", list(yearly_type_df.columns))
    topic_df = analyze.topic_profile(corpus, top_n=15)
    io.write_csv(topic_df.to_dict("records"), tables_dir / "topic_profile.csv", list(topic_df.columns))

    kw_cfg = config.get("keywords") or {}
    min_df = int(kw_cfg.get("min_df", 20))
    freq_df = analyze.document_frequency(corpus, min_df=min_df, context_terms=lexicon.context_terms)
    io.write_csv(freq_df.to_dict("records"), tables_dir / "keyword_frequency.csv", list(freq_df.columns))

    impact_df = analyze.synonym_impact(raw_keyword_lists, [paper.keywords for paper in corpus], top_n=20)
    io.write_csv(impact_df.to_dict("records"), tables_dir / "synonym_impact_top20.csv", list(impact_df.columns))

    included_keywords = freq_df.loc[freq_df["included"], "keyword"].tolist()
    keyword_year_df = analyze.keyword_year_long(corpus, included_keywords, years)
    io.write_csv(keyword_year_df.to_dict("records"), tables_dir / "keyword_year.csv", list(keyword_year_df.columns))

    analysis_cfg = config.get("analysis") or {}
    early = list(analysis_cfg.get("early_period", [2023, 2024]))
    late = list(analysis_cfg.get("late_period", [2025, 2026]))
    period_df = analyze.period_comparison(corpus, included_keywords, early, late)
    io.write_csv(period_df.to_dict("records"), tables_dir / "period_comparison.csv", list(period_df.columns))
    early_label = f"{early[0]}–{early[-1]}" if len(early) > 1 else str(early[0])
    late_label = f"{late[0]}–{late[-1]}" if len(late) > 1 else str(late[0])
    n_early = int(period_df["n_early"].iloc[0]) if len(period_df) else 0
    n_late = int(period_df["n_late"].iloc[0]) if len(period_df) else 0

    # ---------- co-occurrence network ----------
    cooc_cfg = config.get("cooccurrence") or {}
    metric = str(cooc_cfg.get("metric", "cosine"))
    min_count = int(cooc_cfg.get("min_count", 3))
    min_association = float(cooc_cfg.get("min_association", 0.08))
    resolution = float(cooc_cfg.get("resolution", 1.0))
    exclude_context = bool(cooc_cfg.get("context_terms_excluded", True))
    network_keywords = analyze.select_network_keywords(freq_df, min_df=min_df, exclude_context=exclude_context)
    edges_df = analyze.cooccurrence(
        corpus,
        network_keywords,
        min_count=min_count,
        metric=metric,
        min_association=min_association,
    )
    io.write_csv(edges_df.to_dict("records"), tables_dir / "cooccurrence_edges.csv", list(edges_df.columns))
    df_map = {row.keyword: int(row.df) for row in freq_df.itertuples(index=False)}
    graph = analyze.build_graph(edges_df, network_keywords, df_map)
    communities = analyze.detect_communities(graph, seed=seed, resolution=resolution)
    modularity = _modularity(graph, communities)
    cluster_df = analyze.community_summary(graph, communities, df_map)
    io.write_csv(cluster_df.to_dict("records"), tables_dir / "cluster_summary.csv", list(cluster_df.columns))
    thematic_df = analyze.thematic_map(cluster_df, min_concepts=2)
    io.write_csv(thematic_df.to_dict("records"), tables_dir / "thematic_map.csv", list(thematic_df.columns))
    LOGGER.info(
        "network: %d nodes, %d edges, %d communities (%d with >=2 concepts), modularity=%.4f",
        graph.number_of_nodes(),
        graph.number_of_edges(),
        len(set(communities.values())),
        int(sum(1 for size in Counter(communities.values()).values() if size >= 2)),
        modularity,
    )

    # ---------- robustness ----------
    sens_cfg = analysis_cfg.get("sensitivity") or {}
    sens_df = analyze.sensitivity_analysis(
        corpus,
        lexicon,
        min_df_grid=list(sens_cfg.get("min_df", [15, 20, 25])),
        min_assoc_grid=list(sens_cfg.get("min_association", [0.06, 0.08, 0.10])),
        resolution_grid=list(sens_cfg.get("resolution", [0.8, 1.0, 1.2])),
        base=(min_df, min_association, resolution),
        min_count=min_count,
        metric=metric,
        seed=seed,
    )
    io.write_csv(sens_df.to_dict("records"), tables_dir / "sensitivity.csv", list(sens_df.columns))

    n_permutations = int(analysis_cfg.get("negative_control_permutations", 200))
    control_df, control_summary = analyze.negative_control(
        corpus,
        network_keywords,
        early=early,
        late=late,
        n_permutations=n_permutations,
        seed=seed,
    )
    io.write_csv(control_df.to_dict("records"), tables_dir / "negative_control.csv", list(control_df.columns))
    LOGGER.info(
        "negative control: observed mean |Δ|=%.2f pp vs null p95=%.2f pp (p=%.4f)",
        control_summary["observed_mean_abs_pp"],
        control_summary["null_p95_mean_abs_pp"],
        control_summary["permutation_p"],
    )

    # ---------- figures ----------
    fig_cfg = config.get("figures") or {}
    dpi = int(fig_cfg.get("dpi", 300))
    formats = list(fig_cfg.get("formats", ["png", "pdf"]))
    figures: dict[str, Any] = {}
    figures["fig1"] = viz.plot_corpus_overview(
        flow_df,
        yearly_type_df,
        sorted(rules.keep_types),
        partial_year=rules.max_year,
        cutoff="2026-11-23",
        out_dir=figures_dir,
        dpi=dpi,
    )
    figures["fig2"] = viz.plot_top_keywords(
        freq_df,
        top_n=int(kw_cfg.get("top_frequency_plot", 20)),
        n_papers=n_papers,
        out_dir=figures_dir,
        dpi=dpi,
    )
    cluster_labels = {int(row.cluster): row.label for row in cluster_df.itertuples(index=False)}
    figures["fig3"] = viz.plot_cooccurrence_network(
        graph,
        communities,
        df_map,
        cluster_labels,
        out_dir=figures_dir,
        modularity=modularity,
        seed=seed,
        dpi=dpi,
    )
    figures["fig4"] = viz.plot_thematic_map(thematic_df, out_dir=figures_dir, dpi=dpi)
    heatmap_keywords = (
        freq_df[freq_df["role"] == "concept"].head(int(kw_cfg.get("top_heatmap", 15)))["keyword"].tolist()
    )
    share_matrix = keyword_year_df.pivot(index="keyword", columns="year", values="share")
    year_totals = dict(zip(yearly_df["year"].astype(int), yearly_df["n_papers"].astype(int)))
    figures["fig5"] = viz.plot_keyword_heatmap(
        share_matrix,
        heatmap_keywords,
        years=years,
        year_totals=year_totals,
        out_dir=figures_dir,
        dpi=dpi,
    )
    figures["fig6"] = viz.plot_period_change(
        period_df,
        context_terms=sorted(lexicon.context_terms),
        early_label=early_label,
        late_label=late_label,
        n_early=n_early,
        n_late=n_late,
        out_dir=figures_dir,
        dpi=dpi,
    )
    LOGGER.info("wrote %d figures to %s", len(figures), _display_path(figures_dir, root))

    # ---------- summary ----------
    ari_values = sens_df["ari_vs_base"].dropna().astype(float)
    summary: dict[str, Any] = {
        "package": "genaiedu",
        "version": __version__,
        "generated_at": started.isoformat(timespec="seconds"),
        "config": config_file.name,
        "seed": seed,
        "raw": {"file": raw_path.name, "sha256": raw_sha, "records": len(raw_corpus)},
        "screening": {
            "stages": [
                {"stage": stage.name, "n_in": stage.n_in, "n_out": stage.n_out, "n_excluded": stage.n_excluded}
                for stage in filter_result.stages
            ],
            "duplicates_removed": len(dedup.removed),
            "final_corpus": n_papers,
        },
        "corpus": {
            "n_papers": n_papers,
            "by_year": {str(year): count for year, count in corpus.year_counts().items()},
            "by_type": corpus.type_counts(),
            "n_venues": int(len({paper.venue for paper in corpus if paper.venue})),
        },
        "keywords": {
            "n_unique": int(len(freq_df)),
            "min_df": min_df,
            "n_at_min_df": int(freq_df["included"].sum()),
            "top10": [
                {"keyword": row.keyword, "df": int(row.df)}
                for row in freq_df.head(10).itertuples(index=False)
            ],
        },
        "network": {
            "nodes": int(graph.number_of_nodes()),
            "edges": int(graph.number_of_edges()),
            "min_count": min_count,
            "min_association": min_association,
            "resolution": resolution,
            "metric": metric,
            "communities": int(len(set(communities.values()))),
            "substantive_communities": int(sum(1 for size in Counter(communities.values()).values() if size >= 2)),
            "isolates": [node for node in graph.nodes if graph.degree(node) == 0],
            "modularity": round(modularity, 4),
        },
        "thematic_map": thematic_df[["cluster", "label", "quadrant"]].to_dict("records"),
        "period": {
            "early": early,
            "late": late,
            "n_early": n_early,
            "n_late": n_late,
            "top_gainers": period_df.head(5)[["keyword", "diff_pp"]].to_dict("records"),
            "top_decliners": period_df.tail(5)[["keyword", "diff_pp"]].iloc[::-1].to_dict("records"),
        },
        "robustness": {
            "sensitivity_runs": int(len(sens_df)),
            "ari_vs_base_min": round(float(ari_values.min()), 4) if len(ari_values) else None,
            "ari_vs_base_median": round(float(ari_values.median()), 4) if len(ari_values) else None,
            "ari_vs_base_max": round(float(ari_values.max()), 4) if len(ari_values) else None,
            "negative_control": control_summary,
        },
        "outputs": {
            "tables_dir": _display_path(tables_dir, root),
            "figures_dir": _display_path(figures_dir, root),
            "run_log": _display_path(log_path, root),
            "figures": {
                key: {fmt: _display_path(Path(value), root) for fmt, value in formats.items()}
                for key, formats in figures.items()
            },
        },
    }
    io.write_json(summary, tables_dir / "run_summary.json")
    LOGGER.info(
        "done in %.1f s; summary: %s",
        (datetime.now(timezone.utc) - started).total_seconds(),
        _display_path(tables_dir / "run_summary.json", root),
    )
    return summary
