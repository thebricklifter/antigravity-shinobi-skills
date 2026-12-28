# Option 2A V3 Stage-3 V17.0 Outdoor Sconce + PLA Toyo Glass-Cutting Jig — Complete Design Feature Intent & Anti-Drift Registry (`V17.0`)

> **Canonical Feature Intent, Anti-Deterioration & Anti-Duplication Ledger (`Law 40` / `REQ-SYS-04`).**
> Every geometric feature (additive boss/wall/rail and subtractive pocket/bore/aqueduct/cartouche) is labeled with its exact CAD symbol, single-owner `functional_slot`, plain-English purpose, and linked `REQ-*` IDs so future edits never erase load-bearing features, leave vestigial pockets, or double up on redundant mechanisms.

## Part `08_Batch2_Stage3_White_Reflector_Cartridge_PETG` — `cartridge_v17_0()`
- **Role:** Removable matte-white indirect integrating optical chamber with rounded window arches, forgiving 5.5 mm glass C-channels, snugger C-spring T-slot rails, below-T-slot COB/cable bend raceways, lowered spring-washer captive M6 nut, 3-body series-clamp reserve floor, and rear-center sub-floor drainage aqueduct.
- **Exported STL:** `08_Batch2_Stage3_White_Reflector_Cartridge_PETG.stl`

| Feature ID | CAD Symbol | Polarity | Functional Slot | What It Is For (Why It Exists & What Breaks Without It) | Linked Requirements |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `F-08-01` | `floor_slab` | `additive_solid` | `structural.insert_floor_seat` | Forms the flat Layer-1 print base (Z=19.95 mm) sitting +0.60 mm above 10's clevis underside to guarantee true 3-body series clamping while pitching chamber moisture toward X=0. | `REQ-PRT-02`, `REQ-FST-06`, `REQ-ENV-01` |
| `F-08-02` | `bp` | `additive_solid` | `structural.rear_dovetail_spine_wall` | Rear structural spine wall housing the compound French-cleat receiver with Law 41 unbroken +X pillar and 45-deg Y-corbel re-entry. | `REQ-PRT-07`, `REQ-FRC-04`, `REQ-KIN-02` |
| `F-08-03` | `plumb_pads` | `additive_solid` | `mounting.lower_wall_plumb_pads` | Bilateral lower-rear bearing pads (|X|=60..72.5 mm, Y=-0.50 mm) resting flush against the masonry brownstone so the sconce hangs dead-plumb. | `REQ-FRC-04`, `REQ-SYS-01` |
| `F-08-04` | `scoop_wall` | `additive_solid` | `optics.curved_cyclorama_reflector` | 100% X-invariant curved matte-white integrating cyclorama wall behind the stained glass hiding all rear fastener and electrical pockets. | `REQ-OPT-02`, `REQ-OPT-03` |
| `F-08-05` | `cleat_header_beam` | `additive_solid` | `structural.upper_vault_compression_saddle` | Solid upper vault saddle (100% unperforated in V17.0 after retiring wire_top_slot!) bearing beneath the cast concrete vault crown. | `REQ-FRC-04`, `REQ-ENV-04`, `REQ-SYS-01` |
| `F-08-06` | `side_walls_main` | `additive_solid` | `structural.lateral_chassis_cheeks` | Structural side walls with Z=120.85 mm flush seating deck, Y=31.4 mm screw-boss corbels, and 3-sided Z=125.00 mm self-locating flush cradle rims (solid across -X, split only at the +X COB exit port) so 09 drops in dead-flush. | `REQ-FRC-01`, `REQ-ENV-04`, `REQ-KIN-01` |
| `F-08-07` | `guide_rails` | `additive_solid` | `retention.shell_tslot_guide_rails` | Snugger draft-matched 45-deg bilateral T-slot rails (|X|=81.55->81.05 mm, +1.66 mm wider span than V16.0) fitting the cast concrete C-channels rattle-free without binding. | `REQ-PRT-02`, `REQ-KIN-03`, `REQ-SYS-01` |
| `F-08-08` | `sill_rear` | `additive_solid` | `glazing.rear_bottom_sill_curb` | Rear lower curb supporting the stained-glass channel and damming the reflecting chamber floor. | `REQ-ENV-01`, `REQ-SYS-01` |
| `F-08-09` | `sill_front` | `additive_solid` | `drainage.front_window_sill_dam` | Unbroken front bottom dam blocking internal moisture from entering the concrete shell's front window-sill trap. | `REQ-ENV-01` |
| `F-08-10` | `glass_dry_pads` | `additive_solid` | `glazing.dry_pane_setting_blocks` | 6x raised Z=25.25 mm dry setting pads holding the 3x 42.5x88.0 mm stained-glass panes above the cross-sill drainage gutter. | `REQ-ENV-01`, `REQ-OPT-04` |
| `F-08-11` | `glass_c_channels_front` | `additive_solid` | `glazing.forgiving_front_c_channel_flanges` | Forgiving 4.85-4.90 mm-deep front rounded-arch C-channel wrap flanges (2.80 mm thick, curving smoothly from Z=90.40 up to the 45-deg haunch Z=101.95 mm where 09 completes the full semicircle) mirroring the exterior concrete arches. | `REQ-OPT-04`, `REQ-SYS-01` |
| `F-08-12` | `glass_cushion_ribs` | `additive_solid` | `glazing.forgiving_rear_c_channel_flanges` | Matched 5.50-5.60 mm-deep rear C-channel backing flanges completing the forgiving 3.50 mm glass slot behind each concrete pier. | `REQ-OPT-04`, `REQ-SYS-01` |
| `F-08-13` | `dc_dry_pedestal` | `additive_solid` | `electrical.elevated_dry_jack_boss` | Raised Z=27.6 mm solid pedestal at X=+48 mm isolating the DC barrel jack 42+ mm laterally and vertically above the X=0 aqueduct. | `REQ-ENV-02`, `REQ-ENV-03` |
| `F-08-14` | `rounded_arch_bay_cut` | `subtractive_void` | `optics.rounded_arch_window_apertures` | 3x semicircular rounded-arch cutouts (r=17.05 mm, C1-tangent 45-deg hidden top cap) recessed >=1.55 mm behind concrete_shell's r=15.50 mm rounded stone arches so zero pointy plastic shows. | `REQ-PRT-02`, `REQ-OPT-01`, `REQ-OPT-04` |
| `F-08-15` | `cleat_rec` | `subtractive_void` | `mounting.compound_dovetail_receiver_pocket` | Compound-wedge A-frame dovetail socket (+2.45 mm lift entry, vertical below Z=31.8 mm per Law 41 Rule A) wedging 08 tight against the wall. | `REQ-PRT-07`, `REQ-FST-05`, `REQ-KIN-02` |
| `F-08-16` | `dock_clevis_v` | `subtractive_void` | `mounting.clevis_arm_saddle_pocket` | Zero-ceiling 45-deg V-clevis saddle (apex Z=30.22 mm) bearing directly on 10's 30.00 mm V-ridge so tightening the M6 bolt sandwiches 10 solidly with zero sliding. | `REQ-PRT-02`, `REQ-FST-06`, `REQ-KIN-02` |
| `F-08-17` | `unified_west_rear_bay` | `subtractive_void` | `mounting.law41_corbel_rear_cleat_bay` | Unified -X rear pocket with 45-deg outward Y-corbel saddle re-entry (Law 41 Rule B) accommodating 10's deep-keel girder with 0 hanging tips. | `REQ-PRT-07`, `REQ-FRC-02`, `REQ-KIN-02` |
| `F-08-18` | `fwd_thumb_bay` | `subtractive_void` | `fastener.rear_nut_thumb_access_bay` | 25 mm-wide 45-deg-gabled thumb bay giving effortless finger access to load the lowered Z=33.8 mm M6 hex nut. | `REQ-PRT-02`, `REQ-FST-02`, `REQ-FST-06` |
| `F-08-19` | `rear_nut_pkt` | `subtractive_void` | `fastener.security_bolt_captive_nut_pocket` | Lowered Z=33.80..39.15 mm zero-fall captive M6 hex V-cradle (-6.45 mm lower than V16.0) so M6x25, M6x30, and M6x35 bolts engage 100% of nut threads even with flat + spring lock washers. | `REQ-FST-02`, `REQ-FST-06` |
| `F-08-20` | `bolt_thru_up` | `subtractive_void` | `fastener.security_bolt_clearance_bore` | Ø6.9 mm vertical bolt bore extending up to Z=50.8 mm for full M6x25/30/35 bolt shank travel. | `REQ-FST-02`, `REQ-FST-06` |
| `F-08-21` | `bolt_headroom_cone` | `subtractive_void` | `fastener.security_bolt_tip_headroom` | 45-deg conical tip vault up to Z=54.15 mm guaranteeing >=4.0 mm tip headroom even for an M6x35 bolt installed with only a thin flat washer. | `REQ-PRT-02`, `REQ-FST-06` |
| `F-08-22` | `nut_pkt` | `subtractive_void` | `fastener.keeper_cap_rearward_nut_pockets` | 2x relocated zero-fall captive M6 nut pockets at (X=+-61.0, Y=31.4 mm), 10.5 mm clear behind the COB LED strip. | `REQ-FST-02`, `REQ-ENV-04` |
| `F-08-23` | `rail_spring_slots` | `subtractive_void` | `retention.tslot_rail_compliance_slots` | 45-deg-gabled internal C-spring flex slots giving the widened |X|=81.55 mm T-slot rails smooth compliant grip in cast Rockite channels. | `REQ-MAT-01`, `REQ-KIN-03` |
| `F-08-24` | `cob_top_pass_u` | `subtractive_void` | `electrical.cob_strip_full_span_top_cradle` | Open-ended full-width U-saddle pass-through across both side walls so 09 drops straight down with a 200.6 mm 2-segment COB strip + silicone boot already stuck in place. | `REQ-ENV-04`, `REQ-KIN-01` |
| `F-08-25` | `cob_side_raceways` | `subtractive_void` | `electrical.below_tslot_cob_bend_raceways` | 100% open-slotted exterior +X wraparound channel (R_boot>=20.4 mm, R_wire>=19.4 mm, steep 60-deg +Y corbel + 45-deg Law-41 X/Y corbel, zero closed holes!) so a pre-wired COB + DC barrel jack lays in cleanly below the T-slot rail. | `REQ-PRT-07`, `REQ-ENV-04` |
| `F-08-26` | `cob_rear_turn_in` | `subtractive_void` | `electrical.cob_cable_rear_turn_in_portal` | 100% open-backed (-Y) Law-41-corbeled rear-left turn-in channel at Z=57.5..98 mm connecting cob_side_raceways into wire_ch_vert with zero closed holes for pre-wired barrel jacks. | `REQ-PRT-07`, `REQ-ENV-04` |
| `F-08-27` | `dc_bay_inner` | `subtractive_void` | `electrical.dc_jack_nut_wrench_vault` | 45-deg-gabled interior clearance vault above the X=+48 mm dry pedestal for DC barrel-jack nut & leads. | `REQ-PRT-02`, `REQ-ENV-03` |
| `F-08-28` | `dc_rear_entry` | `subtractive_void` | `electrical.dc_jack_rear_slide_corridor` | Law-41-pillar-preserving rear entry corridor (X>=+38.8 mm) letting the pre-wired DC jack slide in from the back. | `REQ-PRT-07`, `REQ-ENV-03`, `REQ-KIN-01` |
| `F-08-29` | `dc_ufork_slot` | `subtractive_void` | `electrical.dc_jack_ufork_collar_mount` | Open-rear U-fork collar slot capturing the pre-assembled DC barrel jack at X=+48, Y=27 mm. | `REQ-ENV-03`, `REQ-KIN-01` |
| `F-08-30` | `wire_ch_vert` | `subtractive_void` | `electrical.rear_vertical_wire_chase` | 8.40 mm-wide open vertical lay-in tuck-slot flanked by 3.50 mm-thick solid rear keeper walls (forming a semi-open ~28 cm³ slack-tuck box with dc_bay_inner so extra wire loops & splices stay neatly concealed inside!). | `REQ-PRT-02`, `REQ-ENV-03`, `REQ-ENV-04` |
| `F-08-31` | `d_id_08` | `subtractive_void` | `identification.part_08_cartouche` | Zero-island 45-deg V-chisel ID cartouche (`✦•• 08 ^`) on the lower dry +X exterior cheek below the COB side raceway. | `REQ-MAT-02`, `REQ-PRT-06` |

## Part `09_Batch2_Stage3_Glass_Keeper_Cap_PETG` — `keeper_cap_v17_0()`
- **Role:** Rearward-screw optical chamber lid with full-span open-ended 27.5-deg downward COB emitter cradle and deepened 5.4 mm top glass C-channel keeper skirt, printed upside-down with 0.00 cm² overhang.
- **Exported STL:** `09_Batch2_Stage3_Glass_Keeper_Cap_PETG.stl`

| Feature ID | CAD Symbol | Polarity | Functional Slot | What It Is For (Why It Exists & What Breaks Without It) | Linked Requirements |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `F-09-01` | `lid_plate` | `additive_solid` | `enclosure.top_chamber_ceiling_plate` | Flush-seated self-locating ceiling plate (X=-70.35..+70.35, Y=25.85..58.85, Z=121.05..125.00 mm) nesting inside 08/08B's 3-sided Z=125.00 mm cradle with a 0.20 mm hairline seam and zero hover. | `REQ-PRT-02`, `REQ-ENV-04`, `REQ-KIN-01` |
| `F-09-02` | `cob_wedge` | `additive_solid` | `optics.downward_cob_emitter_wedge` | Full-span open-ended 27.5-deg downward / 62.5-deg backward COB reflector wedge allowing overhanging 200.6 mm COB strips to run unobstructed out both ends. | `REQ-OPT-02`, `REQ-ENV-04` |
| `F-09-03` | `front_skirt` | `additive_solid` | `glazing.top_forgiving_c_channel_keeper_lip` | Full-round Romanesque arch spandrel saddle (Z=102.15..125.0 mm, backed cleanly by cob_plane with 0.20 mm flush hairline contact across all 4 mullions and 3 semicircular round arches) with 0.00 cm² upside-down overhang. | `REQ-OPT-01`, `REQ-OPT-04` |
| `F-09-04` | `screw_bosses` | `additive_solid` | `fastener.cap_frustum_alignment_pins` | 2x 45-deg conical self-piloting alignment bosses relocated to (X=+-61.0, Y=31.4 mm) clear of the COB strip. | `REQ-PRT-02`, `REQ-KIN-01`, `REQ-ENV-04` |
| `F-09-05` | `glass_top_pocket_09` | `subtractive_void` | `glazing.upper_glass_c_channel_slot` | 45-deg upside-down V-roofed upper glass slot (Y=53.10..56.75, X=-70.2..+70.2 mm) receiving the top 6.1 mm of all 3 stained-glass panes with 0 overhang. | `REQ-PRT-02`, `REQ-OPT-04` |
| `F-09-06` | `cob_recess` | `subtractive_void` | `optics.cob_strip_adhesive_trough` | 10.9 mm-wide 45-deg-beveled full-span registration channel indexing the 10x5 mm peel-and-stick COB strip with 0.00 cm² upside-down overhang. | `REQ-PRT-02`, `REQ-OPT-02`, `REQ-ENV-04` |
| `F-09-07` | `screw_bores` | `subtractive_void` | `fastener.keeper_cap_screw_bores` | 2x Ø6.7 mm clamping bores at (X=+-61.0, Y=31.4 mm), 10.5 mm behind the COB strip so 09 installs/unscrews effortlessly with the COB in place. | `REQ-FST-01`, `REQ-ENV-04`, `REQ-KIN-04` |
| `F-09-08` | `d_id_09` | `subtractive_void` | `identification.part_09_cartouche` | Zero-island 45-deg V-chisel ID cartouche (`✦•• 09 v`) on 09's dry top deck. | `REQ-MAT-02`, `REQ-PRT-06` |

## Part `10_Batch2_Stage3_Wall_French_Cleat_PETG` — `french_cleat_v17_0()`
- **Role:** Masonry-mounted compound-dovetail French cleat with true 3-body series-clamp clevis block (Z=19.35..30.00 mm, protruding 0.60 mm below 08's floor so tightening the M6 bolt vise-locks Concrete Shell + 10 Cleat + 08 Insert with zero sliding!).
- **Exported STL:** `10_Batch2_Stage3_Wall_French_Cleat_PETG.stl`

| Feature ID | CAD Symbol | Polarity | Functional Slot | What It Is For (Why It Exists & What Breaks Without It) | Linked Requirements |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `F-10-01` | `d_plate` | `additive_solid` | `mounting.compound_dovetail_wall_plate` | Compound-tapered A-frame dovetail wall plate (+2.45 mm drop-in engagement) holding the sconce hands-free by gravity before bolting. | `REQ-FRC-02`, `REQ-FRC-03`, `REQ-FST-05` |
| `F-10-02` | `tongue_core` | `additive_solid` | `fastener.clevis_series_clamp_block` | Solid 10.65 mm-tall V-clevis clamping block (Z=19.35..30.00 mm) sandwiched directly between concrete_shell's drawn-up floor and 08's V-clevis ceiling (0.00 mm bolt sliding!). | `REQ-FRC-02`, `REQ-FST-05`, `REQ-FST-06` |
| `F-10-03` | `tongue_gusset` | `additive_solid` | `structural.deep_keel_arm_root_girder` | Monolithic 13.2 mm-tall deep-keel root girder uniting the screw arm and wall plate (SF > 4.0 under Law 37). | `REQ-FRC-01`, `REQ-FRC-02`, `REQ-FRC-03` |
| `F-10-04` | `xy_root_fillet` | `additive_solid` | `structural.arm_to_girder_xy_fillet` | 45-deg XY root fillet smoothing perimeter stress flow from tongue_gusset into tongue_core. | `REQ-FRC-02`, `REQ-FRC-03` |
| `F-10-05` | `deadbolt_thru` | `subtractive_void` | `fastener.clevis_teardrop_bolt_barrel` | Ø6.76 mm teardrop-crowned security-bolt barrel printing support-free in rx=90-deg orientation. | `REQ-PRT-02`, `REQ-FST-05`, `REQ-FST-06` |
| `F-10-06` | `entry_cone` | `subtractive_void` | `fastener.bottom_bolt_lead_in_cone` | Conical bottom lead-in funnel at Z=19.0..21.1 mm self-piloting the upward M6 bolt. | `REQ-KIN-02`, `REQ-FST-06` |
| `F-10-07` | `masonry_anchor_slots` | `subtractive_void` | `mounting.slotted_masonry_anchor_holes` | 2x horizontal leveling slots (+-2.3 mm X adjustment + flush countersinks) at X=+-13.0, Z=50.5 mm for brownstone Tapcon anchors. | `REQ-FST-01`, `REQ-FST-04` |
| `F-10-08` | `center_drain_arch` | `subtractive_void` | `drainage.cleat_rear_aqueduct_arch` | 45-deg Gothic bottom arch keeping X in [-9.5, +9.5 mm] 100% open up to Z=31.82 mm for 08's Rear Downspout Chimney. | `REQ-ENV-01`, `REQ-SYS-01` |
| `F-10-09` | `v_sight` | `subtractive_void` | `mounting.centerline_sight_notch` | Center X=0 V-sighting notch for chalk-line plumb alignment on masonry. | `REQ-KIN-02` |
| `F-10-10` | `d_id_10` | `subtractive_void` | `identification.part_10_cartouche` | Zero-island 45-deg V-chisel PETG cartouche (`✦•• 10 ^`) on the front wall-away face. | `REQ-MAT-02`, `REQ-PRT-06` |

## Part `12_Batch2_Stage3_Toyo_TC17V_Glass_Cutter_Jig_PLA` — `toyo_glass_jig_12()`
- **Role:** Monolithic stiff PLA (Law 36) benchtop glass-cutting jig sized for Hayden's 5-7/8" x 7-7/8" (149.23 x 200.03 x ~3.0 mm) stained-glass sheets and 5.00 mm Toyo TC-17V cutter, yielding up to 6 identical 42.5 x 88.0 mm panes per sheet with elevated R=2.1 mm left-rail snap-breaking fulcrum.
- **Exported STL:** `12_Batch2_Stage3_Toyo_TC17V_Glass_Cutter_Jig_PLA.stl`

| Feature ID | CAD Symbol | Polarity | Functional Slot | What It Is For (Why It Exists & What Breaks Without It) | Linked Requirements |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `F-12-01` | `base_slab` | `additive_solid` | `jig.primary_flat_glass_bed` | 5.0 mm-thick stiff 3.5 GPa PLA reference plate (151.4 mm clear Y pocket) supporting 5-7/8" x 7-7/8" (149.23 x 200.03 x 3 mm) stained-glass sheets dead-flat without flex during scoring. | `REQ-MAT-01`, `REQ-FRC-02` |
| `F-12-02` | `ext_slab` | `additive_solid` | `jig.outboard_fulcrum_deck` | Dead-flat right-side outfeed deck extension (Z=5.00 mm out to X=+68.0 mm) supporting the overhanging 7-7/8" (200.03 mm) raw glass sheet flat without rocking. | `REQ-KIN-01` |
| `F-12-03` | `left_datum_wall` | `additive_solid` | `jig.primary_x_datum_stop_fence` | Precision vertical stop wall at X=-88.00 mm establishing BOTH the 88.00 mm cross-cut (to X=0.00) AND the 42.50 mm pane-width rip (to X=-45.50) with zero moving parts. | `REQ-PRT-02`, `REQ-KIN-01` |
| `F-12-04` | `bottom_squaring_fence` | `additive_solid` | `jig.orthogonal_y_squaring_fence` | 90-deg perpendicular squaring fence at Y=-50.45 mm indexing glass sheets dead-square to both Toyo cutter channels. | `REQ-PRT-02`, `REQ-KIN-01` |
| `F-12-05` | `print_base_foot` | `additive_solid` | `jig.upright_mk4_layer1_base_foot` | Wide 25.9 cm² flat foot at Y=-62.0 mm allowing the entire 1-piece jig + overhead bridges to print vertically on MK4 with Supports: None and 0.00 mm² overhang. | `REQ-PRT-02`, `REQ-PRT-07` |
| `F-12-06` | `ext_foot` | `additive_solid` | `jig.outboard_foot_corbel` | 45-deg self-supporting base foot extension under ext_slab. | `REQ-PRT-02` |
| `F-12-07` | `bridges` | `additive_solid` | `jig.dual_overhead_cutter_guide_bridges` | Dual monolithic overhead guide bridges at X=-45.50 mm (42.5 mm rip) and X=0.00 mm (88.0 mm cross-cut) spanning a 3.75 mm clear pocket for 3 mm stained glass. | `REQ-PRT-02`, `REQ-FRC-02`, `REQ-KIN-01` |
| `F-12-07B` | `top_tie` | `additive_solid` | `jig.supportless_45deg_upper_bridge_arch` | 45-deg corbelled top tie-post above the 100 mm glass zone bridging the 3.75 mm glass slot without mid-air slicer bridges. | `REQ-PRT-02`, `REQ-PRT-07` |
| `F-12-08` | `snap_fulcrum_clean` | `additive_solid` | `jig.scored_glass_snap_fulcrum_ridge` | Elevated R=2.1 mm rounded breaking fulcrum bar mounted atop the left datum wall (X=-91.25, Z=14.5..16.6 mm) so 7-7/8" overhanging sheets lie dead-flat on the right deck while scored lines snap cleanly on the elevated rail. | `REQ-PRT-02`, `REQ-KIN-01` |
| `F-12-09` | `v_channels` | `subtractive_void` | `jig.toyo_tc17v_v_funnel_precision_slots` | Open-ended 45-deg wide V-entry funnel (17.9 mm mouth) narrowing into a 5.34 mm parallel precision guide land (+-0.17 mm wheel tracking for the 5.00 mm Toyo TC-17V head, open at both ends for the rear axle/oil screw). | `REQ-PRT-02`, `REQ-KIN-01` |
| `F-12-09B` | `sub_score_v` | `subtractive_void` | `jig.sub_wheel_grit_relief_groove` | 1.5 x 0.55 mm 45-deg micro-groove directly beneath each score line so glass micro-chips never scratch the underside of the pane. | `REQ-KIN-01` |
| `F-12-10` | `corner_relief` | `subtractive_void` | `jig.datum_corner_burr_relief` | Ø5.2 mm cylindrical corner relief at (-88.00, -50.45 mm) so glass corner flare/dust never prevents dead-square edge seating. | `REQ-KIN-01` |
| `F-12-11` | `thumb_push_hole` | `subtractive_void` | `jig.glass_ejection_finger_window` | Diamond-arched finger push-up window between the two bridges for effortless retrieval of cut 42.5 mm panes. | `REQ-PRT-02`, `REQ-KIN-01` |
| `F-12-12` | `d_id_12` | `subtractive_void` | `identification.part_12_pla_cartouche` | Zero-island 45-deg V-chisel PLA cartouche (`✦ 12 ^`, unadorned = PLA per Law 36!) on the flat rear face. | `REQ-MAT-02`, `REQ-PRT-06` |
| `F-12-13` | `d_mark_42` | `subtractive_void` | `identification.jig_42_5mm_slot_label` | 45-deg V-chisel `42` station callout engraved directly beside the 42.5 mm Pane-Width V-channel. | `REQ-PRT-06`, `REQ-KIN-01` |
| `F-12-14` | `d_mark_88` | `subtractive_void` | `identification.jig_88_0mm_slot_label` | 45-deg V-chisel `88` station callout engraved directly beside the 88.0 mm Pane-Height V-channel. | `REQ-PRT-06`, `REQ-KIN-01` |

## Retired / Superseded Features *(Anti-Vestigial Regression Quarantine)*

| Retired ID | Part | Former Symbol | Why It Was Retired | Replaced By |
| :--- | :--- | :--- | :--- | :--- |
| `RET-08-01` | `08_Batch2_Stage3_White_Reflector_Cartridge_PETG` | `top_snap_prongs` | Two horizontal prongs sticking out from the top vertical face required mid-air slicer supports and failed in printing. | `F-08-07` |
| `RET-08-02` | `08_Batch2_Stage3_White_Reflector_Cartridge_PETG` | `side_light_pockets` | Vestigial mid-height left/right rear pockets served no active fastener role and thinned the rear cyclorama backing. | `F-08-04` |
| `RET-08-03` | `08_Batch2_Stage3_White_Reflector_Cartridge_PETG` | `set_bolt_inner_tunnel` | Vestigial channel connecting the X=-48 set-bolt pocket into the inner reflecting chamber allowed moisture/light bleed. | `F-08-04` |
| `RET-08-04` | `08_Batch2_Stage3_White_Reflector_Cartridge_PETG` | `front_sill_weep_slots` | Forward drainage weeps dumped water onto the concrete shell's raised Z=25.1 mm front window sills. | `F-08-09` |
| `RET-08-05` | `08_Batch2_Stage3_White_Reflector_Cartridge_PETG` | `gothic_bay_cut` | 45-deg pointed Gothic window cutouts risked showing pointy plastic haunches behind concrete_shell's semicircular rounded arches. | `F-08-14` |
| `RET-08-06` | `08_Batch2_Stage3_White_Reflector_Cartridge_PETG` | `wire_top_slot` | Exiting the COB cable straight back over the top saddle forced a sharp kink; replaced by gradual below-T-slot side raceway loop (`cob_side_raceways` + `cob_rear_turn_in`). | `F-08-25` |

