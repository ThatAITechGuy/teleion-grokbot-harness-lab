#!/usr/bin/env python3
"""Build self-contained zero-dependency Open.html Swarm & MAP-Elites Explorer.

Reads `benchmarks/swarm_benchmark_results.json` and embeds the measured benchmark
payload directly inside `Open.html` so double-clicking via `file://` works 100%
offline without CORS issues, while also supporting loading any custom benchmark JSON.
"""

from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent

FORKS_ROADMAP_DATA = [
    {
        "id": 1,
        "name": "FastNoiseLite",
        "repo": "Auburn/FastNoiseLite",
        "license": "MIT",
        "isolation": "Direct Embed",
        "targets": ["Phonk Studio", "Neural-Scene-Lab", "Game Rendering Lexicon"],
        "patch": "Analytical 2D/3D spatial derivatives (dN/dx,dy,dz), seamless periodic loop tiling, and <1e-5 GLSL/JS/Python parity harness.",
        "kpi": "<= 1e-5 cross-lang MAE; < 0.18 ms/1080p pass",
    },
    {
        "id": 2,
        "name": "Delaunator",
        "repo": "mapbox/delaunator",
        "license": "ISC",
        "isolation": "Direct Embed",
        "targets": ["Neural-Scene-Lab (Prism/VR)", "WebGL2 Workbench"],
        "patch": "Constrained semantic-edge locking (no cross-silhouette rubber sheets), optical-flow warm-start coherence, and UV-stable triangle tables.",
        "kpi": "0 T-junction cracks; >=35% stereo edge-halo reduction",
    },
    {
        "id": 3,
        "name": "Simplify.js",
        "repo": "mourner/simplify-js",
        "license": "BSD-2-Clause",
        "isolation": "Direct Embed",
        "targets": ["Story Harnesses", "Phonk Race Minimap", "Neural-Scene-Lab"],
        "patch": "Topology-safe closed-contour Douglas-Peucker with shared junction locking, curvature weighting, and cubic Bezier SVG path export.",
        "kpi": ">=75% vertex reduction at <0.75 px Hausdorff error",
    },
    {
        "id": 4,
        "name": "Three.js / Fieldglass",
        "repo": "mrdoob/three.js",
        "license": "MIT",
        "isolation": "Direct Embed",
        "targets": ["Neural-Scene-Lab VR180", "Phonk Continuous Cinema", "Workbench"],
        "patch": "Insert-anywhere LBL pass graph hook, deterministic frame-clock capture lock, and native YouTube 3D SBS/Top-Bottom/VR180 compositor.",
        "kpi": "Bit-exact offline captures; <=16.6 ms 5-layer LBL budget",
    },
    {
        "id": 5,
        "name": "Depth-Anything-V2",
        "repo": "DepthAnything/Depth-Anything-V2",
        "license": "Apache-2.0 (ViT-S)",
        "isolation": "Permissive ViT-S Default",
        "targets": ["Neural-Scene-Lab VR DIBR", "Visual Look Depth Haze"],
        "patch": "ViT-Small Apache-2.0 default (isolating CC-BY-NC teacher weights), Huber temporal affine scale/shift stabilizer, and mask-guided bilateral upsampling.",
        "kpi": ">=60% drop in temporal depth flicker; <18 ms/frame T4",
    },
    {
        "id": 6,
        "name": "Marigold",
        "repo": "prs-eth/Marigold",
        "license": "Apache-2.0",
        "isolation": "Direct Python Pipeline",
        "targets": ["Neural-Scene-Lab Relighting", "Game Rendering Lexicon"],
        "patch": "4-step distilled fp16 inference profile, optical-flow keyframe normal/albedo propagation, and normal-depth fusion exporter.",
        "kpi": "<=1.4 s/keyframe on T4; <9.5 deg normal angular error",
    },
    {
        "id": 7,
        "name": "ComfyUI-Motion-Lab",
        "repo": "comfyanonymous/ComfyUI",
        "license": "GPL-3.0",
        "isolation": "Strict Sidecar IPC",
        "targets": ["Motion Lab", "Open Media Lab B-Roll"],
        "patch": "Headless JSON-workflow REST/CLI sidecar (zero GPL linking), genome-locked deterministic seed/ControlNet latch nodes, and <=14 GB T4 VRAM guard.",
        "kpi": "0 OOM across 50 T4 runs; 100% IPC license isolation",
    },
    {
        "id": 8,
        "name": "SAM2-Temporal-Masks",
        "repo": "facebookresearch/sam2",
        "license": "Apache-2.0",
        "isolation": "Direct PyTorch Pipeline",
        "targets": ["Neural-Scene-Lab Look 6-Class Masks", "Delaunator Edge Lock"],
        "patch": "Canonical 6-class indexed PNG router + soft hair alpha matte, bidirectional memory-bank occlusion recovery, and boundary uncertainty map.",
        "kpi": ">= +4.5% boundary F1 on occluded hair/hand frames",
    },
    {
        "id": 9,
        "name": "Blender-Open-Movie-Pass-Extractor",
        "repo": "blender/blender",
        "license": "GPL-3.0 (bpy CLI)",
        "isolation": "Strict Sidecar CLI + CC-BY Assets",
        "targets": ["All Visual Labs (Ground-Truth Corpus)"],
        "patch": "Headless bpy compositor dumping aligned 6-channel AOVs (RGB, Depth, Normal, Albedo, Flow, Cryptomatte) from CC-BY Open Movies into SHA-256 shards.",
        "kpi": "12,000 calibrated multi-pass frames; 100% CC-BY clean",
    },
    {
        "id": 10,
        "name": "idea-mutation-swarm-harness",
        "repo": "teleion-swarm-forge (MIT)",
        "license": "MIT",
        "isolation": "Core Orchestrator",
        "targets": ["All 4 Studios (Visual, Phonk, Shaders, Story)"],
        "patch": "Cross-domain co-evolution bridges, batched PyTorch CUDA evaluator plugin for T4 sweeps, and one-click JSON/GLSL/beat-sheet preset exporters.",
        "kpi": "Verified Gen-0->Final gain across 4 domains; 0 sanitizer issues",
    },
]

GPU_BUDGET_TRACKS = [
    {"track": "A: SIREN Optical Shaders (32 mats)", "gpu": "T4", "hours": 32, "cu": 55, "color": "#22d3ee"},
    {"track": "B: Prism Motion & Elasticity MLPs", "gpu": "T4", "hours": 40, "cu": 70, "color": "#38bdf8"},
    {"track": "C: Temporal Depth + Marigold Fusion", "gpu": "T4/L4", "hours": 36, "cu": 105, "color": "#818cf8"},
    {"track": "D: SAM2 Temporal Mask Distillation", "gpu": "L4", "hours": 28, "cu": 115, "color": "#a78bfa"},
    {"track": "E: Phonk Spectral/Groove Surrogate", "gpu": "T4", "hours": 24, "cu": 45, "color": "#f472b6"},
    {"track": "F: Blender CC-BY Multi-Pass Corpus", "gpu": "T4", "hours": 50, "cu": 90, "color": "#34d399"},
]

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Teleion Swarm Forge — Multi-Modal Mutation Swarm &amp; MAP-Elites Explorer</title>
<style>
  :root {
    --bg: #070b14;
    --bg2: #0d1322;
    --card: #111829;
    --card-hi: #162036;
    --border: #1e2d4a;
    --text: #e6edf7;
    --muted: #8fa2c2;
    --cyan: #22d3ee;
    --emerald: #10b981;
    --amber: #f59e0b;
    --violet: #a78bfa;
    --rose: #fb7185;
    --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, sans-serif;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    background: radial-gradient(1200px 600px at 15% -10%, #132241 0%, var(--bg) 55%),
                radial-gradient(900px 500px at 90% 0%, #1d1538 0%, var(--bg) 50%);
    color: var(--text);
    font-family: var(--sans);
    line-height: 1.5;
    min-height: 100vh;
  }
  a { color: var(--cyan); text-decoration: none; }
  a:hover { text-decoration: underline; }
  .shell { max-width: 1420px; margin: 0 auto; padding: 24px 24px 64px; }

  /* Header */
  .hero {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: flex-end;
    gap: 18px;
    padding: 24px 28px;
    background: linear-gradient(135deg, rgba(17,24,41,0.92), rgba(22,32,54,0.86));
    border: 1px solid var(--border);
    border-radius: 16px;
    margin-bottom: 20px;
    box-shadow: 0 20px 50px rgba(0,0,0,0.38);
  }
  .badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-family: var(--mono);
    font-size: 11px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--cyan);
    background: rgba(34,211,238,0.1);
    border: 1px solid rgba(34,211,238,0.28);
    padding: 4px 10px;
    border-radius: 999px;
    margin-bottom: 10px;
  }
  h1 { margin: 0 0 6px; font-size: 28px; font-weight: 700; letter-spacing: -0.02em; }
  .subtitle { margin: 0; color: var(--muted); font-size: 14px; max-width: 780px; }
  .hero-actions { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
  .btn {
    cursor: pointer;
    font-family: var(--sans);
    font-size: 13px;
    font-weight: 600;
    padding: 9px 14px;
    border-radius: 10px;
    border: 1px solid var(--border);
    background: var(--card-hi);
    color: var(--text);
    transition: all 0.16s ease;
  }
  .btn:hover { border-color: var(--cyan); color: var(--cyan); transform: translateY(-1px); }
  .btn-primary {
    background: linear-gradient(135deg, #0891b2, #2563eb);
    border-color: rgba(34,211,238,0.5);
    color: #fff;
  }
  .btn-primary:hover { color: #fff; filter: brightness(1.1); }
  input[type="file"] { display: none; }

  /* KPI Strip */
  .kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 14px;
    margin-bottom: 22px;
  }
  .kpi {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 16px 18px;
  }
  .kpi-label {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: var(--muted);
    font-family: var(--mono);
  }
  .kpi-val {
    font-size: 26px;
    font-weight: 700;
    margin: 4px 0 2px;
    font-family: var(--mono);
    letter-spacing: -0.02em;
  }
  .kpi-sub { font-size: 12px; color: var(--muted); }

  /* Tabs */
  .nav-tabs {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 20px;
    border-bottom: 1px solid var(--border);
    padding-bottom: 12px;
  }
  .tab-btn {
    cursor: pointer;
    background: transparent;
    border: 1px solid transparent;
    color: var(--muted);
    padding: 9px 16px;
    border-radius: 10px;
    font-size: 14px;
    font-weight: 600;
    transition: all 0.15s ease;
  }
  .tab-btn:hover { color: var(--text); background: rgba(255,255,255,0.03); }
  .tab-btn.active {
    background: rgba(34,211,238,0.12);
    border-color: rgba(34,211,238,0.4);
    color: var(--cyan);
  }
  .view-panel { display: none; }
  .view-panel.active { display: block; }

  /* Cards & Grids */
  .grid-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; margin-bottom: 18px; }
  .grid-explorer { display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, 0.9fr); gap: 18px; margin-bottom: 18px; }
  @media (max-width: 1020px) {
    .grid-2, .grid-explorer { grid-template-columns: 1fr; }
  }
  .card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 18px 20px;
    position: relative;
  }
  .card h2 {
    margin: 0 0 4px;
    font-size: 16px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }
  .card-sub { font-size: 12.5px; color: var(--muted); margin: 0 0 14px; }

  /* Domain Pills */
  .pill-bar { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; }
  .pill {
    cursor: pointer;
    padding: 8px 14px;
    border-radius: 999px;
    border: 1px solid var(--border);
    background: var(--bg2);
    color: var(--muted);
    font-size: 13px;
    font-weight: 600;
    transition: all 0.15s;
  }
  .pill:hover { color: var(--text); border-color: #36507d; }
  .pill.active {
    color: #05101a;
    border-color: transparent;
    font-weight: 700;
  }

  /* Tables */
  .table-wrap { overflow-x: auto; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th, td { padding: 10px 12px; text-align: left; border-bottom: 1px solid rgba(30,45,74,0.8); }
  th {
    font-family: var(--mono);
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--muted);
  }
  td.num, th.num { text-align: right; font-family: var(--mono); }
  .delta-pos { color: var(--emerald); font-weight: 700; }
  .dot {
    display: inline-block;
    width: 10px;
    height: 10px;
    border-radius: 50%;
    margin-right: 8px;
    vertical-align: middle;
  }

  /* SVG Charts */
  svg.chart { width: 100%; height: auto; display: block; overflow: visible; }
  .legend { display: flex; flex-wrap: wrap; gap: 14px; margin-top: 10px; font-size: 12px; color: var(--muted); }
  .legend-item { display: inline-flex; align-items: center; gap: 6px; }

  /* MAP-Elites Heatmap Grid */
  .heatmap-layout { display: grid; grid-template-columns: 32px 1fr; gap: 8px; align-items: center; }
  .y-axis-label {
    writing-mode: vertical-rl;
    transform: rotate(180deg);
    text-align: center;
    font-family: var(--mono);
    font-size: 11px;
    color: var(--muted);
    letter-spacing: 0.05em;
  }
  .x-axis-label {
    text-align: center;
    font-family: var(--mono);
    font-size: 11px;
    color: var(--muted);
    margin-top: 8px;
    letter-spacing: 0.05em;
  }
  .map-grid {
    display: grid;
    grid-template-columns: repeat(8, minmax(0, 1fr));
    gap: 5px;
    background: #080d18;
    padding: 8px;
    border-radius: 12px;
    border: 1px solid var(--border);
  }
  .map-cell {
    aspect-ratio: 1 / 1;
    border-radius: 7px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    font-family: var(--mono);
    font-size: 11px;
    border: 1px solid rgba(255,255,255,0.05);
    background: rgba(255,255,255,0.02);
    color: rgba(255,255,255,0.18);
    user-select: none;
    transition: transform 0.12s ease, box-shadow 0.12s ease, border-color 0.12s ease;
    position: relative;
  }
  .map-cell.occupied {
    cursor: pointer;
    color: #06101b;
    font-weight: 700;
    border-color: rgba(255,255,255,0.22);
  }
  .map-cell.occupied:hover {
    transform: scale(1.07);
    z-index: 3;
    box-shadow: 0 0 0 2px #fff;
  }
  .map-cell.selected {
    box-shadow: 0 0 0 2.5px #fff, 0 0 18px rgba(34,211,238,0.75);
    z-index: 4;
  }
  .map-cell.champion::after {
    content: "★";
    position: absolute;
    top: 2px;
    right: 4px;
    font-size: 10px;
    color: #fff;
    text-shadow: 0 1px 3px rgba(0,0,0,0.9);
  }
  .cell-gen { font-size: 9px; opacity: 0.72; font-weight: 600; }

  /* Inspector */
  .obj-bars { display: flex; flex-direction: column; gap: 8px; margin: 12px 0; }
  .obj-row { display: grid; grid-template-columns: 165px 1fr 54px; gap: 10px; align-items: center; font-size: 12px; }
  .obj-track { height: 9px; background: #0a1020; border-radius: 999px; overflow: hidden; border: 1px solid var(--border); }
  .obj-fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #06b6d4, #10b981); }
  .metrics-chips { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0 12px; }
  .chip {
    font-family: var(--mono);
    font-size: 11.5px;
    padding: 4px 9px;
    border-radius: 8px;
    background: var(--bg2);
    border: 1px solid var(--border);
    color: var(--text);
  }
  pre.genome-box {
    margin: 0;
    background: #060a12;
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 12px 14px;
    font-family: var(--mono);
    font-size: 11.5px;
    line-height: 1.45;
    max-height: 310px;
    overflow: auto;
    color: #c7dcf8;
  }
  .inspector-toolbar { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0; }
  .toast {
    position: fixed;
    right: 22px;
    bottom: 22px;
    background: #0d2238;
    border: 1px solid var(--cyan);
    color: var(--text);
    padding: 10px 16px;
    border-radius: 10px;
    font-size: 13px;
    font-weight: 600;
    box-shadow: 0 10px 30px rgba(0,0,0,0.45);
    opacity: 0;
    pointer-events: none;
    transform: translateY(10px);
    transition: all 0.2s ease;
    z-index: 50;
  }
  .toast.show { opacity: 1; transform: translateY(0); }

  /* Roadmap Cards */
  .fork-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(310px, 1fr));
    gap: 14px;
    margin-bottom: 20px;
  }
  .fork-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 16px 18px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .fork-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; }
  .fork-title { font-weight: 700; font-size: 15px; }
  .fork-repo { font-family: var(--mono); font-size: 11.5px; color: var(--cyan); }
  .lic-badge {
    font-family: var(--mono);
    font-size: 10.5px;
    padding: 3px 8px;
    border-radius: 999px;
    white-space: nowrap;
    font-weight: 700;
  }
  .lic-perm { background: rgba(16,185,129,0.16); color: #34d399; border: 1px solid rgba(16,185,129,0.35); }
  .lic-gpl { background: rgba(245,158,11,0.16); color: #fbbf24; border: 1px solid rgba(245,158,11,0.38); }
  .fork-patch { font-size: 12.5px; color: #cbd5e1; margin: 0; }
  .fork-kpi { font-family: var(--mono); font-size: 11.5px; color: var(--emerald); }

  /* GPU Budget Bar */
  .cu-bar {
    height: 26px;
    border-radius: 10px;
    overflow: hidden;
    display: flex;
    background: #0a1020;
    border: 1px solid var(--border);
    margin: 12px 0 14px;
  }
  .cu-seg { height: 100%; transition: filter 0.15s; }
  .cu-seg:hover { filter: brightness(1.2); }
  .select-inline {
    background: var(--bg2);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 4px 8px;
    font-size: 12px;
    font-family: var(--mono);
  }
</style>
</head>
<body>
<div class="shell">
  <header class="hero">
    <div>
      <div class="badge">Teleion Swarm Forge • (μ + λ) + NSGA-II Pareto + MAP-Elites QD</div>
      <h1>Multi-Modal Mutation Swarm &amp; MAP-Elites Explorer</h1>
      <p class="subtitle">
        Real deterministic multi-generation evolutionary benchmarks across Visual Look LBL Stacks,
        5-Stem Phonk Audio DSP, Compact 127–147p SIREN Optical Shaders, and Story Harness Pacing —
        plus the 10-Fork Open-Source &amp; Tesla T4 GPU Engineering Blueprint.
      </p>
    </div>
    <div class="hero-actions">
      <label class="btn" for="jsonFileInput">Load Custom JSON</label>
      <input id="jsonFileInput" type="file" accept=".json,application/json" />
      <button class="btn btn-primary" id="downloadFullJsonBtn">Export Benchmark JSON</button>
    </div>
  </header>

  <section class="kpi-grid" id="kpiStrip"></section>

  <nav class="nav-tabs">
    <button class="tab-btn active" data-tab="overview">1. Convergence &amp; Optical Benchmarks</button>
    <button class="tab-btn" data-tab="mapelites">2. Interactive MAP-Elites Grids &amp; Pareto Explorer</button>
    <button class="tab-btn" data-tab="roadmap">3. 10-Fork OSS &amp; 3,341 CU GPU Roadmap</button>
  </nav>

  <!-- TAB 1: OVERVIEW -->
  <section class="view-panel active" id="tab-overview">
    <div class="grid-2">
      <div class="card">
        <h2>Per-Generation Best Fitness Convergence <span style="font-size:12px;color:var(--muted);font-family:var(--mono)" id="cfgTag"></span></h2>
        <p class="card-sub">Measured scalar fitness trajectory from Gen-0 through Final Gen (solid = best elite, dashed = active μ mean).</p>
        <div id="convergenceChart"></div>
        <div class="legend" id="convergenceLegend"></div>
      </div>
      <div class="card">
        <h2>Optical Shader Proxy MSE Reduction (3 Analytical Optics Laws)</h2>
        <p class="card-sub">Compact 127–147 param SIREN proxies converging against Gerstner Caustics, Planck Blackbody, and Schlick+GGX Asphalt.</p>
        <div id="shaderChart"></div>
        <div class="legend" id="shaderLegend"></div>
      </div>
    </div>

    <div class="card">
      <h2>Measured Cross-Domain Swarm Summary</h2>
      <p class="card-sub">Every number below comes directly from deterministic multi-generation runs in <code>benchmarks/run_benchmarks.py</code>.</p>
      <div class="table-wrap">
        <table id="summaryTable"></table>
      </div>
    </div>
  </section>

  <!-- TAB 2: MAP-ELITES & PARETO -->
  <section class="view-panel" id="tab-mapelites">
    <div class="pill-bar" id="domainPills"></div>

    <div class="grid-explorer">
      <div class="card">
        <h2 id="mapTitle">MAP-Elites 2D Variation Archive</h2>
        <p class="card-sub" id="mapSubtitle">Click any occupied cell to inspect &amp; copy its evolved JSON genome. ★ marks the domain champion.</p>
        <div class="heatmap-layout">
          <div class="y-axis-label" id="mapYAxis">Y Axis</div>
          <div>
            <div class="map-grid" id="mapGrid"></div>
            <div class="x-axis-label" id="mapXAxis">X Axis</div>
          </div>
        </div>
        <div class="metrics-chips" id="mapStatsChips" style="margin-top:14px;"></div>
      </div>

      <div class="card">
        <h2 id="inspectorTitle">Elite Genome Inspector</h2>
        <p class="card-sub" id="inspectorSummary">Select a cell from the MAP-Elites grid or a dot from the Pareto front.</p>
        <div class="obj-bars" id="inspectorObjectives"></div>
        <div class="metrics-chips" id="inspectorMetrics"></div>
        <div class="inspector-toolbar">
          <button class="btn btn-primary" id="copyGenomeBtn">Copy Evolved JSON Genome</button>
          <button class="btn" id="downloadGenomeBtn">Download Genome .json</button>
          <button class="btn" id="selectChampionBtn">Jump to Champion ★</button>
        </div>
        <pre class="genome-box" id="genomeJsonBox">{}</pre>
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <h2>
          <span>Non-Dominated Pareto Front Trade-Offs</span>
          <span style="display:flex;gap:6px;align-items:center;">
            <select class="select-inline" id="paretoXSelect"></select>
            <span style="font-size:11px;color:var(--muted)">vs</span>
            <select class="select-inline" id="paretoYSelect"></select>
          </span>
        </h2>
        <p class="card-sub">Click any non-dominated solution dot to inspect its trade-off genome.</p>
        <div id="paretoChart"></div>
      </div>
      <div class="card">
        <h2>Domain MAP-Elites Coverage &amp; QD Score Trajectory</h2>
        <p class="card-sub">Archive niches discovered (left axis) and cumulative Quality-Diversity score (right axis) over generations.</p>
        <div id="qdChart"></div>
      </div>
    </div>
  </section>

  <!-- TAB 3: 10-FORK & GPU ROADMAP -->
  <section class="view-panel" id="tab-roadmap">
    <div class="card" style="margin-bottom:18px;">
      <h2>Colab GPU Compute-Unit Allocation — 3,341 CU Total (480 CU Wave-1 / 2,861 CU Scale Reserve)</h2>
      <p class="card-sub">Disciplined Tesla T4 / NVIDIA L4 allocation grounded on verified 3.5s 96-candidate parallel sweeps. Zero private media uploaded to cloud runtimes.</p>
      <div class="cu-bar" id="gpuCuBar"></div>
      <div class="legend" id="gpuCuLegend"></div>
      <div class="table-wrap" style="margin-top:14px;">
        <table id="gpuTrackTable"></table>
      </div>
    </div>

    <div class="pill-bar" id="forkFilterBar">
      <button class="pill active" data-filter="all" style="background:var(--cyan);color:#05101a;">All 10 Forks</button>
      <button class="pill" data-filter="permissive">Permissive (MIT / ISC / BSD / Apache-2.0)</button>
      <button class="pill" data-filter="gpl">GPL-3.0 Strict Sidecar IPC</button>
    </div>
    <div class="fork-grid" id="forkGrid"></div>
  </section>
</div>

<div class="toast" id="toast">Copied!</div>

<script id="swarm-data" type="application/json">__SWARM_BENCHMARK_JSON__</script>
<script id="roadmap-data" type="application/json">__ROADMAP_JSON__</script>

<script>
(() => {
  const DOMAIN_COLORS = {
    visual_look_lbl: "#22d3ee",
    phonk_audio_stem: "#f472b6",
    neural_shader_param: "#a78bfa",
    story_harness_pacing: "#34d399",
  };
  const SHADER_COLORS = {
    bioluminescent_water_caustics: "#22d3ee",
    incandescent_lava_blackbody: "#f59e0b",
    wet_asphalt_fresnel_puddle: "#a78bfa",
  };

  let DATA = JSON.parse(document.getElementById("swarm-data").textContent);
  const ROADMAP = JSON.parse(document.getElementById("roadmap-data").textContent);

  let activeDomain = "visual_look_lbl";
  let selectedItem = null;
  let activeForkFilter = "all";

  function showToast(msg) {
    const t = document.getElementById("toast");
    t.textContent = msg;
    t.classList.add("show");
    clearTimeout(showToast._timer);
    showToast._timer = setTimeout(() => t.classList.remove("show"), 2000);
  }

  function heatColor(t) {
    // Smooth dark-teal -> emerald -> bright-cyan -> gold ramp for [0, 1]
    const x = Math.max(0, Math.min(1, t));
    const stops = [
      [0.0, [24, 52, 92]],
      [0.35, [14, 116, 144]],
      [0.65, [16, 185, 129]],
      [0.88, [56, 189, 248]],
      [1.0, [250, 204, 21]],
    ];
    for (let i = 0; i < stops.length - 1; i++) {
      const [p0, c0] = stops[i];
      const [p1, c1] = stops[i + 1];
      if (x >= p0 && x <= p1) {
        const f = (x - p0) / Math.max(1e-6, p1 - p0);
        const r = Math.round(c0[0] + f * (c1[0] - c0[0]));
        const g = Math.round(c0[1] + f * (c1[1] - c0[1]));
        const b = Math.round(c0[2] + f * (c1[2] - c0[2]));
        return `rgb(${r},${g},${b})`;
      }
    }
    return "rgb(250,204,21)";
  }

  function renderKPIs() {
    const rows = DATA.summary_table;
    const totalElites = rows.reduce((a, r) => a + r.map_coverage_count, 0);
    const totalCells = rows.reduce((a, r) => a + r.map_total_cells, 0);
    const avgGain = rows.reduce((a, r) => a + r.fitness_gain_pct, 0) / rows.length;
    const totalPareto = rows.reduce((a, r) => a + r.pareto_front_size, 0);
    const bestShader = Object.values(DATA.shader_optics_suite).reduce(
      (best, cur) => (cur.mse_reduction_pct > best.mse_reduction_pct ? cur : best)
    );
    const cards = [
      {
        label: "Avg Gen-0 → Final Gain",
        val: `+${avgGain.toFixed(1)}%`,
        sub: `Across all 4 live domain adapters (${DATA.benchmark_config.generations} gens)`,
        color: "#10b981",
      },
      {
        label: "Unique MAP-Elites Discovered",
        val: `${totalElites} / ${totalCells}`,
        sub: `${((totalElites / totalCells) * 100).toFixed(1)}% aggregate 2D niche coverage`,
        color: "#22d3ee",
      },
      {
        label: "Peak Optical Shader MSE Drop",
        val: `-${bestShader.mse_reduction_pct.toFixed(1)}%`,
        sub: `${bestShader.final_psnr_db.toFixed(2)} dB PSNR (${bestShader.param_count} params)`,
        color: "#a78bfa",
      },
      {
        label: "Non-Dominated Pareto Elites",
        val: `${totalPareto}`,
        sub: `Active multi-objective frontier solutions across 4 domains`,
        color: "#f472b6",
      },
      {
        label: "Total Benchmark Wall Time",
        val: `${(DATA.total_elapsed_ms / 1000).toFixed(2)}s`,
        sub: `Pure Python stdlib • ${DATA.benchmark_config.evaluations_per_domain} evals/domain`,
        color: "#f59e0b",
      },
    ];
    document.getElementById("kpiStrip").innerHTML = cards
      .map(
        (c) => `
      <div class="kpi">
        <div class="kpi-label">${c.label}</div>
        <div class="kpi-val" style="color:${c.color}">${c.val}</div>
        <div class="kpi-sub">${c.sub}</div>
      </div>`
      )
      .join("");

    document.getElementById("cfgTag").textContent =
      `μ=${DATA.benchmark_config.mu} λ=${DATA.benchmark_config.lambda} G=${DATA.benchmark_config.generations}`;
  }

  function renderConvergenceChart() {
    const W = 620, H = 260, pad = { l: 46, r: 16, t: 16, b: 34 };
    const iw = W - pad.l - pad.r, ih = H - pad.t - pad.b;
    const gens = DATA.benchmark_config.generations;

    let minY = 0.40, maxY = 0.96;
    Object.values(DATA.domains).forEach((d) => {
      d.history.forEach((h) => {
        minY = Math.min(minY, h.mean_fitness - 0.03);
        maxY = Math.max(maxY, h.best_fitness + 0.03);
      });
    });
    minY = Math.max(0.0, Math.floor(minY * 10) / 10);
    maxY = Math.min(1.0, Math.ceil(maxY * 10) / 10);

    const sx = (g) => pad.l + (g / Math.max(1, gens)) * iw;
    const sy = (v) => pad.t + ih - ((v - minY) / Math.max(1e-6, maxY - minY)) * ih;

    let svg = `<svg class="chart" viewBox="0 0 ${W} ${H}">`;
    // Horizontal gridlines
    for (let i = 0; i <= 5; i++) {
      const v = minY + (i / 5) * (maxY - minY);
      const y = sy(v);
      svg += `<line x1="${pad.l}" y1="${y}" x2="${W - pad.r}" y2="${y}" stroke="#1c2a44" stroke-width="1"/>`;
      svg += `<text x="${pad.l - 8}" y="${y + 4}" text-anchor="end" fill="#7c93b8" font-size="10" font-family="monospace">${v.toFixed(2)}</text>`;
    }
    // X ticks
    for (let g = 0; g <= gens; g += Math.max(1, Math.round(gens / 6))) {
      const x = sx(g);
      svg += `<text x="${x}" y="${H - 10}" text-anchor="middle" fill="#7c93b8" font-size="10" font-family="monospace">G${g}</text>`;
    }

    // Series
    Object.entries(DATA.domains).forEach(([name, dom]) => {
      const col = DOMAIN_COLORS[name] || "#22d3ee";
      const ptsBest = dom.history.map((h) => `${sx(h.generation).toFixed(1)},${sy(h.best_fitness).toFixed(1)}`).join(" ");
      const ptsMean = dom.history.map((h) => `${sx(h.generation).toFixed(1)},${sy(h.mean_fitness).toFixed(1)}`).join(" ");
      svg += `<polyline fill="none" stroke="${col}" stroke-width="1.5" stroke-dasharray="4 4" opacity="0.45" points="${ptsMean}"/>`;
      svg += `<polyline fill="none" stroke="${col}" stroke-width="2.6" points="${ptsBest}"/>`;
      const last = dom.history[dom.history.length - 1];
      svg += `<circle cx="${sx(last.generation)}" cy="${sy(last.best_fitness)}" r="4" fill="${col}" stroke="#070b14" stroke-width="1.5"/>`;
    });

    svg += `</svg>`;
    document.getElementById("convergenceChart").innerHTML = svg;
    document.getElementById("convergenceLegend").innerHTML = DATA.summary_table
      .map((r) => {
        const col = DOMAIN_COLORS[r.domain_name];
        return `<span class="legend-item"><span class="dot" style="background:${col}"></span>${r.domain_name} (${r.gen0_best_fitness.toFixed(3)} → <b>${r.final_best_fitness.toFixed(3)}</b>)</span>`;
      })
      .join("");
  }

  function renderShaderChart() {
    const W = 620, H = 260, pad = { l: 52, r: 16, t: 16, b: 34 };
    const iw = W - pad.l - pad.r, ih = H - pad.t - pad.b;
    const suite = Object.values(DATA.shader_optics_suite);
    const gens = suite[0].mse_trajectory.length - 1;
    let maxMse = 0.01;
    suite.forEach((s) => s.mse_trajectory.forEach((v) => { maxMse = Math.max(maxMse, v); }));
    maxMse = Math.ceil(maxMse * 20) / 20;

    const sx = (g) => pad.l + (g / Math.max(1, gens)) * iw;
    const sy = (v) => pad.t + ih - (v / Math.max(1e-6, maxMse)) * ih;

    let svg = `<svg class="chart" viewBox="0 0 ${W} ${H}">`;
    for (let i = 0; i <= 5; i++) {
      const v = (i / 5) * maxMse;
      const y = sy(v);
      svg += `<line x1="${pad.l}" y1="${y}" x2="${W - pad.r}" y2="${y}" stroke="#1c2a44" stroke-width="1"/>`;
      svg += `<text x="${pad.l - 8}" y="${y + 4}" text-anchor="end" fill="#7c93b8" font-size="10" font-family="monospace">${v.toFixed(3)}</text>`;
    }
    for (let g = 0; g <= gens; g += Math.max(1, Math.round(gens / 6))) {
      svg += `<text x="${sx(g)}" y="${H - 10}" text-anchor="middle" fill="#7c93b8" font-size="10" font-family="monospace">G${g}</text>`;
    }

    suite.forEach((s) => {
      const col = SHADER_COLORS[s.material] || "#22d3ee";
      const pts = s.mse_trajectory.map((v, g) => `${sx(g).toFixed(1)},${sy(v).toFixed(1)}`).join(" ");
      svg += `<polyline fill="none" stroke="${col}" stroke-width="2.6" points="${pts}"/>`;
      const lastV = s.mse_trajectory[s.mse_trajectory.length - 1];
      svg += `<circle cx="${sx(gens)}" cy="${sy(lastV)}" r="4" fill="${col}" stroke="#070b14" stroke-width="1.5"/>`;
    });
    svg += `</svg>`;
    document.getElementById("shaderChart").innerHTML = svg;
    document.getElementById("shaderLegend").innerHTML = suite
      .map((s) => {
        const col = SHADER_COLORS[s.material];
        return `<span class="legend-item"><span class="dot" style="background:${col}"></span>${s.material} (${s.param_count}p): <b>-${s.mse_reduction_pct.toFixed(1)}% MSE</b> / ${s.final_psnr_db.toFixed(1)} dB</span>`;
      })
      .join("");
  }

  function renderSummaryTable() {
    const header = `
      <thead><tr>
        <th>Domain Adapter</th>
        <th class="num">Gen-0 Best</th>
        <th class="num">Final Best</th>
        <th class="num">Fitness Gain</th>
        <th class="num">Pareto Front</th>
        <th class="num">MAP-Elites Grid</th>
        <th class="num">QD Score</th>
        <th class="num">Runtime</th>
      </tr></thead>`;
    const body = DATA.summary_table
      .map((r) => {
        const col = DOMAIN_COLORS[r.domain_name];
        return `<tr>
          <td><span class="dot" style="background:${col}"></span><b>${r.domain_title}</b><div style="font-size:11px;color:var(--muted);font-family:var(--mono)">${r.domain_name} • seed ${r.seed}</div></td>
          <td class="num">${r.gen0_best_fitness.toFixed(4)}</td>
          <td class="num"><b>${r.final_best_fitness.toFixed(4)}</b></td>
          <td class="num delta-pos">+${r.fitness_gain_abs.toFixed(4)} (+${r.fitness_gain_pct.toFixed(1)}%)</td>
          <td class="num">${r.pareto_front_size}</td>
          <td class="num">${r.map_coverage_count} / ${r.map_total_cells} (${r.map_coverage_pct.toFixed(1)}%)</td>
          <td class="num">${r.qd_score.toFixed(2)}</td>
          <td class="num">${r.elapsed_ms.toFixed(1)} ms</td>
        </tr>`;
      })
      .join("");
    document.getElementById("summaryTable").innerHTML = header + `<tbody>${body}</tbody>`;
  }

  function renderDomainPills() {
    const bar = document.getElementById("domainPills");
    bar.innerHTML = DATA.summary_table
      .map((r) => {
        const active = r.domain_name === activeDomain;
        const col = DOMAIN_COLORS[r.domain_name];
        const style = active ? `background:${col};color:#05101a;` : "";
        return `<button class="pill ${active ? "active" : ""}" data-domain="${r.domain_name}" style="${style}">${r.domain_title} (${r.map_coverage_count}/${r.map_total_cells})</button>`;
      })
      .join("");
    bar.querySelectorAll(".pill").forEach((btn) => {
      btn.onclick = () => {
        activeDomain = btn.dataset.domain;
        selectedItem = null;
        renderExplorer();
      };
    });
  }

  function inspectCandidate(item, labelPrefix = "Elite") {
    selectedItem = item;
    const dom = DATA.domains[activeDomain];
    document.getElementById("inspectorTitle").textContent = `${labelPrefix}: ${item.candidate_id}`;
    document.getElementById("inspectorSummary").textContent =
      `Gen ${item.generation} • Scalar Fitness ${item.scalar_fitness.toFixed(4)} • ${item.summary}`;

    document.getElementById("inspectorObjectives").innerHTML = dom.objective_names
      .map((name) => {
        const v = item.objectives[name] ?? 0;
        const pct = Math.max(0, Math.min(100, v * 100));
        return `
        <div class="obj-row">
          <span style="font-family:var(--mono);color:var(--muted)">${name}</span>
          <div class="obj-track"><div class="obj-fill" style="width:${pct.toFixed(1)}%"></div></div>
          <span style="font-family:var(--mono);text-align:right;font-weight:700">${v.toFixed(3)}</span>
        </div>`;
      })
      .join("");

    const mChips = Object.entries(item.metrics || {}).map(
      ([k, v]) => `<span class="chip">${k}: <b>${typeof v === "number" ? v.toFixed(4).replace(/\.?0+$/, "") : v}</b></span>`
    );
    if (item.cell_x !== undefined) {
      mChips.unshift(`<span class="chip">Cell: <b>(${item.cell_x}, ${item.cell_y})</b></span>`);
    }
    document.getElementById("inspectorMetrics").innerHTML = mChips.join("");
    document.getElementById("genomeJsonBox").textContent = JSON.stringify(item.genome, null, 2);

    document.querySelectorAll(".map-cell.selected").forEach((el) => el.classList.remove("selected"));
    if (item.cell_x !== undefined) {
      const target = document.querySelector(`.map-cell[data-cx="${item.cell_x}"][data-cy="${item.cell_y}"]`);
      if (target) target.classList.add("selected");
    }
  }

  function renderMapGrid() {
    const dom = DATA.domains[activeDomain];
    const me = dom.map_elites;
    const stats = me.stats;
    document.getElementById("mapTitle").textContent = `${dom.domain_title} — MAP-Elites 2D Grid`;
    document.getElementById("mapXAxis").textContent =
      `${me.axis_x.label} [${me.axis_x.min_value} → ${me.axis_x.max_value} ${me.axis_x.unit}]`;
    document.getElementById("mapYAxis").textContent =
      `${me.axis_y.label} [${me.axis_y.min_value} → ${me.axis_y.max_value} ${me.axis_y.unit}]`;

    const cellMap = new Map();
    let minF = 1.0, maxF = 0.0;
    me.elites.forEach((e) => {
      cellMap.set(`${e.cell_x},${e.cell_y}`, e);
      minF = Math.min(minF, e.scalar_fitness);
      maxF = Math.max(maxF, e.scalar_fitness);
    });
    const bestCell = stats.best_elite_cell ? `${stats.best_elite_cell[0]},${stats.best_elite_cell[1]}` : "";

    const grid = document.getElementById("mapGrid");
    grid.style.gridTemplateColumns = `repeat(${me.axis_x.bins}, minmax(0, 1fr))`;
    let html = "";
    // Render top row (bins_y - 1) down to bottom row (0) so Y increases upward
    for (let y = me.axis_y.bins - 1; y >= 0; y--) {
      for (let x = 0; x < me.axis_x.bins; x++) {
        const key = `${x},${y}`;
        const e = cellMap.get(key);
        if (e) {
          const norm = (e.scalar_fitness - minF) / Math.max(1e-4, maxF - minF);
          const bg = heatColor(norm);
          const isChamp = key === bestCell;
          html += `<div class="map-cell occupied ${isChamp ? "champion" : ""}" data-cx="${x}" data-cy="${y}" style="background:${bg}" title="Cell (${x},${y}) • Fitness ${e.scalar_fitness.toFixed(4)} • Gen ${e.generation}">
            <span>${e.scalar_fitness.toFixed(2)}</span>
            <span class="cell-gen">G${e.generation}</span>
          </div>`;
        } else {
          html += `<div class="map-cell" title="Unexplored niche (${x},${y})">·</div>`;
        }
      }
    }
    grid.innerHTML = html;
    grid.querySelectorAll(".map-cell.occupied").forEach((el) => {
      el.onclick = () => {
        const e = cellMap.get(`${el.dataset.cx},${el.dataset.cy}`);
        if (e) inspectCandidate(e, "MAP-Elite");
      };
    });

    document.getElementById("mapStatsChips").innerHTML = [
      `Coverage: <b>${stats.coverage_count}/${stats.total_cells} (${stats.coverage_pct}%)</b>`,
      `QD Score: <b>${stats.qd_score.toFixed(2)}</b>`,
      `Mean Elite: <b>${stats.mean_elite_fitness.toFixed(4)}</b>`,
      `Best Elite: <b>${stats.best_elite_fitness.toFixed(4)}</b>`,
      `Improvements: <b>${stats.total_improvements}</b>`,
    ]
      .map((s) => `<span class="chip">${s}</span>`)
      .join("");

    // Default select champion elite
    if (!selectedItem && bestCell && cellMap.has(bestCell)) {
      inspectCandidate(cellMap.get(bestCell), "Champion MAP-Elite ★");
    }
  }

  function renderParetoChart() {
    const dom = DATA.domains[activeDomain];
    const selX = document.getElementById("paretoXSelect");
    const selY = document.getElementById("paretoYSelect");
    if (selX.dataset.domain !== activeDomain) {
      const opts = dom.objective_names.map((o) => `<option value="${o}">${o}</option>`).join("");
      selX.innerHTML = opts;
      selY.innerHTML = opts;
      selX.value = dom.objective_names[0];
      selY.value = dom.objective_names[1] || dom.objective_names[0];
      selX.dataset.domain = activeDomain;
    }
    const ox = selX.value, oy = selY.value;
    const W = 580, H = 240, pad = { l: 48, r: 18, t: 16, b: 34 };
    const iw = W - pad.l - pad.r, ih = H - pad.t - pad.b;

    const sx = (v) => pad.l + Math.max(0, Math.min(1, v)) * iw;
    const sy = (v) => pad.t + ih - Math.max(0, Math.min(1, v)) * ih;
    const col = DOMAIN_COLORS[activeDomain] || "#22d3ee";

    let svg = `<svg class="chart" viewBox="0 0 ${W} ${H}">`;
    for (let i = 0; i <= 4; i++) {
      const v = i * 0.25;
      svg += `<line x1="${pad.l}" y1="${sy(v)}" x2="${W - pad.r}" y2="${sy(v)}" stroke="#1c2a44"/>`;
      svg += `<line x1="${sx(v)}" y1="${pad.t}" x2="${sx(v)}" y2="${H - pad.b}" stroke="#1c2a44"/>`;
      svg += `<text x="${pad.l - 8}" y="${sy(v) + 4}" text-anchor="end" fill="#7c93b8" font-size="10" font-family="monospace">${v.toFixed(2)}</text>`;
      svg += `<text x="${sx(v)}" y="${H - 12}" text-anchor="middle" fill="#7c93b8" font-size="10" font-family="monospace">${v.toFixed(2)}</text>`;
    }

    dom.pareto_front.forEach((ind, idx) => {
      const cx = sx(ind.objectives[ox] ?? 0);
      const cy = sy(ind.objectives[oy] ?? 0);
      const isChamp = ind.candidate_id === dom.champion.candidate_id;
      svg += `<circle data-pidx="${idx}" cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${isChamp ? 7 : 5}" fill="${isChamp ? "#facc15" : col}" fill-opacity="0.88" stroke="#070b14" stroke-width="1.5" style="cursor:pointer">
        <title>${ind.candidate_id} • fit=${ind.scalar_fitness.toFixed(4)} • ${ox}=${(ind.objectives[ox]??0).toFixed(3)}, ${oy}=${(ind.objectives[oy]??0).toFixed(3)}</title>
      </circle>`;
    });
    svg += `</svg>`;
    const holder = document.getElementById("paretoChart");
    holder.innerHTML = svg;
    holder.querySelectorAll("circle[data-pidx]").forEach((c) => {
      c.onclick = () => {
        const ind = dom.pareto_front[Number(c.dataset.pidx)];
        inspectCandidate(ind, "Pareto Front Solution");
      };
    });
  }

  function renderQDChart() {
    const dom = DATA.domains[activeDomain];
    const hist = dom.history;
    const W = 580, H = 240, pad = { l: 44, r: 44, t: 16, b: 34 };
    const iw = W - pad.l - pad.r, ih = H - pad.t - pad.b;
    const gens = hist.length - 1;
    const maxCov = dom.map_elites.stats.total_cells;
    const maxQd = Math.max(1, ...hist.map((h) => h.qd_score)) * 1.1;

    const sx = (g) => pad.l + (g / Math.max(1, gens)) * iw;
    const syCov = (c) => pad.t + ih - (c / maxCov) * ih;
    const syQd = (q) => pad.t + ih - (q / maxQd) * ih;

    let svg = `<svg class="chart" viewBox="0 0 ${W} ${H}">`;
    for (let i = 0; i <= 4; i++) {
      const y = pad.t + (i / 4) * ih;
      svg += `<line x1="${pad.l}" y1="${y}" x2="${W - pad.r}" y2="${y}" stroke="#1c2a44"/>`;
      const cVal = Math.round(((4 - i) / 4) * maxCov);
      const qVal = (((4 - i) / 4) * maxQd).toFixed(1);
      svg += `<text x="${pad.l - 6}" y="${y + 4}" text-anchor="end" fill="#22d3ee" font-size="10" font-family="monospace">${cVal}</text>`;
      svg += `<text x="${W - pad.r + 6}" y="${y + 4}" text-anchor="start" fill="#f59e0b" font-size="10" font-family="monospace">${qVal}</text>`;
    }
    const ptsCov = hist.map((h) => `${sx(h.generation).toFixed(1)},${syCov(h.map_coverage_count).toFixed(1)}`).join(" ");
    const ptsQd = hist.map((h) => `${sx(h.generation).toFixed(1)},${syQd(h.qd_score).toFixed(1)}`).join(" ");
    svg += `<polyline fill="none" stroke="#22d3ee" stroke-width="2.5" points="${ptsCov}"/>`;
    svg += `<polyline fill="none" stroke="#f59e0b" stroke-width="2.5" stroke-dasharray="5 3" points="${ptsQd}"/>`;
    for (let g = 0; g <= gens; g += Math.max(1, Math.round(gens / 6))) {
      svg += `<text x="${sx(g)}" y="${H - 12}" text-anchor="middle" fill="#7c93b8" font-size="10" font-family="monospace">G${g}</text>`;
    }
    svg += `</svg><div class="legend"><span class="legend-item"><span class="dot" style="background:#22d3ee"></span>Occupied MAP-Elites Cells (0–${maxCov})</span><span class="legend-item"><span class="dot" style="background:#f59e0b"></span>Cumulative QD Score</span></div>`;
    document.getElementById("qdChart").innerHTML = svg;
  }

  function renderRoadmap() {
    const totalCU = 3341;
    const wave1CU = ROADMAP.gpu_tracks.reduce((a, t) => a + t.cu, 0);
    const reserveCU = totalCU - wave1CU;

    document.getElementById("gpuCuBar").innerHTML =
      ROADMAP.gpu_tracks
        .map(
          (t) =>
            `<div class="cu-seg" style="width:${((t.cu / totalCU) * 100).toFixed(2)}%;background:${t.color}" title="${t.track}: ${t.cu} CU (${t.hours} hrs on ${t.gpu})"></div>`
        )
        .join("") +
      `<div class="cu-seg" style="width:${((reserveCU / totalCU) * 100).toFixed(2)}%;background:#1e293b" title="Wave-2 Scale Reserve: ${reserveCU} CU"></div>`;

    document.getElementById("gpuCuLegend").innerHTML =
      ROADMAP.gpu_tracks
        .map(
          (t) =>
            `<span class="legend-item"><span class="dot" style="background:${t.color}"></span>${t.track} (<b>${t.cu} CU</b>)</span>`
        )
        .join("") +
      `<span class="legend-item"><span class="dot" style="background:#334155"></span>Wave-2 Scale Reserve (<b>${reserveCU.toLocaleString()} CU • 85.6%</b>)</span>`;

    document.getElementById("gpuTrackTable").innerHTML = `
      <thead><tr><th>GPU Training Track</th><th>Tier</th><th class="num">Hours</th><th class="num">CU Budget</th><th class="num">% of 3,341</th></tr></thead>
      <tbody>
        ${ROADMAP.gpu_tracks
          .map(
            (t) => `<tr>
            <td><span class="dot" style="background:${t.color}"></span><b>${t.track}</b></td>
            <td style="font-family:var(--mono)">${t.gpu}</td>
            <td class="num">${t.hours} h</td>
            <td class="num"><b>${t.cu} CU</b></td>
            <td class="num">${((t.cu / totalCU) * 100).toFixed(1)}%</td>
          </tr>`
          )
          .join("")}
        <tr>
          <td><span class="dot" style="background:#334155"></span><b>Wave-2 Scale Reserve (High-ROI Winners Only)</b></td>
          <td style="font-family:var(--mono)">T4 / L4 / A100</td>
          <td class="num">—</td>
          <td class="num"><b>${reserveCU.toLocaleString()} CU</b></td>
          <td class="num">${((reserveCU / totalCU) * 100).toFixed(1)}%</td>
        </tr>
      </tbody>`;

    const filtered = ROADMAP.forks.filter((f) => {
      const isGpl = f.license.includes("GPL");
      if (activeForkFilter === "gpl") return isGpl;
      if (activeForkFilter === "permissive") return !isGpl;
      return true;
    });

    document.getElementById("forkGrid").innerHTML = filtered
      .map((f) => {
        const isGpl = f.license.includes("GPL");
        return `<div class="fork-card">
          <div class="fork-head">
            <div>
              <div class="fork-title">#${f.id} ${f.name}</div>
              <div class="fork-repo">${f.repo}</div>
            </div>
            <span class="lic-badge ${isGpl ? "lic-gpl" : "lic-perm"}">${f.license}</span>
          </div>
          <div class="metrics-chips" style="margin:2px 0;">
            <span class="chip">${f.isolation}</span>
            ${f.targets.map((t) => `<span class="chip">${t}</span>`).join("")}
          </div>
          <p class="fork-patch">${f.patch}</p>
          <div class="fork-kpi">Gate: ${f.kpi}</div>
        </div>`;
      })
      .join("");
  }

  function renderExplorer() {
    renderDomainPills();
    renderMapGrid();
    renderParetoChart();
    renderQDChart();
  }

  function renderAll() {
    renderKPIs();
    renderConvergenceChart();
    renderShaderChart();
    renderSummaryTable();
    renderExplorer();
    renderRoadmap();
  }

  // Event bindings
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.onclick = () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".view-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
    };
  });

  document.getElementById("paretoXSelect").onchange = renderParetoChart;
  document.getElementById("paretoYSelect").onchange = renderParetoChart;

  document.getElementById("copyGenomeBtn").onclick = async () => {
    if (!selectedItem) return;
    const text = JSON.stringify(selectedItem.genome, null, 2);
    try {
      await navigator.clipboard.writeText(text);
      showToast(`Copied ${selectedItem.candidate_id} genome JSON!`);
    } catch {
      const ta = document.createElement("textarea");
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
      showToast(`Copied ${selectedItem.candidate_id} genome JSON!`);
    }
  };

  document.getElementById("downloadGenomeBtn").onclick = () => {
    if (!selectedItem) return;
    const blob = new Blob([JSON.stringify(selectedItem, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${activeDomain}_${selectedItem.candidate_id}_genome.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  document.getElementById("selectChampionBtn").onclick = () => {
    const dom = DATA.domains[activeDomain];
    const bc = dom.map_elites.stats.best_elite_cell;
    const elite = dom.map_elites.elites.find((e) => bc && e.cell_x === bc[0] && e.cell_y === bc[1]);
    inspectCandidate(elite || dom.champion, "Champion ★");
  };

  document.getElementById("downloadFullJsonBtn").onclick = () => {
    const blob = new Blob([JSON.stringify(DATA, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "swarm_benchmark_results.json";
    a.click();
    URL.revokeObjectURL(url);
  };

  document.getElementById("jsonFileInput").onchange = (ev) => {
    const file = ev.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        DATA = JSON.parse(String(reader.result));
        selectedItem = null;
        renderAll();
        showToast(`Loaded ${file.name}!`);
      } catch (err) {
        showToast(`Invalid JSON: ${err.message}`);
      }
    };
    reader.readAsText(file);
  };

  document.getElementById("forkFilterBar").querySelectorAll(".pill").forEach((btn) => {
    btn.onclick = () => {
      activeForkFilter = btn.dataset.filter;
      document.querySelectorAll("#forkFilterBar .pill").forEach((b) => {
        b.classList.remove("active");
        b.style.background = "";
        b.style.color = "";
      });
      btn.classList.add("active");
      btn.style.background = "var(--cyan)";
      btn.style.color = "#05101a";
      renderRoadmap();
    };
  });

  renderAll();
})();
</script>
</body>
</html>
"""


def build_open_html(
    benchmark_path: Path | None = None,
    output_path: Path | None = None,
) -> Path:
    src = benchmark_path or (REPO_ROOT / "benchmarks" / "swarm_benchmark_results.json")
    dst = output_path or (REPO_ROOT / "Open.html")
    if not src.exists():
        raise FileNotFoundError(
            f"Benchmark JSON not found at {src}. Run benchmarks/run_benchmarks.py first."
        )
    bench_obj = json.loads(src.read_text(encoding="utf-8"))
    bench_compact = json.dumps(bench_obj, separators=(",", ":"), ensure_ascii=False).replace(
        "</script>", "<\\/script>"
    )
    roadmap_compact = json.dumps(
        {"forks": FORKS_ROADMAP_DATA, "gpu_tracks": GPU_BUDGET_TRACKS},
        separators=(",", ":"),
        ensure_ascii=False,
    ).replace("</script>", "<\\/script>")

    html = HTML_TEMPLATE.replace("__SWARM_BENCHMARK_JSON__", bench_compact).replace(
        "__ROADMAP_JSON__", roadmap_compact
    )
    dst.write_text(html, encoding="utf-8")
    return dst


if __name__ == "__main__":
    out = build_open_html()
    print(f"Built {out.name} ({out.stat().st_size:,} bytes)")
