# Antigravity Continuation & Engineering Rules (`Two-Fluid Mold Foundry V12.5` + `Gothic Stereotomy & York Minster V11`)

> **AUTOMATIC HANDOFF MEMORY FOR ANY NEW DEVICE / CONVERSATION:**
> Opening this repository in Google Antigravity automatically loads this file so you can **pick up right where we left off** across both the **Two-Fluid Concrete Mold Foundry (`V12.5`)** and **Gothic Architecture / Computational Stone Stereotomy (`V11 + V7`)** without re-explaining hardware, printer beds, active print waves, or engineering laws.

---

## 1. First-Run Setup on a New Device
If you just cloned this repository onto a new machine, run:
```bash
make setup
```
This installs all **21 Shinobi, Foundry & Stereotomy skills** (`.agents/skills/*`) into `~/.gemini/config/skills/` and runs verification gates across `mold_foundry_cli.py`, `gothic_stereotomy_cli.py`, `cad_studio_cli.py`, and the tracked `.STL` / WebGL2 archives.
- **Concrete Foundry Quickstart & Prompt Playbook:** [`docs/ANTIGRAVITY_CONCRETE_FOUNDRY_OPERATOR_GUIDE.md`](docs/ANTIGRAVITY_CONCRETE_FOUNDRY_OPERATOR_GUIDE.md)
- **Gothic Stonework Quickstart & Prompt Playbook:** [`docs/ANTIGRAVITY_GOTHIC_STONEWORK_OPERATOR_GUIDE.md`](docs/ANTIGRAVITY_GOTHIC_STONEWORK_OPERATOR_GUIDE.md)
- **Master `29`-Law Mold Methodology (`V12.5`):** [`docs/TWO_FLUID_MOLD_DESIGN_METHODOLOGY.md`](docs/TWO_FLUID_MOLD_DESIGN_METHODOLOGY.md)
- **Master Gothic `V11 + V7` Protocols:** [`docs/YORK_MINSTER_MODULAR_LEGO_AND_HOMOGRAPHY_METHODOLOGY.md`](docs/YORK_MINSTER_MODULAR_LEGO_AND_HOMOGRAPHY_METHODOLOGY.md) · [`docs/NEO_MASONRY_STEREOTOMY_PROTOCOL.md`](docs/NEO_MASONRY_STEREOTOMY_PROTOCOL.md)
- **All `23` Tracked Sconce `.STL` Runs:** [`examples/two-fluid-mold-foundry/stl_runs/README.md`](examples/two-fluid-mold-foundry/stl_runs/README.md)

---

## 2. Live Project State — Two-Fluid Mold Foundry (`Option 2A V3 Slim` Solar Concrete Sconce)

### Target Product
An outdoor architectural **Matte-Black AR-GFRC Cast-Concrete Stained-Glass Solar Wall Sconce** (`186 × 78 × 168 mm` parallel-offset Gothic vault, `17.2–18.7 mm` uniform stone wall, 5-layer rainwater shedding, indirect Matte-White parabolic COB LED reflector, French-cleat wall mount), cast via **Two-Fluid Tooling** (`3D-Printed PLA → Shore 25A–30A Platinum Silicone Liner & Collapsible Core Boot → w/c = 0.32 AR-GFRC Concrete` so wet concrete touches `100%` silicone and `0%` rigid plastic).

### Print Wave Status & Immutability Boundaries (`Dual-Horizon Protocol`)
1. **Wave 1 — Stage-1A Outer Silicone Mold (`examples/two-fluid-mold-foundry/stl_runs/01_wave1_stage1a_outer_silicone_mold/`, `7` PLA `.STL`s) — ✅ PRINTED & FROZEN:**
   - `01` Positive Master, `02` Outer Mother Baseplate, `03` Left Wing, `04` Right Wing, `05` Stepped Ejector Plugs (`×2`), `06` Dual-Pin Ejector Press Stand, and `06B_PASS4` Wide-Open Silicone Cascade Funnel (`18.45 mm` unpinched throat).
   - **Rule:** NEVER modify mating interfaces of Wave-1 `01–06` (`02 + 03 + 04` are reused in Stage-2 Concrete casting via `11_Batch2` retro-fit clamps!).
2. **Wave 2 — `Batch 2` Inner Core Boot, Concrete Pour Tools, `PETG` Sconce Hardware & Clamp Kit (`examples/two-fluid-mold-foundry/stl_runs/02_wave2_batch2_v12_3_stamped_production/`, `11` `.STL`s) — 🚀 IN ACTIVE PRODUCTION (`V12.3` FROZEN):**
   - Physically stamped with `V12.3` zero-island `45°` Part ID Cartouches (`<·> 01..05` Mold #2 PLA; `▲ 06..07` Concrete Wedge & `21.15 mm` Hopper PLA; `✦•• 08..10` Outdoor Sconce `PETG`; `>< 11` `12`-Jaw Wave-1 Clamp Upgrade Kit PLA).
   - `01_Batch2` is printed; `02_Batch2` & `03_Batch2` are printed/printing on the Prusa MK4; `04_Batch2`–`11_Batch2` match `01–03` `100%`. **Do NOT alter `Batch 2` mating coordinates (`Y = 12 & 36 mm` cross-bolts, `z_rib = 6.5 & 161.5 mm`, `±100.6 / ±113.5 mm` dual saddle ears) unless starting a separate clean-sheet `V5` or new product!**
3. **Bench R&D Coupons & Next-Gen Standards (`examples/two-fluid-mold-foundry/stl_runs/03_bench_rd_fastener_and_amphitheater_coupons/`, `5` `.STL`s) — ✅ BENCH-TESTED & CODIFIED FOR ALL FUTURE BUILDS:**
   - Prusa MK4 `25`-minute Dual-System Seam Test Rig (`0°` `M6` Bolt Trench + `120°` Nut V-Cradle vs. Self-Threading `R = 5.8 mm` Capstan Zip-Tie Saddle) printed & tested on bench -> directly inspired **Laws 26–29 (`V12.3–V12.5`)**!

---

## 3. Shop Printers, Hardware Kit & Mandatory Mold Design Rules (`Laws 1–31`)

Whenever generating or modifying **any** new mold, funnel, clamp, or cast-concrete part in this workspace:
1. **Printers & Slicing:** Target **Prusa MK4 (`250 × 210 × 220 mm`)** and **Prusa MK3S+ (`250 × 210 × 210 mm`)**, `0.4 mm` nozzle, pre-oriented flat on `Z_bed = 0` with **`Supports: None`** (`verified by stl-audit & slicer-overhang-audit`).
2. **Standard Shop Fastener Kit:**
   - **`ISO 7380 M6` Black-Oxide Button-Head Socket Screws** (`d_k = 10.50 mm` domed head, `k = 3.30 mm` tall, **`4.0 mm` Allen L-key** `25 × 70 mm`, lengths `8, 12, 16, 20, 25, 30, 35, 40 mm`) + **`ISO 7089 M6` Flat Washers (`Ø12.00 × 1.60 mm`)** + **Plain `ISO 4032 M6` Hex Nuts (`10.0 mm` AF × `5.2 mm`)** *(avoid Nyloc nuts inside printed captive pockets; skip split lock washers against bare PLA)*.
3. **Mandatory `V12.1–V12.5` Bench-Hardened Laws (Enforced Automatically by `mold_foundry_cli.py`):**
   - **Dedicated Funnels (`Law 22`):** Unpinched insert-deck cascade funnels (`>= 16.5 mm` throat + rear waterfall apron) for silicone; wide-aperture (`>= 50 mm` mouth, `>= 18–21 mm` throat) hoppers + `9 mm` tilt-wedge vibration toe-stop for chunky AR-GFRC concrete (`ergonomics-audit`).
   - **Zero-Fall Captive `M6` V-Cradles & `0°` Bolt-Action Trenches (`Law 24B`):** Solid axial push-bearing floors (`nut can NEVER fall into cavity`), `120°` hex V-cradles (`<= 0.35 mm` eccentricity, sills outside `5.774 mm` nut corners), and `L_trench >= L_bolt + H_head + 4 mm`.
   - **Standardized Zero-Island `45°` Part ID Cartouches (`Law 26` — `id-audit --require-stl`):** Auto-stamp every `.STL` above `Z_bed >= 2.5 mm` on dry exterior faces with right-handed `[FAMILY TOTEM] [STENCIL #] [ARROW]` (`n_comp == 1` zero floating islands, `0.00 cm²` overhang; `••` tactile dots on `PETG`).
   - **Dynamic Seam Fastener Selection (`Law 27` — `fastener-select`):** Choose dynamically between `M6_BOLT_TRENCH_V_CRADLE` (concrete/vibrated/buoyancy/high-cycle) and `CAPSTAN_ZIP_TIE_SADDLE` (`1.50× T_pull` around `R >= 5.8 mm` capstan drums in `25.5 mm` compact flanges for unvibrated silicone & curved petals).
   - **Zero-Weep Multi-Barrier Baseplates (`Law 28` — `baseplate-seal-audit`):** Zero `X = 0` bottom split-chamfer gutter (`sdf_dry_only_split_chamfer`), `3.2 mm` raised inner coining land (`+0.20 mm` flange relief), `45°` Gibbs capillary-break moat + `2.00 mm` uphill bead, `2.15 × 1.35 mm` `Ø1.75 mm` TPU / `Ø2.0 mm` O-ring / Vaseline gasket channel, `360°` `+3.50 mm` corbeled Bathtub containment skirt, and `<= 105 mm` (`88.2 mm`) perimeter bolt spacing.
   - **`131.6°` Allen-Wrench Amphitheater & `Ø13.20 mm` Washer Seat (`Law 29` — `wrench-swing-audit`):** Flare trench side walls `>= 60°` above `Z_bolt + 1.2 mm` (`>= 110°` swing = `2+` hex flats/stroke), cut an open **`7.8 mm` axial speed-keyway** through the outer end wall (`360°` long-arm spin-down), provide **`Ø13.20 mm` flat `180°` washer-ready spotfaces** + **`0.55 mm` micro fillet relief** (`NEVER` wide `45°` cones under button/cap heads!), and sink resting-face bolts inside `Z_bed = 0` sequential-chord-bridged flush counterbores (`sdf_m6_seq_bridge_flush_cbore_z0`).
   - **Zero Boolean Slivers, Positive Feature-Presence Proof & `< 950k` Planar Decimation (`Law 30`, `V12.6` — `sliver-audit` + `feature-audit` + `decimate_planar_manifold_mesh`):** Before deploying any `.STL` to Desktop, run `decimate_planar_manifold_mesh` + `stl-audit --max-triangles 950000` (avoiding PrusaSlicer's `1M` simplify prompt), `sliver-audit` (`0` persistent `< 1.40 mm` Boolean spikes or attached razor fins `>= 1.80 mm` tall), and `feature-audit --render-proof-dir` verifying `must_exist` / `must_be_empty` bounding boxes on actual binary `.STL` vertices — plus visually inspect every rendered `Top-Down Heightmap + Elevation` PNG.
   - **Structural Choke-Neck & Clamp Statics Gates (`Law 31`, `V12.7` — `neck-audit` + `clamp-audit`):** Never ship printed clamps or load-bearing parts with hairline CSG union necks (`neck-audit`: `0` 3D-EDT lobe splits `< 2.40 mm` general / `< 3.20 mm` PLA clamps), heel-first see-saw prying (`g_heel >= g_work + 1.50 mm`), Z-layer tension, or unbraced cantilevered hook bolts (`bolt_offset > 1.5 mm` requires `backstop_gap <= 0.20 mm`, `lever_height >= 1.5 * offset`, `clearance >= 1.20 mm`). Prefer shop bar clamps / straps for legacy retrofits unless both `neck-audit` and `clamp-audit --require-stl` pass.
   - **True Layer-1 Seating, Gravity Saddle Load-Path & Indirect Chamber Optics (`Laws 32–34`, `V12.10` — `slicer-overhang-audit` + `load-path-audit` + `chamber-optics-audit`):** Enforce true `<= 0.15 mm` Layer-1 bed contact + `0.50 mm` cantilever continuity (`0` mid-air islands, `0` vestigial top tabs), `>= 15–34 cm²` symmetric upper vault compression saddle + `<= 0.85 mm` snug floor clamp seat + `>= 15–41 mm` solid header above French cleats (`load-path-audit`), and rear-aiming indirect COB valances (`<= 5%` direct glare, `0.0%` on `V12.9.1`, `<= 5%` L/R shroud asymmetry via `chamber-optics-audit`).
   - **Visual Verification (`webgl-cad-turntable-studio` + `sexy-jutsu`):** Verify interactive WebGL2 studios via `cad_studio_cli.py jsc-verify` (`full seal/trench/nut fidelity, zero box-proxy omissions`) and inspect every rendered proof plate multimodally before delivery.

---

## 4. Gothic Architecture Analysis, `V7` Pure-Masonry & `V11` York Minster Stonework (`gothic-stereotomy-stonework`)

Whenever analyzing Gothic windows/vaults, decomposing masonry structures into printable blocks, rectifying architectural photos, or extending `examples/neo-masonry-stereotomy/`:
1. **Skill & CLI Entrypoints:** Invoke `/gothic-stereotomy-stonework` (`.agents/skills/gothic-stereotomy-stonework/SKILL.md`), importing `gothic_filigree_primitives.py` & `sdf_primitives.py` from `resources/` and verifying with `gothic_stereotomy_cli.py` (`catalog-audit`, `autofit-3d-audit`, `joint-prescribe`, `homography-check`, `export-catalog-stls`).
2. **Modular `1U = 60.0 mm` York Minster `V11` Kit (`30` Blocks, `109` Ports, `9` Verified Presets):**
   - Strictly clip bay modules against exact mitre planes (`|X| <= 30 / 60 mm`) so `9/9` architectural presets (*Heart of Yorkshire 8L*, *Chapter House 5L*, *Nave Geometrical 3L*, *Great East Perpendicular 9L*, *Five Sisters 5L*, *South Transept Rose*, *3D Glazed Vault Cage*, *Chapter House Vault*, *Flying Buttress + Gargoyle*) and Custom `2–9` Light Windows assemble with **`0` core overlaps**, **`0` floating blocks**, and **`0.0005 mm` arch loop-closure error**.
3. **`V7` Pure-Masonry Joint Prescription (`Regime 1A / 1B / 2`):**
   - Compression courses & piers (`>= 46 mm`, inside Middle-Third Kern) use **`0` pins** (`100%` solid `14°` `6-Lobe Hexalith Torx` + `2-Lobe` Cycloidal Shrinkage-Float); glenoid limbs use deep `>= 18 mm` solid `Torx` tenons; slender `< 46 mm` filigree tracery (`4`-order cavetto + roll-bead profiles) uses `Ø1/4"` (`6.35 mm`) V-joggle dowels (`8°` stubby gumdrops `L/D <= 1.2` or `12°` open U-troughs). Avoid `12-lobe` narrow micro-splines (`< 12 mm` fiber starvation) and `5°` wedge tapers (`use 14°–20° flanks + 0.25 mm bed-first stand-off`).
4. **4-Point DLT Homography & WebGL2 Chiaroscuro:** Validate photo overlays only after exact $3 \times 3$ planar projective homography rectification (`homography-check` residual `< 1e-4 px`) and verify `examples/neo-masonry-stereotomy/studio/york_minster_lego_builder_3d.html` (`2048×2048` PCF shadows) with `jsc-verify --mode standalone` after edits.
