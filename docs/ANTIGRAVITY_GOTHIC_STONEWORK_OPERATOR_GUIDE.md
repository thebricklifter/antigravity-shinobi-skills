# Antigravity Gothic Architecture & Stonework Stereotomy — Operator Quickstart & Continuation Guide (`V11`)

> **Analyze historical Gothic cathedrals (*York Minster*, `c. 1225–1472`), rectify perspective-tilted masonry photography via exact 4-point DLT homographies, decompose 4-epoch traceried windows & rib vaults into closed 2-manifold Prusa MK4 cast-stone LEGO blocks (`1U = 60.0 mm`, `30` blocks, `109` ports), simulate 2D CST Rankine-Kupfer FEA joint stresses, and cast them in matte concrete via `two-fluid-mold-foundry`.**

---

## 1. 60-Second Setup on a New Device

Clone `thebricklifter/antigravity-shinobi-skills` and run `make setup`:

```bash
git clone https://github.com/thebricklifter/antigravity-shinobi-skills.git
cd antigravity-shinobi-skills
make setup
```

`make setup` installs all **21 Antigravity skills** (including **`gothic-stereotomy-stonework`**, `datamosh-glitch`, `two-fluid-mold-foundry`, and `webgl-cad-turntable-studio`) into `~/.gemini/config/skills/` and executes `make verify` across both the Concrete Mold Foundry (`V12.5`) and Gothic Stereotomy (`V11`) deterministic gates.

Open the folder in **Google Antigravity** — root [`AGENTS.md`](../AGENTS.md) loads full Turn-1 context automatically.

---

## 2. Repository Map for Gothic Architecture & Stonework

| Path | What It Contains | When to Use It |
| :--- | :--- | :--- |
| **[`.agents/skills/gothic-stereotomy-stonework/`](../.agents/skills/gothic-stereotomy-stonework/SKILL.md)** | Dedicated Antigravity spin-off skill (`SKILL.md`, `references/GOTHIC_STEREOTOMY_LAWS.md` [`9` Laws], `resources/gothic_filigree_primitives.py`, `resources/sdf_primitives.py`, `scripts/gothic_stereotomy_cli.py`). | Triggered via `/gothic-stereotomy-stonework` or `/stereotomy` on any project |
| **[`docs/YORK_MINSTER_MODULAR_LEGO_AND_HOMOGRAPHY_METHODOLOGY.md`](YORK_MINSTER_MODULAR_LEGO_AND_HOMOGRAPHY_METHODOLOGY.md)** | Master `V11` specification: 4-epoch Gothic window decomposition, 4-order *cavetto* + roll-bead slenderness, `SE(3)` port snapping & `4`-way loop closure, 4-point DLT homography, & `2048×2048` Chiaroscuro shadow mapping. | Adding new cathedral windows, vaults, or homography photo overlays |
| **[`docs/NEO_MASONRY_STEREOTOMY_PROTOCOL.md`](NEO_MASONRY_STEREOTOMY_PROTOCOL.md)** | Master `V7` Pure-Masonry protocol: `3-Regime` joint mechanics (`0` pins on solid `14°` `6-Lobe Hexalith Torx` + `2-Lobe` Shrinkage-Float, glenoid tenons, slender `Ø1/4"` V-joggles), Rankine-Kupfer FEA & 3-ladder monument splitting. | Structural joint sizing, `3`-foot monument slicing, & fiber-starvation checks |
| **[`examples/neo-masonry-stereotomy/studio/`](../examples/neo-masonry-stereotomy/README.md)** | `7` zero-CDN interactive WebGL2 / Canvas studios led by **`york_minster_lego_builder_3d.html`** (`30` blocks, `9` presets, Custom `2–9` Light Compiler, `L` lighting atmosphere, `G` glass, `X` X-ray). | Open directly in Chrome/Safari to snap blocks or synthesize Gothic windows live |
| **[`examples/neo-masonry-stereotomy/cad/`](../examples/neo-masonry-stereotomy/README.md)** | `18` standalone Python CAD, FEA (`simulate_joint_physics.py`), homography (`rectify_and_overlay_york_photos.py`), and headless Chunin / `jsc` verification scripts. | Recompile STLs, extend the `30`-block grammar, or audit changes headless |
| **[`examples/neo-masonry-stereotomy/docs/`](../examples/neo-masonry-stereotomy/docs/plate_17_heart_exterior_interior_and_shadow_cage.png)** | Visual proof `Plates 01–20` (12-assembly taxonomy, FEA stress fields, V7 glenoid macros, V11 4-point DLT homography photo overlays, & PyAV datamosh comparisons). | Inspect geometry & joint details before slicing |

---

## 3. Exporting Printable `.STL`s & Exploring the 3D Studios

### A. Extract Ready-to-Slice `.STL`s Directly From the Embedded `V11` Catalog
All `30` watertight closed 2-manifold blocks (`1U = 60.0 mm`, verified `SO(3)` `OBB <= [210, 220, 250] mm` for Prusa MK4) live encoded inside `examples/neo-masonry-stereotomy/studio/york_minster_lego_builder_3d.html`. Export all `30` (or selected codes) in `< 2 seconds`:

```bash
# Export specific hero blocks (or omit --codes to export all 30 blocks)
python3 .agents/skills/gothic-stereotomy-stonework/scripts/gothic_stereotomy_cli.py export-catalog-stls \
  --studio-html examples/neo-masonry-stereotomy/studio/york_minster_lego_builder_3d.html \
  --codes YM-HRT-MOU,YM-OCU-6F,YM-ROS-30,YM-VLT-02 \
  --out-dir /tmp/york_stls \
  --output /tmp/york_export.json

# Verify closed 2-manifold topology & Prusa MK4 bed fit
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py stl-audit \
  --stl-dir /tmp/york_stls --bed-mm 250,210,220 --output /tmp/york_stl_audit.json
```

### B. Re-Compile the Full SDF + Spectral QEM Kit or Interactive Studio From Source
```bash
# Recompile all 30 V11 modular blocks from analytical SDFs (writes models_stl/19_york_universal_window_kit/)
python3 examples/neo-masonry-stereotomy/cad/york_minster_window_grammar_engine.py

# Run headless from-scratch 3D SE(3) port autofit + 4-way vault boss loop-closure verification
python3 examples/neo-masonry-stereotomy/cad/test_from_scratch_3d_autofit.py

# Run full Chunin Exam & WebGL2 JSC audit
python3 examples/neo-masonry-stereotomy/cad/test_york_lego_chunin.py
```

---

## 4. How to Continue & Improve This System With Antigravity (Prompt Playbook)

Invoke `/gothic-stereotomy-stonework` (or open this repository in Google Antigravity) whenever you want to extend the grammar, analyze a new monument/cathedral photograph, or cast physical stone components:

### Workflow 1 — Analyze & Modularize a New Cathedral Window or Portal From Photos
> *"Using `/gothic-stereotomy-stonework`, inspect these attached cathedral window photos. Rectify camera keystoning with a 4-point DLT homography (`homography-check`), decompose the tracery into modular `1U = 60.0 mm` cast-stone blocks with `4`-order cavetto filigree profiles (`gothic_filigree_primitives.py`), check all joints with `joint-prescribe` (`Regime 1A/1B/2`), add the new blocks and preset to `york_minster_window_grammar_engine.py`, and prove alignment with an updated homography overlay + headless `catalog-audit` & `autofit-3d-audit`."*

### Workflow 2 — Extend 3D Vaults (`Lierne / Tierceron / Fan-Vault Conoids`)
> *"Extend the `V11` catalog in `york_minster_window_grammar_engine.py` with tierceron/lierne rib intersections (`YM-VLT-05..07`) on the `1U = 60 mm` lattice. Assign orthonormal `PortSpec` triads so `se3_align_port_to_target` snaps them onto `YM-VLT-02` with `>= 6.0 mm` simultaneous clearance, add a `3D Fan Vault Bay` preset to `york_minster_lego_builder_3d.html`, and verify `0` overlaps and `0` floating stones via `catalog-audit` and `jsc-verify`."*

### Workflow 3 — Turn Modular Gothic Blocks Into Physical Silicone + GFRC Concrete Molds
> *"Export `YM-HRT-MOU` (*Heart of Yorkshire* mouchette pair) and `YM-OCU-6F` (Sexfoil wheel) using `gothic-stereotomy-stonework`, then invoke `/two-fluid-mold-foundry` (`Laws 1–29`) to wrap each stone in a 3-piece strip-away Shore 25A Silicone + AR-GFRC concrete mold kit (`Law 28` zero-weep baseplate + `Law 29` `131.6°` Allen amphitheater + `V12.3` stamped IDs), verify all `.STL`s cleanly on my Prusa MK4, and compute exact silicone & `w/c = 0.32` GFRC batch weights."*
