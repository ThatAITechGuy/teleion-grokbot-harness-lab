# Teleion Swarm Forge

Pure Python 3.11+ deterministic **Multi-Modal Evolutionary Mutation Swarm Engine** combining **`(mu + lambda)` survival selection**, **NSGA-II Pareto non-dominated sorting + crowding distance**, and a **2D MAP-Elites Quality-Diversity Archive**.

Instead of returning a single brittle winner, each swarm run returns:
- a verified **champion genome**,
- a **non-dominated multi-objective Pareto front**, and
- a **2D MAP-Elites behavioral heatmap** of dozens of genuinely distinct, high-performing variations ready to inspect, copy, or export.

## Repository Layout

| Path | Purpose |
|---|---|
| `engine/swarm_engine.py` | Deterministic `(mu + lambda)` + NSGA-II Pareto + curiosity-coupled MAP-Elites engine (`DomainAdapter`, `SwarmEngine`, `SwarmRunResult`) |
| `engine/map_elites.py` | 2D MAP-Elites Quality-Diversity grid, elitist replacement, frontier curiosity parent sampling, and k-NN novelty |
| `engine/domains.py` | 4 production domain adapters (`VisualLookLBLDomain`, `PhonkAudioStemDomain`, `NeuralShaderParamDomain`, `StoryHarnessPacingDomain`) |
| `benchmarks/run_benchmarks.py` | Real deterministic multi-generation benchmark runner across all 4 domains + 3 analytical optical shader materials |
| `benchmarks/swarm_benchmark_results.json` | Measured Gen-0 -> Final-Gen trajectories, Pareto fronts, and MAP-Elites archives |
| `build_dashboard.py` & `Open.html` | Zero-dependency offline interactive SVG dashboard with convergence curves, clickable 8x8 MAP-Elites grids, JSON genome copy/download, and roadmap explorer |
| `docs/STRATEGIC_FORKS_AND_SWARMS_ROADMAP.md` | 10 high-leverage open-source forks, license isolation matrix, and `3,341 CU` Colab Tesla T4 / L4 GPU training blueprint |
| `tests/test_swarm_engine.py` | Comprehensive unit tests + strict secret/PII/local-path sanitizer gate |

## Measured Benchmarks (`mu=16, lambda=16, 24 generations, 400 evals/domain`)

| Domain Adapter | Gen-0 Best | Final Best | Gain | Pareto Front | MAP-Elites Coverage | QD Score |
|---|---:|---:|---:|---:|---:|---:|
| **`visual_look_lbl`** (3..8L LBL Stack) | `0.7732` | **`0.9168`** | **`+18.6%`** | `25` | `26 / 64 (40.6%)` | `19.53` |
| **`phonk_audio_stem`** (5-Stem DSP Mix) | `0.7894` | **`0.8970`** | **`+13.6%`** | `23` | `32 / 64 (50.0%)` | `25.53` |
| **`neural_shader_param`** (147p SIREN Optics) | `0.5664` | **`0.8228`** | **`+45.3%`** | `22` | `30 / 64 (46.9%)` | `21.35` |
| **`story_harness_pacing`** (Arc & WPM) | `0.7370` | **`0.8653`** | **`+17.4%`** | `21` | `36 / 64 (56.2%)` | `26.35` |

### Analytical Optical Shader Suite (`NeuralShaderParamDomain`)

| Material (Analytical Ground Truth) | Params | Gen-0 MSE -> Final MSE | MSE Drop | Gen-0 MAE -> Final MAE | Final PSNR |
|---|---:|---|---:|---|---:|
| `bioluminescent_water_caustics` (Gerstner + Schlick) | `147` | `0.06443 -> 0.01131` | **`-82.5%`** | `0.2088 -> 0.0828` | **`19.47 dB`** |
| `incandescent_lava_blackbody` (Planck Radiance) | `127` | `0.15908 -> 0.01881` | **`-88.2%`** | `0.3832 -> 0.0796` | **`17.26 dB`** |
| `wet_asphalt_fresnel_puddle` (Schlick + GGX) | `147` | `0.13860 -> 0.00065` | **`-99.5%`** | `0.3346 -> 0.0190` | **`31.84 dB`** |

## Quickstart

```bash
# 1. Run real deterministic multi-generation benchmarks across all 4 domains
python3 benchmarks/run_benchmarks.py

# 2. Rebuild the zero-dependency interactive Open.html explorer
python3 build_dashboard.py

# 3. Run the complete unit test + sanitizer suite
python3 -m unittest discover -s tests -v
```

Open `Open.html` directly in any browser (zero server or external assets required) to explore convergence curves, click any cell in the 8x8 MAP-Elites grids to inspect and copy evolved JSON genomes, and review the 10-fork + GPU training roadmap.
