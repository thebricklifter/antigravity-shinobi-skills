---
name: two-fluid-mold-foundry
description: >-
  Designs, mathematically verifies, and generates silky-smooth Newton+QEM 2-manifold STLs for
  V12 Zero-Fold, Leak-Stop & Ergonomic Two-Fluid (Shore 25A-30A Platinum Silicone + GFRC Concrete)
  molds, 3-piece orthogonal strip-away mother boxes, dedicated >=24 mm wide-mouth split pour funnels
  & sight risers, R>=18 mm zero-corner-lift mouse-ear baseplates, round bead-and-cove labyrinth seals,
  10.55 mm gravity-cradled one-handed captive M6 hex-nut garages with full bolt pass-through,
  3D anastomosing Gothic & botanical vine-tracery space-frames (Law 25), dual-pin benchtop ejector
  press tools, and zero-support Prusa MK3 (250x210x210 mm) orientations. Use whenever designing
  silicone molds from 3D prints, casting concrete/resin parts with internal cavities or 3D branching
  tracery, auditing STL overhangs/ergonomics/seals, or preventing mold leaks, fastener spin, mold lock,
  and PLA corner warp.
---

# Two-Fluid Silicone & Concrete Mold Foundry Engine (V12 Zero-Fold, Leak-Stop & Ergonomic Foundry)

## Overview

Turns complex cast-concrete, plaster, or resin designs into **foolproof home-workshop fabrication kits** where liquid fills the system **twice** (**Fluid #1: Shore 25A–30A Platinum Silicone** inside 3D-printed *"molds for the mold"* $\rightarrow$ **Fluid #2: Fiber-Reinforced Concrete** inside `100%` silicone-isolated cavities) with **zero concrete touching PLA**, **zero mold breakage during demolding**, **zero core buoyancy float**, **zero seam flash/leaks**, **zero-force one-handed `M6` assembly**, **`0.00 µm` Newton-snapped smooth circular bores & razor-crisp `45°` chamfers**, and **`Supports: None` zero-corner-lift overnight PLA printability** on open-frame beds like the **Prusa i3 MK3 (`250 × 210 × 210 mm`)**.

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

# 5. Audit multi-part STLs for 16-pose swept real-world assembly collisions & mold-cheek undercuts
python3 ~/.gemini/config/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py kinematic-audit \
  --spec-json ./assembly_kinematic_manifest.json \
  --pitch 1.5 --sweep-mm 65.0 --poses 16 \
  --output /tmp/kinematic_audit.json

# 6. Run mesh-agnostic stereotomy gate (auto-discovers 3D seams, flags <32mm snap-prongs/wafers & pin bloat)
python3 ~/.gemini/config/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py stereotomy-audit \
  --blocks-dir ./models_stl/16_godzilla_3ft_mk4_blocks \
  --source-stl ./godzilla_scan.stl --target-height-mm 914.4 \
  --min-block-mm 95.0 --min-seam-diam-mm 48.0 --min-prong-diam-mm 32.0 --max-pins 1 \
  --output /tmp/stereotomy_audit.json

# 7. Audit print-in-order STL bundle for version tags, cm pocket-ruler dims & 0 SHA-256 cross-version mixups
python3 ~/.gemini/config/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py bundle-audit \
  --bundle-dir ./desktop_export_v4 --version-tag V4 --forbid-dir ./desktop_export_v3 \
  --output /tmp/v4_bundle_audit.json

# 8. Audit V12 pour funnels, baseplate corner anti-lift (+ STL 4-quadrant contact), bead-and-cove seals & captive M6 garages
python3 ~/.gemini/config/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py ergonomics-audit \
  --spec-json ./v12_ergonomics_manifest.json \
  --output /tmp/v12_ergonomics_audit.json
```

## Utility Scripts ([mold_foundry_cli.py](./scripts/mold_foundry_cli.py) & [cad_engine.py](./resources/cad_engine.py))

Every CLI subcommand requires `--output <path.json>` and writes structured JSON to disk:
- **`stl-audit`**: Verifies binary STL byte count (`84 + 50*N`), `0` boundary edges, `0` non-manifold edges, `0` degenerate faces, positive volume, and exact SO(3) **3D Print-Bed Oriented Bounding Box (`obb_sorted_dims_mm <= sorted(bed_mm)`)** as well as `aabb_sorted_dims_mm`.
- **`slicer-overhang-audit`**: Verifies `z_min == 0`, first-layer bed contact `>= min_bed_cm2`, and horizontal mid-air ceiling area (`nz < -0.88` above `min_z_mm`) `<= max_ceil_cm2`—catching `+0.55 mm` boolean offset slits and flat wrench-pocket ceilings before overnight `Supports: None` printing.
- **`buoyancy`**: Computes net Archimedes float ($F_{\text{up}} = k_{\text{vib}}\rho_{\text{fluid}}gV_{\text{sub}} - W_{\text{self}}$) across Fluid #1A, Fluid #1B, and vibrated Fluid #2 (`1.35×` dynamic concrete surge).
- **`mix-recipe`**: Calculates 1:1 platinum silicone weights (`+8%` margin) and `w/c = 0.32` GFRC premix, iron oxide pigment, water, and `1.5%` chopped AR fiberglass weights (`+15%` margin).
- **`kinematic-audit`**: Voxelizes closed 2-manifold `.stl` assemblies via exact Z-ray parity and checks (a) **16-pose swept rigid-body assembly trajectories** (`0` interpenetrating core voxels along `escape_vec` from `sweep_mm` to `0.0 mm`, catching loop-closer jams, pin-wall clipping, and blind-mortise lockups) and (b) **per-cheek silicone/mother-mold demold undercut monotonicity** (`0` trapped undercut voxels along declared mold pull axes).
- **`stereotomy-audit`**: Mesh-agnostic Master-Mason Anti-Snap, Volume-Conservation & Pure-Masonry Gatekeeper (`0` caller-supplied seam hints!). Discovers every physical inter-block seam via 3D dilation (`dilate(B_i) & dilate(B_j)`), flags any severed `< 32 mm` thin jaw/claw prong or wafer block, checks `sum(vol) >= 88%` of source scan, and enforces `--max-pins` to prevent redundant pin bloat.
- **`bundle-audit`**: Verifies version-tag parity across filenames and 80-byte binary `.stl` headers, emits a `cm` pocket-ruler table (`dims_mm` + `pocket_ruler_cm`), and enforces `0` SHA-256 overlap against `--forbid-dir`.
- **`ergonomics-audit` (`V12`)**: Deterministic 4-gate ergonomic, anti-lift & leak-stop verifier reading `--spec-json`:
  1. **Dedicated Pour-In Funnel Gate (`pour_funnels`):** Every pour stage (`Gen-1A`, `Gen-1B`, `Gen-2`) has `min(w, d) >= 24.0 mm`, `w * d >= 1200.0 mm²`, `funnel_wall_draft_deg >= 35.0`, and opposite air-vent/sight riser (`riser_area_mm2 >= 250.0` or `chimney_count >= 3`).
  2. **Baseplate Corner Anti-Lift Gate (`baseplates`):** Verifies `outer_corner_radius_mm >= 16.0`, `mouse_ear_diam_mm >= 20.0`, `0.40 <= mouse_ear_height_mm <= 0.85`, `through_edge_kerfs == true`, `diagonal_corner_kerfs == true`, and when `stl_path` exists on disk, clips actual binary `.stl` first-layer triangles (`z_min == 0`, `z_max_tri <= 0.12 mm`) to verify `>= 4.0 cm²` PEI bed contact in every one of the 4 outer corner quadrants (`|x - x_mid| > 0.25 * span_x` and `|y - y_mid| > 0.25 * span_y`).
  3. **Round Bead-and-Cove Labyrinth Seal Gate (`interlocking_seams`):** Verifies `wing_x0_seam` and `base_to_wing_perimeter` declare `bead_radius_mm >= 1.2`, `bead_height_mm >= 1.0`, `clamping_land_gap_mm <= 0.15`, radial slip `0.20 <= (cove_radius_mm - bead_radius_mm) <= 0.45`, and crest headroom `0.20 <= (cove_depth_mm - bead_height_mm) <= 0.50` (`0` forcing, `0` bottoming-out).
      4. **Zero-Force Gravity-Cradled Captive `M6` Nut & Bolt-Action Screw Trench Gate (`captive_nuts`, `V12.2`):** Verifies every `M6` station (`saddle_x4`, `base_flange_x4`, `wing_seam_x4`, `cartridge_lock_x1`) has `10.30 <= across_flats_mm <= 10.65` (`10.42–10.55 mm` snug finger drop, `< 11.10 mm` hex anti-spin), `5.50 <= slot_thickness_mm <= 6.60`, `entry_funnel_chamfer_mm >= 1.5`, `finger_reach_depth_mm <= 14.0`, `closed_bottom_floor == true` (and `axial_push_bearing_floor == true` directly opposing screw push so the nut can never fall in!), `backstop_eccentricity_mm <= 0.35` (positive V-cradle/shoulder stop preventing inward push-past), `bolt_passthrough_headroom_mm >= 6.0`, self-piloting bolt bores (`6.50 <= bolt_bore_diam_mm <= 6.90`, `bolt_lead_in_chamfer_mm >= 1.2`), AND whenever a screw enters via a recessed wall/seam pocket (`screw_entry_mode == "recessed_trench"`), enforces **`screw_loading_trench_length_mm >= bolt_length_mm + bolt_head_height_mm + 4.0`** (`0°` straight drop-in bolt-action loading with zero screw bending!).
- **`scaffold`**: Scaffolds a new project bundling [cad_engine.py](./resources/cad_engine.py) (`sdf_callable_to_smooth_mesh`, `sdf_mouse_ear_disc_y`, `sdf_captive_hex_nut_pocket`, `sdf_quadratic_bezier_rib`, `sdf_smooth_vine_blend`, `detect_trapped_air_maxima_3d`, `sdf_drafted_cone_socket`, `sdf_open_u_trough`, `sdf_hexalith_torx_boss`, `sdf_cycloidal_float_boss`, `sdf_stepped_cremaillere_bed`, `compute_min_obb_dims`, `find_anatomical_appendage_neck`, `find_optimal_saddle_cut_z`, `classify_joint_mechanical_regime`, `audit_sculptural_split_methodology`, `swept_undercut_count`, `check_pairwise_disjoint`, `verify_swept_assembly_trajectory`).

## The 25 Non-Negotiable Two-Fluid Mold & Mold-Native Neo-Masonry Laws

See [TWO_FLUID_MOLD_LAWS.md](./references/TWO_FLUID_MOLD_LAWS.md) for full mathematical proofs:

1. **Zero Concrete-on-Plastic Contact (`Dilate(Concrete, 4.0 mm) & RigidPLA == 0`):** Wet concrete shrinks onto `0.2 mm` FDM layer lines and seizes permanently. Encapsulate concrete `100%` between `S_outer` and `S_core` silicone, with rubber-to-rubber `2.5°` tapered arch/port kiss-offs.
2. **3-Piece Orthogonal Strip-Away Molds (`Base + Left + Right` $\rightarrow$ Open-Air Peel):** Drop the Baseplate (`+Y`) first, slide the `3°`-drafted Left & Right Wings (`±X`) second, and peel the naked silicone glove in open air (`0` piston suction lock, `0` mold breakage).
3. **Swept-Volume Monotonicity & Air-Pop Core Release:** Rigid core bridges (`K_rigid`) must widen monotonically (`4.5°` taper) to their exit plane (`swept_undercut_count == 0`) and include a central `Ø8 mm` air/soapy-water vacuum-break port + `4× M6` jack-screw push-offs.
4. **6-DOF Conical Indexing + `100%` External `M6` Clamping:** Separate registration from clamping: use `8× 45°` self-centering conical pins/saddle nibs for zero-slop `X/Y/Z` alignment, and keep all `12× M6 × 35 mm` bolts (`4` base flange, `4` cross-seam, `4` Saddle anti-buoyancy hold-downs) strictly outside the fluid cavity (`0` thread leaks).
5. **Dual-Pin Benchtop Ejector Press Stand (`Stroke >= 2 × t_base`):** Never rely on poking flush floor plugs one at a time under a `12 lb` mold fighting `356 cm²` (`~80 lbf`) of flat silicone-to-PLA vacuum suction. Pair stepped hydrostatic plugs (`Ø40.4 / Ø32.6 mm` with **blind bench-side `45°` conical sockets** leaving `>= 4.4 mm` solid waterproof inner plastic) with a dedicated **Dual-Pin Ejector Press Tool** (`2× Ø28.4 mm` pistons + `45°` blind-feel conical pips) that breaks vacuum evenly and pops both plugs `+10 mm` out the top in one two-hand downward press!
6. **Sub-Micron Newton+QEM Smooth Iso-Meshing (`0.00 µm` Bore RMS):** Raw `1.0 mm` Marching Cubes produces jagged `45°` chamfers and octagonal bolt holes. Always extract STLs on tight per-part AABBs via `sdf_callable_to_smooth_mesh(pitch=0.48..0.65, qem_passes=2)` with countersunk `45°` hole lead-ins (`chamf=0.8`) and all-edge chamfered vaults.
7. **Zero-Support Outer-Wall-Down Wing Orientation & Gothic Wrench Pockets:** Orient wing molds **outer-wall-down** on the print bed with bed-level rim pull handles, and close every horizontal `M6` wrench/nut pocket upward toward `+Z_bed` with a **`45°` self-supporting gothic gable roof** so `100%` of mold parts print with `Supports: None`.
8. **Boolean Offset Slit Guard (`>= 4.0 mm` Union Overlap):** Shrinking `(A ∪ B) + 0.55` when `A` and `B` overlap by `< 1.1 mm` opens an empty horizontal layer slit in the slicer! Always overlap boolean union primitives by `>= 4.0 mm` and verify with `slicer-overhang-audit`.
9. **PLA Anti-Warp Kerfing & Skirt-Free Wide Bed Margin:** On open-frame `250 × 210 × 210 mm` beds, cut `3.0–3.2 mm` staggered thermal relief kerfs on non-wetted faces (`< 45 mm` islands), pair wide baseplates with Law 23 `R >= 18 mm` corners + built-in `0.60 mm` mouse-ears + diagonal corner-isolation kerfs, `20%` Gyroid infill, and disable skirt/brim (`Loops = 0`) on `234–239 mm`-wide parts.
10. **Inverted-Pocket `Ø5.5 mm` Air-Bleed Chimneys (Silicone Pour):** Any inverted pocket during face-down `Gen-1A` pouring traps an air dome unless vented straight upward by a vertical `Ø5.5 mm` chimney through the Master (`snip flush after cure`). Seal `Gen-1B` Core Boot baseplates `100%` solid with a dedicated wide-mouth pour funnel + opposite sight air riser (Law 22).
11. **`20°` Tilt-Wedge GFRC Pour & Low-`w/c` Pro Concrete Protocol:** Rest closed `Gen-2` molds on a `20°` printed tilt wedge so rising concrete poured into the lower wide-mouth funnel sweeps `100%` of bubbles uphill out the upper crown sight riser under `45–60s` external orbital vibration. Dose `w/c = 0.32` + PCE superplasticizer (never extra water!), dry-blend `6%` iron oxide `2 min`, fold `1.5%` chopped AR glass fiber in the **final `45s` only**, cover `18–24h` wet-cure, and seal after `72h` dry with `Miracle Sealants 511`.
12. **Platinum Silicone Cure-Inhibition Quarantine:** Keep neutral/tin-cure caulk (`GE Silicone 2`), sulfur clay, and latex gloves strictly isolated from uncured platinum mold silicone; wear nitrile gloves only.
13. **V11C Spectral Null-Space QEM + Independent `chamf_lo / chamf_hi` Countersinks:** Standard QEM collapses opposing ridge faces into `>120°` folded flaps along thin rims, while symmetric cylinder end-chamfers create blind-counterbore undercuts. Always mesh via `sdf_callable_to_smooth_mesh(..., qem_passes=3)` (single-owner ridge projection + 5-stage backtracking guard -> `0` folded creases, `0` slivers `>15`) and set `chamf_hi=0.0` (or `chamf_lo=0.0`) on internal step shoulders in `sdf_cyl_x/y/z`.
14. **True Euclidean Parallel-Offset Structural Vaults & Viewer-Frame Parity:** When slimming curved shells, never pair independent outer and inner ellipses (which pinch thin near `45°` along the upper shoulder). Offset the outer Euclidean vault SDF directly inward ($\phi_{\text{in}} = \phi_{\text{out}} + t_{\text{wall}} - k\Delta y$) and ray-verify `min_thickness >= 16 mm` across `0°–90°`. Always verify **Viewer-Left vs. Viewer-Right** standing in front facing `+Y` (`+Z` up $\implies$ **Viewer-LEFT is `+X`**, Viewer-RIGHT is `-X`).
15. **Single-Kit Captured-`M6` Hardware Consolidation & Solid Infill-Backed Reflectors:** Eliminate orphan `M5` or extra-long jack bolts by molding side-entry captured `M6` hex-nut garages into slide-in cartridges (`1× M6 × 16 mm` lock) and tuning mold clamping webs (`16 mm` Saddle -> `M6×25`, `20.5 mm` Base -> `M6×30`, `25 mm` Seam -> `M6×35`) so `100%` of mold and sconce fasteners come from one standard `M6` assortment box. Extend internal parabolic reflector walls down to the backplate (`0` hollow air gap behind reflector) so slicers fill the core with fast `15–20%` Gyroid infill instead of bridging `120+ cm²` in mid-air.
16. **Mandatory 16-Pose Swept Assembly & Mold-Strip Kinematic Gate (`verify_swept_assembly_trajectory` + `kinematic-audit`):** Static `t = 0` disjointness (`check_pairwise_disjoint`) does **not** prove parts can physically assemble or demold! Every mold-making and precast construction workflow MUST run a `>= 16`-pose swept trajectory audit (`s in [60..0 mm]` along each part's real rigid-body insertion vector `escape_vec`) plus per-cheek `swept_undercut_count == 0` before exporting STLs or animations. Never animate a part translating through solid walls, pins, or overhanging stone lips.
17. **Zero `0°` Straight Cylindrical Channels in Cast Concrete (`>= 8°` Stubby Gumdrop Sockets `L/D <= 1.2` + `>= 12°` Open U-Troughs):** Hydrating `w/c = 0.32` GFRC shrinks radially (`~0.06%`), clamping onto `0°` cylindrical cores like a collet (`~500 lbf` friction) and ripping skinny Shore 25A silicone fingers (`L/D > 2.5`). **Never** mold `0°` straight cylindrical tunnels in concrete:
    - For short indexing/pin sockets: use `sdf_drafted_cone_socket(..., draft_deg=8.0)` (`depth <= 18 mm`, `L/D <= 1.2`, `3 mm` rounded AR-fiber tip). An `8°` taper (`tan 8° = 0.141` = `235×` curing shrinkage) breaks `100%` of surface grip within `0.2 mm` of silicone peel while clutching a soft-sleeved `3/8"` rod at the tip.
    - For long ties, keeper bars, cable chases, or drainage ducts (`L/D > 1.2`): convert closed bores into positively-drafted **open-surface channels** via `sdf_open_u_trough(..., draft_deg=12.0)` on a bed/rear face sealed by the adjacent course or coping (`0` internal mandrels, `0` sacrificial tubing, instant open-air peel).
18. **Anatomical-Root Mortise-and-Tenon + Non-Coplanar Multi-Altitude 3D Stereotomy (`find_anatomical_appendage_neck`, `compute_min_obb_dims`, `stereotomy-audit`):** Never slice organic 3D monuments into global flat horizontal Z-pancakes or evaluate diagonal limbs in naive world-axis AABB:
    - **Isolate Appendages at Their True Anatomical Root (`Zero Chest/Shoulder Strip`):** Cut cantilevered arms, raised limbs, and upturned tails perpendicular to their skeletal bone axis right where the center of the appendage meets the trunk (`find_anatomical_appendage_neck`), maximizing circular root diameter ($D$) and section modulus ($\propto D^3$) with **zero thin strip of chest or shoulder** attached, and verify print-bed fit in exact 3D SO(3) **Oriented Bounding Box (`compute_min_obb_dims`)**.
    - **Zero Open-Mouth / Prong Cuts (`max_inscribed_seam_diam >= 48 mm`, `min_prong_diam >= 32 mm`):** Route neck joints as sub-mandibular throat saddles (`find_optimal_saddle_cut_z`) completely below open jaws, verified mesh-agnostically by `mold_foundry_cli.py stereotomy-audit`.
    - **Non-Coplanar Multi-Altitude Trunk Courses (`3D Interlocking Ashlar`):** Stagger Left Ventral, Right Ventral, and Posterior Dorsal Spine blocks at **independent, non-coplanar Z-altitudes** (`landing rear seams in natural dorsal fin canyons while keeping shoulder-girdle socket blocks unbroken!`) so every block bridges across its neighbor's horizontal seam in 3D shear.
19. **Pure-Masonry Middle-Third Kern & Deep-Tenon Law — Zero Redundant Coaxial Pins (`classify_joint_mechanical_regime`):** Solid AR-GFRC (`45+ MPa` compression, `9.5 MPa` shear, `21 MPa` MOR) with **100% solid, un-cored `14°`-drafted `6-Lobe Hexalith ("Torx")` stone bosses** (`11–13 mm` on courses, **`20–24 mm` deep upward-outward gravity-wedged tenons** on glenoid/tail limb sockets), `2-Lobe` Shrinkage-Float bosses, and vertical `Queue d'Aronde` splines ALREADY provides `> 13 kN` lateral shear, `> 80×` cantilever flexural safety factor, and `60°` rotational anti-twist with **`0` loose metal pins**! Never core a hole down the middle of a gravity-clamped or deep-mortised `Torx` stone boss for a redundant thick dowel (which weakens the stone boss by `18–30%`).
20. **Slender Universal `Ø1/4"` (`6.35 mm`) Rod Strictly for Tension-Limited Concrete:** Standardize `100%` of auxiliary reinforcement across the entire neo-masonry system to **one slender off-the-shelf SKU: `Ø1/4"` (`6.35 mm`) 316SS or pultruded fiberglass rod (`\$0.06/pin`)** inside `8°` stubby gumdrops or `12°` open U-troughs, deployed **strictly** when `classify_joint_mechanical_regime` proves concrete alone is tension-limited: (a) slender `< 48 mm` Gothic window tracery mullions, (b) un-mortised eccentric architectural cantilevers/corbels, and (c) internal cast-in-place tensile rebar inside `< 25 mm` thin sculpted extremities (such as open roaring jaws).
21. **Version-Tagged Print-In-Order Bundles, `bundle-audit` SHA-256 Quarantine & Partial-Print Flat-Cradle Bench Test (`V11D`):**
    - **Cross-Version Slicer Quarantine:** Stamp the explicit version tag (`_V3_`, `_V4_`) into **every** print-in-order filename AND every 80-byte binary `.stl` header, verify `0` SHA-256 overlap against prior versions via `mold_foundry_cli.py bundle-audit`, and publish a `cm` **Pocket-Ruler Verification Table** in the manual.
    - **5-Second Flat-Cradle Bench Test:** When checking `01 + 02 + 03` before `04` finishes printing, lay `03` **flat on its outer side wall** (as printed) so gravity pulls perpendicular to the mold axis (`0°` cantilever droop), stand `02` against `03`'s `2` bottom cones, and seat `01`'s Left ear `90°`-square into `03`'s Saddle notch to verify the true `+9.7 mm` silicone floor gap.
22. **Mandatory Unpinched Cascade Funnels (Silicone) & Wide-Aperture Chunky-Concrete Hoppers (`V12.1`):**
    - **Never Pour Down `< 12 mm` Wall Cracks or Drop a Pinching Front Skirt Alongside the Inner Insert:** Pouring viscous Shore 25A–30A silicone (`3,000–8,000 cP`) or chunky AR-fiber GFRC mortar down narrow gaps fouls clamping lands and traps air, while dropping a front funnel skirt down alongside the suspended Master/Core pinches the funnel exit throat (`< 3 mm`) and binds on `±0.8 mm` FDM assembly tolerances.
    - **Unpinched Insert-Deck Stop Law (`Pass-4 Cascade Architecture`):** Prefer **1-piece seamless lift-off cascade funnels** (`0` `X = 0` split-seam inside the bowl!) seated over a handle-free empty wall section:
      1. **Stop the front splash lip right on top of the inner Master/Core deck** (with a `0.8–1.0 mm` overhanging drip edge) so the Master/Core's own bare vertical wall forms the front guide below the deck — keeping the funnel exit wide open (`>= 16–25 mm` internal throat, `0` pinch!).
      2. Seal the back and sides `100%` via a **`6.5–8.0 mm`-deep internal back waterfall apron** + **full-height left/right side containment dams** + **`12 mm` chamfered outer back-hook** (`±1.2 mm` forgiving slip clearances).
    - **Chunky Concrete Wide-Aperture Hopper Rule (`Gen-2` GFRC / Coarse Mortar):** Because concrete contains coarse sand/aggregate and `12–19 mm` chopped AR glass fibers, every `Gen-2` concrete pour stage (`fluid_type: "concrete"`) MUST provide a scoop/trowel-friendly **Wide Concrete Hopper Funnel** (`min(mouth_dims_mm) >= 50.0 mm`, `mouth_area >= 5000.0 mm²`, **`exit_throat_width_mm >= 18.0–25.0 mm`** feeding into the widest vault section with `50–60°` slick chute ramps covering any flat rubber shelves, stopping `>= 10 mm` above the finished concrete screed line!).
    - **Mandatory Ventilation (`ergonomics-audit`):** Pair every funnel with an opposite air-vent / sight riser (`riser_area_mm2 >= 250.0 mm²` or `chimney_count >= 3`) plus **countersunk `Ø6.0–6.5 mm` vertical air-bleed risers** piercing any horizontal Saddle ceiling (`4×` vents on `07`).
23. **Zero-Corner-Lift Baseplates with `R >= 18 mm` Corners + Built-In `0.60 mm` Mouse-Ears + Diagonal Corner-Isolation Kerfs (`V12`):**
    - **Eliminate Biaxial Corner Peel:** Wide PLA baseplates (`200–240 mm`) with sharp or `R = 8 mm` corners and closed-perimeter kerfs curl `0.4–1.2 mm` off open-frame PEI beds, ruining bottom-flange flatness and inviting silicone leaks.
    - **5-Part Anti-Lift Gate (`ergonomics-audit`):** Design every wide baseplate with **`outer_corner_radius_mm >= 18.0 mm`** (`>= 16.0 mm` audit floor), built-in sacrificial corner **mouse-ears** (**`mouse_ear_diam_mm >= 22.0 mm`** [`>= 20.0 mm` floor], **`mouse_ear_height_mm = 0.60 mm`** [`[0.40, 0.85] mm`, `3` layers at `0.20 mm`]), **through-edge anti-warp kerfs** (`through_edge_kerfs == true` breaking perimeter hoop tension), **`45°` diagonal corner-isolation kerfs** (`diagonal_corner_kerfs == true` decoupling corner bolt bosses from central slab shrinkage), and **`>= 4.0 cm²` verified binary-`.stl` first-layer PEI bed contact** (`z_min == 0`, `z_max_tri <= 0.12 mm`) in all 4 outer corner quadrants (`|x - x_mid| > 0.25 * span_x` and `|y - y_mid| > 0.25 * span_y`).
24. **Round Bead-and-Cove Labyrinth Seals + `10.55 mm` Zero-Force Gravity-Cradled Captive `M6` Hex-Nut Pockets (`V12`):**
    - **Round Bead-and-Cove Labyrinth Seam (`Zero Flash, Zero Bottoming-Out`):** Replace flat butt seams on `wing_x0_seam` and `base_to_wing_perimeter` with a rounded tongue-and-groove labyrinth outboard of the wetted cavity: **`bead_radius_mm >= 1.2`** (nominal `1.50 mm`), **`bead_height_mm >= 1.0`** (nominal `1.20 mm`), **`clamping_land_gap_mm <= 0.15`**, radial slip clearance **`0.20 <= (cove_radius_mm - bead_radius_mm) <= 0.45 mm`** (nominal `+0.30 mm`), and crest headroom **`0.20 <= (cove_depth_mm - bead_height_mm) <= 0.50 mm`** (nominal `+0.30 mm`). Flat lands clamp dead-tight first (`0` bead bottoming-out) while the `180°` capillary labyrinth arrests seepage.
    - **Zero-Force, Zero-Fall-In Captive `M6` Hex Cradles + `0°` Bolt-Action Screw Loading Trenches (`V12.2`):** Every `M6` nut station (`saddle_x4`, `base_flange_x4`, `wing_seam_x4`, `cartridge_lock_x1`) MUST use a shallow side-entry hex garage (**`finger_reach_depth_mm <= 14.0 mm`**, **`entry_funnel_chamfer_mm >= 1.5 mm`**, across-flats **`10.42–10.55 mm`** [CLI gate `[10.30, 10.65] mm`, strictly `< 11.10 mm` so `11.55 mm` hex corners lock rotation `100%` one-handed!], **`5.50 <= slot_thickness_mm <= 6.60 mm`**) equipped with:
      1. **Solid Axial Push-Bearing Floor (`closed_bottom_floor == true`, `axial_push_bearing_floor == true`) + `<= 0.35 mm` Concentric V-Cradle Backstop (`backstop_eccentricity_mm <= 0.35`):** Pushing on the screw MUST press the `10.0 mm` nut directly against a solid horizontal/normal floor surrounding the `Ø6.7–6.8 mm` bore (never an oversized cavern or open mold cutout where the nut falls in!), while a true `120°` hex V-cradle or `45°` V-shoulder stops the nut dead-on the bolt axis (`<= 0.35 mm` eccentricity, `0` gable-roof corner clipping, `0` inward push-past!).
      2. **Sill Outside Nut Corner (`0.00°` Cocking):** Place the `0.65–0.95 mm` retention sill completely outside the seated nut's `5.774 mm` across-corners tip (`reach >= 9.0–10.0 mm`) so the nut sits `0.00°` dead-flat on its floor, with dual `±Y` sills when sub-assemblies are flipped upside-down on the bench.
      3. **`0°` Bolt-Action Screw Loading Trench (`screw_loading_trench_length_mm >= bolt_length_mm + bolt_head_height_mm + 4.0`):** Never ask the user to angle or "bend" a rigid `30–40 mm` steel screw into a short `< 25 mm` recessed wall cutout! Whenever a screw enters from a recessed flange/seam pocket (`screw_entry_mode: "recessed_trench"`), make the open loading trench along the bolt axis at least **`L_shank + H_head + 4.0 mm`** long (e.g. `>= 45–47 mm` for an `M6 × 35 mm` cap screw `35 + 6 = 41 mm`) so the entire screw drops in `100%` flat (`0°` tilt) and slides straight into the `Ø6.7–6.8 mm` (`>= 1.2 mm` countersunk) bore with `>= 6.0 mm` bolt pass-through headroom behind the nut!
25. **3D Anastomosing Vine & Tracery Space-Frames: Bottom-Up U-Tube Siphon Pouring, Node-Fillet AR-Fiber Flow, Collapsible Bladder Cores & Keyed Loop-Unlinking Seams (`V12 North-Star`):**
    - **Bottom-Up U-Tube Down-Sprue Siphon Pouring + Crown Air-Bleed Risers (`detect_trapped_air_maxima_3d`):** Top-pouring into diverging-and-reconnecting 3D branches (`high-genus g >> 1` Gothic/botanical space-frames) traps air domes and weak cold-weld knit lines where descending streams collide. Always feed slurry down an external **U-Tube Down-Sprue** into the lowest manifold (`z = z_min`) so all 3D branches merge **from below** with a single rising meniscus, and vent every local 3D arch crown (`detect_trapped_air_maxima_3d` -> `0` unvented maxima) with `Ø4.5–6.0 mm` vertical/uphill air-bleed risers.
    - **Minimum Rib Section & `C¹` Organic Node Fillets (`sdf_quadratic_bezier_rib` + `sdf_smooth_vine_blend`):** Size 3D ribs to **`D_rib >= 14–16 mm`** for un-reinforced AR-GFRC (`12 mm` fibers) or **`10–14 mm`** with a continuous internal `Ø2.5–3.2 mm` `316SS` / basalt wire skeleton, and fillet every 3D bifurcation and reconnection via `sdf_smooth_vine_blend(d1, d2, k_fillet >= 0.6 * D_rib)` so chopped fibers flow smoothly around nodes without dry bridging or re-entrant shrinkage cracks.
    - **Collapsible Hollow Bladder Cores (`Keystone Plug` + Shore 20A–25A Hollow Boot):** When a 3D vine cage surrounds an object or lantern chamber whose neck opening is narrower than its belly, cast `S_core` as a `5–7 mm`-wall **hollow Shore 20A–25A silicone bladder** supported internally during pouring by a removable multi-piece **Keystone Plug**, kissing off `360°` against `S_outer` across tapered window membranes. Withdrawing the Keystone Plug lets the bladder collapse inward and pull effortlessly through the narrow neck.
    - **Keyed Zig-Zag Silicone Scalpel Seams Inside N-Sector Bead-and-Cove Mother Petals:** Unlink topological loops (`g >> 1`) without prying fragile green ribs by splitting the rigid Mother Shell into `N` **Bead-and-Cove Petals** and parting `S_outer` along hidden-meridian **keyed V-chevron scalpel seams** that lock back together flash-free under petal clamp preload.

## Common Mistakes

- **Pouring Silicone or GFRC Down Narrow `< 12 mm` Mold Cracks:** Fouls bolt lands and traps air domes—always route `Gen-1A`, `Gen-1B`, and `Gen-2` pours through dedicated `>= 24 mm` (`>= 1200 mm²`) funnels with opposite sight risers (`ergonomics-audit`).
- **Stopping Baseplate Anti-Warp Kerfs Short of the Outer Edge:** Leaves a continuous shrinking PLA "picture frame" that peels corners off PEI—always cut kerfs completely through the outer edge, add `45°` corner-isolation kerfs, `R >= 18 mm` corners, and `0.60 mm` built-in mouse-ears.
- **Designing Line-to-Line (`0.00 mm` Clearance) Tongue-and-Groove Beads, Interference Nut Nubs, or Blind Bolt Dead-Ends:** Line-to-line beads bottom out on FDM elephant-foot/layer ridges and hold flat lands open (`leaks!`), `< 10.30 mm` press-fit nut slots or interference bumps require pliers, missing bottom floors let nuts fall through, and `< 6.0 mm` bolt tunnels bottom the bolt tip out and jack the nut upward. Always maintain `+0.20..+0.45 mm` radial slip / `+0.20..+0.50 mm` crest headroom on round beads and `10.55 mm` (`10.45–10.60 mm`) gravity-cradled captive `M6` pockets with `closed_bottom_floor: true`, `0.80–0.95 mm` retention sill, and `>= 6.0 mm` bolt pass-through headroom.
- **Trilinearly Interpolating Coarse Voxel Grids in Proof Renders:** Turns smooth holes into octagons visually even when the `.stl` is smooth—always sphere-trace exact analytical SDF callables and include a `3×` macro raster of the actual exported `.stl` triangles (see `webgl-cad-turntable-studio`).
- **Adding a Stiffening Rib Between Ejector Pistons Above the Base Slab:** Blocks `02_Mother_Baseplate` mid-stroke! Keep the space between twin ejector pistons strictly clear down to the base slab so `stroke >= 2 × t_base` completes cleanly.
- **Putting Gothic Wrench-Pocket Roofs on the `-Z_bed` Floor Instead of `+Z_bed` Ceiling:** Always trace `R_bed` (`Z_bed = ±X_cad` or `±Y_cad`) first so the `45°` gable closes toward `+Z_bed`.
