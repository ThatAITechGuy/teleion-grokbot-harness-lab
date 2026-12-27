#!/usr/bin/env python3
"""Unit tests & strict sanitizer verification for Teleion Swarm Forge."""

from __future__ import annotations

import importlib.util
import json
import os
import random
import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from engine import (
    DescriptorAxis,
    EvaluationResult,
    Individual,
    MapElitesArchive,
    NeuralShaderParamDomain,
    PhonkAudioStemDomain,
    StoryHarnessPacingDomain,
    SwarmConfig,
    SwarmEngine,
    VisualLookLBLDomain,
    compute_crowding_distance,
    create_domain,
    dominates,
    fast_non_dominated_sort,
)


def _load_external_sanitizer():
    """Dynamically locate sibling github-teleion-publisher/sanitizer.py without hardcoded home paths."""
    candidates: list[Path] = []
    env_path = os.environ.get("TELEION_SANITIZER_PATH")
    if env_path:
        candidates.append(Path(env_path))
    candidates.append(REPO_ROOT.parent / "github-teleion-publisher" / "sanitizer.py")

    for path in candidates:
        if path.is_file():
            spec = importlib.util.spec_from_file_location("teleion_sanitizer", path)
            if spec and spec.loader:
                mod = importlib.util.module_from_spec(spec)
                sys.modules["teleion_sanitizer"] = mod
                spec.loader.exec_module(mod)
                return mod
    return None


class TestParetoOperations(unittest.TestCase):
    def test_dominance_relations(self) -> None:
        names = ("a", "b", "c")
        self.assertTrue(dominates({"a": 0.9, "b": 0.8, "c": 0.7}, {"a": 0.8, "b": 0.8, "c": 0.7}, names))
        self.assertFalse(dominates({"a": 0.8, "b": 0.8, "c": 0.7}, {"a": 0.8, "b": 0.8, "c": 0.7}, names))
        self.assertFalse(dominates({"a": 0.9, "b": 0.6, "c": 0.7}, {"a": 0.8, "b": 0.8, "c": 0.7}, names))

    def test_fast_non_dominated_sort_and_crowding(self) -> None:
        names = ("x", "y")
        pts = [
            ("p0", {"x": 0.95, "y": 0.20}),  # Front 0 (extreme)
            ("p1", {"x": 0.65, "y": 0.65}),  # Front 0 (middle)
            ("p2", {"x": 0.20, "y": 0.95}),  # Front 0 (extreme)
            ("p3", {"x": 0.50, "y": 0.50}),  # Front 1 (dominated by p1)
            ("p4", {"x": 0.20, "y": 0.20}),  # Front 2 (dominated by all above)
        ]
        pop = [
            Individual(
                candidate_id=cid,
                generation=0,
                genome={"id": cid},
                evaluation=EvaluationResult(
                    objectives=obj,
                    scalar_fitness=0.5 * (obj["x"] + obj["y"]),
                    descriptor=(obj["x"], obj["y"]),
                ),
                summary=cid,
            )
            for cid, obj in pts
        ]
        fronts = fast_non_dominated_sort(pop, names)
        self.assertEqual(len(fronts), 3)
        self.assertEqual(sorted(fronts[0]), [0, 1, 2])
        self.assertEqual(fronts[1], [3])
        self.assertEqual(fronts[2], [4])

        compute_crowding_distance(pop, fronts[0], names)
        self.assertEqual(pop[0].crowding_distance, float("inf"))
        self.assertEqual(pop[2].crowding_distance, float("inf"))
        self.assertGreater(pop[1].crowding_distance, 0.0)
        self.assertLess(pop[1].crowding_distance, float("inf"))


class TestMapElitesArchive(unittest.TestCase):
    def test_insertion_elitism_clamping_and_sampling(self) -> None:
        ax = DescriptorAxis("x", "X", 0.0, 10.0, bins=5)
        ay = DescriptorAxis("y", "Y", 0.0, 10.0, bins=5)
        archive = MapElitesArchive(ax, ay)

        # Out-of-range descriptor safely clamps to boundary bin
        accepted, is_new, coords = archive.insert(
            candidate_id="c1",
            generation=0,
            scalar_fitness=0.60,
            objectives={"o": 0.60},
            descriptor=(-5.0, 99.0),
            genome={"v": 1},
            summary="c1",
        )
        self.assertTrue(accepted)
        self.assertTrue(is_new)
        self.assertEqual(coords, (0, 4))
        self.assertEqual(archive.coverage_count, 1)

        # Lower fitness in same cell is rejected
        accepted2, is_new2, _ = archive.insert(
            candidate_id="c2",
            generation=1,
            scalar_fitness=0.55,
            objectives={"o": 0.55},
            descriptor=(0.2, 9.9),
            genome={"v": 2},
            summary="c2",
        )
        self.assertFalse(accepted2)
        self.assertFalse(is_new2)
        self.assertEqual(archive.cells[(0, 4)].candidate_id, "c1")

        # Higher fitness in same cell replaces incumbent
        accepted3, is_new3, _ = archive.insert(
            candidate_id="c3",
            generation=2,
            scalar_fitness=0.82,
            objectives={"o": 0.82},
            descriptor=(0.5, 9.5),
            genome={"v": 3},
            summary="c3",
        )
        self.assertTrue(accepted3)
        self.assertFalse(is_new3)
        self.assertEqual(archive.cells[(0, 4)].candidate_id, "c3")
        self.assertEqual(archive.cells[(0, 4)].updates, 2)
        self.assertEqual(archive.total_improvements, 1)

        # Insert second niche and test novelty & deterministic parent sampling
        archive.insert(
            candidate_id="c4",
            generation=2,
            scalar_fitness=0.74,
            objectives={"o": 0.74},
            descriptor=(8.5, 1.5),
            genome={"v": 4},
            summary="c4",
        )
        self.assertEqual(archive.coverage_count, 2)
        self.assertAlmostEqual(archive.qd_score, 0.82 + 0.74, places=6)
        self.assertGreater(archive.novelty_knn((5.0, 5.0), k=2), 0.1)

        p_a = archive.sample_parent(random.Random(7))
        p_b = archive.sample_parent(random.Random(7))
        self.assertEqual(p_a.candidate_id, p_b.candidate_id)

        # JSON serialization round-trip
        encoded = json.dumps(archive.to_dict())
        decoded = json.loads(encoded)
        self.assertEqual(decoded["stats"]["coverage_count"], 2)
        self.assertEqual(len(decoded["elites"]), 2)


class TestSwarmEngineAcrossAllDomains(unittest.TestCase):
    def test_deterministic_seeding_across_all_four_domains(self) -> None:
        domains = [
            VisualLookLBLDomain(),
            PhonkAudioStemDomain(),
            NeuralShaderParamDomain("bioluminescent_water_caustics"),
            StoryHarnessPacingDomain(),
        ]
        for dom in domains:
            cfg = SwarmConfig(mu=8, lam=8, generations=6, seed=1234)
            r1 = SwarmEngine(dom, cfg).run()
            r2 = SwarmEngine(dom, cfg).run()
            self.assertEqual(r1.final_best_fitness, r2.final_best_fitness, msg=dom.name)
            self.assertEqual(r1.champion.genome, r2.champion.genome, msg=dom.name)
            self.assertEqual(
                r1.archive.coverage_count, r2.archive.coverage_count, msg=dom.name
            )

            # Different seed produces distinct evolutionary trajectory
            r3 = SwarmEngine(dom, SwarmConfig(mu=8, lam=8, generations=6, seed=5678)).run()
            self.assertNotEqual(r1.champion.genome, r3.champion.genome, msg=dom.name)

    def test_positive_fitness_gain_all_four_domains(self) -> None:
        specs = [
            ("visual_look_lbl", 11),
            ("phonk_audio_stem", 22),
            ("neural_shader_param", 33),
            ("story_harness_pacing", 44),
        ]
        for name, seed in specs:
            dom = create_domain(name)
            res = SwarmEngine(
                dom, SwarmConfig(mu=12, lam=12, generations=14, seed=seed)
            ).run()
            self.assertGreater(
                res.final_best_fitness,
                res.gen0_best_fitness,
                msg=f"{name} failed to improve best fitness",
            )
            self.assertGreater(
                res.final_mean_fitness,
                res.gen0_mean_fitness,
                msg=f"{name} failed to improve population mean fitness",
            )
            self.assertGreaterEqual(len(res.pareto_front), 3, msg=name)
            self.assertGreaterEqual(res.archive.coverage_count, 8, msg=name)

            # Verify JSON round-trip of full SwarmRunResult
            blob = json.dumps(res.to_dict())
            parsed = json.loads(blob)
            self.assertEqual(parsed["domain_name"], name)
            self.assertEqual(len(parsed["history"]), 15)

    def test_neural_shader_all_three_optical_materials_reduce_mse_and_mae(self) -> None:
        for material, seed in (
            ("bioluminescent_water_caustics", 301),
            ("incandescent_lava_blackbody", 302),
            ("wet_asphalt_fresnel_puddle", 303),
        ):
            dom = NeuralShaderParamDomain(material=material)
            self.assertGreaterEqual(dom.param_count, 96)
            self.assertLessEqual(dom.param_count, 181)
            res = SwarmEngine(
                dom, SwarmConfig(mu=10, lam=10, generations=12, seed=seed)
            ).run()
            h0 = res.history[0].best_metrics
            hf = res.history[-1].best_metrics
            self.assertLess(hf["mse"], h0["mse"] * 0.60, msg=f"{material} MSE did not drop >=40%")
            self.assertLess(hf["mae"], h0["mae"] * 0.78, msg=f"{material} MAE did not drop >=22%")
            self.assertGreater(hf["psnr_db"], h0["psnr_db"] + 2.0, msg=material)


class TestArtifactsAndSanitizerGate(unittest.TestCase):
    def test_benchmark_json_and_open_html_exist_and_valid(self) -> None:
        bench_path = REPO_ROOT / "benchmarks" / "swarm_benchmark_results.json"
        self.assertTrue(bench_path.is_file(), "benchmarks/swarm_benchmark_results.json missing")
        data = json.loads(bench_path.read_text(encoding="utf-8"))
        self.assertEqual(len(data["summary_table"]), 4)
        for row in data["summary_table"]:
            self.assertGreater(row["fitness_gain_abs"], 0.05, msg=row["domain_name"])
            self.assertGreaterEqual(row["map_coverage_count"], 16, msg=row["domain_name"])
            self.assertGreaterEqual(row["pareto_front_size"], 8, msg=row["domain_name"])

        open_html = REPO_ROOT / "Open.html"
        self.assertTrue(open_html.is_file(), "Open.html missing")
        html_text = open_html.read_text(encoding="utf-8")
        self.assertIn('<script id="swarm-data" type="application/json">', html_text)
        self.assertIn("Copy Evolved JSON Genome", html_text)
        self.assertIn("FastNoiseLite", html_text)
        self.assertIn("3,341", html_text)

    def test_workspace_total_size_under_5mb(self) -> None:
        total_bytes = 0
        for p in REPO_ROOT.rglob("*"):
            if p.is_file() and "__pycache__" not in p.parts:
                total_bytes += p.stat().st_size
        self.assertLess(
            total_bytes,
            5 * 1024 * 1024,
            msg=f"Workspace exceeds 5 MB limit ({total_bytes:,} bytes)",
        )

    def test_sanitizer_strict_local_paths_zero_findings(self) -> None:
        sanitizer = _load_external_sanitizer()
        if sanitizer is not None:
            report = sanitizer.scan_tree(REPO_ROOT, strict_local_paths=True)
            self.assertTrue(
                report.ok,
                msg=f"Sanitizer blocked files: {[f.to_dict() for f in report.findings]}",
            )
            self.assertEqual(
                len(report.findings),
                0,
                msg=f"Expected 0 sanitizer findings, got: {[f.to_dict() for f in report.findings]}",
            )
        else:
            # Built-in fallback check if executed standalone outside workspace layout
            local_path_pat = re.compile(r"/" + "Users/[A-Za-z0-9._-]+/")
            for p in REPO_ROOT.rglob("*"):
                if p.is_file() and "__pycache__" not in p.parts:
                    text = p.read_text(encoding="utf-8", errors="ignore")
                    self.assertIsNone(
                        local_path_pat.search(text),
                        msg=f"Found hardcoded local home path in {p.name}",
                    )


if __name__ == "__main__":
    unittest.main(verbosity=2)
