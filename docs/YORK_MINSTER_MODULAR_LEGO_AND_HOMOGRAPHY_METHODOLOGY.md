# York Minster `V11` Universal Gothic Window Grammar, 3D Modular LEGO Studio & Projective Homography Methodology

> **4-Epoch Gothic Architectural Decomposition (`30` Cast-Stone Blocks, `109` Ports), `SO(3)` Quaternion Port-to-Port Autofit Snapping, 4-Point DLT Projective Homography Photo Rectification, and WebGL2 `2048×2048` Chiaroscuro Shadow Mapping**
>
> **Companion Spin-Off Skill, Protocol & Codebase:**
> - [`gothic-stereotomy-stonework`](../.agents/skills/gothic-stereotomy-stonework/SKILL.md) — Dedicated reusable Antigravity skill & `gothic_stereotomy_cli.py` + [`ANTIGRAVITY_GOTHIC_STONEWORK_OPERATOR_GUIDE.md`](ANTIGRAVITY_GOTHIC_STONEWORK_OPERATOR_GUIDE.md).
> - [`NEO_MASONRY_STEREOTOMY_PROTOCOL.md`](NEO_MASONRY_STEREOTOMY_PROTOCOL.md) — `V7` Mold-Native Pure-Masonry `6-Lobe Hexalith ("Torx")` & Slender `Ø1/4"` Tension-Tie Stereotomy Laws.
> - [`examples/neo-masonry-stereotomy/`](../examples/neo-masonry-stereotomy/README.md) — Full Python CAD/Grammar compilers (`york_minster_lego_engine.py`, `york_minster_window_grammar_engine.py`, `gothic_filigree_primitives.py`, `build_york_lego_builder_html.py`, `rectify_and_overlay_york_photos.py`) & Zero-CDN 3D Builder (`studio/york_minster_lego_builder_3d.html`).

---

## 1. Architectural Problem & Core Design Thesis

Medieval English Gothic tracery evolved across four distinct structural epochs inside **York Minster** (`c. 1225 – 1472`), yet every window, portal, and rib vault is governed by a disciplined system of **stone stereotomy (`L'Art du Trait`)** where slender mullions, pointed lancet heads, radial wheels, flowing ogees, and vault tas-de-charge springers lock together along normal compression beds and V-joggled saddle joints:

1. **Early English Lancet (`c. 1250`, *Five Sisters Window*):** Tall, slender `12:1` lancets grouped beneath stepped clerestory arcades (`Plate 13`, Window 5).
2. **Geometrical Decorated (`c. 1285–1310`, *Chapter House & Nave Aisles*):** Equilateral two-centred arches subdivided into sub-arches crowning cusped trefoil, quatrefoil, sexfoil, and circular `12`-spoke Rose wheels (`Plate 13`, Windows 2, 3 & 6).
3. **Curvilinear / Flowing Decorated (`1338`, *Great West Window — 'The Heart of Yorkshire'*):** `8` lights paired into `4` sub-arches → `2` grand arches → a central **cordiform ('Heart') botanical cage** of S-curved ogee stems, paired flame mouchettes, and foliate cusps (`Plate 16` & `Plate 17`).
4. **Perpendicular / Rectilinear (`1405–1408`, *Great East Window*):** Continuous vertical super-mullions rising straight into the arch intrados across embattled horizontal transoms and rectilinear panel grids (`Plate 13`, Window 4).

![Plate 16 — 4-Point DLT Perspective-Rectified York Minster Photographs Overlaid Directly with V11 Modular LEGO Assemblies](../examples/neo-masonry-stereotomy/docs/plate_16_perspective_rectified_overlays.png)

---

## 2. Fine-Filigree Proportions & Dual-Regime `V7/V11` Port Mechanics

Early prototypes (`V8`) suffered from two physical flaws: overly thick `76 mm` tracery bars that looked chunky beside real cathedral photography, and minor coordinate drift at curved arch-head junctions. **`V11`** resolves both from first principles:

### 2.1 Authentic Cathedral Slenderness (`1U = 60.0 mm` Modular Lattice)
- **Primary / Secondary / Tertiary Roll-Molded Orders (`gothic_filigree_primitives.py`):**
  - **Outer Molded Jambs & Arch Voussoirs:** Hollow-chamfered + roll-molded stone orders framing deep shadow reveals.
  - **Primary Mullions (`34 mm` face width)**, **Secondary Sub-Mullions (`24 mm`)**, and **Tertiary Cusps / Mouchette Foils (`14–16 mm` slender filigree)** sampled on a `1.70 mm` marching-cubes grid with screen-space derivative (`dFdx`/`dFdy`) carved-arris normal shading.
  - **Continuous `Y = 0` Glazing Rebate:** Every mullion, transom, cusp, and wheel sector carries a unified `Y = 0` glazing plane with procedural leaded diamond-quarry medieval stained glass.

### 2.2 Dual-Regime Port Prescription (`109` Total Ports Across `30` Blocks)
Applying `classify_joint_mechanical_regime` across all `30` catalog stones yields two standardized port families:
1. **Structural Perimeter, Pier & Vault Ports (`46` Ports — `44` `Regime 1A` + `2` `Regime 1B`, `0` Pins):**
   - Sills, jambs, hood-mold arch voussoirs, clustered piers (`YM-VLT-01`), `5`-way *tas-de-charge* vault springers (`YM-VLT-02`), diagonal vault ribs (`YM-VLT-03`), and carved roof bosses (`YM-VLT-04`) lock via **100% solid, un-cored `14°` `6-Lobe Hexalith ("Torx")` stone bosses** (`60°` indexing steps).
2. **Slender Bar-Tracery Filigree Ports (`63` Ports — `Regime 2`, `Ø1/4"` V-Joggle):**
   - Slender `24–34 mm` mullions, lancet trefoil heads, sexfoil/quatrefoil oculi, `30°` circular `12`-spoke Rose sectors, and *Heart of Yorkshire* mouchette pairs mate via `90°` self-centering stone V-joggles reinforced by a single **`Ø1/4"` (`6.35 mm`, `\$0.06`)** stainless/fiberglass dowel inside `8°` drafted gumdrop sockets.

| Macro Proof | Stone Block | Verified Geometry & Prusa MK4 `SO(3)` Audit |
| :--- | :--- | :--- |
| ![Heart Mouchette](../examples/neo-masonry-stereotomy/docs/stl_macro_v9_heart_mouchette.png) | `YM-HRT-MOU` (*Heart of Yorkshire* Foliate Spine & Mouchette Pair) | Flowing S-curve ogee spine + cusped flame foils, closed 2-manifold, `OBB <= [210, 220, 250] mm` |
| ![Sexfoil Wheel](../examples/neo-masonry-stereotomy/docs/stl_macro_v9_sexfoil_wheel.png) | `YM-OCU-6F` (Geometrical `6`-Foil Cusped Wheel Oculus) | Slender `16 mm` inward trefoil cusps + `4` cardinal V-joggle ports |
| ![Rose Sector](../examples/neo-masonry-stereotomy/docs/stl_macro_v9_rose_sector.png) | `YM-ROS-30` (`30°` Circular `12`-Spoke -> `24`-Petal Rose Sector) | True circular wheel curvature (`12 × 30° = 360°`) replacing polygonal approximations |

---

## 3. Exact `SE(3)` Quaternion Port-to-Port Autofit & Dynamic Branching

Each port $p$ on block $B$ carries an orthonormal triad in block-local coordinates:
$$\mathcal{F}_p = \bigl(\mathbf{r}_p,\; \hat{\mathbf{n}}_p,\; \hat{\mathbf{t}}_p,\; \hat{\mathbf{b}}_p = \hat{\mathbf{n}}_p \times \hat{\mathbf{t}}_p\bigr)$$
where $\hat{\mathbf{n}}_p$ is the outward joint normal and $\hat{\mathbf{t}}_p$ is the reference tangent.

When snapping incoming block $C$'s port $c$ onto placed block $B$'s open port $b$ with user twist angle $\psi \in \{0^\circ, 60^\circ, 90^\circ, 120^\circ, 180^\circ, \dots\}$ (`se3_align_port_to_target` in `york_minster_lego_engine.py`):
1. **Anti-Parallel Normal Lock:** Incoming outward normal $\hat{\mathbf{n}}_c$ aligns strictly with $-\hat{\mathbf{n}}_b$ so the two stone beds meet flush without angular gap.
2. **Deterministic Twist About Joint Normal:** Applying Rodrigues rotation $\mathbf{R}_{\text{twist}}(\hat{\mathbf{n}}_b, \psi)$ rotates $C$'s tangent $\hat{\mathbf{t}}_c$ around the joint axis, enabling **3D perpendicular vault branching (`+90°`)**, **Hexalith `6`-lobe indexing (`+60°`)**, and **left/right ogee mirror flipping (`180°`)**:
   $$\mathbf{R}_C = \mathbf{R}_B \begin{bmatrix} -\hat{\mathbf{n}}_b & \mathbf{R}_{\text{twist}}(\psi)\hat{\mathbf{t}}_b & -\hat{\mathbf{n}}_b \times \bigl(\mathbf{R}_{\text{twist}}(\psi)\hat{\mathbf{t}}_b\bigr) \end{bmatrix} \begin{bmatrix} \hat{\mathbf{n}}_c & \hat{\mathbf{t}}_c & \hat{\mathbf{b}}_c \end{bmatrix}^\top, \qquad \mathbf{t}_C = (\mathbf{R}_B \mathbf{r}_b + \mathbf{t}_B) - \mathbf{R}_C \mathbf{r}_c$$
3. **Zero-Overlap & Zero-Floating Guarantee (`test_york_lego_chunin.py` & `test_from_scratch_3d_autofit.py`):**
   - Across all **`9/9` architectural & 3D vault presets** (*Heart of Yorkshire 8L*, *Chapter House 5L*, *Nave Geometrical 3L*, *Great East Perpendicular 9L*, *Five Sisters 5L*, *South Transept Rose + 3L*, *3D Vaulted Portico*, *3D Quadripartite Crossing Cage*, and *Custom `2–9` Light Compiler*), `core_overlap_pairs == 0` and `floating_blocks == 0`.

---

## 4. 4-Point Direct Linear Transform (`DLT`) Projective Homography Verification

Cathedral interior and exterior photographs always exhibit **upward camera pitch (keystone convergence)** and **horizontal yaw foreshortening**. Comparing an orthographic CAD elevation directly to a raw tilted photograph produces false apparent misalignment.

In `rectify_and_overlay_york_photos.py`, we solve the exact $3 \times 3$ **planar projective homography** $\mathbf{H}$ mapping 4 architectural datum landmarks in photo pixel space $(u_i, v_i)$ (left/right sill corners and left/right arch-springing imposts) to canonical window elevation coordinates $(X_i, Y_i)$:
$$\lambda_i \begin{bmatrix} X_i \\ Y_i \\ 1 \end{bmatrix} = \mathbf{H} \begin{bmatrix} u_i \\ v_i \\ 1 \end{bmatrix}, \qquad \mathbf{A}\mathbf{h} = \mathbf{0} \quad (\text{8-equation exact SVD/least-squares DLT})$$
Warping each photograph via $\mathbf{H}^{-1}$ removes perspective keystoning so the live `V11` WebGL2 stone cages can be overlaid directly at `50%` cyan-edge blend (`Plate 16`), confirming alignment of mullion centers, arch springings, Rose wheel spokes, and the *Heart of Yorkshire* cordiform geometry.

---

## 5. Evocative Chiaroscuro, Cathedral Sunbeam & Exterior Shadow Mapping (`Plate 17`)

![Plate 17 — Exterior Gable Relief, Chiaroscuro Backlit Stained-Glass Interior & 2048x2048 PCF Shadow-Mapped 3D Crossing Cage](../examples/neo-masonry-stereotomy/docs/plate_17_heart_exterior_interior_and_shadow_cage.png)

Inside `studio/york_minster_lego_builder_3d.html` (`build_york_lego_builder_html.py`), a real-time **WebGL2 `2048×2048` Percentage-Closer Filtered (`3×3` PCF) depth-shadow pass** drives three physically distinct architectural lighting regimes:
- **Chiaroscuro Backlit Interior:** Darkened limestone nave interior (`ambient = 0.14`) where luminous stained-glass lancets & rose petals glow against deep silhouette mullions—matching York Minster interior photography.
- **Cathedral Sunbeam:** Low-altitude directional sun (`azimuth = 32°, elevation = 28°`) raking crisp oblique stone shadows across deep hollow-chamfered jambs and quadripartite vault ribs onto the tiled cathedral floor.
- **Exterior Gable Daylight:** High-contrast sculptural exterior daylight emphasizing carved hood-moldings, roll-molded orders, and `V7` joint reliefs.
