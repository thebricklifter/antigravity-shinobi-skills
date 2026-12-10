#!/usr/bin/env python3
"""
Validates Phase-2 exploded trajectories via `kinematic-manifest-check` and renders the
6-Panel IKEA / LEGO Cel-Inked Phase-2 Exploded Process Blueprint (`v3_phase2_exploded_process_guide.png`),
plus a compact WebP inline diagram wrapper (`scratch/_v3_phase2_exploded_diagram_stage.html`).
"""

import base64
import io
import json
import math
import os
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
BRAIN = REPO_ROOT / "docs" if (REPO_ROOT / "docs").is_dir() else REPO_ROOT
SCRATCH = HERE
for _cand in (
    HERE,
    REPO_ROOT / "sconce_v10_opt2a",
    REPO_ROOT / "sconce_v3_slim_opt2a",
    REPO_ROOT / "skill" / "two-fluid-mold-foundry" / "resources",
    REPO_ROOT.parent.parent / ".agents" / "skills" / "two-fluid-mold-foundry" / "resources",
    Path.home() / ".gemini" / "config" / "skills" / "two-fluid-mold-foundry" / "resources",
):
    if _cand.is_dir() and str(_cand) not in sys.path:
        sys.path.insert(0, str(_cand))


from cad_engine import sdf_box, sdf_cyl_x, sdf_cyl_y, sdf_cyl_z, sdf_union
from build_opt2a_v3_slim import make_opt2a_v3_sdf_factories
from build_opt2a_v3_batch2_s_rank import make_batch2_sdf_factories
from build_v10_opt2a_s_rank import make_rot, sdf_cone_pin_y
from render_v10_opt2a_analytical_plates import make_transformed_sdf
from render_v3_first3_fit_guide import make_upright_solid, project_ortho
from build_ikea_manual_opt2a import (
    ACCENT_BLUE,
    ACCENT_GREEN,
    ACCENT_RED,
    BG_CARD,
    BG_PAGE,
    INK,
    PART_COLORS,
    draw_part_tag,
    draw_thick_arrow,
    font,
    render_cel_inked_3d,
)

WEBGL_CLI = next((p for p in [REPO_ROOT / "skill/webgl-cad-turntable-studio/scripts/cad_studio_cli.py", REPO_ROOT.parent.parent / ".agents/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py", Path.home() / ".gemini/config/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py"] if p.is_file()), Path("cad_studio_cli.py"))


def make_tilted_upright_solid(sdf_fn, tight_bounds, color, tilt_deg=20.0, tx=0.0, ty=0.0, tz=0.0, dz_lift=36.2, emissive=0.0):
    """Applies Upright Transform followed by +20 deg X-axis tilt (lifting +Y Hopper end uphill!)."""
    R_up = make_rot(rx_deg=-90.0)
    R_tilt = make_rot(rx_deg=tilt_deg)
    R_tot = R_tilt @ R_up
    t_up = np.array([tx, ty - 84.0, tz + 97.2], dtype=np.float32)
    t_tot = (R_tilt @ t_up) + np.array([0.0, 0.0, dz_lift], dtype=np.float32)
    fn_w, bmin, bmax = make_transformed_sdf(sdf_fn, tight_bounds, R_world_from_local=R_tot, t_world=t_tot)
    return {"sdf": fn_w, "bmin": bmin, "bmax": bmax, "color": color, "alpha": 1.0, "emissive": emissive}


def make_wall_solid(sdf_fn, tight_bounds, color, tx=0.0, ty=0.0, tz=0.0, emissive=0.0):
    """Keeps CAD wall orientation (Z_cad vertical, Y_cad=0 back against wall, Y_cad=+78 front arches)."""
    R_id = np.eye(3, dtype=np.float32)
    t_vec = np.array([tx, ty, tz], dtype=np.float32)
    fn_w, bmin, bmax = make_transformed_sdf(sdf_fn, tight_bounds, R_world_from_local=R_id, t_world=t_vec)
    return {"sdf": fn_w, "bmin": bmin, "bmax": bmax, "color": color, "alpha": 1.0, "emissive": emissive}


def main():
    # 1. Validate Phase-2 Exploded Flows via `kinematic-manifest-check`
    kin_manifest = {
        "project": "Option_2A_V3_Phase2_Exploded_Process_View",
        "flows": [
            {
                "id": "Stage1_2_Mold2_Core_Boot_Exploded",
                "parts": [
                    {"name": "02_Batch2_Core_Boot_Baseplate", "is_anchor": True, "escape_vec": [0, 0, 0]},
                    {"name": "03_Batch2_Core_Boot_Left_Wing", "escape_vec": [-48, 0, 26]},
                    {"name": "04_Batch2_Core_Boot_Right_Wing", "escape_vec": [48, 0, 26]},
                    {"name": "M6x30_Base_Bolts_x4", "escape_vec": [0, 0, -38]},
                    {"name": "M6x35_Seam_Bolts_x4", "escape_vec": [-36, 0, 26]},
                    {"name": "01_Batch2_Inner_Core_Bridge", "escape_vec": [0, 0, 78], "draft_deg": 2.5},
                    {"name": "M6x25_Saddle_Bolts_x4", "escape_vec": [0, 0, 112]},
                    {"name": "05_Batch2_Silicone_Cascade_Funnel", "escape_vec": [0, 0, 142]},
                    {"name": "Green_Silicone_Core_Boot", "cast_in_place": True},
                ],
            },
            {
                "id": "Stage3_4_Concrete_Nesting_And_Hopper",
                "parts": [
                    {"name": "Printed_02_05_03_04_With_Blue_Liner", "is_anchor": True, "escape_vec": [0, 0, 0]},
                    {"name": "06_Batch2_20deg_Tilt_Wedge", "escape_vec": [195, 0, 0]},
                    {"name": "01_Batch2_Plus_Green_Silicone_Boot", "escape_vec": [0, 0, 78], "draft_deg": 2.5, "is_molded_concrete_cavity": True},
                    {"name": "M6x25_Saddle_Bolts_x4", "escape_vec": [0, 0, 114]},
                    {"name": "07_Batch2_Concrete_Wide_Hopper_Funnel", "escape_vec": [0, 0, 148]},
                    {"name": "Matte_Black_GFRC_Shell", "cast_in_place": True},
                ],
            },
            {
                "id": "Stage5_Demold_And_Ejector_Press",
                "parts": [
                    {"name": "Printed_06_Dual_Pin_Ejector_Press", "is_anchor": True, "escape_vec": [0, 0, 0]},
                    {"name": "Printed_02_Baseplate", "escape_vec": [0, 0, -19.5]},
                    {"name": "Printed_03_Left_Wing", "escape_vec": [-58, 0, 0]},
                    {"name": "Printed_04_Right_Wing", "escape_vec": [58, 0, 0]},
                    {"name": "Matte_Black_GFRC_Shell", "escape_vec": [0, 0, 44], "draft_deg": 1.0, "is_molded_concrete_cavity": True},
                    {"name": "01_Batch2_Plus_Green_Boot", "escape_vec": [0, 0, 96], "draft_deg": 2.5, "is_molded_concrete_cavity": True},
                ],
            },
            {
                "id": "Stage6_Final_Wall_Sconce_Exploded",
                "parts": [
                    {"name": "Matte_Black_GFRC_Shell", "is_anchor": True, "escape_vec": [0, 0, 0]},
                    {"name": "Stained_Glass_Panel", "escape_vec": [0, -34, 0]},
                    {"name": "09_Batch2_Glass_Keeper_Cap", "escape_vec": [0, -56, 4]},
                    {"name": "08_Batch2_White_Reflector_Cartridge", "escape_vec": [0, -102, 0]},
                    {"name": "Captive_M6_Hex_Nut", "escape_vec": [0, -102, 22]},
                    {"name": "M6x16_Bottom_Lock_Bolt", "escape_vec": [0, 0, -36]},
                    {"name": "10_Batch2_Wall_French_Cleat", "escape_vec": [0, -158, 0]},
                ],
            },
        ],
    }
    kin_p = SCRATCH / "phase2_exploded_kinematic_manifest.json"
    kin_p.write_text(json.dumps(kin_manifest, indent=2), encoding="utf-8")
    subprocess.run(
        ["python3", str(WEBGL_CLI), "kinematic-manifest-check", "--manifest-json", str(kin_p), "--output", str(SCRATCH / "phase2_exploded_kinematic_audit.json")],
        check=True,
    )

    # 2. Build Exact SDF Callables for All 6 Panels
    v3_fns, v3_tb = make_opt2a_v3_sdf_factories()
    b2_fns, b2_tb = make_batch2_sdf_factories()

    hw, depth, height = 93.0, 78.0, 168.0
    bolt_x, cone_x, jb_x = hw + 7.6, hw, hw - 26.0

    boot_cones = lambda X, Y, Z: sdf_union(
        sdf_cone_pin_y(X, Y, Z, -cone_x, -4.0, 57.6, 61.2, 2.4, 4.3),
        sdf_cone_pin_y(X, Y, Z, -cone_x, height + 4.0, 57.6, 61.2, 2.4, 4.3),
        sdf_cone_pin_y(X, Y, Z, +cone_x, -4.0, 57.6, 61.2, 2.4, 4.3),
        sdf_cone_pin_y(X, Y, Z, +cone_x, height + 4.0, 57.6, 61.2, 2.4, 4.3),
    )
    m2_bolts_base = lambda X, Y, Z: sdf_union(
        sdf_cyl_y(X, Y, Z, -jb_x, -4.2, 3.2, 46.0, 74.0),
        sdf_cyl_y(X, Y, Z, -jb_x, height + 4.2, 3.2, 46.0, 74.0),
        sdf_cyl_y(X, Y, Z, +jb_x, -4.2, 3.2, 46.0, 74.0),
        sdf_cyl_y(X, Y, Z, +jb_x, height + 4.2, 3.2, 46.0, 74.0),
    )
    m2_bolts_seam = lambda X, Y, Z: sdf_union(
        sdf_cyl_x(X, Y, Z, 12.0, -4.2, 3.2, -16.0, +16.0),
        sdf_cyl_x(X, Y, Z, 38.0, -4.2, 3.2, -16.0, +16.0),
        sdf_cyl_x(X, Y, Z, 12.0, height + 4.2, 3.2, -16.0, +16.0),
        sdf_cyl_x(X, Y, Z, 38.0, height + 4.2, 3.2, -16.0, +16.0),
    )
    m2_nuts_sad_l = lambda X, Y, Z: sdf_union(
        sdf_box(X, Y, Z, -bolt_x - 5.2, -bolt_x + 5.2, -13.4, -8.2, 48.0, 58.0, r=0.8),
        sdf_box(X, Y, Z, -bolt_x - 5.2, -bolt_x + 5.2, -13.4, -8.2, 110.0, 120.0, r=0.8),
    )
    m2_nuts_end = lambda X, Y, Z: sdf_union(
        sdf_box(X, Y, Z, -jb_x - 5.0, -jb_x + 5.0, 48.0, 53.2, -9.5, 1.0, r=0.8),
        sdf_box(X, Y, Z, +jb_x - 5.0, +jb_x + 5.0, 48.0, 53.2, -9.5, 1.0, r=0.8),
        sdf_box(X, Y, Z, -18.0, -12.8, 7.0, 17.0, -9.5, 1.0, r=0.8),
        sdf_box(X, Y, Z, -18.0, -12.8, 33.0, 43.0, -9.5, 1.0, r=0.8),
    )
    saddle_bolts4 = lambda X, Y, Z: sdf_union(
        sdf_cyl_y(X, Y, Z, -bolt_x, 53.0, 3.2, -36.0, -8.0),
        sdf_cyl_y(X, Y, Z, -bolt_x, 115.0, 3.2, -36.0, -8.0),
        sdf_cyl_y(X, Y, Z, +bolt_x, 53.0, 3.2, -36.0, -8.0),
        sdf_cyl_y(X, Y, Z, +bolt_x, 115.0, 3.2, -36.0, -8.0),
    )
    green_ribbon = lambda X, Y, Z: sdf_box(X, Y, Z, -16.0, +16.0, -76.0, -40.0, 156.0, 162.0, r=1.5)
    conc_ribbon = lambda X, Y, Z: sdf_box(X, Y, Z, -22.0, +22.0, -82.0, -42.0, 162.0, 170.0, r=2.0)

    wedge_world = lambda X, Y, Z: np.minimum(
        np.maximum(
            sdf_box(X, Y, Z, -104.0, 104.0, -30.0, 94.0, 0.0, 74.0, r=2.0),
            Z - (0.8 + (Y + 103.0) * math.tan(math.radians(20.0))),
        ),
        np.maximum(
            sdf_box(X, Y, Z, -104.0, 104.0, -42.0, -26.0, 0.0, 14.0, r=1.8),
            Z - (9.8 + (Y + 103.0) * math.tan(math.radians(20.0))),
        ),
    )

    stained_glass = lambda X, Y, Z: sdf_box(X, Y, Z, -(hw - 15.5), hw - 15.5, 1.2, 4.2, 17.5, 126.0, r=1.0)
    cart_nut = lambda X, Y, Z: sdf_box(X, Y, Z, -53.2, -42.8, 22.0, 32.0, 20.0, 25.6, r=1.0)
    cart_bolt = lambda X, Y, Z: sdf_union(
        sdf_cyl_z(X, Y, Z, -48.0, 27.0, 3.2, -2.0, 24.0),
        sdf_cyl_z(X, Y, Z, -48.0, 27.0, 5.8, -7.0, -1.5),
    )

    cscale = 255.0 if max(PART_COLORS["02"]) > 1.5 else 1.0
    C_CREAM = tuple(v * cscale for v in (0.92, 0.89, 0.81))
    C_TEAL = tuple(v * cscale for v in (0.16, 0.74, 0.68))
    C_PRESS = tuple(v * cscale for v in (0.20, 0.78, 0.40))
    C_GREEN_BOOT = tuple(v * cscale for v in (0.14, 0.80, 0.50))
    C_BLUE_LINER = tuple(v * cscale for v in (0.14, 0.58, 0.96))
    C_VIOLET = tuple(v * cscale for v in (0.64, 0.44, 0.96))
    C_ORANGE = tuple(v * cscale for v in (0.96, 0.56, 0.12))
    C_CONC = tuple(v * cscale for v in (0.24, 0.27, 0.33))
    C_WHITE = tuple(v * cscale for v in (0.95, 0.96, 0.98))
    C_GLASS = tuple(v * cscale for v in (0.96, 0.68, 0.18))
    C_CAP = tuple(v * cscale for v in (0.32, 0.36, 0.43))
    C_BOLT = tuple(v * cscale for v in (0.18, 0.78, 0.98))

    tb_bcones = ((-102.0, 102.0), (55.0, 63.0), (-12.0, 180.0))
    tb_m2b = ((-76.0, 76.0), (44.0, 76.0), (-12.0, 180.0))
    tb_m2s = ((-18.0, 18.0), (4.0, 44.0), (-12.0, 180.0))
    tb_sb4 = ((-106.0, 106.0), (-38.0, -6.0), (46.0, 122.0))
    tb_grib = ((-18.0, 18.0), (-78.0, -38.0), (154.0, 164.0))
    tb_crib = ((-24.0, 24.0), (-84.0, -40.0), (160.0, 172.0))
    tb_sil = ((-105.0, 105.0), (-18.0, 90.0), (-8.0, 176.0))
    tb_conc = ((-96.0, 96.0), (-3.0, 81.0), (-3.0, 171.0))
    tb_score = ((-86.0, 86.0), (-20.0, 62.0), (12.0, 160.0))

    pw, ph = 636, 566
    vw, vh = pw - 16, ph - 62  # 620 x 504

    # === PANEL 1: MOLD #2 EXPLODED (`01–05_Batch2` + `12× M6`) ===
    eye1, tgt1, hh1 = (-265.0, -365.0, 260.0), (0.0, +4.0, 92.0), 224.0
    lift2 = -27.4
    objs1 = [
        make_upright_solid(b2_fns["boot_base_b2"], b2_tb["boot_base_b2"], PART_COLORS["02"], tz=lift2, emissive=0.08),
        make_upright_solid(boot_cones, tb_bcones, PART_COLORS["cone"], tz=lift2, emissive=0.28),
        make_upright_solid(m2_bolts_base, tb_m2b, C_BOLT, tz=lift2 - 34.0, emissive=0.20),
        make_upright_solid(b2_fns["boot_wing_left_b2"], b2_tb["boot_wing_left_b2"], PART_COLORS["03"], tx=-36.0, tz=lift2 + 24.0),
        make_upright_solid(b2_fns["boot_wing_right_b2"], b2_tb["boot_wing_right_b2"], PART_COLORS["04"], tx=+36.0, tz=lift2 + 24.0),
        make_upright_solid(m2_nuts_sad_l, ((-108, -92), (-15, -7), (46, 122)), PART_COLORS["cone"], tx=-62.0, tz=lift2 + 24.0, emissive=0.28),
        make_upright_solid(m2_nuts_end, ((-75, 75), (5, 55), (-12, 3)), PART_COLORS["cone"], tx=-20.0, ty=-26.0, tz=lift2 + 24.0, emissive=0.28),
        make_upright_solid(m2_bolts_seam, tb_m2s, C_BOLT, tx=+62.0, tz=lift2 + 24.0, emissive=0.20),
        make_upright_solid(b2_fns["k_rigid_b2"], b2_tb["k_rigid_b2"], C_CREAM, tz=lift2 + 78.0),
        make_upright_solid(saddle_bolts4, tb_sb4, C_BOLT, tz=lift2 + 104.0, emissive=0.20),
        make_upright_solid(b2_fns["mold2_silicone_funnel_b2"], b2_tb["mold2_silicone_funnel_b2"], C_VIOLET, tz=lift2 + 124.0),
    ]
    im1 = render_cel_inked_3d(vw, vh, objs1, eye=eye1, target=tgt1, ortho_half_h=hh1, bg_rgb=BG_CARD)

    # === PANEL 2: POUR ~550g GREEN SILICONE BOOT (`05_Batch2` Cascade Funnel) ===
    eye2, tgt2, hh2 = (-245.0, +335.0, 230.0), (0.0, +10.0, 68.0), 174.0
    objs2 = [
        make_upright_solid(b2_fns["boot_base_b2"], b2_tb["boot_base_b2"], PART_COLORS["02"], tz=lift2),
        make_upright_solid(b2_fns["boot_wing_left_b2"], b2_tb["boot_wing_left_b2"], PART_COLORS["03"], tz=lift2),
        make_upright_solid(b2_fns["boot_wing_right_b2"], b2_tb["boot_wing_right_b2"], PART_COLORS["04"], tz=lift2),
        make_upright_solid(b2_fns["k_rigid_b2"], b2_tb["k_rigid_b2"], C_CREAM, tz=lift2),
        make_upright_solid(saddle_bolts4, tb_sb4, C_BOLT, tz=lift2 + 10.0, emissive=0.20),
        make_upright_solid(b2_fns["mold2_silicone_funnel_b2"], b2_tb["mold2_silicone_funnel_b2"], C_VIOLET, tz=lift2),
        make_upright_solid(green_ribbon, tb_grib, C_GREEN_BOOT, tz=lift2, emissive=0.20),
    ]
    im2 = render_cel_inked_3d(vw, vh, objs2, eye=eye2, target=tgt2, ortho_half_h=hh2, bg_rgb=BG_CARD)

    # === PANEL 3: EXPLODED NEST INTO ALREADY-PRINTED `02–05` + BLUE LINER ===
    eye3, tgt3, hh3 = (-265.0, -365.0, 260.0), (0.0, +6.0, 118.0), 238.0
    objs3 = [
        make_upright_solid(v3_fns["jacket_base"], v3_tb["jacket_base"], PART_COLORS["02"]),
        make_upright_solid(v3_fns["ejector_plugs"], v3_tb["ejector_plugs"], C_TEAL),
        make_upright_solid(v3_fns["jacket_left"], v3_tb["jacket_left"], PART_COLORS["03"]),
        make_upright_solid(v3_fns["jacket_right"], v3_tb["jacket_right"], PART_COLORS["04"]),
        make_upright_solid(b2_fns["v3_s_outer"], tb_sil, C_BLUE_LINER),
        make_upright_solid(b2_fns["s_core_b2"], tb_score, C_GREEN_BOOT, tz=76.0),
        make_upright_solid(b2_fns["k_rigid_b2"], b2_tb["k_rigid_b2"], C_CREAM, tz=76.0),
        make_upright_solid(saddle_bolts4, tb_sb4, C_BOLT, tz=106.0, emissive=0.20),
        make_upright_solid(b2_fns["concrete_wide_hopper_b2"], b2_tb["concrete_wide_hopper_b2"], C_ORANGE, tz=132.0),
    ]
    im3 = render_cel_inked_3d(vw, vh, objs3, eye=eye3, target=tgt3, ortho_half_h=hh3, bg_rgb=BG_CARD)

    # === PANEL 4: `20°` TILT ON `06_Batch2` WEDGE + POUR ~2.3kg CHUNKY GFRC ===
    eye4, tgt4, hh4 = (-275.0, +315.0, 248.0), (0.0, +8.0, 110.0), 198.0
    objs4 = [
        {"sdf": wedge_world, "bmin": np.array([-106.0, -44.0, -1.0], dtype=np.float32), "bmax": np.array([106.0, 96.0, 76.0], dtype=np.float32), "color": C_PRESS, "alpha": 1.0, "emissive": 0.0},
        make_tilted_upright_solid(v3_fns["jacket_base"], v3_tb["jacket_base"], PART_COLORS["02"]),
        make_tilted_upright_solid(v3_fns["jacket_left"], v3_tb["jacket_left"], PART_COLORS["03"]),
        make_tilted_upright_solid(v3_fns["jacket_right"], v3_tb["jacket_right"], PART_COLORS["04"]),
        make_tilted_upright_solid(b2_fns["v3_s_outer"], tb_sil, C_BLUE_LINER),
        make_tilted_upright_solid(b2_fns["s_core_b2"], tb_score, C_GREEN_BOOT),
        make_tilted_upright_solid(b2_fns["k_rigid_b2"], b2_tb["k_rigid_b2"], C_CREAM),
        make_tilted_upright_solid(b2_fns["concrete_wide_hopper_b2"], b2_tb["concrete_wide_hopper_b2"], C_ORANGE),
        make_tilted_upright_solid(conc_ribbon, tb_crib, C_CONC, emissive=0.15),
    ]
    im4 = render_cel_inked_3d(vw, vh, objs4, eye=eye4, target=tgt4, ortho_half_h=hh4, bg_rgb=BG_CARD)

    # === PANEL 5: EXPLODED DEMOLD (PULL `01+GREEN BOOT` UP + PEEL WINGS + `06` PRESS) ===
    eye5, tgt5, hh5 = (-270.0, -380.0, 230.0), (0.0, 0.0, 122.0), 224.0
    objs5 = [
        make_upright_solid(v3_fns["ejector_press_tool"], v3_tb["ejector_press_tool"], C_PRESS, tz=28.15),
        make_upright_solid(v3_fns["jacket_base"], v3_tb["jacket_base"], PART_COLORS["02"], tz=36.0),
        make_upright_solid(v3_fns["jacket_left"], v3_tb["jacket_left"], PART_COLORS["03"], tx=-44.0, tz=36.0),
        make_upright_solid(v3_fns["jacket_right"], v3_tb["jacket_right"], PART_COLORS["04"], tx=+44.0, tz=36.0),
        make_upright_solid(v3_fns["ejector_plugs"], v3_tb["ejector_plugs"], C_TEAL, tz=64.0),
        make_upright_solid(b2_fns["v3_s_outer"], tb_sil, C_BLUE_LINER, tz=68.0),
        make_upright_solid(b2_fns["concrete_shell"], tb_conc, C_CONC, tz=108.0),
        make_upright_solid(b2_fns["s_core_b2"], tb_score, C_GREEN_BOOT, tz=182.0),
        make_upright_solid(b2_fns["k_rigid_b2"], b2_tb["k_rigid_b2"], C_CREAM, tz=182.0),
    ]
    im5 = render_cel_inked_3d(vw, vh, objs5, eye=eye5, target=tgt5, ortho_half_h=hh5, bg_rgb=BG_CARD)

    # === PANEL 6: EXPLODED FINAL WALL SCONCE (`08–10_Batch2` PETG + STAINED GLASS + `1× M6`) ===
    eye6, tgt6, hh6 = (-285.0, -335.0, 215.0), (0.0, -36.0, 92.0), 174.0
    objs6 = [
        make_wall_solid(b2_fns["concrete_shell"], tb_conc, C_CONC, ty=+38.0, tz=16.0),
        make_wall_solid(stained_glass, ((-80, 80), (0, 6), (15, 128)), C_GLASS, ty=-4.0, tz=16.0, emissive=0.18),
        make_wall_solid(b2_fns["keeper_cap_b2"], b2_tb["keeper_cap_b2"], C_CAP, ty=-26.0, tz=24.0),
        make_wall_solid(b2_fns["cartridge_b2"], b2_tb["cartridge_b2"], C_WHITE, ty=-82.0, tz=16.0),
        make_wall_solid(cart_nut, ((-56, -40), (20, 34), (18, 28)), PART_COLORS["cone"], ty=-82.0, tz=46.0, emissive=0.28),
        make_wall_solid(cart_bolt, ((-56, -40), (19, 35), (-8, 26)), C_BOLT, ty=+38.0, tz=-22.0, emissive=0.24),
        make_wall_solid(b2_fns["french_cleat_b2"], b2_tb["french_cleat_b2"], C_TEAL, ty=-142.0, tz=16.0),
    ]
    im6 = render_cel_inked_3d(vw, vh, objs6, eye=eye6, target=tgt6, ortho_half_h=hh6, bg_rgb=BG_CARD)

    # 3. Compose 3x2 Sheet (`1968 x 1228`)
    W, H = 1968, 1228
    img = Image.new("RGB", (W, H), BG_PAGE)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, W, 58], fill=INK)
    draw.text((24, 14), "PHASE 2 EXPLODED PROCESS VIEW · BATCH 2 (01–10) + PRINTED MOLD #1 (02–06)", fill=(255, 255, 255), font=font(23, bold=True))
    draw.text((W - 680, 18), "Mold #2 Green Boot -> 20° Concrete Hopper -> Demold -> Final Sconce", fill=(253, 224, 71), font=font(17, bold=True))

    titles = [
        ("1", "MOLD #2 EXPLODED (01–05_BATCH2)"),
        ("2", "POUR ~550g GREEN SILICONE BOOT"),
        ("3", "EXPLODED NEST INTO PRINTED 02–05"),
        ("4", "20° TILT ON 06 + POUR ~2.3kg GFRC"),
        ("5", "EXPLODED DEMOLD (BOOT + 06 PRESS)"),
        ("6", "EXPLODED FINAL SCONCE (08–10 PETG)"),
    ]
    panel_origins = []
    for i, ((num, ttl), r_im) in enumerate(zip(titles, [im1, im2, im3, im4, im5, im6])):
        col, row = i % 3, i // 3
        px = 16 + col * (pw + 14)
        py = 70 + row * (ph + 14)
        draw.rounded_rectangle([px, py, px + pw, py + ph], radius=16, fill=BG_CARD, outline=INK, width=3)
        draw.rounded_rectangle([px, py, px + pw, py + 50], radius=16, fill=(241, 245, 249), outline=INK, width=3)
        draw.rectangle([px + 3, py + 34, px + pw - 3, py + 50], fill=(241, 245, 249))
        draw.line([(px, py + 50), (px + pw, py + 50)], fill=INK, width=2)
        draw.ellipse([px + 12, py + 8, px + 44, py + 40], fill=INK)
        draw.text((px + 22, py + 11), num, fill=(255, 255, 255), font=font(19, bold=True))
        draw.text((px + 54, py + 13), ttl, fill=INK, font=font(17, bold=True))
        img.paste(r_im, (px + 8, py + 54))
        panel_origins.append((px + 8, py + 54))

    def wp(idx, pt, eye, tgt, hh):
        ox, oy = panel_origins[idx]
        u, v = project_ortho(pt, vw, vh, eye, tgt, hh)
        return (ox + u, oy + v)

    # --- Panel 1 Callouts & Explosion Arrows ---
    ox, oy = panel_origins[0]
    draw_thick_arrow(draw, wp(0, (0, +72, 214), eye1, tgt1, hh1), wp(0, (0, +72, 180), eye1, tgt1, hh1), color=ACCENT_RED, width=5, head_len=14)
    draw_thick_arrow(draw, wp(0, (0, 0, 140), eye1, tgt1, hh1), wp(0, (0, 0, 102), eye1, tgt1, hh1), color=ACCENT_RED, width=5, head_len=14)
    draw_part_tag(draw, (ox + 150, oy + 36), "05 Cascade Funnel (1-Pc)", wp(0, (-22, +72, 232), eye1, tgt1, hh1), bg_rgb=(109, 40, 217))
    draw_part_tag(draw, (ox + 475, oy + 46), "01 Core (+4 Air Bleeds)", wp(0, (+45, -10, 174), eye1, tgt1, hh1), bg_rgb=INK)
    draw_part_tag(draw, (ox + 138, oy + 208), "03+04 Captive-M6 Wings", wp(0, (-134, -35, 68), eye1, tgt1, hh1), bg_rgb=INK)
    draw_part_tag(draw, (ox + 482, oy + 432), "02 Mouse-Ear Baseplate", wp(0, (+72, -80, 6), eye1, tgt1, hh1), bg_rgb=(154, 52, 18))
    draw_part_tag(draw, (ox + 165, oy + 470), "12× M6 Bolts (Base/Seam/Top)", wp(0, (-69, -90, -24), eye1, tgt1, hh1), bg_rgb=ACCENT_BLUE)

    # --- Panel 2 Callouts ---
    ox, oy = panel_origins[1]
    draw_part_tag(draw, (ox + 155, oy + 38), "4× Ø6.5mm Saddle Bleeds", wp(1, (-77.5, -22, 100), eye2, tgt2, hh2), bg_rgb=ACCENT_BLUE)
    draw_part_tag(draw, (ox + 475, oy + 38), "Opposite Open Riser Slot", wp(1, (0, -72, 88), eye2, tgt2, hh2), bg_rgb=INK)
    draw_part_tag(draw, (ox + 172, oy + 432), "05 Funnel (18.45mm Throat!)", wp(1, (-32, +74, 115), eye2, tgt2, hh2), bg_rgb=(109, 40, 217))
    draw_part_tag(draw, (ox + 468, oy + 470), "Pour ~550g Green Silicone", wp(1, (0, +66, 136), eye2, tgt2, hh2), bg_rgb=ACCENT_GREEN)

    # --- Panel 3 Callouts & Explosion Arrows ---
    ox, oy = panel_origins[2]
    draw_thick_arrow(draw, wp(2, (0, +76, 252), eye3, tgt3, hh3), wp(2, (0, +76, 216), eye3, tgt3, hh3), color=ACCENT_RED, width=5, head_len=14)
    draw_thick_arrow(draw, wp(2, (0, 0, 158), eye3, tgt3, hh3), wp(2, (0, 0, 118), eye3, tgt3, hh3), color=ACCENT_RED, width=5, head_len=14)
    draw_part_tag(draw, (ox + 168, oy + 36), "07 Wide Concrete Hopper", wp(2, (-28, +76, 270), eye3, tgt3, hh3), bg_rgb=(194, 65, 12))
    draw_part_tag(draw, (ox + 475, oy + 92), "01 + Cured Green Boot", wp(2, (+48, -22, 190), eye3, tgt3, hh3), bg_rgb=ACCENT_GREEN)
    draw_part_tag(draw, (ox + 172, oy + 434), "Printed 02–05 + Blue Liner", wp(2, (-88, -60, 68), eye3, tgt3, hh3), bg_rgb=ACCENT_BLUE)
    draw_part_tag(draw, (ox + 475, oy + 470), "Bolts Onto Printed Saddle!", wp(2, (+100, -16, 112), eye3, tgt3, hh3), bg_rgb=INK)

    # --- Panel 4 Callouts ---
    ox, oy = panel_origins[3]
    draw_part_tag(draw, (ox + 168, oy + 38), "Pour ~2.3kg Chunky GFRC", wp(3, (0, +42, 206), eye4, tgt4, hh4), bg_rgb=INK)
    draw_part_tag(draw, (ox + 475, oy + 38), "Air Bleeds Up 20° Slope!", wp(3, (0, -48, 114), eye4, tgt4, hh4), bg_rgb=ACCENT_BLUE)
    draw_part_tag(draw, (ox + 175, oy + 432), "07 Hopper (21.2 -> 18.6mm)", wp(3, (-38, +60, 178), eye4, tgt4, hh4), bg_rgb=(194, 65, 12))
    draw_part_tag(draw, (ox + 468, oy + 470), "06 Wedge (+9mm Toe-Stop!)", wp(3, (+48, +56, 22), eye4, tgt4, hh4), bg_rgb=(21, 128, 61))

    # --- Panel 5 Callouts & Upward Demold Arrows ---
    ox, oy = panel_origins[4]
    draw_thick_arrow(draw, wp(4, (0, 0, 225), eye5, tgt5, hh5), wp(4, (0, 0, 268), eye5, tgt5, hh5), color=ACCENT_GREEN, width=5, head_len=14)
    draw_part_tag(draw, (ox + 462, oy + 36), "1. Pull 01 + Green Boot UP", wp(4, (+35, -18, 286), eye5, tgt5, hh5), bg_rgb=ACCENT_GREEN)
    draw_part_tag(draw, (ox + 148, oy + 165), "2. Matte-Black GFRC Shell", wp(4, (-68, -42, 182), eye5, tgt5, hh5), bg_rgb=INK)
    draw_part_tag(draw, (ox + 475, oy + 432), "3. Peel 03+04 Wings ±X", wp(4, (+138, -40, 88), eye5, tgt5, hh5), bg_rgb=INK)
    draw_part_tag(draw, (ox + 175, oy + 470), "4. Printed 06 Press Pushes UP", wp(4, (-45, -25, 14), eye5, tgt5, hh5), bg_rgb=(21, 128, 61))

    # --- Panel 6 Callouts & Slide-In Arrows ---
    ox, oy = panel_origins[5]
    draw_thick_arrow(draw, wp(5, (0, -116, 72), eye6, tgt6, hh6), wp(5, (0, -90, 72), eye6, tgt6, hh6), color=ACCENT_BLUE, width=5, head_len=13)
    draw_part_tag(draw, (ox + 478, oy + 36), "Matte-Black GFRC Sconce", wp(5, (+45, +55, 168), eye6, tgt6, hh6), bg_rgb=INK)
    draw_part_tag(draw, (ox + 162, oy + 38), "Stained Glass + 09 Cap", wp(5, (-22, -22, 146), eye6, tgt6, hh6), bg_rgb=(180, 83, 9))
    draw_part_tag(draw, (ox + 148, oy + 158), "08 White Cartridge + M6 Nut", wp(5, (-48, -55, 68), eye6, tgt6, hh6), bg_rgb=ACCENT_BLUE)
    draw_part_tag(draw, (ox + 158, oy + 434), "10 Wall French Cleat (45°)", wp(5, (-20, -142, 80), eye6, tgt6, hh6), bg_rgb=(15, 118, 110))
    draw_part_tag(draw, (ox + 468, oy + 470), "1× M6×16 Locks From Below!", wp(5, (-48, +65, -20), eye6, tgt6, hh6), bg_rgb=ACCENT_BLUE)

    out_png = BRAIN / "v3_phase2_exploded_process_guide.png"
    img.save(out_png, "PNG", optimize=True)

    # Also stage compact WebP `<agent-embed>` HTML wrapper (<75KB)
    im_webp = img.resize((920, 574), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im_webp.save(buf, format="WEBP", quality=62, method=6)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    html = (
        '<!DOCTYPE html><html><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script></head>'
        '<body class="bg-transparent text-[var(--foreground)] antialiased p-0 m-0">'
        f'<div class="py-1"><img src="data:image/webp;base64,{b64}" '
        'alt="Phase 2 Exploded Process View: Mold #2 Green Silicone Boot, Nesting Into Printed 02-05, 20-deg Concrete Pour, Demold & Final Sconce" '
        'class="w-full h-auto rounded-lg border border-black/10 dark:border-white/10 shadow-sm block"/></div></body></html>'
    )
    stage_html = SCRATCH / "_v3_phase2_small.html"
    stage_html.write_text(html, encoding="utf-8")
    print("PHASE2_EXPLODED_GUIDE_OK", out_png, "HTML_BYTES", len(html))


if __name__ == "__main__":
    main()
