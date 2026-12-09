#!/usr/bin/env python3
"""
Medieval Stone Joinery & York Minster Stereotomy — Assemblies 01 to 06:
  01_ashlar_bed_lead_shim      (4 parts)
  02_tabled_secret_joggle      (3 parts)
  03_double_dovetail_key       (3 parts)
  04_iron_cramp_molten_lead    (4 parts)
  05_vertical_dowel_lead_flue  (4 parts)
  06_saddle_coping_drip_throat (3 parts)

Every shared interface J(x,y,z) obeys Complementary Zero-Gap Twin-Cut Stereotomy
(`max(baseA, J + c)` vs `max(baseB, -J + c)`, `c = 0.35 mm`) guaranteeing 0 volumetric overlap.
"""

import numpy as np
from sdf_primitives import (
    CLEARANCE,
    PartSpec,
    AssemblySpec,
    sdf_box,
    sdf_cyl_x,
    sdf_cyl_z,
    sdf_union,
    sdf_intersect,
    sdf_diff,
    sdf_capsule,
    sdf_octagonal_prism_z,
    sdf_diamond_prism_z,
    sdf_double_dovetail_z,
    sdf_gable_coping_x,
    twin_cut_pos,
    twin_cut_neg,
)


# ==============================================================================
# 01. DRESSED TADCASTER ASHLAR, CLAW-CHISELED TAIL, RUBBLE CORE & LEAD PADS
# ==============================================================================
def build_01_ashlar_bed_lead_shim() -> AssemblySpec:
    c = CLEARANCE

    def j_tail(X, Y, Z):
        # Smooth 3D bonded tail wave (alternating header/stretcher depth across X and Z)
        # plus horizontal claw-chisel tooth striations on the tail face.
        y_wave = (
            8.0
            + 12.0 * np.cos(X * 0.082) * np.cos((Z - 24.0) * 0.062)
            + 0.42 * np.sin(Z * 1.65)
        )
        # Scale by 0.68 so |grad| <= 1.0 everywhere
        return (Y - y_wave) * 0.68

    def phi_lead_pads(X, Y, Z):
        # Twin milled sheet-lead stress pads set 14 mm back from front arris (Y = -56)
        pad_l = sdf_box(X, Y, Z, -52.0, -10.0, -42.0, -8.0, 44.8, 51.2, r=1.4)
        pad_r = sdf_box(X, Y, Z, 10.0, 52.0, -42.0, -8.0, 44.8, 51.2, r=1.4)
        return np.minimum(pad_l, pad_r)

    def front_ashlar_drafting(X, Y, Z, x_perp, z_lo, z_hi):
        # Subtle V-perpend groove on the dressed front face (Y = -56) to show running bond
        d_groove = sdf_box(X, Y, Z, x_perp - 0.9, x_perp + 0.9, -58.0, -54.7, z_lo - 2.0, z_hi + 2.0, r=0.2)
        return d_groove

    def sdf_lower_ashlar(X, Y, Z):
        base = sdf_box(X, Y, Z, -68.0, 68.0, -56.0, 30.0, 0.0, 48.0, r=0.9)
        d = twin_cut_pos(base, Z - 48.0, c)
        d = twin_cut_pos(d, j_tail(X, Y, Z), c)
        d = twin_cut_neg(d, phi_lead_pads(X, Y, Z), c)
        d = sdf_diff(d, front_ashlar_drafting(X, Y, Z, -16.0, 0.0, 48.0))
        return d

    def sdf_twin_pads(X, Y, Z):
        return phi_lead_pads(X, Y, Z) + c

    def sdf_upper_ashlar(X, Y, Z):
        base = sdf_box(X, Y, Z, -68.0, 68.0, -56.0, 30.0, 48.0, 96.0, r=0.9)
        d = twin_cut_neg(base, Z - 48.0, c)
        d = twin_cut_pos(d, j_tail(X, Y, Z), c)
        d = twin_cut_neg(d, phi_lead_pads(X, Y, Z), c)
        d = sdf_diff(d, front_ashlar_drafting(X, Y, Z, 18.0, 48.0, 96.0))
        return d

    def sdf_rubble_core(X, Y, Z):
        # Coursed lime-mortared magnesian rubble backing with gentle cobble relief on exterior rear/sides
        cobble = 1.35 * np.sin(X * 0.21) * np.sin(Z * 0.23) * np.clip((Y - 22.0) / 18.0, 0.0, 1.0)
        base = sdf_box(X, Y, Z, -68.0, 68.0, -10.0, 56.0, 0.0, 96.0, r=1.4) - cobble * 0.45
        base = np.maximum(base, sdf_box(X, Y, Z, -68.8, 68.8, -10.0, 56.8, 0.0, 96.0, r=0.8))
        return twin_cut_neg(base, j_tail(X, Y, Z), c)

    return AssemblySpec(
        assembly_id="01_ashlar_bed_lead_shim",
        number=1,
        title="Dressed Tadcaster Ashlar, Claw-Chiseled Tail, Rubble Core & Lead Stress Pads",
        short_title="Ashlar Bed & Lead Pads",
        category="Wall & Pier Masonry",
        historical_note=(
            "Finely dressed Tadcaster limestone ashlar courses bonded into lime-mortared rubble core via "
            "toothed tails, with inset sheet-lead pressure pads preventing front-arris spalling."
        ),
        camera_azim_deg=-38.0,
        camera_elev_deg=26.0,
        parts=[
            PartSpec(
                part_id="01_lower_ashlar_course",
                name="Lower Dressed Ashlar Course",
                material="limestone_dressed",
                sdf_fn=sdf_lower_ashlar,
                bounds=((-70.0, 70.0), (-58.0, 26.0), (-2.0, 50.0)),
                explode_vec=(0.0, -14.0, -14.0),
                pitch=0.68,
            ),
            PartSpec(
                part_id="02_twin_lead_stress_pads",
                name="Twin Sheet-Lead Stress Pads",
                material="molten_lead",
                sdf_fn=sdf_twin_pads,
                bounds=((-55.0, 55.0), (-45.0, -5.0), (43.0, 53.0)),
                explode_vec=(0.0, -12.0, 10.0),
                pitch=0.48,
            ),
            PartSpec(
                part_id="03_upper_ashlar_course",
                name="Upper Dressed Ashlar Course",
                material="limestone_ashlar_alt",
                sdf_fn=sdf_upper_ashlar,
                bounds=((-70.0, 70.0), (-58.0, 26.0), (46.0, 98.0)),
                explode_vec=(0.0, -14.0, 34.0),
                pitch=0.68,
            ),
            PartSpec(
                part_id="04_rubble_core_backing",
                name="Lime-Mortared Rubble Core",
                material="limestone_rubble",
                sdf_fn=sdf_rubble_core,
                bounds=((-70.5, 70.5), (-8.0, 58.5), (-2.0, 98.0)),
                explode_vec=(0.0, 22.0, 6.0),
                pitch=0.72,
            ),
        ],
    )


# ==============================================================================
# 02. STEPPED TABLED BED & CONCEALED INTERNAL SLATE-PEBBLE JOGGLE SHEAR JOINT
# ==============================================================================
def build_02_tabled_secret_joggle() -> AssemblySpec:
    c = CLEARANCE

    def j_tabled_bed(X, Y, Z):
        # Exterior bed at Z=48, stepping up via 45-deg bevels to Z=56 over central table (|X|<=38, |Y|<=26)
        d_rect = np.maximum(np.abs(X) - 38.0, np.abs(Y) - 26.0)
        ramp = np.clip(-d_rect, 0.0, 8.0)
        z_surf = 48.0 + ramp
        return (Z - z_surf) * 0.70710678

    def phi_slate_joggle(X, Y, Z):
        return sdf_octagonal_prism_z(X, Y, Z, 0.0, 0.0, 13.5, 34.0, 72.0, r=2.0)

    def sdf_lower_tabled(X, Y, Z):
        base = sdf_box(X, Y, Z, -66.0, 66.0, -48.0, 48.0, 0.0, 58.0, r=0.9)
        d = twin_cut_pos(base, j_tabled_bed(X, Y, Z), c)
        d = twin_cut_neg(d, phi_slate_joggle(X, Y, Z), c)
        return d

    def sdf_joggle_key(X, Y, Z):
        return phi_slate_joggle(X, Y, Z) + c

    def sdf_upper_tabled(X, Y, Z):
        base = sdf_box(X, Y, Z, -66.0, 66.0, -48.0, 48.0, 46.0, 96.0, r=0.9)
        d = twin_cut_neg(base, j_tabled_bed(X, Y, Z), c)
        d = twin_cut_neg(d, phi_slate_joggle(X, Y, Z), c)
        return d

    return AssemblySpec(
        assembly_id="02_tabled_secret_joggle",
        number=2,
        title="Stepped Tabled Bed & Concealed Internal Slate-Pebble Joggle Shear Joint",
        short_title="Tabled Bed & Slate Joggle",
        category="Shear & Bed Joinery",
        historical_note=(
            "Raised internal rectangular bed table paired with a hidden octagonal dark-slate shear joggle "
            "resists lateral spire/buttress thrust while keeping exterior bed joints razor-flush."
        ),
        camera_azim_deg=-40.0,
        camera_elev_deg=25.0,
        parts=[
            PartSpec(
                part_id="01_lower_tabled_stone",
                name="Lower Raised-Table Ashlar",
                material="limestone_dressed",
                sdf_fn=sdf_lower_tabled,
                bounds=((-68.0, 68.0), (-50.0, 50.0), (-2.0, 58.5)),
                explode_vec=(0.0, 0.0, -24.0),
                pitch=0.66,
            ),
            PartSpec(
                part_id="02_slate_pebble_joggle",
                name="Concealed Slate Shear Joggle",
                material="slate_joggle",
                sdf_fn=sdf_joggle_key,
                bounds=((-16.0, 16.0), (-16.0, 16.0), (32.0, 74.0)),
                explode_vec=(0.0, 0.0, 8.0),
                pitch=0.45,
            ),
            PartSpec(
                part_id="03_upper_tabled_stone",
                name="Upper Female-Tabled Ashlar",
                material="limestone_ashlar_alt",
                sdf_fn=sdf_upper_tabled,
                bounds=((-68.0, 68.0), (-50.0, 50.0), (46.0, 98.0)),
                explode_vec=(0.0, 0.0, 40.0),
                pitch=0.66,
            ),
        ],
    )


# ==============================================================================
# 03. DOUBLE-DOVETAIL ("CRAMPON" / BUTTERFLY) STONE TENSION KEY JOINT
# ==============================================================================
def build_03_double_dovetail_key() -> AssemblySpec:
    c = CLEARANCE

    def j_perp_v(X, Y, Z):
        # Internal vertical shear V-tongue (concealed inside |Y| <= 26 so front/rear perpends stay straight)
        x_jog = 5.5 * np.clip(1.0 - np.abs(Y) / 26.0, 0.0, 1.0)
        return (X - x_jog) * 0.88

    def phi_dovetail_socket(X, Y, Z):
        # Overshoots Z=72 top face to z1=76 so mortise top is 100% open
        return sdf_double_dovetail_z(X, Y, Z, half_len_x=38.0, waist_hy=10.5, end_hy=22.0, z0=48.0, z1=76.0, r=1.1)

    def sdf_left_block(X, Y, Z):
        base = sdf_box(X, Y, Z, -78.0, 8.0, -48.0, 48.0, 0.0, 72.0, r=0.9)
        d = twin_cut_pos(base, j_perp_v(X, Y, Z), c)
        d = twin_cut_neg(d, phi_dovetail_socket(X, Y, Z), c)
        return d

    def sdf_right_block(X, Y, Z):
        base = sdf_box(X, Y, Z, -8.0, 78.0, -48.0, 48.0, 0.0, 72.0, r=0.9)
        d = twin_cut_neg(base, j_perp_v(X, Y, Z), c)
        d = twin_cut_neg(d, phi_dovetail_socket(X, Y, Z), c)
        return d

    def sdf_butterfly_key(X, Y, Z):
        raw = phi_dovetail_socket(X, Y, Z) + c
        return np.maximum(raw, Z - 72.0)

    return AssemblySpec(
        assembly_id="03_double_dovetail_key",
        number=3,
        title="Double-Dovetail ('Crampon' / Butterfly) Stone Tension Key Joint",
        short_title="Double-Dovetail Key",
        category="Tension Course Joinery",
        historical_note=(
            "Flared double-dovetail ('queue d'aronde double') hardstone key inlaid flush into the upper bed "
            "locks adjacent ashlar blocks against horizontal tensile separation without iron corrosion risk."
        ),
        camera_azim_deg=-36.0,
        camera_elev_deg=30.0,
        parts=[
            PartSpec(
                part_id="01_left_ashlar_block",
                name="Left Tongued Ashlar Block",
                material="limestone_dressed",
                sdf_fn=sdf_left_block,
                bounds=((-80.0, 8.0), (-50.0, 50.0), (-2.0, 74.0)),
                explode_vec=(-20.0, 0.0, -10.0),
                pitch=0.66,
            ),
            PartSpec(
                part_id="02_right_ashlar_block",
                name="Right Grooved Ashlar Block",
                material="limestone_ashlar_alt",
                sdf_fn=sdf_right_block,
                bounds=((-8.0, 80.0), (-50.0, 50.0), (-2.0, 74.0)),
                explode_vec=(20.0, 0.0, -10.0),
                pitch=0.66,
            ),
            PartSpec(
                part_id="03_double_dovetail_key",
                name="Double-Dovetail Stone Crampon",
                material="slate_joggle",
                sdf_fn=sdf_butterfly_key,
                bounds=((-40.0, 40.0), (-24.0, 24.0), (46.0, 74.0)),
                explode_vec=(0.0, 0.0, 30.0),
                pitch=0.46,
            ),
        ],
    )


# ==============================================================================
# 04. FORGED WROUGHT-IRON U-CRAMP ENCAPSULATED IN MOLTEN-LEAD CHANNEL
# ==============================================================================
def build_04_iron_cramp_molten_lead() -> AssemblySpec:
    c = CLEARANCE

    def phi_lead_socket(X, Y, Z):
        ch_bar = sdf_box(X, Y, Z, -54.0, 54.0, -13.0, 13.0, 55.0, 80.0, r=1.6)
        mort_l = sdf_box(X, Y, Z, -54.0, -33.0, -13.0, 13.0, 26.0, 80.0, r=1.8)
        mort_r = sdf_box(X, Y, Z, 33.0, 54.0, -13.0, 13.0, 26.0, 80.0, r=1.8)
        pour_cup = sdf_cyl_z(X, Y, Z, 0.0, 0.0, 16.0, 55.0, 80.0)
        return sdf_union(ch_bar, mort_l, mort_r, pour_cup)

    def phi_iron_cramp_raw(X, Y, Z, z_top: float):
        bar = sdf_box(X, Y, Z, -47.5, 47.5, -6.5, 6.5, 62.5, z_top, r=1.1)
        leg_l = sdf_box(X, Y, Z, -47.5, -38.5, -6.5, 6.5, 33.0, z_top, r=1.1)
        leg_r = sdf_box(X, Y, Z, 38.5, 47.5, -6.5, 6.5, 33.0, z_top, r=1.1)
        return sdf_union(bar, leg_l, leg_r)

    def sdf_left_mortised(X, Y, Z):
        base = sdf_box(X, Y, Z, -80.0, 2.0, -46.0, 46.0, 0.0, 74.0, r=0.9)
        d = twin_cut_pos(base, X, c)
        d = twin_cut_neg(d, phi_lead_socket(X, Y, Z), c)
        return d

    def sdf_right_mortised(X, Y, Z):
        base = sdf_box(X, Y, Z, -2.0, 80.0, -46.0, 46.0, 0.0, 74.0, r=0.9)
        d = twin_cut_neg(base, X, c)
        d = twin_cut_neg(d, phi_lead_socket(X, Y, Z), c)
        return d

    def sdf_lead_jacket(X, Y, Z):
        # Fills socket up to Z=73.0 and cradles the iron dog-cramp with open top
        outer = np.maximum(phi_lead_socket(X, Y, Z) + c, Z - 73.0)
        return twin_cut_neg(outer, phi_iron_cramp_raw(X, Y, Z, z_top=82.0), c)

    def sdf_iron_dog_cramp(X, Y, Z):
        return phi_iron_cramp_raw(X, Y, Z, z_top=75.8) + c

    return AssemblySpec(
        assembly_id="04_iron_cramp_molten_lead",
        number=4,
        title="Forged Wrought-Iron U-Cramp ('Dog-Cramp') Encapsulated in Molten-Lead Channel",
        short_title="Iron Cramp & Molten Lead",
        category="Metal-Reinforced Masonry",
        historical_note=(
            "Hand-forged wrought-iron U-cramp anchored into deep vertical tang mortises across high-tension "
            "York Minster parapet/tower joints and hermetically sealed in poured molten lead against rust-jacking."
        ),
        camera_azim_deg=-38.0,
        camera_elev_deg=29.0,
        parts=[
            PartSpec(
                part_id="01_left_mortised_ashlar",
                name="Left Mortised Ashlar Block",
                material="limestone_dressed",
                sdf_fn=sdf_left_mortised,
                bounds=((-82.0, 2.0), (-48.0, 48.0), (-2.0, 76.0)),
                explode_vec=(-16.0, 0.0, -16.0),
                pitch=0.66,
            ),
            PartSpec(
                part_id="02_right_mortised_ashlar",
                name="Right Mortised Ashlar Block",
                material="limestone_ashlar_alt",
                sdf_fn=sdf_right_mortised,
                bounds=((-2.0, 82.0), (-48.0, 48.0), (-2.0, 76.0)),
                explode_vec=(16.0, 0.0, -16.0),
                pitch=0.66,
            ),
            PartSpec(
                part_id="03_molten_lead_encapsulation",
                name="Poured Molten-Lead Jacket",
                material="molten_lead",
                sdf_fn=sdf_lead_jacket,
                bounds=((-56.0, 56.0), (-18.0, 18.0), (25.0, 75.0)),
                explode_vec=(0.0, 0.0, 14.0),
                pitch=0.46,
            ),
            PartSpec(
                part_id="04_wrought_iron_dog_cramp",
                name="Forged Wrought-Iron Dog-Cramp",
                material="forged_iron",
                sdf_fn=sdf_iron_dog_cramp,
                bounds=((-50.0, 50.0), (-9.0, 9.0), (31.0, 78.0)),
                explode_vec=(0.0, 0.0, 44.0),
                pitch=0.44,
            ),
        ],
    )


# ==============================================================================
# 05. VERTICAL SQUARE BRONZE DOWEL & SECRET ANGLED MOLTEN-LEAD POUR FLUE (COULIS)
# ==============================================================================
def build_05_vertical_dowel_lead_flue() -> AssemblySpec:
    c = CLEARANCE

    def pier_drum_profile(X, Y, Z, z0, z1):
        oct_core = sdf_octagonal_prism_z(X, Y, Z, 0.0, 0.0, 52.0, z0, z1, r=0.9)
        # Four engaged Gothic colonnette shafts on the diagonal faces
        s1 = sdf_cyl_z(X, Y, Z, 36.5, 36.5, 8.5, z0, z1, chamf=0.8)
        s2 = sdf_cyl_z(X, Y, Z, -36.5, 36.5, 8.5, z0, z1, chamf=0.8)
        s3 = sdf_cyl_z(X, Y, Z, 36.5, -36.5, 8.5, z0, z1, chamf=0.8)
        s4 = sdf_cyl_z(X, Y, Z, -36.5, -36.5, 8.5, z0, z1, chamf=0.8)
        return sdf_union(oct_core, s1, s2, s3, s4)

    def phi_bronze_dowel(X, Y, Z, z_bot=24.0):
        return sdf_diamond_prism_z(X, Y, Z, 0.0, 0.0, 7.2, z_bot, 88.0, r=0.7)

    def phi_lead_chamber_and_flue(X, Y, Z, x_cap=60.0):
        chamber = sdf_diamond_prism_z(X, Y, Z, 0.0, 0.0, 13.5, 29.0, 94.0, r=1.4)
        # Authentic chiseled bed-joint molten-lead pour flue (coulis) sloping from +X funnel down to bed chamber!
        runner = sdf_capsule(X, Y, Z, 9.0, 0.0, 63.5, 52.0, 0.0, 73.0, 5.2, 6.4)
        funnel = sdf_capsule(X, Y, Z, 45.0, 0.0, 71.5, 58.0, 0.0, 75.5, 6.2, 10.2)
        raw = sdf_union(chamber, runner, funnel)
        return np.maximum(raw, X - x_cap)

    def sdf_lower_drum(X, Y, Z):
        base = pier_drum_profile(X, Y, Z, 0.0, 60.0)
        d = twin_cut_pos(base, Z - 60.0, c)
        d = twin_cut_neg(d, phi_lead_chamber_and_flue(X, Y, Z, x_cap=60.0), c)
        # Dry centering step at bottom of socket (Z=24..29) receives bronze dowel foot directly
        d = twin_cut_neg(d, phi_bronze_dowel(X, Y, Z, z_bot=24.0), c)
        return d

    def sdf_dowel(X, Y, Z):
        return phi_bronze_dowel(X, Y, Z, z_bot=24.0) + c

    def sdf_lead_flue_casting(X, Y, Z):
        # Trimmed cleanly at the +X octagonal face (X = 52.0 - c) and open through bottom for dowel
        outer = phi_lead_chamber_and_flue(X, Y, Z, x_cap=52.0) + c
        return twin_cut_neg(outer, phi_bronze_dowel(X, Y, Z, z_bot=18.0), c)

    def sdf_upper_drum(X, Y, Z):
        base = pier_drum_profile(X, Y, Z, 60.0, 124.0)
        d = twin_cut_neg(base, Z - 60.0, c)
        d = twin_cut_neg(d, phi_lead_chamber_and_flue(X, Y, Z, x_cap=60.0), c)
        d = twin_cut_neg(d, phi_bronze_dowel(X, Y, Z, z_bot=24.0), c)
        return d

    return AssemblySpec(
        assembly_id="05_vertical_dowel_lead_flue",
        number=5,
        title="Vertical Square Bronze Dowel & Secret Angled Molten-Lead Pour Flue ('Coulis')",
        short_title="Bronze Dowel & Lead Flue",
        category="Concealed Pinning & Grouting",
        historical_note=(
            "A diamond-oriented vertical bronze dowel is dry-stepped into the lower pier drum; after lowering "
            "the upper drum, molten lead is poured down an angled side flue ('coulis') to flood the hidden socket."
        ),
        camera_azim_deg=-34.0,
        camera_elev_deg=25.0,
        parts=[
            PartSpec(
                part_id="01_lower_pier_drum",
                name="Lower Clustered Pier Drum",
                material="limestone_dressed",
                sdf_fn=sdf_lower_drum,
                bounds=((-55.0, 55.0), (-55.0, 55.0), (-2.0, 62.0)),
                explode_vec=(0.0, 0.0, -32.0),
                pitch=0.64,
            ),
            PartSpec(
                part_id="02_square_bronze_dowel",
                name="Diamond-Section Bronze Dowel",
                material="cast_bronze",
                sdf_fn=sdf_dowel,
                bounds=((-13.0, 13.0), (-13.0, 13.0), (22.0, 90.0)),
                explode_vec=(0.0, 0.0, 38.0),
                pitch=0.42,
            ),
            PartSpec(
                part_id="03_upper_pier_drum",
                name="Upper Flue-Channeled Pier Drum",
                material="limestone_ashlar_alt",
                sdf_fn=sdf_upper_drum,
                bounds=((-55.0, 55.0), (-55.0, 55.0), (58.0, 126.0)),
                explode_vec=(0.0, 0.0, 68.0),
                pitch=0.64,
            ),
            PartSpec(
                part_id="04_molten_lead_flue_casting",
                name="Cast-in-Place Molten Lead Coulis",
                material="molten_lead",
                sdf_fn=sdf_lead_flue_casting,
                bounds=((-22.0, 54.0), (-22.0, 22.0), (27.0, 96.0)),
                explode_vec=(0.0, 0.0, 0.0),
                pitch=0.46,
            ),
        ],
    )


# ==============================================================================
# 06. WEATHERED SADDLE-JOINT PARAPET COPING WITH UNDERCUT DRIP THROATS (LARMIERS)
# ==============================================================================
def build_06_saddle_coping_drip_throat() -> AssemblySpec:
    c = CLEARANCE

    def j_wall_bed(X, Y, Z):
        # Wall top at Z=50 with raised central locating tongue (|Y|<=15 rising via 45-deg bevels to Z=58)
        d_tongue = np.abs(Y) - 15.0
        z_surf = 50.0 + np.clip(-d_tongue, 0.0, 8.0)
        return (Z - z_surf) * 0.70710678

    def larmier_throats(X, Y, Z):
        # Twin semicircular soffit drip throats on overhanging undersides (Y = +/- 42)
        t_front = sdf_cyl_x(X, Y, Z, -42.0, 50.0, 4.8, -90.0, 90.0)
        t_back = sdf_cyl_x(X, Y, Z, 42.0, 50.0, 4.8, -90.0, 90.0)
        return np.minimum(t_front, t_back)

    def j_saddle_joint(X, Y, Z):
        # Interface between Left Rebated Coping (J <= 0) and Right Overlapping Saddle Coping (J >= 0):
        # Below Z=68, vertical joint is at X = +5.0; above Z=68, steps back at 45 deg to X = -11.0
        # so Right Coping overlaps Left Coping's standing weather-lip by 16 mm!
        x_step = 5.0 - np.clip(Z - 66.0, 0.0, 16.0)
        return (X - x_step) * 0.70710678

    def sdf_parapet_wall(X, Y, Z):
        base = sdf_box(X, Y, Z, -80.0, 80.0, -32.0, 32.0, 0.0, 60.0, r=0.9)
        d = twin_cut_pos(base, j_wall_bed(X, Y, Z), c)
        # Coursed ashlar joint lines on front/rear parapet faces
        g1 = sdf_box(X, Y, Z, -28.9, -27.1, -33.5, -30.8, -2.0, 26.0, r=0.2)
        g2 = sdf_box(X, Y, Z, 27.1, 28.9, -33.5, -30.8, 25.0, 52.0, r=0.2)
        g3 = sdf_box(X, Y, Z, -82.0, 82.0, -33.5, -30.8, 24.2, 25.8, r=0.2)
        return sdf_diff(d, g1, g2, g3)

    def sdf_left_coping(X, Y, Z):
        gable = sdf_gable_coping_x(X, Y, Z, -84.0, 6.0, 52.0, 50.0, 71.0, 90.0, r=0.8)
        d = twin_cut_neg(gable, j_wall_bed(X, Y, Z), c)
        d = twin_cut_pos(d, j_saddle_joint(X, Y, Z), c)
        d = sdf_diff(d, larmier_throats(X, Y, Z))
        return d

    def sdf_right_saddle_coping(X, Y, Z):
        gable_main = sdf_gable_coping_x(X, Y, Z, -12.0, 84.0, 52.0, 50.0, 71.0, 90.0, r=0.8)
        # Raised integral saddle-hood ('dos d'ane') spanning the joint [-12, +12]
        saddle_hood = sdf_gable_coping_x(X, Y, Z, -12.0, 12.0, 53.5, 50.0, 75.5, 96.0, r=0.9)
        outer = np.minimum(gable_main, saddle_hood)
        d = twin_cut_neg(outer, j_wall_bed(X, Y, Z), c)
        d = twin_cut_neg(d, j_saddle_joint(X, Y, Z), c)
        d = sdf_diff(d, larmier_throats(X, Y, Z))
        return d

    return AssemblySpec(
        assembly_id="06_saddle_coping_drip_throat",
        number=6,
        title="Weathered Saddle-Joint Parapet Coping with Undercut Soffit Drip Throats ('Larmiers')",
        short_title="Saddle Coping & Larmiers",
        category="Weathering & Hydraulic Shedding",
        historical_note=(
            "An integral raised Gothic saddle-hood overlaps a standing rebated weather-lip across the exposed "
            "coping joint, while twin undercut soffit drip throats ('larmiers') shed rainwater clear of the wall."
        ),
        camera_azim_deg=-38.0,
        camera_elev_deg=24.0,
        parts=[
            PartSpec(
                part_id="01_parapet_ashlar_wall",
                name="Tongued Parapet Ashlar Wall",
                material="limestone_dressed",
                sdf_fn=sdf_parapet_wall,
                bounds=((-82.0, 82.0), (-34.0, 34.0), (-2.0, 60.0)),
                explode_vec=(0.0, 0.0, -24.0),
                pitch=0.68,
            ),
            PartSpec(
                part_id="02_left_rebated_coping",
                name="Left Standing-Lip Coping Stone",
                material="limestone_ashlar_alt",
                sdf_fn=sdf_left_coping,
                bounds=((-86.0, 8.0), (-54.0, 54.0), (48.0, 92.0)),
                explode_vec=(-16.0, 0.0, 10.0),
                pitch=0.64,
            ),
            PartSpec(
                part_id="03_right_saddle_coping",
                name="Right Saddle-Hood Coping Stone",
                material="limestone_dressed",
                sdf_fn=sdf_right_saddle_coping,
                bounds=((-14.0, 86.0), (-55.5, 55.5), (48.0, 98.0)),
                explode_vec=(16.0, 0.0, 26.0),
                pitch=0.64,
            ),
        ],
    )
