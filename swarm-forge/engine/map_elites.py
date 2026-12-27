"""MAP-Elites Quality-Diversity 2D Archive for Multi-Modal Mutation Swarms.

Instead of collapsing evolutionary search to a single winner, MAP-Elites partitions
a 2D behavioral descriptor space (e.g. Visual Complexity x Mood/Energy, or Tempo x Grit)
into a regular grid and retains the highest-fitness elite in every discovered niche.
"""

from __future__ import annotations

import copy
import dataclasses
import math
import random
from typing import Any


@dataclasses.dataclass(frozen=True)
class DescriptorAxis:
    """Metadata and numeric bounds for one behavioral descriptor axis."""

    key: str
    label: str
    min_value: float
    max_value: float
    bins: int = 8
    unit: str = ""

    def to_bin(self, value: float) -> int:
        """Map a continuous descriptor value into [0, bins - 1] with clamping."""
        if self.max_value <= self.min_value:
            return 0
        norm = (value - self.min_value) / (self.max_value - self.min_value)
        norm = max(0.0, min(1.0, norm))
        idx = int(norm * self.bins)
        return min(self.bins - 1, max(0, idx))

    def normalize(self, value: float) -> float:
        if self.max_value <= self.min_value:
            return 0.0
        return max(0.0, min(1.0, (value - self.min_value) / (self.max_value - self.min_value)))

    def bin_center(self, idx: int) -> float:
        step = (self.max_value - self.min_value) / max(1, self.bins)
        return self.min_value + (idx + 0.5) * step

    def to_dict(self) -> dict[str, Any]:
        return {
            "key": self.key,
            "label": self.label,
            "min_value": self.min_value,
            "max_value": self.max_value,
            "bins": self.bins,
            "unit": self.unit,
        }


@dataclasses.dataclass
class EliteCell:
    """A single winning occupant inside one (bx, by) niche of the MAP-Elites grid."""

    cell_x: int
    cell_y: int
    candidate_id: str
    generation: int
    scalar_fitness: float
    objectives: dict[str, float]
    descriptor: tuple[float, float]
    genome: dict[str, Any]
    summary: str
    metrics: dict[str, float] = dataclasses.field(default_factory=dict)
    curiosity_score: float = 1.0
    updates: int = 1

    def to_dict(self) -> dict[str, Any]:
        return {
            "cell_x": self.cell_x,
            "cell_y": self.cell_y,
            "candidate_id": self.candidate_id,
            "generation": self.generation,
            "scalar_fitness": round(self.scalar_fitness, 6),
            "objectives": {k: round(v, 6) for k, v in self.objectives.items()},
            "descriptor": [round(self.descriptor[0], 5), round(self.descriptor[1], 5)],
            "genome": copy.deepcopy(self.genome),
            "summary": self.summary,
            "metrics": {k: round(v, 6) for k, v in self.metrics.items()},
            "updates": self.updates,
        }


class MapElitesArchive:
    """2D MAP-Elites Quality-Diversity grid with curiosity-driven parent sampling."""

    def __init__(self, axis_x: DescriptorAxis, axis_y: DescriptorAxis) -> None:
        if axis_x.bins < 1 or axis_y.bins < 1:
            raise ValueError("Grid axes must have at least 1 bin.")
        self.axis_x = axis_x
        self.axis_y = axis_y
        self.cells: dict[tuple[int, int], EliteCell] = {}
        self.total_evaluations: int = 0
        self.total_insertions: int = 0
        self.total_improvements: int = 0

    @property
    def total_cells(self) -> int:
        return self.axis_x.bins * self.axis_y.bins

    @property
    def coverage_count(self) -> int:
        return len(self.cells)

    @property
    def coverage_ratio(self) -> float:
        return self.coverage_count / max(1, self.total_cells)

    @property
    def qd_score(self) -> float:
        """Quality-Diversity score: sum of positive scalar fitness across occupied elites."""
        return sum(max(0.0, cell.scalar_fitness) for cell in self.cells.values())

    @property
    def mean_elite_fitness(self) -> float:
        if not self.cells:
            return 0.0
        return sum(c.scalar_fitness for c in self.cells.values()) / len(self.cells)

    @property
    def best_elite(self) -> EliteCell | None:
        if not self.cells:
            return None
        return max(
            self.cells.values(),
            key=lambda c: (c.scalar_fitness, -c.generation, c.candidate_id),
        )

    def coords_for(self, descriptor: tuple[float, float]) -> tuple[int, int]:
        return (self.axis_x.to_bin(descriptor[0]), self.axis_y.to_bin(descriptor[1]))

    def insert(
        self,
        *,
        candidate_id: str,
        generation: int,
        scalar_fitness: float,
        objectives: dict[str, float],
        descriptor: tuple[float, float],
        genome: dict[str, Any],
        summary: str,
        metrics: dict[str, float] | None = None,
    ) -> tuple[bool, bool, tuple[int, int]]:
        """Attempt to insert an evaluated candidate into its behavioral niche.

        Returns:
            (accepted, is_new_cell, (cell_x, cell_y))
        """
        self.total_evaluations += 1
        coords = self.coords_for(descriptor)
        incumbent = self.cells.get(coords)

        if incumbent is None:
            self.cells[coords] = EliteCell(
                cell_x=coords[0],
                cell_y=coords[1],
                candidate_id=candidate_id,
                generation=generation,
                scalar_fitness=scalar_fitness,
                objectives=dict(objectives),
                descriptor=(float(descriptor[0]), float(descriptor[1])),
                genome=copy.deepcopy(genome),
                summary=summary,
                metrics=dict(metrics or {}),
                curiosity_score=1.5,
                updates=1,
            )
            self.total_insertions += 1
            return True, True, coords

        if scalar_fitness > incumbent.scalar_fitness + 1e-12:
            self.cells[coords] = EliteCell(
                cell_x=coords[0],
                cell_y=coords[1],
                candidate_id=candidate_id,
                generation=generation,
                scalar_fitness=scalar_fitness,
                objectives=dict(objectives),
                descriptor=(float(descriptor[0]), float(descriptor[1])),
                genome=copy.deepcopy(genome),
                summary=summary,
                metrics=dict(metrics or {}),
                curiosity_score=min(3.0, incumbent.curiosity_score + 0.5),
                updates=incumbent.updates + 1,
            )
            self.total_insertions += 1
            self.total_improvements += 1
            return True, False, coords

        return False, False, coords

    def reward_parent_cell(self, coords: tuple[int, int] | None, improved: bool) -> None:
        """Adjust curiosity weight (Cully & Demiris curiosity-driven QD selection)."""
        if coords is None or coords not in self.cells:
            return
        cell = self.cells[coords]
        if improved:
            cell.curiosity_score = min(4.0, cell.curiosity_score + 0.6)
        else:
            cell.curiosity_score = max(0.25, cell.curiosity_score * 0.92)

    def novelty_knn(self, descriptor: tuple[float, float], k: int = 5) -> float:
        """Compute mean normalized Euclidean distance to k nearest archive elites."""
        if not self.cells:
            return 1.0
        nx = self.axis_x.normalize(descriptor[0])
        ny = self.axis_y.normalize(descriptor[1])
        dists: list[float] = []
        for cell in self.cells.values():
            cx = self.axis_x.normalize(cell.descriptor[0])
            cy = self.axis_y.normalize(cell.descriptor[1])
            dists.append(math.hypot(nx - cx, ny - cy))
        dists.sort()
        top_k = dists[: max(1, min(k, len(dists)))]
        return sum(top_k) / len(top_k)

    def _neighbor_emptiness(self, coords: tuple[int, int]) -> float:
        """Fraction of Moore-neighborhood cells currently empty (frontier bonus)."""
        cx, cy = coords
        total = 0
        empty = 0
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = cx + dx, cy + dy
                if 0 <= nx < self.axis_x.bins and 0 <= ny < self.axis_y.bins:
                    total += 1
                    if (nx, ny) not in self.cells:
                        empty += 1
        return empty / max(1, total)

    def sample_parent(self, rng: random.Random, *, curiosity_bias: float = 0.65) -> EliteCell:
        """Sample an elite parent balancing frontier curiosity and elite fitness."""
        if not self.cells:
            raise RuntimeError("Cannot sample from an empty MapElitesArchive.")
        ordered_keys = sorted(self.cells.keys())
        elites = [self.cells[k] for k in ordered_keys]
        if len(elites) == 1:
            return elites[0]

        weights: list[float] = []
        for cell in elites:
            frontier = self._neighbor_emptiness((cell.cell_x, cell.cell_y))
            quality = max(0.05, cell.scalar_fitness)
            curiosity = max(0.1, cell.curiosity_score) * (1.0 + 1.4 * frontier)
            w = (1.0 - curiosity_bias) * quality + curiosity_bias * curiosity
            weights.append(max(1e-6, w))

        total_w = sum(weights)
        pick = rng.random() * total_w
        acc = 0.0
        for cell, w in zip(elites, weights):
            acc += w
            if pick <= acc:
                return cell
        return elites[-1]

    def summary_stats(self) -> dict[str, Any]:
        best = self.best_elite
        return {
            "bins_x": self.axis_x.bins,
            "bins_y": self.axis_y.bins,
            "total_cells": self.total_cells,
            "coverage_count": self.coverage_count,
            "coverage_pct": round(self.coverage_ratio * 100.0, 2),
            "qd_score": round(self.qd_score, 6),
            "mean_elite_fitness": round(self.mean_elite_fitness, 6),
            "best_elite_fitness": round(best.scalar_fitness, 6) if best else 0.0,
            "best_elite_cell": [best.cell_x, best.cell_y] if best else None,
            "total_evaluations": self.total_evaluations,
            "total_insertions": self.total_insertions,
            "total_improvements": self.total_improvements,
        }

    def to_dict(self) -> dict[str, Any]:
        ordered_cells = [self.cells[k].to_dict() for k in sorted(self.cells.keys())]
        return {
            "axis_x": self.axis_x.to_dict(),
            "axis_y": self.axis_y.to_dict(),
            "stats": self.summary_stats(),
            "elites": ordered_cells,
        }
