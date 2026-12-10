# Release Notes — `v12.2.0` (`V12.1 + V12.2` Bench-Hardened Cascade & Chunky-Concrete Funnels, `0°` Bolt-Action Screw Trenches, Zero-Fall Solid-Floor `M6` V-Cradles, Retro-Fit Clamps & WebGL2 Anti-Haplography Laws)

## Headline
**Hardens the Two-Fluid Mold Foundry Engine (`V12.2`, 25 Laws + upgraded `ergonomics-audit`) and WebGL2 CAD Turntable Studio (`Laws 1–9`) directly from physical bench-assembly feedback on `Option 2A V3 Slim`—eliminating funnel back-leaks, front-skirt throat pinching, chunky-concrete bridging, recessed `M6 × 35` screw bending, floorless nut drop-through, and cross-batch shell reprints.**

## Key Additions in `v12.2.0` (`V12.1` + `V12.2`)
- **Unpinched Insert-Deck Cascade Funnels & Wide Chunky-Concrete Hoppers (`Law 22`, `V12.1`):**
  - Evolved `06B` through 4 physical iterations (`Pass-4`: `108 × 56 mm` mouth, **`18.45 mm` wide-open exit throat**, `0` leak voxels) and `05_Batch2` (`96 × 56 mm` mouth, **`16.50 mm` throat**): stopping the front splash lip directly atop the flat Master/Core deck prevents front-skirt throat pinch while a `6.5–8.0 mm` internal back waterfall apron + full-height side cheek dams + `12 mm` outer back-hook prevent back/side spills across `±1.2 mm` tolerances.
  - Added strict **`fluid_type: "concrete"`** hopper gates to `mold_foundry_cli.py ergonomics-audit` (`min(mouth_dims_mm) >= 50 mm`, `area >= 5,000 mm²`, `exit_throat_width_mm >= 18 mm`), shipping `07_Batch2` (`104 × 58 mm` mouth, **`21.15 mm` throat**, `56°` chute bridging the rubber shelf) + `06_Batch2` `20°` Tilt Wedge with a **`9.0 mm` downhill anti-slide vibration toe-stop**.
- **`0°` Bolt-Action Screw-Loading Trenches (`Law 24B`, `V12.2`):**
  - Proved rigid-body screw-jam geometry (`Ø6.0 mm` bolt in `Ø6.8 mm` bore tilts `< 13°` once engaged `3.5 mm`, jamming any `41 mm` `M6 × 35` screw in `< 40 mm` cutouts) and enforced `screw_loading_trench_length_mm >= L_bolt + H_head + 4.0 mm` in `ergonomics-audit`.
  - Built **`48.0 mm` open bolt-action loading trenches** + coaxial **`Ø11.3 mm` flat cap-head spotfaces** into `04_Batch2` (`0` overlap voxels across `44` 3D rigid screw+head drop-and-push poses).
- **Zero-Fall-In Solid Axial Bearing Floors, `120°` V-Cradles & T-Junction Seals (`Law 24A/B`, `V12.2`):**
  - Eliminated floorless Saddle nut drop-through with **`68.5 mm²` (`16,160`-voxel) solid PLA bearing floors**, true **`120°` hex V-cradles** (`0.00 mm` eccentricity on all `12` Mold #2 stations; `0.23 mm` V-shoulder on `10_Batch2`), `+1.23..+1.63 mm` sill-outside-corner clearance (`0.00°` flat nut seating), **dual `±Y` sills** on Base Flange pockets for upside-down workbench assembly, and T-junction-aligned `X = 0` + `360°` round bead-and-cove seals (`0` corner T-gap).
- **Cross-Batch Retro-Fit Clamp Architecture (`11_Batch2`, `V12.2`):**
  - Added dual `±100.6 / ±113.5 mm` Saddle mounting ears on `01_Batch2` plus **`11_Batch2` (`4×` Slide-In Outboard Saddle Nut Jaws + `4×` Parallel-Fulcrum External Seam Pinch Clamps)** so already-printed Batch-1 shells (`Slim 01–06`) clamp effortlessly in open air with **zero 20-hour shell reprints**.
- **`webgl-cad-turntable-studio` Laws 8 & 9 (Full Seal/Nut Exploded Fidelity + Anti-Haplography Gate):**
  - Enforces real bead/cove seals, bolt-action trenches, and exploding Gold `M6` nuts + Cyan cap bolts in WebGL2 studios (`Law 8`), plus `< 45 KB` single-chunk base64 wrappers verified immediately post-write via SHA-256 + `PIL.Image.load()` (`Law 9`).
