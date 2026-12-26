# Antigravity Concrete Mold Foundry — Operator Quickstart & Co-Engineering Guide (`V12.5`)

> **Turn any Mac or Linux workstation into an autonomous Two-Fluid (`PLA → Platinum Silicone → GFRC Concrete`) CAD, Multi-Physics Verification, Interactive 3D WebGL2 Studio, and Prusa-Ready `.STL` Foundry operated conversationally through Google Antigravity.**

---

## 1. 60-Second Setup on a New Device

Clone this repository, install the 19 custom Antigravity skills globally (or keep `.agents/skills/` at your workspace root), and verify the Python CAD & audit CLIs:

```bash
# 1. Clone the repository
git clone https://github.com/thebricklifter/antigravity-shinobi-skills.git
cd antigravity-shinobi-skills

# 2. Install all 19 Shinobi & Foundry skills globally for Google Antigravity
mkdir -p ~/.gemini/config/skills
cp -R .agents/skills/* ~/.gemini/config/skills/

# 3. Install minimal Python scientific dependencies (standard NumPy + SciPy + Pillow)
python3 -m pip install --upgrade numpy scipy Pillow

# 4. Run a 5-second CLI self-check across the Foundry, Solar Lighting & WebGL2 Studio engines
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py --help
python3 .agents/skills/architectural-solar-lighting/scripts/solar_lighting_cli.py --help
python3 .agents/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py --help
```

Open the cloned folder (or any new project folder) in **Google Antigravity**. Because the skills are installed in `~/.gemini/config/skills/`, Antigravity automatically loads the **29 Non-Negotiable Foundry Laws**, the watertight SDF + Spectral QEM mesher (`cad_engine.py`), and all 14 deterministic verification gates whenever you work on 3D-printed molds or cast concrete.

---

## 2. Where Everything Lives in This Repository

| Path | What It Contains | When to Use It |
| :--- | :--- | :--- |
| **[`docs/TWO_FLUID_MOLD_DESIGN_METHODOLOGY.md`](TWO_FLUID_MOLD_DESIGN_METHODOLOGY.md)** | Complete **29-Law engineering specification** (`V12.5`): two-fluid physics, 3-piece strip-away molds, `V11C` Spectral QEM meshing, funnels, seals, captive `M6` V-cradles, Part ID Cartouches, dynamic zip-tie vs. `M6` selection, zero-weep tub baseplates, and `131.6°` Allen-wrench amphitheaters. | Deep architectural reference & physics formulas |
| **[`examples/two-fluid-mold-foundry/stl_runs/`](../examples/two-fluid-mold-foundry/stl_runs/README.md)** | **All `23` ready-to-slice binary `.STL` files** from our Option 2A V3 Slim Sconce production (`Wave 1: 01–06 + Pass-4 06B`, `Wave 2: 01–11_Batch2` with stamped IDs, and `5` Bench R&D coupons) + Grand-Scheme Assembly Atlas. | Slice & print immediately in PrusaSlicer, or inspect 3D parts directly on GitHub |
| **[`examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/`](../examples/two-fluid-mold-foundry/README.md)** | Portable, zero-external-CAD Python parametric SDF generators (`build_opt2a_v3_batch2_s_rank.py`, `build_v12_3_stamped_batch2_and_test_rig.py`, `build_v12_4_zero_weep_batch2_02_03_04.py`, `build_mk4_m6_vs_ziptie_test_rig.py`) + JSON audit ledgers. | Re-generate `.STL`s, tweak dimensions, or fork for a new concrete product |
| **[`examples/two-fluid-mold-foundry/studio/`](../examples/two-fluid-mold-foundry/studio/)** | Zero-CDN interactive **WebGL2 3D assembly, exploded-process, seam-cutaway & Allen-wrench kinematic studios** (`.html` files open in any browser or inline in Antigravity chat). | Orbit, explode, section-slice, and verify mating parts visually before printing |
| **[`.agents/skills/two-fluid-mold-foundry/`](../.agents/skills/two-fluid-mold-foundry/SKILL.md)** | Core `cad_engine.py` SDF/QEM library + `mold_foundry_cli.py` (`10` automated audit subcommands) + `TWO_FLUID_MOLD_LAWS.md`. | Imported automatically by Antigravity on every future build |

---

## 3. How to Operate Antigravity Like We Do Here (Conversational Playbook)

You do **not** need to hand-edit raw coordinates or write boilerplate meshing scripts. In Antigravity, you act as the **Lead Product & Bench Engineer**, while Antigravity executes the SDF modeling, multi-state voxel interference proofs, slicer overhang checks, interactive 3D WebGL2 diagrams, and `.STL` exports.

### Workflow A — Designing a Brand-New Concrete Product From Scratch
Use `/s-rank-mission` (or ask naturally) and state your **target geometry**, **printer build volume**, and **fastener kit**:

> **Example Prompt:**
> *"/s-rank-mission Design a Two-Fluid silicone + GFRC concrete mold kit for a wall-mounted geometric planter (`180 × 140 × 160 mm`, `16 mm` minimum wall thickness, hidden rear French cleat). Target my Prusa MK4 (`250 × 210 × 220 mm`, `Supports: None`), using my `ISO 7380 M6` button-head screw + `Ø12 mm` flat washer + plain `M6` hex nut kit. Stamp all parts with `V12.3` IDs, show me an inline 3D exploded process view, and export print-in-order STLs to a Desktop folder."*

**What Antigravity Does Automatically:**
1. Synthesizes the Positive Master, 3-piece Outer Silicone Mold (`Baseplate + Left/Right Wings`), Inner Core Boot Mold, `20°` Tilt Wedge (`+ 9 mm` vibration toe-stop), and dedicated Silicone Cascade (`>= 16.5 mm` throat) + Chunky-Concrete Hopper (`>= 50 mm` mouth, `>= 18 mm` throat) funnels.
2. Applies **Laws 1–29**: `3.2 mm` baseplate coining land + `Ø1.75 mm` TPU / Vaseline gasket groove + `+3.5 mm` outer bathtub skirt (`Law 28`), `131.6°` flared Allen-wrench amphitheaters + `360°` open speed-keyways + `Ø13.2 mm` washer spotfaces (`Law 29`), `120°` solid-floor zero-fall `M6` V-cradles, and mesh-verified `45°` Part ID Cartouches (`Law 26`).
3. Runs `stl-audit`, `slicer-overhang-audit`, `ergonomics-audit`, `id-audit --require-stl`, `baseplate-seal-audit`, and `wrench-swing-audit` before handing you `.STL`s.

---

### Workflow B — Interactive 3D Inspection & Kinematic Verification Before Printing
Whenever you want to verify how parts index, clamp, or pour before committing 10+ hours of print time, ask for a visual studio or animation:

> **Example Prompts:**
> - *"Show me how parts 1–6 and the cascade funnel come together as an interactive 3D view."*
> - *"Show me the exploded process view of Phase 2 — did we include the mating bead-and-cove grooves on both halves and the baseplate, plus all captive M6 nut pockets?"*
> - *"Show me a diagram of the bolt-action trench and Allen wrench kinematics as an inline animation."*

Antigravity will generate a zero-CDN **WebGL2 3D widget** (`verified headless via jsc-verify`) and embed it directly in chat (`<agent-embed>`) with `Explode`, `Cutaway`, and `Play/Pause` sliders.

---

### Workflow C — Closing the Physical Bench Feedback Loop *(Zero Wasted Filament!)*
Real 3D printing and shop assembly inevitably reveal physical ergonomics insights. Here is the exact pattern we used to evolve `V12.0 → V12.5` **without ever throwing away already-printed parts**:

1. **Snap 1–4 Photos on Your Workbench & Describe What Felt Fiddly:**
   - *Example 1 (Funnel Leak / Narrow Throat):* *"The perimeter funnel leaked out the back, and the front lip goes too far down against the insert and pinches concrete flow. Do another pass with a wide-open cascade down an empty wall."*
   - *Example 2 (Tight Screw / Falling Nut):* *"I've already printed Wave 1 parts 1–6 (`don't reprint them!`), and `01_Batch2` is on the MK4 right now. On the old slim wings, the screw was too long to bend into the cutout and the top nut fell into the cavity. Fix this on the remaining unprinted parts while staying 100% compatible with Wave 1!"*
   - *Example 3 (Fastener R&D Test Coupon):* *"Build me a tiny, fast-printing ~25-minute MK4 test STL that lets me test both the M6 bolt-action trench and a self-threading zip-tie system side-by-side."*
   - *Example 4 (Wrench Swing Photo):* *"See attached photos of the test print and my screw organizer box — I can't get a full turn on the Allen wrench before hitting the trench walls. Don't touch my active Batch-2 prints, but update the rules for all future builds."*
2. **Antigravity's Dual-Horizon Response:**
   - **Freezes your active/printed `.STL`s** (`verified by SHA-256` + 3D voxel disjointness against your printed parts!).
   - **Generates Retro-Fit Rescue Hardware When Needed:** For example, `06B_PASS4` (clip-on cascade funnel) and `11_Batch2` (`12`-jaw outboard saddle + parallel-fulcrum seam clamp kit) upgraded already-printed Wave-1 wings in a `1.5`-hour print instead of reprinting `24` hours of wings.
   - **Codifies a Permanent Foundry Law + CLI Gate:** Updates `cad_engine.py` and `mold_foundry_cli.py` so the issue can **never recur** in any future session.

---

## 4. End-to-End Shop-Floor Production Manual

### Step 1: PrusaSlicer Settings (`MK3S+` / `MK4` / `CoreXY >= 250 × 210 × 210 mm`)
- **Orientation & Supports:** Every `.STL` in `stl_runs/` is **already pre-oriented flat on `Z_bed = 0`**. Slice as-imported with **`Supports: None`** everywhere.
- **PLA Parts (`Molds, Funnels, Tilt Wedge, Clamps` — Unadorned Cartouche):**
  - `0.20 mm Structural` (or `0.20 mm Quality`), `0.4 mm` nozzle, **`3–4` perimeters**, `5` top / `4` bottom solid layers, **`15–20%` Gyroid infill**.
  - On wide baseplates (`02`), the built-in `R = 18 mm` corners + `4× Ø26 × 0.62 mm` flush Mouse-Ears hold corners flat on clean PEI (`leave Mouse-Ears attached — they sit on the dry bench face!`).
- **PETG Parts (`Final Outdoor Sconce Hardware 08, 09, 10` — Marked with Two Tactile Dots `••`):**
  - Print `08` Reflector Cartridge in **Matte-White PETG/ASA** (high diffuse reflectance for indirect COB LED bounce); print `09` Keeper Cap and `10` Wall French Cleat (`^` arrow points UP on wall!) in weatherproof **Black or White PETG/ASA** (`4` perimeters, `25%` Gyroid).
- **Master Surface Prep (`Wave 1 Part 01` Only):**
  - Lightly spray `01_Positive_Master` with high-build automotive filler primer and wet-sand `220 → 400` grit on the exterior architectural arch faces so your platinum silicone liner captures a smooth satin stone texture instead of raw layer lines.

### Step 2: Hardware Kit Selection (`Single M6 Assortment Box`)
- **Screws:** `ISO 7380 M6` button-head socket cap screws (`4.0 mm` Allen key) or `DIN 912 M6` socket head cap screws (`5.0 mm` Allen key) in **`M6 × 16, 25, 30, 35 mm`** lengths.
- **Washers:** `ISO 7089 M6` flat washers (`Ø12.0 mm` OD × `1.6 mm` thick) under exterior bolt heads (`skip split lock washers directly against bare PLA so steel ends never gouge plastic`).
- **Nuts:** **Plain `ISO 4032 M6` hex nuts (`10.0 mm` AF × `5.2 mm` thick)** — **do NOT use nylon-insert (`Nyloc`) lock nuts** inside printed captive pockets! Plain hex nuts let you spin `90%` of the thread length effortlessly before final tightening.

### Step 3: Pouring Fluid #1 — Shore 25A–30A Platinum Silicone (`Stage 1A` & `Stage 1B`)
1. **Cure-Inhibition Check (CRITICAL):** Never touch masters or molds with **latex gloves**, **sulfur-based modeling clay**, or **tin/neutral-cure household caulk (`GE Silicone 2`)** — wear **nitrile gloves** only.
2. **Baseplate Capillary Seal (`5 Seconds`):** Wipe a thin pea-sized smear of **Vaseline (petroleum jelly)** along the baseplate's `360°` round seal bead and the two `X = 0` bottom `T`-corners before bolting the wings to the baseplate (`or press a loop of Ø1.75 mm TPU filament into Law-28 gasket grooves`). Vaseline's yield stress blocks `100%` of low-surface-tension (`21 mN/m`) silicone seepage and never inhibits platinum cure.
3. **Pouring `Stage 1A` (Outer Liner — `~876 g` 1:1 Silicone) & `Stage 1B` (Inner Core Boot — `~504 g` 1:1 Silicone):**
   - Clip the dedicated cascade funnel (`06B_PASS4` for Mold #1; `05_Batch2` for Mold #2) over the top wall.
   - Pour in a thin, steady ribbon onto the `56°` cascade ramp so silicone sheets down the wall (`shearing air bubbles`) and fills **bottom-up** until rising cleanly in the top Saddle air-bleed risers (`3×` on `01`, `4×` on `01_Batch2`).
   - After cure (`4–6 h` depending on silicone), unbolt the Baseplate first, unbolt the Left & Right Wings (`use 06 Dual-Pin Ejector Stand on Mold #1`), and peel the flexible outer liner free. Leave the Stage-1B Inner Silicone Boot **seated right on `01_Batch2`** for the concrete pour!

### Step 4: Pouring Fluid #2 — Matte-Black AR-GFRC Concrete (`Stage 2`)
1. **Hybrid Mold Assembly:**
   - Seat the Stage-1A Outer Silicone Liner back inside Wave-1 `02 + 03 + 04` (`clamped across X = 0 with 11_Batch2's 4× Parallel-Fulcrum Seam Pinch Clamps`), and set the mold onto **`06_Batch2` (`20°` Tilt Wedge)** with `02`'s downhill edge resting firmly against the **`9.0 mm` Anti-Slide Vibration Toe-Stop**.
   - Slide `11_Batch2`'s **`4×` Outboard Saddle Nut Jaws** onto Wave-1 `03 + 04`'s top ears, lower the silicone-booted **`01_Batch2` Core** inside, and bolt down through `01_Batch2`'s outboard `±113.5 mm` holes (`>= 50×` buoyancy safety factor!). Wet concrete now sees **`100%` platinum silicone** (`0` plastic contact!).
   - Clip **`07_Batch2` (`Wide Chunky-Concrete Hopper`, `21.15 mm` throat)** onto the pour window.
2. **Batch Recipe (`1` Sconce = `~2,315 g` Wet GFRC Slurry, `w/c = 0.32`):**
   - Dry-blend **`1,864 g` White GFRC Dry Premix** + **`112 g` (`6%`) Matte-Black Iron Oxide Pigment** + PCE superplasticizer for `2` minutes.
   - Mix in **`336 g` cold water** (`never add extra water to boost flow — let PCE plasticizer work for 90s until creamy!`).
   - Gently fold in **`35 g` (`1.5%`) `12 mm` Chopped AR (Alkali-Resistant) Fiberglass** during the **final `45` seconds only** so fibers stay dispersed and un-clumped.
3. **3-Lift Vibrated Pour & Sequential Demold:**
   - Pour in **3 equal lifts** through `07_Batch2`, applying `45–60s` of external orbital sander vibration (against the outside of the PLA jacket) per lift so the `20°` tilt sweeps micro-bubbles cleanly out the uphill crown.
   - Screed flush, cover tightly under plastic wrap for **`18–24 h`**, then **demold in strict order**:
     1. Unbolt and pull **`01_Batch2` Rigid Core Plug straight out FIRST** (`its 3° draft vacates the center so the flexible silicone boot collapses inward away from concrete ribs and drip kerfs with ZERO tensile stress on green stone!`).
     2. Gently peel the collapsed Inner Silicone Boot out of the vault.
     3. Unbolt Wave-1 `02`, `03`, and `04`, and peel the Outer Silicone Liner away in open air.
   - Mist-cure inside a sealed bag for **`48 h`**, air-cure **`72 h`**, apply `2` flooded coats of **Miracle Sealants 511 Impregnator** (breathable silane/siloxane), peel-and-stick your warm-white COB strip onto the rear-facing upper valance of `08_Batch2`, drop in the 3 stained-glass panes + bolt down `09_Batch2` White Ceiling Lid & Glass Keeper with **`2× M6 × 16 mm` button-head screws** into `08`'s top captive nuts, slide the `34.2 cm²` compression-saddle `08_Batch2` cartridge into the concrete shell, pre-start `1× M6 × 40 mm` bolt + washer `3` turns from underneath into `08`'s lower-right captive nut, press flat against `10_Batch2` A-Frame Dovetail Wall Cleat `16 mm` high and slide straight down to wedge-lock, and finish tightening the `M6 × 40 mm` bolt into `10`'s tamper-proof deadbolt tower!

---

## 5. Complete Automated Verification CLI Cheat Sheet

```bash
# 1. Closed 2-manifold topology & 3-axis printer bed fit
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py stl-audit \
  --stl-dir examples/two-fluid-mold-foundry/stl_runs/02_wave2_batch2_v12_3_stamped_production \
  --bed-mm 250,210,210 --output /tmp/stl_audit.json

# 2. Zero-support overhang & bed-contact audit
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py slicer-overhang-audit \
  --stl-dir examples/two-fluid-mold-foundry/stl_runs/02_wave2_batch2_v12_3_stamped_production \
  --min-z-mm 6.5 --min-bed-cm2 2.5 --max-ceil-cm2 7.5 --output /tmp/overhang_audit.json

# 3. Physical binary-.STL V12.3 Part ID Cartouche audit (Law 26)
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py id-audit \
  --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v12_3_part_ids_manifest.json \
  --output /tmp/id_audit.json

# 4. Dynamic M6 Bolt-Action Trench vs. Self-Threading Capstan Zip-Tie selector (Law 27)
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py fastener-select \
  --fluid-type concrete --vibrated --runway-mm 55 --seam-span-mm 110 --buoyancy-n 185 \
  --output /tmp/fastener_choice.json

# 5. Zero-Weep Multi-Barrier Baseplate Cup, Coining Land & TPU/Vaseline Gasket audit (Law 28)
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py baseplate-seal-audit \
  --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v12_4_baseplate_seal_spec.json \
  --output /tmp/baseplate_seal.json

# 6. 131.6° Allen-Wrench Amphitheater, 360° Speed-Keyway & ISO 7380 Washer Spotface audit (Law 29)
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py wrench-swing-audit \
  --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v12_5_wrench_swing_spec.json \
  --output /tmp/wrench_swing.json

# 7. Headless JavaScriptCore WebGL2 & CSP verification on interactive 3D studios
python3 .agents/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py jsc-verify \
  --html examples/two-fluid-mold-foundry/studio/v12_5_allen_kinematics_widget.html \
  --mode inline --output /tmp/jsc_kinematics.json

# 8. Sliver, Structural Neck, Gravity Load-Path & Indirect Chamber-Optics Audits (Laws 30–34, V12.6–V12.10)
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py sliver-audit \
  --stl-dir examples/two-fluid-mold-foundry/stl_runs/02_wave2_batch2_v12_3_stamped_production \
  --exclude 03_Batch2_Mold2_Core_Boot_Left_Wing_PLA.stl,04_Batch2_Mold2_Core_Boot_Right_Wing_PLA.stl --output /tmp/slv.json
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py neck-audit \
  --stl-dir examples/two-fluid-mold-foundry/stl_runs/02_wave2_batch2_v12_3_stamped_production \
  --exclude 11_Batch2_Printed03_04_Clamp_Upgrade_Kit_PLA.stl --output /tmp/nck.json
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py load-path-audit \
  --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v12_10_stage3_load_and_optics_spec.json --output /tmp/lpa.json
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py chamber-optics-audit \
  --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v12_10_stage3_load_and_optics_spec.json --output /tmp/coa.json

# 9. V16.1 Pre-Delivery Expanding Requirements Ledger, PLA-Default Material Gate, Structural Force & System Check (Laws 36–39)
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py requirements-scope \
  --profile-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v16_1_stage3_artifact_profile.json \
  --output /tmp/stage3_scoped_plan.json
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py requirements-verify \
  --plan-json /tmp/stage3_scoped_plan.json \
  --bindings-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v16_1_stage3_gate_bindings.json \
  --output /tmp/stage3_verification_receipt.json
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py material-audit \
  --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v16_1_stage3_material_and_force_spec.json --output /tmp/mat.json
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py structural-force-audit \
  --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v16_1_stage3_material_and_force_spec.json --output /tmp/frc.json
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py system-integration-audit \
  --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v16_1_stage3_system_integration_spec.json --output /tmp/sys.json
```
