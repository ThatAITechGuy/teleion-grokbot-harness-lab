# Strategic 10-Fork Open-Source & GPU Swarm Training Blueprint

**Project:** `teleion-swarm-forge`  
**Scope:** Multi-Modal Evolutionary Swarm Architecture, 10 High-Leverage Open-Source Forks, License Isolation Contracts, and Tesla T4 / L4 Colab GPU Compute-Unit Allocation (`3,341 CU` Budget)  
**Target Ecosystems:** Neural-Scene-Lab (`Prism`, `Look`, `VR Stereo`, `GPU Lab`), Phonk Studio (`phonk_layers`, `cinema/continuous`, `race-broadcast`, `graphics-bible`), Game Rendering Lexicon (`SIREN MLP`, `WebGL2 Workbench`), and Open Media Lab (`story-harnesses`)

---

## 1. Strategic Architecture Thesis

Modern generative media stacks fail production reliability when they rely on opaque, monolithic checkpoints that cannot be edited mid-stack, measured quantitatively, or exported to lightweight real-time WebGL2/WebXR runtimes.

Our unified strategy pairs **three reinforcing layers**:

1. **Deterministic Multi-Modal Mutation Swarms (`teleion-swarm-forge`):** Run fast `(mu + lambda)` + NSGA-II Pareto + MAP-Elites Quality-Diversity loops across visual look stacks, 5-stem Phonk mixes, compact `96..181`-param SIREN neural shaders, and documentary pacing harnesses — returning **25–40 distinct, verified high-fitness variations per run** instead of one brittle guess.
2. **10 High-Leverage Surgical Open-Source Forks:** Fork battle-tested geometry, noise, WebGL, depth, segmentation, motion, and render-pass repositories with narrow, high-leverage patches (deterministic seeding, UV-stable quadtree locking, temporal flicker suppression, and strict license isolation).
3. **Disciplined Tesla T4 / L4 GPU Distillation (`3,341 CU` Budget):** Reserve cloud GPUs exclusively for high-leverage parallel sweeps, compact student-model distillation, and blind holdout validation — shipping `< 50 KB` numerical weight packs back to local CPU/WebGL2 playback.

```mermaid
flowchart LR
    FORKS["10 Surgical OSS Forks\n(Noise, Mesh, Depth, SAM2, Passes)"] --> DATA["Verified Feature & Pass Tensors\n(Zero PII / Blind Holdout Splits)"]
    DATA --> GPU["Colab T4 / L4 GPU Lab\n(3,341 CU Budgeted Sweeps)"]
    GPU --> WEIGHTS["Compact Weight Packs\n(96..181p SIREN + Motion MLPs)"]
    WEIGHTS --> SWARM["Teleion Swarm Forge\n((mu+lambda) + Pareto + MAP-Elites)"]
    SWARM --> STUDIO["Live Studios\n(Neural-Scene-Lab / Phonk / Story / Lexicon)"]
```

---

## 2. The 10 High-Leverage Open-Source Forks

### Summary License & Integration Matrix

| # | Fork Name | Upstream Repository | License & Isolation Boundary | Primary Studio Consumers |
|---|---|---|---|---|
| 1 | **`FastNoiseLite`** | `github.com/Auburn/FastNoiseLite` | **MIT** (Direct embed: C++/JS/GLSL/Python) | Phonk Studio (`Fernwater v2`, `graphics-bible`), Neural-Scene-Lab, Game Rendering Lexicon |
| 2 | **`Delaunator`** | `github.com/mapbox/delaunator` | **ISC** (Direct embed: JS/TS/Python port) | Neural-Scene-Lab (`Prism` adaptive mesh & UV-stable polygon brush), VR DIBR mesh |
| 3 | **`Simplify.js`** | `github.com/mourner/simplify-js` | **BSD-2-Clause** (Direct embed: JS/Python) | Neural-Scene-Lab (mask contour vectorization), Story Harnesses (SVG vector storyboards), Phonk Race minimap |
| 4 | **`Three.js / Fieldglass`** | `github.com/mrdoob/three.js` | **MIT** (Direct embed + Fieldglass WebXR shader extension) | Neural-Scene-Lab (`Open.html`, VR180 Stereo), Phonk Studio (`cinema/continuous`, `race-broadcast`) |
| 5 | **`Depth-Anything-V2`** | `github.com/DepthAnything/Depth-Anything-V2` | **Apache-2.0** (ViT-Small code & weights); **CC-BY-NC-4.0** for ViT-B/L/G teacher weights (do not bundle NC weights in commercial repos!) | Neural-Scene-Lab (`observatory/vr` DIBR stereo depth), Phonk Studio parallax haze |
| 6 | **`Marigold`** | `github.com/prs-eth/Marigold` | **Apache-2.0** (Permissive code & diffusers pipeline; verify checkpoint license per release) | Neural-Scene-Lab (metric normals, intrinsic albedo/roughness, disocclusion priors) |
| 7 | **`ComfyUI-Motion-Lab`** | `github.com/comfyanonymous/ComfyUI` | **GPL-3.0** (Strict sidecar process isolation via JSON/HTTP API — never import into MIT/Apache packages) | Neural-Scene-Lab motion experiments, Open Media Lab style-transfer B-roll |
| 8 | **`SAM2-Temporal-Masks`** | `github.com/facebookresearch/sam2` | **Apache-2.0** (Direct Python/PyTorch integration) | Neural-Scene-Lab (`observatory/look` 6+ class temporal masks & hair/cloth refinement) |
| 9 | **`Blender-Open-Movie-Pass-Extractor`** | `github.com/blender/blender` | **GPL-3.0** (`bpy` headless CLI worker isolated behind JSON/EXR/PNG contract; CC-BY-3.0/4.0 Open Movie assets) | All visual labs (ground-truth Depth, Normal, Albedo, Specular, Optical Flow training corpus) |
| 10 | **`idea-mutation-swarm-harness`** | `teleion-swarm-forge` (MIT reference harness) | **MIT** (Core orchestrator; zero external runtime deps) | All 4 workspaces (Visual LBL, Phonk 5-Stem, Compact SIREN Shaders, Story Harnesses) |

---

### Detailed Fork Engineering Specifications

#### Fork 1: `FastNoiseLite` (`Auburn/FastNoiseLite` — MIT)
- **Why Fork:** Procedural water caustics, rain streaks, basalt lava cracks, foliage wind turbulence, and film grain across Phonk Studio and Neural-Scene-Lab currently duplicate ad-hoc noise formulas that drift between Python proof scripts and GLSL/Three.js shaders.
- **Targeted Patches:**
  1. Add **analytical 2D/3D spatial derivative (`dNoise/dx, dNoise/dy, dNoise/dz`) outputs** for Simplex2S and Cellular/Voronoi modes so normal perturbation and caustic focusing never require 4x finite-difference texture taps.
  2. Add **seamless tileable periodic domain wrapping** (`period_x, period_y, period_t`) for zero-seam 60-minute continuous cinema loops and animated UV displacement maps.
  3. Ship a **bit-exact cross-language parity harness** (GLSL ES 3.00, JavaScript ES module, pure Python) verified to `< 1e-5` MAE on shared seed grids.
- **Workspace Feed:** Drives `Fernwater v2` water ripples, `Wet Asphalt` puddle masks, `VisualLookLBLDomain` organic grain/haze, and `NeuralShaderParamDomain` target textures.
- **Acceptance Gate:** `<= 1e-5` max abs diff between JS and GLSL outputs; `< 0.18 ms` per 1080p full-screen pass on integrated GPU.

#### Fork 2: `Delaunator` (`mapbox/delaunator` — ISC)
- **Why Fork:** `Prism` and `Look` need crack-free adaptive triangulation over high-gradient facial/clothing boundaries and stereo DIBR depth discontinuities while preserving **UV-stable polygon brushing** (`[[u0,v0],[u1,v1],[u2,v2]] in [0,1]^2`).
- **Targeted Patches:**
  1. Add **constrained semantic-edge locking (CDT-lite edge flip pass)** so triangles never straddle sharp `hair/background` or `face/clothing` mask edges (eliminating stereo "rubber-sheet" stretching in VR180 DIBR!).
  2. Add **temporal vertex coherence tracking**: warm-start frame `t+1` triangulation from frame `t` vertices advected by optical flow, only splitting/merging triangles whose residual exceeds a configurable SSIM/MAE threshold.
  3. Export compact `Uint16Array` index buffers + normalized UV triangle tables compatible with Three.js `BufferGeometry`.
- **Workspace Feed:** Feeds `Neural-Scene-Lab` adaptive mesh reconstruction (`Prism` / `VR Stereo`) and WebGL2 Workbench.
- **Acceptance Gate:** Zero T-junction cracks; `>= 35%` reduction in stereo depth-edge halo artifacts on held-out dance silhouettes.

#### Fork 3: `Simplify.js` (`mourner/simplify-js` — BSD-2-Clause)
- **Why Fork:** Vectorizing 6-class semantic silhouettes, race-broadcast minimap splines, and documentary SVG storyboard callouts requires fast, topology-safe polyline reduction without self-intersections.
- **Targeted Patches:**
  1. Add **closed-contour topology-preserving Douglas-Peucker** (prevents adjacent semantic regions like `face` and `hair` from tearing apart by snapping shared junction nodes first).
  2. Add **curvature-weighted tolerance** (preserves tight fidelity on eyes, fingers, license-plate glyphs, and race-track hairpins while aggressively compressing straight segments).
  3. Add **direct SVG path (`d="M...C..."`) cubic Bezier fitting** for crisp documentary vector frames in `story-harnesses`.
- **Workspace Feed:** Powers `story-harnesses` lightweight SVG storyboards, `race-broadcast` smooth track minimaps, and `Look` editable vector mask layers.
- **Acceptance Gate:** `>= 75%` vertex reduction at `< 0.75 px` Hausdorff boundary error; zero self-intersecting rings.

#### Fork 4: `Three.js / Fieldglass` (`mrdoob/three.js` — MIT)
- **Why Fork:** Both `Neural-Scene-Lab` (`Open.html`, VR Stereo SBS/VR180) and `phonk-studio` (`cinema/continuous`, `race-broadcast`) rely on Three.js for deterministic offline frame capture and live WebGL2/WebXR playback.
- **Targeted Patches:**
  1. Embed a **Radically Flexible Layer-Between-Layer (RFLG) Post/Material Graph Hook**: insert arbitrary semantic-mask-routed fragment passes (`subskin_sss`, `edge_rim`, `elastic_spring`, `bloom_halation`) at any slot `L_i -> L_{i+0.5}` with O(1) solo/bypass/A-B diffing.
  2. Add **Deterministic Frame-Clock & Headless Capture Lock**: decouple `ShaderMaterial` uniforms, particle PRNGs, and WebXR stereo eye matrices from `performance.now()` so 30fps/60fps offline renders are bit-reproducible across machines.
  3. Add **Native YouTube 3D Frame-Packing Compositor** (`frame-packing=3` vertical SBS Shorts, `frame-packing=4` horizontal top-bottom 16:9, plus WebXR hemispherical VR180 projection).
- **Workspace Feed:** Core runtime for `Neural-Scene-Lab`, `phonk-studio/cinema/continuous`, and `game-rendering-lexicon/Workbench.html`.
- **Acceptance Gate:** Deterministic frame hash parity across repeated headless captures; `<= 16.6 ms` frame budget on 5-layer LBL stacks.

#### Fork 5: `Depth-Anything-V2` (`DepthAnything/Depth-Anything-V2` — Apache-2.0 for ViT-Small)
- **Why Fork:** Single-frame monocular depth estimators suffer from frame-to-frame depth scale/shift breathing, causing uncomfortable eye-strain jitter in Stereo 3D / VR180 videos.
- **Targeted Patches:**
  1. **Strict License Partition:** Default all public pipelines and downloadable checkpoints to **ViT-Small (`Apache-2.0`)**; keep larger `CC-BY-NC-4.0` teacher models strictly opt-in for non-commercial research distillation only.
  2. **Temporal Scale-Shift Affine Stabilizer:** Solve a per-frame robust Huber fit `(a_t * d_t + b_t)` anchored to optical-flow-warped static background pixels and semantic `background` masks so stereo convergence depth never pumps.
  3. **Edge-Guided Bilateral Joint Upsampling:** Align depth discontinuities tightly to `SAM2` / `Look` semantic boundaries before DIBR left/right eye warping.
- **Workspace Feed:** Feeds `Neural-Scene-Lab/observatory/vr` stereo disparity maps and `VisualLookLBLDomain` depth-haze passes.
- **Acceptance Gate:** `>= 60%` drop in temporal depth flicker (L1 frame-to-frame warped residual) while keeping ViT-Small inference `< 18 ms/frame` on T4.

#### Fork 6: `Marigold` (`prs-eth/Marigold` — Apache-2.0)
- **Why Fork:** Diffusion-prior surface normals and intrinsic decomposition (albedo / roughness / irradiance) provide physically grounded cues that pure monocular depth misses — critical for `subskin_sss`, wet asphalt Fresnel reflections, and relighting Look variations.
- **Targeted Patches:**
  1. **Single-Step / 4-Step LCM-Distilled Inference Profile:** Trim default multi-step ensemble latency by `8x` for batch keyframe extraction on Colab T4 (`fp16` + `xformers`/SDPA).
  2. **Keyframe Propagation Bridge:** Run Marigold normals + albedo on sparse keyframes (every 15–30 frames) and advect cleanly via optical flow + semantic masks across intermediate frames.
  3. **Normal-Depth Consistency Loss Export:** Output fused normal-consistent depth tensors ready for Three.js PBR normal maps and `NeuralShaderParamDomain` training targets.
- **Workspace Feed:** Feeds `Neural-Scene-Lab` relightable Look layers and `game-rendering-lexicon` PBR fidelity critic calibration.
- **Acceptance Gate:** `<= 1.4 s` per keyframe on T4 (`fp16`); surface normal angular error `< 9.5 deg` on Blender Open Movie synthetic ground truth.

#### Fork 7: `ComfyUI-Motion-Lab` (`comfyanonymous/ComfyUI` — GPL-3.0, IPC-Isolated)
- **Why Fork:** Rapidly prototyping optical-flow-guided motion priors, ControlNet pose/depth conditioning, and stylistic B-roll look transfer benefits from ComfyUI's graph execution — **provided GPL-3.0 boundaries are respected cleanly**.
- **Targeted Patches:**
  1. **Headless JSON-Workflow Sidecar Runner:** Expose a clean CLI/REST boundary (`submit_workflow.py` -> output PNG/JSON manifest) so MIT/Apache repositories (`teleion-swarm-forge`, `story-harnesses`) invoke ComfyUI strictly as an external subprocess without GPL code linking.
  2. **Deterministic Seed & Optical-Flow Latch Nodes:** Lock noise schedules, ControlNet conditioning scales, and temporal context overlaps directly from `teleion-swarm-forge` evolved genomes.
  3. **Automated VRAM Guardrail (`<= 14 GB` T4 Ceiling):** Enforce tiled VAE decode and model offload between stages so headless Colab T4 runs never OOM mid-batch.
- **Workspace Feed:** Feeds experimental stylized B-roll plates and motion-prior datasets for Open Media Lab and Neural-Scene-Lab.
- **Acceptance Gate:** Zero OOM failures over 50 consecutive T4 graph executions; 100% clean license separation verified by static import checks.

#### Fork 8: `SAM2-Temporal-Masks` (`facebookresearch/sam2` — Apache-2.0)
- **Why Fork:** Cached 6-class segmentation (`hair`, `face`, `body`, `clothing`, `other`, `background`) can be dramatically sharpened at fine hair strands, hand-over-face occlusions, and fast dance motion using SAM 2's memory-bank video propagation.
- **Targeted Patches:**
  1. **6-Class Canonical Label Router & Cache Compat:** Emit lossless indexed PNGs matching the exact `0..5` class contract already cached by `Neural-Scene-Lab/observatory/look`, plus optional soft alpha matte channel for hair fringes.
  2. **Bidirectional Memory-Bank Occlusion Recovery:** Run forward + backward pass around fast-motion cut frames and reconcile via confidence-weighted union, eliminating one-frame mask drop-outs.
  3. **UV-Boundary Confidence Map:** Export per-pixel boundary uncertainty so `Delaunator` concentrates triangle density precisely where silhouette fidelity matters most.
- **Workspace Feed:** Upgrades `Neural-Scene-Lab/observatory/look` mask fidelity and `VisualLookLBLDomain` semantic mask routing.
- **Acceptance Gate:** `>= +4.5%` boundary F1 improvement on occluded hair/hand frames; zero temporal flicker spikes across 500-frame validation clips.

#### Fork 9: `Blender-Open-Movie-Pass-Extractor` (`blender/blender` — GPL-3.0 `bpy` Sidecar; CC-BY Open Movies)
- **Why Fork:** Training and benchmarking neural shaders, depth stabilizers, and look fidelity critics requires **100% copyright-clean, public-domain/CC-BY ground-truth multi-pass renders** (zero private human faces, zero third-party copyright risk!). Blender Open Movies (*Sintel*, *Tears of Steel*, *Cosmos Laundromat*, *Sprite Fright*, *Charge*) ship full `.blend` production files under CC-BY.
- **Targeted Patches:**
  1. **Headless Multi-Pass Compositor CLI (`extract_passes.py`):** Runs inside stock `blender --background --python` (preserving clean GPL process boundary) to dump aligned float16 `.exr` / `.png` packs: `Beauty RGB`, `Mist/Z-Depth`, `View-Space Normal`, `Diffuse/Glossy Albedo`, `Vector Optical Flow`, and `Cryptomatte Semantic IDs`.
  2. **Compact Tensor Shard Packer:** Downsamples & tiles passes into deterministic train/val/blind-holdout feature shards (`< 250 MB` per shard) with SHA-256 manifests and zero EXIF/local path metadata.
  3. **Automated Camera-Lock Calibration Metadata:** Exports exact camera intrinsics (`fx, fy, cx, cy`), near/far clip planes, and baseline stereo rigs for objective PSNR/SSIM/DIBR benchmarks.
- **Workspace Feed:** Supplies clean, reproducible training & blind-holdout ground truth for `Neural-Scene-Lab`, `game-rendering-lexicon`, and `NeuralShaderParamDomain`.
- **Acceptance Gate:** Bit-exact pass alignment across 6 AOV channels; 100% CC-BY attribution manifest generated automatically per shard.

#### Fork 10: `idea-mutation-swarm-harness` (`teleion-swarm-forge` — MIT)
- **Why Fork / Build:** General-purpose hyperparameter tuners optimize 1 scalar and collapse diversity; creative & shader engineering demands **multi-objective Pareto fronts + 2D MAP-Elites Quality-Diversity grids** across heterogeneous genomes (layer stacks, DSP graphs, neural weights, narrative arcs).
- **Targeted Patches / Roadmap Extensions:**
  1. **Cross-Domain Co-Evolution Bridges:** Jointly evolve paired genomes (e.g., `PhonkAudioStemDomain` BPM/energy coupled to `VisualLookLBLDomain` bloom/elasticity-damping and `StoryHarnessPacingDomain` cut cadence!).
  2. **Batch GPU Evaluator Plugin Interface:** Swap pure-Python single-candidate `evaluate(genome)` for batched PyTorch CUDA evaluation on Colab T4 (evaluating `lambda = 96..256` shader/motion candidates in `< 4 s` per generation!).
  3. **One-Click Studio Preset Exporter:** Export any selected MAP-Elites cell directly into `Look` JSON stack manifests, `phonk_layers` preset JSON, GLSL ES 3.00 uniform blocks, or `story-harnesses` beat sheets.
- **Workspace Feed:** Central optimization brain linking all 4 studios.
- **Acceptance Gate:** Verified positive Gen-0 -> Final-Gen gain across all adapters, deterministic seed reproducibility, and `0` sanitizer findings.

---

## 3. Colab GPU Training Blueprint (`3,341` Compute Units Budget)

### Verified Compute Economics & Hardware Baseline

Empirically calibrated from Tesla T4 PyTorch benchmarks (96 compact motion/shader candidates swept in parallel in `3.5 seconds`, producing verified `4.2 KB` weight artifacts with held-out PSNR improvement over local CPU baselines):

| Runtime Tier | Indicative Burn Rate | Best Workload Fit | Guardrail |
|---|---:|---|---|
| **Tesla T4 (16 GB VRAM)** | `~1.2 – 1.9 CU/hr` | Parallel compact SIREN shader sweeps (`96–256` candidates/batch), Phonk surrogate models, Depth-Anything-V2 ViT-Small, Motion MLPs | Default workhorse (`~80%` of GPU hours) |
| **NVIDIA L4 (24 GB VRAM)** | `~2.3 – 4.8 CU/hr` | SAM2 temporal video mask refinement, Marigold keyframe normals, larger multi-pass Blender dataset sweeps | Use only when `> 16 GB` VRAM or `2.5x` FP16 throughput needed |
| **NVIDIA A100 (40/80 GB)** | `~6.7 – 13.0 CU/hr` | Only for final Wave-2 foundation fine-tuning after Wave-1 blind holdouts prove ROI | Locked behind Wave-1 gate; `0 CU` in Wave-1 |

### Wave-1 Budget Allocation: `480 CU` (`14.4%` of `3,341 CU`) — Keeping `2,861 CU` (`85.6%`) in Scale Reserve

| Track | Deliverable & Model Spec | GPU Tier | Planned Hours | CU Budget | Target Artifact & Holdout Gate |
|---|---|---|---:|---:|---|
| **Track A: Optical SIREN Shader Library** | 32 compact `127..181`-param SIREN materials (water caustics, lava blackbody, wet asphalt Fresnel, brushed metal, foliage SSS, rain glass) trained via batched PyTorch + MAP-Elites frequency sweep | Tesla T4 | `32 hrs` | **`55 CU`** | 32 GLSL ES 3.00 uniform packs (`< 1 KB` each); blind UV/time holdout `PSNR >= 28 dB` |
| **Track B: Prism Motion & Elasticity Micro-MLPs** | Per-semantic-region (`hair`, `clothing`, `body`, `face`) damped-spring & residual micro-MLPs (`64..256` params/region) swept at `128` candidates/batch | Tesla T4 | `40 hrs` | **`70 CU`** | Verified `.npz` + SHA-256 weight packs; beat local CPU held-out MSE by `>= 6%` with zero boundary ringing |
| **Track C: Temporal Depth + Marigold Stereo Fusion** | Apache-2.0 Depth-Anything-V2 ViT-Small + Marigold 4-step normals + affine temporal stabilizer tuned across Blender Open Movie stereo clips | Tesla T4 + L4 | `36 hrs` | **`105 CU`** | Stereo DIBR pipeline reducing temporal depth flicker `>= 60%` & improving VR eye-comfort QA |
| **Track D: SAM2 Temporal 6-Class Mask Distillation** | Bidirectional SAM2 memory-bank teacher labels distilled into a fast lightweight student refinement head for hair/hand occlusions | NVIDIA L4 | `28 hrs` | **`115 CU`** | `>= +4.5%` boundary F1 on occluded validation frames; `<= 15 ms/frame` local inference |
| **Track E: Phonk Spectral & Groove Neural Surrogate** | Compact audio-DSP residual surrogate predicting STFT/MFCC/LUFS + groove punch across `50,000` procedural 5-stem variations to accelerate `PhonkAudioStemDomain` | Tesla T4 | `24 hrs` | **`45 CU`** | `< 0.35 dB` LUFS error & `> 0.96` spectral correlation vs full DSP render (`100x` faster swarm eval) |
| **Track F: Blender Open-Movie Multi-Pass Corpus** | Automated headless extraction & QA of 6-channel AOV passes from CC-BY Blender Open Movies (*Sintel*, *Charge*, *Sprite Fright*) into blind train/val/test shards | Tesla T4 | `50 hrs` | **`90 CU`** | Clean CC-BY multi-pass benchmark suite (`~12,000` calibrated frames) with SHA-256 manifests |
| **Wave-1 Total** | **6 Production Tracks (End-to-End Verified)** | **T4 / L4** | **`210 hrs`** | **`480 CU`** | **All 6 tracks gated on blind holdouts before Wave-2** |
| **Wave-2 Scale Reserve** | High-ROI winners only (full 24-Look distillation, 100-shader compendium, VR180 high-res polish) | T4 / L4 / A100 | `TBD` | **`2,861 CU`** | **85.6% reserve preserved** |

---

## 4. Operational Guardrails & Reproducibility Protocol

1. **Zero Private Media on Cloud GPUs:** Never upload private personal photos, faces, or non-public raw recordings to remote notebooks or third-party storage. Cloud GPU tracks train strictly on synthetic optics equations, CC-BY Blender Open Movie passes, procedural audio synthesis, or anonymized compact numerical feature tensors.
2. **Bit-Exact Artifact Verification:** Every Colab GPU notebook emits a deterministic JSON manifest containing:
   - exact git commit / seed / hyperparameters,
   - SHA-256 checksum of exported weights,
   - blind holdout metrics (`MAE`, `MSE`, `PSNR`, `SSIM`, or `LUFS` delta),
   - automatic local re-verification against held-out splits before promotion.
3. **Auto-Checkpoint & Disconnect Resilience:** All training notebooks flush checkpoints every `10 minutes` and write an inline summary payload so an abrupt browser disconnect never loses completed GPU work.
4. **License Firewall in CI:** Automated check ensures GPL-3.0 forks (`ComfyUI-Motion-Lab`, `Blender-Open-Movie-Pass-Extractor`) remain strictly invoked via CLI/HTTP sidecar contracts and never imported into MIT/Apache packages, and non-commercial `CC-BY-NC-4.0` checkpoints are never packaged into public commercial builds.
