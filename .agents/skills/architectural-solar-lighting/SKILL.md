---
name: architectural-solar-lighting
description: >-
  Designs and verifies weatherproof exterior cast-concrete or 3D-printed architectural luminaires,
  5-layer rainwater and condensation shedding (22-deg sloped sills, 360-deg capillary drip kerfs,
  internal drainage gutters, breathable rear weeps, self-fusing cord bays), zero-hotspot parabolic
  matte-white integrating reflectors with top-baffled COB LEDs, zero-waste half-sheet stained-glass
  sizing, and dusk-to-dawn solar/battery PWM power budgets. Use whenever designing outdoor sconces,
  lanterns, stained-glass light boxes, indirect LED reflectors, or solar exterior lighting.
---

# Architectural Cast & Solar Exterior Lighting Engine

## Overview

Engineers durable, gallery-grade **exterior architectural luminaires** (cast GFRC concrete, stone, or outdoor ASA) that stay dry through driving rain and freeze-thaw cycles, illuminate transparent or frosted stained glass evenly from top to bottom with **zero visible LED bar hotspots**, cut standard `6 × 4 in` stained-glass sheets with **zero fragile waste slivers**, and run **sundown-to-sunup (`14h` winter nights)** on compact solar/battery packs.

## Dependencies

- Python 3.9+ (stdlib `argparse`, `json`, `math` only — zero external packages required).
- Companion skills:
  - `two-fluid-mold-foundry`: When casting the exterior luminaire shell in GFRC concrete via 3D-printed & platinum-silicone molds.
  - `webgl-cad-turntable-studio`: When rendering interactive 3D optical/drainage cutaways (`Z = mid_arch`) or analytical proof plates.
  - `sexy-jutsu`, `chunin-exam`, `anbu-black-ops`: Visual QA and boundary verification.

## Quick Start

```bash
# 1. Compute dusk-to-dawn winter solar Wh budget & optimal PWM dimmer setting
python3 ~/.gemini/config/skills/architectural-solar-lighting/scripts/solar_lighting_cli.py solar-budget \
  --strip-watts-per-m 8.0 \
  --strip-length-mm 165 \
  --battery-wh 18.5 \
  --panel-watts 6.0 \
  --winter-sun-hours 2.8 \
  --night-hours 14.0 \
  --target-dimmer-pct 30.0 \
  --output /tmp/solar_budget.json

# 2. Verify zero-waste 2.00" half-sheet stained-glass cut plan & 4-side concrete edge hiding
python3 ~/.gemini/config/skills/architectural-solar-lighting/scripts/solar_lighting_cli.py glass-cut \
  --sheet-w-mm 101.6 --sheet-h-mm 152.4 \
  --pane-w-mm 50.5 --pane-h-mm 90.0 \
  --aperture-w-mm 35.0 --aperture-h-mm 76.0 \
  --panes-per-unit 3 --units 2 \
  --output /tmp/glass_cut_plan.json

# 3. Audit all 5 exterior rainwater & condensation defense layers
python3 ~/.gemini/config/skills/architectural-solar-lighting/scripts/solar_lighting_cli.py water-audit \
  --sill-slope-deg 22.0 \
  --drip-kerf-width-mm 3.5 --drip-kerf-depth-mm 3.0 \
  --gutter-slope-deg 1.6 \
  --rear-weep-count 3 \
  --cord-recess-depth-mm 9.0 \
  --breathable-masonry-sealer true \
  --output /tmp/water_audit.json

# 4. Audit slide-in optical cassette insertion clearance, concrete rail demold draft & French-cleat lift kinematics
python3 ~/.gemini/config/skills/architectural-solar-lighting/scripts/solar_lighting_cli.py cartridge-kinematics \
  --rail-clearance-mm 0.9 --rail-draft-deg 10.0 \
  --baffle-clearance-mm 2.5 --cleat-drop-mm 12.0 \
  --cleat-headroom-mm 18.0 --cleat-draft-deg 8.0 \
  --output /tmp/cartridge_kinematics.json
```

## Utility Scripts ([solar_lighting_cli.py](./scripts/solar_lighting_cli.py))

Every subcommand requires `--output <path.json>` and writes structured JSON verification telemetry:
- **`solar-budget`**: Calculates full vs. dimmed LED wattage, `14h` winter night energy consumption (`Wh`), daily winter solar harvest (`Wh` with `0.72` charge/weather derating), autonomous cloudy-night battery reserve days, and flags `12V DC` vs `120V AC` photocell compatibility.
- **`glass-cut`**: Verifies symmetric `2.00 in` (`50.5 mm`) half-sheet scoring geometry (eliminating `< 15 mm` fragile glass slivers that crush under `8"` running pliers), checks all 4 concrete reveal overlap margins (`>= 5.0 mm` so raw glass edges never show), and computes total `6 × 4 in` sheets needed.
- **`water-audit`**: Audits all 5 exterior water-management layers against architectural thresholds and outputs pass/fail diagnostics.
- **`cartridge-kinematics`**: Verifies slide-in reflector/glass cassette insertion clearance (`0.6–2.2 mm`/side), molded concrete rail demold draft (`>= 8.0°`, zero `0°` channels), swept clearance past the COB baffle/cord bay (`>= 1.5 mm`), and French-cleat lift-and-drop engagement stroke.

## The 7 Core Exterior Lighting, Water, Optical & Kinematic Laws

See [WATER_AND_OPTICS_LAWS.md](./references/WATER_AND_OPTICS_LAWS.md) for equations and CAD dimensions:

1. **5-Layer Rainwater & Breathable Condensation Defense ("Never Hermetically Trap Concrete"):**
   - **Layer 1 (`>= 18°–22°` Forward-Sloped Window Sills):** Pitch exterior arch sills steeply outward across `20–24 mm` deep reveals so rain sheets immediately off the face (`0` standing water against glass seals + automatic positive demold draft).
   - **Layer 2 (`360°` Underside Capillary Drip Kerf, `>= 3.0 × 3.0 mm`):** Interrupts underside surface tension so water drops fall cleanly instead of wicking back into wall cleats or cable ports.
   - **Layer 3 (`1°–2°` Sloped Internal Cartridge Drainage Gutter):** Pitches any wind-driven droplets backward away from the glass toward rear exits.
   - **Layer 4 (`>= 3×` Rear-Bottom Breathable Weep Channels):** Vents humid-night condensation at `Y = 0` (`Z = 0..6 mm`).
   - **Layer 5 (Sheltered Bottom Cord Bay + Self-Fusing Silicone Tape + Penetrating Sealer):** Recess solderless `5.5 × 2.1 mm` screw-terminal barrel adapters `>= 8 mm` up inside the underside, form a cable drip loop, wrap exterior barrel joints in `1"` `XFasten` self-fusing silicone tape, and seal cured dry concrete (`>= 72h` dry) with breathable `Miracle Sealants 511 Impregnator`.
2. **Parabolic Matte-White Integrating Reflector (`25–38 mm` Air Cavity — Never Flat Foam on Glass):**
   - Pressing white foam flat against stained glass while mounting a COB LED at the top blocks downward grazing rays and leaves the lower `70%` of the window dark.
   - Print the slide-in sub-chassis in **Matte-White ASA/PETG** with a curved parabolic back wall ($y_{\text{refl}}(z) = y_0 + k(z - z_{\text{mid}})^2$, `25–38 mm` behind the glass) so top-emitted light bounces diffusely across `100%` of the aperture height. For extra creamy diffusion on transparent stained glass, wet-frost **only the inner/rear glass face** with a `400`-grit diamond hand pad (or translucent frost film).
3. **Top Ceiling Sightline Baffle & Cut-Mark-Only COB Trimming:**
   - Recess the `10 mm` COB LED channel inside a top ceiling baffle at $z_{\text{LED}} \ge z_{\text{arch\_peak}} + 1.5\text{ mm}$ so the raw LED strip is `100%` invisible from outside, and **always measure & cut COB reels strictly on their printed copper cut-marks** (`uxcell` silicone end cap + neutral-cure `GE Silicone 2` on cut ends after mold-making is completely finished).
4. **Zero-Waste `2.00"` Half-Sheet Stained-Glass Geometry & 4-Side Edge Obscuration:**
   - Standard `6 × 4 in` (`152.4 × 101.6 mm`) stained-glass sheets snap cleanly in half along their `4.00 in` width (`50.5 mm = 2.00"`, minus `0.3 mm` kerf dress) with `8"` running pliers (`2` panes per sheet, `0` narrow offcuts). Size concrete apertures `12–15.5 mm` narrower (`35–38 mm` wide) so concrete hides `+6.25 to +7.75 mm` of glass margin on all 4 sides!
5. **Solderless Dry-Bay Solar Chain & `30%` PWM Night-Long Dimming:**
   - Running `165 mm` of high-density COB LED at `25%–35%` rotary PWM duty (`~0.35–0.45 W`) produces a rich architectural glow across a white integrating cavity while consuming only `~5–6 Wh` over a `14h` winter night—giving `3+` nights of cloudy-weather autonomy on a compact integrated solar/Li-ion panel.
6. **Toolless Rear Slide-In Cartridge + Self-Centering `45°` Dovetail Wall Cleat:**
   - Slide the entire wired reflector + glass cassette into molded concrete guide rails from the rear (`1` underside stainless `M6`/`M5` retention screw) and hang on an `8°`-tapered `45°` French cleat so battery/LED servicing takes `30 seconds`.
7. **Swept Cartridge & Mold-Native Rail Kinematics (`cartridge-kinematics` + `two-fluid-mold-foundry`):**
   - Never mold `0°` parallel slots or straight cylindrical wire tunnels in the concrete shell: give all concrete cassette guide rails, wire troughs, and pin pockets `>= 8°–12°` positive peel draft (using open-rear/open-bottom U-troughs instead of closed bores), maintain `0.6–1.2 mm` per-side cassette sliding clearance across the full insertion stroke (`0` swept collision against the top COB baffle or glass clips), and verify `cleat_headroom >= cleat_drop + 3 mm`.

## Common Mistakes

- **Buying an AC Mains (`120V`) Photocell for a `3.7V–12V DC` Solar Loop:** Many inline photocells (`FVTLED` AC models) contain an internal AC triac/relay that never switches on low-voltage DC—always verify DC voltage compatibility or use the solar panel's native dusk-sense output (wired when covered from stray streetlamp glare).
- **Using Neutral-Cure `GE Silicone 2` Near Uncured Platinum Mold Rubber:** Tin/oxime/alkoxysilyl caulks poison platinum catalysts—keep `GE Silicone 2` sealed in another room until concrete casting is finished and you are assembling the glass/LED cartridge!
