# Two-Fluid Mold Foundry (`V12.2`) — Portable CAD, Studios & Bench-Hardened Reference Codebase

Complete, sanitized, zero-external-dependency Python CAD generators, interactive WebGL2 assembly studios, cel-inked IKEA/LEGO manual engines, and `V12.2` physics/ergonomics audit ledgers implementing the **[Two-Fluid Mold Foundry Methodology (`../../docs/TWO_FLUID_MOLD_DESIGN_METHODOLOGY.md`)](../../docs/TWO_FLUID_MOLD_DESIGN_METHODOLOGY.md)**.

![V12.2 0-Degree Bolt-Action Screw Trench, Zero-Fall Solid-Floor M6 V-Cradles & Batch-1 Retro-Fit Clamps](docs/v3_batch2_screw_trench_and_nut_proof.png)
![Phase 2 Exploded Two-Fluid Process Guide](docs/v3_phase2_exploded_process_guide.png)

---

## Directory Layout

```text
examples/two-fluid-mold-foundry/
├── sconce_v3_slim_opt2a/                     # Option 2A — V3 Slim + V12.2 Batch-2 S-Rank Kit
│   ├── build_opt2a_v3_batch2_s_rank.py       # NEW (V12.2): Generates all 11 Batch-2 smooth STLs (0° trenches, solid-floor 120° V-cradles, concrete hopper & 11_Batch2 retro-fit clamps)
│   ├── build_pass4_wideopen_cascade_06b.py   # NEW (V12.1): Pass-4 unpinched 18.45 mm-throat 06B cascade funnel for Batch-1
│   ├── build_opt2a_v3_r2_s_rank.py           # V3R2 + V4 future molds generator
│   ├── build_opt2a_v3_slim.py                # Original 15-part V3 Slim baseline generator
│   ├── render_v3_screw_trench_and_nut_proof.py # 6-panel V12.2 .STL macro & kinematic proof sheet
│   ├── render_phase2_exploded_guide.py       # Phase-2 exploded process sheet + full-fidelity WebGL2 studio builder
│   ├── build_ikea_manual_opt2a_v3_r2.py      # 6-page VÄLVA V3R2 cel-inked PDF & interactive HTML manual
│   └── reports/                              # Verified Batch-2 & V3 build, STL, overhang, ergonomics & JSC JSON ledgers
├── sconce_v10_opt2a/                         # Preserved Option 2A — V2 Deep-Vault Baseline (212×98×168 mm)
├── studio/                                   # Zero-CDN CSP-Safe Interactive WebGL2 Studios & IKEA Flipbooks
│   ├── v3_phase2_exploded_process_studio.html     # Full-seal/trench/captive-nut Phase 2 exploded 3D process studio
│   ├── v3_batch2_mold2_and_concrete_studio.html   # Batch-2 Mold #2 + chunky-concrete hopper interactive studio
│   ├── v3_mold1_01_to_06b_studio.html             # Mold #1 (01–06 + Pass-4 06B) assembly & pour studio
│   ├── v3_r2_pour_seal_nut_studio.html            # 4-tab V12 pour/seal/nut/anti-lift studio
│   └── 00B_Interactive_IKEA_Manual_Option2A_V3.html
└── docs/                                     # Printable IKEA PDF manual, V12.1/V12.2 .STL macro proofs & process sheets
```

---

## Quick Start

```bash
# 1. Build all 11 V12.2 Batch-2 smooth STLs (8 PLA + 3 PETG) with 44-pose 0° screw-trench & 62-pair Batch-1 compatibility proofs
python3 examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/build_opt2a_v3_batch2_s_rank.py

# 2. Run V12.2 ergonomics-audit (cascade/concrete funnels, mouse-ears, T-junction bead/cove seals & 0° bolt-action screw trenches)
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py ergonomics-audit \
  --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/batch2_ergonomics_manifest.json \
  --output /tmp/batch2_ergonomics_audit.json

# 3. Headless-verify the Phase-2 Exploded Process WebGL2 Studio via JavaScriptCore
python3 .agents/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py jsc-verify \
  --html examples/two-fluid-mold-foundry/studio/v3_phase2_exploded_process_studio.html --mode inline --output /tmp/jsc.json
```
