"""Paper-style figures for the GenAI x education bibliometric pipeline."""

from __future__ import annotations

import warnings
from pathlib import Path
from typing import Mapping, Sequence

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from adjustText import adjust_text  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

# Okabe-Ito colour-blind-safe palette
BLUE = "#0072B2"
SKY = "#56B4E9"
GREEN = "#009E73"
ORANGE = "#E69F00"
VERMILLION = "#D55E00"
PURPLE = "#CC79A7"
GREY = "#8C8C8C"
LIGHT_GREY = "#BDBDBD"

CLUSTER_COLORS = [BLUE, VERMILLION, GREEN, PURPLE, ORANGE, SKY, "#8B5E3C", GREY, "#333333"]
TYPE_COLORS = {
    "article": BLUE,
    "conference-paper": SKY,
    "preprint": ORANGE,
    "review": GREEN,
    "book-chapter": PURPLE,
}
TYPE_LABELS = {
    "article": "Journal article",
    "conference-paper": "Conference paper",
    "preprint": "Preprint",
    "review": "Review",
    "book-chapter": "Book chapter",
}


def setup_style() -> None:
    """Apply a consistent, compact journal-style matplotlib theme."""
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.titlesize": 10.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 9.2,
            "xtick.labelsize": 8.4,
            "ytick.labelsize": 8.4,
            "legend.fontsize": 8.0,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": "#444444",
            "axes.linewidth": 0.8,
            "grid.color": "#DDDDDD",
            "grid.linewidth": 0.6,
            "grid.linestyle": "--",
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    )


def _save(fig: plt.Figure, stem: str, out_dir: str | Path, dpi: int = 300, formats: Sequence[str] = ("png", "pdf")) -> dict[str, str]:
    """Save a figure in every requested format and return the written paths."""
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    written: dict[str, str] = {}
    for fmt in formats:
        target = out_path / f"{stem}.{fmt}"
        fig.savefig(target, dpi=dpi, format=fmt, bbox_inches="tight")
        written[fmt] = str(target)
    plt.close(fig)
    return written


def plot_corpus_overview(
    flow_df: pd.DataFrame,
    yearly_type_df: pd.DataFrame,
    types: Sequence[str],
    partial_year: int,
    cutoff: str,
    out_dir: str | Path,
    dpi: int = 300,
) -> dict[str, str]:
    """Figure 1: screening funnel plus yearly volume stacked by document type."""
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.6, 4.5), gridspec_kw={"width_ratios": [1.05, 1.18]}
    )

    # (a) screening funnel
    steps = flow_df["step"].tolist()
    counts = flow_df["n_out"].astype(int).tolist()
    y_positions = np.arange(len(steps))[::-1]
    ax1.barh(y_positions, counts, height=0.62, color=BLUE, alpha=0.9)
    ax1.set_yticks(y_positions)
    ax1.set_yticklabels(steps, fontsize=8.2)
    ax1.set_xlim(0, max(counts) * 1.22)
    for y, value in zip(y_positions, counts):
        ax1.text(value + max(counts) * 0.015, y, f"{value:,}", va="center", ha="left", fontsize=8.2)
    ax1.set_xlabel("Number of records")
    ax1.set_title("(a) Screening funnel", loc="left")
    ax1.grid(axis="x")
    ax1.set_axisbelow(True)

    # (b) yearly volume stacked by type
    years = yearly_type_df["year"].astype(int).tolist()
    x = np.arange(len(years))
    bottom = np.zeros(len(years))
    for doc_type in types:
        values = yearly_type_df[doc_type].astype(float).to_numpy()
        bars = ax2.bar(
            x,
            values,
            bottom=bottom,
            width=0.62,
            color=TYPE_COLORS.get(doc_type, GREY),
            edgecolor="white",
            linewidth=0.8,
            label=TYPE_LABELS.get(doc_type, doc_type),
        )
        if doc_type == "article":
            for bar, year in zip(bars, years):
                if year == partial_year:
                    bar.set_hatch("///")
        bottom += values
    totals = yearly_type_df["total"].astype(int).tolist()
    for xi, total in zip(x, totals):
        ax2.text(xi, total + max(totals) * 0.015, f"{total}", ha="center", va="bottom", fontsize=8.4, fontweight="bold")
    partial_idx = years.index(partial_year) if partial_year in years else None
    if partial_idx is not None:
        ax2.annotate(
            f"{partial_year} partial\n(data to {cutoff})",
            xy=(partial_idx, totals[partial_idx]),
            xytext=(partial_idx - 0.85, totals[partial_idx] * 1.18),
            fontsize=7.6,
            color="#555555",
            ha="center",
            arrowprops=dict(arrowstyle="-", color="#888888", lw=0.6),
        )
    ax2.set_xticks(x)
    ax2.set_xticklabels([str(year) for year in years])
    ax2.set_ylim(0, max(totals) * 1.28)
    ax2.set_ylabel("Papers")
    ax2.set_title("(b) Papers per year by document type", loc="left")
    ax2.grid(axis="y")
    ax2.set_axisbelow(True)
    ax2.legend(loc="upper left", frameon=False, ncol=2, fontsize=7.4)
    fig.tight_layout(w_pad=2.2)
    return _save(fig, "fig1_corpus_overview", out_dir, dpi)


def plot_top_keywords(
    freq_df: pd.DataFrame,
    top_n: int,
    n_papers: int,
    out_dir: str | Path,
    dpi: int = 300,
) -> dict[str, str]:
    """Figure 2: top-N keywords after synonym merging, coloured by role."""
    frame = freq_df.head(top_n).iloc[::-1].copy()
    values = frame["df"].astype(int).to_numpy()
    colors = [GREY if role == "context" else BLUE for role in frame["role"]]
    fig, ax = plt.subplots(figsize=(8.6, 6.4))
    ax.barh(np.arange(len(frame)), values, color=colors, height=0.7, alpha=0.95)
    ax.set_yticks(np.arange(len(frame)))
    ax.set_yticklabels(frame["keyword"].tolist(), fontsize=8.2)
    max_value = float(max(values)) if len(values) else 1.0
    for y, (value, share) in enumerate(zip(values, frame["share"].astype(float))):
        ax.text(value + max_value * 0.012, y, f"{value} ({share * 100:.1f}%)", va="center", ha="left", fontsize=7.6)
    ax.set_xlim(0, max_value * 1.22)
    ax.set_xlabel("Document frequency (number of papers)")
    ax.set_title(f"Top {top_n} keywords after synonym merging (N = {n_papers:,} papers)", loc="left")
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax.legend(
        handles=[
            Patch(facecolor=BLUE, label="substantive concept (used for network)"),
            Patch(facecolor=GREY, label="search / field term (listed only)"),
        ],
        loc="lower right",
        frameon=False,
    )
    fig.tight_layout()
    return _save(fig, "fig2_top_keywords", out_dir, dpi)


def _cluster_ring_layout(
    graph: nx.Graph, communities: Mapping[str, int], df_map: Mapping[str, int]
) -> dict[str, tuple[float, float]]:
    """Place communities on a ring and members on small circles inside each cluster.

    Isolated concepts (no edge above the threshold) are placed in a separate
    row below the ring so that they do not collide with community members.
    """
    import math

    groups: dict[int, list[str]] = {}
    for node in graph.nodes:
        groups.setdefault(int(communities[node]), []).append(node)
    for cid in groups:
        groups[cid].sort(key=lambda node: (-df_map.get(node, 0), node.lower()))
    main_clusters = sorted(cid for cid, members in groups.items() if len(members) >= 2)
    singles = sorted(
        (node for cid, members in groups.items() if len(members) == 1 for node in members),
        key=str.lower,
    )
    pos: dict[str, tuple[float, float]] = {}
    if main_clusters:
        ring_radius = 1.55 if len(main_clusters) > 1 else 0.0
        count = len(main_clusters)
        for index, cid in enumerate(main_clusters):
            angle = math.pi / 2 - 2 * math.pi * index / count
            cx, cy = ring_radius * math.cos(angle), ring_radius * math.sin(angle)
            members = groups[cid]
            radius = 0.20 + 0.028 * len(members)
            for position, node in enumerate(members):
                theta = 2 * math.pi * position / len(members) + math.pi / 2
                pos[node] = (cx + radius * math.cos(theta), cy + radius * math.sin(theta))
    if singles:
        xs = [x for x, _ in pos.values()] or [0.0]
        ys = [y for _, y in pos.values()] or [0.0]
        y_row = min(ys) - 0.95
        span = max(max(xs) - min(xs), 0.6)
        for index, node in enumerate(singles):
            fraction = (index + 1) / (len(singles) + 1)
            pos[node] = (min(xs) + fraction * span, y_row)
    return pos


def plot_cooccurrence_network(
    graph: nx.Graph,
    communities: Mapping[str, int],
    df_map: Mapping[str, int],
    cluster_labels: Mapping[int, str],
    out_dir: str | Path,
    modularity: float,
    seed: int = 42,
    dpi: int = 300,
) -> dict[str, str]:
    """Figure 3: co-occurrence network coloured by Louvain communities."""
    if graph.number_of_nodes() == 0:
        raise ValueError("cannot plot an empty network")
    fig, ax = plt.subplots(figsize=(12.6, 8.4))
    pos = _cluster_ring_layout(graph, communities, df_map)
    weights = [float(data.get("weight", 0.0)) for _, _, data in graph.edges(data=True)]
    w_max = max(weights) if weights else 1.0
    for u, v, data in graph.edges(data=True):
        ax.plot(
            [pos[u][0], pos[v][0]],
            [pos[u][1], pos[v][1]],
            color="#9E9E9E",
            linewidth=0.35 + 2.3 * float(data.get("weight", 0.0)) / w_max,
            alpha=0.42,
            zorder=1,
            solid_capstyle="round",
        )
    cluster_sizes = {cid: sum(1 for value in communities.values() if value == cid) for cid in set(communities.values())}
    for node in graph.nodes:
        cid = int(communities[node])
        isolated = graph.degree(node) == 0
        color = LIGHT_GREY if isolated else CLUSTER_COLORS[(cid - 1) % len(CLUSTER_COLORS)]
        ax.scatter(
            pos[node][0],
            pos[node][1],
            s=70 + 17 * np.sqrt(df_map.get(node, 1)),
            color=color,
            edgecolors="white",
            linewidths=1.0,
            zorder=3,
        )
    # light radial label placement, then de-overlap
    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]
    cx, cy = float(np.mean(xs)), float(np.mean(ys))
    sx, sy = max(float(np.std(xs)), 1e-6), max(float(np.std(ys)), 1e-6)
    texts = []
    for node in graph.nodes:
        x, y = pos[node]
        dx, dy = (x - cx) / sx, (y - cy) / sy
        norm = float(np.hypot(dx, dy)) or 1.0
        texts.append(
            ax.text(
                x + dx / norm * 0.05,
                y + dy / norm * 0.05,
                node,
                fontsize=7.1,
                color="#1A1A1A",
                zorder=5,
            )
        )
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Looks like you are using a tranform.*")
        adjust_text(
            texts,
            ax=ax,
            expand=(1.35, 1.6),
            force_text=(1.2, 1.6),
            force_points=(0.75, 1.15),
            arrowprops=dict(arrowstyle="-", color="#9E9E9E", lw=0.5, shrinkA=3, shrinkB=3),
            lim=900,
        )
    ax.set_xlim(min(xs) - 0.16, max(xs) + 0.16)
    ax.set_ylim(min(ys) - 0.22, max(ys) + 0.62)
    handles = []
    for cid in sorted(cluster_sizes):
        if cluster_sizes[cid] < 2:
            continue
        handles.append(
            Patch(
                facecolor=CLUSTER_COLORS[(cid - 1) % len(CLUSTER_COLORS)],
                label=f"C{cid}: {cluster_labels.get(cid, '')}",
            )
        )
    if any(size < 2 for size in cluster_sizes.values()):
        handles.append(Patch(facecolor=LIGHT_GREY, label="isolated concept (no edge above threshold)"))
    ax.legend(
        handles=handles,
        loc="upper left",
        bbox_to_anchor=(1.005, 1.0),
        fontsize=7.4,
        frameon=False,
        title="Louvain communities",
        title_fontsize=7.9,
    )
    ax.set_title(
        "Concept co-occurrence network "
        f"({graph.number_of_nodes()} concepts, {graph.number_of_edges()} edges; "
        f"Louvain modularity Q = {modularity:.2f}; edge width: cosine; node size: document frequency)",
        loc="left",
        fontsize=9.6,
        pad=14,
    )
    ax.axis("off")
    return _save(fig, "fig3_cooccurrence_network", out_dir, dpi)


def plot_thematic_map(
    thematic_df: pd.DataFrame,
    out_dir: str | Path,
    dpi: int = 300,
) -> dict[str, str]:
    """Figure 4: centrality-density thematic map (median-split quadrants)."""
    if thematic_df.empty:
        raise ValueError("thematic map requires at least one community with >= 2 concepts")
    frame = thematic_df.copy()
    fig, ax = plt.subplots(figsize=(8.4, 6.6))
    max_df = float(frame["df_sum"].max()) if len(frame) else 1.0
    sizes = 190 + 720 * (frame["df_sum"].astype(float) / max_df)
    colors = [CLUSTER_COLORS[(int(cid) - 1) % len(CLUSTER_COLORS)] for cid in frame["cluster"]]
    ax.scatter(
        frame["centrality"],
        frame["density"],
        s=sizes,
        c=colors,
        alpha=0.9,
        edgecolors="white",
        linewidths=1.1,
        zorder=3,
    )
    for _, row in frame.iterrows():
        ax.annotate(
            f"C{int(row['cluster'])}",
            (row["centrality"], row["density"]),
            xytext=(0, 0),
            textcoords="offset points",
            ha="center",
            va="center",
            fontsize=8.4,
            fontweight="bold",
            color="white",
            zorder=4,
        )
        ax.annotate(
            row["label"],
            (row["centrality"], row["density"]),
            xytext=(0, -17 - 5 * np.sqrt(float(row["df_sum"]) / max_df)),
            textcoords="offset points",
            ha="center",
            va="top",
            fontsize=7.0,
            color="#333333",
            zorder=4,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.2, alpha=0.85),
        )
    med_x = float(frame["centrality_median"].iloc[0])
    med_y = float(frame["density_median"].iloc[0])
    ax.axvline(med_x, color="#8A8A8A", linewidth=0.8, linestyle="--", zorder=1)
    ax.axhline(med_y, color="#8A8A8A", linewidth=0.8, linestyle="--", zorder=1)
    x_min, x_max = float(frame["centrality"].min()), float(frame["centrality"].max())
    y_min, y_max = float(frame["density"].min()), float(frame["density"].max())
    ax.set_xlim(min(0.0, x_min) - (x_max - x_min + 1e-6) * 0.12, x_max + (x_max - x_min + 1e-6) * 0.14)
    ax.set_ylim(y_min - (y_max - y_min + 1e-6) * 0.28, y_max + (y_max - y_min + 1e-6) * 0.16)
    corners = [
        (0.015, 0.985, "Niche themes", "left", "top"),
        (0.985, 0.985, "Motor themes", "right", "top"),
        (0.015, 0.015, "Emerging or declining", "left", "bottom"),
        (0.985, 0.015, "Basic / transversal", "right", "bottom"),
    ]
    for x_text, y_text, label, ha, va in corners:
        ax.text(x_text, y_text, label, transform=ax.transAxes, ha=ha, va=va, fontsize=8, color="#777777", style="italic", zorder=0)
    ax.set_xlabel("Centrality (sum of external edge weights)")
    ax.set_ylabel("Density (mean internal edge weight)")
    ax.set_title("Thematic map of concept communities (median split; bubble size: summed document frequency)", loc="left")
    handles = [
        Patch(facecolor=CLUSTER_COLORS[(int(cid) - 1) % len(CLUSTER_COLORS)], label=f"C{int(cid)}: {label}")
        for cid, label in zip(frame["cluster"], frame["label"])
    ]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2, fontsize=7.3, frameon=False, handlelength=1.2)
    fig.tight_layout()
    return _save(fig, "fig4_thematic_map", out_dir, dpi)


def plot_keyword_heatmap(
    matrix: pd.DataFrame,
    keywords: Sequence[str],
    years: Sequence[int],
    year_totals: Mapping[int, int],
    out_dir: str | Path,
    dpi: int = 300,
) -> dict[str, str]:
    """Figure 5: concept-by-year share heatmap (labels are % of that year's papers)."""
    frame = matrix.reindex(index=list(keywords), columns=list(years)).astype(float) * 100.0
    values = frame.to_numpy(dtype=float)
    row_max = np.nanmax(values, axis=1, keepdims=True)
    row_max[row_max <= 0] = 1.0
    normed = values / row_max
    fig, ax = plt.subplots(figsize=(7.9, 7.4))
    image = ax.imshow(normed, aspect="auto", cmap="Blues", vmin=0.0, vmax=1.0)
    ax.set_xticks(np.arange(len(years)))
    ax.set_xticklabels([f"{year}\n(n={year_totals.get(year, 0)})" for year in years], fontsize=8.2)
    ax.set_yticks(np.arange(len(keywords)))
    ax.set_yticklabels(list(keywords), fontsize=8.2)
    for row in range(values.shape[0]):
        for col in range(values.shape[1]):
            value = values[row, col]
            text = "–" if np.isnan(value) else f"{value:.1f}"
            ax.text(col, row, text, ha="center", va="center", fontsize=7.3, color="white" if normed[row, col] > 0.55 else "#1A1A1A")
    ax.set_title("Concept shares by year\n(labels: % of that year's papers; colour: row-normalised)", loc="left", fontsize=9.8)
    ax.set_xlabel("Publication year")
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(length=0)
    colorbar = fig.colorbar(image, ax=ax, fraction=0.042, pad=0.03, shrink=0.82)
    colorbar.set_label("Row-normalised share (0–1)", fontsize=8.2)
    colorbar.ax.tick_params(labelsize=7.6)
    fig.tight_layout()
    return _save(fig, "fig5_concept_evolution_heatmap", out_dir, dpi)


def plot_period_change(
    period_df: pd.DataFrame,
    context_terms: Sequence[str],
    early_label: str,
    late_label: str,
    n_early: int,
    n_late: int,
    out_dir: str | Path,
    top_context: int = 5,
    top_movers: int = 7,
    dpi: int = 300,
) -> dict[str, str]:
    """Figure 6: (a) field terms early vs late; (b) top substantive concept movers."""
    context = {term.lower() for term in context_terms}
    frame = period_df.copy()
    frame["role"] = np.where(frame["keyword"].str.lower().isin(context), "context", "concept")
    context_frame = frame[frame["role"] == "context"].sort_values("df_total", ascending=False).head(top_context)
    concepts = frame[frame["role"] == "concept"]
    gainers = concepts.sort_values("diff_pp", ascending=False).head(top_movers)
    decliners = concepts.sort_values("diff_pp", ascending=True).head(top_movers)
    movers = pd.concat([gainers, decliners]).drop_duplicates(subset=["keyword"]).sort_values("diff_pp")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 6.0), gridspec_kw={"width_ratios": [1.0, 1.12]})

    # (a) context terms: early vs late shares
    positions = np.arange(len(context_frame))
    width = 0.36
    early_vals = context_frame["share_early"].astype(float).to_numpy() * 100
    late_vals = context_frame["share_late"].astype(float).to_numpy() * 100
    ax1.bar(positions - width / 2, early_vals, width, color=LIGHT_GREY, label=early_label)
    ax1.bar(positions + width / 2, late_vals, width, color=BLUE, label=late_label)
    for x, early, late in zip(positions, early_vals, late_vals):
        ax1.text(x - width / 2, early + 0.8, f"{early:.1f}", ha="center", va="bottom", fontsize=7.2)
        ax1.text(x + width / 2, late + 0.8, f"{late:.1f}", ha="center", va="bottom", fontsize=7.2)
    ax1.set_xticks(positions)
    ax1.set_xticklabels(context_frame["keyword"].tolist(), rotation=20, ha="right", fontsize=8.0)
    ax1.set_ylim(0, max(float(np.nanmax(early_vals)), float(np.nanmax(late_vals))) * 1.22)
    ax1.set_ylabel("Share of papers (%)")
    ax1.set_title("(a) Field and tool terms", loc="left")
    ax1.grid(axis="y")
    ax1.set_axisbelow(True)
    ax1.legend(frameon=False, loc="upper right")

    # (b) substantive concepts: diverging change
    values = movers["diff_pp"].astype(float).to_numpy()
    colors = [BLUE if value >= 0 else VERMILLION for value in values]
    y_positions = np.arange(len(movers))
    ax2.barh(y_positions, values, color=colors, height=0.68, alpha=0.95)
    ax2.set_yticks(y_positions)
    ax2.set_yticklabels(movers["keyword"].tolist(), fontsize=8.0)
    ax2.axvline(0, color="#444444", linewidth=0.8)
    span = max(abs(values).max(), 1.0)
    ax2.set_xlim(-span * 1.28, span * 1.28)
    for y, value in zip(y_positions, values):
        offset = span * 0.03
        ax2.text(value + (offset if value >= 0 else -offset), y, f"{value:+.1f}", va="center", ha="left" if value >= 0 else "right", fontsize=7.4)
    ax2.set_xlabel("Share change, late minus early (percentage points)")
    ax2.set_title("(b) Substantive concepts: top movers", loc="left")
    ax2.grid(axis="x")
    ax2.set_axisbelow(True)

    fig.suptitle(
        f"Keyword share shifts between {early_label} (n = {n_early}) and {late_label} (n = {n_late})",
        fontsize=10.6,
        fontweight="bold",
        x=0.01,
        ha="left",
    )
    fig.tight_layout(rect=(0, 0, 1, 0.95), w_pad=2.4)
    return _save(fig, "fig6_period_change", out_dir, dpi)
