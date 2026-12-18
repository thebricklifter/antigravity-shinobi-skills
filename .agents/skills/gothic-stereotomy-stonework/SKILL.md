---
name: gothic-stereotomy-stonework
description: >-
  Gothic architectural analysis, L'Art du Trait computational stone stereotomy (V7), York Minster
  V11 30-block / 109-port modular LEGO window & rib-vault decomposition (Early English Lancet,
  Geometrical, Curvilinear / 'Heart of Yorkshire', Perpendicular, and 12-spoke Rose Wheels),
  SE(3) quaternion/Rodrigues port-to-port autofit snapping (+60/+90/180 deg & 4-way vault loop
  closure), 3-Regime Pure-Masonry joint mechanics (100% solid 14-deg 6-Lobe Hexalith 'Torx' +
  2-Lobe Cycloidal Shrinkage-Float, glenoid-root limb tenons, and slender Ø1/4" V-joggles),
  4-point DLT projective homography photo rectification & overlay verification, 2D CST
  Rankine-Kupfer FEA joint simulation, and non-coplanar 3-ladder monument coursing. Trigger
  whenever analyzing Gothic tracery or stonework, decomposing cathedral/vault geometry into
  printable modular blocks, verifying 3D port-graph closure, rectifying tilted architectural
  photos, or invoking "/gothic-stereotomy-stonework", "/stereotomy", or "/gothic-stonework".
---

# Gothic Architecture & Computational Stone Stereotomy (`gothic-stereotomy-stonework`)

## Overview & Core Thesis

Turns historical Gothic cathedrals (*York Minster*, `c. 1225–1472`), carved arches, flying buttresses, ribbed vaults, and multi-foot limestone / AR-GFRC sculptures into **mathematically verified, modular cast-stone assembly systems** governed by four foundational principles:

1. **Pure Cast-Stone Masonry First (`Regime 1A / 1B`, Zero Redundant Coaxial Pins):**
   Whenever normal compression keeps eccentricity inside the **Middle-Third Kern** (`|M / F_n| <= min(w, d) / 3`) and course width is `>= 46 mm`, joints lock with **`0` metal pins** using **`100%` solid, un-cored `14°` `6-Lobe Hexalith ("Torx")` stone bosses** (plus a secondary `2-Lobe` Cycloidal Shrinkage-Float boss when multi-boss beds span Rigid courses). Cantilevered limbs cut at anatomical creases lock via deep `>= 18 mm` solid `6-Lobe` gravity-wedged glenoid tenons. Slender `< 46 mm` filigree tracery bars and tension-limited uplift ties use one universal slender **`Ø1/4"` (`6.35 mm`, `\$0.06/pin`)** stainless/fiberglass rod in **`8°` stubby gumdrops (`L/D <= 1.2`)** or **`12°` open U-troughs** inside `14°` self-centering Gothic V-joggles.
2. **Authentic 4-Order Tadcaster Limestone Slenderness (`1U = 60.0 mm` Modular Lattice):**
   Real Gothic mullions resist wind bending through **depth (`I_xx ~ w · d³`)** rather than chunky face width: deep concave *cavetto* chamfers + mid-chamfer roll beads taper flanks down to a razor-crisp `3.4–5.4 mm` frontal fillet nose, leaving **`80%–85%` of each bay open to stained glass**.
3. **Exact `SE(3)` Quaternion / Rodrigues Port-to-Port Autofit (`0` Overlaps, `0` Floating Stones):**
   Every modular stone block carries orthonormal port triads `(pos, normal, tangent)` and mason's mitre-plane clipping (`|X| <= 30 / 60 mm`). Incoming ports lock anti-parallel (`n_c -> -n_b`) with deterministic twist steps (`60°` Hexalith indexing, `90°` vault branching, `180°` ogee mirroring) and automatic inward *tas-de-charge* + `4`-way vault-boss loop closure (`pointed_arch_loop_closure_err_mm = 0.0005 mm` across all `9/9` architectural presets).
4. **4-Point DLT Projective Homography & `2048×2048` Chiaroscuro Verification:**
   Cathedral photographs are pitched upward and laterally skewed. Solving an exact 8-DOF planar projective homography `H` (`solve_perspective_coeffs` / DLT) aligns tilted photography and rectified `0°` elevations directly against extruded `3D` stone contours before accepting any architectural decomposition.

---

## Dependencies & Bundled Workspace Resources

- **Python 3.9+** with `numpy`; `scipy` for 2D CST FEA (`simulate_joint_physics.py`) & `1.70 mm` marching-cubes remeshing; `Pillow` (`PIL`) for 4-point DLT photo warping & proof plates.
- **Bundled Skill Modules:**
  - `resources/gothic_filigree_primitives.py`: 4-order Gothic *cavetto* + roll-bead profile SDF (`ORDER_PARAMS`) + vectorized 2D centerline curve distances (`dist2d_pointed_arch`, `dist2d_cubic_bezier`, `dist2d_trefoil_lancet_cusps`, `dist2d_multifoil_cusps`).
  - `resources/sdf_primitives.py`: Analytical-SDF stereotomy helpers (`twin_cut_pos`, `twin_cut_neg`, `sdf_double_dovetail_z`, `sdf_gable_coping_x`, `sdf_pointed_arch_xz`, `sdf_york_rose_relief_z`, multi-object `.obj + .mtl` exporter).
  - `scripts/gothic_stereotomy_cli.py`: Deterministic verification, joint prescription, homography, and binary `.STL` export CLI.
- **Companion Workspace Suites (`antigravity-shinobi-skills`):**
  - `two-fluid-mold-foundry`: Supplies `cad_engine.py` (`sdf_hexalith_torx_boss`, `sdf_cycloidal_float_boss`, `classify_joint_mechanical_regime`, `find_anatomical_appendage_neck`, `find_optimal_saddle_cut_z`) plus `stl-audit`, `kinematic-audit`, and `stereotomy-audit` — and turns any finalized Gothic block into physical Shore 25A Silicone + `w/c = 0.32` AR-GFRC concrete molds!
  - `webgl-cad-turntable-studio`: Supplies `jsc-verify` and `2×`-SSAA binary `.stl` macro proof rasters.
  - `examples/neo-masonry-stereotomy/`: Full `V7 + V11` Python engines, 4-point DLT homography plates, 2D CST FEA joint simulator, JSON reports, and `7` zero-CDN WebGL2 studios led by `studio/york_minster_lego_builder_3d.html`.

---

## Quick Start CLI (`gothic_stereotomy_cli.py`)

All subcommands require `--output <path.json>` and write structured JSON reports:

```bash
# 1. Audit the 30-block / 109-port V11 York Minster Modular LEGO catalog & SE(3) presets
python3 ~/.gemini/config/skills/gothic-stereotomy-stonework/scripts/gothic_stereotomy_cli.py catalog-audit \
  --studio-html examples/neo-masonry-stereotomy/studio/york_minster_lego_builder_3d.html \
  --output /tmp/gothic_catalog_audit.json

# 2. Run From-Scratch 3D Autofit & 4-Way Vault Loop-Closure Mechanics Test (headless JSC / Python fallback)
python3 ~/.gemini/config/skills/gothic-stereotomy-stonework/scripts/gothic_stereotomy_cli.py autofit-3d-audit \
  --studio-html examples/neo-masonry-stereotomy/studio/york_minster_lego_builder_3d.html \
  --output /tmp/gothic_autofit_audit.json

# 3. Prescribe V7 Pure-Masonry Joint Regime from first-principles section geometry & loads
python3 ~/.gemini/config/skills/gothic-stereotomy-stonework/scripts/gothic_stereotomy_cli.py joint-prescribe \
  --width-mm 60.0 --depth-mm 54.0 --normal-force-n 1200.0 --moment-nmm 8500.0 \
  --output /tmp/gothic_joint_rx.json

# 4. Verify 8-DOF 4-Point DLT Projective Homography Reprojection (< 1e-6 px residual)
python3 ~/.gemini/config/skills/gothic-stereotomy-stonework/scripts/gothic_stereotomy_cli.py homography-check \
  --demo-york-west \
  --output /tmp/gothic_homography.json

# 5. Export ready-to-slice closed 2-manifold binary .STLs directly from the embedded V11 catalog
python3 ~/.gemini/config/skills/gothic-stereotomy-stonework/scripts/gothic_stereotomy_cli.py export-catalog-stls \
  --studio-html examples/neo-masonry-stereotomy/studio/york_minster_lego_builder_3d.html \
  --codes YM-HRT-MOU,YM-OCU-6F,YM-VLT-02 \
  --out-dir /tmp/york_selected_stls \
  --output /tmp/york_stl_export.json
```

Verify exported STLs on a **Prusa MK4 (`250 × 210 × 220 mm`)** bed and inspect the interactive studio using companion CLIs:

```bash
python3 ~/.gemini/config/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py stl-audit \
  --stl-dir /tmp/york_selected_stls --bed-mm 250,210,220 --output /tmp/york_stl_audit.json

python3 ~/.gemini/config/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py jsc-verify \
  --html examples/neo-masonry-stereotomy/studio/york_minster_lego_builder_3d.html \
  --mode standalone --output /tmp/york_jsc_verify.json
```

---

## End-to-End Architectural Decomposition & Improvement Workflow

Follow this 6-stage loop whenever analyzing a new cathedral bay, traceried window, vault, or sculptural masonry structure:

1. **Photo Datum Rectification (`rectify_and_overlay_york_photos.py` / `homography-check`):**
   Pick 4 coplanar architectural datums on the photo (left/right sill corners + left/right arch-springing imposts), solve the exact $3 \times 3$ homography $\mathbf{H}$, and warp skewed photos into orthographic $(X, Z)$ elevation space so mullion pitches and arch centers are measured accurately.
2. **Centerline & 4-Order Profile Modeling (`gothic_filigree_primitives.py`):**
   Express mullions, sub-arches, ogee ribs, cusp foils, and radial Rose spokes as analytical 2D curves (`dist2d_*`), then wrap each order (`1` Hood-Mold → `4` Cusp Filigree) via `gothic_order_section_sdf` with unified `Y = 0` stained-glass rebates.
3. **Mitre Clipping & 3-Regime Port Prescription (`joint-prescribe` & `york_minster_lego_engine.py`):**
   Clip modular bay widths cleanly on `±30 mm` / `±60 mm` planes, place orthonormal `PortSpec` triads at every structural bed, and apply `classify_joint_mechanical_regime` + **Laws 1–2** (`14°` solid `6-Lobe Hexalith Torx`, `2-Lobe` Float, `Crémaillère` steps, or `Ø1/4"` V-joggles).
4. **Graph Closure & Multi-Branch Auditing (`catalog-audit`, `autofit-3d-audit`, `test_york_lego_chunin.py`):**
   Compile all presets via `se3_align_port_to_target` and verify `0` floating stones, `0` severe core overlaps, proper rotations ($\det R = +1$), `>= 6.0 mm` clearance on simultaneous `3-way` Y-forks and `5-way` *tas-de-charge* branches, and `< 0.25 mm` arch loop closure.
5. **Meshing & Physical Build Auditing (`stl-audit`, `stereotomy-audit`):**
   Extract `1.70 mm`–`0.65 mm` smooth manifolds with `SO(3)` `OBB <= [210, 220, 250] mm`, then verify thin-prong (`>= 32 mm`), FEA shear (`simulate_joint_physics.py`), and pin-count limits (`--max-pins 1`).
6. **Two-Fluid Silicone + AR-GFRC Mold Handoff (`/two-fluid-mold-foundry`):**
   Wrap finalized `YM-*` or custom sculptural stone blocks inside 3-piece orthogonal strip-away PLA mother molds (`Laws 1–29`) for **0-pin Shore 25A Silicone → w/c = 0.32 Matte/Limestone AR-GFRC** shop casting.

---

## Continuation Roadmap (Next Frontiers)

- **Lierne, Tierceron & Fan-Vault Conoid Extensions (`YM-VLT-05..08`):** Extend `york_minster_window_grammar_engine.py` on the `1U = 60.0 mm` lattice to support Perpendicular stellar rib intersections and pendant bosses with multi-port `SE(3)` loop closure.
- **Polygonal Apse & Chapter-House Octagon Bay Compiler:** Pair `30° / 45°` bevel jamb adapters (`YM-JMB-OCT`) with `chapter_house_vault` so `5`- and `7`-bay octagonal chapter houses snap together on the empty table in `0` manual edits.
- **Production Two-Fluid Silicone Mold Kits for Hero `YM-*` Stones:** Pass high-detail blocks (`YM-HRT-MOU`, `YM-OCU-6F`, `YM-ROS-30`, `YM-VLT-02`) directly into `/two-fluid-mold-foundry` to export ready-to-slice Prusa MK4 mother molds with `Law 28` zero-weep baseplates and `Law 29` `131.6°` Allen amphitheaters.

---

## References
- **All 9 Quantitative Laws & FEA Thresholds:** [GOTHIC_STEREOTOMY_LAWS.md](./references/GOTHIC_STEREOTOMY_LAWS.md)
- **Full `V11` + `V7` Protocol Docs:** `docs/YORK_MINSTER_MODULAR_LEGO_AND_HOMOGRAPHY_METHODOLOGY.md` & `docs/NEO_MASONRY_STEREOTOMY_PROTOCOL.md`
- **Operator & Prompt Playbook:** `docs/ANTIGRAVITY_GOTHIC_STONEWORK_OPERATOR_GUIDE.md`
