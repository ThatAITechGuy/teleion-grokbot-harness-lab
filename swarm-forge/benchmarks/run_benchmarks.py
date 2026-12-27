#!/usr/bin/env python3
"""Execute real deterministic multi-generation evolutionary swarm benchmarks.

Runs (mu + lambda) + Pareto NSGA-II + MAP-Elites Quality-Diversity swarms across:
  1. VisualLookLBLDomain
  2. PhonkAudioStemDomain
  3. NeuralShaderParamDomain (Bioluminescent Water Caustics + Lava + Wet Asphalt suite)
  4. StoryHarnessPacingDomain

Writes measured trajectories, Pareto fronts, and MAP-Elites grids to
`benchmarks/swarm_benchmark_results.json`.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from engine import (
    NeuralShaderParamDomain,
    PhonkAudioStemDomain,
    StoryHarnessPacingDomain,
    SwarmConfig,
    SwarmEngine,
    VisualLookLBLDomain,
)


def run_all_benchmarks(
    *,
    generations: int = 24,
    mu: int = 16,
    lam: int = 16,
    output_path: Path | None = None,
) -> dict[str, Any]:
    """Run all 4 primary domain swarms plus the 3-material optical shader ablation."""
    t_start = time.perf_counter()

    primary_specs = [
        ("visual_look_lbl", VisualLookLBLDomain(), 101),
        ("phonk_audio_stem", PhonkAudioStemDomain(), 202),
        (
            "neural_shader_param",
            NeuralShaderParamDomain(material="bioluminescent_water_caustics"),
            303,
        ),
        ("story_harness_pacing", StoryHarnessPacingDomain(), 404),
    ]

    domains_payload: dict[str, Any] = {}
    summary_rows: list[dict[str, Any]] = []

    for key, adapter, seed in primary_specs:
        cfg = SwarmConfig(
            mu=mu,
            lam=lam,
            generations=generations,
            seed=seed,
            crossover_rate=0.35,
            archive_parent_rate=0.42,
            initial_sigma=0.58,
            min_sigma=0.14,
            stagnation_kick_gens=4,
            keep_top_scalar_elites=2,
        )
        result = SwarmEngine(adapter, cfg).run()
        as_dict = result.to_dict()
        domains_payload[key] = as_dict
        s = as_dict["summary"]
        summary_rows.append(
            {
                "domain_name": key,
                "domain_title": result.domain_title,
                "seed": seed,
                "generations": generations,
                "mu": mu,
                "lambda": lam,
                "total_evaluations": result.archive.total_evaluations,
                "gen0_best_fitness": s["gen0_best_fitness"],
                "final_best_fitness": s["final_best_fitness"],
                "gen0_mean_fitness": s["gen0_mean_fitness"],
                "final_mean_fitness": s["final_mean_fitness"],
                "fitness_gain_abs": s["fitness_gain_abs"],
                "fitness_gain_pct": s["fitness_gain_pct"],
                "pareto_front_size": s["pareto_front_size"],
                "map_coverage_count": s["map_coverage_count"],
                "map_total_cells": s["map_total_cells"],
                "map_coverage_pct": s["map_coverage_pct"],
                "qd_score": s["qd_score"],
                "elapsed_ms": as_dict["elapsed_ms"],
                "gen0_best_metrics": s["gen0_best_metrics"],
                "final_best_metrics": s["final_best_metrics"],
            }
        )

    # Secondary 3-material optical shader verification (all 3 analytical optics laws)
    shader_materials_suite: dict[str, Any] = {}
    for mat_name, mat_seed in (
        ("bioluminescent_water_caustics", 303),
        ("incandescent_lava_blackbody", 313),
        ("wet_asphalt_fresnel_puddle", 323),
    ):
        adapter = NeuralShaderParamDomain(material=mat_name)
        cfg = SwarmConfig(
            mu=mu,
            lam=lam,
            generations=generations,
            seed=mat_seed,
            crossover_rate=0.35,
            archive_parent_rate=0.40,
            initial_sigma=0.58,
            min_sigma=0.14,
        )
        res = SwarmEngine(adapter, cfg).run()
        h0 = res.history[0].best_metrics
        hf = res.history[-1].best_metrics
        mse_drop_pct = (
            (h0["mse"] - hf["mse"]) / max(1e-9, h0["mse"]) * 100.0
        )
        mae_drop_pct = (
            (h0["mae"] - hf["mae"]) / max(1e-9, h0["mae"]) * 100.0
        )
        shader_materials_suite[mat_name] = {
            "material": mat_name,
            "param_count": adapter.param_count,
            "arch": list(adapter.arch),
            "seed": mat_seed,
            "gen0_mse": round(h0["mse"], 6),
            "final_mse": round(hf["mse"], 6),
            "mse_reduction_pct": round(mse_drop_pct, 2),
            "gen0_mae": round(h0["mae"], 6),
            "final_mae": round(hf["mae"], 6),
            "mae_reduction_pct": round(mae_drop_pct, 2),
            "gen0_psnr_db": round(h0["psnr_db"], 2),
            "final_psnr_db": round(hf["psnr_db"], 2),
            "gen0_best_fitness": round(res.gen0_best_fitness, 6),
            "final_best_fitness": round(res.final_best_fitness, 6),
            "fitness_gain_pct": round(res.fitness_gain_pct, 2),
            "map_coverage_count": res.archive.coverage_count,
            "map_total_cells": res.archive.total_cells,
            "elapsed_ms": round(res.elapsed_ms, 2),
            "mse_trajectory": [round(snap.best_metrics["mse"], 6) for snap in res.history],
            "mae_trajectory": [round(snap.best_metrics["mae"], 6) for snap in res.history],
        }

    total_elapsed_ms = round((time.perf_counter() - t_start) * 1000.0, 2)

    payload: dict[str, Any] = {
        "schema_version": "1.0.0",
        "engine": "Teleion Swarm Forge (Pure Python (mu+lambda) + NSGA-II + MAP-Elites)",
        "benchmark_config": {
            "generations": generations,
            "mu": mu,
            "lambda": lam,
            "evaluations_per_domain": mu + generations * lam,
        },
        "total_elapsed_ms": total_elapsed_ms,
        "summary_table": summary_rows,
        "domains": domains_payload,
        "shader_optics_suite": shader_materials_suite,
    }

    dest = output_path or (REPO_ROOT / "benchmarks" / "swarm_benchmark_results.json")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return payload


def main() -> int:
    payload = run_all_benchmarks()
    print("=== Teleion Swarm Forge — Measured Multi-Generation Benchmarks ===")
    print(
        f"Config: mu={payload['benchmark_config']['mu']}, "
        f"lambda={payload['benchmark_config']['lambda']}, "
        f"generations={payload['benchmark_config']['generations']} "
        f"({payload['benchmark_config']['evaluations_per_domain']} evals/domain) | "
        f"total={payload['total_elapsed_ms']:.1f} ms\n"
    )
    for row in payload["summary_table"]:
        print(
            f"- {row['domain_name']:22s} | Gen0={row['gen0_best_fitness']:.4f} -> "
            f"Final={row['final_best_fitness']:.4f} "
            f"(+{row['fitness_gain_abs']:.4f} / +{row['fitness_gain_pct']:.1f}%) | "
            f"Pareto={row['pareto_front_size']:2d} | "
            f"MAP-Elites={row['map_coverage_count']:2d}/{row['map_total_cells']} "
            f"({row['map_coverage_pct']:4.1f}%) | QD={row['qd_score']:.2f} | "
            f"{row['elapsed_ms']:.1f}ms"
        )
    print("\n--- Optical Shader Suite (Real Analytical Optics MSE/MAE Reduction) ---")
    for mat_name, s in payload["shader_optics_suite"].items():
        print(
            f"- {mat_name:30s} ({s['param_count']}p) | "
            f"MSE {s['gen0_mse']:.5f} -> {s['final_mse']:.5f} (-{s['mse_reduction_pct']:.1f}%) | "
            f"MAE {s['gen0_mae']:.4f} -> {s['final_mae']:.4f} (-{s['mae_reduction_pct']:.1f}%) | "
            f"PSNR {s['gen0_psnr_db']:.2f} -> {s['final_psnr_db']:.2f} dB"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
