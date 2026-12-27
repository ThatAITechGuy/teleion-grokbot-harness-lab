"""Four Real Multi-Modal Domain Adapters for Teleion Swarm Forge.

1. VisualLookLBLDomain     — 24-Look & Layer-Between-Layer stack optimization
2. PhonkAudioStemDomain    — 5-stem Phonk audio mix/DSP & groove optimization
3. NeuralShaderParamDomain — 96..181-param optical shader SIREN proxy optimization
                             against analytical Fresnel / Planck / Gerstner optics
4. StoryHarnessPacingDomain — Documentary/episode pacing, tension & WPM optimization
"""

from __future__ import annotations

import copy
import math
import random
from typing import Any

from .map_elites import DescriptorAxis
from .swarm_engine import DomainAdapter, EvaluationResult


def _clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _gauss(x: float, mu: float, sigma: float) -> float:
    z = (x - mu) / max(1e-9, sigma)
    return math.exp(-0.5 * z * z)


def _shannon_entropy_norm(items: list[str]) -> float:
    if len(items) <= 1:
        return 0.0
    counts: dict[str, int] = {}
    for item in items:
        counts[item] = counts.get(item, 0) + 1
    n = len(items)
    ent = -sum((c / n) * math.log2(c / n) for c in counts.values())
    max_ent = math.log2(n)
    return ent / max(1e-9, max_ent)


# =============================================================================
# 1. VisualLookLBLDomain — 24-Look & Layer-Between-Layer Stack Optimization
# =============================================================================

LBL_LAYER_KINDS: tuple[str, ...] = (
    "base_quadtree",
    "semantic_grade",
    "subskin_sss",
    "edge_rim",
    "elastic_spring",
    "bloom_halation",
    "depth_haze",
    "film_grain",
)

LBL_BLEND_MODES: tuple[str, ...] = (
    "residual_add",
    "screen",
    "soft_light",
    "multiply",
    "overlay",
    "normal_combine",
)

LBL_SEMANTIC_CLASSES: tuple[str, ...] = (
    "hair",
    "face",
    "body",
    "clothing",
    "other",
    "background",
)

LBL_LAYER_COST_MS: dict[str, float] = {
    "base_quadtree": 1.15,
    "semantic_grade": 0.95,
    "subskin_sss": 2.35,
    "edge_rim": 1.05,
    "elastic_spring": 2.10,
    "bloom_halation": 1.85,
    "depth_haze": 1.10,
    "film_grain": 0.65,
}


class VisualLookLBLDomain(DomainAdapter):
    """Mutates 24-Look & Layer-Between-Layer stacks across 6 semantic classes."""

    name = "visual_look_lbl"
    title = "Visual Look & Layer-Between-Layer (LBL) Stack"
    description = (
        "Optimizes insert-anywhere 3..8-layer look stacks, blend modes, 6 semantic "
        "class weights (hair/face/body/clothing/other/background), tone/bloom, "
        "elasticity damping, and stereo parallax for WebGL2/Three.js & VR playback."
    )
    objective_names = (
        "visual_contrast_score",
        "silhouette_safety_score",
        "layer_diversity_score",
        "render_cost_efficiency",
    )
    objective_weights = {
        "visual_contrast_score": 0.30,
        "silhouette_safety_score": 0.30,
        "layer_diversity_score": 0.20,
        "render_cost_efficiency": 0.20,
    }

    def descriptor_axes(self) -> tuple[DescriptorAxis, DescriptorAxis]:
        return (
            DescriptorAxis(
                key="visual_complexity",
                label="Visual Complexity",
                min_value=0.0,
                max_value=1.0,
                bins=8,
                unit="idx",
            ),
            DescriptorAxis(
                key="mood_energy",
                label="Mood / Energy",
                min_value=0.0,
                max_value=1.0,
                bins=8,
                unit="idx",
            ),
        )

    def _random_layer(self, rng: random.Random, idx: int) -> dict[str, Any]:
        kind = "base_quadtree" if idx == 0 else rng.choice(LBL_LAYER_KINDS[1:])
        blend = "normal_combine" if idx == 0 else rng.choice(LBL_BLEND_MODES)
        target = "all" if idx == 0 else rng.choice(("all",) + LBL_SEMANTIC_CLASSES)
        return {
            "kind": kind,
            "blend_mode": blend,
            "opacity": round(rng.uniform(0.18, 0.96), 4),
            "target_mask": target,
        }

    def random_genome(self, rng: random.Random) -> dict[str, Any]:
        layer_count = rng.randint(3, 8)
        layers = [self._random_layer(rng, i) for i in range(8)]
        class_weights = {
            cls: round(rng.uniform(0.15, 1.45), 4) for cls in LBL_SEMANTIC_CLASSES
        }
        return {
            "layer_count": layer_count,
            "layers": layers,
            "class_weights": class_weights,
            "bloom": round(rng.uniform(0.0, 0.95), 4),
            "contrast": round(rng.uniform(0.70, 1.60), 4),
            "saturation": round(rng.uniform(0.45, 1.60), 4),
            "elasticity_damping": round(rng.uniform(0.52, 0.98), 4),
            "stereo_parallax": round(rng.uniform(0.002, 0.058), 5),
        }

    def mutate_genome(
        self, genome: dict[str, Any], rng: random.Random, sigma: float
    ) -> dict[str, Any]:
        g = copy.deepcopy(genome)

        if rng.random() < 0.35 * sigma + 0.12:
            delta = rng.choice((-1, 1))
            g["layer_count"] = int(_clamp(g["layer_count"] + delta, 3, 8))

        # Mutate 1..3 layers
        n_mut_layers = 1 + int(rng.random() < sigma) + int(rng.random() < 0.4 * sigma)
        for _ in range(n_mut_layers):
            idx = rng.randrange(len(g["layers"]))
            layer = g["layers"][idx]
            if idx > 0 and rng.random() < 0.45 * sigma + 0.10:
                layer["kind"] = rng.choice(LBL_LAYER_KINDS[1:])
            if idx > 0 and rng.random() < 0.45 * sigma + 0.10:
                layer["blend_mode"] = rng.choice(LBL_BLEND_MODES)
            if idx > 0 and rng.random() < 0.40 * sigma + 0.08:
                layer["target_mask"] = rng.choice(("all",) + LBL_SEMANTIC_CLASSES)
            if rng.random() < 0.70:
                layer["opacity"] = round(
                    _clamp(layer["opacity"] + rng.gauss(0.0, 0.22 * sigma), 0.08, 1.0), 4
                )

        # Mutate semantic class weights
        for cls in LBL_SEMANTIC_CLASSES:
            if rng.random() < 0.55:
                g["class_weights"][cls] = round(
                    _clamp(
                        g["class_weights"][cls] + rng.gauss(0.0, 0.28 * sigma),
                        0.08,
                        1.50,
                    ),
                    4,
                )

        # Global tone/optics/physics controls
        if rng.random() < 0.65:
            g["bloom"] = round(_clamp(g["bloom"] + rng.gauss(0.0, 0.22 * sigma), 0.0, 1.0), 4)
        if rng.random() < 0.65:
            g["contrast"] = round(
                _clamp(g["contrast"] + rng.gauss(0.0, 0.20 * sigma), 0.65, 1.65), 4
            )
        if rng.random() < 0.65:
            g["saturation"] = round(
                _clamp(g["saturation"] + rng.gauss(0.0, 0.22 * sigma), 0.40, 1.65), 4
            )
        if rng.random() < 0.55:
            g["elasticity_damping"] = round(
                _clamp(g["elasticity_damping"] + rng.gauss(0.0, 0.10 * sigma), 0.50, 0.98), 4
            )
        if rng.random() < 0.55:
            g["stereo_parallax"] = round(
                _clamp(g["stereo_parallax"] + rng.gauss(0.0, 0.012 * sigma), 0.001, 0.060), 5
            )
        return g

    def crossover_genome(
        self,
        parent_a: dict[str, Any],
        parent_b: dict[str, Any],
        rng: random.Random,
    ) -> dict[str, Any]:
        child = copy.deepcopy(parent_a)
        child["layer_count"] = (
            parent_a["layer_count"] if rng.random() < 0.5 else parent_b["layer_count"]
        )
        for i in range(len(child["layers"])):
            if rng.random() < 0.5:
                child["layers"][i] = copy.deepcopy(parent_b["layers"][i])
        for cls in LBL_SEMANTIC_CLASSES:
            alpha = rng.uniform(0.2, 0.8)
            child["class_weights"][cls] = round(
                alpha * parent_a["class_weights"][cls]
                + (1.0 - alpha) * parent_b["class_weights"][cls],
                4,
            )
        for key in ("bloom", "contrast", "saturation", "elasticity_damping", "stereo_parallax"):
            alpha = rng.uniform(0.25, 0.75)
            val = alpha * parent_a[key] + (1.0 - alpha) * parent_b[key]
            child[key] = round(val, 5 if key == "stereo_parallax" else 4)
        return child

    def evaluate(self, genome: dict[str, Any]) -> EvaluationResult:
        k = int(_clamp(genome["layer_count"], 3, 8))
        active = genome["layers"][:k]
        cw = genome["class_weights"]

        bloom = float(genome["bloom"])
        contrast = float(genome["contrast"])
        saturation = float(genome["saturation"])
        damping = float(genome["elasticity_damping"])
        parallax = float(genome["stereo_parallax"])

        # 1. Visual contrast score: figure-ground luminance/chroma separation + tone balance
        fg_weight = (
            0.30 * cw["face"]
            + 0.24 * cw["hair"]
            + 0.22 * cw["clothing"]
            + 0.16 * cw["body"]
            + 0.08 * cw["other"]
        )
        bg_weight = cw["background"]
        fg_bg_sep = _gauss(fg_weight - bg_weight, 0.36, 0.28)

        # Effective highlight & micro-contrast contributions from active layers
        has_rim = sum(l["opacity"] for l in active if l["kind"] == "edge_rim")
        has_grade = sum(l["opacity"] for l in active if l["kind"] == "semantic_grade")
        has_haze = sum(l["opacity"] for l in active if l["kind"] == "depth_haze")
        has_bloom_layer = sum(l["opacity"] for l in active if l["kind"] == "bloom_halation")

        contrast_curve = _gauss(contrast, 1.18, 0.24)
        sat_curve = _gauss(saturation, 1.08, 0.26)
        bloom_curve = _gauss(bloom + 0.22 * min(1.0, has_bloom_layer), 0.34, 0.22)
        stack_lift = _clamp(
            0.40 * min(1.0, has_rim / 0.55)
            + 0.35 * min(1.0, has_grade / 0.65)
            + 0.25 * min(1.0, has_haze / 0.45),
            0.0,
            1.0,
        )
        # Penalize highlight clipping if extreme bloom + contrast + saturation combine
        clip_penalty = max(0.0, (bloom * contrast * saturation) - 1.25) * 0.45
        visual_contrast_score = _clamp(
            0.32 * fg_bg_sep
            + 0.24 * contrast_curve
            + 0.16 * sat_curve
            + 0.14 * bloom_curve
            + 0.14 * stack_lift
            - clip_penalty,
            0.0,
            1.0,
        )

        # 2. Silhouette safety score: stereo disocclusion, skin protection, damping stability
        parallax_safe = _gauss(parallax, 0.022, 0.015)
        damping_safe = _gauss(damping, 0.84, 0.09)
        # Harsh multiply/overlay at high opacity directly on face degrades anatomy fidelity
        face_hazard = 0.0
        for layer in active:
            if layer["target_mask"] in ("face", "all") and layer["blend_mode"] in (
                "multiply",
                "overlay",
            ):
                face_hazard += 0.28 * layer["opacity"]
        face_weight_safe = _gauss(cw["face"], 1.05, 0.32)
        subskin_bonus = 0.12 if any(
            l["kind"] == "subskin_sss" and l["target_mask"] in ("face", "body", "all")
            for l in active
        ) else 0.0
        silhouette_safety_score = _clamp(
            0.34 * parallax_safe
            + 0.30 * damping_safe
            + 0.26 * face_weight_safe
            + subskin_bonus
            - min(0.45, face_hazard)
            - max(0.0, saturation - 1.38) * 0.35,
            0.0,
            1.0,
        )

        # 3. Layer diversity score: entropy of kinds, blend modes, mask routing & useful opacity
        kinds = [l["kind"] for l in active]
        blends = [l["blend_mode"] for l in active]
        masks = [l["target_mask"] for l in active]
        kind_div = len(set(kinds)) / max(1, len(kinds))
        blend_ent = _shannon_entropy_norm(blends)
        mask_ent = _shannon_entropy_norm(masks)
        effective_ratio = sum(1 for l in active if 0.22 <= l["opacity"] <= 0.92) / k
        consecutive_dup_pen = sum(
            0.12 for i in range(1, k) if active[i]["kind"] == active[i - 1]["kind"]
        )
        layer_diversity_score = _clamp(
            0.35 * kind_div
            + 0.25 * blend_ent
            + 0.20 * mask_ent
            + 0.20 * effective_ratio
            - consecutive_dup_pen,
            0.0,
            1.0,
        )

        # 4. Render cost efficiency: modeled GPU frame time vs 16.6ms (60fps) stereo budget
        base_pass_ms = sum(
            LBL_LAYER_COST_MS[l["kind"]] * (0.75 + 0.25 * l["opacity"]) for l in active
        )
        stereo_mult = 1.0 + 9.5 * parallax  # Higher parallax needs wider disocclusion infill
        frame_ms = base_pass_ms * stereo_mult + 1.4 * bloom
        # 6 ms -> ~0.95, 12 ms -> ~0.68, 22 ms -> ~0.25
        render_cost_efficiency = _clamp(1.0 / (1.0 + math.exp(0.24 * (frame_ms - 13.5))), 0.0, 1.0)

        objectives = {
            "visual_contrast_score": visual_contrast_score,
            "silhouette_safety_score": silhouette_safety_score,
            "layer_diversity_score": layer_diversity_score,
            "render_cost_efficiency": render_cost_efficiency,
        }
        scalar = self.weighted_scalar(objectives)

        # 2D MAP-Elites Behavioral Descriptors
        visual_complexity = _clamp(
            0.55 * ((k - 3) / 5.0)
            + 0.25 * kind_div
            + 0.20 * (len(set(masks)) / min(7.0, k)),
            0.0,
            1.0,
        )
        mood_energy = _clamp(
            0.36 * ((contrast - 0.65) / 1.0)
            + 0.34 * ((saturation - 0.40) / 1.25)
            + 0.30 * bloom,
            0.0,
            1.0,
        )

        return EvaluationResult(
            objectives=objectives,
            scalar_fitness=scalar,
            descriptor=(visual_complexity, mood_energy),
            metrics={
                "est_frame_ms": frame_ms,
                "active_layers": float(k),
                "unique_layer_kinds": float(len(set(kinds))),
                "fg_bg_delta": fg_weight - bg_weight,
            },
        )

    def describe_genome(self, genome: dict[str, Any], eval_res: EvaluationResult) -> str:
        k = genome["layer_count"]
        kinds = [l["kind"] for l in genome["layers"][:k]]
        return (
            f"{k}L stack ({'+'.join(kinds[:3])}{'...' if k > 3 else ''}) | "
            f"C={genome['contrast']:.2f} S={genome['saturation']:.2f} "
            f"Bloom={genome['bloom']:.2f} | ~{eval_res.metrics['est_frame_ms']:.1f}ms"
        )


# =============================================================================
# 2. PhonkAudioStemDomain — 5-Stem Phonk Audio Mix & Groove Optimization
# =============================================================================

PHONK_STEMS: tuple[str, ...] = (
    "808_sub",
    "cowbell_lead",
    "drums",
    "vocal_chop",
    "fx_glue",
)

# Normalized 8-band reference spectral envelope (sub, bass, low-mid, mid, cowbell, hi-mid, crisp, air)
PHONK_REF_SPECTRUM: tuple[float, ...] = (0.21, 0.17, 0.10, 0.12, 0.15, 0.11, 0.08, 0.06)


class PhonkAudioStemDomain(DomainAdapter):
    """Mutates 5-stem Phonk genomes optimizing spectral balance, punch, headroom & setpoint."""

    name = "phonk_audio_stem"
    title = "5-Stem Phonk Audio Mix & DSP Swarm"
    description = (
        "Optimizes BPM, swing, 808 drive, cowbell detune, bitcrush depth, vocal formant "
        "shift, sidechain ducking, VHS flutter, and 5 stem gains against a calibrated "
        "8-band acoustic spectrum, groove crest factor, and -14 LUFS / -1 dBTP headroom."
    )
    objective_names = (
        "spectral_balance",
        "groove_punch",
        "headroom_safety",
        "setpoint_match",
    )
    objective_weights = {
        "spectral_balance": 0.28,
        "groove_punch": 0.26,
        "headroom_safety": 0.24,
        "setpoint_match": 0.22,
    }

    def descriptor_axes(self) -> tuple[DescriptorAxis, DescriptorAxis]:
        return (
            DescriptorAxis(
                key="tempo_bpm",
                label="Tempo (BPM)",
                min_value=110.0,
                max_value=175.0,
                bins=8,
                unit="BPM",
            ),
            DescriptorAxis(
                key="analog_grit",
                label="Analog Grit",
                min_value=0.0,
                max_value=1.0,
                bins=8,
                unit="idx",
            ),
        )

    def random_genome(self, rng: random.Random) -> dict[str, Any]:
        return {
            "bpm": round(rng.uniform(112.0, 174.0), 2),
            "swing": round(rng.uniform(0.0, 0.26), 4),
            "808_drive": round(rng.uniform(0.08, 0.98), 4),
            "cowbell_detune": round(rng.uniform(-34.0, 34.0), 2),
            "bitcrush_bits": round(rng.uniform(4.5, 16.0), 2),
            "vocal_formant_shift": round(rng.uniform(-5.5, 5.5), 2),
            "sidechain_depth": round(rng.uniform(0.05, 0.98), 4),
            "vhs_flutter": round(rng.uniform(0.02, 0.95), 4),
            "stem_gains": {
                stem: round(rng.uniform(0.20, 1.20), 4) for stem in PHONK_STEMS
            },
        }

    def mutate_genome(
        self, genome: dict[str, Any], rng: random.Random, sigma: float
    ) -> dict[str, Any]:
        g = copy.deepcopy(genome)
        specs = (
            ("bpm", 110.0, 175.0, 14.0, 2),
            ("swing", 0.0, 0.28, 0.07, 4),
            ("808_drive", 0.05, 1.0, 0.24, 4),
            ("cowbell_detune", -35.0, 35.0, 12.0, 2),
            ("bitcrush_bits", 4.0, 16.0, 2.8, 2),
            ("vocal_formant_shift", -6.0, 6.0, 2.2, 2),
            ("sidechain_depth", 0.0, 1.0, 0.24, 4),
            ("vhs_flutter", 0.0, 1.0, 0.22, 4),
        )
        for key, lo, hi, step, digits in specs:
            if rng.random() < 0.58:
                g[key] = round(_clamp(g[key] + rng.gauss(0.0, step * sigma), lo, hi), digits)

        for stem in PHONK_STEMS:
            if rng.random() < 0.55:
                g["stem_gains"][stem] = round(
                    _clamp(g["stem_gains"][stem] + rng.gauss(0.0, 0.24 * sigma), 0.15, 1.25),
                    4,
                )
        return g

    def crossover_genome(
        self,
        parent_a: dict[str, Any],
        parent_b: dict[str, Any],
        rng: random.Random,
    ) -> dict[str, Any]:
        child = copy.deepcopy(parent_a)
        for key, digits in (
            ("bpm", 2),
            ("swing", 4),
            ("808_drive", 4),
            ("cowbell_detune", 2),
            ("bitcrush_bits", 2),
            ("vocal_formant_shift", 2),
            ("sidechain_depth", 4),
            ("vhs_flutter", 4),
        ):
            alpha = rng.uniform(0.2, 0.8)
            child[key] = round(alpha * parent_a[key] + (1.0 - alpha) * parent_b[key], digits)
        for stem in PHONK_STEMS:
            alpha = rng.uniform(0.2, 0.8)
            child["stem_gains"][stem] = round(
                alpha * parent_a["stem_gains"][stem]
                + (1.0 - alpha) * parent_b["stem_gains"][stem],
                4,
            )
        return child

    def evaluate(self, genome: dict[str, Any]) -> EvaluationResult:
        bpm = float(genome["bpm"])
        swing = float(genome["swing"])
        drive_808 = float(genome["808_drive"])
        cowbell_detune = float(genome["cowbell_detune"])
        bits = float(genome["bitcrush_bits"])
        formant = float(genome["vocal_formant_shift"])
        sidechain = float(genome["sidechain_depth"])
        flutter = float(genome["vhs_flutter"])
        gains = genome["stem_gains"]

        g_sub = float(gains["808_sub"])
        g_cow = float(gains["cowbell_lead"])
        g_drm = float(gains["drums"])
        g_vox = float(gains["vocal_chop"])
        g_fx = float(gains["fx_glue"])

        # Deterministic 8-band acoustic spectrum synthesis from stem gains + nonlinear DSP
        crush_noise = max(0.0, (12.0 - bits) / 8.0) ** 1.6
        drive_harm = math.tanh(2.4 * drive_808)
        formant_shift_hi = _clamp((formant + 6.0) / 12.0, 0.0, 1.0)
        detune_spread = min(1.0, abs(cowbell_detune) / 28.0)

        bands = [
            # 0: Sub (35-70 Hz)
            0.95 * g_sub * (1.0 - 0.16 * sidechain) + 0.18 * g_drm,
            # 1: Bass (70-180 Hz)
            0.52 * g_sub * (0.75 + 0.45 * drive_harm) + 0.34 * g_drm + 0.10 * g_fx,
            # 2: Low-Mid (180-450 Hz)
            0.18 * g_sub * drive_harm + 0.25 * g_vox * (1.15 - 0.45 * formant_shift_hi) + 0.18 * g_fx + 0.12 * g_drm,
            # 3: Mid (450-900 Hz)
            0.34 * g_cow + 0.28 * g_vox + 0.14 * g_drm + 0.12 * g_fx,
            # 4: Cowbell Presence (900-2200 Hz)
            0.56 * g_cow * (0.90 + 0.18 * detune_spread) + 0.22 * g_vox + 0.14 * g_drm + 0.08 * drive_harm,
            # 5: Upper-Mid (2.2-5 kHz)
            0.22 * g_cow + 0.24 * g_drm + 0.22 * g_vox * (0.65 + 0.55 * formant_shift_hi) + 0.18 * crush_noise,
            # 6: Crisp (5-9 kHz)
            0.26 * g_drm + 0.14 * g_fx * (1.0 - 0.35 * flutter) + 0.16 * crush_noise + 0.08 * g_cow,
            # 7: Air (9-16 kHz)
            0.16 * g_drm + 0.14 * g_fx * (1.0 - 0.45 * flutter) + 0.12 * crush_noise,
        ]
        total_e = sum(bands) + 1e-9
        norm_bands = [b / total_e for b in bands]

        # Cosine similarity + L1 spectral distance against reference curve
        dot = sum(a * b for a, b in zip(norm_bands, PHONK_REF_SPECTRUM))
        na = math.sqrt(sum(a * a for a in norm_bands))
        nb = math.sqrt(sum(b * b for b in PHONK_REF_SPECTRUM))
        cos_sim = dot / max(1e-9, na * nb)
        spec_l1 = sum(abs(a - b) for a, b in zip(norm_bands, PHONK_REF_SPECTRUM))
        spectral_balance = _clamp(0.55 * cos_sim + 0.45 * math.exp(-3.8 * spec_l1), 0.0, 1.0)

        # 2. Groove punch: transient contrast (drums vs sidechained 808) + pocket swing
        transient_ratio = (g_drm * (0.55 + 0.65 * sidechain)) / (0.35 + 0.65 * g_sub)
        punch_curve = _gauss(transient_ratio, 1.05, 0.36)
        sidechain_pocket = _gauss(sidechain, 0.62, 0.22)
        swing_pocket = _gauss(swing, 0.085, 0.055)
        drum_presence = _gauss(g_drm, 0.88, 0.25)
        groove_punch = _clamp(
            0.34 * punch_curve
            + 0.26 * sidechain_pocket
            + 0.20 * swing_pocket
            + 0.20 * drum_presence,
            0.0,
            1.0,
        )

        # 3. Headroom safety: estimated integrated LUFS (~ -14) & True Peak (<= -1 dBTP)
        rms_energy = math.sqrt(
            (g_sub * g_sub * (1.0 + 0.45 * drive_808)
             + g_cow * g_cow
             + g_drm * g_drm
             + g_vox * g_vox
             + g_fx * g_fx)
            / 3.4
        )
        est_lufs = -19.5 + 8.5 * math.log2(max(0.15, rms_energy) + 0.45)
        est_true_peak_db = -4.2 + 3.6 * (g_drm + 0.65 * g_sub * (1.0 - 0.35 * sidechain) + 0.35 * drive_808) - 2.6
        lufs_score = _gauss(est_lufs, -14.0, 2.2)
        peak_score = 1.0 if est_true_peak_db <= -1.0 else math.exp(-0.9 * (est_true_peak_db + 1.0))
        quant_noise_safe = 1.0 if bits >= 9.0 else _clamp((bits - 4.0) / 5.0, 0.0, 1.0)
        headroom_safety = _clamp(
            0.42 * lufs_score + 0.40 * peak_score + 0.18 * quant_noise_safe,
            0.0,
            1.0,
        )

        # 4. Setpoint target match (Drift / Memphis Night Phonk target signature)
        bpm_score = _gauss(bpm, 144.0, 14.0)
        detune_score = _gauss(abs(cowbell_detune), 12.0, 7.5)
        formant_score = _gauss(formant, -1.8, 1.4)
        drive_score = _gauss(drive_808, 0.56, 0.20)
        flutter_score = _gauss(flutter, 0.26, 0.15)
        bits_score = _gauss(bits, 11.5, 2.4)
        setpoint_match = _clamp(
            0.22 * bpm_score
            + 0.18 * detune_score
            + 0.18 * formant_score
            + 0.16 * drive_score
            + 0.14 * flutter_score
            + 0.12 * bits_score,
            0.0,
            1.0,
        )

        objectives = {
            "spectral_balance": spectral_balance,
            "groove_punch": groove_punch,
            "headroom_safety": headroom_safety,
            "setpoint_match": setpoint_match,
        }
        scalar = self.weighted_scalar(objectives)

        # MAP-Elites 2D descriptors: Tempo (BPM) x Analog Grit
        analog_grit = _clamp(
            0.35 * drive_808
            + 0.28 * ((16.0 - bits) / 12.0)
            + 0.22 * flutter
            + 0.15 * (abs(cowbell_detune) / 35.0),
            0.0,
            1.0,
        )

        return EvaluationResult(
            objectives=objectives,
            scalar_fitness=scalar,
            descriptor=(bpm, analog_grit),
            metrics={
                "est_lufs": est_lufs,
                "est_true_peak_db": est_true_peak_db,
                "spectral_l1": spec_l1,
                "analog_grit": analog_grit,
            },
        )

    def describe_genome(self, genome: dict[str, Any], eval_res: EvaluationResult) -> str:
        return (
            f"{genome['bpm']:.1f} BPM | swing {genome['swing']:.2f} | "
            f"808drv {genome['808_drive']:.2f} | cb {genome['cowbell_detune']:+.1f}c | "
            f"{genome['bitcrush_bits']:.1f}b | {eval_res.metrics['est_lufs']:.1f} LUFS"
        )


# =============================================================================
# 3. NeuralShaderParamDomain — Compact 96..181-Param Optical Shader Proxy
# =============================================================================


def _planck_rgb(temp_k: float) -> tuple[float, float, float]:
    """Normalized analytical Planck blackbody radiance at RGB wavelengths (650, 550, 450 nm)."""
    h = 6.62607015e-34
    c = 2.99792458e8
    kb = 1.380649e-23
    t = max(450.0, temp_k)
    vals = []
    for lam_nm in (650.0, 550.0, 450.0):
        lam = lam_nm * 1e-9
        exponent = min(60.0, (h * c) / (lam * kb * t))
        radiance = (1.0 / (lam ** 5)) / max(1e-12, math.expm1(exponent))
        vals.append(radiance)
    # Normalize against reference 1450K red channel radiance for tone-mapped [0, 1] RGB
    ref_lam = 650e-9
    ref_exp = (h * c) / (ref_lam * kb * 1450.0)
    ref_rad = (1.0 / (ref_lam ** 5)) / math.expm1(ref_exp)
    return (
        _clamp((vals[0] / ref_rad) ** 0.45, 0.0, 1.0),
        _clamp((vals[1] / ref_rad) ** 0.45, 0.0, 1.0),
        _clamp((vals[2] / ref_rad) ** 0.45, 0.0, 1.0),
    )


def _schlick_fresnel(cos_theta: float, f0: float) -> float:
    x = _clamp(1.0 - cos_theta, 0.0, 1.0)
    return f0 + (1.0 - f0) * (x ** 5)


def _ground_truth_shader_rgb(
    material: str, u: float, v: float, t: float
) -> tuple[float, float, float]:
    """Analytical ground-truth optical shader field for 3 physical materials."""
    if material == "bioluminescent_water_caustics":
        # Gerstner wave height gradient -> caustic Jacobian focusing + Schlick Fresnel + scatter
        p1 = 2.6 * u + 1.4 * v + 1.8 * t
        p2 = -1.9 * u + 2.8 * v - 1.3 * t
        p3 = 3.2 * (u + v) + 2.4 * t
        gx = 0.28 * math.cos(p1) - 0.22 * math.cos(p2) + 0.16 * math.cos(p3)
        gy = 0.16 * math.cos(p1) + 0.30 * math.cos(p2) + 0.16 * math.cos(p3)
        div = -0.72 * math.sin(p1) - 0.84 * math.sin(p2) - 0.52 * math.sin(p3)
        caustic = _clamp(0.45 / (1.0 + 0.65 * div + 0.22 * (gx * gx + gy * gy)), 0.0, 1.0)
        cos_theta = _clamp(1.0 / math.sqrt(1.0 + 2.5 * (gx * gx + gy * gy)), 0.05, 1.0)
        fresnel = _schlick_fresnel(cos_theta, 0.02)
        depth = 0.35 + 0.65 * (0.5 + 0.5 * v)
        # Beer-Lambert water absorption + bioluminescent cyan peak
        r = _clamp(0.04 + 0.18 * caustic * caustic + 0.32 * fresnel, 0.0, 1.0)
        g = _clamp(0.14 * math.exp(-0.4 * depth) + 0.68 * caustic + 0.18 * fresnel, 0.0, 1.0)
        b = _clamp(0.28 * math.exp(-0.2 * depth) + 0.55 * caustic + 0.36 * fresnel, 0.0, 1.0)
        return (r, g, b)

    if material == "incandescent_lava_blackbody":
        # Crust crack temperature field + Planck blackbody radiance
        fissure = (
            0.5
            + 0.30 * math.sin(3.4 * u + 1.5 * math.sin(2.1 * v + t))
            + 0.20 * math.cos(2.7 * v - 1.8 * u + 0.9 * t)
        )
        crust_mask = _clamp((fissure - 0.18) / 0.82, 0.0, 1.0)
        temp_k = 640.0 + 810.0 * (crust_mask ** 1.35)
        r, g, b = _planck_rgb(temp_k)
        basalt = 0.07 * (1.0 - crust_mask)
        return (_clamp(r + basalt, 0.0, 1.0), _clamp(g + basalt * 0.8, 0.0, 1.0), _clamp(b + basalt * 0.7, 0.0, 1.0))

    if material == "wet_asphalt_fresnel_puddle":
        # Wet bitumen roughness map + puddle Fresnel + GGX specular neon rain streak
        puddle = _clamp(0.5 + 0.45 * math.sin(2.5 * u + 0.8 * v) * math.cos(2.1 * v - 0.6 * u), 0.0, 1.0)
        roughness = 0.06 + 0.42 * (1.0 - puddle)
        alpha2 = (roughness * roughness) ** 2
        ndoth = _clamp(0.62 + 0.36 * math.cos(1.7 * u - 0.9 * t) * math.cos(1.2 * v), 0.05, 1.0)
        denom = (ndoth * ndoth) * (alpha2 - 1.0) + 1.0
        ggx = _clamp(alpha2 / max(1e-5, math.pi * denom * denom) * 0.14, 0.0, 1.0)
        view_cos = _clamp(0.28 + 0.68 * (0.5 + 0.5 * v), 0.05, 1.0)
        fresnel = _schlick_fresnel(view_cos, 0.02 if puddle > 0.5 else 0.04)
        neon_pink = 0.5 + 0.5 * math.sin(2.2 * u + 1.4 * t)
        r = _clamp(0.06 + 0.55 * ggx * neon_pink + 0.34 * fresnel * puddle, 0.0, 1.0)
        g = _clamp(0.06 + 0.30 * ggx * (1.0 - 0.4 * neon_pink) + 0.28 * fresnel * puddle, 0.0, 1.0)
        b = _clamp(0.08 + 0.62 * ggx * (1.0 - 0.5 * neon_pink) + 0.46 * fresnel * puddle, 0.0, 1.0)
        return (r, g, b)

    raise ValueError(f"Unknown optical shader material: {material}")


SHADER_MATERIALS: dict[str, dict[str, Any]] = {
    "bioluminescent_water_caustics": {
        "label": "Bioluminescent Water Caustics (Gerstner + Schlick)",
        "arch": (3, 12, 6, 3),  # 3*12+12 + 12*6+6 + 6*3+3 = 147 params
    },
    "incandescent_lava_blackbody": {
        "label": "Incandescent Lava Blackbody (Planck Radiance)",
        "arch": (3, 10, 6, 3),  # 3*10+10 + 10*6+6 + 6*3+3 = 127 params
    },
    "wet_asphalt_fresnel_puddle": {
        "label": "Wet Asphalt Fresnel Puddle (Schlick + GGX)",
        "arch": (3, 12, 6, 3),  # 147 params
    },
}


class NeuralShaderParamDomain(DomainAdapter):
    """Evolves compact 96..181-param SIREN neural shader proxies against real optics."""

    name = "neural_shader_param"
    title = "Compact Neural Shader Proxy (SIREN Optics)"
    description = (
        "Optimizes compact 127..147-parameter sinusoidal MLP (SIREN) shader proxies "
        "directly against analytical Gerstner caustics, Planck blackbody radiation, "
        "and Schlick-Fresnel + GGX wet asphalt ground-truth optical fields."
    )
    objective_names = (
        "mse_accuracy",
        "mae_accuracy",
        "gradient_smoothness",
        "param_sparsity_efficiency",
    )
    objective_weights = {
        "mse_accuracy": 0.44,
        "mae_accuracy": 0.34,
        "gradient_smoothness": 0.12,
        "param_sparsity_efficiency": 0.10,
    }

    def __init__(self, material: str = "bioluminescent_water_caustics") -> None:
        if material not in SHADER_MATERIALS:
            raise ValueError(f"Unsupported shader material: {material}")
        self.material = material
        self.arch: tuple[int, int, int, int] = SHADER_MATERIALS[material]["arch"]
        d0, d1, d2, d3 = self.arch
        self.param_count = (d0 * d1 + d1) + (d1 * d2 + d2) + (d2 * d3 + d3)
        # Precompute deterministic spatio-temporal ground-truth grid (4 x 4 x 3 = 48 samples)
        self._samples: list[tuple[tuple[float, float, float], tuple[float, float, float]]] = []
        for iu in range(4):
            u = -0.9 + 1.8 * (iu / 3.0)
            for iv in range(4):
                v = -0.9 + 1.8 * (iv / 3.0)
                for it in range(3):
                    t = -0.75 + 1.5 * (it / 2.0)
                    rgb = _ground_truth_shader_rgb(material, u, v, t)
                    self._samples.append(((u, v, t), rgb))

    def descriptor_axes(self) -> tuple[DescriptorAxis, DescriptorAxis]:
        return (
            DescriptorAxis(
                key="omega0_freq",
                label="Spatial Frequency (w0)",
                min_value=0.75,
                max_value=3.20,
                bins=8,
                unit="rad",
            ),
            DescriptorAxis(
                key="weight_energy",
                label="Weight L2 Energy",
                min_value=0.25,
                max_value=1.25,
                bins=8,
                unit="rms",
            ),
        )

    def random_genome(self, rng: random.Random) -> dict[str, Any]:
        # SIREN-friendly bounded initialization spanning diverse frequencies & norms
        d0, d1, d2, d3 = self.arch
        scale = rng.uniform(0.55, 1.35)
        weights: list[float] = []
        # Layer 1 weights + biases
        for _ in range(d0 * d1):
            weights.append(round(_clamp(rng.uniform(-1.35, 1.35) * scale, -2.4, 2.4), 4))
        for _ in range(d1):
            weights.append(round(_clamp(rng.uniform(-0.85, 0.85) * scale, -2.4, 2.4), 4))
        # Layer 2 weights + biases
        for _ in range(d1 * d2):
            weights.append(round(_clamp(rng.uniform(-0.75, 0.75) * scale, -2.4, 2.4), 4))
        for _ in range(d2):
            weights.append(round(_clamp(rng.uniform(-0.50, 0.50) * scale, -2.4, 2.4), 4))
        # Output layer weights + biases
        for _ in range(d2 * d3):
            weights.append(round(_clamp(rng.uniform(-0.65, 0.65) * scale, -2.4, 2.4), 4))
        for _ in range(d3):
            weights.append(round(_clamp(rng.uniform(-0.40, 0.40) * scale, -2.4, 2.4), 4))
        return {
            "material": self.material,
            "arch": list(self.arch),
            "param_count": self.param_count,
            "omega0": round(rng.uniform(0.80, 3.15), 4),
            "weights": weights,
        }

    def _forward_all(
        self, weights: list[float], omega0: float
    ) -> list[tuple[float, float, float]]:
        d0, d1, d2, d3 = self.arch
        o1_w = 0
        o1_b = d0 * d1
        o2_w = o1_b + d1
        o2_b = o2_w + d1 * d2
        o3_w = o2_b + d2
        o3_b = o3_w + d2 * d3

        preds: list[tuple[float, float, float]] = []
        sin = math.sin
        exp = math.exp

        for (u, v, t), _ in self._samples:
            # Hidden layer 1: sin(omega0 * (W1 x + b1))
            h1 = [0.0] * d1
            for j in range(d1):
                base = o1_w + j * 3
                acc = (
                    weights[base] * u
                    + weights[base + 1] * v
                    + weights[base + 2] * t
                    + weights[o1_b + j]
                )
                h1[j] = sin(omega0 * acc)

            # Hidden layer 2: sin(W2 h1 + b2)
            h2 = [0.0] * d2
            for j in range(d2):
                base = o2_w + j * d1
                acc = weights[o2_b + j]
                for i in range(d1):
                    acc += weights[base + i] * h1[i]
                h2[j] = sin(acc)

            # Output layer: sigmoid(W3 h2 + b3) -> [0, 1]^3 RGB
            out = [0.0, 0.0, 0.0]
            for j in range(d3):
                base = o3_w + j * d2
                acc = weights[o3_b + j]
                for i in range(d2):
                    acc += weights[base + i] * h2[i]
                acc = _clamp(acc, -12.0, 12.0)
                out[j] = 1.0 / (1.0 + exp(-acc))
            preds.append((out[0], out[1], out[2]))
        return preds

    def _backprop_refine(
        self, weights: list[float], omega0: float, lr: float, steps: int = 2
    ) -> list[float]:
        """Exact analytical backprop micro-refinement for 3-layer SIREN MLP (pure Python)."""
        d0, d1, d2, d3 = self.arch
        o1_w = 0
        o1_b = d0 * d1
        o2_w = o1_b + d1
        o2_b = o2_w + d1 * d2
        o3_w = o2_b + d2
        o3_b = o3_w + d2 * d3

        w = list(weights)
        n_samp = float(len(self._samples))
        inv_n = 2.0 / (3.0 * n_samp)
        sin = math.sin
        cos = math.cos
        exp = math.exp

        for _ in range(steps):
            grads = [0.0] * len(w)
            for (u, v, t), target in self._samples:
                # Forward pass with pre-activation caches
                z1 = [0.0] * d1
                h1 = [0.0] * d1
                for j in range(d1):
                    base = o1_w + j * 3
                    acc = (
                        w[base] * u
                        + w[base + 1] * v
                        + w[base + 2] * t
                        + w[o1_b + j]
                    )
                    z1[j] = omega0 * acc
                    h1[j] = sin(z1[j])

                z2 = [0.0] * d2
                h2 = [0.0] * d2
                for j in range(d2):
                    base = o2_w + j * d1
                    acc = w[o2_b + j]
                    for i in range(d1):
                        acc += w[base + i] * h1[i]
                    z2[j] = acc
                    h2[j] = sin(acc)

                dz3 = [0.0] * d3
                for j in range(d3):
                    base = o3_w + j * d2
                    acc = w[o3_b + j]
                    for i in range(d2):
                        acc += w[base + i] * h2[i]
                    acc = _clamp(acc, -12.0, 12.0)
                    y = 1.0 / (1.0 + exp(-acc))
                    # d(MSE)/d(z3) = inv_n * (y - target) * y * (1 - y)
                    dz3[j] = inv_n * (y - target[j]) * y * (1.0 - y)
                    grads[o3_b + j] += dz3[j]
                    for i in range(d2):
                        grads[base + i] += dz3[j] * h2[i]

                # Backprop through layer 2: d(sin(z2))/dz2 = cos(z2)
                dz2 = [0.0] * d2
                for i in range(d2):
                    acc = 0.0
                    for j in range(d3):
                        acc += dz3[j] * w[o3_w + j * d2 + i]
                    dz2[i] = acc * cos(z2[i])
                    grads[o2_b + i] += dz2[i]
                    base2 = o2_w + i * d1
                    for k in range(d1):
                        grads[base2 + k] += dz2[i] * h1[k]

                # Backprop through layer 1: d(sin(w0 * acc))/d(acc) = w0 * cos(z1)
                for k in range(d1):
                    acc = 0.0
                    for i in range(d2):
                        acc += dz2[i] * w[o2_w + i * d1 + k]
                    dz1 = acc * omega0 * cos(z1[k])
                    grads[o1_b + k] += dz1
                    base1 = o1_w + k * 3
                    grads[base1] += dz1 * u
                    grads[base1 + 1] += dz1 * v
                    grads[base1 + 2] += dz1 * t

            # Gradient descent update with tiny weight decay & step clipping
            for idx in range(len(w)):
                step_val = _clamp(lr * (grads[idx] + 0.0008 * w[idx]), -0.28, 0.28)
                w[idx] = _clamp(w[idx] - step_val, -2.5, 2.5)

        return [round(v, 4) for v in w]

    def mutate_genome(
        self, genome: dict[str, Any], rng: random.Random, sigma: float
    ) -> dict[str, Any]:
        g = copy.deepcopy(genome)
        w = g["weights"]
        n = len(w)

        if rng.random() < 0.45:
            g["omega0"] = round(
                _clamp(g["omega0"] + rng.gauss(0.0, 0.48 * sigma), 0.75, 3.20), 4
            )

        # Occasional global scale shift to explore diverse weight-energy MAP-Elites niches
        if rng.random() < 0.18:
            scale = _clamp(1.0 + rng.gauss(0.0, 0.24 * sigma), 0.65, 1.40)
            w = [round(_clamp(v * scale, -2.5, 2.5), 4) for v in w]

        # Sparse structured neuroevolution: mutate 8..24% of parameters
        mut_prob = _clamp(0.08 + 0.16 * sigma, 0.06, 0.28)
        step = 0.34 * sigma
        mutated_any = False
        for i in range(n):
            if rng.random() < mut_prob:
                w[i] = round(_clamp(w[i] + rng.gauss(0.0, step), -2.5, 2.5), 4)
                mutated_any = True
        if not mutated_any:
            idx = rng.randrange(n)
            w[idx] = round(_clamp(w[idx] + rng.gauss(0.0, step), -2.5, 2.5), 4)

        # Lamarckian memetic backprop refinement (2..3 analytical gradient steps)
        if rng.random() < 0.80:
            lr = 0.85 + 0.95 * sigma
            w = self._backprop_refine(w, g["omega0"], lr=lr, steps=3)

        g["weights"] = w
        return g

    def crossover_genome(
        self,
        parent_a: dict[str, Any],
        parent_b: dict[str, Any],
        rng: random.Random,
    ) -> dict[str, Any]:
        child = copy.deepcopy(parent_a)
        wa = parent_a["weights"]
        wb = parent_b["weights"]
        # Layer-block & BLX-alpha blend crossover
        alpha = rng.uniform(0.25, 0.75)
        child["omega0"] = round(
            alpha * parent_a["omega0"] + (1.0 - alpha) * parent_b["omega0"], 4
        )
        new_w: list[float] = []
        for a, b in zip(wa, wb):
            if rng.random() < 0.5:
                v = alpha * a + (1.0 - alpha) * b
            else:
                v = a if rng.random() < 0.5 else b
            new_w.append(round(_clamp(v, -2.5, 2.5), 4))
        child["weights"] = new_w
        return child

    def evaluate(self, genome: dict[str, Any]) -> EvaluationResult:
        weights = genome["weights"]
        omega0 = float(genome["omega0"])
        preds = self._forward_all(weights, omega0)

        sq_err = 0.0
        abs_err = 0.0
        all_vals: list[float] = []
        for pred, (_, target) in zip(preds, self._samples):
            for c in range(3):
                diff = pred[c] - target[c]
                sq_err += diff * diff
                abs_err += abs(diff)
                all_vals.append(pred[c])

        n_channels = 3.0 * len(self._samples)
        mse = sq_err / n_channels
        mae = abs_err / n_channels
        psnr_db = 10.0 * math.log10(1.0 / max(1e-8, mse))

        mse_accuracy = _clamp(math.exp(-9.5 * mse), 0.0, 1.0)
        mae_accuracy = _clamp(math.exp(-4.2 * mae), 0.0, 1.0)

        # Gradient smoothness: bounded input frequency & weight norm prevent ringing
        rms_w = math.sqrt(sum(v * v for v in weights) / max(1, len(weights)))
        freq_reg = _gauss(omega0 * rms_w, 1.15, 0.85)
        gradient_smoothness = _clamp(freq_reg, 0.0, 1.0)

        # Parameter sparsity & quantization friendliness (FP16 uniform packing)
        near_zero = sum(1 for v in weights if abs(v) < 0.12) / max(1, len(weights))
        bounded = sum(1 for v in weights if abs(v) <= 1.5) / max(1, len(weights))
        param_sparsity_efficiency = _clamp(0.45 * min(1.0, near_zero * 2.4) + 0.55 * bounded, 0.0, 1.0)

        objectives = {
            "mse_accuracy": mse_accuracy,
            "mae_accuracy": mae_accuracy,
            "gradient_smoothness": gradient_smoothness,
            "param_sparsity_efficiency": param_sparsity_efficiency,
        }
        scalar = self.weighted_scalar(objectives)

        mean_v = sum(all_vals) / max(1, len(all_vals))
        std_v = math.sqrt(sum((x - mean_v) ** 2 for x in all_vals) / max(1, len(all_vals)))

        return EvaluationResult(
            objectives=objectives,
            scalar_fitness=scalar,
            descriptor=(omega0, rms_w),
            metrics={
                "mse": mse,
                "mae": mae,
                "psnr_db": psnr_db,
                "param_count": float(self.param_count),
                "weight_rms": rms_w,
                "field_std": std_v,
            },
        )

    def describe_genome(self, genome: dict[str, Any], eval_res: EvaluationResult) -> str:
        return (
            f"{self.material} ({self.param_count}p, w0={genome['omega0']:.2f}) | "
            f"MSE={eval_res.metrics['mse']:.5f} MAE={eval_res.metrics['mae']:.4f} "
            f"PSNR={eval_res.metrics['psnr_db']:.2f}dB"
        )


# =============================================================================
# 4. StoryHarnessPacingDomain — Documentary & Episode Storyboard Pacing
# =============================================================================


class StoryHarnessPacingDomain(DomainAdapter):
    """Mutates documentary/episode storyboard pacing, tension arc, B-roll & caption WPM."""

    name = "story_harness_pacing"
    title = "Story Harness Documentary Pacing & Tension Swarm"
    description = (
        "Optimizes hook duration, 5-point dramatic tension curve, shot-length rhythm, "
        "B-roll & map-to-ground ratios, SFX cue density, and caption reading speed "
        "(130..165 WPM compliance) for short documentaries and visual episodes."
    )
    objective_names = (
        "retention_curve_score",
        "readability_compliance",
        "visual_variety_score",
        "narrative_pacing_coherence",
    )
    objective_weights = {
        "retention_curve_score": 0.32,
        "readability_compliance": 0.26,
        "visual_variety_score": 0.22,
        "narrative_pacing_coherence": 0.20,
    }

    def descriptor_axes(self) -> tuple[DescriptorAxis, DescriptorAxis]:
        return (
            DescriptorAxis(
                key="cuts_per_min",
                label="Pacing Tempo (Cuts/Min)",
                min_value=4.0,
                max_value=24.0,
                bins=8,
                unit="cpm",
            ),
            DescriptorAxis(
                key="tension_peak",
                label="Dramatic Tension Peak",
                min_value=0.2,
                max_value=1.0,
                bins=8,
                unit="idx",
            ),
        )

    def random_genome(self, rng: random.Random) -> dict[str, Any]:
        return {
            "hook_duration_s": round(rng.uniform(2.5, 11.5), 2),
            "total_duration_s": round(rng.uniform(55.0, 210.0), 1),
            "shot_count": rng.randint(10, 26),
            "shot_weights": [round(rng.uniform(0.35, 1.85), 4) for _ in range(26)],
            # 5 tension anchors: [hook, setup, midpoint, climax, resolution]
            "tension_anchors": [round(rng.uniform(0.15, 0.95), 4) for _ in range(5)],
            "broll_ratio": round(rng.uniform(0.12, 0.72), 4),
            "map_to_ground_ratio": round(rng.uniform(0.06, 0.54), 4),
            "caption_wpm": round(rng.uniform(112.0, 188.0), 1),
            "sfx_cue_density": round(rng.uniform(0.10, 0.96), 4),
        }

    def mutate_genome(
        self, genome: dict[str, Any], rng: random.Random, sigma: float
    ) -> dict[str, Any]:
        g = copy.deepcopy(genome)
        if rng.random() < 0.55:
            g["hook_duration_s"] = round(
                _clamp(g["hook_duration_s"] + rng.gauss(0.0, 2.0 * sigma), 2.5, 12.0), 2
            )
        if rng.random() < 0.45:
            g["total_duration_s"] = round(
                _clamp(g["total_duration_s"] + rng.gauss(0.0, 25.0 * sigma), 45.0, 240.0), 1
            )
        if rng.random() < 0.35 * sigma + 0.12:
            g["shot_count"] = int(
                _clamp(g["shot_count"] + rng.choice((-2, -1, 1, 2)), 8, 26)
            )
        for i in range(len(g["shot_weights"])):
            if rng.random() < 0.28:
                g["shot_weights"][i] = round(
                    _clamp(g["shot_weights"][i] + rng.gauss(0.0, 0.35 * sigma), 0.25, 2.20),
                    4,
                )
        for i in range(5):
            if rng.random() < 0.55:
                g["tension_anchors"][i] = round(
                    _clamp(g["tension_anchors"][i] + rng.gauss(0.0, 0.18 * sigma), 0.08, 1.0),
                    4,
                )
        for key, lo, hi, step, digits in (
            ("broll_ratio", 0.10, 0.75, 0.14, 4),
            ("map_to_ground_ratio", 0.05, 0.55, 0.12, 4),
            ("caption_wpm", 110.0, 190.0, 16.0, 1),
            ("sfx_cue_density", 0.10, 1.0, 0.20, 4),
        ):
            if rng.random() < 0.55:
                g[key] = round(_clamp(g[key] + rng.gauss(0.0, step * sigma), lo, hi), digits)
        return g

    def crossover_genome(
        self,
        parent_a: dict[str, Any],
        parent_b: dict[str, Any],
        rng: random.Random,
    ) -> dict[str, Any]:
        child = copy.deepcopy(parent_a)
        child["shot_count"] = (
            parent_a["shot_count"] if rng.random() < 0.5 else parent_b["shot_count"]
        )
        for key, digits in (
            ("hook_duration_s", 2),
            ("total_duration_s", 1),
            ("broll_ratio", 4),
            ("map_to_ground_ratio", 4),
            ("caption_wpm", 1),
            ("sfx_cue_density", 4),
        ):
            alpha = rng.uniform(0.2, 0.8)
            child[key] = round(alpha * parent_a[key] + (1.0 - alpha) * parent_b[key], digits)
        for i in range(5):
            alpha = rng.uniform(0.2, 0.8)
            child["tension_anchors"][i] = round(
                alpha * parent_a["tension_anchors"][i]
                + (1.0 - alpha) * parent_b["tension_anchors"][i],
                4,
            )
        for i in range(len(child["shot_weights"])):
            if rng.random() < 0.5:
                child["shot_weights"][i] = parent_b["shot_weights"][i]
        return child

    @staticmethod
    def _sample_tension(anchors: list[float], pos: float) -> float:
        """Piecewise linear interpolation across 5 narrative anchors in pos in [0, 1]."""
        p = _clamp(pos, 0.0, 1.0) * 4.0
        idx = min(3, int(p))
        frac = p - idx
        return anchors[idx] * (1.0 - frac) + anchors[idx + 1] * frac

    def evaluate(self, genome: dict[str, Any]) -> EvaluationResult:
        hook_s = float(genome["hook_duration_s"])
        total_s = float(genome["total_duration_s"])
        shot_count = int(_clamp(genome["shot_count"], 8, 26))
        weights = genome["shot_weights"][:shot_count]
        anchors = [float(x) for x in genome["tension_anchors"]]
        broll = float(genome["broll_ratio"])
        map_ratio = float(genome["map_to_ground_ratio"])
        wpm = float(genome["caption_wpm"])
        sfx = float(genome["sfx_cue_density"])

        body_s = max(12.0, total_s - hook_s)
        w_sum = sum(weights) + 1e-9
        shot_lengths = [body_s * (w / w_sum) for w in weights]
        mean_shot = body_s / shot_count
        cuts_per_min = (shot_count + 1) / (total_s / 60.0)

        # 1. Retention curve score: crisp cold-open hook + classical escalating arc
        hook_score = _gauss(hook_s, 4.8, 1.6)
        t_hook, t_setup, t_mid, t_climax, t_res = anchors
        # Ideal documentary arc: strong hook (0.68), grounded setup (0.42), midpoint turn (0.68),
        # high climax (0.90), reflective resolution (0.36)
        arc_shape = (
            0.22 * _gauss(t_hook, 0.68, 0.16)
            + 0.18 * _gauss(t_setup, 0.42, 0.15)
            + 0.20 * _gauss(t_mid, 0.68, 0.14)
            + 0.26 * _gauss(t_climax, 0.90, 0.12)
            + 0.14 * _gauss(t_res, 0.36, 0.15)
        )
        # Reward rising climax > setup and climax > resolution
        arc_contrast = _clamp(
            0.5 * min(1.0, max(0.0, (t_climax - t_setup) / 0.38))
            + 0.5 * min(1.0, max(0.0, (t_climax - t_res) / 0.40)),
            0.0,
            1.0,
        )
        retention_curve_score = _clamp(
            0.30 * hook_score + 0.46 * arc_shape + 0.24 * arc_contrast,
            0.0,
            1.0,
        )

        # 2. Readability compliance: strict 130..165 WPM sweet spot + readable shot floors
        if 130.0 <= wpm <= 165.0:
            wpm_score = 0.94 + 0.06 * _gauss(wpm, 148.0, 12.0)
        elif wpm < 130.0:
            wpm_score = 0.94 * math.exp(-((130.0 - wpm) / 16.0) ** 2)
        else:
            wpm_score = 0.94 * math.exp(-((wpm - 165.0) / 14.0) ** 2)

        readable_shots = sum(1 for s in shot_lengths if 2.0 <= s <= 11.5) / shot_count
        sfx_clarity = _gauss(sfx, 0.48, 0.22)
        readability_compliance = _clamp(
            0.52 * wpm_score + 0.30 * readable_shots + 0.18 * sfx_clarity,
            0.0,
            1.0,
        )

        # 3. Visual variety score: B-roll + map-to-ground balance + shot rhythm variation
        primary_ratio = 1.0 - broll - map_ratio
        mix_score = (
            0.36 * _gauss(broll, 0.36, 0.14)
            + 0.32 * _gauss(map_ratio, 0.22, 0.10)
            + 0.32 * _gauss(primary_ratio, 0.42, 0.15)
        )
        # Coefficient of variation of shot lengths: ideal ~0.28..0.48 (dynamic but not erratic)
        var_shot = sum((s - mean_shot) ** 2 for s in shot_lengths) / shot_count
        cv_shot = math.sqrt(var_shot) / max(1e-6, mean_shot)
        rhythm_score = _gauss(cv_shot, 0.36, 0.16)
        visual_variety_score = _clamp(0.62 * mix_score + 0.38 * rhythm_score, 0.0, 1.0)

        # 4. Narrative pacing coherence: high-tension moments get tighter shots, calm gets space
        tensions: list[float] = []
        inv_lengths: list[float] = []
        elapsed = 0.0
        for s in shot_lengths:
            pos = (elapsed + 0.5 * s) / body_s
            tensions.append(self._sample_tension(anchors, pos))
            inv_lengths.append(1.0 / max(1.0, s))
            elapsed += s

        mt = sum(tensions) / shot_count
        mi = sum(inv_lengths) / shot_count
        cov = sum((a - mt) * (b - mi) for a, b in zip(tensions, inv_lengths))
        st = math.sqrt(sum((a - mt) ** 2 for a in tensions))
        si = math.sqrt(sum((b - mi) ** 2 for b in inv_lengths))
        corr = cov / max(1e-9, st * si) if (st > 1e-6 and si > 1e-6) else 0.0
        tempo_band = _gauss(cuts_per_min, 12.5, 5.2)
        narrative_pacing_coherence = _clamp(
            0.58 * (0.5 + 0.5 * corr) + 0.42 * tempo_band,
            0.0,
            1.0,
        )

        objectives = {
            "retention_curve_score": retention_curve_score,
            "readability_compliance": readability_compliance,
            "visual_variety_score": visual_variety_score,
            "narrative_pacing_coherence": narrative_pacing_coherence,
        }
        scalar = self.weighted_scalar(objectives)

        tension_peak = max(anchors)
        return EvaluationResult(
            objectives=objectives,
            scalar_fitness=scalar,
            descriptor=(cuts_per_min, tension_peak),
            metrics={
                "cuts_per_min": cuts_per_min,
                "mean_shot_s": mean_shot,
                "caption_wpm": wpm,
                "tension_peak": tension_peak,
                "tension_pace_corr": corr,
            },
        )

    def describe_genome(self, genome: dict[str, Any], eval_res: EvaluationResult) -> str:
        return (
            f"Hook {genome['hook_duration_s']:.1f}s | {genome['shot_count']} shots "
            f"({eval_res.metrics['cuts_per_min']:.1f} cpm) | {genome['caption_wpm']:.0f} WPM | "
            f"B-roll {genome['broll_ratio']*100:.0f}% / Map {genome['map_to_ground_ratio']*100:.0f}%"
        )


# =============================================================================
# Registry Helper
# =============================================================================

DOMAIN_REGISTRY: dict[str, type[DomainAdapter]] = {
    VisualLookLBLDomain.name: VisualLookLBLDomain,
    PhonkAudioStemDomain.name: PhonkAudioStemDomain,
    NeuralShaderParamDomain.name: NeuralShaderParamDomain,
    StoryHarnessPacingDomain.name: StoryHarnessPacingDomain,
}


def create_domain(name: str, **kwargs: Any) -> DomainAdapter:
    if name not in DOMAIN_REGISTRY:
        raise KeyError(f"Unknown domain '{name}'. Available: {sorted(DOMAIN_REGISTRY)}")
    return DOMAIN_REGISTRY[name](**kwargs)
