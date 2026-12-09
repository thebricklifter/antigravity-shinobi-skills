# The Two-Fluid Mold Foundry Methodology (`V11D`)

> **End-to-End Computational CAD, Multi-State Physics Verification, Zero-Support FDM Slicing, Two-Fluid Silicone/GFRC Casting, and Interactive Visual Instruction Methodology**
>
> **Associated Antigravity Skills:**
> - [`two-fluid-mold-foundry`](../.agents/skills/two-fluid-mold-foundry/SKILL.md) — Parametric SDF CAD, `V11C/V11D` Spectral Null-Space QEM meshing, 3-piece orthogonal strip-away molds, buoyancy/mix/bundle CLIs, and 21 Foundry Laws.
> - [`architectural-solar-lighting`](../.agents/skills/architectural-solar-lighting/SKILL.md) — 5-layer exterior rainwater/condensation shedding, parabolic Matte-White integrating reflectors, zero-sliver stained-glass sizing, and winter solar power budgets.
> - [`webgl-cad-turntable-studio`](../.agents/skills/webgl-cad-turntable-studio/SKILL.md) — Zero-CDN WebGL2 360° exploded/flip turntables, headless `jsc-verify`, `2×`-SSAA binary `.stl` macro proof rasters, and `0 px`-error orthographic IKEA manual callout projection.

---

## 1. Core Thesis: Why Two-Fluid Casting?

Pouring wet cement or GFRC (`w/c = 0.32`) directly against rigid 3D-printed PLA/PETG fails for two fundamental physical reasons:
1. **Micro-Mechanical Layer Interlock:** Hydrating cement paste penetrates `0.15–0.20 mm` FDM layer valleys and cures into thousands of microscopic shear keys.
2. **Autogenous Curing Shrinkage (`~0.06%`):** As concrete cures, it contracts radially onto internal cores (`~500 lbf` collet grip on `0°` walls), seizing rigid plastic cores or cracking thin stone shells unless the mold is destroyed with a heat gun.

**The Two-Fluid Solution (`PLA → Shore 25A–30A Platinum Silicone → GFRC Concrete`):**
Liquid enters the tooling **twice**:
- **Fluid #1 (`Gen-1A` Outer Glove & `Gen-1B` Inner Core Boot):** 3D-printed PLA acts strictly as *"the mold for the silicone mold."* Flexible **Shore 25A–30A addition-cure platinum silicone** is cast around a filler-primed, wet-sanded (`220 → 400` grit) `01` Positive Master and around a monotonically tapered `07` Rigid Core Bridge.
- **Fluid #2 (`Gen-2` Concrete Pour):** The `01` Master is swapped out, and the cured outer silicone (`S_outer`) and core silicone (`S_core` + `07` Bridge) lock back inside the reused 3-piece rigid Mother Jacket (`02 + 03 + 04 + 05`). Wet fiber-reinforced concrete touches **`100%` platinum silicone** (`Dilate(Concrete, 4.0 mm) ∩ RigidPLA == 0`), with tapered rubber-to-rubber kiss-offs forming every window arch, drip kerf, weep slot, and cable port.

![4-Step Two-Fluid Mold Process](../examples/two-fluid-mold-foundry/docs/v3_minimal_mold_process.png)

---

## 2. System Pipeline & Multi-Skill Architecture

```mermaid
flowchart TD
    A["1. Architectural & Slicer Co-Design<br/>(Envelope, Viewer-Frame, Single-Kit M6)"] --> B["2. Analytical Vectorized SDF Synthesis<br/>(Parallel-Offset Vault + 3-Piece Strip-Away Molds)"]
    B --> C["3. Half-Integer Voxel Truth Grid<br/>(82/82 Zero-Clip + 8/8 Zero-Undercut + 91-Ray Wall Proof)"]
    C --> D["4. V11C Spectral Null-Space QEM Mesher<br/>(0 Folded Flaps, 0 Slivers, <10 µm Bore Circularity)"]
    D --> E["5. Zero-Support Prusa Bed Orientation<br/>(slicer-overhang-audit + stl-audit + bundle-audit)"]
    E --> F["6. Binary .STL Macro & Visual Proof<br/>(stl-macro-render + WebGL2 Fit Studio + IKEA PDF)"]
    F --> G["7. Workshop Print, Cradle Bench-Fit & Two-Fluid Pour<br/>(Filler-Prime 01 -> Silicone #1A/#1B -> GFRC #2)"]
```

| Lifecycle Stage | Primary Skill / Engine | Deterministic CLI / Proof Gate | Passing Criterion |
| :--- | :--- | :--- | :--- |
| **Shell & Optics** | `architectural-solar-lighting` | `solar_lighting_cli.py water-audit`, `glass-cut`, `solar-budget` | 5/5 water layers, `>= 14 mm` glass offcut (or `0` offcut), `>= 3` cloudy-night autonomy |
| **SDF & Meshing** | `two-fluid-mold-foundry` (`cad_engine.py`) | `82`-pair voxel check + `91`-angle vault ray trace + `stl-audit` | `0` clip voxels, `min_wall >= 16 mm`, `0` boundary/non-manifold edges, `0` slivers `> 15` |
| **Slicer Printability** | `two-fluid-mold-foundry` | `mold_foundry_cli.py slicer-overhang-audit` | `z_min == 0`, `bed_cm2 >= 8.0`, `Supports: None` across `100%` of mold STLs |
| **Buoyancy & Mix** | `two-fluid-mold-foundry` | `mold_foundry_cli.py buoyancy`, `mix-recipe` | `>= 50×` Archimedes bolt safety factor under `1.35×` vibrated concrete surge |
| **Bundle Quarantine** | `two-fluid-mold-foundry` (`V11D`) | `mold_foundry_cli.py bundle-audit` | `100%` version-tag match in filename + STL header, `0` V2/V3 SHA-256 cross-contamination |
| **3D Visual & Fit QA** | `webgl-cad-turntable-studio` + `sexy-jutsu` | `cad_studio_cli.py jsc-verify`, `stl-macro-render` | `CSP` clean, `JSC_VERIFY_OK`, `0` label overlaps, `0 px` leader-dot projection error |

---

## 3. Phase-by-Phase Engineering Methodology

### Phase 1: Architectural & Hardware Co-Design
1. **Viewer-Frame Coordinate Law (`+X` = Viewer-Left, `-X` = Viewer-Right):**
   - Fix CAD axes so `+Y` is the front architectural face, `-Y` is the wall-mount back, and `+Z` is vertical up.
   - A person standing in front of the mounted piece looking toward `-Y` has rightward vector $(-\hat{\mathbf{y}}) \times \hat{\mathbf{z}} = -\hat{\mathbf{x}}$. Therefore **Viewer-LEFT is `+X`** and **Viewer-RIGHT is `-X`**. Always assert asymmetric features (e.g. Left solar DC cord bay at `+X`, Right `M6` security lock at `-X`) directly on the voxel grid.
2. **True Euclidean Parallel-Offset Structural Vaults (Never Dual Independent Ellipses):**
   - When making a vaulted shell shallower (e.g. `Option 2A V3 Slim`: `98 mm → 78 mm` depth, `212 mm → 186 mm` width), shrinking outer and inner ellipses independently pinches the `45°` upper-right shoulder below `12 mm`.
   - Instead, compute the 1st-order Euclidean distance $\phi_{\text{vault}}(Y, Z)$ (`|\nabla\phi| \approx 1`) to the outer quarter-vault and define the inner ceiling as a true inward normal offset:
     $$\phi_{\text{in}}(Y, Z) = \phi_{\text{vault}}(\max(Y, 0), Z) + \bigl(t_{\text{wall}} - k \cdot \text{taper}(Y)\bigr)$$
   - Ray-verify wall thickness from the cavity origin across all `91` angles $\theta \in [0^\circ, 90^\circ]$ (`17.2–18.7 mm` uniform thickness on V3 Slim) while maintaining monotonic `-Y` core draft (`0` undercuts).
3. **`100%` Single-Kit `M6` Fastener Consolidation:**
   - Design every mold flange and final-product lock around **one standard `M6` assortment kit** (`8–35 mm` button-head hex bolts + `M6` hex nuts + flat washers; **skip split lock washers** against PLA so steel ends never gouge plastic):
     - **`4× M6 × 25 mm`** — Top Saddle hold-down (`16.1 mm` stack)
     - **`4× M6 × 30 mm`** — Baseplate-to-Wing bottom flange (`20.7 mm` stack)
     - **`4× M6 × 35 mm`** — Left/Right Wing centerline seam (`25.0 mm` stack)
     - **`2×` reused `M6 × 25/35 mm`** — Concrete demold jack-screws pushing off the `Y = -19 mm` Wing Saddle Towers
     - **`1× M6 × 16 mm` + Side-Loaded Captured `M6` Hex Nut** — Mold a recessed `Z = 10.5 mm` counterbore in the concrete underside and a side-entry hex-nut slot inside the slide-in PETG/ASA cartridge (`0` `M5` screws, `0` brass heat-set soldering irons).

![V3 Slim vs V2 Comparison & Uniform Parallel-Offset Vault Section](../examples/two-fluid-mold-foundry/docs/opt2a_v3_vs_v2_comparison_sheet.png)

---

### Phase 2: The 3-Piece Orthogonal Strip-Away Mold Topology

1. **Never Pull Cured Silicone Out of a Deep 1-Piece Cup:**
   - Split both the `Gen-1A` Outer Mother Box and `Gen-1B` Core Boot Mold into **3 orthogonal rigid PLA pieces**:
     1. **`Baseplate` (`02` / `08`):** Unbolts and drops straight away along `+Y` (`0` shear against vertical walls).
     2. **`Left Wing` (`03` / `09`) & `Right Wing` (`04` / `10`):** Unbolt across the `X = 0` seam and slide apart along `-X` and `+X` (`3°` exterior silicone taper).
     3. **Open-Air Peel:** With all rigid plastic stripped away first, the flexible Shore 25A–30A silicone peels effortlessly off the Master or cured concrete in open air (`0` vacuum lock, `0` torn rubber).
2. **Separate Registration (`45°` Cones) from Clamping (`M6` Bolts):**
   - Bolts in clearance holes (`Ø6.4 mm` for `M6`) have `±0.4 mm` slop, which creates seam flash if relied on for alignment.
   - Place **`4×` raised `45°` conical pins** on the Baseplate corners and **`4×` downward `45°` conical nibs** under the Master/Core Saddle ears (`0.8 mm` radial socket clearance on non-mating faces, line-to-line `45°` flank seating). Keep all `12× M6` clamping bolts strictly outside the wetted silicone/concrete boundary.
3. **Waterproof Side Nut Guards & Dual-Pin Benchtop Ejector Press:**
   - Whenever side nut windows (`Z = 46..60` & `108..122 mm`) are cut into the Wing Saddle Towers, wrap the inner silicone perimeter with `_saddle_waterproof_guard` (`>= 4.5 mm` solid PLA dam) so rising liquid silicone can never reach a bolt hole or nut slot.
   - Pair `02` Baseplate's `2×` stepped floor plugs (`05`) with a printed **Dual-Pin Ejector Press Tool (`06`)** (`stroke >= 2 × t_base`, zero central rib between pistons) so pressing the mold box down onto `06` pops both plugs evenly in 2 seconds without prying.

---

### Phase 3: Analytical SDF Composition & `V11C` Spectral Null-Space QEM (`cad_engine.py`)

1. **Analytical Chamfered Booleans & Stepped-Bore Countersinks:**
   - Compose solids as pure vectorized NumPy callables `fn(X, Y, Z)` using `_chamf_pair(d1, d2, c)` for `45°` chamfered edges.
   - On stepped cylindrical bores (e.g. `Ø42 / Ø34 mm` ejector seats), use independent `chamf_lo` and `chamf_hi` in `sdf_cyl_x/y/z`: set **`chamf = 0.0` at internal step shoulders** (preventing V-groove silicone rings that tear on demold) while keeping `0.8 mm × 45°` lead-in chamfers on exterior bolt mouths.
   - Maintain `>= 4.0 mm` overlap between unioned primitives whenever applying an outward shell clearance (`mold_pos + 0.55 mm`) so shrinking never pinches a union neck into a mid-air slicer slit.
2. **`V11C` Zero-Fold Meshing (`sdf_callable_to_smooth_mesh`):**
   - Extract topology on tight per-part AABBs (`pitch = 0.48–0.60 mm`) via 256-case Manifold Marching Cubes, snap vertices onto $\phi = 0$ with damped Newton-Raphson steps, and run **`qem_passes = 3` Spectral Null-Space QEM**:
     - Eigen-decomposes each vertex's normal covariance (`np.linalg.eigh`) into **planar** (`1` dominant eigenvalue), **ridge** (`2` eigenvalues $\implies$ projects strictly along the 1D crease null-space tangent), or **corner** (`3` eigenvalues).
     - Enforces a **single-owner ridge guard + 5-stage backtracking (`α ∈ {1.0, 0.5, 0.25, 0.1, 0.0}`)** that rejects any move flipping a face normal, creating a `> 120°` smooth-region crease, or exceeding aspect ratio `15`.
     - Result: **`0` boundary edges, `0` non-manifold edges, `0` folded flaps, and `< 10 µm` circular bore RMS**.

---

### Phase 4: Zero-Support FDM Slicer Orientation & Anti-Warp Physics

1. **Canonical Zero-Support Bed Rotations (`11/11` Mold STLs `Supports: None`):**
   - `01` Master & `07` Core Bridge: `R_bridge_down = Rx(+90°)` — wide flat ear-bridge on bed, arches/plug pointing UP, `3× Ø5.5 mm` vertical air-bleed chimneys self-supporting.
   - `02` Outer Baseplate, `06` Press Tool & `08` Core Baseplate: `R_base_2a = Rx(-90°)` — outer grooved face on bed, `4× 45°` alignment cones pointing UP.
   - `03`/`09` Left Wings (`Rx(180°) @ Ry(+90°)`) & `04`/`10` Right Wings (`Ry(+90°)`): **outer side wall flat on bed**, bed-level pull handles flat on PEI, `X = 0` seam facing UP, and all horizontal nut/wrench pockets closed toward `+Z_bed` with **`45°` Gothic gable roofs**.
   - `11` `20°` Tilt Wedge: `R_wedge_flat = Rx(-70°)` — sloped hypotenuse flat on the bed.
   - `12` Unibody Reflector Cartridge: `R_bridge_down = Rx(+90°)` — extend the curved parabolic reflector solid all the way down to the backplate (`Y = 3.8..y_refl`) so PrusaSlicer fills behind the reflector with fast `15–20%` Gyroid infill instead of bridging `120+ cm²` in mid-air!
2. **Staggered Thermal Stress-Relief Kerfs (`~31×` Lower Curling Moment):**
   - Long flat PLA plates curl off open-frame beds with bending moment $M \propto L^2$. Cutting `3.2 mm`-wide staggered anti-warp grooves (`4.4 mm` deep on `9.4 mm` plates, leaving `5.0 mm` solid waterproof inner mold wall) breaks `206 mm` spans into `< 40 mm` islands (`0` corner lift on `250 × 210 mm` PEI sheets).

---

### Phase 5: Physical Bench-Fit Diagnostics & Version Quarantine (`V11D` Field Laws)

Real-world workshop builds surfaced two critical human-factors failure modes between slicing and silicone pouring—now permanently guarded by **Law 21** and `mold_foundry_cli.py bundle-audit`:

1. **Cross-Version Desktop Quarantine (`bundle-audit` + 3-Number Pocket-Ruler Table):**
   - When iterating from a preserved baseline (`V2`: `212 × 98 × 168 mm`, Master `12.9 cm` deep) to a slimmer revision (`V3 Slim`: `186 × 78 × 168 mm`, Master `10.8 cm` deep), slicing `01` from the older folder while slicing `02–04` from the `V3` folder makes `01` (`117.1 mm` below ear) poke **`+11.1 mm`** straight through V3 `03` (`106.0 mm` shelf height)!
   - **Mandatory Rule:** Stamp the version tag (`_V3_`) into **every** print-in-order filename (`01_Print01_V3_...stl`) AND every 80-byte binary `.stl` header (`PrusaMK3 V3 Slim ...`), verify `0` SHA-256 overlap against prior versions via `mold_foundry_cli.py bundle-audit`, and include a **Pocket-Ruler Table (`cm`)** in the manual so any printed piece can be verified in 2 seconds before priming/sanding.
2. **Partial-Print Cantilever Droop vs. The 5-Second Flat-Cradle Bench Test:**
   - When a maker prints the first three files (`01` Master, `02` Baseplate, `03` Left Wing) before `04` (Right Wing) finishes, `03`'s Saddle Tower only supports the **outermost `13.7 mm` lip** of `01`'s `215 mm` width (`93%` cantilevered in mid-air), while a `9.3 mm` silicone cavity gap separates `01`'s left wall from `03`'s inner wall.
   - Resting `01` unbolted on `03` upright lets gravity tip `01` **`~7.5°` clockwise** until `01` touches `03`'s inner wall—swinging `01`'s unsupported right edge **`~12 mm` past the Baseplate plane** even on 100%-correct V3 parts!
   - **5-Second Flat-Cradle Bench Test:** Lay `03` **flat on its outer side wall** (as printed, like a cradle) so gravity pulls straight into the table (`0°` droop toward the base), stand `02` on its edge against `03`'s `2` bottom cones, and seat `01`'s Left ear `90°`-square into `03`'s Saddle notch—immediately revealing the true **`+9.7 mm` (`~3/8"`)** silicone floor gap!

![True-Scale V3 .STL Section Proof: Cantilever Droop on 03 Alone vs. Locked Level with +9.7 mm Gap](../examples/two-fluid-mold-foundry/docs/v3_cantilever_droop_vs_level.png)

---

### Phase 6: Zero-CDN WebGL2 Assembly Studios & `0 px`-Error IKEA Visual Manuals

1. **Prusa-Bed-to-Workbench Kinematic Fit Widgets (`v3_first3_parts_fit_widget.html`):**
   - Show makers *how parts move from the printer bed into the mold*: start `s = 0%` (`1 · Off Bed`) in the **exact PrusaSlicer print orientations** (`02` flat cones-up, `03` flat on outer wall, `01` flat on ear-bridge with arches UP), lift high along `+Z` before rotating (`03` stands `+90°` upright; `01` flips `180°` arches-DOWN matching curved-vault ends), and drop straight vertically along `-Z` onto the **Gold `45°` cones** with **Cyan `M6` bolts** sliding along their true axes (`<= 430px` inline `<agent-embed>`, verified headless via `cad_studio_cli.py jsc-verify --mode inline`).
2. **Exact Orthographic 3D-to-2D Callout Projection (`project_ortho`):**
   - Never hand-guess pixel `(x, y)` coordinates for leader dots on assembly diagrams. Project exact 3D CAD feature coordinates `(wx, wy, wz)` through the orthographic camera basis (`right`, `true_up`, `ortho_half_h`) so every callout dot lands with **`0.0 px` error** on its cone, bolt head, Saddle tower, or silicone gap, followed by mandatory multimodal visual inspection (`sexy-jutsu`).

![First 3 Printed Parts Visual Fit Strip](../examples/two-fluid-mold-foundry/docs/v3_first3_parts_fit_guide.png)

---

## 4. Complete Verification CLI Reference

```bash
# 1. Manifold, byte-length & SO(3) Prusa bed-fit audit
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py stl-audit \
  --stl-dir ./slicer_ready_opt2a_v3 --bed-mm 250,210,210 --output /tmp/v3_stl_audit.json

# 2. Zero-support slicer overhang & boolean-slit audit
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py slicer-overhang-audit \
  --stl-dir ./slicer_ready_opt2a_v3 --min-z-mm 6.5 --min-bed-cm2 8.0 --max-ceil-cm2 6.0 \
  --output /tmp/v3_overhang_audit.json

# 3. Version-tag, pocket-ruler table & SHA-256 cross-version quarantine audit (V11D)
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py bundle-audit \
  --bundle-dir ./desktop_export_v3 --version-tag V3 --forbid-dir ./desktop_export_print_order \
  --output /tmp/v3_bundle_audit.json

# 4. Archimedes buoyancy & exact silicone / GFRC batch weights
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py buoyancy \
  --master-submerged-cm3 2201.3 --master-total-cm3 2475.1 \
  --core-submerged-sil-cm3 970.4 --core-total-cm3 1168.0 \
  --core-submerged-conc-cm3 1054.8 --boot-silicone-cm3 466.5 \
  --infill-density 0.26 --clamp-force-n 2400 --output /tmp/v3_buoyancy.json

python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py mix-recipe \
  --units 1 --concrete-cm3 896.8 --outer-silicone-cm3 811.0 --core-silicone-cm3 466.5 \
  --pigment-pct 6.0 --output /tmp/v3_mix.json

# 5. Exterior 5-layer rainwater audit, stained-glass offcut check & winter solar budget
python3 .agents/skills/architectural-solar-lighting/scripts/solar_lighting_cli.py water-audit \
  --sill-slope-deg 22.0 --drip-kerf-width-mm 3.5 --drip-kerf-depth-mm 3.0 \
  --gutter-slope-deg 1.6 --rear-weep-count 3 --cord-recess-depth-mm 9.0 \
  --breathable-masonry-sealer true --output /tmp/v3_water.json

# 6. Headless JavaScriptCore WebGL2 & CSP inline-widget verification + 2x-SSAA binary .STL macro proof
python3 .agents/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py jsc-verify \
  --html ./v3_first3_parts_fit_widget.html --mode inline --output /tmp/jsc_fit.json
```
