# Two-Fluid Mold Foundry (`V11D`) — Portable CAD, Studios & Visual Manual Reference Codebase

Complete, sanitized, zero-external-dependency Python CAD generators, interactive WebGL2 assembly studios, cel-inked IKEA/LEGO manual engines, and physics audit ledgers implementing the **[Two-Fluid Mold Foundry Methodology (`../../docs/TWO_FLUID_MOLD_DESIGN_METHODOLOGY.md`)](../../docs/TWO_FLUID_MOLD_DESIGN_METHODOLOGY.md)**.

![4-Step Two-Fluid Mold Process](docs/v3_minimal_mold_process.png)

---

## Directory Layout

```text
examples/two-fluid-mold-foundry/
├── sconce_v3_slim_opt2a/                     # Option 2A — V3 Slim (186×78×168 mm, Uniform Vault, 100% Single-Kit M6)
│   ├── build_opt2a_v3_slim.py                # Generates all 15 V3 Slim smooth STLs + 91-ray vault & 82-pair zero-clip proofs
│   ├── render_v3_comparison_and_plates.py    # Renders V3-vs-V2 comparison & 4-view dimension sheets
│   ├── build_ikea_manual_opt2a_v3.py         # Renders 6-page VÄLVA V3 cel-inked PDF & interactive HTML manual
│   ├── render_minimal_target_and_process.py  # Renders minimal 2-card End-State Target & 4-card Mold Process sheets
│   ├── render_v3_first3_fit_guide.py         # Exact `project_ortho` 3-panel visual fit strip for parts 01 + 02 + 03
│   ├── render_v3_droop_vs_level_proof.py     # True-scale .STL cross-section proving cantilever droop vs. +9.7 mm level gap
│   └── reports/                              # Verified build, STL, overhang, bundle-audit, buoyancy, mix, glass & water JSONs
├── sconce_v10_opt2a/                         # Preserved Option 2A — V2 Deep-Vault Baseline (212×98×168 mm)
│   ├── build_v10_opt2a_s_rank.py             # Generates all 15 preserved V2 STLs + 82-pair zero-clip proofs
│   ├── build_ikea_manual_opt2a.py            # Shared cel-inked 3D sphere-tracing & IKEA callout engine
│   ├── render_v10_opt2a_analytical_plates.py # Analytical-SDF sphere-tracer & bed-alignment transforms
│   └── render_exploded_turntable_and_indexing.py
├── studio/                                   # Zero-CDN CSP-Safe Interactive WebGL2 Studios & IKEA Flipbooks
│   ├── v3_first3_parts_fit_widget.html       # Interactive 3D `1·Off Bed -> 2·Stand 03 -> 3·Flip 01 -> 4·Clicked!` + Ghost 04+05
│   ├── opt2a_v2_vs_v3_comparison.html        # Interactive V2 vs V3 Vault Section, Silhouette & All-M6 Studio
│   ├── opt2a_exploded_turntable_widget.html  # 360° 6-DOF Conical Indexing & External M6 Fastener Turntable
│   ├── opt2a_dimensions_blueprint.html       # 4-View mm / inch Orthographic Blueprint
│   └── 00B_Interactive_IKEA_Manual_Option2A_V3.html
└── docs/                                     # Printable IKEA PDF manual, dimension sheets, fit guides & .STL macro proofs
```

---

## Quick Start

```bash
# 1. Generate all 15 Option 2A V3 Slim smooth STLs (outputs locally to git-ignored ./slicer_ready_opt2a_v3/)
python3 examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/build_opt2a_v3_slim.py

# 2. Audit manifold topology, zero-support overhangs & V3 bundle quarantine
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py stl-audit \
  --stl-dir examples/two-fluid-mold-foundry/slicer_ready_opt2a_v3 --bed-mm 250,210,210 --output /tmp/v3_stl.json

python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py bundle-audit \
  --bundle-dir examples/two-fluid-mold-foundry/slicer_ready_opt2a_v3 --version-tag V3 \
  --allow-untagged-header --output /tmp/v3_bundle.json

# 3. Headless-verify the interactive WebGL2 First-3-Parts assembly widget via JavaScriptCore
python3 .agents/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py jsc-verify \
  --html examples/two-fluid-mold-foundry/studio/v3_first3_parts_fit_widget.html --mode inline --output /tmp/jsc.json
```
