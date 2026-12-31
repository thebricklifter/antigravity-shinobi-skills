# Foundry & Fabrication Expanding Artifact-Specific Requirements Ledger (`V17.0`)

> **Single Canonical Pre-Delivery Engineering Gate Ledger (`Law 39`).**
> Every time we start a 3D print, mold kit, cast assembly, structural bracket, or schematic, run `requirements-scope` to select relevant requirements, and run `requirements-verify` **sequentially (`Phases 1 → 9`) BEFORE returning any `.stl` or object file to the user.**

## 1. Three-Step Operating Protocol
1. **Kickoff Scoping (`requirements-scope`):** At the start of ANY new 3D print, mold kit, cast assembly, bracket, or schematic, build an Artifact Trait Profile JSON and run `mold_foundry_cli.py requirements-scope --profile-json <profile.json> --output <scoped_plan.json>`. Walk every requirement in phase order (1..9) to classify ACTIVE vs NOT_APPLICABLE with explicit trait justification, and lock filament selection (defaulting strictly to PLA unless a quantitative physical trigger fires).
2. **Sequential Pre-Delivery Verification (`requirements-verify`):** Before returning ANY .stl, CAD model, or schematic to the user, run `mold_foundry_cli.py requirements-verify --plan-json <scoped_plan.json> --checks-json <checks.json> --output <receipt.json>`. Every ACTIVE requirement executes sequentially (MAT -> PRT -> FRC -> FST -> MLD -> KIN -> ENV -> OPT -> SYS), culminating in REQ-SYS-01 ('How Does It All Go Together and Work Together as a System'). Any failed or unverified active gate exits non-zero and blocks delivery.
3. **Continuous Ledger Expansion (`requirements-add`):** Whenever bench testing, slicing, pouring, or user feedback reveals a new failure mode or artifact-specific constraint, append it permanently via `mold_foundry_cli.py requirements-add` so both ARTIFACT_REQUIREMENTS_LEDGER.json and ARTIFACT_REQUIREMENTS_LEDGER.md stay synchronized.

## 2. Material Selection Policy (`Law 36` — Default Strictly to `PLA`)
- **Default Filament:** **`PLA`** — PLA is stiffer (E ~ 3.5 GPa vs PETG ~ 2.1 GPa), cheaper, bridges cleanly without stringing on 45-deg chamfers/cartouches, holds flatter mold walls under hydrostatic head, and prints faster with higher dimensional accuracy.
- **Over-Spec Guard:** Specifying PETG/ASA/TPU when ZERO specialized triggers apply is a Gate Failure (UNJUSTIFIED_SPECIALIZED_FILAMENT) — revert to PLA.
- **When `PETG` Is Permitted:** `outdoor_weather_uv_or_freeze_thaw == true (permanent exterior rain/freeze-thaw installation)`; `sustained_operating_temp_c >= 48.0 (enclosed LED COB bay, solar-heated dark housing, or hot cure)`; `high_strain_snap_fit_pct >= 1.6 (repeated compliant C-spring detents or flex latches where PLA fractures)`; `sustained_static_creep_days >= 30 (permanent deadweight wall hanger / cleat under multi-month/year static stress)`
- **When `ASA` Is Permitted:** `direct_unshaded_uv_years >= 2 AND sustained_operating_temp_c >= 65.0`
- **When `TPU` Is Permitted:** `elastomer_gasket_or_seal == true OR collapsible_flexible_bladder == true`

## 3. How to Determine Requirement Relevance on Any New Object
- 1. Identify `artifact_kind`: `fdm_printed_part`, `mold_kit`, `cast_fixture_assembly`, `structural_bracket`, `stereotomy_masonry`, or `schematic_diagram`.
- 2. Answer the 14 physical trait questions honestly from real operating conditions (NOT hypotheticals): Is it indoors at room temp? (-> PLA!). Does a human tighten a bolt, slide a part, or pour a liquid? Does gravity, bolt preload, or wrench torque bend an arm or root section? Does it mate with already-printed or already-cast frozen hardware?
- 3. Never skip `always: true` gates (`REQ-MAT-01`, `REQ-SYS-01`, `REQ-SYS-02`). Domain gates (`PRT`, `FRC`, `FST`, `MLD`, `KIN`, `ENV`, `OPT`) activate strictly when their physical trait is present, keeping simple prints fast while making complex multi-physics assemblies airtight.

| Trait Key | When to Set `true` |
| :--- | :--- |
| `produces_stl_mesh` | True whenever one or more 3D printable .stl meshes are generated. |
| `wide_flat_bed_footprint` | True when X or Y bed footprint >= 140 mm (prone to corner peel/warp). |
| `experiences_structural_forces` | True whenever the part carries deadweight, bolt preload, clamping reaction, wrench torque, buoyancy hold-down, or pry loads (nearly all functional parts). |
| `has_cantilever_or_bolted_arm` | True when a tab, clevis, hook, bracket arm, or flange projects away from a main body to carry a screw, pin, latch, or load (e.g. French cleat screw arm, clamp jaw). |
| `mates_with_heavy_cast_shell` | True when a printed insert/bracket supports or locks inside a cast concrete/stone shell. |
| `is_clamp_or_hook` | True when the part acts as a pinch clamp, C-clamp, or cantilevered hook jaw. |
| `has_threaded_fasteners` | True when M-series/machine screws, nuts, washers, or masonry anchors interface with the object. |
| `has_recessed_allen_bolt` | True when a socket/button-head screw sits inside a trench, pocket, or recessed counterbore. |
| `contains_liquid_pour` | True for silicone mother molds, core boot molds, funnels, hoppers, and casting jigs. |
| `has_removable_baseplate_seam` | True when mold walls bolt onto a separate baseplate holding low-viscosity liquid. |
| `has_submerged_core` | True when an inner plug/core is suspended inside denser liquid silicone or vibrated concrete. |
| `is_multi_part_assembly` | True whenever >= 2 physical parts (including frozen prior prints, cast shells, glass, or wall cleats) mate together. |
| `has_frozen_legacy_parts` | True when mating parts are already printed or cast and MUST NOT be reprinted. |
| `outdoor_or_wet_environment` | True when exposed to rain, condensation, washdown, or outdoor masonry walls. |
| `has_electrical_wiring` | True when wires, barrel jacks, drivers, or LED strips route through or mount on the object. |
| `has_optical_window_or_emitter` | True when LEDs/light pass through an internal reflector chamber or glazed window. |
| `is_stereotomy_masonry` | True when decomposing a 3D stone/concrete sculpture or arch into interlocking blocks. |

## 4. Sequential Phase-Ordered Requirements Catalog

### Phase 1 — `MAT`: Material Selection & Filament Justification

#### `REQ-MAT-01` — Default-to-PLA Policy & Quantitative Specialized-Filament Justification *(Law 36)*
- **Origin / Failure Prevented:** Defaulting casually to PETG introduces stringing on overhangs, higher material cost, and lower elastic modulus (2.1 vs 3.5 GPa) on indoor molds/jigs where PLA prints cleaner and stiffer; conversely, indoor PLA creeps or softens outdoors above 48 C.
- **Relevance Rule:** `{"always": true}` — ALWAYS active for every physical part or bill of materials. Default every part to PLA first; only upgrade a specific part to PETG/TPU/ASA if at least one quantitative environmental, thermal (>= 48 C), elastic snap-strain (>= 1.6%), or long-term static creep (>= 30 days) trigger is true.
- **Verification Protocol (`material-audit`):** Run `mold_foundry_cli.py material-audit` against the part list and operating conditions; reject unjustified PETG/ASA/TPU on indoor/low-temp tooling and reject un-rated PLA on high-temp or permanent outdoor creep-loaded hangers.
- **Binary Pass Threshold:** `0 over-specified parts AND 0 thermally/environmentally under-rated parts`

#### `REQ-MAT-02` — Tactile Material-Class Encoding in Part ID Cartouche *(Law 26 / Law 36)*
- **Origin / Failure Prevented:** White PLA mold parts and white PETG outdoor sconce inserts look identical on the workbench and require different slicer profiles and recycling streams.
- **Relevance Rule:** `{"all_traits": ["produces_stl_mesh"]}` — Active whenever generating .stl files, especially in mixed PLA + PETG projects.
- **Verification Protocol (`material-audit`):** Verify PLA parts use unadorned family totems while PETG/ASA parts carry the two tactile dots (`••`, `is_petg=True`) and matching `_PLA.stl` / `_PETG.stl` filename suffixes.
- **Binary Pass Threshold:** `100% filename suffix and cartouche material-marker parity`

### Phase 2 — `PRT`: FDM Printability, Mesh Topology & Part Identification

#### `REQ-PRT-01` — Closed 2-Manifold Watertight Topology, Bed Fit & < 950k Triangle Budget *(Law 6 / Law 30)*
- **Origin / Failure Prevented:** `02_Batch2` and `06_Batch2` raw Marching Cubes meshes exceeded 1,000,000 triangles, triggering PrusaSlicer's lossy auto-simplify warning.
- **Relevance Rule:** `{"all_traits": ["produces_stl_mesh"]}` — Active for every generated .stl file without exception.
- **Verification Protocol (`stl-audit`):** Run `decimate_planar_manifold_mesh` on planar regions, then execute `mold_foundry_cli.py stl-audit --max-triangles 950000` to verify 0 boundary edges, 0 non-manifold edges, 0 degenerate tris, SO(3) printer-bed fit, and <= 950,000 triangles.
- **Binary Pass Threshold:** `closed_2manifold == true, fits_printer_bed == true, triangles <= 950000`

#### `REQ-PRT-02` — True Layer-1 Bed Seating & Cumulative-Grounded Zero-Support Overhangs (`Supports: None`) *(Law 7 / Law 32)*
- **Origin / Failure Prevented:** Prongs sticking out of vertical walls, downward `-Z` cleat hooks, bottom corner overhangs on `08`'s rear pocket, and unclipped `r=1.0 mm` bed fillets caused mid-air stringing when printed with `Supports: None`.
- **Relevance Rule:** `{"all_traits": ["produces_stl_mesh"]}` — Active for every FDM .stl intended for one-shot support-free printing (our universal shop standard).
- **Verification Protocol (`slicer-overhang-audit`):** Pre-orient the mesh onto `Z_min = 0.0` and run `mold_foundry_cli.py slicer-overhang-audit` propagating a cumulative 45-52 deg grounded support cone strictly from Layer 1 (`<= 0.15 mm`).
- **Binary Pass Threshold:** `floating_midair_islands == 0, max_unsupported_cantilever_mm2 <= 45.0, max_ungrounded_bridge_span_mm <= 16.0`

#### `REQ-PRT-03` — Zero Residual Boolean Subtraction Slivers & Thin Razor Fins *(Law 30)*
- **Origin / Failure Prevented:** `07_Batch2` Concrete Hopper had two unwanted raised protrusions on the exit hole rim left behind when a wide chute subtraction grazed a thin outer liner lip.
- **Relevance Rule:** `{"all_traits": ["produces_stl_mesh"]}` — Active for every CSG/SDF-generated .stl mesh.
- **Verification Protocol (`sliver-audit`):** Run `mold_foundry_cli.py sliver-audit` slicing the exported binary .stl every 0.65 mm above Z = 1.2 mm at 0.25 mm pixel resolution.
- **Binary Pass Threshold:** `0 detached sliver islands (< 1.40 mm) and 0 attached razor fins persisting >= 1.80 mm in Z`

#### `REQ-PRT-04` — Binary-STL Positive Feature Presence & Empty Clearance Zone Proof *(Law 30)*
- **Origin / Failure Prevented:** An SDF sign inversion (`+ 9.0` vs `- 9.0`) silently erased the 9 mm bumper lip on `06_Batch2` Tilt Ramp while leaving the mesh a valid manifold.
- **Relevance Rule:** `{"all_traits": ["produces_stl_mesh"]}` — Active whenever critical functional protrusions (bumper lips, hooks, guide rails, bosses) or open windows/chutes are modeled via CSG/SDF.
- **Verification Protocol (`feature-audit`):** Run `mold_foundry_cli.py feature-audit` testing `must_exist` and `must_be_empty` bounding boxes directly on the exported binary .stl vertex cloud.
- **Binary Pass Threshold:** `100% of must_exist and must_be_empty STL vertex assertions pass`

#### `REQ-PRT-05` — Wide-Footprint Anti-Lift Corner Radius, Flush Mouse-Ears & Through-Edge Kerfs *(Law 9 / Law 23)*
- **Origin / Failure Prevented:** `02_Batch2` Mold-2 Boot Baseplate pulled up at the corners on the MK4 bed and scraped the nozzle on top layers due to biaxial thermal contraction.
- **Relevance Rule:** `{"all_traits": ["produces_stl_mesh", "wide_flat_bed_footprint"]}` — Active whenever a part's bed footprint exceeds 140 mm in X or Y; skip for compact brackets/caps (< 140 mm) unless high-warp polymer is used.
- **Verification Protocol (`ergonomics-audit`):** Enforce `R >= 18 mm` outer corners, `Ø22-26 x 0.60 mm` corner mouse-ears, through-edge + diagonal corner-isolation kerfs, and verify >= 4.0 cm² Layer-1 PEI contact in all 4 quadrants via `ergonomics-audit`.
- **Binary Pass Threshold:** `All 4 outer corner quadrants >= 4.0 cm² true Layer-1 bed contact`

#### `REQ-PRT-06` — Zero-Island 45-Deg V-Chisel Part ID & Orientation Cartouche *(Law 26)*
- **Origin / Failure Prevented:** Unmarked multi-part mold pieces are easy to mix up or mount 180-deg backwards; standard fonts create tiny peeling islands inside 0, 6, 8, 9.
- **Relevance Rule:** `{"all_traits": ["produces_stl_mesh"]}` — Active on every printed .stl part.
- **Verification Protocol (`id-audit`):** Stamp `sdf_foundry_cartouche_3d` (`[TOTEM] [NUM] [DIR]`, stroke >= 1.2 mm, 0 enclosed islands, z_bed >= 2.5 mm, strictly off wetted/seal faces) and verify physical V-groove facets via `id-audit` or `feature-audit`.
- **Binary Pass Threshold:** `Cartouche present on dry exterior face with 0 enclosed islands and <= 0.08 cm² ceiling`

#### `REQ-PRT-07` — Zero Intersecting-Gable Hanging Points & Horizontal Knife-Edge Keels *(Law 41)*
- **Origin / Failure Prevented:** On V16.0 08, adjacent 45-deg pocket roofs (cleat_rec vs dc_bay on +X, and cleat_rec vs dock_gusset_v/rear_thumb_bay on -X) crossed over the 6.6 mm rear wall and diverged upward into downward-pointing V-pendants. Because all 2D triangle faces were 45 deg or 90 deg and the slice tip area was 0.6-4.3 mm^2, both PrusaSlicer and area overhang caps missed them, yet the 0-deg horizontal knife-edge keel forced a 6.69 mm mid-air nozzle hairpin U-turn that strung out.
- **Relevance Rule:** `{"all_traits": ["produces_stl_mesh"]}` — Active for every generated .stl mesh intended for support-free printing.
- **Verification Protocol (`slicer-overhang-audit`):** Run slicer-overhang-audit (Law 41 fine-pitch EDT single-layer reach scan with opposing-anchor dot-product bridge filter); either preserve >= 2.4 mm unbroken Layer-1-grounded pillars between adjacent cutouts or chamfer any saddle wall re-entry along wall thickness at 45 deg.
- **Binary Pass Threshold:** `hanging_pendant_tip_count == 0 (max 1-sided cantilever reach <= 1.85 mm per 0.30 mm layer)`

#### `REQ-PRT-08` — Canonical Single-Primitive Cavities, Unbroken Partition Walls & Viewer-to-STL Voxel Parity *(Law 44)*
- **Origin / Failure Prevented:** Patchwork Boolean sub-boxes (dc_bay_base + slack_box_vault + wire_ch_vert) created a bumpy top-left cable pocket and L-steps, while a full-span sCylX(-77.5,77.5) shortcut in the WebGL viewer punched a bogus circular hole through 08B's wing bolt chamber wall into the top-screw cavity.
- **Relevance Rule:** `{"all_traits": ["produces_stl_mesh"]}` — Active whenever 3D printable .stl meshes with internal cavities, fastener bays, or paired WebGL viewers are produced.
- **Verification Protocol (`boolean-hygiene-audit`):** Run `mold_foundry_cli.py boolean-hygiene-audit`: verify <=1 monotonic roof peak and 0 stalactite cusps per cavity, 100% solid partition walls between adjacent stations, <=0.60 mm tunnel width continuity, and >=98% JS-to-Python voxel IoU parity.
- **Binary Pass Threshold:** `0 multi-peak bumpy roofs, 0 stalactites, 100% solid partition walls, 0 L-steps, and JS viewer IoU >= min_iou`

### Phase 3 — `FRC`: Structural Forces, Root Bending Substantiality & Load Paths

#### `REQ-FRC-01` — Zero 3D-EDT Structural Choke Necks Across All Solid Lobes *(Law 31)*
- **Origin / Failure Prevented:** `11_Batch2` `jaw_R` had a 0.85 x 0.35 mm starved CSG union corner neck that passed 2-manifold checks yet would snap immediately under hand tightening.
- **Relevance Rule:** `{"all_traits": ["produces_stl_mesh", "experiences_structural_forces"]}` — Active for every functional printed part.
- **Verification Protocol (`neck-audit`):** Run `mold_foundry_cli.py neck-audit` (3D Euclidean Distance Transform erosion at `min_neck_mm >= 2.60 mm` general / `>= 3.20 mm` clamps) to confirm the solid never splits into >= 2 lobes (>= 150 mm³).
- **Binary Pass Threshold:** `0 choke-neck lobe splits below min_neck_mm`

#### `REQ-FRC-02` — Cantilever, Clevis & Root-Join Bending/Shear/Torsion Substantiality (`SF >= 3.0`) *(Law 37)*
- **Origin / Failure Prevented:** In `V16.0`, the join between `10` French Cleat and its `X = -48` clevis screw arm had a 3.6 x 7.2 mm V-valley (`A = 25.9 mm²`, `S_z = 15.5 mm³`) — passing `neck-audit` (>= 2.6 mm) yet hitting 182 MPa (`SF = 0.26`) under a 120 N eccentric bolt pull across its 23.6 mm lever arm!
- **Relevance Rule:** `{"any_traits": ["has_cantilever_or_bolted_arm", "is_clamp_or_hook", "experiences_structural_forces"]}` — Active whenever forces act across a lever arm, bolted tab/clevis, wall hanger root, clamp jaw, or structural bridge. Slice every critical load-transfer root plane!
- **Verification Protocol (`structural-force-audit`):** Run `mold_foundry_cli.py structural-force-audit`: slice the actual binary .stl mesh across each declared critical cut plane, compute exact cross-sectional area A, second moments I_uu/I_vv, section moduli S_u/S_v, and combined axial + biaxial bending + shear + wrench-torsion von Mises stress under worst-case bolt/pry/deadweight loads, enforcing `SF >= 3.0`, `min_root_dim_mm >= 6.0`, and gusset triangulation.
- **Binary Pass Threshold:** `safety_factor >= 3.0, area_mm2 >= min_area_mm2, and root thickness >= min_thickness_mm across all cut planes`

#### `REQ-FRC-03` — Interlayer Z-Delamination Guard (Avoid Primary Bending Tension Across Print Layers) *(Law 31 / Law 37)*
- **Origin / Failure Prevented:** FDM Z-layer tensile bond strength (~18-26 MPa) is ~45-55% of XY filament strength (~48-60 MPa); orienting a clamp or hanger so primary bending pulls layers apart halves load capacity.
- **Relevance Rule:** `{"all_traits": ["produces_stl_mesh", "experiences_structural_forces"]}` — Active whenever orienting load-bearing brackets, cleats, or clamps on the build plate.
- **Verification Protocol (`structural-force-audit`):** Orient parts so primary tensile/clamping loops lie in continuous XY perimeters (e.g. `10` printed flat on its rear wall face so XY perimeters wrap continuously from masonry anchors into the screw arm!), and apply a 0.50x Z-anisotropy knockdown factor inside `structural-force-audit` whenever normal stress acts along `Z_slicer`.
- **Binary Pass Threshold:** `SF >= 3.0 even after 0.50x Z-interlayer knockdown when tension has a Z_slicer component`

#### `REQ-FRC-04` — Symmetric Compression Saddle, Reinforced Cleat Header & Anti-Cocking Clamp Seat *(Law 33)*
- **Origin / Failure Prevented:** Hanging a heavy cast concrete shell from a single bottom bolt concentrates stress; a < 2 mm header above a cleat pocket shears through; and an uneven floor gap tilts the shell when tightening an off-center bolt.
- **Relevance Rule:** `{"all_traits": ["mates_with_heavy_cast_shell"]}` — Active whenever a printed core/cartridge/bracket supports or hangs a cast concrete/stone body.
- **Verification Protocol (`load-path-audit`):** Run `mold_foundry_cli.py load-path-audit` on the 3D SDF assembly to verify upper compression saddle bearing area (`>= 18 cm²`), lateral X-centroid alignment (`<= 8 mm`), cleat header thickness (`>= 15 mm`), uniform L/C/R floor clamp gap (`0.10..0.55 mm`), and solid nut boss (`>= 3.5 mm`).
- **Binary Pass Threshold:** `All 6 Law-33 load-path and anti-cocking thresholds satisfied`

#### `REQ-FRC-05` — Work-First Pinch Gap & Anti-Twist Reaction Backstops on Clamps *(Law 31)*
- **Origin / Failure Prevented:** `11_Batch2` pinch clamp rear heels touched at 0.05 mm before the seam closed (see-saw prying the mold open!), while outboard hook bolts lacked anti-twist reaction levers.
- **Relevance Rule:** `{"all_traits": ["is_clamp_or_hook"]}` — Active strictly when designing printed clamps, retro-fit jaws, or cantilevered hook fasteners; N/A when clamping directly via in-line flange bolts.
- **Verification Protocol (`clamp-audit`):** Run `mold_foundry_cli.py clamp-audit --require-stl` enforcing `g_heel >= g_work + 1.50 mm` and `L_backstop >= 1.5 * bolt_offset_mm`.
- **Binary Pass Threshold:** `0 statics, heel-pry, backstop, or neck violations`

### Phase 4 — `FST`: Fasteners, Captive Nuts & Wrench Ergonomics

#### `REQ-FST-01` — Physics-Driven Fastener Regime Selection (M6 Bolt vs. Capstan Zip-Tie vs. Direct Screw) *(Law 15 / Law 27)*
- **Origin / Failure Prevented:** Over-building tiny low-pressure silicone seams wastes print volume, while under-clamping vibrated concrete causes buoyancy float; orphan screw sizes clutter the shop.
- **Relevance Rule:** `{"all_traits": ["has_threaded_fasteners"]}` — Active whenever selecting how parts fasten together.
- **Verification Protocol (`fastener-select`):** Consolidate to the single ISO 7380 M6 button-head + plain hex nut + Ø12 mm flat washer kit (never Nyloc in printed pockets!), or evaluate `fastener-select` when choosing between M6 bolt trenches and Capstan zip-ties.
- **Binary Pass Threshold:** `Fastener clamp capacity >= 2.0x peak fluid/service load using standard M6 kit SKUs`

#### `REQ-FST-02` — Zero-Fall Solid-Floor Captive Hex Nut V-Cradles & <= 14 mm Thumb Reach *(Law 24)*
- **Origin / Failure Prevented:** On Wave-1 parts 1-6, pushing the screw from above pushed the M6 nut straight out the open bottom into the mold cavity, and deep slots couldn't be reached by a thumb.
- **Relevance Rule:** `{"all_traits": ["has_threaded_fasteners"]}` — Active whenever a captive hex nut is housed inside a printed part.
- **Verification Protocol (`ergonomics-audit`):** Verify `10.35-10.60 mm` across-flats (`< 11.1 mm` spin-lock), solid axial push-bearing floor directly opposing screw insertion, `120°` hex V-cradle backstop (`<= 0.35 mm` eccentricity), retention sill outside the `5.77 mm` corner, and thumb reach `<= 14 mm` (or wide `>= 24 mm` thumb bay).
- **Binary Pass Threshold:** `0 falling-nut, spinning-nut, or inaccessible-pocket states`

#### `REQ-FST-03` — 0-Deg Bolt-Action Screw Loading Trenches (`L >= L_bolt + H_head + 4 mm`) *(Law 24)*
- **Origin / Failure Prevented:** Rigid M6 x 35 mm steel bolts could not bend into short < 25 mm recessed mold-wall cutouts once the tip entered the Ø6.8 mm bore.
- **Relevance Rule:** `{"all_traits": ["has_recessed_allen_bolt"]}` — Active whenever a screw enters parallel to a wall inside a recessed flange/seam trench; N/A for open exterior bottom/top screw entry.
- **Verification Protocol (`ergonomics-audit`):** Enforce open trench length `>= L_shank + H_head + 4.0 mm` along the bolt axis and verify 3D rigid-body bolt+head swept insertion with 0 overlap voxels.
- **Binary Pass Threshold:** `trench_length >= L_bolt + H_head + 4.0 mm and 0 swept bolt overlaps`

#### `REQ-FST-04` — >= 110-Deg Allen-Wrench Swing Amphitheater, 360-Deg Speed Spin & Ø13.2 mm Washer Spotface *(Law 29)*
- **Origin / Failure Prevented:** Bench photos of the first test coupon showed straight trench walls choking 4 mm Allen-wrench short-arm swing below 60 deg (unable to re-index the 6-point hex!) and wide 45-deg cones starving flat washers.
- **Relevance Rule:** `{"all_traits": ["has_threaded_fasteners"]}` — Active whenever an Allen key, hex bit, or screwdriver turns a fastener on or inside the assembly (including installed wall clearance!).
- **Verification Protocol (`wrench-swing-audit`):** Run `wrench-swing-audit` (or 3D swept L-wrench clearance check against all surrounding parts + wall) verifying `>= 110°` high-torque short-arm swing, `360°` long-arm speed spin, and `Ø13.2 mm` flat washer spotfaces (`0.4-0.85 mm` micro fillet-relief chamfer).
- **Binary Pass Threshold:** `short_arm_swing_deg >= 110, speed_spin_360 == true, flat washer spotface >= 13.0 mm`

#### `REQ-FST-05` — Positive Clamping Pull Vector (Zero Outward Jack-Out or Cleat Unseating) *(Law 35)*
- **Origin / Failure Prevented:** If a bottom set screw pushes against a flat or upward-outward roof, or if a top pocket roof hits the cleat before the dovetail flanks wedge, tightening the bolt jacks the fixture OUT of its French cleat.
- **Relevance Rule:** `{"all_traits": ["has_threaded_fasteners", "is_multi_part_assembly"]}` — Active whenever tightening a screw locks two or more mating bodies together.
- **Verification Protocol (`fixture-drain-and-lock-audit`):** Trace exact contact normals and thread pull vector: captive nut sits ABOVE the fixed clevis tongue so tightening pulls the fixture DOWN (`-Z`) onto compound dovetail flanks (`+3.0 mm` clear pocket ceiling -> cams `-Y` into wall) while pinning all bodies in steel shear.
- **Binary Pass Threshold:** `Tightening pulls into positive seat (-Z, -Y) with >= 1.8 mm anti-cam ceiling clearance`

#### `REQ-FST-06` — Multi-Body Series-Clamp Vise & Spring-Washer Bolt-Reach Gate *(Law 42)*
- **Origin / Failure Prevented:** In V16.0/V16.1, tightening the bottom M6 bolt bottomed 08's floor (Z=17.08) against concrete_shell's floor (Z=16.70) after 0.38 mm, leaving 10 French Cleat floating loosely on the bolt shank (with 3.3 mm gap above and 9.1 mm gap below), AND the Z=40.25..45.60 captive nut was so high that an M6x30 bolt barely caught by 0.25 mm bare and missed completely with a split spring lock washer.
- **Relevance Rule:** `{"all_traits": ["is_multi_part_assembly", "has_threaded_fasteners", "mates_with_heavy_cast_shell"]}` — Active whenever a single bolt clamps >= 3 stacked bodies (e.g. cast shell + wall cleat + insert) or passes through a recessed cast counterbore with flat + spring lock washers.
- **Verification Protocol (`series-clamp-and-thread-audit`):** Run series-clamp-and-thread-audit to prove head_body -> middle_body -> nut_body pinch in strict series with >= 0.35 mm parallel-bypass reserve, <= 2.80 mm draw stroke, >= 4.80 mm clamped thread engagement WITH flat + split spring lock washers, and >= 2.50 mm tip headroom.
- **Binary Pass Threshold:** `parallel_bypass_reserve_mm >= 0.35, 0 floating middle plates, and full nut engagement with spring lock washer`

### Phase 5 — `MLD`: Fluid Pouring, Sealing, Buoyancy & Demolding

#### `REQ-MLD-01` — 100% Silicone Isolation — Zero Wet Concrete-on-Plastic Contact *(Law 1)*
- **Origin / Failure Prevented:** Hydrating concrete locks mechanically into 0.2 mm FDM layer lines and seizes rigid plastic molds permanently.
- **Relevance Rule:** `{"all_traits": ["contains_liquid_pour"]}` — Active for all concrete/plaster casting molds; N/A for dry brackets or Stage-3 fixture inserts.
- **Verification Protocol (`kinematic-audit`):** Verify `Dilate(Concrete, 4.0 mm) & RigidPLA == 0` across the closed Stage-2 mold assembly, with rubber-to-rubber tapered kiss-offs at all arch openings.
- **Binary Pass Threshold:** `0 concrete-to-plastic contact voxels`

#### `REQ-MLD-02` — Unpinched Insert-Deck Cascade Funnels (Silicone) & >= 50 mm Chunky-Concrete Hoppers + Air Risers *(Law 10 / Law 22)*
- **Origin / Failure Prevented:** Perimeter funnels with rear gaps leaked down the outside of Mold 1, while extending the inner funnel lip down beside the insert pinched flow too narrow for chunky Rockite/GFRC.
- **Relevance Rule:** `{"all_traits": ["contains_liquid_pour"]}` — Active for every silicone or concrete pour stage (`Gen-1A`, `Gen-1B`, `Gen-2`).
- **Verification Protocol (`ergonomics-audit`):** Stop front funnel lip on top of the inner insert deck (`throat >= 16.5 mm` silicone, `mouth >= 50 mm & throat >= 18 mm` concrete), seal back/sides 100% with deep waterfall aprons, and pair with opposite air-bleed sight risers (`ergonomics-audit`).
- **Binary Pass Threshold:** `Funnel throat/mouth >= thresholds, 0 rear leak paths, opposite riser >= 250 mm²`

#### `REQ-MLD-03` — Zero-Weep Multi-Barrier Baseplate Cup, Coining Land, Bead-and-Cove & Vaseline/TPU Seal *(Law 24 / Law 28)*
- **Origin / Failure Prevented:** Low-surface-tension liquid silicone (`21 mN/m`) wicked through thin flat baseplate cracks and chamfered split-seam T-junctions.
- **Relevance Rule:** `{"all_traits": ["contains_liquid_pour", "has_removable_baseplate_seam"]}` — Active whenever removable mold walls bolt to a baseplate to contain liquid silicone or slurry.
- **Verification Protocol (`baseplate-seal-audit`):** Run `baseplate-seal-audit`: verify zero split-seam bottom chamfer gutter, narrow inner coining land + relieved flange, Gibbs moat + round bead-and-cove (`+0.25-0.30 mm` slip), `2.15 x 1.35 mm` TPU/Vaseline channel, `+3.5 mm` outer bathtub skirt, and `<= 105 mm` bolt spacing.
- **Binary Pass Threshold:** `All 6 Law-28 zero-weep barriers verified`

#### `REQ-MLD-04` — Archimedes Buoyancy & Dynamic Vibration Hold-Down Safety Factor (`SF >= 2.0`) *(Law 4)*
- **Origin / Failure Prevented:** Lightweight 20%-infill FDM cores float violently upward in dense vibrated concrete (`2.25 g/cm³ * 1.35x surge`).
- **Relevance Rule:** `{"all_traits": ["contains_liquid_pour", "has_submerged_core"]}` — Active whenever a suspended master or inner core is submerged in liquid silicone or concrete.
- **Verification Protocol (`buoyancy`):** Run `mold_foundry_cli.py buoyancy` across all pour stages and verify external M6 Saddle hold-down bolt preload exceeds `2.0x` peak dynamic uplift.
- **Binary Pass Threshold:** `safety_factor >= 2.0 across Fluid 1A, 1B, and vibrated Fluid 2`

#### `REQ-MLD-05` — Monotonic Undercut-Free Strip-Away Demold, >= 8-Deg Concrete Draft & Vacuum Ejection *(Law 2 / Law 3 / Law 5 / Law 17)*
- **Origin / Failure Prevented:** 0-deg cylinders seize in shrinking concrete; 1-piece rigid boxes vacuum-lock silicone liners.
- **Relevance Rule:** `{"all_traits": ["contains_liquid_pour"]}` — Active for all mold boxes, core plugs, and cast concrete sockets/channels.
- **Verification Protocol (`kinematic-audit`):** Verify 3-piece orthogonal strip-away order (`Base -> Wings -> Open-Air Peel` or `Rigid Core Plug FIRST -> Collapse Inner Boot`), `0` undercut voxels along each cheek pull vector (`kinematic-audit`), and `>= 8°` draft on concrete sockets.
- **Binary Pass Threshold:** `swept_undercut_count == 0 on all mold pull vectors`

#### `REQ-MLD-06` — 20-Deg Bubble-Sweep Tilt Wedge with >= 8 mm Positive Anti-Slide Vibration Toe-Stop *(Law 11 / Law 30)*
- **Origin / Failure Prevented:** Vibrating a heavy concrete-filled mold on a smooth 20-deg ramp walks the mold downhill off the bench unless caught by a physical toe-stop lip.
- **Relevance Rule:** `{"all_traits": ["contains_liquid_pour"]}` — Active whenever casting concrete/GFRC on a tilted air-sweep ramp; N/A for flat level silicone pours.
- **Verification Protocol (`feature-audit`):** Verify `>= 8.0 mm` perpendicular downhill bumper ledge directly on the exported Tilt-Ramp `.stl` via `feature-audit`.
- **Binary Pass Threshold:** `Downhill bumper lip vertices present >= +8.0 mm above ramp plane`

### Phase 6 — `KIN`: Human-Hand Assembly, Swept Kinematics & Retention

#### `REQ-KIN-01` — Fine-Step (<= 1.0 mm) Swept Rigid-Body Insertion & Drop-On Disjointness (Incl. Installed Hardware) *(Law 16)*
- **Origin / Failure Prevented:** Static `t=0` clearance missed `09`'s outward-flared alignment pin base colliding mid-drop and missed checking whether `08` still slides into `concrete_shell` WITH the DC barrel jack and screws already installed!
- **Relevance Rule:** `{"all_traits": ["is_multi_part_assembly"]}` — Active for every multi-part assembly.
- **Verification Protocol (`system-integration-audit`):** Sweep every moving sub-assembly (with all pre-attached hardware, screws, glass, and connectors included!) at `<= 1.0 mm` steps along its true physical install trajectory (`Y` slide, `Z` drop, nut slide, wall hang) and assert `0` overlap voxels at every pose.
- **Binary Pass Threshold:** `0 interpenetrating voxels across 100% of fine-step swept assembly poses`

#### `REQ-KIN-02` — Blind Wall-Hang / Mating Alignment Envelope & Tapered Lead-In Chamfers *(Law 16 / Law 35)*
- **Origin / Failure Prevented:** Hanging a heavy concrete sconce blind against a masonry wall fails if the user has to hit a single exact millimeter Z-height before pushing against the wall.
- **Relevance Rule:** `{"all_traits": ["is_multi_part_assembly"]}` — Active whenever parts mate by hand, especially blind wall cleats, lids, and mold indexing cones.
- **Verification Protocol (`system-integration-audit`):** Verify multi-height approach clearance (e.g. `dz in [+5.5..+14.0 mm]` across `dy = +40 -> 0 mm` for wall cleats), inward-tapered frustum alignment pins (`r_tip < r_root`), and `>= 1.2 mm x 45°` lead-in chamfers on blind bores.
- **Binary Pass Threshold:** `0 collisions across full multi-height human approach envelope`

#### `REQ-KIN-03` — Positive Pre-Fastener Self-Retention During Bench Handling & Wall Hanging *(Law 35)*
- **Origin / Failure Prevented:** Without bilateral T-slot friction/interlock rails, the internal insert could slide or drop out of the concrete shell while carrying the sconce to the wall before threading the bottom bolt.
- **Relevance Rule:** `{"all_traits": ["mates_with_heavy_cast_shell"]}` — Active whenever an insert/cartridge is loaded into an outer shell prior to final wall/bench bolting.
- **Verification Protocol (`fixture-drain-and-lock-audit`):** Verify bilateral guide-rail / detent interlock (`>= 3.0 mm` engagement inside cast T-slots via `fixture-drain-and-lock-audit`) locking `±Z`, `±X`, and roll on the bench before the security bolt is installed.
- **Binary Pass Threshold:** `guide_rail_engagement_mm >= 3.0 mm and > 300 bilateral Z-interlock voxels`

#### `REQ-KIN-04` — Non-Destructive Reversible Disassembly & Maintenance Extraction Path *(Law 35 / Law 38)*
- **Origin / Failure Prevented:** Permanent adhesive or one-way snap barbs trap burnt-out LED strips or cracked stained glass inside cast concrete.
- **Relevance Rule:** `{"all_traits": ["is_multi_part_assembly"]}` — Active for all serviceable fixtures and reusable multi-pour molds.
- **Verification Protocol (`system-integration-audit`):** Verify every sub-assembly can be unlocked and withdrawn along the exact reverse kinematic trajectory using standard hand tools without breaking plastic tabs or concrete.
- **Binary Pass Threshold:** `Reversible extraction path verified with 0 one-way barb undercuts`

#### `REQ-KIN-05` — Anatomical-Root Stereotomy, Pure-Masonry Middle-Third Kern & Slender Ø1/4-in Tension Rod Economy *(Law 18 / Law 19 / Law 20)*
- **Origin / Failure Prevented:** Flat Z-pancake cuts slice thin jaw prongs that snap, while redundant coaxial metal dowels core out strong stone Torx bosses.
- **Relevance Rule:** `{"all_traits": ["is_stereotomy_masonry"]}` — Active ONLY when splitting large 3D stone/concrete sculptures or Gothic arches into multi-block masonry courses (`stereotomy-audit`); N/A for single-piece shells or brackets.
- **Verification Protocol (`stereotomy-audit`):** Run `mold_foundry_cli.py stereotomy-audit` checking `min_seam_diam >= 42 mm`, `min_prong_diam >= 32 mm`, volume conservation `>= 88%`, and `--max-pins` budget.
- **Binary Pass Threshold:** `0 thin-prong/wafer cuts and auxiliary pins <= tension-limited budget`

### Phase 7 — `ENV`: Full-Fixture Drainage, Weathering & Electrical Isolation

#### `REQ-ENV-01` — End-to-End Monotonic Gravity Drainage Exiting BOTH Insert AND Outer Cast Shell *(Law 35)*
- **Origin / Failure Prevented:** Draining `08` forward toward the windows pooled water behind the concrete shell's raised `Z = 25.1 mm` front window sills — routing a central `X = 0` sub-floor aqueduct backward down the shell's `17.0 -> 15.5 mm` cast slope drains the entire fixture cleanly out the back.
- **Relevance Rule:** `{"all_traits": ["outdoor_or_wet_environment", "is_multi_part_assembly"]}` — Active for any outdoor, marine, planter, or wet-location enclosure/sconce; N/A for indoor dry tooling.
- **Verification Protocol (`fixture-drain-and-lock-audit`):** Run `fixture-drain-and-lock-audit` tracing the 3D water path from window sills + inner chamber all the way out of the outermost shell boundary, asserting `0` blocked stations and `max_uphill_dam_mm <= 0.35 mm`.
- **Binary Pass Threshold:** `drain_blocked_stations == 0 and max_uphill_dam_mm <= 0.35 mm`

#### `REQ-ENV-02` — Dammed Lateral & Elevation Isolation Away From Electrics & Steel Fasteners *(Law 35)*
- **Origin / Failure Prevented:** Drainage channels passing near bottom DC jacks or steel M6 bolts cause corrosion and short circuits.
- **Relevance Rule:** `{"all_traits": ["outdoor_or_wet_environment"]}` — Active whenever an outdoor/wet fixture contains electrical connectors or steel fasteners.
- **Verification Protocol (`fixture-drain-and-lock-audit`):** Elevate electrical mounts onto dry pedestals (`+4 mm` above floor) and enforce `>= 25-40 mm` solid dammed lateral separation between drainage aqueducts and all electrical/bolt ports (`fixture-drain-and-lock-audit`).
- **Binary Pass Threshold:** `port_lateral_isolation_mm >= 25.0 mm (40+ mm on sconce) + raised dry pedestal`

#### `REQ-ENV-03` — Bench-Preassemblable Recessed Connector Mount & Generous Unkinked Wire Routing *(Law 35)*
- **Origin / Failure Prevented:** Threading a panel-mount DC barrel jack nut inside a deep narrow tunnel is nearly impossible by hand; a recessed underside U-fork lets you pre-tighten the hex nut in open air on the bench and slide straight in!
- **Relevance Rule:** `{"all_traits": ["has_electrical_wiring"]}` — Active whenever panel-mount connectors, LED strips, solar cells, or cables install into the part.
- **Verification Protocol (`system-integration-audit`):** Provide open-rear U-fork / bench-accessible wrench clearance for panel jacks, `>= 10-12 mm` wide `45°`-gabled wire chases with smooth bend radii, and verify both pre-installed connector slide-in AND external plug insertion with 0 voxel collisions.
- **Binary Pass Threshold:** `Wire channel width >= 10 mm and 0 swept collisions for installed jack + mating plug`

#### `REQ-ENV-04` — Pre-Installed Flexible LED/COB Strip, Boot & Below-T-Slot Cable Bend-Radius Gate *(Law 43)*
- **Origin / Failure Prevented:** A real 10x5 mm IP67 silicone COB strip has 100.3 mm cut intervals (~200.6 mm for 2 segments) plus a ~25x12.5x7.5 mm molded silicone solder boot and 4.8 mm jacketed cable; in V16.0 it overhung both ends, blocked 09's Y=45.5 screw holes, and lacked a gradual side bend loop below the T-slot into the rear electrics channel.
- **Relevance Rule:** `{"all_traits": ["has_electrical_wiring", "has_optical_window_or_emitter"]}` — Active whenever a flexible LED/COB strip, molded strain-relief boot, or jacketed harness mounts across an internal lid/insert.
- **Verification Protocol (`cob-harness-and-glazing-audit`):** Run cob-harness-and-glazing-audit to verify >= 10 mm screw-to-COB clearance, open-ended vertical drop-in assembly with COB pre-mounted, R_bend >= 16 mm recessed side routing below T-slot rails into the rear wire chase, 0 vestigial top-saddle holes, and >= 1.0 mm shell wall clearance.
- **Binary Pass Threshold:** `min_screw_to_cob_edge_mm >= 10.0, open_ended_full_span_pass_through == true, min_cable_bend_radius_mm >= 16.0`

### Phase 8 — `OPT`: Optical Chamber Geometry, Glare & Visual Cleanliness

#### `REQ-OPT-01` — 100% Open Window Daylight Aperture (Zero Walled-In Translucent Plastic Behind Glass) *(Law 34)*
- **Origin / Failure Prevented:** In an earlier iteration, solid PETG walls accidentally bridged across the front Gothic window openings, blocking light because multi-perimeter PETG is opaque/milky.
- **Relevance Rule:** `{"all_traits": ["has_optical_window_or_emitter"]}` — Active whenever an insert sits behind architectural windows, lenses, or stained glass.
- **Verification Protocol (`system-integration-audit`):** Project rays across 100% of the outer shell's open window aperture (`sh_open_xz`) through the insert's front valance zone and assert `0` occluded pixels.
- **Binary Pass Threshold:** `window_occluded_pixels == 0 across all glazed bays`

#### `REQ-OPT-02` — True Downward-and-Backward Indirect Emitter Aim & <= 5% Direct Unbounced Glare *(Law 34)*
- **Origin / Failure Prevented:** An upright-printable 45° front corbel aims LEDs straight out the glass (~80% glare), while an inverted ramp slope aims LEDs upward (+Z) into the lid instead of down into the reflecting chamber!
- **Relevance Rule:** `{"all_traits": ["has_optical_window_or_emitter"]}` — Active for all indirect-lit luminaires, lanterns, and backlit panels.
- **Verification Protocol (`chamber-optics-audit`):** Verify emitter surface normal points genuinely downward AND backward (`ny <= -0.50, nz <= -0.25`) and run the 30,000-ray Monte-Carlo radiosity trace (`chamber-optics-audit`).
- **Binary Pass Threshold:** `direct_unbounced_glare_pct <= 5.0% and window uniformity_ratio <= 4.0`

#### `REQ-OPT-03` — 100% Featureless X-Invariant Reflecting Chamber Behind Windows *(Law 34)*
- **Origin / Failure Prevented:** Internal bolt bosses, wire channels, or cleat pockets protruding into the reflecting wall cast ugly dark shadows and silhouettes visible right behind translucent stained glass.
- **Relevance Rule:** `{"all_traits": ["has_optical_window_or_emitter"]}` — Active whenever a diffuse reflector wall is visible behind clear or stained glass.
- **Verification Protocol (`chamber-optics-audit`):** Hide all mechanical/electrical pockets strictly behind the curved cyclorama wall (`Y < Y_scoop(Z)`), verify `max_x_ptp_mm <= 0.55 mm` across all window-visible rays, and verify `lr_shroud_asymmetry_pct <= 5.0%` on the exported `.stl` (`chamber-optics-audit`).
- **Binary Pass Threshold:** `cyclorama X-variation <= 0.55 mm and L/R STL asymmetry <= 5.0%`

#### `REQ-OPT-04` — Forgiving Deep Glass C-Channel Retention & Rounded Window Arch Silhouette Parity *(Law 43)*
- **Origin / Failure Prevented:** Hand-scored 3 mm stained-glass panes can vary by +-1.5-2.5 mm; V16.0's 0.4 mm outer lips risked unseating slightly narrow cuts, and V16.0's 45-deg pointed Gothic insert cutouts risked showing pointy plastic haunches behind the concrete shell's semicircular rounded arches.
- **Relevance Rule:** `{"all_traits": ["has_optical_window_or_emitter", "mates_with_heavy_cast_shell"]}` — Active whenever cut glass/acrylic panes seat inside a printed insert behind cast architectural window openings.
- **Verification Protocol (`cob-harness-and-glazing-audit`):** Run cob-harness-and-glazing-audit to verify >= 4.80 mm C-channel flange overlap on all vertical & top glass edges, 0 occluded window pixels pre- and post-clamp, and true rounded semicircular insert arches recessed >= 1.20 mm behind the cast concrete arch silhouette.
- **Binary Pass Threshold:** `min_vertical_c_channel_wrap_mm >= 4.80, top_keeper_c_channel_wrap_mm >= 4.80, insert_window_is_true_rounded_arch == true, 0 occluded pixels`

### Phase 9 — `SYS`: Total-System Integration & Pre-Delivery Visual Verification

#### `REQ-SYS-01` — Holistic Total-System Integration Check ('How Does It All Go Together and Work Together as a System') *(Law 38)*
- **Origin / Failure Prevented:** Individual parts can each be watertight and support-free while still failing when combined if assembly order traps a tool, tightening one bolt cocks another joint, or water/light/wires dead-end at a mating boundary.
- **Relevance Rule:** `{"always": true}` — ALWAYS MANDATORY as the final engineering gate before returning any .stl, mold kit, or schematic.
- **Verification Protocol (`system-integration-audit`):** Run `mold_foundry_cli.py system-integration-audit` verifying all 6 system pillars simultaneously: (1) 0-voxel seated disjointness across ALL bodies + frozen legacy parts + fasteners + wall/bench, (2) chronological step-by-step human assembly sweep (`Step k` swept against accumulated `Steps 1..k-1`), (3) pre-fastener self-retention + post-fastener 6-DOF lock without jack-out/tilt, (4) unbroken system-wide force-flow chain (`every load-bearing link SF >= 3.0`), (5) end-to-end cross-boundary functional continuity (`pour/vent, water exit out outer shell, wire path, light path`), and (6) reversible non-destructive disassembly.
- **Binary Pass Threshold:** `All 6 Total-System Integration pillars PASS with 0 cross-part conflicts`

#### `REQ-SYS-02` — Frozen Legacy Part Compatibility & Cross-Version SHA-256 / Pocket-Ruler Audit *(Law 21 / Law 24)*
- **Origin / Failure Prevented:** Modifying mating interfaces after Wave-1 or early Batch-2 parts are already printed or cast wastes 20+ hours of print time and cured Rockite/silicone.
- **Relevance Rule:** `{"all_traits": ["has_frozen_legacy_parts"]}` — Active whenever any mating part in the system has already been printed, molded, or cast by the user.
- **Verification Protocol (`system-integration-audit`):** Lock frozen part SDFs/STLs read-only, verify 0-voxel collision and positive mating engagement against exact frozen geometry inside `system-integration-audit`, and verify updated Desktop STLs match audited repo STLs by SHA-256.
- **Binary Pass Threshold:** `100% geometric compatibility with frozen parts + exact SHA-256 export match`

#### `REQ-SYS-03` — Mandatory Multi-Angle & Cutaway Visual Inspection of Actual Exported STLs + Logged Verification Receipt *(Law 30 / Law 39)*
- **Origin / Failure Prevented:** Passing numerical scripts without visually inspecting rendered elevations/cutaways of the actual exported .stl triangles let vestigial pockets, thin-looking necks, and inverted ramps slip into user review.
- **Relevance Rule:** `{"always": true}` — ALWAYS MANDATORY before presenting STLs, molds, or schematics to the user.
- **Verification Protocol (`visual-and-receipt-gate`):** Render multi-angle / cross-section visual proof plates from the actual exported `.stl` meshes + analytical assembly, inspect the PNG directly via `read_file` to confirm structural proportions, clean chambers, and zero visual artifacts, and record the completed sequential run in `ARTIFACT_VERIFICATION_HISTORY.jsonl` via `requirements-verify`.
- **Binary Pass Threshold:** `Proof PNG rendered & visually verified + sequential compliance receipt appended to ledger history`

#### `REQ-SYS-04` — Design Feature Intent, Anti-Deterioration & Anti-Duplication Registry *(Law 40)*
- **Origin / Failure Prevented:** Unlabeled CAD features cause silent regressions (erased bumper lips, walled-in windows), vestigial leftover pockets, or accidental doubling-up of competing channels/clips across iterations.
- **Relevance Rule:** `{"all_traits": ["produces_stl_mesh"]}` — Active for every CAD/SDF part build producing .stl meshes.
- **Verification Protocol (`feature-ledger-audit`):** Maintain a `feature_intent_registry.json` mapping 100% of CSG `sdf_union`/`sdf_diff` operands to unique `functional_slot` roles, plain-English purposes, and `REQ-*` links, plus retired-feature quarantine; verify via `mold_foundry_cli.py feature-ledger-audit --require-stl`.
- **Binary Pass Threshold:** `0 unregistered mystery CSG ops, 0 missing/deteriorated features, 0 duplicate functional slots, 0 vestigial regressions`

