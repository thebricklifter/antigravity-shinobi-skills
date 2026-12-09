#!/usr/bin/env python3
"""
Renders a razor-crisp, minimal-text 3-Panel IKEA / LEGO Cel-Inked Visual Fit Strip
for the first 3 printed Option 2A V3 Slim files:
  - 01_Print01_V3_Gen1A_Positive_Master.stl        (Cream)
  - 02_Print02_V3_Gen1A_Outer_Mother_Baseplate.stl (Terracotta)
  - 03_Print03_V3_Gen1A_Outer_Mother_Left_Wing.stl (Apricot)
Uses exact 3D->2D orthographic camera projection so every callout dot lands with 0 px error!
"""

import base64
import io
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)
BRAIN_DIR = os.path.join(REPO_ROOT, 'docs') if os.path.isdir(os.path.join(REPO_ROOT, 'docs')) else REPO_ROOT
SCRATCH_DIR = HERE
sys.path.insert(0, SCRATCH_DIR)
for _cand in (
    os.path.join(REPO_ROOT, "skill", "two-fluid-mold-foundry", "resources"),
    os.path.join(REPO_ROOT, "..", "..", ".agents", "skills", "two-fluid-mold-foundry", "resources"),
    os.path.expanduser("~/.gemini/config/skills/two-fluid-mold-foundry/resources"),
    os.path.join(REPO_ROOT, "sconce_v10_opt2a"),
    os.path.join(REPO_ROOT, "sconce_v3_slim_opt2a"),
):
    if os.path.isdir(_cand) and _cand not in sys.path:
        sys.path.insert(0, _cand)

from cad_engine import sdf_cyl_y, sdf_union
from build_opt2a_v3_slim import make_opt2a_v3_sdf_factories
from build_v10_opt2a_s_rank import make_rot, sdf_cone_pin_y
from render_v10_opt2a_analytical_plates import make_bed_aligned_transform, make_transformed_sdf
from build_ikea_manual_opt2a import (
    ACCENT_BLUE,
    ACCENT_GREEN,
    ACCENT_RED,
    BG_CARD,
    BG_PAGE,
    INK,
    PART_COLORS,
    draw_action_pill,
    draw_part_tag,
    draw_thick_arrow,
    font,
    render_cel_inked_3d,
)


def project_ortho(pt_world, w: int, h: int, eye, target, ortho_half_h: float, up=(0.0, 0.0, 1.0)):
    """Exact 3D -> 2D pixel projection matching `make_camera_rays(..., ortho_half_h=...)`."""
    eye = np.asarray(eye, dtype=np.float64)
    target = np.asarray(target, dtype=np.float64)
    up = np.asarray(up, dtype=np.float64)
    p = np.asarray(pt_world, dtype=np.float64)
    fwd = target - eye
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, up)
    right /= np.linalg.norm(right)
    true_up = np.cross(right, fwd)

    rel = p - eye
    aspect = float(w) / float(h)
    nx = np.dot(rel, right) / (ortho_half_h * aspect)
    ny = np.dot(rel, true_up) / ortho_half_h
    u = (nx + 1.0) * 0.5 * w
    v = (1.0 - ny) * 0.5 * h
    return int(round(u)), int(round(v))


def make_upright_solid(sdf_fn, tight_bounds, color, tx=0.0, ty=0.0, tz=0.0, alpha=1.0, emissive=0.0):
    """Maps V3 CAD space -> Upright Workbench Space (Z=0 at bottom of 02 Baseplate: y_cad=97.2)."""
    R_up = make_rot(rx_deg=-90.0)
    t_vec = np.array([tx, ty - 84.0, tz + 97.2], dtype=np.float32)
    fn_w, bmin, bmax = make_transformed_sdf(sdf_fn, tight_bounds, R_world_from_local=R_up, t_world=t_vec)
    return {
        "sdf": fn_w,
        "bmin": bmin,
        "bmax": bmax,
        "color": color,
        "alpha": alpha,
        "emissive": emissive,
    }


def make_bed_solid(sdf_fn, tight_bounds, R_slicer, color, offset_xy=(0.0, 0.0), emissive=0.0):
    """Places a part on Z=0 in its exact PrusaSlicer print-bed orientation."""
    R, t_vec = make_bed_aligned_transform(sdf_fn, tight_bounds, R_slicer)
    t_vec = t_vec + np.array([offset_xy[0], offset_xy[1], 0.0], dtype=np.float32)
    fn_w, bmin, bmax = make_transformed_sdf(sdf_fn, tight_bounds, R_world_from_local=R, t_world=t_vec)
    return {
        "sdf": fn_w,
        "bmin": bmin,
        "bmax": bmax,
        "color": color,
        "alpha": 1.0,
        "emissive": emissive,
    }


def draw_curved_flip_arrow(draw: ImageDraw.ImageDraw, center_xy, rx, ry, deg_start, deg_end, color=ACCENT_RED, width=7):
    cx, cy = center_xy
    pts = []
    n = 36
    for i in range(n + 1):
        a = math.radians(deg_start + (deg_end - deg_start) * (i / n))
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    for i in range(len(pts) - 2):
        draw.line([pts[i], pts[i + 1]], fill=(255, 255, 255), width=width + 5)
    for i in range(len(pts) - 2):
        draw.line([pts[i], pts[i + 1]], fill=color, width=width)
    draw_thick_arrow(draw, pts[-4], pts[-1], color=color, width=width, head_len=19, head_w=12)


def build_v3_hw_sdfs():
    hw, depth, height = 93.0, 78.0, 168.0
    bolt_x = hw + 7.6   # 100.6
    cone_x = hw + 2.0   # 95.0
    jb_x = hw - 24.0    # 69.0

    def m6_y(X, Y, Z, cx, cz, y_head, y_tip):
        y0, y1 = min(y_head, y_tip), max(y_head, y_tip)
        shank = sdf_cyl_y(X, Y, Z, cx, cz, 3.0, y0, y1)
        head = (
            sdf_cyl_y(X, Y, z_arg := Z, cx, cz, 5.6, y_head - 4.5, y_head)
            if y_head < y_tip
            else sdf_cyl_y(X, Y, Z, cx, cz, 5.6, y_head, y_head + 4.5)
        )
        return sdf_union(shank, head)

    base_cones = lambda X, Y, Z: sdf_union(
        sdf_cone_pin_y(X, Y, Z, -cone_x, -12.0, depth + 5.6, depth + 10.6, 2.5, 4.5),
        sdf_cone_pin_y(X, Y, Z, -cone_x, height + 12.0, depth + 5.6, depth + 10.6, 2.5, 4.5),
        sdf_cone_pin_y(X, Y, Z, +cone_x, -12.0, depth + 5.6, depth + 10.6, 2.5, 4.5),
        sdf_cone_pin_y(X, Y, Z, +cone_x, height + 12.0, depth + 5.6, depth + 10.6, 2.5, 4.5),
    )
    saddle_nibs = lambda X, Y, Z: sdf_union(
        sdf_cone_pin_y(X, Y, Z, -bolt_x, 68.0, -16.2, -20.2, 2.2, 4.3),
        sdf_cone_pin_y(X, Y, Z, -bolt_x, 100.0, -16.2, -20.2, 2.2, 4.3),
        sdf_cone_pin_y(X, Y, Z, +bolt_x, 68.0, -16.2, -20.2, 2.2, 4.3),
        sdf_cone_pin_y(X, Y, Z, +bolt_x, 100.0, -16.2, -20.2, 2.2, 4.3),
    )
    bolts_base_l = lambda X, Y, Z: sdf_union(
        m6_y(X, Y, Z, -jb_x, -13.5, depth + 19.5, depth - 9.0),
        m6_y(X, Y, Z, -jb_x, height + 13.5, depth + 19.5, depth - 9.0),
    )
    bolts_top_l = lambda X, Y, Z: sdf_union(
        m6_y(X, Y, Z, -bolt_x, 53.0, -30.5, -6.0),
        m6_y(X, Y, Z, -bolt_x, 115.0, -30.5, -6.0),
    )
    return {
        "base_cones": (base_cones, ((-104, 104), (82, 91), (-18, 186))),
        "saddle_nibs": (saddle_nibs, ((-108, 108), (-22, -15), (60, 108))),
        "bolts_base_l": (bolts_base_l, ((-78, -60), (65, 104), (-20, 188))),
        "bolts_top_l": (bolts_top_l, ((-108, -92), (-37, -3), (45, 123))),
    }


def main():
    fns, bounds = make_opt2a_v3_sdf_factories()
    hw_sdfs = build_v3_hw_sdfs()

    R_base_2a = make_rot(rx_deg=-90.0)
    R_left_outer_down = make_rot(rx_deg=180.0) @ make_rot(ry_deg=90.0)
    R_bridge_down = make_rot(rx_deg=90.0)

    W, H = 1860, 700
    img = Image.new("RGB", (W, H), BG_PAGE)
    draw = ImageDraw.Draw(img)

    # Top Compact Banner
    draw.rectangle([0, 0, W, 58], fill=INK)
    draw.text((26, 14), "V3 SLIM · HOW YOUR FIRST 3 PRINTED PARTS FIT TOGETHER", fill=(255, 255, 255), font=font(24, bold=True))
    draw.text(
        (W - 655, 18),
        "01 Master (Cream)  ·  02 Baseplate (Terracotta)  ·  03 Left Wing (Apricot)",
        fill=(253, 224, 71),
        font=font(17, bold=True),
    )

    pw, ph = 592, 616
    py = 70
    xs_panels = [22, 634, 1246]
    titles = [
        ("1", "OFF PRUSA BED -> ORIENT"),
        ("2", "CLICK CONES + 4 LEFT BOLTS"),
        ("3", "FLOATS 9.8 mm ABOVE BASE"),
    ]

    vw, vh = pw - 16, ph - 66  # 576 x 550

    # ------------------------------------------------------------------
    # PANEL 1: ALL 3 PARTS UNCROPPED IN EXACT PRUSA BED ORIENTATION!
    # Arrange cleanly: 03 Left (-205, 10), 02 Center (0, -15), 01 Right (+215, 10)
    # ------------------------------------------------------------------
    eye1 = (10.0, -520.0, 460.0)
    tgt1 = (6.0, 0.0, 32.0)
    oh1 = 315.0
    objs_p1 = [
        make_bed_solid(fns["jacket_left"], bounds["jacket_left"], R_left_outer_down, PART_COLORS["03"], offset_xy=(-208.0, 8.0)),
        make_bed_solid(fns["jacket_base"], bounds["jacket_base"], R_base_2a, PART_COLORS["02"], offset_xy=(0.0, -8.0)),
        make_upright_solid(hw_sdfs["base_cones"][0], hw_sdfs["base_cones"][1], PART_COLORS["cone"], ty=-8.0, emissive=0.26),
        make_bed_solid(fns["positive_master"], bounds["positive_master"], R_bridge_down, PART_COLORS["01"], offset_xy=(+220.0, 8.0)),
    ]
    ren_p1 = render_cel_inked_3d(vw, vh, objs_p1, eye=eye1, target=tgt1, ortho_half_h=oh1, bg_rgb=BG_CARD)

    # ------------------------------------------------------------------
    # PANEL 2: EXPLODED ALIGNMENT OVER GOLD CONES (+ 2x M6x30 & 2x M6x25)
    # ------------------------------------------------------------------
    CYAN_BOLT = (0.18, 0.78, 0.98)
    eye2 = (260.0, -440.0, 310.0)
    tgt2 = (-8.0, 0.0, 86.0)
    oh2 = 206.0
    objs_p2 = [
        make_upright_solid(fns["jacket_base"], bounds["jacket_base"], PART_COLORS["02"], tz=-10.0, emissive=0.08),
        make_upright_solid(hw_sdfs["base_cones"][0], hw_sdfs["base_cones"][1], PART_COLORS["cone"], tz=-10.0, emissive=0.30),
        make_upright_solid(hw_sdfs["bolts_base_l"][0], hw_sdfs["bolts_base_l"][1], CYAN_BOLT, tz=-48.0, emissive=0.22),
        make_upright_solid(fns["jacket_left"], bounds["jacket_left"], PART_COLORS["03"], tz=+32.0),
        make_upright_solid(fns["positive_master"], bounds["positive_master"], PART_COLORS["01"], tz=+104.0),
        make_upright_solid(hw_sdfs["saddle_nibs"][0], hw_sdfs["saddle_nibs"][1], PART_COLORS["cone"], tz=+104.0, emissive=0.30),
        make_upright_solid(hw_sdfs["bolts_top_l"][0], hw_sdfs["bolts_top_l"][1], CYAN_BOLT, tz=+142.0, emissive=0.22),
    ]
    ren_p2 = render_cel_inked_3d(vw, vh, objs_p2, eye=eye2, target=tgt2, ortho_half_h=oh2, bg_rgb=BG_CARD)

    # ------------------------------------------------------------------
    # PANEL 3: CLICKED 3-PART DRY-FIT (LOW CAMERA SO 9.8 mm DAYLIGHT GAP SHINES!)
    # ------------------------------------------------------------------
    eye3 = (195.0, -515.0, 84.0)
    tgt3 = (-2.0, -4.0, 58.0)
    oh3 = 128.0
    objs_p3 = [
        make_upright_solid(fns["jacket_base"], bounds["jacket_base"], PART_COLORS["02"], emissive=0.06),
        make_upright_solid(hw_sdfs["base_cones"][0], hw_sdfs["base_cones"][1], PART_COLORS["cone"], emissive=0.30),
        make_upright_solid(fns["jacket_left"], bounds["jacket_left"], PART_COLORS["03"]),
        make_upright_solid(fns["positive_master"], bounds["positive_master"], PART_COLORS["01"]),
        make_upright_solid(hw_sdfs["saddle_nibs"][0], hw_sdfs["saddle_nibs"][1], PART_COLORS["cone"], emissive=0.30),
        make_upright_solid(hw_sdfs["bolts_base_l"][0], hw_sdfs["bolts_base_l"][1], CYAN_BOLT, emissive=0.22),
        make_upright_solid(hw_sdfs["bolts_top_l"][0], hw_sdfs["bolts_top_l"][1], CYAN_BOLT, emissive=0.22),
    ]
    ren_p3 = render_cel_inked_3d(vw, vh, objs_p3, eye=eye3, target=tgt3, ortho_half_h=oh3, bg_rgb=BG_CARD, draw_table_grid=True)

    renders = [ren_p1, ren_p2, ren_p3]
    for px, (num, ttl), r_im in zip(xs_panels, titles, renders):
        draw.rounded_rectangle([px, py, px + pw, py + ph], radius=16, fill=BG_CARD, outline=INK, width=3)
        draw.rounded_rectangle([px, py, px + pw, py + 52], radius=16, fill=(241, 245, 249), outline=INK, width=3)
        draw.rectangle([px + 3, py + 36, px + pw - 3, py + 52], fill=(241, 245, 249))
        draw.line([(px, py + 52), (px + pw, py + 52)], fill=INK, width=2)

        draw.ellipse([px + 14, py + 8, px + 48, py + 42], fill=INK)
        draw.text((px + 25, py + 12), num, fill=(255, 255, 255), font=font(20, bold=True))
        draw.text((px + 58, py + 13), ttl, fill=INK, font=font(19, bold=True))
        img.paste(r_im, (px + 8, py + 58))

    # --- Panel 1 Callouts (Exact Projected Targets!) ---
    p1x, p1y = xs_panels[0] + 8, py + 58
    t_03 = project_ortho((-208.0, -30.0, 45.0), vw, vh, eye1, tgt1, oh1)
    t_02 = project_ortho((0.0, -45.0, 9.4), vw, vh, eye1, tgt1, oh1)
    t_01 = project_ortho((+220.0, -25.0, 95.0), vw, vh, eye1, tgt1, oh1)

    draw_part_tag(draw, (p1x + 98, p1y + 458), "03 Left Wing", (p1x + t_03[0], p1y + t_03[1]))
    draw_part_tag(draw, (p1x + 286, p1y + 492), "02 Base (Keep Cones UP!)", (p1x + t_02[0], p1y + t_02[1]), bg_rgb=ACCENT_GREEN)
    draw_part_tag(draw, (p1x + 480, p1y + 458), "01 Master (Arches UP)", (p1x + t_01[0], p1y + t_01[1]))

    draw_curved_flip_arrow(draw, (p1x + 112, p1y + 185), 52, 46, 205, 345, color=ACCENT_RED, width=7)
    draw_action_pill(draw, (p1x + 115, p1y + 104), "STAND UP 90°")

    draw_curved_flip_arrow(draw, (p1x + 458, p1y + 180), 56, 48, 335, 195, color=ACCENT_RED, width=7)
    draw_action_pill(draw, (p1x + 448, p1y + 98), "FLIP 180° (ARCHES DOWN)")

    # --- Panel 2 Callouts (Exact Projected Targets!) ---
    p2x, p2y = xs_panels[1] + 8, py + 58
    # Front-left Gold base cone: x=-95, z_cad=-12 -> y_u=-96, z_u = 11.0 - 10 = 1.0
    pt_cone_fl = project_ortho((-95.0, -96.0, 1.5), vw, vh, eye2, tgt2, oh2)
    pt_cone_br = project_ortho((+95.0, -96.0, 1.5), vw, vh, eye2, tgt2, oh2)
    pt_bolt_top = project_ortho((-100.6, +31.0, 134.0 + 142.0), vw, vh, eye2, tgt2, oh2)
    pt_bolt_bot = project_ortho((-69.0, -97.5, -2.0 - 48.0), vw, vh, eye2, tgt2, oh2)
    pt_tower = project_ortho((-104.0, -35.0, 86.0 + 32.0), vw, vh, eye2, tgt2, oh2)
    pt_vault = project_ortho((45.0, 55.0, 55.0 + 104.0), vw, vh, eye2, tgt2, oh2)

    # Drop arrows along Left cone axis
    p_arr_t0 = project_ortho((-100.6, -16.0, 113.8 + 100.0), vw, vh, eye2, tgt2, oh2)
    p_arr_t1 = project_ortho((-100.6, -16.0, 116.2 + 36.0), vw, vh, eye2, tgt2, oh2)
    draw_thick_arrow(draw, (p2x + p_arr_t0[0], p2y + p_arr_t0[1]), (p2x + p_arr_t1[0], p2y + p_arr_t1[1]), color=ACCENT_RED, width=6)

    p_arr_b0 = project_ortho((-95.0, -96.0, 10.2 + 28.0), vw, vh, eye2, tgt2, oh2)
    p_arr_b1 = project_ortho((-95.0, -96.0, 12.8 - 8.0), vw, vh, eye2, tgt2, oh2)
    draw_thick_arrow(draw, (p2x + p_arr_b0[0], p2y + p_arr_b0[1]), (p2x + p_arr_b1[0], p2y + p_arr_b1[1]), color=ACCENT_RED, width=6)

    draw_part_tag(draw, (p2x + 105, p2y + 42), "2× M6×25 Down", (p2x + pt_bolt_top[0], p2y + pt_bolt_top[1]), bg_rgb=ACCENT_BLUE)
    draw_part_tag(draw, (p2x + 442, p2y + 108), "Match Curved Vaults!", (p2x + pt_vault[0], p2y + pt_vault[1]), bg_rgb=INK)
    draw_part_tag(draw, (p2x + 92, p2y + 268), "03 Tower", (p2x + pt_tower[0], p2y + pt_tower[1]))
    draw_part_tag(draw, (p2x + 455, p2y + 452), "Gold 45° Cones", (p2x + pt_cone_br[0], p2y + pt_cone_br[1]), bg_rgb=(180, 83, 9))
    draw_part_tag(draw, (p2x + 115, p2y + 512), "2× M6×30 Up", (p2x + pt_bolt_bot[0], p2y + pt_bolt_bot[1]), bg_rgb=ACCENT_BLUE)

    # --- Panel 3 Callouts (Exact Projected Daylight Gap & Open Right Ear!) ---
    p3x, p3y = xs_panels[2] + 8, py + 58
    pt_lock = project_ortho((-100.6, -25.0, 118.0), vw, vh, eye3, tgt3, oh3)
    pt_right_ear = project_ortho((+96.0, -18.0, 118.0), vw, vh, eye3, tgt3, oh3)
    pt_gap = project_ortho((+18.0, -76.0, 14.0), vw, vh, eye3, tgt3, oh3)
    pt_hole = project_ortho((+45.0, 0.0, 9.4), vw, vh, eye3, tgt3, oh3)

    draw_part_tag(draw, (p3x + 132, p3y + 52), "Left Ear Locked on 03", (p3x + pt_lock[0], p3y + pt_lock[1]), bg_rgb=ACCENT_GREEN)
    draw_part_tag(draw, (p3x + 440, p3y + 62), "04 Supports Right Ear", (p3x + pt_right_ear[0], p3y + pt_right_ear[1]), bg_rgb=(30, 64, 175))
    draw_part_tag(draw, (p3x + 462, p3y + 422), "05 Plugs Hole ×2", (p3x + pt_hole[0], p3y + pt_hole[1]), bg_rgb=(21, 128, 61))

    draw_action_pill(
        draw,
        (p3x + 258, p3y + 506),
        "9.8 mm GAP — 01 FLOATS ABOVE 02!",
        bg_rgb=(254, 226, 226),
        border_rgb=ACCENT_RED,
        text_rgb=(153, 27, 27),
    )
    draw_thick_arrow(draw, (p3x + 258, p3y + 482), (p3x + pt_gap[0], p3y + pt_gap[1]), color=ACCENT_RED, width=6)

    out_png = os.path.join(BRAIN_DIR, "v3_first3_parts_fit_guide.png")
    img.save(out_png, "PNG", optimize=True)
    print(f"Saved -> {out_png} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
