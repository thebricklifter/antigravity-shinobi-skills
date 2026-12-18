# The 9 Quantitative Gothic Architecture & Stereotomy Laws (`V7 + V11`)

These laws govern every carved stone assembly, modular cathedral window/vault catalog, FEA simulation, and homography photo verification generated under `gothic-stereotomy-stonework`.

---

## Law 1 — Three-Regime Mechanical Joint Prescription (`classify_joint_mechanical_regime`)
Every mating bed between cast-stone / carved limestone blocks is prescribed from first-principles section geometry and static forces before any pin or dowel is allowed:

| Regime | Mechanical Condition | Prescribed Joint & Hardware | Why It Wins |
| :--- | :--- | :--- | :--- |
| **Regime 1A — Pure Carved Course Masonry** | Normal compression ($F_n > 0$), eccentricity inside the **Middle-Third Kern** ($\|M / F_n\| \le D/3$), minimum section width $\ge 46\text{ mm}$ | **`0` Pins!** Solid un-cored `14°` `6-Lobe Hexalith ("Torx")` boss + `2-Lobe` Shrinkage-Float boss (multi-boss courses) + stepped *Crémaillère* bed | `Ø42–43 mm` solid AR-GFRC resists `> 13.8 kN` (`> 3,100 lbf`) direct shear + `60°` rotational indexing with zero steel cost or fragile core fingers. |
| **Regime 1B — Deep Gravity-Wedged Limb Mortise** | Cantilevered arm, gargoyle, or bracket cut at its anatomical crease with mortise depth $d_{\text{mortise}} \ge 18\text{ mm}$ | **`0` Pins!** Deep `20–24 mm` solid `14°` `6-Lobe Hexalith Torx` tenon ($R_0 \ge 14\text{ mm}$) plunging along gravity-wedged axis into unbroken trunk socket | Solid `Ø38 mm` glenoid AR-GFRC tenon delivers $M_u = f_r \frac{\pi R_0^3}{4} \approx 113\text{ N}\cdot\text{m}$ (**`61×–68×` SF** against dead load) with zero roll. |
| **Regime 2 — Tension-Limited / Slender Filigree** | Narrow mullion/tracery ($< 46\text{ mm}$), eccentricity outside Middle-Third Kern ($\|M / F_n\| > D/3$), or net uplift ($F_n < 0$) | **1 Universal Slender SKU:** **`Ø1/4"` (`6.35 mm`, `\$0.06/pin`)** 316SS or pultruded fiberglass rod in **`8°` stubby gumdrops** ($L/D \le 1.2$) or **`12°` open U-troughs** inside `14°` V-joggles | Concrete is `~10×` weaker in tension than compression; shrinking rods from `Ø3/8"` to `Ø1/4"` preserves `10.8–15.6 mm` concrete cover in slender Gothic mullions. |

---

## Law 2 — `14°` `C²` Hexalith Peel Monotonicity & Shrinkage-Float Determinacy
1. **Simultaneous 6-Lobe & 6-Valley Peel Condition:**
   For a `6-Lobe Hexalith ("Torx")` boss of height $H$, mean base radius $R_0$, lobe amplitude $A_0$, and mean draft $\alpha$:
   $$R(\theta, s) = R_0 - s\tan\alpha - c_{\text{dome}}(s) + A_0\left(1 - 0.65\frac{s}{H}\right)\cos(6\theta), \qquad s \in [0, H]$$
   Choosing $\alpha = 14^\circ$ guarantees $\tan 14^\circ = 0.2493 > \frac{0.65\,A_0}{H}$, so $\partial R / \partial s < 0$ everywhere around all `6` lobes and `6` valleys (`swept_undercut_count == 0`).
2. **Differential Shrinkage Determinacy (`±2.5 mm` Cycloidal Float):**
   Curing AR-GFRC ($w/c = 0.32$) contracts linearly ($\varepsilon_{\text{sh}} \approx 6 \times 10^{-4}$), shifting span-$L$ boss spacings by `0.1–0.2 mm`. Pair **one primary `6-Lobe` boss** (constraining $(X, Y)$) with **one elongated `2-Lobe` Cycloidal Float boss** (`±2.5 mm` axial play along the span vector, tight lateral lock against $\theta_z$) for exact `0`-stress determinacy.

---

## Law 3 — `1U = 60.0 mm` Modular Lattice & Mason's Mitre-Plane Clipping
- All modular cathedral blocks snap onto multiples of **`1U = 60.0 mm`** (`1/2 U = 30.0 mm` half-light offset, matching centered mullion piers and bifurcating Y-forks).
- Adjacent bay blocks (`YM-SIL-1U`, `YM-TRN-01`, `YM-LAN-2U`, `YM-PER-PNL`) MUST be strictly SDF-clipped against exact mitre planes (`|X| <= 30.0 mm` or `|X| <= 60.0 mm`) so side-by-side bays meet flush with **`0` core interpenetration (`severe_core_overlaps == 0`)**.

---

## Law 4 — Four-Order Cavetto + Roll-Bead Limestone Cross-Sections (`gothic_filigree_primitives.py`)
Resist wind load orthogonally via deep stone section modulus ($I_{xx} \propto w \cdot d^3$) while tapering the sightline faces cleanly:
- **Order 1 (Primary Hood-Mold / Outer Arch):** `half_w = 11.5 mm`, `half_d = 27.0 mm`, frontal fillet nose `5.4 mm` (`half = 2.7 mm`), mid-chamfer roll bead `1.35 mm`.
- **Order 2 (Sub-Arch / King Mullion / Heart Spine):** `half_w = 7.6 mm`, `half_d = 23.0 mm`, frontal nose `4.2 mm` (`half = 2.1 mm`), roll bead `0.95 mm`, `2.4 mm` `Y = 0` glazing groove.
- **Order 3 (Standard Bar Mullion / Rose Wheel Rim):** `half_w = 5.8 mm`, `half_d = 19.5 mm`, frontal nose `3.4 mm` (`half = 1.7 mm`), roll bead `0.70 mm`, `2.4 mm` `Y = 0` glazing groove.
- **Order 4 (Recessed Interior Cusps & Mouchette Foils):** `half_w = 3.6 mm`, `half_d = 13.5 mm`, frontal nose `1.8 mm` (`half = 0.9 mm`).

---

## Law 5 — Four-Epoch Analytical Gothic Curve Primitives
Every window epoch in York Minster is generated analytically (never polygonalized approximations):
- **Early English Lancet:** Two-centered equilateral pointed head with recessed inward trefoil cusps (`dist2d_trefoil_lancet_cusps`).
- **Two-Centered Pointed Arch (`pointed_arch_2d` / `dist2d_pointed_arch`):** For half-span $W$ and rise $H \ge 0.85W$, arc center eccentricity $e = (H^2 - W^2)/(2W)$ and radius $R = W + e$ guarantee exact $C^1$ tangency at springing (`z_spring`) and sharp gothic apex at `(0, z_spring + H)`.
- **Geometrical Multifoil & Rose Sectors:** Analytical `cos(k·θ)`/foil circle arcs (`dist2d_multifoil_cusps`) and exact `30°` circular wedge sectors (`12 × 30° = 360°`, `YM-ROS-30`) yielding `24`-petal tracery rings without faceting.
- **Curvilinear / Flowing (*Heart of Yorkshire*):** Smooth cubic Bézier S-curves (`dist2d_cubic_bezier`) forming $C^1$-continuous `2`-course cordiform frames + cusped flame mouchette pairs (`YM-HRT-MOU` + `2 × YM-WIN-05`).

---

## Law 6 — `SE(3)` Orthonormal Port Triads, Rodrigues Twist & Simultaneous Loop Closure
- Every port $p$ declares block-local origin $\mathbf{r}_p$, outward unit normal $\hat{\mathbf{n}}_p$ (`||n|| = 1`), and orthogonal unit tangent $\hat{\mathbf{t}}_p$ (`|n · t| < 1e-5`).
- Snapping child port $c$ onto parent port $b$ with axial twist $\psi$ computes exact proper rotation $\mathbf{R}_C \in SO(3)$ (`det(R) = +1`, anti-parallel normal $\mathbf{R}_C \hat{\mathbf{n}}_c = -\mathbf{R}_B \hat{\mathbf{n}}_b$) and translation $\mathbf{t}_C = (\mathbf{R}_B \mathbf{r}_b + \mathbf{t}_B) - \mathbf{R}_C \mathbf{r}_c$.
- Across all architectural presets and dynamic vault closures (`YM-VLT-02` 5-way *tas-de-charge* springers $\to$ `YM-ARC-02` ribs $\to$ `YM-VLT-03` roof boss): **`core_overlap_pairs == 0`**, **`floating_blocks == 0`**, and **`pointed_arch_loop_closure_err_mm <= 0.25 mm`** (verified at `0.0005 mm`).

---

## Law 7 — 4-Point DLT Projective Homography Photo Registration (`rectify_and_overlay_york_photos.py`)
Never validate curved tracery against an unrectified upward-pitched photograph by visual guesswork alone:
- Pick `4` known coplanar elevation landmarks $(u_i, v_i) \leftrightarrow (X_i, Z_i)$ (sill base corners + arch-springing imposts), solve the exact `8`-equation linear projective system $\mathbf{A}\mathbf{h} = \mathbf{b}$ (`homography_matrix_from_4pts`) with `< 1e-6 px` round-trip reprojection residual, and inspect both:
  1. `H_{world -> photo}` direct stone projection over the original tilted photo, and
  2. `H_{photo -> ortho}` keystone-rectified elevation overlay (`50%` cyan-gold contour blend).

---

## Law 8 — Rankine-Kupfer 2D CST FEA, Fiber-Starvation Guard & `20°` Taper Stand-Off
Validated across 4 finite-element & Monte Carlo rigs in `simulate_joint_physics.py`:
- **`12 mm` AR-Glass Fiber-Starvation Guard:** Avoid over-fluted high-harmonic (`12-lobe`) boss micro-splines whose valley pitches fall below chopped AR-glass fiber length (`12 mm`), which starve critical root shear planes of bridging fibers; keep broad-root `6-lobe` profiles (`n = 6`).
- **Gentle Hook Corners (`R >= 8 mm`, `12°`):** Sharp `60°` dovetails concentrate Rankine tensile peaks at internal notches; use `12°` shallow hook geometry with `R = 8 mm` $C^2$ fillets for lateral tensile keys.
- **`20°` Flank + `0.25 mm` Bed-First Stand-Off:** Steep `5°` self-locking Morse tapers split brittle cast stone radially during `15 kN` post-tensioning; open mating boss flanks (`14°`–`20°`) with a `0.25 mm` bed-first clearance ensure the surrounding flat ashlar bed carries compressive preload.

---

## Law 9 — Non-Coplanar 3-Ladder Ashlar Coursing & Glenoid-Root Isolation
- **Never cut appendages arbitrarily across chest/forearm flats:** Sweep slices perpendicular to limb vector $\hat{\mathbf{a}}$ at the anatomical glenoid/hip/tail crease maximizing $\mathcal{Q}(s) = D_{\text{inscribed}}(s)^3 / A_{\text{slice}}(s)$ (`find_anatomical_appendage_neck`), keeping complete limbs monolithic inside Prusa MK4 **`SO(3)` Print-Bed OBB (`<= [210, 220, 250] mm`)**.
- **Break Continuous Horizontal Shear Planes:** Stagger independent Ventral-Left, Ventral-Right, and Posterior-Dorsal Z-altitude ladders tied by vertical `25°` *Queue d'Aronde* spine splines, keeping major mortise pockets unbroken and preserving minimum **`>= 32 mm` prong diameter** (`stereotomy-audit`).
