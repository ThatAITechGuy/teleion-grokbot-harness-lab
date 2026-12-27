"""Teleion Swarm Forge — Unified Multi-Modal Evolutionary Mutation Swarm Engine.

Pure Python 3.11+ deterministic (mu + lambda) + Pareto NSGA-II non-dominated sorting
+ MAP-Elites Quality-Diversity archive engine with pluggable domain adapters.
"""

from .domains import (
    DOMAIN_REGISTRY,
    NeuralShaderParamDomain,
    PhonkAudioStemDomain,
    StoryHarnessPacingDomain,
    VisualLookLBLDomain,
    create_domain,
)
from .map_elites import DescriptorAxis, EliteCell, MapElitesArchive
from .swarm_engine import (
    DomainAdapter,
    EvaluationResult,
    Individual,
    SwarmConfig,
    SwarmEngine,
    SwarmRunResult,
    compute_crowding_distance,
    dominates,
    fast_non_dominated_sort,
)

__all__ = [
    "DOMAIN_REGISTRY",
    "DescriptorAxis",
    "DomainAdapter",
    "EliteCell",
    "EvaluationResult",
    "Individual",
    "MapElitesArchive",
    "NeuralShaderParamDomain",
    "PhonkAudioStemDomain",
    "StoryHarnessPacingDomain",
    "SwarmConfig",
    "SwarmEngine",
    "SwarmRunResult",
    "VisualLookLBLDomain",
    "compute_crowding_distance",
    "create_domain",
    "dominates",
    "fast_non_dominated_sort",
]
