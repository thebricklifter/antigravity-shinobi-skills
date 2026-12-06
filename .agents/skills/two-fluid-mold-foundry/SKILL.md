---
name: two-fluid-mold-foundry
description: >-
  Designs, mathematically verifies, and generates silky-smooth Newton+QEM 2-manifold STLs for
  Two-Fluid (Shore 25A-30A Platinum Silicone + GFRC Concrete) molds, 3-piece orthogonal strip-away
  mother boxes, 6-DOF conical + external M6 clamping, dual-pin benchtop ejector press tools,
  zero-support Prusa MK3 (250x210x210 mm) anti-warp orientations, air-bleed chimneys, and
  anti-buoyancy bridges. Use whenever designing silicone molds from 3D prints, casting concrete/resin
  parts with internal cavities, auditing STL overhangs/topology, or preventing mold lock and PLA warp.
---

# Two-Fluid Silicone & Concrete Mold Foundry Engine (V11C Zero-Fold Smooth)

## Overview

Turns complex cast-concrete, plaster, or resin designs into **foolproof home-workshop fabrication kits** where liquid fills the system **twice** (**Fluid #1: Shore 25A–30A Platinum Silicone** inside 3D-printed *"molds for the mold"* $\rightarrow$ **Fluid #2: Fiber-Reinforced Concrete** inside `100%` silicone-isolated cavities) with **zero concrete touching PLA**, **zero mold breakage during demolding**, **zero core buoyancy float**, **`0.00 µm` Newton-snapped smooth circular bores & razor-crisp `45°` chamfers**, and **`Supports: None` overnight PLA printability** on open-frame beds like the **Prusa i3 MK3 (`250 × 210 × 210 mm`)**.

## Dependencies

- Python 3.9+ with `numpy` and `scipy` (`scipy.ndimage.binary_dilation`); `Pillow` optional for analytical-SDF proof plates.
- Companion skills:
  - `architectural-solar-lighting`: Exterior 5-layer rainwater shedding, parabolic white-reflector stained-glass optics, and solar budgeting.
  - `webgl-cad-turntable-studio`: Zero-CDN WebGL2 360° exploded fastener/indexing turntables, cross-section kinematic press sliders, and analytical-SDF + `.stl` macro proof plates.
  - `desktop-export`: Sandbox-smart staging of overnight slicer-ready `.stl` bundles to `~/Desktop`.
  - `sexy-jutsu`, `chunin-exam`, `anbu-black-ops`, `jiraiya`: Visual QA, boundary stress-testing, anti-cheat verification, and GitHub packaging.

## Quick Start

```bash
# 1. Audit binary STLs for closed 2-manifold topology & exact Prusa MK3 (250x210x210 mm) bed fit
python3 ~/.gemini/config/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py stl-audit \
  --stl-dir ./slicer_ready_opt2a \
  --bed-mm 250,210,210 \
  --output /tmp/stl_audit.json

# 2. Audit pre-oriented (Z=0) STLs for zero-support overhangs & boolean shrinkage slits
python3 ~/.gemini/config/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py slicer-overhang-audit \
  --stl-dir ./slicer_ready_opt2a \
  --min-z-mm 6.5 \
  --min-bed-cm2 8.0 \
  --max-ceil-cm2 5.0 \
  --output /tmp/overhang_audit.json

# 3. Compute Archimedes buoyancy uplift & 4x M6 hold-down safety factors across all 3 pours
python3 ~/.gemini/config/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py buoyancy \
  --master-submerged-cm3 3450 --master-total-cm3 3820 \
  --core-submerged-sil-cm3 1480 --core-total-cm3 1690 \
  --core-submerged-conc-cm3 1680 --boot-silicone-cm3 617 \
  --infill-density 0.26 --clamp-force-n 2400 \
  --output /tmp/buoyancy_report.json

# 4. Generate exact Shore 25A-30A silicone & low-w/c GFRC concrete + AR fiber batch weights
python3 ~/.gemini/config/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py mix-recipe \
  --units 1 --concrete-cm3 1241 \
  --outer-silicone-cm3 1066 --core-silicone-cm3 617 --pigment-pct 6.0 \
  --output /tmp/mix_recipe.json
```

## Utility Scripts ([mold_foundry_cli.py](./scripts/mold_foundry_cli.py) & [cad_engine.py](./resources/cad_engine.py))

Every CLI subcommand requires `--output <path.json>` and writes structured JSON to disk:
- **`stl-audit`**: Verifies binary STL byte count (`84 + 50*N`), `0` boundary edges, `0` non-manifold edges, `0` degenerate faces, positive volume, and `sorted(dims) <= sorted(bed_mm)`.
- **`slicer-overhang-audit`**: Verifies `z_min == 0`, first-layer bed contact `>= min_bed_cm2`, and horizontal mid-air ceiling area (`nz < -0.88` above `min_z_mm`) `<= max_ceil_cm2`—catching `+0.55 mm` boolean offset slits and flat wrench-pocket ceilings before overnight `Supports: None` printing.
- **`buoyancy`**: Computes net Archimedes float ($F_{\text{up}} = k_{\text{vib}}\rho_{\text{fluid}}gV_{\text{sub}} - W_{\text{self}}$) across Fluid #1A, Fluid #1B, and vibrated Fluid #2 (`1.35×` dynamic concrete surge).
- **`mix-recipe`**: Calculates 1:1 platinum silicone weights (`+8%` margin) and `w/c = 0.32` GFRC premix, iron oxide pigment, water, and `1.5%` chopped AR fiberglass weights (`+15%` margin).
- **`scaffold`**: Scaffolds a new project bundling [cad_engine.py](./resources/cad_engine.py) (`sdf_callable_to_smooth_mesh`, countersunk `sdf_cyl_x/y/z`, `swept_undercut_count`, `check_pairwise_disjoint`).

## The 15 Non-Negotiable Two-Fluid Mold Engineering Laws

See [TWO_FLUID_MOLD_LAWS.md](./references/TWO_FLUID_MOLD_LAWS.md) for full mathematical proofs:

1. **Zero Concrete-on-Plastic Contact (`Dilate(Concrete, 4.0 mm) & RigidPLA == 0`):** Wet concrete shrinks onto `0.2 mm` FDM layer lines and seizes permanently. Encapsulate concrete `100%` between `S_outer` and `S_core` silicone, with rubber-to-rubber `2.5°` tapered arch/port kiss-offs.
2. **3-Piece Orthogonal Strip-Away Molds (`Base + Left + Right` $\rightarrow$ Open-Air Peel):** Drop the Baseplate (`+Y`) first, slide the `3°`-drafted Left & Right Wings (`±X`) second, and peel the naked silicone glove in open air (`0` piston suction lock, `0` mold breakage).
3. **Swept-Volume Monotonicity & Air-Pop Core Release:** Rigid core bridges (`K_rigid`) must widen monotonically (`4.5°` taper) to their exit plane (`swept_undercut_count == 0`) and include a central `Ø8 mm` air/soapy-water vacuum-break port + `4× M6` jack-screw push-offs.
4. **6-DOF Conical Indexing + `100%` External `M6` Clamping:** Separate registration from clamping: use `8× 45°` self-centering conical pins/saddle nibs for zero-slop `X/Y/Z` alignment, and keep all `12× M6 × 35 mm` bolts (`4` base flange, `4` cross-seam, `4` Saddle anti-buoyancy hold-downs) strictly outside the fluid cavity (`0` thread leaks).
5. **Dual-Pin Benchtop Ejector Press Stand (`Stroke >= 2 × t_base`):** Never rely on poking flush floor plugs one at a time under a `12 lb` mold fighting `356 cm²` (`~80 lbf`) of flat silicone-to-PLA vacuum suction. Pair stepped hydrostatic plugs (`Ø40.4 / Ø32.6 mm` with **blind bench-side `45°` conical sockets** leaving `>= 4.4 mm` solid waterproof inner plastic) with a dedicated **Dual-Pin Ejector Press Tool** (`2× Ø28.4 mm` pistons + `45°` blind-feel conical pips) that breaks vacuum evenly and pops both plugs `+10 mm` out the top in one two-hand downward press!
6. **Sub-Micron Newton+QEM Smooth Iso-Meshing (`0.00 µm` Bore RMS):** Raw `1.0 mm` Marching Cubes produces jagged `45°` chamfers and octagonal bolt holes. Always extract STLs on tight per-part AABBs via `sdf_callable_to_smooth_mesh(pitch=0.48..0.65, qem_passes=2)` with countersunk `45°` hole lead-ins (`chamf=0.8`) and all-edge chamfered vaults.
7. **Zero-Support Outer-Wall-Down Wing Orientation & Gothic Wrench Pockets:** Orient wing molds **outer-wall-down** on the print bed with bed-level rim pull handles, and close every horizontal `M6` wrench/nut pocket upward toward `+Z_bed` with a **`45°` self-supporting gothic gable roof** so `100%` of mold parts print with `Supports: None`.
8. **Boolean Offset Slit Guard (`>= 4.0 mm` Union Overlap):** Shrinking `(A ∪ B) + 0.55` when `A` and `B` overlap by `< 1.1 mm` opens an empty horizontal layer slit in the slicer! Always overlap boolean union primitives by `>= 4.0 mm` and verify with `slicer-overhang-audit`.
9. **PLA Anti-Warp Kerfing & Skirt-Free Wide Bed Margin:** On open-frame `250 × 210 × 210 mm` beds, cut `3.0–3.2 mm` staggered thermal relief kerfs on non-wetted faces (`< 45 mm` islands), use `R = 8 mm` corners + `1.5 mm × 45°` bed chamfers, `20%` Gyroid infill, and disable skirt/brim (`Loops = 0`) on `234–239 mm`-wide parts.
10. **Inverted-Pocket `Ø5.5 mm` Air-Bleed Chimneys (Silicone Pour):** Any inverted pocket during face-down `Gen-1A` pouring traps an air dome unless vented straight upward by a vertical `Ø5.5 mm` chimney through the Master (`snip flush after cure`). Seal `Gen-1B` Core Boot baseplates `100%` solid with `Ø26 mm` pour spout + `Ø17 mm` air riser.
11. **`20°` Tilt-Wedge GFRC Pour & Low-`w/c` Pro Concrete Protocol:** Rest closed `Gen-2` molds on a `20°` printed tilt wedge so rising concrete poured into the lower slot sweeps `100%` of bubbles uphill out the upper crown riser under `45–60s` external orbital vibration. Dose `w/c = 0.32` + PCE superplasticizer (never extra water!), dry-blend `6%` iron oxide `2 min`, fold `1.5%` chopped AR glass fiber in the **final `45s` only**, cover `18–24h` wet-cure, and seal after `72h` dry with `Miracle Sealants 511`.
12. **Platinum Silicone Cure-Inhibition Quarantine:** Keep neutral/tin-cure caulk (`GE Silicone 2`), sulfur clay, and latex gloves strictly isolated from uncured platinum mold silicone; wear nitrile gloves only.

13. **V11C Spectral Null-Space QEM + Independent `chamf_lo / chamf_hi` Countersinks:** Standard QEM collapses opposing ridge faces into `>120°` folded flaps along thin rims, while symmetric cylinder end-chamfers create blind-counterbore undercuts. Always mesh via `sdf_callable_to_smooth_mesh(..., qem_passes=3)` (single-owner ridge projection + 5-stage backtracking guard -> `0` folded creases, `0` slivers `>15`) and set `chamf_hi=0.0` (or `chamf_lo=0.0`) on internal step shoulders in `sdf_cyl_x/y/z`.
14. **True Euclidean Parallel-Offset Structural Vaults & Viewer-Frame Parity:** When slimming curved shells, never pair independent outer and inner ellipses (which pinch thin near `45°` along the upper shoulder). Offset the outer Euclidean vault SDF directly inward ($\phi_{\text{in}} = \phi_{\text{out}} + t_{\text{wall}} - k\Delta y$) and ray-verify `min_thickness >= 16 mm` across `0°–90°`. Always verify **Viewer-Left vs. Viewer-Right** standing in front facing `+Y` (`+Z` up $\implies$ **Viewer-LEFT is `+X`**, Viewer-RIGHT is `-X`).
15. **Single-Kit Captured-`M6` Hardware Consolidation & Solid Infill-Backed Reflectors:** Eliminate orphan `M5` or extra-long jack bolts by molding side-entry captured `M6` hex-nut slots into slide-in cartridges (`1× M6 × 16 mm` lock) and tuning mold clamping webs (`16 mm` Saddle -> `M6×25`, `20.5 mm` Base -> `M6×30`, `25 mm` Seam -> `M6×35`) so `100%` of mold and sconce fasteners come from one standard `M6` assortment box. Extend internal parabolic reflector walls down to the backplate (`0` hollow air gap behind reflector) so slicers fill the core with fast `15–20%` Gyroid infill instead of bridging `120+ cm²` in mid-air.

## Common Mistakes

- **Trilinearly Interpolating Coarse Voxel Grids in Proof Renders:** Turns smooth holes into octagons visually even when the `.stl` is smooth—always sphere-trace exact analytical SDF callables and include a `3×` macro raster of the actual exported `.stl` triangles (see `webgl-cad-turntable-studio`).
- **Adding a Stiffening Rib Between Ejector Pistons Above the Base Slab:** Blocks `02_Mother_Baseplate` mid-stroke! Keep the space between twin ejector pistons strictly clear down to the base slab so `stroke >= 2 × t_base` completes cleanly.
- **Putting Gothic Wrench-Pocket Roofs on the `-Z_bed` Floor Instead of `+Z_bed` Ceiling:** Always trace `R_bed` (`Z_bed = ±X_cad` or `±Y_cad`) first so the `45°` gable closes toward `+Z_bed`.
