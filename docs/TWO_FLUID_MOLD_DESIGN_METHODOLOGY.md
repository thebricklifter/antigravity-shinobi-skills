# The Two-Fluid Mold Foundry Methodology (`V12.5` — Complete 29-Law Specification)

> **End-to-End Computational CAD, Multi-State Physics Verification, Zero-Support & Zero-Corner-Lift FDM Slicing, Leak-Stop Labyrinth Tooling, One-Handed Captive `M6` Ergonomics, Two-Fluid Silicone/GFRC Casting, and Interactive Visual Instruction Methodology**
>
> **Associated Antigravity Skills:**
> - [`two-fluid-mold-foundry`](../.agents/skills/two-fluid-mold-foundry/SKILL.md) — Parametric SDF CAD, `V11C` Spectral Null-Space QEM meshing, 3-piece orthogonal strip-away molds, `V12` wide-mouth `40–45°` laminar pour funnels & Saddle vents, corner anti-lift mouse-ear baseplates, round bead-and-cove labyrinth seals, `10.55 mm` gravity-cradled one-handed captive `M6` hex garages with full bolt pass-through, `Law 25` 3D anastomosing vine-tracery space-frames, `ergonomics-audit` / `bundle-audit` / `buoyancy` / `mix-recipe` CLIs, and **29 Non-Negotiable Foundry Laws (`V12.5`)**.
> - [`architectural-solar-lighting`](../.agents/skills/architectural-solar-lighting/SKILL.md) — 5-layer exterior rainwater/condensation shedding, parabolic Matte-White integrating reflectors, zero-sliver stained-glass sizing, and winter solar power budgets.
> - [`webgl-cad-turntable-studio`](../.agents/skills/webgl-cad-turntable-studio/SKILL.md) — Zero-CDN WebGL2 360° exploded/flip turntables, headless `jsc-verify`, `2×`-SSAA binary `.stl` macro proof rasters, and `0 px`-error orthographic IKEA manual callout projection.

> 🚀 **New User / New Device Quickstart & Ready-to-Slice `.STL`s:**
> - **[Operator Quickstart & Antigravity Co-Engineering Guide (`ANTIGRAVITY_CONCRETE_FOUNDRY_OPERATOR_GUIDE.md`)](ANTIGRAVITY_CONCRETE_FOUNDRY_OPERATOR_GUIDE.md)** — 60-second setup, exact prompts to operate Antigravity like our live studio, PrusaSlicer settings, and shop-floor silicone/GFRC pouring manual.
> - **[Grand-Scheme Assembly Atlas & All `23` Ready-to-Slice `.STL` Runs (`../examples/two-fluid-mold-foundry/stl_runs/README.md`)](../examples/two-fluid-mold-foundry/stl_runs/README.md)** — Wave 1 (`01–06 + Pass-4 06B`), Wave 2 (`01–11_Batch2` with stamped IDs), and Fastener/Seal R&D coupons.

---

## 1. Core Thesis: Why Two-Fluid Casting?

Pouring wet cement or GFRC (`w/c = 0.32`) directly against rigid 3D-printed PLA/PETG fails for two fundamental physical reasons:
1. **Micro-Mechanical Layer Interlock:** Hydrating cement paste penetrates `0.15–0.20 mm` FDM layer valleys and cures into thousands of microscopic shear keys.
2. **Autogenous Curing Shrinkage (`~0.06%`):** As concrete cures, it contracts radially onto internal cores (`~500 lbf` collet grip on `0°` walls), seizing rigid plastic cores or cracking thin stone shells unless the mold is destroyed with a heat gun.

**The Two-Fluid Solution (`PLA → Shore 25A–30A Platinum Silicone → GFRC Concrete`):**
Liquid enters the tooling **twice**:
- **Fluid #1 (`Gen-1A` Outer Glove & `Gen-1B` Inner Core Boot):** 3D-printed PLA acts strictly as *"the mold for the silicone mold."* Flexible **Shore 25A–30A addition-cure platinum silicone** is cast through dedicated `>= 24 mm` wide-mouth funnels around a filler-primed, wet-sanded (`220 → 400` grit) `01` Positive Master and around a monotonically tapered `07` Rigid Core Bridge until rising visibly in opposite sight risers.
- **Fluid #2 (`Gen-2` Concrete Pour):** The `01` Master is swapped out, and the cured outer silicone (`S_outer`) and core silicone (`S_core` + `07` Bridge) lock back inside the reused 3-piece rigid Mother Jacket (`02 + 03 + 04 + 05`). Wet fiber-reinforced concrete touches **`100%` platinum silicone** (`Dilate(Concrete, 4.0 mm) ∩ RigidPLA == 0`), with tapered rubber-to-rubber kiss-offs forming every window arch, drip kerf, weep slot, and cable port.

![4-Step Two-Fluid Mold Process](../examples/two-fluid-mold-foundry/docs/v3_minimal_mold_process.png)

---

## 2. System Pipeline & Multi-Skill Architecture

```mermaid
flowchart TD
    A["1. Architectural, Slicer & Ergonomic Co-Design<br/>(Envelope, Viewer-Frame, Single-Kit Captive M6)"] --> B["2. Analytical Vectorized SDF Synthesis<br/>(Parallel-Offset Vault + Funnels + Bead-and-Cove Seals)"]
    B --> C["3. Half-Integer Voxel Truth Grid<br/>(Zero-Clip + Zero-Undercut + 91-Ray Wall Proof)"]
    C --> D["4. V11C Spectral Null-Space QEM Mesher<br/>(0 Folded Flaps, 0 Slivers, <10 µm Bore Circularity)"]
    D --> E["5. Zero-Support & Zero-Lift Bed Orientation<br/>(slicer-overhang-audit + stl-audit + ergonomics-audit)"]
    E --> F["6. Bundle Quarantine & Binary .STL Macro Proof<br/>(bundle-audit + stl-macro-render + WebGL2 Studio)"]
    F --> G["7. Dual-Horizon Shop Print, One-Handed Clamp & Two-Fluid Pour<br/>(06B Snap Funnel on V3 Gen-1A + Native V12 Gen-1B / V4)"]
```

| Lifecycle Stage | Primary Skill / Engine | Deterministic CLI / Proof Gate | Passing Criterion |
| :--- | :--- | :--- | :--- |
| **Shell & Optics** | `architectural-solar-lighting` | `solar_lighting_cli.py water-audit`, `glass-cut`, `solar-budget` | 5/5 water layers, `>= 14 mm` glass offcut (or `0` offcut), `>= 3` cloudy-night autonomy |
| **SDF & Meshing** | `two-fluid-mold-foundry` (`cad_engine.py`) | `82`-pair voxel check + `91`-angle vault ray trace + `stl-audit` | `0` clip voxels, `min_wall >= 16 mm`, `0` boundary/non-manifold edges, `0` slivers `> 15` |
| **Slicer Printability** | `two-fluid-mold-foundry` | `mold_foundry_cli.py slicer-overhang-audit` | `z_min == 0`, `bed_cm2 >= 8.0`, `Supports: None` across `100%` of mold STLs |
| **V12 Ergonomics & Seals** | `two-fluid-mold-foundry` (`V12`) | `mold_foundry_cli.py ergonomics-audit` | `>= 24 mm` (`>= 1200 mm²`) `40–45°` funnels + risers, `R >= 16 mm` + `0.60 mm` mouse-ears + `>= 4.0 cm²`/corner `.stl` contact, non-bottoming bead-and-cove seals, `10.55 mm` gravity-cradled captive `M6` pockets (`closed_bottom_floor` + `>= 6.0 mm` bolt pass-through) |
| **Buoyancy & Mix** | `two-fluid-mold-foundry` | `mold_foundry_cli.py buoyancy`, `mix-recipe` | `>= 50×` Archimedes bolt safety factor under `1.35×` vibrated concrete surge |
| **Bundle Quarantine** | `two-fluid-mold-foundry` (`V11D/V12`) | `mold_foundry_cli.py bundle-audit` | `100%` version-tag match in filename + STL header, `0` cross-version SHA-256 contamination |
| **3D Visual & Fit QA** | `webgl-cad-turntable-studio` + `sexy-jutsu` | `cad_studio_cli.py jsc-verify`, `stl-macro-render` | `CSP` clean, `JSC_VERIFY_OK`, `0` label overlaps, `0 px` leader-dot projection error |

---

## 3. Phase-by-Phase Engineering Methodology

### Phase 1: Architectural & Hardware Co-Design
1. **Viewer-Frame Coordinate Law (`+X` = Viewer-Left, `-X` = Viewer-Right):**
   - Fix CAD axes so `+Y` is the front architectural face, `-Y` is the wall-mount back, and `+Z` is vertical up.
   - A person standing in front of the mounted piece looking toward `-Y` has rightward vector $(-\hat{\mathbf{y}}) \times \hat{\mathbf{z}} = -\hat{\mathbf{x}}$. Therefore **Viewer-LEFT is `+X`** and **Viewer-RIGHT is `-X`**. Always assert asymmetric features (e.g. Left solar DC cord bay at `+X`, Right `M6` security lock at `-X`) directly on the voxel grid.
2. **True Euclidean Parallel-Offset Structural Vaults (Never Dual Independent Ellipses):**
   - When making a vaulted shell shallower (e.g. `Option 2A V3/V4 Slim`: `98 mm → 78 mm` depth, `212 mm → 186 mm` width), shrinking outer and inner ellipses independently pinches the `45°` upper-right shoulder below `12 mm`.
   - Instead, compute the 1st-order Euclidean distance $\phi_{\text{vault}}(Y, Z)$ (`|\nabla\phi| \approx 1`) to the outer quarter-vault and define the inner ceiling as a true inward normal offset:
     $$\phi_{\text{in}}(Y, Z) = \phi_{\text{vault}}(\max(Y, 0), Z) + \bigl(t_{\text{wall}} - k \cdot \text{taper}(Y)\bigr)$$
   - Ray-verify wall thickness from the cavity origin across all `91` angles $\theta \in [0^\circ, 90^\circ]$ (`17.2–18.7 mm` uniform thickness) while maintaining monotonic `-Y` core draft (`0` undercuts).
3. **`100%` Single-Kit One-Handed Captive `M6` Fastener Consolidation:**
   - Design every mold flange and final-product lock around **one standard `M6` assortment kit** (`8–35 mm` button-head hex bolts + `M6` hex nuts + flat washers; **skip split lock washers** against PLA so steel ends never gouge plastic):
     - **`4× M6 × 25 mm`** — Top Saddle hold-down (`16.1 mm` stack, `saddle_x4` captive hex garages)
     - **`4× M6 × 30 mm`** — Baseplate-to-Wing bottom flange (`20.7 mm` stack, `base_flange_x4` captive hex garages)
     - **`4× M6 × 35 mm`** — Left/Right Wing centerline seam (`25.0 mm` stack, `wing_seam_x4` captive hex garages)
     - **`2×` reused `M6 × 25/35 mm`** — Concrete demold jack-screws pushing off the `Y = -19 mm` Wing Saddle Towers
     - **`1× M6 × 16 mm` + Side-Loaded Captive `M6` Hex-Nut Garage** — Mold a recessed `Z = 10.5 mm` counterbore in the concrete underside and a shallow `10.55 mm` gravity-cradled captive hex-nut slot (`cartridge_lock_x1`, closed bottom floor + `>= 6.0 mm` bolt pass-through) inside the slide-in PETG/ASA cartridge (`0` `M5` screws, `0` brass heat-set soldering irons, `0` second wrench).

![V3 Slim vs V2 Comparison & Uniform Parallel-Offset Vault Section](../examples/two-fluid-mold-foundry/docs/opt2a_v3_vs_v2_comparison_sheet.png)

---

### Phase 2: The 3-Piece Orthogonal Strip-Away Mold Topology

1. **Never Pull Cured Silicone Out of a Deep 1-Piece Cup:**
   - Split both the `Gen-1A` Outer Mother Box and `Gen-1B` Core Boot Mold into **3 orthogonal rigid PLA pieces**:
     1. **`Baseplate` (`02` / `08`):** Unbolts and drops straight away along `+Y` (`0` shear against vertical walls).
     2. **`Left Wing` (`03` / `09`) & `Right Wing` (`04` / `10`):** Unbolt across the `X = 0` seam and slide apart along `-X` and `+X` (`3°` exterior silicone taper).
     3. **Open-Air Peel:** With all rigid plastic stripped away first, the flexible Shore 25A–30A silicone peels effortlessly off the Master or cured concrete in open air (`0` vacuum lock, `0` torn rubber).
2. **Separate Registration (`45°` Cones) from Clamping (`M6` Bolts) + Labyrinth Sealing:**
   - Bolts in self-piloting clearance holes (`Ø6.7 mm` for `M6`) have `±0.35 mm` radial play, which creates seam steps if relied on for alignment.
   - Place **`4×` raised `45°` conical pins** on the Baseplate corners and **`4×` downward `45°` conical nibs** under the Master/Core Saddle ears (`0.8 mm` radial socket clearance on non-mating faces, line-to-line `45°` flank seating). Surround the wetted cavity with a non-bottoming **round bead-and-cove labyrinth seal** (Phase 6.3) and keep all `12× M6` clamping bolts strictly outside the wetted fluid boundary.
3. **Waterproof Side Nut Guards & Dual-Pin Benchtop Ejector Press:**
   - Wrap every side-entry nut garage in the Wing Saddle Towers with an internal solid PLA dam (`>= 4.5 mm` wall) so rising liquid silicone can never reach a bolt bore or hex pocket.
   - Pair `02` Baseplate's `2×` stepped floor plugs (`05`) with a printed **Dual-Pin Ejector Press Tool (`06`)** (`stroke >= 2 × t_base`, zero central rib between pistons) so pressing the mold box down onto `06` pops both plugs evenly in 2 seconds without prying.

---

### Phase 3: Analytical SDF Composition & `V11C` Spectral Null-Space QEM (`cad_engine.py`)

1. **Analytical Chamfered Booleans & Stepped-Bore Countersinks:**
   - Compose solids as pure vectorized NumPy callables `fn(X, Y, Z)` using `_chamf_pair(d1, d2, c)` for `45°` chamfered edges.
   - On stepped cylindrical bores (e.g. `Ø42 / Ø34 mm` ejector seats), use independent `chamf_lo` and `chamf_hi` in `sdf_cyl_x/y/z`: set **`chamf = 0.0` at internal step shoulders** (preventing V-groove silicone rings that tear on demold) while keeping `1.2–1.5 mm × 45°` self-piloting lead-in chamfers on exterior bolt mouths.
   - Maintain `>= 4.0 mm` overlap between unioned primitives whenever applying an outward shell clearance (`mold_pos + 0.55 mm`) so shrinking never pinches a union neck into a mid-air slicer slit.
2. **`V11C` Zero-Fold Meshing (`sdf_callable_to_smooth_mesh`):**
   - Extract topology on tight per-part AABBs (`pitch = 0.48–0.60 mm`) via 256-case Manifold Marching Cubes, snap vertices onto $\phi = 0$ with damped Newton-Raphson steps, and run **`qem_passes = 3` Spectral Null-Space QEM**:
     - Eigen-decomposes each vertex's normal covariance (`np.linalg.eigh`) into **planar** (`1` dominant eigenvalue), **ridge** (`2` eigenvalues $\implies$ projects strictly along the 1D crease null-space tangent), or **corner** (`3` eigenvalues).
     - Enforces a **single-owner ridge guard + 5-stage backtracking (`α ∈ {1.0, 0.5, 0.25, 0.1, 0.0}`)** that rejects any move flipping a face normal, creating a `> 120°` smooth-region crease, or exceeding aspect ratio `15`.
     - Result: **`0` boundary edges, `0` non-manifold edges, `0` folded flaps, and `< 10 µm` circular bore RMS**.

---

### Phase 4: Zero-Support FDM Slicer Orientation & `V12` Anti-Corner-Lift Physics

1. **Canonical Zero-Support Bed Rotations (`100%` Mold STLs `Supports: None`):**
   - `01` Master & `07` Core Bridge: `R_bridge_down = Rx(+90°)` — wide flat ear-bridge on bed, arches/plug pointing UP, `3× Ø5.5 mm` vertical air-bleed chimneys self-supporting.
   - `02` Outer Baseplate, `06` Press Tool & `08` Core Baseplate: `R_base_2a = Rx(-90°)` — outer kerfed face + `0.60 mm` corner mouse-ears flat on bed, `4× 45°` alignment cones pointing UP.
   - `03`/`09` Left Wings (`Rx(180°) @ Ry(+90°)`) & `04`/`10` Right Wings (`Ry(+90°)`): **outer side wall flat on bed**, bed-level pull handles flat on PEI, `X = 0` seam (with round bead/cove profile and split `>= 35°` pour bowl) facing UP, and all horizontal captive `M6` hex garages closed toward `+Z_bed` with **`45°` Gothic gable roofs**.
   - `11` `20°` Tilt Wedge: `R_wedge_flat = Rx(-70°)` — sloped hypotenuse flat on the bed.
   - `12` Unibody Reflector Cartridge: `R_bridge_down = Rx(+90°)` — extend the curved parabolic reflector solid all the way down to the backplate (`Y = 3.8..y_refl`) so PrusaSlicer fills behind the reflector with fast `15–20%` Gyroid infill instead of bridging `120+ cm²` in mid-air!
2. **V12 5-Part Zero-Corner-Lift Baseplate Architecture (`Law 23`):**
   - Wide PLA plates (`200–240 mm`) cooling on open-frame beds experience biaxial corner peel along the `45°` diagonal ($\sqrt{2}\,\alpha_{\text{PLA}}\Delta T$). Cutting interior-only grooves that stop short of the perimeter leaves a continuous shrinking PLA "picture frame" that lifts corners `0.4–1.2 mm` and compromises bottom-seam clamping.
   - Every wide baseplate combines **five mandatory anti-lift mechanisms** (verified by `ergonomics-audit`):
     1. **`R >= 18 mm` Sweeping Outer Corners** (`>= 16.0 mm` CLI gate) eliminating sharp corner stress singularities,
     2. **Built-In `Ø22 mm × 0.60 mm` (`3`-Layer) Sacrificial Corner Mouse-Ears** (`mouse_ear_diam_mm >= 20.0 mm`, `0.40 <= mouse_ear_height_mm <= 0.85 mm`), adding `~3.8 cm²` of ultra-compliant (`3,800×` lower $h^3$ bending stiffness) PEI grip right at each corner apex and snipping flush in 5 seconds after printing,
     3. **Through-Edge Thermal Relief Kerfs (`through_edge_kerfs = true`)** running `3.2 mm`-wide grooves (`4.4 mm` deep on `9.4 mm` plates, preserving `5.0 mm` solid waterproof inner mold wall) **completely out through the outer edge** to sever perimeter hoop tension,
     4. **`45°` Diagonal Corner-Isolation Kerfs (`diagonal_corner_kerfs = true`)** isolating each corner `M6` boss island (`< 38 mm` span $\implies > 30\times$ lower curling moment $M \propto L^2$), and
     5. **`>= 4.0 cm²` Verified Binary-`.STL` First-Layer Contact** (`z_min == 0`, `z_max_tri <= 0.12 mm`) inside every one of the 4 outer corner quadrants (`|x - x_mid| > 0.25 * span_x` and `|y - y_mid| > 0.25 * span_y`).

---

### Phase 5: Physical Bench-Fit Diagnostics & Version Quarantine (`V11D` Field Laws)

1. **Cross-Version Desktop Quarantine (`bundle-audit` + 3-Number Pocket-Ruler Table):**
   - Slicing `01` from an older folder (`V2`: `12.9 cm` deep) while slicing `02–04` from a slimmer folder (`V3`: `10.8 cm` deep) causes `01` (`117.1 mm` below ear) to protrude **`+11.1 mm`** past `03`'s `106.0 mm` Saddle shelf!
   - Stamp the explicit version tag (`_V3_`, `_V4_`) into **every** print-in-order filename AND every 80-byte binary `.stl` header, enforce `0` SHA-256 overlap against prior versions via `mold_foundry_cli.py bundle-audit`, and publish a `cm` **Pocket-Ruler Verification Table** in the manual.
2. **Partial-Print Cantilever Droop vs. The 5-Second Flat-Cradle Bench Test:**
   - Resting `01` upright on `03` alone before `04` finishes printing supports only `13.7 mm` (`6.4%`) of `01`'s width across a `9.3 mm` wall gap, letting gravity tip `01` `~7.5°` (`~12 mm` right-edge droop).
   - **5-Second Flat-Cradle Bench Test:** Lay `03` **flat on its outer side wall** (as printed) so gravity acts perpendicular to the mold axis (`0°` droop), stand `02` against `03`'s `2` bottom cones, and seat `01`'s Left ear `90°`-square into `03`'s Saddle notch to confirm the true **`+9.7 mm` (`~3/8"`)** silicone floor gap.

![True-Scale V3 .STL Section Proof: Cantilever Droop on 03 Alone vs. Locked Level with +9.7 mm Gap](../examples/two-fluid-mold-foundry/docs/v3_cantilever_droop_vs_level.png)

---

### Phase 6: `V12` Shop-Proven Pour Ergonomics, Labyrinth Leak-Stop Seals, One-Handed Captive `M6` Garages & Dual-Horizon Upgrade Protocol

Workshop pouring and clamp-up testing identified four high-leverage human-factors and fluid-sealing upgrades—codified in **Laws 22–24** and deterministically gated by `mold_foundry_cli.py ergonomics-audit`:

| V12 Engineering System | Shop Failure Eliminated | Nominal Design Spec | `ergonomics-audit` Hard Gate |
| :--- | :--- | :--- | :--- |
| **1. Dedicated Wide-Mouth Split Pour Funnels, `40–45°` Wall-Curtain Ramps & Sight Risers (`Law 22`)** | Pouring silicone/GFRC down `< 12 mm` wall cracks, fouling lands, trapping Saddle ceiling bubbles & bridging `12 mm` AR fibers | `30 × 52 mm` (`1,560 mm²`) bowl, **`40–45°` laminar wall-curtain ramp**, `Ø20 mm` (`314 mm²`) sight riser, **`4× Ø6.0 mm` Saddle vents on `07`**, dual lower-pour + upper-escape chutes on `20°` wedge | Every stage (`Gen-1A`, `Gen-1B`, `Gen-2`): `min(w, d) >= 24.0 mm`, `w * d >= 1200.0 mm²`, `draft >= 35.0°`, `riser >= 250.0 mm²` or `chimneys >= 3` |
| **2. Zero-Corner-Lift Mouse-Ear Baseplates (`Law 23`)** | Corner peel (`0.4–1.2 mm`) on `200+ mm` PLA plates bowing bottom clamping flanges | `R = 18–20 mm` corners, `Ø22 mm × 0.60 mm` (`3`-layer) mouse-ears, through-edge + `45°` diagonal corner kerfs | `R_corner >= 16.0 mm`, `D_ear >= 20.0 mm`, `h_ear ∈ [0.40, 0.85] mm`, both kerf flags `true`, `.stl` 4-quadrant contact `>= 4.0 cm²` each |
| **3. Round Bead-and-Cove Labyrinth Seals (`Law 24A`)** | Hydrostatic silicone weeping across flat butt seams OR line-to-line tongues bottoming out & holding lands open | Bead `r = 1.50 mm, h = 1.20 mm`; Cove `r = 1.80 mm, d = 1.50 mm` (`+0.30 mm` slip/headroom); `0.00 mm` flat land gap | `wing_x0_seam` & `base_to_wing_perimeter`: `r_b >= 1.2`, `h_b >= 1.0`, `land_gap <= 0.15`, `cove_r - bead_r ∈ [0.20, 0.45]`, `cove_d - bead_h ∈ [0.20, 0.50]` |
| **4. Gravity-Cradled One-Handed Captive `M6` Hex-Nut Pockets (`Law 24B`)** | Fumbling nuts into `> 20 mm` blind towers, tight interference nubs, nuts falling through bores, or bolts bottoming out | **`10.55 mm` across-flats** (`10.45–10.60 mm`, `0` interference nubs, `< 11.55 mm` corner lock), `closed_bottom_floor: true`, `0.85 mm` sill (`+1.25 mm` mouth lift), `>= 7.5 mm` bolt pass-through, `Ø6.70 mm` bore + `1.4 mm` lead-in | All `M6` stations (`saddle_x4`, `base_flange_x4`, `wing_seam_x4`, `cartridge_lock_x1`): `AF ∈ [10.30, 10.65] mm` (`< 11.10`), `t ∈ [5.50, 6.60]`, `chamf >= 1.5`, `reach <= 14.0`, `bore ∈ [6.50, 6.90]`, `lead_in >= 1.2`, `closed_bottom_floor == true`, `bolt_passthrough_headroom_mm >= 6.0` |

#### 1. Dedicated Wide-Mouth Pour Funnels, `40–45°` Laminar Wall-Curtain Ramps & Saddle Air-Bleed Risers (`Law 22`)
- **Cubic Conductance Gain & Laminar Bubble Shearing:** Widening the pour entry from a `9.3 mm` wall gap to `>= 24.0 mm` (`>= 1200 mm²`) increases gravity slot conductance ($\propto d^3$) by **`> 18×`** and exceeds `2 × L_fiber` (`24 mm`). Sloping the funnel ramp at **`40–45°`** spreads incoming silicone or GFRC into a thin laminar curtain (`~1.5–2.5 mm` film) down the mold wall—popping entrained bubbles at the free surface and filling the cavity strictly **bottom-up**.
- **Horizontal Saddle Venting & Dual Tilted Concrete Chutes:** Any flat horizontal Saddle ceiling (such as `07` Core Bridge's horizontal slab) is pierced by **countersunk vertical `Ø5.5–6.0 mm` air-bleed risers** (`4× Ø6.0 mm` Saddle vents on `07`) so zero air cushions accumulate beneath flat undersides. For `20°` tilted `Gen-2` concrete casting, pair a **lower-side pour chute** with a dedicated **upper-uphill bubble-escape sight chute** (`>= 250 mm²`) so `45–60s` orbital vibration sweeps `100%` of micro-bubbles cleanly out the top crown.

#### 2. Non-Bottoming Round Bead-and-Cove Labyrinth Seals (`Law 24A`)
- **Why Line-to-Line Tongues Leak Worse Than Flat Seams:** A `0.00 mm`-clearance rectangular tongue hits FDM elephant-foot or `0.15 mm` seam bumps and bottoms out inside the groove, propping the structural clamping lands open by `0.3–0.5 mm`.
- **The `+0.30 mm` Round Labyrinth Rule:** Placing a smooth semi-circular bead (`r_b = 1.50 mm`, `h_b = 1.20 mm`) into a generously relieved round cove (`r_c = 1.80 mm`, `d_c = 1.50 mm`) guarantees **`+0.30 mm` radial slip AND `+0.30 mm` crest headroom**. The wide flat clamping lands close to `0.00 mm` (`<= 0.15 mm`) under `M6` bolt preload with **zero forcing** and **zero bottoming-out**, while the `180°` rounded capillary labyrinth triples seepage path length and pins any meniscus outside the cavity.

#### 3. Zero-Force Gravity-Cradled Captive `M6` Hex-Nut Pockets + Full Bolt Pass-Through (`Law 24B`)
- **Zero Interference Nubs (`10.55 mm` Nominal Across-Flats):** Standard ISO 4032 `M6` nuts measure `10.00 mm` across flats (`9.78–10.00 mm`) and `11.55 mm` across corners (`>= 11.29 mm` min). Sizing every side-entry hex pocket to **`10.45–10.60 mm` across-flats (`10.55 mm` nominal)** with **zero tight interference nubs**, a `>= 1.5 mm × 45°` entry funnel chamfer, and `<= 14.0 mm` finger reach lets the nut slide in with zero thumb force—while the `11.55 mm` hex corners engage the parallel garage walls after `~6°` of rotation to lock `100%` one-handed!
- **Closed Bottom Floor, Gentle Gravity-Cradle Sill & `>= 6.0 mm` Bolt Pass-Through Tunnel:** Every pocket enforces three mandatory mechanical safeguards:
  1. **`closed_bottom_floor: true`** surrounding the `Ø6.70 mm` bolt bore so the nut can NEVER drop through into the flange below,
  2. A gentle **`0.80–0.95 mm` gravity-cradle retention sill** paired with **`+1.1–1.4 mm` overhead mouth lift clearance** so the nut lifts effortlessly over the lip and stays parked in its seat while handling the wing, and
  3. **`bolt_passthrough_headroom_mm >= 6.0 mm`** of unobstructed coaxial clearance tunnel past the nut so standard assortment-kit bolts thread cleanly through the nut without bottoming out against plastic or jacking the nut upward.

#### 4. The Dual-Horizon Workshop Upgrade Protocol (Zero Wasted Filament!)
When rolling `V12` improvements into an active print queue where `Gen-1A` parts (`01–04`) are **already printed** on the workbench while `Gen-1B` (`07–10`) has not yet been sliced:
1. **Horizon 1 — Retro-Compatible `06B` Snap-On Pour Funnel for Already-Printed `V3 Gen-1A` Molds:**
   - **Never discard valid printed `Gen-1A` PLA hardware.** Add a fast-printing **Snap-On Wide-Mouth Pour Funnel (`06B`)** (`>= 28 × 52 mm` mouth, `42°` laminar wall-curtain ramp, self-indexing registration skirts) that clips directly onto the top rim of the already-printed `V3` Mother Wings (`03 + 04`) during the `Gen-1A` silicone pour and tilted `Gen-2` concrete pour—protecting clamping lands from spills and funneling liquid cleanly into the cavity while `01`'s `3× Ø5.5 mm` chimneys bleed arch air.
2. **Horizon 2 — Full Native `V12` Integration on Unprinted `Gen-1B` Core Boot (`07–10`) & Next-Gen `V4` Molds:**
   - Upgrade `Gen-1B` (`07` Core Bridge with `4× Ø6.0 mm` countersunk Saddle air-bleed vents + `08` Core Baseplate + `09`/`10` Core Wings) immediately—and `V4` full-kit `01–12` masters—with **100% native `V12` geometry**:
     - Integrated `X = 0` split wide-mouth pour bowls (`>= 24 mm`, `>= 1200 mm²`, `40–45°` laminar wall-curtain ramps) + opposite `>= 250 mm²` sight risers + dual tilted `Gen-2` pour/escape chutes,
     - `R = 18–20 mm` baseplate corners + built-in `Ø22 mm × 0.60 mm` sacrificial mouse-ears + through-edge & `45°` diagonal corner-isolation kerfs (`>= 4.0 cm²` verified `.stl` bed contact in all 4 outer corner quadrants),
     - Continuous non-bottoming round bead-and-cove labyrinth seals along `wing_x0_seam` and `base_to_wing_perimeter`, and
     - Shallow (`<= 14 mm`) **`10.55 mm` gravity-cradled one-handed captive `M6` hex-nut pockets** (`closed_bottom_floor: true`, `0.85 mm` retention sill, `>= 6.0 mm` bolt pass-through headroom) across `saddle_x4`, `base_flange_x4`, `wing_seam_x4`, and `cartridge_lock_x1`.

---

### Phase 7: Zero-CDN WebGL2 Assembly Studios & `0 px`-Error IKEA Visual Manuals

1. **Prusa-Bed-to-Workbench Kinematic Fit Widgets (`v3_first3_parts_fit_widget.html`):**
   - Show makers *how parts move from the printer bed into the mold*: start `s = 0%` (`1 · Off Bed`) in the **exact PrusaSlicer print orientations** (`02` flat cones-up, `03` flat on outer wall, `01` flat on ear-bridge with arches UP), lift high along `+Z` before rotating (`03` stands `+90°` upright; `01` flips `180°` arches-DOWN matching curved-vault ends), and drop straight vertically along `-Z` onto the **Gold `45°` cones** with **Cyan `M6` bolts** sliding along their true axes (`<= 430px` inline `<agent-embed>`, verified headless via `cad_studio_cli.py jsc-verify --mode inline`).
2. **Exact Orthographic 3D-to-2D Callout Projection (`project_ortho`):**
   - Never hand-guess pixel `(x, y)` coordinates for leader dots on assembly diagrams. Project exact 3D CAD feature coordinates `(wx, wy, wz)` through the orthographic camera basis (`right`, `true_up`, `ortho_half_h`) so every callout dot lands with **`0.0 px` error** on its cone, captive hex garage, bead-and-cove seam, pour funnel, or silicone gap, followed by mandatory multimodal visual inspection (`sexy-jutsu`).

![First 3 Printed Parts Visual Fit Strip](../examples/two-fluid-mold-foundry/docs/v3_first3_parts_fit_guide.png)

---

## 4. Complete Verification CLI Reference (`V12`)

```bash
# 1. Manifold, byte-length & SO(3) Prusa bed-fit audit
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py stl-audit \
  --stl-dir ./slicer_ready_opt2a_v4 --bed-mm 250,210,210 --output /tmp/v4_stl_audit.json

# 2. Zero-support slicer overhang & boolean-slit audit
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py slicer-overhang-audit \
  --stl-dir ./slicer_ready_opt2a_v4 --min-z-mm 6.5 --min-bed-cm2 8.0 --max-ceil-cm2 6.0 \
  --output /tmp/v4_overhang_audit.json

# 3. V12 4-gate ergonomics, anti-lift (+ binary .STL 4-quadrant contact), labyrinth seal & captive M6 audit
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py ergonomics-audit \
  --spec-json ./v12_ergonomics_manifest.json --require-stl \
  --output /tmp/v12_ergonomics_audit.json

# 4. Version-tag, pocket-ruler table & SHA-256 cross-version quarantine audit
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py bundle-audit \
  --bundle-dir ./desktop_export_v4 --version-tag V4 --forbid-dir ./desktop_export_v3 \
  --output /tmp/v4_bundle_audit.json

# 5. Archimedes buoyancy & exact silicone / GFRC batch weights
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py buoyancy \
  --master-submerged-cm3 2201.3 --master-total-cm3 2475.1 \
  --core-submerged-sil-cm3 970.4 --core-total-cm3 1168.0 \
  --core-submerged-conc-cm3 1054.8 --boot-silicone-cm3 466.5 \
  --infill-density 0.26 --clamp-force-n 2400 --output /tmp/v4_buoyancy.json

python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py mix-recipe \
  --units 1 --concrete-cm3 896.8 --outer-silicone-cm3 811.0 --core-silicone-cm3 466.5 \
  --pigment-pct 6.0 --output /tmp/v4_mix.json

# 6. Exterior 5-layer rainwater audit, stained-glass offcut check & winter solar budget
python3 .agents/skills/architectural-solar-lighting/scripts/solar_lighting_cli.py water-audit \
  --sill-slope-deg 22.0 --drip-kerf-width-mm 3.5 --drip-kerf-depth-mm 3.0 \
  --gutter-slope-deg 1.6 --rear-weep-count 3 --cord-recess-depth-mm 9.0 \
  --breathable-masonry-sealer true --output /tmp/v4_water.json

# 7. Headless JavaScriptCore WebGL2 & CSP inline-widget verification + 2x-SSAA binary .STL macro proof
python3 .agents/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py jsc-verify \
  --html ./v4_mold_fit_widget.html --mode inline --output /tmp/jsc_fit.json
```

### Canonical `v12_ergonomics_manifest.json` Schema

```json
{
  "pour_funnels": [
    {"stage": "Gen-1A", "fluid_type": "silicone", "name": "06B_PASS4_Outer_Cascade_Funnel", "mouth_dims_mm": [108.0, 56.0], "exit_throat_width_mm": 18.45, "funnel_wall_draft_deg": 56.0, "riser_area_mm2": 475.0, "chimney_count": 3},
    {"stage": "Gen-1B", "fluid_type": "silicone", "name": "05_Batch2_Inner_Cascade_Funnel", "mouth_dims_mm": [96.0, 56.0],  "exit_throat_width_mm": 16.50, "funnel_wall_draft_deg": 56.0, "riser_area_mm2": 580.0, "chimney_count": 4},
    {"stage": "Gen-2",  "fluid_type": "concrete", "name": "07_Batch2_Wide_Concrete_Hopper", "mouth_dims_mm": [104.0, 58.0], "exit_throat_width_mm": 21.15, "funnel_wall_draft_deg": 56.0, "riser_area_mm2": 728.0, "chimney_count": 2}
  ],
  "baseplates": [
    {"name": "02_V4_Mother_Baseplate", "stl_path": "./slicer_ready_opt2a_v4/02_Print02_V4_Mother_Baseplate.stl", "outer_corner_radius_mm": 18.0, "mouse_ear_diam_mm": 22.0, "mouse_ear_height_mm": 0.60, "through_edge_kerfs": true, "diagonal_corner_kerfs": true},
    {"name": "08_V12_Core_Baseplate",  "stl_path": "./slicer_ready_opt2a_v4/08_Print08_V4_Core_Baseplate.stl",   "outer_corner_radius_mm": 18.0, "mouse_ear_diam_mm": 22.0, "mouse_ear_height_mm": 0.60, "through_edge_kerfs": true, "diagonal_corner_kerfs": true}
  ],
  "interlocking_seams": [
    {"seam_id": "wing_x0_seam",           "bead_radius_mm": 1.50, "bead_height_mm": 1.20, "cove_radius_mm": 1.80, "cove_depth_mm": 1.50, "clamping_land_gap_mm": 0.00},
    {"seam_id": "base_to_wing_perimeter", "bead_radius_mm": 1.50, "bead_height_mm": 1.20, "cove_radius_mm": 1.80, "cove_depth_mm": 1.50, "clamping_land_gap_mm": 0.00}
  ],
  "captive_nuts": [
    {"location": "saddle_x4",         "across_flats_mm": 10.42, "slot_thickness_mm": 6.00, "entry_funnel_chamfer_mm": 1.60, "finger_reach_depth_mm": 9.60,  "bolt_bore_diam_mm": 6.80, "bolt_lead_in_chamfer_mm": 1.40, "closed_bottom_floor": true, "axial_push_bearing_floor": true, "backstop_eccentricity_mm": 0.00, "retention_sill_height_mm": 0.50, "overhead_mouth_lift_clearance_mm": 0.80, "bolt_passthrough_headroom_mm": 7.0,  "screw_entry_mode": "open_top"},
    {"location": "base_flange_x4",    "across_flats_mm": 10.42, "slot_thickness_mm": 6.60, "entry_funnel_chamfer_mm": 1.60, "finger_reach_depth_mm": 10.00, "bolt_bore_diam_mm": 6.80, "bolt_lead_in_chamfer_mm": 1.40, "closed_bottom_floor": true, "axial_push_bearing_floor": true, "backstop_eccentricity_mm": 0.00, "retention_sill_height_mm": 0.50, "overhead_mouth_lift_clearance_mm": 1.40, "bolt_passthrough_headroom_mm": 9.5,  "screw_entry_mode": "open_top"},
    {"location": "wing_seam_x4",      "across_flats_mm": 10.42, "slot_thickness_mm": 6.00, "entry_funnel_chamfer_mm": 1.60, "finger_reach_depth_mm": 10.00, "bolt_bore_diam_mm": 6.80, "bolt_lead_in_chamfer_mm": 1.40, "closed_bottom_floor": true, "axial_push_bearing_floor": true, "backstop_eccentricity_mm": 0.00, "retention_sill_height_mm": 0.65, "overhead_mouth_lift_clearance_mm": 0.80, "bolt_passthrough_headroom_mm": 11.5, "screw_entry_mode": "recessed_trench", "bolt_length_mm": 35.0, "bolt_head_height_mm": 6.0, "screw_loading_trench_length_mm": 48.0},
    {"location": "cartridge_lock_x1", "across_flats_mm": 10.45, "slot_thickness_mm": 6.00, "entry_funnel_chamfer_mm": 1.60, "finger_reach_depth_mm": 9.50,  "bolt_bore_diam_mm": 6.70, "bolt_lead_in_chamfer_mm": 1.30, "closed_bottom_floor": true, "axial_push_bearing_floor": true, "backstop_eccentricity_mm": 0.23, "retention_sill_height_mm": 0.65, "overhead_mouth_lift_clearance_mm": 0.80, "bolt_passthrough_headroom_mm": 7.0,  "screw_entry_mode": "open_top"}
  ]
}
```

---

## 5. `V12.1` & `V12.2` Real-Bench Hardening: Unpinched Cascade Funnels, Chunky-Concrete Hoppers, `0°` Bolt-Action Screw Trenches, Zero-Fall Solid-Floor `M6` Cradles & Cross-Batch Retro-Fit Clamps

Hands-on dry-fit and pour testing on physical FDM-printed `Option 2A V3 Slim` parts (`01–06`) exposed five real-world bench failure modes that geometric CAD clearance checks alone miss—codified permanently into **`V12.1` and `V12.2`** across `two-fluid-mold-foundry` and `ergonomics-audit`:

```mermaid
flowchart TD
    F1["Bench Finding 1: Perimeter Slot Funnels Leak & Front Skirts Pinch Exit (< 4 mm)"] --> S1["V12.1 Pass-4 Unpinched Cascade Rule:<br/>Stop Front Lip on Master/Core Deck (>= 16.5-18.5 mm Throat) + 8 mm Back Waterfall Apron"]
    F2["Bench Finding 2: Chunky AR-Fiber Concrete Bridges Narrow Funnels & Vibrates Mold Downhill"] --> S2["V12.1 Concrete Hopper + Toe-Stop:<br/>>= 50 mm Mouth (>= 5,000 mm²), >= 21 mm Throat, 56° Chute + 9 mm Tilt-Wedge Toe-Stop"]
    F3["Bench Finding 3: 41 mm M6x35 Screw Jams Inside 21.5 mm Recessed Seam Pocket"] --> S3["V12.2 0° Bolt-Action Trench:<br/>L_trench >= L_bolt + H_head + 4 mm (48 mm) + Ø11.3 mm Coaxial Flat Spotface"]
    F4["Bench Finding 4: Saddle Nut Falls Straight Into Mold Cavity Under Top Screw Push"] --> S4["V12.2 Solid-Floor 120° V-Cradle:<br/>Solid PLA Bearing Floor (0 Breakthrough) + <= 0.35 mm V-Stop + Sill Outside 5.774 mm Corner"]
    F5["Bench Finding 5: Already-Printed Batch-1 Shells Have Tight Pockets (Avoid 20h Reprint)"] --> S5["V12.2 Cross-Batch Retro-Fit Kit (11_Batch2):<br/>Dual ±100.6/±113.5 mm Saddle Ears + Slide-In Saddle Nut Jaws + Parallel-Fulcrum Seam Clamps"]
```

### 1. Pass-1 → Pass-4 Funnel Evolution & Chunky-Concrete Wide-Aperture Hoppers (`Law 22`, `V12.1`)
| Iteration | Geometry Attempted | Physical Bench Failure / Bottleneck | `V12.1` Permanent Fix |
| :--- | :--- | :--- | :--- |
| **Pass 1 (`Snap-Over Rim Slot`)** | Perimeter-hugging slot straddling outer wall + handles | Open clearance cutouts around rim handles leaked silicone out the back/sides | Seat funnel strictly over a **handle-free uninterrupted wall span** |
| **Pass 2 (`2-Piece Split Bowl`)** | Split across `X = 0` wing seam | Adds an extra capillary seam right through the liquid pool; relies on tight multi-wall fit | **1-piece seamless lift-off cascade** (`0` seam inside bowl, `±1.2 mm` forgiving slip) |
| **Pass 3 (`Deep Front Skirt`)** | Front skirt dropped `6–10 mm` alongside inner Master/Core | Steals `3.5–4.5 mm` of cavity width, pinching the silicone throat to `< 4 mm` and choking viscous flow (`Q ∝ d³`) | **Unpinched Insert-Deck Stop (`Pass-4`):** terminate front splash lip **directly atop the flat Master/Core deck** |
| **Pass 4 (`06B_PASS4` & `05_Batch2`)** | Front lip stops on deck (`0.9 mm` drip overhang) + `6.5–8.0 mm` internal back waterfall apron + full-height side cheek dams + `12 mm` outer back-hook | **`0` leak voxels** under 3D `binary_propagation`; wide-open **`18.45 mm` (`06B_PASS4`)** & **`16.50 mm` (`05_Batch2`)** unpinched exit throats! | Enforced for all silicone pours (`exit_throat_width_mm >= 12–16 mm`) |
| **`Gen-2` Concrete (`07_Batch2`)** | `104 × 58 mm` (`6,032 mm²`) wide scoop hopper + **`21.15 mm` unpinched throat** + `56°` slick chute bridging over rubber boot shelf (`stops 11 mm above screed`) | Accommodates coarse sand + `12–19 mm` chopped AR glass fibers without bridging; paired with **`9.0 mm` anti-slide vibration toe-stop** on `06_Batch2` `20°` Tilt Wedge | Enforced whenever `fluid_type == "concrete"` (`min_dim >= 50 mm`, `area >= 5,000 mm²`, `throat >= 18 mm`) |

### 2. Why Short Recessed Screw Cutouts Jam — and the `0°` Bolt-Action Screw Trench Law (`Law 24B`, `V12.2`)
- **Exact Rigid-Body Jam Kinematics:** An `M6 × 35 mm` socket-head cap screw has total rigid length $L_{\text{total}} = L_{\text{shank}} + H_{\text{head}} = 35.0 + 6.0 = 41.0\text{ mm}$ (`Ø6.0 mm` shank, `Ø10.2 mm` cap head). Once its tip enters a `Ø6.80 mm` clearance hole across the `X = 0` seam by $\ell = 3.5\text{ mm}$, maximum angular tilt is $	heta_{\max} = \arctan\bigl((6.80 - 6.00)/3.5\bigr) = 12.9^\circ$, requiring $41.0 \cos 12.9^\circ = 39.96\text{ mm}$ of axial room behind the hole mouth. A legacy `21.5 mm` pocket makes insertion physically impossible without flexing plastic or cross-threading.
- **`V12.2` Bolt-Action Loading Trench + Coaxial Spotface:** Whenever `screw_entry_mode == "recessed_trench"`, `ergonomics-audit` enforces:
  $$L_{\text{trench}} \;\ge\; L_{\text{bolt}} + H_{\text{head}} + 4.0\text{ mm}$$
  In `04_Batch2` (`Mold #2 Right Half`), all `4` `X = 0` cross-seam screw stations feature **`48.0 mm`-long (`X = +11.5 .. +59.5 mm`), `14.4 mm`-wide open bolt-action loading trenches** plus coaxial **`Ø11.3 mm` flat cap-head spotfaces** (`0` overlap voxels across `18` `0°`-flat vertical/horizontal drop poses + `26` pure `-X` slide poses!).

### 3. Zero-Fall-In Solid Axial Bearing Floors, `120°` V-Cradles & Dual `±Y` Sills (`Law 24B`, `V12.2`)
1. **Solid Axial Push-Bearing Floor (`axial_push_bearing_floor == true`):** On `Slim 03/04`, the top Saddle nut slot hovered directly over the mold interior with no bottom floor (`0` supporting voxels beneath the nut), so pressing downward on the top `M6` screw pushed the nut straight into the mold cavity. In `03_Batch2` & `04_Batch2`, every Saddle pocket sits atop a **`4.3 mm`-thick (`68.5 mm²`, `16,160`-voxel) solid PLA floor** (`0` mold-cavity breakthrough!).
2. **`120°` Hex V-Cradle Backstop (`backstop_eccentricity_mm <= 0.35 mm`) & Sill-Outside-Corner (`0.00°` Tilt):** Replacing flat back walls and premature `45°` roofs with true self-centering **`120°` hex V-cradles** (`0.00 mm` eccentricity on all `12` Mold #2 pockets; `0.23 mm` `45°` V-shoulder on `10_Batch2` Cartridge) and expanding outer-wall reach to `9.6–10.0 mm` places every retention sill **`+1.23 to +1.63 mm` outside** the nut's `5.774 mm` across-corners tip (`0.00°` dead-flat seating).
3. **Dual `±Y` Sills on Baseplate Flanges:** `Base Flange x4` pockets carry symmetric `0.50 mm` sills on **both `+Y` and `-Y` faces** (`5.60 mm` finger pass-throat → `6.60 mm` well) so nuts stay captive both right-side-up and when `03+04` is flipped upside-down on the workbench to bolt `02_Batch2` on.

### 4. T-Junction Labyrinth Continuity & Cross-Batch Retro-Fit Clamps (`11_Batch2`, `V12.2`)
- **Zero T-Gap Seam Intersection:** Aligning `03/04_Batch2`'s vertical `X = 0` round bead/cove (`r = 1.65 / 1.95 mm`) dead-on `z_rib = 6.50 & 161.50 mm` mates seamlessly into `02_Batch2`'s `360°` perimeter bead/cove (`0` corner T-gap, `+0.30 mm` end-cap slip).
- **Rescue Already-Printed Batch-1 Shells Without Reprinting (`11_Batch2`):**
  - `01_Batch2` Core Saddle includes **dual mounting ear holes**: inner `X = ±100.6 mm` (matching `03/04_Batch2` V-cradles) AND outboard `X = ±113.5 mm` (`6.5 mm` clear outside already-printed `Slim 03/04`'s `107 mm` rim!).
  - **`4×` Slide-In Outboard Saddle Nut Jaws** clip around `Slim 03/04`'s top ears from the outside with solid-floor `120°` captive `M6` V-cradles (`nut cannot fall in!`).
  - **`4×` Parallel-Fulcrum External Seam Pinch Clamps** straddle `Slim 03 + 04`'s `X = 0` flanges from outside, pairing front pinch jaws (`Y = -20.5 mm`) with **rear heel fulcrum pads** (`Y = -44.2 mm`) and open-air `M6 × 35` bolts (`Y = -33.0 mm`) so tightening squeezes the seam `100%` parallel with zero screw bending and zero reprint time!

### 5. `V12.3` Standardized Zero-Island `45°` Part ID Cartouches (`Law 26`) & Dynamic Seam Fastener Selector (`Law 27`)

- **Why Standard CAD Font Text Introduces Print Errors:** Tiny alphabetic serifs (`< 0.6 mm`), enclosed floating plastic islands inside `0, 6, 8, 9, A, B, O, P, R` (which peel off Layer 1 or cause retraction stringing), and horizontal letter ceilings (`nz = -1.0` on vertical walls) introduce unnecessary print defects.
- **The `V12.3` 3-Slot Zero-Island `45°` V-Chisel Cartouche (`sdf_foundry_cartouche_3d` + `id-audit`):**
  1. **Family Totem (`Mating Group Icon`):** `◇` (`MOLD1`: Outer Silicone), `<<·>>` (`MOLD2`: Inner Core Boot), `▲` (`CONCRETE`: Tilt Wedge & Concrete Hopper), `✦••` (`SCONCE`: Final Outdoor Fixture + `••` tactile `PETG` dots), `><` (`CLAMP`: Retro-Fit Jaws & Seam Test Tooling).
  2. **Open-Bridged Stencil Digits (`01`..`99`):** Rounded-capsule straight strokes with `>= 1.6 mm` open stencil bridges on `0, 4, 6, 8, 9` (`n_comp == 1` simply-connected skin -> `0` detached islands!) carved with exact **`45°` V-chisel bevels** (`0.00 cm²` overhang ceiling on both horizontal decks and vertical walls!).
  3. **Directional Chevron:** `◁` (`Left -X`), `▷` (`Right +X`), or `△` (`+Z Pour / Uphill / Wall-Up` — prevents `180°` inverted baseplate or French-cleat installation).
  4. **Mesh-Verified Placement Invariants (`mold_foundry_cli.py id-audit --require-stl`):** Strictly `z_bed >= 2.5 mm` (`never on Layer 1`), `0` wetted-cavity or seal-land contact, and verified directly on the exported `.STL` triangles inside `slicer_bbox_mm`.
- **Dynamic Physics-Driven Seam Fastener Selection (`Law 27` — `mold_foundry_cli.py fastener-select`):**
  - **`M6_BOLT_TRENCH_V_CRADLE` (`1,800–2,600 N`, `175 kN/mm` rigid, `0.00 mm` continuous pull-up):** Selected automatically for vibrated `concrete`/`GFRC`, core buoyancy `> 120 N`, hydrostatic head `> 220 mm`, or `> 8` reuse cycles whenever straight flange runway `>= L_bolt + H_head + 4 mm`.
  - **`CAPSTAN_ZIP_TIE_SADDLE` (`225–480 N` at `1.50× T_pull`, `25.5 mm` compact flange, `3 s` auto-thread / `0.5 s` snip):** Selected automatically for unvibrated `silicone` pours (`head <= 220 mm`) or `< 45 mm` curved multi-petal seams—wrapping `0°`-perpendicular around `R >= 5.8 mm` capstan drums with an `R >= 9.3 mm` auto-return bottom U-chute, flush tangent pawl pocket (`0°` pawl bend), `8 mm` flush-cutter snip slot, outer Anti-Pry Heel Land (`Sum M = 0`), and mandatory Round Bead-and-Cove + `45°` shear-cone registration (cinched `+1` click with pliers/tie-gun).
  - **`OUTBOARD_PARALLEL_PINCH_CLAMP` & `HYBRID_M6_ENDS_PLUS_ZIP_STITCH`:** Selected automatically when vibrated concrete meets `< 45 mm` narrow flanges or tall seam spans `> 145 mm`.

![V12.3 Zero-Island 45-Degree Part ID Cartouches & Dynamic Fastener Selector](../examples/two-fluid-mold-foundry/docs/v12_3_part_id_cartouche_and_fastener_proof.png)

### 6. `V12.4` Zero-Weep Multi-Barrier Baseplate Cup, Coining Land & Elastomer/TPU Gasket Seal (`Law 28`)

- **Why Silicone Leaks Through Flat 3D-Printed Baseplates:** Liquid silicone (`1,500–5,000 cP`, low surface tension `21 mN/m`) wets PLA aggressively, generating `+504 Pa` of Young–Laplace capillary suction inside `0.08 mm` layer striations on top of `~900–2,000 Pa` hydrostatic head — while chamfered split seams (`_chamf_pair` at `X = 0`) leave a `0.90 × 0.45 mm` triangular pipe straight across the flange and `>170 mm` bolt spans bow open in the middle.
- **The 6 Mandatory `Law 28` Defenses (`sdf_zero_weep_baseplate_features_minus_y` + `baseplate-seal-audit`):**
  1. **Zero Split-Seam Bottom Chamfer Gutter (`sdf_dry_only_split_chamfer`):** Dead-sharp `90°` `T`-corner where mold halves meet the baseplate (`0.00 mm²` triangular pipe).
  2. **Concentrated `3.2 mm` Raised Inner Coining Land (`+0.20 mm` Flange Relief + `Ø20 mm` Bolt Pads):** Focuses bolt preload `~10×` onto the smooth ironed inner seal ring right around the wet silicone cavity.
  3. **Gibbs Capillary-Break Expansion Moat (`>= 2.0 mL`) + `2.00 mm` Uphill Round/Gothic Bead-and-Cove:** Sudden `45°` expansion collapses capillary suction `38×` (`504 -> 13 Pa`) ahead of a `2.00 mm` gravity-opposing weir.
  4. **Built-In `2.15 × 1.35 mm` Dual-Purpose Elastomer / Vaseline Channel:** Works dry as a second capillary break, OR accepts raw **`Ø1.75 mm` TPU filament** (`22%` squeeze), **`Ø2.0 mm` O-ring cord** (`32%` squeeze), or a **5-second smear of Vaseline** (`~80 Pa` yield stress blocks `100%` of hydrostatic head).
  5. **`360°` Corbeled `+3.50 mm` Outer "Bathtub" Containment Skirt:** Cradles and hoop-locks split mold halves inside an uphill outer containment tray (`0.00 cm²` overhang above `R = 18 mm` anti-lift bed corners).
  6. **Uniform `<= 105 mm` Octagonal Bolt Spacing + `<= 16 mm` Bottom Cross-Seam Lever:** Mid-span side-wall `M6` bolts cut `176 mm` spans to `88.2 mm` (`8×` less beam deflection) while a lowered horizontal `X = 0` bolt pinches the bottom `T`-junction shut.

![V12.4 Zero-Weep Multi-Barrier Baseplate Cup, Coining Land & TPU/Vaseline Gasket Seal](../examples/two-fluid-mold-foundry/docs/v12_4_zero_weep_baseplate_seal_proof.png)

### 7. `V12.5` `131°` Allen-Wrench Swing Amphitheater, `360°` Speed-Keyway & `ISO 7380` Button-Head / `Ø12 mm` Washer Standard (`Law 29`)

- **Why Straight-Walled Screw Trenches Starve Hex Keys (`53.8° < 60°`):** An `ISO 7380 M6` button-head screw uses a `4.0 mm` L-wrench (`r_key = 2.31 mm`). Inside a `±7.4 mm` straight-walled trench `10 mm` deep, total swing is `2 * atan(5.09 / 10.0) = 53.8° < 60°` (unable to re-index to the next hex flat!).
- **Mandatory `Law 29` Geometry (`sdf_v12_5_bolt_action_amphitheater_trench_x` + `wrench-swing-audit`):**
  1. **`>= 110°` (`131.6°`) Flared Wrench-Swing Amphitheater (`62°` side-wall bevels above `Z_bolt + 1.2 mm`):** Gives `> 2` full `60°` hex flats per stroke in high-torque short-arm mode.
  2. **Open-End `360°` Axial Speed-Keyway (`7.8 mm` U-slot through outer end wall):** Allows the `70–85 mm` long arm of the L-wrench (or a hex bit driver) to enter axially along `0°` for `3`-second `360°` continuous spin-down.
  3. **`Ø13.20 mm` Flat `180°` Washer-Ready Spotface + `0.55 mm` Under-Head Fillet Relief (`NEVER` a wide `45°` splitting cone under button/cap heads!):** Seats both `Ø10.50 mm` `ISO 7380` button heads and `Ø12.00 mm` `ISO 7089` `M6` flat washers + `DIN 127` split lock washers dead-flat, using `sdf_m6_seq_bridge_flush_cbore_z0` (`Ø13.4 × 5.2 mm` 2-stage bridged counterbore) on `Z_bed = 0` resting faces so molds never rock on screw heads.

![V12.5 131.6-Degree Allen-Wrench Amphitheater, 360-Degree Speed-Keyway & ISO 7380 Washer Spotface](../examples/two-fluid-mold-foundry/docs/v12_5_allen_swing_and_button_head_counterbore_proof.png)

---

## 8. Future Horizon: 3D Anastomosing Gothic & Botanical Vine-Tracery Space-Frames (`Law 25`)

The North-Star creative evolution of the Two-Fluid Mold Foundry lifts the spindly, arching, diverging-and-reconnecting language of Gothic stained-glass tracery out of a flat 2D wall plane into **full 3D space**—branching outward like trees or climbing vines, curving around suspended lanterns, vessels, or sculptures, and re-fusing overhead into **high-genus ($g \gg 1$) 3D stone space-frames**.

```mermaid
flowchart LR
    A["1. 3D Spline & Node Synthesis<br/>sdf_quadratic_bezier_rib +<br/>sdf_smooth_vine_blend (k >= 0.6 D)"] --> B["2. Crown Air-Trap Proof<br/>detect_trapped_air_maxima_3d -> Ø4.5-6mm Crown Risers"]
    B --> C["3. U-Tube Bottom-Up Siphon Pour<br/>Single Rising Meniscus Merging All 3D Loops From Below"]
    C --> D["4. Deflate Bladder & Unlink Loops<br/>Pull Keystone Plug -> Fold Hollow Boot + Peel Zig-Zag Petals"]
```

### 1. Why Top-Pouring Fails on Reconnecting 3D Branches — and How Bottom-Up U-Tube Siphon Pouring Solves It
- **The Top-Pour Collision Trap:** In any 3D branching loop ($g \ge 1$) where a vine trunk splits into two arching limbs and reconnects above or beside an enclosed object, pouring concrete from the top splits the slurry stream across branches. Two descending fronts travel unequal paths, partially dewater against the silicone walls, and collide head-on inside lateral arches—trapping compressed air slugs between the menisci and creating a brittle, zero-fiber **cold-weld knit plane** that snaps under light handling.
- **Bottom-Up U-Tube Down-Sprue Siphon Protocol:** Route incoming GFRC exclusively down an external **U-Tube Down-Sprue** (`min_diam >= 26 mm`) feeding into the lowest manifold (`z = z_min`). Hydrostatic equilibrium ($P(x, y, z_{\text{meniscus}}) = P_{\text{atm}}$) drives a **single unified fluid level** smoothly upward through every diverging branch simultaneously. Wherever two branches anastomose (rejoin) overhead, both rising wet fronts coalesce from below under continuous hydrostatic pressure, interpenetrating `12 mm` AR glass fibers across the node while `detect_trapped_air_maxima_3d` places `Ø4.5–6.0 mm` vertical/uphill air-bleed risers at every local 3D arch crown (`0` unvented maxima).

### 2. Minimum Vine Rib Diameter & `C¹` Organic Node Fillets (`cad_engine.py`)
- **Rib Diameter Rules:**
  - **Pure AR-GFRC (`w/c = 0.32`, `1.5%` `12 mm` chopped AR glass fiber):** Maintain **`D_rib >= 14–16 mm`** (`>= 1.2 × L_fiber`) so fibers never logjam inside curved tendrils.
  - **Ultra-Spindly Botanical Tendrils (`D_rib = 10–14 mm`):** Cast around a continuous pre-bent **`Ø2.5–3.2 mm` `316SS` or pultruded basalt wire skeleton** suspended mid-rib on miniature silicone kiss-off pips, pairing high-MOR fine-matrix GFRC (`6 mm` + `12 mm` hybrid AR fiber) with continuous ductile tensile continuity.
- **Organic `smin` Node Fillets (`k_fillet >= 0.6 * D_rib`):** Sharp boolean unions (`np.minimum(d1, d2)`) at 3D Y-bifurcations create $C^0$ re-entrant V-creases that spike tensile stress ($K_t > 2.8$) and block fiber flow. Blending curved `sdf_quadratic_bezier_rib` splines with `sdf_smooth_vine_blend(d1, d2, k_fillet)` ($k \ge 0.6\,D_{\text{rib}}$, e.g. `k = 9–12 mm` on `15 mm` ribs) generates botanical root-flare swells at every fork and reconnection—guiding fibers smoothly around corners and dropping $K_t < 1.25$.

### 3. Collapsible Hollow Bladder Cores (`Keystone Plug` + Shore 20A–25A Hollow Boot)
- Surrounding a central lantern chamber, glass vessel, or sculptural relic with an overarching 3D vine cage produces an **undercut interior belly** wider than the cage's top or bottom neck opening—locking any solid core inside forever.
- **Two-Piece Collapsible Core Solution:**
  1. Mold `S_core` as a **`5–7 mm`-wall hollow Shore 20A–25A platinum silicone bladder** whose exterior carries `360°` tapered (`8–12°`) rubber-to-rubber **window kiss-off pads** that press firmly against `S_outer` wherever open air passes between vines.
  2. During the `Gen-2` U-tube concrete pour, support the hollow bladder internally with a multi-segment rigid 3D-printed **Keystone Plug** (central tapered wedge + side segments) bolted to the top/bottom Saddle.
  3. To demold: unbolt and slide out the central **Keystone Plug** first; with its rigid interior vacated ($A_{\text{rubber}} \ll 0.65\,A_{\text{neck}}$), the soft hollow bladder folds radially inward away from the cured stone ribs and pulls effortlessly out through the narrow neck!

### 4. Keyed Zig-Zag Silicone Scalpel Seams Inside `N`-Sector Bead-and-Cove Mother Petals
- Every closed 3D vine window loop ($g \gg 1$) topologically links (`Linking Number != 0`) a 1-piece outer rubber glove—stretching uncut rubber *through* a `14 mm` green concrete arch risks snapping the stone.
- **Zero-Force Loop Unlinking:**
  - Divide the rigid PLA Mother Shell into **`N` radial/orthogonal Petals** (`N = 3..6`) sealed along every structural flange by `V12` non-bottoming **round bead-and-cove labyrinth seams** and clamped one-handedly via `10.55 mm` captive `M6` hex garages.
  - Mold or cut **keyed V-chevron / zig-zag scalpel parting seams** in `S_outer` strictly along the **hidden inner/rear meridian** of each closed 3D loop. When the `N` rigid Mother Petals unbolt and step radially outward, each zig-zag silicone seam unzips around its stone vine without threading rubber through any loop—and re-registers to `< 0.05 mm` with zero visible front flash on every repeat cast!

### Reference `cad_engine.py` 3D Vine-Tracery & Crown Air-Trap Snippet

```python
import numpy as np
from cad_engine import (
    make_grid, sdf_quadratic_bezier_rib, sdf_smooth_vine_blend,
    detect_trapped_air_maxima_3d, sdf_callable_to_smooth_mesh,
)

def vine_cage_sdf(X, Y, Z):
    # Two diverging 3D Gothic vine ribs arching outward in Y and reconnecting at (0, 0, 120)
    rib_left  = sdf_quadratic_bezier_rib(X, Y, Z, p0=(-35, 0, 0), p1=(-55, 42, 62), p2=(0, 0, 120), r0=8.5, r1=7.5)
    rib_right = sdf_quadratic_bezier_rib(X, Y, Z, p0=( 35, 0, 0), p1=( 55, 42, 62), p2=(0, 0, 120), r0=8.5, r1=7.5)
    cross_arc = sdf_quadratic_bezier_rib(X, Y, Z, p0=(-42, 28, 56), p1=(0, 52, 74), p2=(42, 28, 56), r0=7.5, r1=7.5)
    d = sdf_smooth_vine_blend(rib_left, rib_right, k_fillet=10.0)
    return sdf_smooth_vine_blend(d, cross_arc, k_fillet=9.5)

X, Y, Z, _ = make_grid(((-70, 70), (-20, 70), (-12, 132)), pitch=1.5)
air_audit = detect_trapped_air_maxima_3d(vine_cage_sdf(X, Y, Z) < 0.0, fill_axis=2, fill_dir=+1)
print("Crown riser indices needed:", air_audit["crown_maxima_indices"])
```
