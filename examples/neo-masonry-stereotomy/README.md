# Mold-Native Pure-Masonry & Non-Coplanar 3D Stereotomy (`V7`) — Portable CAD, Studios & Audit Suite

Complete, sanitized, zero-external-dependency Python SDF/Stereotomy CAD generators, interactive zero-CDN WebGL2 3D assembly studios, `2×`-SSAA binary `.STL` macro proofs, and verified JSON audit ledgers implementing the **[Mold-Native Neo-Masonry & 3D Stereotomy Protocol (`../../docs/NEO_MASONRY_STEREOTOMY_PROTOCOL.md`)](../../docs/NEO_MASONRY_STEREOTOMY_PROTOCOL.md)**.

![Plate 11 — 3-Foot Godzilla Prusa MK4 Non-Coplanar 3D Stereotomy & Monolithic Glenoid-Root Torx Tenons](docs/plate_11_godzilla_3ft_mk4_stereotomy_proof.png)

---

## Directory Layout

```text
examples/neo-masonry-stereotomy/
├── cad/
│   ├── hexalith_masonry_v6.py                # V7 Pure-Masonry-First 5-Flow Cast-Stone Engine (Solid Torx + Ø1/4" Tension Ties)
│   ├── godzilla_3ft_mk4_monument.py          # V7 3-Foot Non-Coplanar 3D Ashlar & Monolithic Glenoid-Root Torx Monument Engine
│   ├── procedural_joinery_engine.py          # V7 3-Regime Joint Prescription, Hardware Catalog & Curved Gothic Tracery Engine
│   ├── sdf_primitives.py                     # Vectorized Analytical-SDF Twin-Cut Stereotomy & Gothic Arch Builders
│   ├── stereotomy_library.py                 # 12-Assembly York Minster L'Art du Trait Master Generator & Audit Runner
│   ├── assemblies_01_06.py                   # Historical York Minster Assemblies 01–06 (Ashlar, Crémaillère, Cramps, Coping)
│   ├── assemblies_07_12.py                   # Historical York Minster Assemblies 07–12 (Tas-de-Charge, Vaults, Gargoyle, Bay)
│   └── sphere_tracer.py                      # Multi-Material Analytical-SDF Sphere-Tracer & Section Cut Renderer
├── data/
│   └── joinery_taxonomy.json                 # 5-Era / 12-Assembly Historical Stone Joinery Taxonomy
├── reports/                                  # Verified STL, SO(3) OBB, 16-Pose Swept Kinematic & Mesh-Agnostic Stereotomy JSONs
├── studio/                                   # Zero-CDN CSP-Safe Interactive WebGL2 3D Studios
│   ├── godzilla_3ft_mk4_assembly_3d.html     # 19-Block Non-Coplanar Ashlar & Glenoid-Root Solid Torx Monument Studio
│   ├── mold_native_neomasonry_3d.html        # 5-Flow Pure-Masonry-First + Ø1/4" Tension-Tie X-Ray Studio
│   ├── york_12_assemblies_turntable_3d.html  # 12-Assembly York Minster Gothic Stereotomy & Gargoyle Hydraulics Turntable
│   ├── procedural_gothic_tracery_3d.html     # Curved Bar-Tracery V-Joggle & Swept Crown Drop Studio
│   └── five_era_joinery_guide.html           # Illustrated 5-Era Masonry Evolution Guide
└── docs/                                     # Sphere-Traced Proof Plates (Plates 01–11) & 2×-SSAA Binary .STL Macro Proofs
```

---

## Quick Start

```bash
# 1. Build all 23 V7 Architectural Neo-Masonry STLs (5 Flows: Solid Un-Cored Torx + Slender Ø1/4" Tension Ties)
python3 examples/neo-masonry-stereotomy/cad/hexalith_masonry_v6.py

# 2. Audit binary STLs for closed 2-manifold topology & exact SO(3) Print-Bed Oriented Bounding Box (OBB) fit
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py stl-audit \
  --stl-dir examples/neo-masonry-stereotomy/models_stl/17_hexalith_masonry_v6/01_stepped_ashlar_course \
  --bed-mm 250,210,220 --output /tmp/masonry_stl_audit.json

# 3. Run 16-pose swept rigid-body assembly & per-cheek silicone demold undercut audit
python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py kinematic-audit \
  --spec-json examples/neo-masonry-stereotomy/cad/hexalith_v6_kinematic_manifest.json \
  --pitch 1.5 --sweep-mm 65.0 --poses 16 --output /tmp/masonry_kinematic_audit.json

# 4. Headless-verify the zero-CDN WebGL2 3D studios via macOS JavaScriptCore
python3 .agents/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py jsc-verify \
  --html examples/neo-masonry-stereotomy/studio/mold_native_neomasonry_3d.html \
  --mode inline --output /tmp/jsc_neomasonry.json

python3 .agents/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py jsc-verify \
  --html examples/neo-masonry-stereotomy/studio/godzilla_3ft_mk4_assembly_3d.html \
  --mode inline --output /tmp/jsc_godzilla.json
```
