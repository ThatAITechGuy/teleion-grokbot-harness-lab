# Basalt · neural material study

[Open interactive demo](Open.html) · [Preview](preview.png) · [Trained weights](weights.json) · [Evaluation](evaluation.json)

Choose **Both**, switch Render to **Channel error ×16**, and toggle the wet × heat correction. Return to Learned weights and move the light. Enable the right-half mask to compare against a dry control. Drag the stone to rotate its procedural features. The HTML file contains its own weights and shaders. It requires WebGL 2.

## What was trained

On December 27, 2026 I trained **basalt-response-v1** from scratch. The exported float32 JSON is pinned to SHA-256 `244ee25bdbe4df1a2fb801e5d28123115b71d5f814797671abd417f3d2df84b2` (see evaluation.json for the authoritative digest). No external checkpoint or copyrighted media was used. The purpose is to test localized parameter edits and combinations in a small shader.

The training generator creates 32,768 feature vectors, each labeled in four states by an authored procedural rule. Inputs are mineral mottling, vein strength, upward exposure, grain and local pooling. The network has a shared 16-unit ReLU layer. Four linear heads predict base RGB, roughness and emissive intensity. Adam trains the shared representation and heads together for 4,800 minibatches. The final heads are then refitted by least squares on frozen features.

For wetness w and heat h, the active output weights, including biases, are

```
B = Bdry + w (Bwet − Bdry) + h (Bhot − Bdry)
         + w h (Bboth − Bwet − Bhot + Bdry)
```

The final term was learned from paired examples. It captures how wetness modifies heat response. No optimizer runs in the browser. JavaScript blends 85 output parameters when the controls change. The fragment shader evaluates a 181-parameter network. The four-state package stores 436 parameters. The right-hand mask selects a separate set of material weights. It is a screen-space experiment. A game should use a mesh or world-space mask to keep an edit attached to an object.

## What the test establishes

Mean absolute error averages five raw linear channels across 8,192 additional feature samples generated with seed 991. Full wet and hot error falls from 0.033372 for additive edits to 0.003061 with the interaction term, a 90.8% reduction. The worst individual channel error remains 0.06865. The test holds out feature vectors only. The combined state was a training target. The reference formula was designed with bilinear state dependence, so this is a favorable case for this method. The scores come from the trainer before float32 export.

The GPU test used software WebGL in headless Chromium. The dry frame and a fully edited half-mask frame differed at zero protected pixels and 279,217 editable pixels in that viewport. This covers one pose and configuration. An earlier test exposed unmasked background glow and an unstable derivative at the silhouette. Applying the mask to the glow and computing derivatives before the silhouette branch fixed those issues. The shader still computes procedural noise, normals, glints, a stylized halo, light transport approximations and tone mapping analytically. It is neither a light simulator nor a network trained on measured stone.

## Reproduce

Use Python 3 with NumPy. The recorded run used NumPy 2.5.5. Rebuilding overwrites the weights and report, so copy the directory to preserve an exact baseline. The optional browser check expects the installed Chromium headless shell on this Mac.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 train.py
python3 build.py
python3 check.py
```

## Toward an engine test

1. Capture artist-approved material outputs on held-out meshes, weather sequences and cameras. Split by asset and sequence, not random pixels. Start with an ordinary material graph and a four-way texture blend as baselines.
2. Compare shared heads, an explicit weather-conditioned network and a baked lookup table. Check roughness limits, emission bounds, continuity at material boundaries, temporal shimmer and control on unaffected objects.
3. Profile frame-time percentiles, memory, shader compilation and fallback quality on the target device. This inexpensive reference formula can easily beat neural inference. Keep a neural approach only if it improves a measured production constraint.
4. Explore neural indirect lighting and volumetric reconstruction as separate experiments. Use engine depth, motion vectors and occlusion changes for temporal validation. Keep game events, collision, hit visibility and state authoritative in the engine.

## Research checked December 27, 2026

* [Adobe StableMaterials research](https://research.adobe.com/publication/stablematerials-enhancing-diversity-in-material-generation-via-semi-supervised-learning/) is an offline map-generation precedent. The [publisher's checkpoint files](https://huggingface.co/gvecchio/StableMaterials/tree/4d452731535bd5c74261d6645623a573326f6f36) include UNet and distilled variants. This is background, not an imported model. A paper date does not date the checkpoint.
* [NVIDIA neural appearance models](https://research.nvidia.com/labs/rtr/neural_appearance_models/) and the [RTXNTC SDK](https://github.com/NVIDIA-RTX/RTXNTC/blob/main/README.md) address learned appearance and texture decoding. The SDK describes compute costs and hardware support. This demo uses standard WebGL 2 instead.
* [Real-time neural radiance caching](https://research.nvidia.com/publication/2021-06_real-time-neural-radiance-caching-path-tracing/) covers learned bounce lighting. [Volumetric denoising](https://research.nvidia.com/labs/rtr/publication/hofmann2023jointdenoising/) covers temporal reconstruction. Neither was implemented here.
