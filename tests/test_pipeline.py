"""End-to-end regression test of the pipeline on the shipped snapshot."""

from __future__ import annotations

import json

from genaiedu.pipeline import run_pipeline


def test_full_pipeline_on_snapshot(tmp_path, root):
    summary = run_pipeline(root / "config.example.yaml", output_root=tmp_path)

    # screening funnel and corpus
    assert summary["raw"]["records"] == 16443
    assert summary["screening"]["final_corpus"] == 1404
    assert summary["screening"]["duplicates_removed"] == 20
    assert summary["corpus"]["by_year"] == {"2023": 49, "2024": 143, "2025": 366, "2026": 846}
    assert [stage["n_out"] for stage in summary["screening"]["stages"]] == [15517, 1517, 1424]

    # keyword and network results are deterministic (seed = 42)
    assert summary["keywords"]["n_at_min_df"] == 55
    assert summary["network"]["nodes"] == 47
    assert summary["network"]["edges"] == 101
    assert summary["network"]["communities"] == 9
    assert summary["network"]["substantive_communities"] == 6
    assert summary["network"]["modularity"] == 0.4630
    assert set(summary["network"]["isolates"]) == {"trust in ai", "cooperative learning", "clinical reasoning"}

    # robustness evidence
    assert summary["robustness"]["sensitivity_runs"] == 27
    assert summary["robustness"]["negative_control"]["n_permutations"] == 200
    assert summary["robustness"]["negative_control"]["permutation_p"] <= 0.05

    # artefacts are written
    tables = tmp_path / "tables"
    figures = tmp_path / "figures"
    assert (tables / "run_summary.json").exists()
    assert json.loads((tables / "run_summary.json").read_text(encoding="utf-8"))["network"]["nodes"] == 47
    assert (tables / "screening_flow.csv").exists()
    assert (tables / "cooccurrence_edges.csv").exists()
    assert (tables / "sensitivity.csv").exists()
    assert (tmp_path / "run.log").exists()
    for stem in [
        "fig1_corpus_overview",
        "fig2_top_keywords",
        "fig3_cooccurrence_network",
        "fig4_thematic_map",
        "fig5_concept_evolution_heatmap",
        "fig6_period_change",
    ]:
        assert (figures / f"{stem}.png").exists()
        assert (figures / f"{stem}.pdf").exists()
