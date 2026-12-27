"""Unified Multi-Modal Evolutionary Mutation Swarm Engine.

Combines:
1. Deterministic (mu + lambda) evolutionary optimization
2. NSGA-II Fast Non-Dominated Pareto Sorting + Crowding Distance survival
3. Curiosity-weighted MAP-Elites Quality-Diversity Archive feedback
4. Adaptive mutation step-size schedule (cosine decay + stagnation kick)
"""

from __future__ import annotations

import abc
import copy
import dataclasses
import math
import random
import time
from typing import Any

from .map_elites import DescriptorAxis, MapElitesArchive


@dataclasses.dataclass
class EvaluationResult:
    """Output of evaluating one domain genome."""

    objectives: dict[str, float]
    scalar_fitness: float
    descriptor: tuple[float, float]
    metrics: dict[str, float] = dataclasses.field(default_factory=dict)


@dataclasses.dataclass
class Individual:
    """One genome + evaluation + Pareto metadata inside the active swarm."""

    candidate_id: str
    generation: int
    genome: dict[str, Any]
    evaluation: EvaluationResult
    summary: str
    parent_ids: tuple[str, ...] = ()
    pareto_rank: int = 0
    crowding_distance: float = 0.0

    @property
    def scalar_fitness(self) -> float:
        return self.evaluation.scalar_fitness

    def to_dict(self, include_genome: bool = True) -> dict[str, Any]:
        out: dict[str, Any] = {
            "candidate_id": self.candidate_id,
            "generation": self.generation,
            "scalar_fitness": round(self.evaluation.scalar_fitness, 6),
            "objectives": {k: round(v, 6) for k, v in self.evaluation.objectives.items()},
            "descriptor": [
                round(self.evaluation.descriptor[0], 5),
                round(self.evaluation.descriptor[1], 5),
            ],
            "metrics": {k: round(v, 6) for k, v in self.evaluation.metrics.items()},
            "pareto_rank": self.pareto_rank,
            "crowding_distance": (
                round(self.crowding_distance, 5)
                if math.isfinite(self.crowding_distance)
                else 999.0
            ),
            "summary": self.summary,
            "parent_ids": list(self.parent_ids),
        }
        if include_genome:
            out["genome"] = copy.deepcopy(self.genome)
        return out


class DomainAdapter(abc.ABC):
    """Pluggable interface bridging any creative/technical domain into the swarm."""

    name: str
    title: str
    description: str
    objective_names: tuple[str, ...]
    objective_weights: dict[str, float]

    @abc.abstractmethod
    def descriptor_axes(self) -> tuple[DescriptorAxis, DescriptorAxis]:
        """Return (axis_x, axis_y) defining the 2D MAP-Elites grid."""

    @abc.abstractmethod
    def random_genome(self, rng: random.Random) -> dict[str, Any]:
        """Sample a valid domain genome."""

    @abc.abstractmethod
    def mutate_genome(
        self, genome: dict[str, Any], rng: random.Random, sigma: float
    ) -> dict[str, Any]:
        """Return a mutated deep copy of genome with intensity sigma in (0, 1]."""

    @abc.abstractmethod
    def crossover_genome(
        self,
        parent_a: dict[str, Any],
        parent_b: dict[str, Any],
        rng: random.Random,
    ) -> dict[str, Any]:
        """Combine two parent genomes into a valid child genome."""

    @abc.abstractmethod
    def evaluate(self, genome: dict[str, Any]) -> EvaluationResult:
        """Deterministically evaluate a genome into multi-objective fitness + descriptor."""

    @abc.abstractmethod
    def describe_genome(self, genome: dict[str, Any], eval_res: EvaluationResult) -> str:
        """Concise human-readable description of a genome for dashboards & logs."""

    def weighted_scalar(self, objectives: dict[str, float]) -> float:
        total_w = sum(self.objective_weights.get(k, 1.0) for k in self.objective_names)
        if total_w <= 0:
            return 0.0
        return sum(
            objectives[k] * self.objective_weights.get(k, 1.0)
            for k in self.objective_names
        ) / total_w


def dominates(
    obj_a: dict[str, float],
    obj_b: dict[str, float],
    objective_names: tuple[str, ...],
    eps: float = 1e-12,
) -> bool:
    """Return True iff obj_a Pareto-dominates obj_b (all objectives maximized)."""
    better_in_any = False
    for name in objective_names:
        va = obj_a[name]
        vb = obj_b[name]
        if va + eps < vb:
            return False
        if va > vb + eps:
            better_in_any = True
    return better_in_any


def fast_non_dominated_sort(
    population: list[Individual],
    objective_names: tuple[str, ...],
) -> list[list[int]]:
    """NSGA-II O(M * N^2) fast non-dominated sorting. Returns fronts of indices."""
    n = len(population)
    if n == 0:
        return []

    dominated_sets: list[list[int]] = [[] for _ in range(n)]
    domination_counts: list[int] = [0] * n
    fronts: list[list[int]] = [[]]

    for p in range(n):
        obj_p = population[p].evaluation.objectives
        for q in range(n):
            if p == q:
                continue
            obj_q = population[q].evaluation.objectives
            if dominates(obj_p, obj_q, objective_names):
                dominated_sets[p].append(q)
            elif dominates(obj_q, obj_p, objective_names):
                domination_counts[p] += 1
        if domination_counts[p] == 0:
            population[p].pareto_rank = 0
            fronts[0].append(p)

    rank = 0
    while rank < len(fronts) and fronts[rank]:
        next_front: list[int] = []
        for p in fronts[rank]:
            for q in dominated_sets[p]:
                domination_counts[q] -= 1
                if domination_counts[q] == 0:
                    population[q].pareto_rank = rank + 1
                    next_front.append(q)
        rank += 1
        if next_front:
            fronts.append(next_front)

    return [f for f in fronts if f]


def compute_crowding_distance(
    population: list[Individual],
    front_indices: list[int],
    objective_names: tuple[str, ...],
) -> None:
    """Assign NSGA-II crowding distances in-place for one Pareto front."""
    k = len(front_indices)
    if k == 0:
        return
    if k <= 2:
        for idx in front_indices:
            population[idx].crowding_distance = math.inf
        return

    for idx in front_indices:
        population[idx].crowding_distance = 0.0

    for name in objective_names:
        ordered = sorted(
            front_indices,
            key=lambda i: (population[i].evaluation.objectives[name], population[i].candidate_id),
        )
        population[ordered[0]].crowding_distance = math.inf
        population[ordered[-1]].crowding_distance = math.inf
        lo = population[ordered[0]].evaluation.objectives[name]
        hi = population[ordered[-1]].evaluation.objectives[name]
        span = hi - lo
        if span <= 1e-12:
            continue
        for pos in range(1, k - 1):
            idx = ordered[pos]
            if not math.isfinite(population[idx].crowding_distance):
                continue
            prev_v = population[ordered[pos - 1]].evaluation.objectives[name]
            next_v = population[ordered[pos + 1]].evaluation.objectives[name]
            population[idx].crowding_distance += (next_v - prev_v) / span


def pareto_spread_proxy(
    front: list[Individual], objective_names: tuple[str, ...]
) -> float:
    """Normalized hypervolume / bounding-span proxy for Pareto front quality & spread."""
    if not front:
        return 0.0
    # Mean dominated volume of unit boxes [0, o_i] + spread diversity across objectives
    best_vol = 0.0
    for ind in front:
        vol = 1.0
        for name in objective_names:
            vol *= max(0.0, min(1.0, ind.evaluation.objectives[name]))
        best_vol = max(best_vol, vol)

    spans = []
    for name in objective_names:
        vals = [ind.evaluation.objectives[name] for ind in front]
        spans.append(max(vals) - min(vals))
    mean_span = sum(spans) / max(1, len(spans))
    return round(min(1.0, 0.72 * best_vol + 0.28 * mean_span), 6)


@dataclasses.dataclass
class SwarmConfig:
    """Hyperparameters for one deterministic multi-generation swarm run."""

    mu: int = 16
    lam: int = 16
    generations: int = 20
    seed: int = 42
    crossover_rate: float = 0.35
    archive_parent_rate: float = 0.40
    initial_sigma: float = 0.55
    min_sigma: float = 0.14
    stagnation_kick_gens: int = 4
    novelty_bonus_weight: float = 0.0
    keep_top_scalar_elites: int = 2


@dataclasses.dataclass
class GenerationSnapshot:
    """Measured telemetry for a single generation."""

    generation: int
    best_fitness: float
    mean_fitness: float
    median_fitness: float
    pareto_front_size: int
    pareto_spread: float
    map_coverage_count: int
    map_coverage_pct: float
    qd_score: float
    sigma: float
    best_objectives: dict[str, float]
    mean_objectives: dict[str, float]
    best_metrics: dict[str, float]

    def to_dict(self) -> dict[str, Any]:
        return {
            "generation": self.generation,
            "best_fitness": round(self.best_fitness, 6),
            "mean_fitness": round(self.mean_fitness, 6),
            "median_fitness": round(self.median_fitness, 6),
            "pareto_front_size": self.pareto_front_size,
            "pareto_spread": round(self.pareto_spread, 6),
            "map_coverage_count": self.map_coverage_count,
            "map_coverage_pct": round(self.map_coverage_pct, 2),
            "qd_score": round(self.qd_score, 6),
            "sigma": round(self.sigma, 4),
            "best_objectives": {k: round(v, 6) for k, v in self.best_objectives.items()},
            "mean_objectives": {k: round(v, 6) for k, v in self.mean_objectives.items()},
            "best_metrics": {k: round(v, 6) for k, v in self.best_metrics.items()},
        }


@dataclasses.dataclass
class SwarmRunResult:
    """Full structured output from running SwarmEngine on a DomainAdapter."""

    domain_name: str
    domain_title: str
    domain_description: str
    objective_names: tuple[str, ...]
    config: SwarmConfig
    elapsed_ms: float
    history: list[GenerationSnapshot]
    champion: Individual
    gen0_best_fitness: float
    final_best_fitness: float
    gen0_mean_fitness: float
    final_mean_fitness: float
    fitness_gain_abs: float
    fitness_gain_pct: float
    pareto_front: list[Individual]
    archive: MapElitesArchive

    def to_dict(self) -> dict[str, Any]:
        return {
            "domain_name": self.domain_name,
            "domain_title": self.domain_title,
            "domain_description": self.domain_description,
            "objective_names": list(self.objective_names),
            "config": dataclasses.asdict(self.config),
            "elapsed_ms": round(self.elapsed_ms, 2),
            "summary": {
                "gen0_best_fitness": round(self.gen0_best_fitness, 6),
                "final_best_fitness": round(self.final_best_fitness, 6),
                "gen0_mean_fitness": round(self.gen0_mean_fitness, 6),
                "final_mean_fitness": round(self.final_mean_fitness, 6),
                "fitness_gain_abs": round(self.fitness_gain_abs, 6),
                "fitness_gain_pct": round(self.fitness_gain_pct, 2),
                "pareto_front_size": len(self.pareto_front),
                "map_coverage_count": self.archive.coverage_count,
                "map_total_cells": self.archive.total_cells,
                "map_coverage_pct": round(self.archive.coverage_ratio * 100.0, 2),
                "qd_score": round(self.archive.qd_score, 6),
                "gen0_best_metrics": (
                    {k: round(v, 6) for k, v in self.history[0].best_metrics.items()}
                    if self.history
                    else {}
                ),
                "final_best_metrics": (
                    {k: round(v, 6) for k, v in self.history[-1].best_metrics.items()}
                    if self.history
                    else {}
                ),
            },
            "champion": self.champion.to_dict(include_genome=True),
            "pareto_front": [ind.to_dict(include_genome=True) for ind in self.pareto_front],
            "history": [snap.to_dict() for snap in self.history],
            "map_elites": self.archive.to_dict(),
        }


class SwarmEngine:
    """Deterministic (mu + lambda) + Pareto NSGA-II + MAP-Elites mutation swarm."""

    def __init__(self, domain: DomainAdapter, config: SwarmConfig | None = None) -> None:
        self.domain = domain
        self.config = config or SwarmConfig()

    def _make_individual(
        self,
        genome: dict[str, Any],
        generation: int,
        seq_id: int,
        parent_ids: tuple[str, ...] = (),
    ) -> Individual:
        eval_res = self.domain.evaluate(genome)
        summary = self.domain.describe_genome(genome, eval_res)
        cid = f"{self.domain.name[:4]}-g{generation:02d}-{seq_id:04d}"
        return Individual(
            candidate_id=cid,
            generation=generation,
            genome=genome,
            evaluation=eval_res,
            summary=summary,
            parent_ids=parent_ids,
        )

    def _tournament_select(
        self, population: list[Individual], rng: random.Random
    ) -> Individual:
        """Binary tournament using Pareto rank, crowding distance, and scalar fitness."""
        a = population[rng.randrange(len(population))]
        b = population[rng.randrange(len(population))]
        if a.pareto_rank != b.pareto_rank:
            return a if a.pareto_rank < b.pareto_rank else b
        if a.crowding_distance != b.crowding_distance:
            return a if a.crowding_distance > b.crowding_distance else b
        return a if a.scalar_fitness >= b.scalar_fitness else b

    def _select_mu_survivors(
        self, combined: list[Individual], mu: int
    ) -> tuple[list[Individual], list[Individual]]:
        """NSGA-II (mu + lambda) elitist survivor selection preserving top scalar elites."""
        fronts = fast_non_dominated_sort(combined, self.domain.objective_names)
        for front in fronts:
            compute_crowding_distance(combined, front, self.domain.objective_names)

        pareto_zero = [combined[i] for i in fronts[0]] if fronts else []
        pareto_zero.sort(
            key=lambda ind: (-ind.scalar_fitness, ind.candidate_id)
        )

        survivors: list[Individual] = []
        chosen_ids: set[str] = set()

        # Always guarantee the top scalar elites survive to ensure monotonic best-fitness
        if self.config.keep_top_scalar_elites > 0:
            ranked_scalar = sorted(
                combined, key=lambda ind: (-ind.scalar_fitness, ind.candidate_id)
            )
            for elite in ranked_scalar[: self.config.keep_top_scalar_elites]:
                if elite.candidate_id not in chosen_ids and len(survivors) < mu:
                    survivors.append(elite)
                    chosen_ids.add(elite.candidate_id)

        for front in fronts:
            remaining = mu - len(survivors)
            if remaining <= 0:
                break
            candidates = [combined[i] for i in front if combined[i].candidate_id not in chosen_ids]
            if len(candidates) <= remaining:
                survivors.extend(candidates)
                chosen_ids.update(c.candidate_id for c in candidates)
            else:
                candidates.sort(
                    key=lambda ind: (
                        -ind.crowding_distance if math.isfinite(ind.crowding_distance) else -1e9,
                        -ind.scalar_fitness,
                        ind.candidate_id,
                    )
                )
                picked = candidates[:remaining]
                survivors.extend(picked)
                chosen_ids.update(c.candidate_id for c in picked)

        # Re-rank survivors cleanly for next generation tournaments
        surv_fronts = fast_non_dominated_sort(survivors, self.domain.objective_names)
        for f in surv_fronts:
            compute_crowding_distance(survivors, f, self.domain.objective_names)

        return survivors, pareto_zero

    def _snapshot(
        self,
        generation: int,
        population: list[Individual],
        pareto_front: list[Individual],
        archive: MapElitesArchive,
        sigma: float,
    ) -> GenerationSnapshot:
        fitnesses = sorted(ind.scalar_fitness for ind in population)
        best_ind = max(population, key=lambda ind: (ind.scalar_fitness, ind.candidate_id))
        mid = len(fitnesses) // 2
        median_fit = (
            fitnesses[mid]
            if len(fitnesses) % 2 == 1
            else 0.5 * (fitnesses[mid - 1] + fitnesses[mid])
        )
        mean_objs = {
            name: sum(ind.evaluation.objectives[name] for ind in population) / len(population)
            for name in self.domain.objective_names
        }
        return GenerationSnapshot(
            generation=generation,
            best_fitness=best_ind.scalar_fitness,
            mean_fitness=sum(fitnesses) / len(fitnesses),
            median_fitness=median_fit,
            pareto_front_size=len(pareto_front),
            pareto_spread=pareto_spread_proxy(pareto_front, self.domain.objective_names),
            map_coverage_count=archive.coverage_count,
            map_coverage_pct=archive.coverage_ratio * 100.0,
            qd_score=archive.qd_score,
            sigma=sigma,
            best_objectives=dict(best_ind.evaluation.objectives),
            mean_objectives=mean_objs,
            best_metrics=dict(best_ind.evaluation.metrics),
        )

    def run(self) -> SwarmRunResult:
        """Execute the full deterministic multi-generation evolutionary swarm."""
        t0 = time.perf_counter()
        cfg = self.config
        rng = random.Random(cfg.seed)
        axis_x, axis_y = self.domain.descriptor_axes()
        archive = MapElitesArchive(axis_x=axis_x, axis_y=axis_y)

        seq = 0
        population: list[Individual] = []
        for _ in range(cfg.mu):
            seq += 1
            genome = self.domain.random_genome(rng)
            ind = self._make_individual(genome, generation=0, seq_id=seq)
            population.append(ind)
            archive.insert(
                candidate_id=ind.candidate_id,
                generation=0,
                scalar_fitness=ind.scalar_fitness,
                objectives=ind.evaluation.objectives,
                descriptor=ind.evaluation.descriptor,
                genome=ind.genome,
                summary=ind.summary,
                metrics=ind.evaluation.metrics,
            )

        population, pareto_front = self._select_mu_survivors(population, cfg.mu)
        history: list[GenerationSnapshot] = [
            self._snapshot(0, population, pareto_front, archive, cfg.initial_sigma)
        ]

        best_so_far = history[0].best_fitness
        stagnant_gens = 0

        for gen in range(1, cfg.generations + 1):
            # Cosine annealing schedule + controlled exploration kick on stagnation
            progress = gen / max(1, cfg.generations)
            base_sigma = cfg.min_sigma + 0.5 * (cfg.initial_sigma - cfg.min_sigma) * (
                1.0 + math.cos(math.pi * progress)
            )
            if stagnant_gens >= cfg.stagnation_kick_gens:
                sigma = min(0.85, base_sigma * 1.45)
                stagnant_gens = 0
            else:
                sigma = base_sigma

            offspring: list[Individual] = []
            for child_idx in range(cfg.lam):
                seq += 1
                source_cell: tuple[int, int] | None = None
                use_archive = archive.coverage_count >= 2 and rng.random() < cfg.archive_parent_rate
                if use_archive:
                    elite_a = archive.sample_parent(rng)
                    parent_a_genome = elite_a.genome
                    parent_a_id = elite_a.candidate_id
                    source_cell = (elite_a.cell_x, elite_a.cell_y)
                else:
                    ind_a = self._tournament_select(population, rng)
                    parent_a_genome = ind_a.genome
                    parent_a_id = ind_a.candidate_id

                parent_ids: tuple[str, ...] = (parent_a_id,)
                if rng.random() < cfg.crossover_rate:
                    if archive.coverage_count >= 2 and rng.random() < 0.5:
                        elite_b = archive.sample_parent(rng, curiosity_bias=0.35)
                        parent_b_genome = elite_b.genome
                        parent_b_id = elite_b.candidate_id
                    else:
                        ind_b = self._tournament_select(population, rng)
                        parent_b_genome = ind_b.genome
                        parent_b_id = ind_b.candidate_id
                    child_genome = self.domain.crossover_genome(
                        parent_a_genome, parent_b_genome, rng
                    )
                    parent_ids = (parent_a_id, parent_b_id)
                else:
                    child_genome = copy.deepcopy(parent_a_genome)

                # Multi-scale mutation: alternating fine exploitation and broader exploration
                local_sigma = sigma * (0.45 if child_idx % 4 == 0 else (1.35 if child_idx % 4 == 3 else 1.0))
                local_sigma = max(0.05, min(1.0, local_sigma))
                mutated = self.domain.mutate_genome(child_genome, rng, local_sigma)
                child = self._make_individual(
                    mutated, generation=gen, seq_id=seq, parent_ids=parent_ids
                )
                offspring.append(child)

                accepted, _, _ = archive.insert(
                    candidate_id=child.candidate_id,
                    generation=gen,
                    scalar_fitness=child.scalar_fitness,
                    objectives=child.evaluation.objectives,
                    descriptor=child.evaluation.descriptor,
                    genome=child.genome,
                    summary=child.summary,
                    metrics=child.evaluation.metrics,
                )
                archive.reward_parent_cell(source_cell, improved=accepted)

            combined = population + offspring
            population, pareto_front = self._select_mu_survivors(combined, cfg.mu)
            snap = self._snapshot(gen, population, pareto_front, archive, sigma)
            history.append(snap)

            if snap.best_fitness > best_so_far + 1e-6:
                best_so_far = snap.best_fitness
                stagnant_gens = 0
            else:
                stagnant_gens += 1

        champion = max(population, key=lambda ind: (ind.scalar_fitness, ind.candidate_id))
        gen0_best = history[0].best_fitness
        final_best = history[-1].best_fitness
        gain_abs = final_best - gen0_best
        gain_pct = (gain_abs / max(1e-9, abs(gen0_best))) * 100.0
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        return SwarmRunResult(
            domain_name=self.domain.name,
            domain_title=self.domain.title,
            domain_description=self.domain.description,
            objective_names=self.domain.objective_names,
            config=cfg,
            elapsed_ms=elapsed_ms,
            history=history,
            champion=champion,
            gen0_best_fitness=gen0_best,
            final_best_fitness=final_best,
            gen0_mean_fitness=history[0].mean_fitness,
            final_mean_fitness=history[-1].mean_fitness,
            fitness_gain_abs=gain_abs,
            fitness_gain_pct=gain_pct,
            pareto_front=pareto_front,
            archive=archive,
        )
