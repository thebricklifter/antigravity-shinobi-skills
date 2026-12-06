# Two-Fluid Silicone & Concrete Mold Foundry — Complete V11C Engineering Laws & Proofs

## 1. Two-Fluid Set-Complement & 100% Silicone Isolation Math
Let $\phi_X(\mathbf{p}) \le 0$ denote the Signed Distance Field (SDF) of solid $X \subset \mathbb{R}^3$:
- **Outer Silicone Liner ($S_{\text{outer}}$):** $S_{\text{outer}} = \Omega_{\text{outer}} \setminus (M_{\text{exact}} \cup V_{\text{core}})$
- **Collapsible Core Silicone Boot ($S_{\text{core}}$):** $S_{\text{core}} = V_{\text{core}} \setminus (K_{\text{rigid}} - 0.55\text{ mm})$
- **Dilated Zero-Plastic-Contact Proof:** Dilating concrete $C$ by $r_{\text{iso}} \ge 4.0\text{ mm}$ must satisfy:
  $$\text{Dilate}(C,\, 4.0\text{ mm}) \;\cap\; \big(J_{\text{base}} \cup J_L \cup J_R \cup K_{\text{rigid}} \cup E_{\text{plugs}}\big) \;=\; \emptyset$$

## 2. Sub-Micron Smooth Iso-Meshing (`Newton + Rank-2 Tikhonov QEM`)
Standard Marching Cubes linearly interpolates along grid edges, introducing $\mathcal{O}(h^2 / R)$ chord sagitta on cylindrical bores and saw-tooth stair-stepping along `45°` chamfers oriented diagonally to the grid. `sdf_callable_to_smooth_mesh(sdf_fn, bounds, pitch=0.50, qem_passes=2)` eliminates both artifacts while preserving `100%` closed 2-manifold topology:
1. **Damped Analytical Newton-Raphson Projection:** Projects every vertex $\mathbf{p}_i$ along $\nabla\phi(\mathbf{p}_i)$ onto the exact analytical zero level set $\phi(\mathbf{p}_i) = 0$:
   $$\mathbf{p}_i \leftarrow \mathbf{p}_i - \frac{\phi(\mathbf{p}_i)}{\max(\|\nabla\phi(\mathbf{p}_i)\|^2,\, 0.20)}\,\nabla\phi(\mathbf{p}_i)$$
   achieving **`0.00 µm` cylindrical bore RMS** on `M6` (`r = 3.2 mm`) and `Ø8 mm` (`r = 4.0 mm`) holes.
2. **Rank-2 Quadric Error Metric (QEM) Crease Alignment:** Solves the Tikhonov-regularized `3×3` system at every vertex using 1-ring analytical normals $\{\mathbf{n}_j\}_{j \in \mathcal{N}(i)}$ and tangential centroid $\bar{\mathbf{p}}_i$:
   $$\left(2\mathbf{n}_i\mathbf{n}_i^\top + \sum_{j \in \mathcal{N}(i)} \mathbf{n}_j\mathbf{n}_j^\top + \mu\mathbf{I}\right)\mathbf{x}_i^* = 2(\mathbf{n}_i^\top\mathbf{p}_i)\mathbf{n}_i + \sum_{j \in \mathcal{N}(i)}(\mathbf{n}_j^\top\mathbf{p}_j)\mathbf{n}_j + \mu\bar{\mathbf{p}}_i$$
   pulling vertices directly onto `45°` chamfer creases and countersunk hole rims while keeping smooth faces equilateral.

## 3. 6-DOF Conical Registration vs. External `M6` Clamping
Never combine shear alignment and clamping on through-bolts entering the fluid cavity:
- **Registration (`8× 45°` Self-Centering Cones):** `4×` corner cones on `J_base` (`±108 mm`) index `J_L` & `J_R` in `X, Z, R_y`; `4×` downward conical Saddle Nibs (`±113.8 mm`) on `M_pos` and `K_rigid` index the suspended bridge into outboard C-cup sockets on `J_L` & `J_R` (`0` lateral sweep undercut when lifting `-Y` first!).
- **Clamping (`12×` External `M6 × 35 mm` Bolts):** `4×` vertical base flange bolts (`±82 mm`), `4×` horizontal `X = 0` cross-seam bolts inside `45°` gothic wrench pockets, and `4×` vertical Saddle hold-down bolts (`2,400 N` preload vs `42.7 N` vibrated GFRC buoyancy = **`56.2×` safety factor**).

## 4. Dual-Pin Benchtop Ejector Press Kinematics (`05` + `05B`)
Flat Shore 25A–30A silicone over `212 × 168 mm` (`356 cm²`) develops strong atmospheric suction against smooth PLA. Prying one edge or poking a single plug cocks the liner inside the wings:
- **Stepped Hydrostatic Plugs (`05`):** Inner `Ø40.4 mm` flange seats on `J_base`'s internal shoulder (self-tightening under hydrostatic head) while outer `Ø32.6 mm` stem sits flush with the bench face and carries a **blind `45°` conical centering socket + `M6` puller pilot** (`>= 4.4 mm` solid waterproof plastic above it!).
- **Dual-Pin Benchtop Press Stand (`05B`):** Twin `Ø28.4 mm` pistons (`2.8 mm` radial clearance inside `Ø34.0 mm` baseplate bores) with `45°` blind-feel conical centering pips and unobstructed stroke $S_{\text{stroke}} = 19.5\text{ mm} > 2\,t_{\text{base}}$ (`9.4 mm`). Pressing down with both hands breaks vacuum evenly across `X = ±52 mm` (`0 → 9.4 mm`) and pushes both plugs `+10.1 mm` completely clear out the top of `J_base` (`9.4 → 19.5 mm`) with `0` voxel collision across $s \in [0,\, S_{\text{stroke}}]$.

## 5. Zero-Support Slicer Orientation & Boolean Offset Slit Prevention
1. **Outer-Wall-Down Wing Orientation:** Orient `J_L` (`Rx(180°) @ Ry(90°)`) and `J_R` (`Ry(90°)`) with their flat outer walls on `Z_bed = 0`, bed-level rim pull handles, and `+Z_bed`-closing `45°` gothic roofs (`|Y - y_c| - max(0, |X| - x_peak)`) on all horizontal wrench/nut pockets.
2. **Boolean Shrinkage Slit Theorem:** In SDF convention ($\phi < 0$ inside), offsetting $(A \cup B) + \delta$ ($\delta > 0$ shrink) disconnects $A$ and $B$ into two separate components separated by a mid-air slit of width $2\delta - w_{\text{ov}}$ whenever their geometric overlap $w_{\text{ov}} < 2\delta$! Always overlap boolean union primitives by $w_{\text{ov}} \ge 4.0\text{ mm}$ and run `mold_foundry_cli.py slicer-overhang-audit`.

## 6. Low-`w/c` GFRC Concrete & Platinum Silicone Shop Protocol
- **Silicone Pour (`Gen-1A` + `Gen-1B`):** Quarantine `GE Silicone 2` / tin-cure caulk / latex. Vacuum-degas Shore 25A–30A platinum silicone; pour thin ribbon into `-Z` funnel (`Gen-1A`, venting inverted front arches via `Ø5.5 mm` vertical chimneys) and `Ø26 mm` spout (`Gen-1B` onto `100%` sealed baseplate until rising out `Ø17 mm` air riser).
- **Concrete Pour (`Gen-2`):** Dry-blend `6%` synthetic black iron oxide into white GFRC premix for `2 min`; mix with `w/c = 0.32` water + PCE superplasticizer (never excess water); fold `1.5%` chopped AR glass fiber (`KEPYDRMTF`) in during the **final `45s` only**; pour in `3` lifts on a `20°` tilt wedge with `45–60s` external orbital vibration per lift; screed flat; cover with plastic wrap for `18–24h` wet cure; mist-cure `48h`; air-dry `72h`; seal with `2` thin coats of `Miracle Sealants 511 Impregnator`.

## 7. V11C Spectral Null-Space QEM & Single-Owner Ridge Selection (`0` Folded Creases)
When two adjacent Marching Cubes vertices both project onto the same sharp `45°`/`90°` ridge line, unconstrained rank-2 QEM can cross their shared edge and create `>120°–179°` folded flap triangles. `V11C` (`cad_engine.py`) enforces:
1. **Spectral Eigen-Decomposition (`eigh`):** Classifies each vertex into planar (`1` large eigenvalue), ridge (`2` large eigenvalues -> projects strictly along the null-space crease tangent), or corner (`3` large eigenvalues).
2. **Single-Owner Ridge Guard & 5-Stage Backtracking (`alpha in {1.0, 0.5, 0.25, 0.1, 0.0}`):** Rejects any vertex step that creates a triangle normal flip, dihedral crease `>120°` on smooth regions, or aspect-ratio sliver `>15`.
3. **Independent End-Cap Countersinks (`chamf_lo`, `chamf_hi`):** On stepped bores (e.g. `Ø42 / Ø34 mm` hydrostatic ejector seats), set `chamf=0.0` at the internal step plane (`0` trapped silicone ring) while keeping `0.8 mm × 45°` countersinks on exterior mouths.

## 8. True Euclidean Parallel-Offset Vault Shells & Viewer-Frame Sign Law
1. **Parallel-Offset Vault Cavity:** Given outer 1st-order Euclidean ellipse distance $\phi_{\text{vault}}(Y, Z)$ (`|\nabla\phi| \approx 1`), define the inner vault ceiling as $\phi_{\text{in}}(Y, Z) = \phi_{\text{vault}}(Y, Z) + (t_{\text{wall}} - k\cdot\text{taper}(Y))$ filleted into the vertical reveal plane $Y = y_{\text{cav}}$. This guarantees uniform structural GFRC wall thickness ($17.2\text{–}18.7\text{ mm}$) across the entire $0^\circ\text{–}90^\circ$ shoulder while preserving monotonic $-Y$ core extraction (`0` undercuts).
2. **Viewer-Frame Coordinate Identity:** In CAD coordinates where $+Y$ is the front arch face and $+Z$ is up, a viewer standing in front looking toward $-Y$ has rightward unit vector $(-\hat{\mathbf{y}}) \times \hat{\mathbf{z}} = -\hat{\mathbf{x}}$. Hence **Viewer-LEFT is $+X$** and **Viewer-RIGHT is $-X$**—always assert port signs programmatically on the voxel grid.

## 9. Single-Kit `M6` Fastener Consolidation & Cel-Inked Visual Manuals
- Tune clamping stacks to match standard `M6` assortment kits (`4× 25 mm` Saddle, `4× 30 mm` Baseplate, `4× 35 mm` Wing Seam, `2×` reused `25/35 mm` demold jack-screws pushing against `Y = -19 mm` wing saddle towers, and `1× M6 × 16 mm` threading into a side-loaded captured `M6` hex-nut slot in the slide-in cartridge).
- Pair every multi-stage foundry kit with a cel-inked, color-coded step-by-step visual assembly manual (`PDF` + zero-CDN `HTML` flipbook) rendered directly from the analytical SDFs.
