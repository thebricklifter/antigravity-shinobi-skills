---
name: webgl-cad-turntable-studio
description: >-
  Builds, verifies, and renders CSP-safe zero-CDN WebGL2 3D CAD studios, inline <=430px
  auto-rotating 360-degree exploded fastener/indexing turntables, cross-section fluid-fill and
  kinematic press-stroke widgets, to-scale 3D printer build-plate grids, analytical-SDF sphere-traced
  proof plates, and zoomed binary .STL triangle macro inspections. Use whenever showing 3D parts
  in grids, exploded assemblies, mechanical indexing/clamping pins, mold fills, or CAD smooth proofs.
---

# Zero-CDN WebGL2 CAD Turntable & Analytical Proof Studio

## Overview

Delivers **zero-dependency, CSP-compliant interactive 3D CAD experiences** directly inside Antigravity chat (`<agent-embed>` inline widgets `<= 430px` tall) or standalone multi-tab engineering studios—where external 3D CDNs (`Three.js`, `Babylon.js`, `model-viewer`) are blocked by CSP—paired with **infinite-precision analytical-SDF NumPy sphere-tracing** and **actual exported `.STL` macro rasterization** so neither interactive views nor static proof plates ever suffer from low-poly voxel-grid faceting.

## Dependencies

- Python 3.9+ with `numpy` and `Pillow` (for `stl-macro-render`); macOS `JavaScriptCore` (`jsc`) for headless WebGL2 HTML verification.
- Companion skills:
  - `generative_ui`: Mandatory layout, CSS token (`var(--foreground)`, `var(--card-border)`), `themechange`, and `<= 450px` inline height rules.
  - `two-fluid-mold-foundry`: Supplies watertight 256-case SDF solids, `45°` conical indexing pins, and `.stl` exports.
  - `sexy-jutsu`: Multimodal visual inspection of every rendered PNG plate and macro zoom.

## Quick Start

```bash
# 1. Headless-verify a WebGL2 HTML studio or inline <=430px turntable widget via macOS JavaScriptCore + CSP/height audit
python3 ~/.gemini/config/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py jsc-verify \
  --html ./opt2a_exploded_turntable_widget.html \
  --mode inline \
  --output /tmp/jsc_turntable_audit.json

# 2. Render a 2x-SSAA Z-buffered macro inspection PNG directly from an exported binary .STL file
python3 ~/.gemini/config/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py stl-macro-render \
  --stl ./02_Gen1A_Outer_Mother_Baseplate.stl \
  --eye="-58,-118,48" --target="-67,-46,6" --ortho-half-h 28.0 \
  --png-out /tmp/stl_hole_macro.png \
  --output /tmp/stl_macro_report.json

# 3. Validate WebGL2 assembly animation trajectories & rotational lobe symmetry stops before shipping
python3 ~/.gemini/config/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py kinematic-manifest-check \
  --manifest-json ./animation_manifest.json \
  --output /tmp/animation_kinematics.json
```

## Utility Scripts ([cad_studio_cli.py](./scripts/cad_studio_cli.py))

Every subcommand requires `--output <path.json>` and writes structured JSON diagnostics:
- **`jsc-verify`**: Audits an `.html` file for: (a) **CSP cleanliness** (zero disallowed external `<script src>` CDNs; only `https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js` permitted), (b) **Inline height safety** (`--mode inline` forbids `100vh`/`h-screen` and verifies explicit canvas height `<= 390px` so total widget height stays `<= 450px`), and (c) **Runtime WebGL2 execution** inside macOS `JavaScriptCore` (`jsc`) with a mocked WebGL2 context!
- **`stl-macro-render`**: Rasterizes actual binary `.stl` triangles with `2×` supersampled antialiasing so you can visually prove hole circularity (`0.00 µm` bore RMS) and `45°` chamfer smoothness directly on the file the user will slice.
- **`kinematic-manifest-check`**: Validates WebGL2 exploded/assembly animation manifests so animated parts never phase through solid stone/mold walls, pins never translate sideways through sockets, and rotational indexing bosses only claim stop angles divisible by `360° / n_lobes`.

## Core CAD Visualization, Kinematic & Turntable Architecture Laws

See [WEBGL2_SDF_PATTERNS.md](./references/WEBGL2_SDF_PATTERNS.md) for drop-in GLSL ES 3.00 shaders & Newton MC code:

1. **Never Interpolate Coarse 3D Voxel Grids in Proof Renders:** Trilinearly interpolating a `1.35 mm` 3D array turns `Ø6.4 mm` M6 holes into octagons! In Python PNG plates, evaluate the **exact vectorized analytical SDF callables** `fn(px, py, pz)` at every sphere-trace step (`0.78 × d` conservative step for `45°` chamfered booleans + `5`-step bisection + `0.08 mm` central-difference normals), and pair with a zoomed `stl-macro-render` inset of the exported `.stl` file.
2. **2-Pass Analytical Newton-Raphson Snap in Browser WebGL2:** After 256-case Marching Cubes extraction on tight per-part AABBs (`pitch = 1.4–2.4 mm`) in JS, run `2` damped Newton steps (`px -= 0.82 * f / |∇f|² * gx`) and evaluate analytical SDF gradients (`eh = 0.14 mm`) for `a_nrm` so WebGL2 holes and chamfers render CNC-smooth at `60 fps` using `OES_element_index_uint`.
3. **Color-Coded 6-DOF Indexing & Fastener Turntables (`Close 0% ↔ Explode 100%`):** When asked how an assembly indexes or holds together, render an auto-rotating 360° inline `<agent-embed>` widget (`<= 430px` tall, `<body class="bg-transparent ... p-0 m-0">`, single compact control bar) displaying **Gold `45°` conical indexing pins/nibs** and **Cyan `M6` clamping bolts** suspended along their true insertion axes, with a `Close/Explode` slider down to `0%` so the user watches every pin and bolt seat home while orbiting!
4. **Procedural Section Hatching & Kinematic Press/Fluid Sliders:** In GLSL ES 3.00, clip cross-sections via `if (v_worldPos.x > 0.0) discard;` (or `v_worldPos.y < 0.0` through ejector centerlines) and shade `!gl_FrontFacing` backfaces with diagonal sine-stripe hatching (`step(0.0, sin((p.x+p.y+p.z)*1.8))`) so solid wall thickness, `Ø5.5 mm` air chimneys, and dual-pin ejector strokes (`0 → 19.5 mm`) read like an engineering textbook.
5. **Exact Rotation-Order Parity Between Python Slicer Export & WebGL2 Bed Grid:** In column-major WebGL matrices, Python `Rx(a) @ Ry(b)` corresponds to `mat4Mul(mat4RotX(a), mat4RotY(b))`—never reverse multiplication order, or outer-wall-down wing orientations will flip `90°` on the rendered `250 × 210 mm` PEI build plate!
6. **Swept Kinematic Truth in Every Exploded / Assembly Animation (`0` Ghost Clipping):** Never invent arbitrary outward radial `explode_vec` directions for visual flair if a part would clip through a tenon, pin, or overhanging lip along `pos(s) = s * explode_vec`! Every WebGL2 assembly/demold animation MUST mirror the 16-pose swept-verified CAD sequence (`verify_swept_assembly_trajectory` + `kinematic-manifest-check`), animating parts sequentially along their physically unobstructed insertion/peel vectors and checking `angle_deg % (360 / n_lobes) == 0` on any indexed boss.

7. **Prusa-Bed-to-Workbench `Off-Bed → Flip → Click` Kinematics & Exact `project_ortho` 2D Callouts:**
   - When showing how printed mold parts fit together (`v3_first3_parts_fit_widget.html`), start `s = 0%` (`1 · Off Bed`) in the **exact PrusaSlicer `Z_bed = 0` print poses** (`02` flat cones-up, `03` flat on outer wall, `01` flat on ear-bridge with arches UP), lift along `+Z` completely clear of neighboring parts before rotating (`03` stands `+90°` upright; `01` flips `180°` arches-DOWN matching curved-vault ends), and translate straight down `-Z` onto the **Gold `45°` cones** with **Cyan `M6` bolts** sliding along their true axes.
   - In static orthographic assembly sheets (`render_v3_first3_fit_guide.py`), project 3D world feature coordinates `(wx, wy, wz)` through the exact orthographic camera basis (`project_ortho`) so every leader dot lands with **`0.0 px` error** on its physical target.

8. **Full Mating-Seal, Bolt-Action Trench & Captive-Nut Fidelity in Exploded Studios (`Zero Box-Proxy Omissions`):**
   - Never simplify away `360°` baseplate-to-wing or `X = 0` wing-seam **round bead-and-cove labyrinth seals**, **`0°` bolt-action screw-loading trenches**, or **`120°` solid-floor captive `M6` hex-nut V-cradles** into smooth box proxies inside interactive WebGL2 exploded studios! Omitting functional seals or nut garages in a visual twin misleads pre-print engineering reviews into flagging false-positive CAD defects. Always evaluate the real bead/cove/trench/hex-garage SDF primitives in JS (at `pitch <= 1.25 mm` on clamping halves) and render exploding **Gold `M6` hex nuts** alongside **Cyan cap-headed `M6` bolts** sliding along their true side-slot and axial trajectories.
9. **Single-Chunk (`<= 45 KB`) Inline Base64 Wrappers & Post-Write Byte-Exact Diff Gate (`Anti-Haplography Law`):**
   - Autoregressive LLM emission of multi-chunk (`> 46 KB`) high-entropy base64 strings is vulnerable to 4-character token haplography (deleting 3 decoded bytes and shifting downstream VP8/WebP partition offsets, causing diagonal `16×16` macroblock shear) or repeated-character duplication (`'99' -> '999'`, shifting downstream bits by `+6` bits and corrupting chroma residuals).
   - Keep inline base64 HTML image wrappers **strictly `< 45 KB`** (`1` `read_file` chunk, e.g. `q = 78–82` WebP at `880–920 px` width) AND immediately verify **`sha256(artifact_html) == sha256(staged_html)`** + full **`PIL.Image.open(BytesIO(b64decode(...))).load()`** (`0` truncated/corrupt bytes) right after `write_file`, patching any single-line token drift via `edit_file` before presenting the artifact!

## Common Mistakes

- **Wrapping Inline `<agent-embed>` Widgets in Outer Card Boxes or `100vh`:** `100vh`/`h-screen` collapses iframe height to a sliver, and `> 450px` clips/scrolls on mobile—use a single `~36px` top toolbar + `356–370px` canvas (`~415px` total).
- **Drawing Transparent Silicone Before Opaque Cores Without Depth Mask Split:** Always draw opaque solids (`alpha >= 0.99`) first with `gl.depthMask(true)` and `CULL_FACE` off, then draw translucent silicone/glass (`alpha < 0.99`) second with `gl.depthMask(false)` and `cullFace(gl.BACK)`.
- **Replacing Mating Grooves or Captive Nut Pockets with Simplified Box Proxies in WebGL2 Studios:** Causes false-alarm pre-print regressions—always include the real `360°` & `X = 0` bead/cove seals, bolt-action trenches, captive hex pockets, and exploding Gold `M6` nuts + Cyan bolts in the browser SDF.
- **Writing `> 46 KB` Multi-Chunk Base64 Image HTML Wrappers Without a Post-Write SHA-256 / `PIL.load()` Check:** Single-token base64 deletions or character repeats corrupt VP8/WebP macroblock partitions silently—keep inline wrappers `< 45 KB` and assert byte-for-byte identity against the staged file after `write_file`.
