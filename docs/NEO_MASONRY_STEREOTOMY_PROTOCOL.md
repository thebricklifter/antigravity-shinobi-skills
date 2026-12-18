# Mold-Native Pure-Masonry & Non-Coplanar 3D Stereotomy Protocol (`V7`)

> **Master-Mason Computational Stereotomy, Mold-Native Cast-Stone Joinery, Pure-Masonry Middle-Third Kern Mechanics, Anatomical Glenoid-Root Mortise-and-Tenons, and Mesh-Agnostic Kinematic/Stereotomy CLI Verification**
>
> **Associated Antigravity Skills & Codebase:**
> - [`gothic-stereotomy-stonework`](../.agents/skills/gothic-stereotomy-stonework/SKILL.md) — Spin-off skill packaging the 9 Gothic Stereotomy Laws, analytical curve primitives (`gothic_filigree_primitives.py`, `sdf_primitives.py`), and CLI (`catalog-audit`, `autofit-3d-audit`, `joint-prescribe`, `homography-check`, `export-catalog-stls`).
> - [`two-fluid-mold-foundry`](../.agents/skills/two-fluid-mold-foundry/SKILL.md) — `V11D + V7` SDF/Stereotomy primitives (`sdf_hexalith_torx_boss`, `sdf_cycloidal_float_boss`, `sdf_drafted_cone_socket`, `sdf_open_u_trough`, `classify_joint_mechanical_regime`, `compute_min_obb_dims`, `find_anatomical_appendage_neck`, `find_optimal_saddle_cut_z`) & CLI gates (`stl-audit`, `kinematic-audit`, `stereotomy-audit`).
> - [`webgl-cad-turntable-studio`](../.agents/skills/webgl-cad-turntable-studio/SKILL.md) — Zero-CDN WebGL2 3D exploded/X-ray assembly studios, `kinematic-manifest-check`, `jsc-verify`, and `2×`-SSAA binary `.stl` macro proof rasters.
> - [`examples/neo-masonry-stereotomy/`](../examples/neo-masonry-stereotomy/README.md) — Portable Python CAD generators (`5` Architectural Cast-Stone Flows + `19`-Block `3`-Foot Prusa MK4 Monument + `12`-Assembly York Minster *L'Art du Trait* Library), verified JSON audit ledgers, and self-contained WebGL2 studios.

---

## 1. Core Thesis: Pure Cast-Stone Masonry First (`Zero Redundant Coaxial Pins`)

When assembling custom-cast alkali-resistant glass-fiber-reinforced concrete (**AR-GFRC**: $f'_c \ge 45\text{ MPa}$ compression, $\tau_u \approx 9.5\text{ MPa}$ direct shear, $f_r \approx 21\text{ MPa}$ flexural MOR), borrowing woodworking or steel-fabrication habits leads to three classic mistakes:
1. **Redundant Coaxial Dowels Weakening Stone Bosses:** Boring a `Ø15.6 mm` `8°` tapered pin socket down the center of a `Ø43 mm` carved stone boss removes `191 mm²` (`14%–26%`) of solid AR-GFRC shear area while adding **zero** uplift resistance in an ungrouted outward-flaring cone and introducing fragile rubber fingers inside the silicone mold.
2. **Straight `0°` Cylindrical Channels Seizing on Demold:** Hydrating low-water concrete ($w/c = 0.32$) contracts radially ($\varepsilon_{\text{sh}} \approx 6 \times 10^{-4}$), clamping `0°` cylindrical mandrels with `~500 lbf` collet friction and tearing slender Shore 25A silicone cores ($L/D > 2.5$).
3. **Coplanar Horizontal "Pancake" Slicing & World-Axis `AABB` Amputations:** Slicing 3D monuments at flat global Z-altitudes creates continuous horizontal shear planes, splits shoulder sockets in half, severs `< 32 mm` jaw/fin prongs, and unnecessarily amputates diagonal limbs whose world-axis `AABB` exceeds `250 mm` even when their true `SO(3)` Oriented Bounding Box (`OBB`) fits easily on a Prusa MK4 bed (`250 × 210 × 220 mm`).

![Plate 10 — Mold-Native Pure-Masonry V7: Shrinkage Peel Physics, 3-Regime Connector Mechanics & 5-Flow Swept Cross-Sections](../examples/neo-masonry-stereotomy/docs/plate_10_mold_native_demold_and_kinematics.png)

---

## 2. The Three-Regime Mechanical Joint Law (`classify_joint_mechanical_regime`)

Every block-to-block interface is classified from first-principles statics before any connector is prescribed:

| Mechanical Regime | Governing Condition | Prescribed Masonry & Hardware | Why It Wins |
| :--- | :--- | :--- | :--- |
| **Regime 1A — Pure Carved Course Masonry** | Compressive normal load ($F_n > 0$) with eccentricity inside the **Middle-Third Kern**: $\|M / F_n\| \le D / 3$ | **`0` Pins!** `100%` solid un-cored `14°` `6-Lobe Hexalith ("Torx")` primary boss + `2-Lobe` Shrinkage-Float secondary boss + stepped `Crémaillère` bed | Un-cored `Ø42–43 mm` AR-GFRC boss resists `> 13.8 kN` (`> 3,100 lbf`) shear + `60°` torsional lock with zero metal hardware and effortless open-cup silicone peel. |
| **Regime 1B — Deep Gravity-Wedged Limb Mortise** | Cantilevered appendage cut at its anatomical root with a gravity-wedged solid `Torx` tenon ($d_{\text{mortise}} \ge 18\text{ mm}$, $R_0 \ge 14\text{ mm}$, flexural $\text{SF} \ge 8\times$) | **`0` Pins!** Solid `20–24 mm`-deep `14°` `6-Lobe Hexalith Torx` tenon plunging along an upward-outward gravity-wedged axis into an unbroken trunk socket | A solid `Ø38 mm` AR-GFRC glenoid tenon resists $M_u = f_r \frac{\pi R_0^3}{4} \approx 113\text{ N}\cdot\text{m}$ vs. `~1.8 N·m` limb dead-load moment (**`61×–68×` safety factor**) and `0` roll (`6` lobes). |
| **Regime 2 — Tension-Limited Concrete Only** | Eccentricity exits the Middle-Third Kern ($\|M / F_n\| > D / 3$), live uplift acts on the joint, or section narrows below `48 mm` | **1 Universal Slender SKU:** **`Ø1/4"` (`6.35 mm`, `\$0.06/pin`)** 316SS or pultruded fiberglass rod in `8°` stubby gumdrops ($L/D \le 1.2$) or `12°` open U-troughs | Concrete is `~10×` weaker in tension than compression; shrinking from `Ø3/8"` to `Ø1/4"` preserves `10.8–15.6 mm` stone cover inside `44 mm` Gothic mullions and `14–22 mm` sculpted jaws. |

![2x-SSAA Binary STL Macro — 100% Solid Un-Cored 14-Deg 6-Lobe Hexalith Torx Cast-Stone Boss](../examples/neo-masonry-stereotomy/docs/stl_macro_solid_torx_boss.png)

---

## 3. Mold-Native Concrete Demold & Shrinkage-Float Physics

### 3.1 Strict Peel Monotonicity of `14°` `C²` `6-Lobe Hexalith ("Torx")` Stone Bosses
A carved `6-Lobe Hexalith ("Torx")` stone boss of height $H$, mean base radius $R_0$, lobe amplitude $A_0$, and mean draft $\alpha$ has smooth polar profile:
$$R(\theta, s) = R_0 - s\tan\alpha - c_{\text{dome}}(s) + A_0\left(1 - 0.65\frac{s}{H}\right)\cos(6\theta), \quad s \in [0, H]$$
Differentiating with respect to the mold extraction coordinate $s$ yields:
$$\frac{\partial R}{\partial s} = -\tan\alpha - c'_{\text{dome}}(s) - \frac{0.65\,A_0}{H}\cos(6\theta) \le -\tan\alpha + \frac{0.65\,A_0}{H}$$
Choosing $\alpha = 14^\circ$ ($\tan 14^\circ = 0.2493 > 0.166$ for course bosses $H = 12.5\text{ mm}, A_0 = 3.2\text{ mm}$, and $0.2493 \gg 0.095$ for deep limb tenons $H = 21\text{ mm}$) guarantees $\partial R / \partial s < 0$ **around all 6 lobes and all 6 valleys simultaneously** (`swept_undercut_count == 0`).

### 3.2 Primary `6-Lobe` Datum + Secondary `2-Lobe` Shrinkage-Float Pair
Whenever two bosses sit on the same rigid stone bed separated by center-to-center span $L$, differential concrete curing shrinkage ($\Delta\varepsilon \approx 0.06\%$) shifts their spacing by $\Delta L \approx 0.1\text{–}0.2\text{ mm}$. Pairing **one `6-Lobe Hexalith Torx` primary boss** (locking $(X, Y)$ translation) with **one elongated `2-Lobe` Cycloidal Float boss** (`±2.5 mm` longitudinal float along the inter-boss vector, tight lateral lock preventing $\theta_z$ rotation) achieves **exact kinematic determinacy without shrinkage wedging or cracking**.

### 3.3 `8°` Stubby Gumdrop Sockets & `12°` Open-Surface U-Troughs (Regime 2 Only)
- **Short Tension/Shear Sockets (`sdf_drafted_cone_socket`):** Positive `8°` conical taper ($\tan 8^\circ = 0.1405 \approx 234\,\varepsilon_{\text{sh}}$) with $L/D \le 1.2$ and a `3 mm` rounded tip breaks `100%` of curing-shrinkage normal contact within `< 0.2 mm` of silicone peel.
- **Long Tension Ties & Keeper Bars (`sdf_open_u_trough`):** Any run with $L/D > 1.2$ is molded as an exterior/bed-face **`12°`-drafted open U-trough** sealed by the mating stone course (`0` enclosed tunnels, `0` sacrificial sleeves).

---

## 4. Non-Coplanar 3D Monument Stereotomy & Glenoid-Root Limb Isolation

![Plate 11 — 3-Foot Godzilla Prusa MK4 Non-Coplanar 3D Stereotomy & Monolithic Glenoid-Root Torx Tenons](../examples/neo-masonry-stereotomy/docs/plate_11_godzilla_3ft_mk4_stereotomy_proof.png)

### 4.1 Isolate Appendages at Their True Anatomical Root (`find_anatomical_appendage_neck`)
Instead of letting horizontal torso courses slice through shoulders or forearms—or leaving an awkward thin strip of chest/shoulder attached to an arm—`find_anatomical_appendage_neck` sweeps planes perpendicular to the appendage's skeletal vector $\hat{\mathbf{a}}$ right at the **anatomical glenoid / hip / tail-curl crease**, maximizing the structural figure of merit:
$$\mathcal{Q}(s) = \frac{D_{\text{inscribed}}(s)^3}{A_{\text{slice}}(s)}$$
where $D_{\text{inscribed}}^3$ tracks flexural section modulus and $1 / A_{\text{slice}}$ rejects torso-flange bleed:
- **Zero Chest/Shoulder Strip:** The cut lands cleanly in the anatomical crease (`73.8 mm` Left glenoid root, `71.8 mm` Right glenoid root on the `3`-foot Godzilla monument).
- **Exact `SO(3)` Print-Bed Oriented Bounding Box (`compute_min_obb_dims`):** Evaluating true `SO(3)` OBB orientations (including resting the flat shoulder cut face or tilted PCA eigenvectors on the PEI sheet) proves both **complete shoulder-to-claw arms** fit intact on a Prusa MK4 (`Left Arm OBB = [190.2, 200.9, 225.2] mm <= [210, 220, 250] mm`, `Right Arm OBB = [163.8, 176.9, 199.4] mm`)—eliminating mid-forearm cuts!

![2x-SSAA Binary STL Macro — Monolithic Left Arm Cut at Glenoid Shoulder Crease with 21 mm Solid 6-Lobe Torx Tenon](../examples/neo-masonry-stereotomy/docs/stl_macro_glenoid_left_arm.png)

### 4.2 Three-Ladder Non-Coplanar Multi-Altitude Ashlar Coursing
Real master stonemasons break horizontal bed joints across structural zones so courses interlock in 3D shear and major sockets remain monolithic:
- **Independent Z-Altitude Ladders:** Stagger **Left Ventral** (`Z = 0 → 170 → 338 → 496 → 708 mm`), **Right Ventral** (`Z = 0 → 194 → 368 → 534 → 708 mm`), and **Posterior Dorsal Spine** (`Z = 0 → 236 → 432 → 527 → 672 → 845 mm`), tied across the coronal plane by an internal **`25°` vertical `Queue d'Aronde` spine spline**.
- **Unbroken Shoulder-Girdle Socket Blocks:** Because Left and Right courses step independently, both `12_L496_Left_Shoulder_Socket` (`212 mm` tall) and `14_R534_Right_Shoulder_Socket` (`174 mm` tall) house their `21 mm`-deep female `Torx` arm mortises inside **one unbroken block**.
- **Single-Island Dorsal Canyon & Sub-Mandibular Saddle Routing (`find_optimal_saddle_cut_z`):** Automatically locates horizontal/inclined cuts where `n_2d_islands == 1` and `max_inscribed_diam >= 48 mm`—routing the head seam below the lower jaw (`Z = 708 mm`, keeping the roaring head monolithic) and landing dorsal spine cuts cleanly in inter-fin saddles (`0` severed fin tips).

---

## 5. Automated 4-Gate CLI Verification Pipeline

```mermaid
flowchart TD
    A["1. Analytical SDF / Voxel Stereotomy<br/>(Regime 1A/1B Solid Torx + Non-Coplanar Ladders)"] --> B["2. Gate 1: stl-audit<br/>(Closed 2-Manifold + Exact SO(3) Print-Bed OBB)"]
    B --> C["3. Gate 2: kinematic-audit<br/>(16-Pose Swept Assembly + 0 Mold-Cheek Undercuts)"]
    C --> D["4. Gate 3: stereotomy-audit<br/>(Mesh-Agnostic 3D Seam Dilation, 0 <32mm Prongs, Pin Cap)"]
    D --> E["5. Gate 4: kinematic-manifest-check + jsc-verify<br/>(WebGL2 Trajectory Parity + Headless JSC + 2x STL Macro)"]
```

```bash
# Gate 1: Closed 2-Manifold & Exact SO(3) Print-Bed OBB Fit (Prusa MK4 = 250x210x220 mm)
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py stl-audit \
  --stl-dir ./models_stl/16_godzilla_3ft_mk4_blocks --bed-mm 250,210,220 --output /tmp/stl_audit.json

# Gate 2: 16-Pose Swept Rigid-Body Assembly & Per-Cheek Silicone Demold Undercut Audit
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py kinematic-audit \
  --spec-json ./cad/godzilla_3ft_mk4_kinematic_manifest.json --pitch 3.0 --sweep-mm 60.0 --poses 16 \
  --output /tmp/kinematic_audit.json

# Gate 3: Mesh-Agnostic 3D Stereotomy Gate (0 Caller Seam Hints — Auto-Discovers All 3D Interfaces!)
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py stereotomy-audit \
  --blocks-dir ./models_stl/16_godzilla_3ft_mk4_blocks --source-stl ./data/godzilla_scan.stl \
  --target-height-mm 914.4 --min-block-mm 95.0 --min-seam-diam-mm 48.0 --min-prong-diam-mm 32.0 \
  --max-pins 1 --output /tmp/stereotomy_audit.json

# Gate 4: WebGL2 Kinematic Manifest Check, Headless JSC Audit & 2x-SSAA Binary .STL Macro Proof
python3 .agents/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py kinematic-manifest-check \
  --manifest ./reports/hexalith_v7_webgl_manifest.json --output /tmp/webgl_manifest_audit.json

python3 .agents/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py jsc-verify \
  --html ./studio/godzilla_3ft_mk4_assembly_3d.html --mode inline --output /tmp/jsc_godzilla.json
```
