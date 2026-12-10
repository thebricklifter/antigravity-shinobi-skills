# Release Notes — `v12.3.0` (`V12.3` Standardized Zero-Island `45°` Part ID Cartouches, Mesh-Verified `id-audit`, Dynamic `M6` vs. Capstan Zip-Tie Fastener Engine & MK4 Seam Test Rig)

## Headline
**Upgrades the Two-Fluid Mold Foundry Engine to `V12.3` (`27` Non-Negotiable Laws + `id-audit` & `fastener-select` CLIs), stamps all `11` Second-Wave (`Batch 2`) `.STL`s and the Prusa MK4 Dual-System Seam Test Rig with zero-island `45°` V-chisel Part ID Cartouches, and codifies physics-based dynamic selection between `0°` `M6` Bolt-Action Trenches and Self-Threading Capstan Zip-Ties.**

## Key Additions in `v12.3.0` (`V12.3`)
- **Zero-Island `45°` V-Chisel Part ID Cartouche System (`Law 26` — `sdf_foundry_cartouche_3d` + `id-audit`):**
  - Eliminates unmarked parts and fiddly serif/island text defects via a standardized 3-slot `[FAMILY TOTEM] [STENCIL DIGITS] [DIRECTION ARROW]` grammar (`◇` Mold 1, `<<·>>` Mold 2, `▲` Concrete Pour, `✦••` Outdoor PETG Sconce, `><` Clamps/Test; open-bridged stencil numerals `0`–`9` proven `n_comp == 1` zero floating islands; `◁` Left, `▷` Right, `△` `+Z` Up/Pour/Wall-Up).
  - Carved with exact `45°` V-chisel bevels strictly above `Z_bed >= 2.5 mm` on dry exterior faces (`0.00 cm²` overhang in both horizontal top-deck and vertical-wall poses) and physically verified on exported `.STL` triangles by `mold_foundry_cli.py id-audit --require-stl`.
- **Dynamic Seam Fastener Physics Selector (`Law 27` — `select_optimal_seam_fastener` + `fastener-select`):**
  - Automatically selects between `M6_BOLT_TRENCH_V_CRADLE` (`1,800–2,600 N`, `175 kN/mm` rigid steel for vibrated concrete/buoyancy/high-cycle seams with `>= 45 mm` runway), `CAPSTAN_ZIP_TIE_SADDLE` (`1.50× T_pull` around `R >= 5.8 mm` capstan drums in a `25.5 mm` footprint with blind auto-return `R = 9.3 mm` U-chute, flush tangent pawl pocket, `8 mm` snip slot & Anti-Pry Heel Land for unvibrated silicone and tight curved petals), `OUTBOARD_PARALLEL_PINCH_CLAMP`, and `HYBRID_M6_ENDS_PLUS_ZIP_STITCH`.
- **Prusa MK4 Dual-System Seam Test Rig + Stamped Wave-2 (`Batch 2`) Kit:**
  - Ships `build_mk4_m6_vs_ziptie_test_rig.py`, `seam_clamp_test_rig_studio.html` (`jsc-verify` inline WebGL2 cutaway studio), `build_v12_3_stamped_batch2_and_test_rig.py`, `seam_test_rig_physics_and_stl_proof.png`, and `v12_3_part_id_cartouche_and_fastener_proof.png`.
