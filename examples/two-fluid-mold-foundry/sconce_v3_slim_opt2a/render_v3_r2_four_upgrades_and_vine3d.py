#!/usr/bin/env python3
"""
Renders two crisp visual engineering proof sheets (`0 px` orthographic projection accuracy):
  1. `v3_r2_four_upgrades_proof_sheet.png` — 4-Panel Visual & True-Scale Cross-Section Proof of V3R2 / V12:
     - Panel 1: Wide-Mouth Laminar Pour Funnels (`06B` Snap-On for `01–06` + `09/10` Split Bowl + `4× Ø6mm` Air Bleeds)
     - Panel 2: True-Scale `.STL` / SDF Section of Round Bead-and-Cove Leak-Stop Seal (`0.30 mm` slip, `0.08 mm` land)
     - Panel 3: True-Scale Cutaway of Zero-Force Gravity-Cradled `10.55 mm` Anti-Spin `M6` Nut + Full Bolt Pass-Through
     - Panel 4: Zero-Corner-Lift Baseplate (`R = 18 mm` corners + `4× Ø26×0.62 mm` Mouse-Ear Pads + `45°` Diagonal Kerfs)
  2. `v12_3d_vine_tracery_methodology_plate.png` — 2-Panel North-Star Diagram of 3D Anastomosing Window/Vine Tracery:
     - Left: 3D Spindly Diverging & Reconnecting Stone Vine Lantern Surrounding an Inner Illuminated Core
     - Right: Two-Fluid 3D Casting Cutaway (Bottom-Up U-Tube Siphon Pour + Deflating Bladder Core + Keyed Petal Shell)
"""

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

from cad_engine import sdf_box, sdf_cyl_z, sdf_diff, sdf_union
from build_opt2a_v3_r2_s_rank import make_opt2a_v3_r2_sdf_factories
from build_v10_opt2a_s_rank import make_rot
from render_v10_opt2a_analytical_plates import make_transformed_sdf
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


def smin_poly(d1, d2, k: float):
    """Smooth C^1 polynomial union (`k` = organic node fillet radius so 12mm AR glass fibers flow smoothly!)."""
    h = np.clip(0.5 + 0.5 * (d2 - d1) / max(k, 1e-4), 0.0, 1.0)
    return d2 * (1.0 - h) + d1 * h - k * h * (1.0 - h)


def sdf_bezier_vine_3d(X, Y, Z, p0, p1, p2, r0: float, r1: float, steps: int = 10):
    """Vectorized 3D quadratic Bezier tapered capsule rib for 3D branching Gothic/vine tracery."""
    p0 = np.asarray(p0, dtype=np.float32)
    p1 = np.asarray(p1, dtype=np.float32)
    p2 = np.asarray(p2, dtype=np.float32)
    ts = np.linspace(0.0, 1.0, steps + 1, dtype=np.float32)
    pts = ((1.0 - ts)[:, None] ** 2) * p0[None, :] + (2.0 * (1.0 - ts) * ts)[:, None] * p1[None, :] + (ts[:, None] ** 2) * p2[None, :]
    rads = r0 + (r1 - r0) * ts
    d_min = np.full_like(X, 1e6, dtype=np.float32)
    for i in range(steps):
        a = pts[i]
        b = pts[i + 1]
        ab = b - a
        ab2 = float(np.dot(ab, ab)) + 1e-8
        h = np.clip(((X - a[0]) * ab[0] + (Y - a[1]) * ab[1] + (Z - a[2]) * ab[2]) / ab2, 0.0, 1.0)
        dx = (X - a[0]) - h * ab[0]
        dy = (Y - a[1]) - h * ab[1]
        dz = (Z - a[2]) - h * ab[2]
        r_seg = rads[i] + (rads[i + 1] - rads[i]) * h
        d_seg = np.sqrt(dx * dx + dy * dy + dz * dz) - r_seg
        d_min = np.minimum(d_min, d_seg)
    return d_min


def draw_badge(draw: ImageDraw.ImageDraw, x: int, y: int, num: str, title: str, subtitle: str, col=(24, 26, 31)):
    draw.ellipse([x, y, x + 46, y + 46], fill=col, outline=INK, width=2)
    draw.text((x + 15, y + 9), num, fill=(255, 255, 255), font=font(24, bold=True))
    draw.text((x + 58, y + 2), title, fill=INK, font=font(21, bold=True))
    draw.text((x + 58, y + 28), subtitle, fill=(71, 85, 105), font=font(15, bold=True))


def render_four_upgrades_sheet(fns, tb):
    W, H = 1760, 1180
    img = Image.new("RGB", (W, H), BG_PAGE)
    draw = ImageDraw.Draw(img)

    # Header bar
    draw.rectangle([0, 0, W, 74], fill=INK)
    draw.text((34, 15), "V3R2 & V12 MOLD FOUNDRY — 4 SHOP UPGRADES (100% COMPATIBLE WITH PRINTED 01–06)", fill=(255, 255, 255), font=font(25, bold=True))
    draw.text((34, 47), "1 · Wide Laminar Pour & Air Bleeds   |   2 · 0.30 mm Round Bead & Cove Seal   |   3 · Zero-Force Gravity Nut + Bolt Pass-Through   |   4 · Anti-Lift Mouse-Ear Baseplate", fill=(203, 213, 225), font=font(15, bold=True))

    cards = [
        (24, 92, 868, 622),
        (892, 92, 1736, 622),
        (24, 642, 868, 1158),
        (892, 642, 1736, 1158),
    ]
    for c in cards:
        draw.rounded_rectangle(c, radius=16, fill=(255, 255, 255), outline=INK, width=3)

    R_up = make_rot(rx_deg=-90.0)  # Upright mold pose (`-Y` becomes `+Z` UP!)
    tw_up = np.array([0.0, -84.0, 78.0], dtype=np.float32)

    def up_obj(key, col, dx=0.0, dy=0.0, dz=0.0, alpha=1.0):
        bb = tb.get(key, ((-112, 112), (-40, 72), (-18, 185)))
        sdf_w, bmin, bmax = make_transformed_sdf(fns[key], bb, R_up, tw_up + np.array([dx, dy, dz], dtype=np.float32))
        rgb = PART_COLORS[col] if isinstance(col, str) else col
        return {"sdf": sdf_w, "bmin": bmin, "bmax": bmax, "color": rgb, "alpha": alpha}

    # --- PANEL 1: Wide-Mouth Split Pour Funnel (`09 + 10`) + `07` 4× Saddle Air Bleeds + `06B` Snap-On ---
    vw1, vh1 = 816, 445
    objs_p1 = [
        up_obj("boot_base_r2", "02"),
        up_obj("boot_cup_left_r2", "03"),
        up_obj("boot_cup_right_r2", "04", alpha=0.88),
        up_obj("k_rigid_r2", "01"),
        # Also show `06B` Snap-On Funnel beside it on the left in vibrant Cyan!
        up_obj("snap_on_pour_funnel_06b", (0.08, 0.68, 0.94), dx=-42.0, dy=-30.0, dz=18.0),
    ]
    im_p1 = render_cel_inked_3d(vw1, vh1, objs_p1, eye=(-215.0, -245.0, 235.0), target=(-12.0, -5.0, 82.0), ortho_half_h=126.0)
    img.paste(im_p1, (cards[0][0] + 14, cards[0][1] + 72))
    draw_badge(draw, cards[0][0] + 18, cards[0][1] + 14, "1", "WIDE LAMINAR POUR BOWLS & BUBBLE RISERS", "57×29 mm Built-In Split Bowl (09+10) + 62×46 mm Snap-On Funnel (06B) + 4× Ø6mm Saddle Vents", ACCENT_BLUE)
    draw_action_pill(draw, (cards[0][0] + 210, cards[0][1] + 492), "06B Snaps On Printed 01+03!", bg_rgb=(224, 242, 254), border_rgb=ACCENT_BLUE, text_rgb=(7, 89, 133))
    draw_action_pill(draw, (cards[0][0] + 585, cards[0][1] + 492), "57×29 mm Bowl -> Rises in +Z Cup!", bg_rgb=(220, 252, 231), border_rgb=ACCENT_GREEN, text_rgb=(20, 83, 45))

    # --- PANEL 2: True-Scale 2D Engineering Cross-Section of Round Bead-and-Cove Leak-Stop Seal ---
    c2x, c2y = cards[1][0], cards[1][1]
    draw_badge(draw, c2x + 18, c2y + 14, "2", "ROUND BEAD-AND-COVE LABYRINTH SEAL (12× ZOOM)", "0.30 mm Zero-Force Slip Clearance  ·  0.08 mm Flush Clamping Land  ·  180° Capillary Trap", ACCENT_GREEN)
    # Sample exact SDF of `boot_base_r2` (Terracotta) and `boot_cup_left_r2` (Apricot) + `s_core_r2` (Green) around `(X = 0, Z = 2..16, Y = 56..65)`!
    sw, sh = 804, 430
    zs_sec = np.linspace(18.0, 1.5, sw, dtype=np.float32)       # horizontal axis: Cavity (left, Z=18) -> Outside (right, Z=1.5)
    ys_sec = np.linspace(56.2, 64.8, sh, dtype=np.float32)      # vertical axis: Wing above (Y=56.2) -> Baseplate below (Y=64.8)
    ZZ, YY = np.meshgrid(zs_sec, ys_sec)
    XX = np.full_like(ZZ, -20.0)
    f_base = fns["boot_base_r2"](XX, YY, ZZ)
    f_wing = fns["boot_cup_left_r2"](XX, YY, ZZ)
    f_sil = fns["s_core_r2"](XX, YY, ZZ)

    sec_rgb = np.full((sh, sw, 3), (248, 250, 252), dtype=np.uint8)
    # Diagonal hatch pattern
    grid_h = ((np.arange(sh)[:, None] + np.arange(sw)[None, :]) % 14) < 3
    m_sil = f_sil < 0.0
    m_wing = f_wing < 0.0
    m_base = f_base < 0.0
    sec_rgb[m_sil] = (74, 222, 128)
    sec_rgb[m_wing] = np.where(grid_h[m_wing, None], (234, 138, 76), (253, 186, 116))
    sec_rgb[m_base] = np.where(grid_h[m_base, None], (194, 82, 56), (239, 122, 92))
    # Crisp outlines (`|f| < 0.09`)
    edge = (np.abs(f_wing) < 0.085) | (np.abs(f_base) < 0.085) | (np.abs(f_sil) < 0.085)
    sec_rgb[edge] = (24, 26, 31)
    im_sec2 = Image.fromarray(sec_rgb)
    d_s2 = ImageDraw.Draw(im_sec2)

    def px_s2(z_val, y_val):
        u = int(round((18.0 - z_val) / (18.0 - 1.5) * (sw - 1)))
        v = int(round((y_val - 56.2) / (64.8 - 56.2) * (sh - 1)))
        return u, v

    draw_action_pill(d_s2, (118, 36), "SILICONE CAVITY", bg_rgb=(220, 252, 231), border_rgb=ACCENT_GREEN, text_rgb=(20, 83, 45))
    d_s2.text((525, 36), "09 / 10 MOLD WING\n(45° Slicer-Safe Cove)", fill=(124, 45, 18), font=font(17, bold=True))
    d_s2.text((195, 345), "08 BASEPLATE (Raised Round Seal Bead)", fill=(127, 29, 29), font=font(17, bold=True))

    u_crest, v_crest = px_s2(6.5, 59.15)
    draw_thick_arrow(d_s2, (365, 108), (u_crest - 6, v_crest - 8), color=ACCENT_BLUE, width=5)
    draw_action_pill(d_s2, (335, 84), "0.30 mm Easy-Slip Gap (No Forcing!)", bg_rgb=(224, 242, 254), border_rgb=ACCENT_BLUE, text_rgb=(7, 89, 133))

    u_land, v_land = px_s2(2.6, 60.50)
    draw_thick_arrow(d_s2, (615, 305), (u_land, v_land + 6), color=ACCENT_GREEN, width=5)
    draw_action_pill(d_s2, (585, 326), "0.08 mm Flush Land (Was 0.80 mm!)", bg_rgb=(220, 252, 231), border_rgb=ACCENT_GREEN, text_rgb=(20, 83, 45))

    img.paste(im_sec2, (c2x + 20, c2y + 78))

    # --- PANEL 3: True-Scale Cutaway of Zero-Force Gravity-Cradled `M6` Nut + Full Bolt Pass-Through ---
    c3x, c3y = cards[2][0], cards[2][1]
    draw_badge(draw, c3x + 18, c3y + 14, "3", "ZERO-FORCE GRAVITY HEX GARAGE + BOLT PASS-THROUGH", "10.55 mm Anti-Spin Flats  ·  0.95 mm Gravity Lip  ·  Closed Floor  ·  Open Bolt Pass-Through", (180, 83, 9))
    sw3, sh3 = 804, 420
    ys_n = np.linspace(18.0, 38.5, sw3, dtype=np.float32)       # horizontal: Back (Y=18) -> Open Front Mouth (Y=38.5)
    zs_n = np.linspace(33.5, 14.5, sh3, dtype=np.float32)       # vertical: Top `+Z` (33.5) -> Bottom `-Z` Bolt Entry (14.5)
    YYn, ZZn = np.meshgrid(ys_n, zs_n)
    XXn = np.full_like(YYn, -48.0)
    f_cart = fns["cartridge_r2"](XXn, YYn, ZZn)
    # Show seated M6 hex nut (`Y in [21.3, 32.7], Z in [19.9, 24.9]`, bore `|Y - 27| >= 3.0`) + M6×20 bolt passing right through!
    f_nut = np.maximum(np.maximum(21.4 - YYn, YYn - 32.6), np.maximum(19.95 - ZZn, ZZn - 24.95))
    f_nut = np.maximum(f_nut, 3.0 - np.abs(YYn - 27.0))
    f_bolt = np.maximum(np.abs(YYn - 27.0) - 2.95, np.maximum(14.5 - ZZn, ZZn - 28.8))

    n_rgb = np.full((sh3, sw3, 3), (248, 250, 252), dtype=np.uint8)
    gh3 = ((np.arange(sh3)[:, None] + np.arange(sw3)[None, :]) % 14) < 3
    mc = f_cart < 0.0
    mn = f_nut < 0.0
    mb = f_bolt < 0.0
    n_rgb[mc] = np.where(gh3[mc, None], (203, 213, 225), (241, 245, 249))
    n_rgb[mn] = (251, 191, 36)
    n_rgb[mb] = (56, 189, 248)
    edge3 = (np.abs(f_cart) < 0.09) | (np.abs(f_nut) < 0.09) | (np.abs(f_bolt) < 0.09)
    n_rgb[edge3] = (24, 26, 31)
    im_sec3 = Image.fromarray(n_rgb)
    d_s3 = ImageDraw.Draw(im_sec3)

    def px_s3(y_val, z_val):
        u = int(round((y_val - 18.0) / (38.5 - 18.0) * (sw3 - 1)))
        v = int(round((33.5 - z_val) / (33.5 - 14.5) * (sh3 - 1)))
        return u, v

    # Drop-in motion arrow from open mouth!
    draw_thick_arrow(d_s3, px_s3(37.6, 23.8), px_s3(33.2, 22.8), color=(180, 83, 9), width=6)
    draw_action_pill(d_s3, (612, 195), "Zero-Force Thumb Drop!", bg_rgb=(254, 243, 199), border_rgb=(180, 83, 9), text_rgb=(120, 53, 15))

    # Bolt pass-through callout at top!
    draw_thick_arrow(d_s3, (235, 58), px_s3(27.0, 28.2), color=ACCENT_BLUE, width=5)
    draw_action_pill(d_s3, (220, 34), "Open Ø7.2 mm Bolt Pass-Through!", bg_rgb=(224, 242, 254), border_rgb=ACCENT_BLUE, text_rgb=(7, 89, 133))

    # Lip & closed floor callout!
    draw_thick_arrow(d_s3, (585, 365), px_s3(34.6, 20.5), color=ACCENT_GREEN, width=5)
    draw_action_pill(d_s3, (545, 385), "0.95 mm Gravity Lip + Solid Floor (Can't Fall!)", bg_rgb=(220, 252, 231), border_rgb=ACCENT_GREEN, text_rgb=(20, 83, 45))

    d_s3.text((22, 348), "Self-Piloting 45°\nBolt Funnel ↑", fill=(7, 89, 133), font=font(17, bold=True))
    img.paste(im_sec3, (c3x + 20, c3y + 78))

    # --- PANEL 4: Zero-Corner-Lift Baseplate (`08_V3R2` on Prusa Bed: R=18mm + Mouse-Ears + Diagonal Kerfs) ---
    c4x, c4y = cards[3][0], cards[3][1]
    draw_badge(draw, c4x + 18, c4y + 14, "4", "ZERO-CORNER-LIFT BASEPLATE ARCHITECTURE (08 & V4-02)", "R=18 mm Rounded Corners  ·  4× Ø26×0.62 mm Flush Mouse-Ears  ·  45° Diagonal Relief Kerfs", ACCENT_RED)
    R_bed = make_rot(rx_deg=-90.0)
    # Flip upside down briefly or view angled from bed side (`+Y` up) so kerfs AND 4 mouse-ears are crystal clear!
    R_show_ears = make_rot(rx_deg=+90.0)
    sdf_b8, bmin8, bmax8 = make_transformed_sdf(fns["boot_base_r2"], tb["boot_base_r2"], R_show_ears, np.array([0.0, 84.0, -60.0], dtype=np.float32))
    im_p4 = render_cel_inked_3d(
        816, 425,
        [{"sdf": sdf_b8, "bmin": bmin8, "bmax": bmax8, "color": PART_COLORS["02"], "alpha": 1.0}],
        eye=(0.0, -175.0, 235.0),
        target=(0.0, -4.0, 5.0),
        ortho_half_h=118.0,
    )
    img.paste(im_p4, (c4x + 14, c4y + 78))
    draw_action_pill(draw, (c4x + 225, c4y + 485), "4× Ø26×0.6 mm Built-In Corner Ears (No Trim Needed!)", bg_rgb=(254, 226, 226), border_rgb=ACCENT_RED, text_rgb=(153, 27, 27))
    draw_action_pill(draw, (c4x + 635, c4y + 485), "45° Corner-Isolation Kerfs!", bg_rgb=(220, 252, 231), border_rgb=ACCENT_GREEN, text_rgb=(20, 83, 45))

    out1 = os.path.join(BRAIN_DIR, "v3_r2_four_upgrades_proof_sheet.png")
    img.save(out1, "PNG", optimize=True)
    print(f"Saved -> {out1}")


def render_3d_vine_tracery_sheet():
    """Renders `v12_3d_vine_tracery_methodology_plate.png` — 3D Anastomosing Window/Vine Space-Frame & Bottom-Up Siphon Mold."""
    W, H = 1680, 760
    img = Image.new("RGB", (W, H), BG_PAGE)
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, W, 72], fill=INK)
    draw.text((34, 14), "V12 NORTH-STAR METHODOLOGY — 3D ANASTOMOSING WINDOW & VINE-TRACERY SPACE-FRAMES", fill=(255, 255, 255), font=font(24, bold=True))
    draw.text((34, 45), "Spindly Diverging & Reconnecting 3D Stone Arches Surrounding an Inner Object  ·  Bottom-Up U-Tube Siphon Pour  ·  Deflating Bladder Core", fill=(203, 213, 225), font=font(15, bold=True))

    c_left = (24, 90, 828, 738)
    c_right = (852, 90, 1656, 738)
    for c in (c_left, c_right):
        draw.rounded_rectangle(c, radius=16, fill=(255, 255, 255), outline=INK, width=3)

    # Build a true 3D Anastomosing Botanical/Gothic Vine Cage SDF (`6` primary trunks diverging into `12` helical
    # arching vines that bend in 3D space around a glowing amber glass cylinder and reconnect into an ogee crown!)
    def vine_cage_sdf(X, Y, Z):
        r_xy = np.hypot(X, Y)
        # Base ring (`Z in [0..14]`) & Crown ring (`Z in [156..168]`)
        base_ring = np.hypot(r_xy - 56.0, Z - 8.0) - 8.5
        crown_ring = np.hypot(r_xy - 36.0, Z - 160.0) - 7.5
        d = smin_poly(base_ring, crown_ring, 10.0)

        for k in range(6):
            th0 = k * (math.pi / 3.0)
            # Left-helical & right-helical diverging branches from `(56 cos th0, 56 sin th0, 10)`
            # bulging outward in 3D to `R = 72 mm` at `Z = 82` and reconnecting with neighbor at `th0 ± pi/3`!
            p_root = (56.0 * math.cos(th0), 56.0 * math.sin(th0), 10.0)
            for sign_twist in (-1.0, +1.0):
                th_mid = th0 + sign_twist * (math.pi / 6.0)
                th_top = th0 + sign_twist * (math.pi / 3.0)
                p_ctrl = (74.0 * math.cos(th_mid), 74.0 * math.sin(th_mid), 82.0)
                p_top = (36.0 * math.cos(th_top), 36.0 * math.sin(th_top), 158.0)
                rib = sdf_bezier_vine_3d(X, Y, Z, p_root, p_ctrl, p_top, r0=8.2, r1=7.0, steps=9)
                d = smin_poly(d, rib, 9.5)  # Smooth organic fillet (`R_node >= 0.6 * D`) so AR fibers flow!
        return d

    def inner_orb_sdf(X, Y, Z):
        # Inner surrounded stained-glass / warm lantern vessel (`R = 40 mm`) nested inside the 3D stone vine cage!
        d_cyl = np.maximum(np.hypot(X, Y) - 38.0, np.maximum(18.0 - Z, Z - 146.0))
        d_dome = np.sqrt(X * X + Y * Y + (Z - 146.0) ** 2) - 38.0
        return np.minimum(d_cyl, np.where(Z >= 146.0, d_dome, 1e5))

    bmin_v = np.array([-88.0, -88.0, -6.0], dtype=np.float32)
    bmax_v = np.array([+88.0, +88.0, 174.0], dtype=np.float32)

    # Panel Left: Finished 3D Branching Stone Vine Cage Surrounding Glowing Amber Glass Core
    im_vl = render_cel_inked_3d(
        776, 540,
        [
            {"sdf": vine_cage_sdf, "bmin": bmin_v, "bmax": bmax_v, "color": PART_COLORS["concrete"], "alpha": 1.0},
            {"sdf": inner_orb_sdf, "bmin": bmin_v, "bmax": bmax_v, "color": (0.98, 0.74, 0.16), "alpha": 0.90, "emissive": 0.45},
        ],
        eye=(-195.0, -210.0, 165.0),
        target=(0.0, 0.0, 84.0),
        ortho_half_h=106.0,
    )
    img.paste(im_vl, (c_left[0] + 14, c_left[1] + 74))
    draw_badge(draw, c_left[0] + 18, c_left[1] + 14, "A", "3D DIVERGING & RECONNECTING STONE VINE CAGE", "Genus g = 13 Space-Frame Wrapping 360° Around an Inner Illuminated Core (smin Fillet Nodes)", INK)
    draw_action_pill(draw, (c_left[0] + 402, c_left[1] + 618), "Smooth Node Fillets (k >= 0.6D) Let AR Glass Fibers Turn 3D Branches!", bg_rgb=(241, 245, 249), border_rgb=INK, text_rgb=INK)

    # Panel Right: Cutaway (`X > 0` clipped!) showing Bottom-Up U-Tube Siphon Pour + Deflating Hollow Silicone Bladder Core!
    def clip_front(fn):
        return lambda X, Y, Z: np.maximum(fn(X, Y, Z), -Y - 4.0)

    def outer_sil_petal(X, Y, Z):
        d_box = np.maximum(np.hypot(X, Y) - 82.0, np.maximum(-8.0 - Z, Z - 172.0))
        return np.maximum(sdf_diff(d_box, vine_cage_sdf(X, Y, Z), inner_orb_sdf(X, Y, Z) - 6.0), -Y - 4.0)

    def bladder_core_sil(X, Y, Z):
        d_out = inner_orb_sdf(X, Y, Z) - 6.0
        d_hollow = np.maximum(np.hypot(X, Y) - 24.0, np.maximum(-12.0 - Z, Z - 135.0))
        return np.maximum(sdf_diff(d_out, vine_cage_sdf(X, Y, Z), d_hollow), -Y - 4.0)

    def u_tube_sprue(X, Y, Z):
        # Exterior wide funnel (`X = -96`) down-sprue feeding bottom ring (`Z = 4`) for 100% bottom-up bubble-free rise!
        funnel = np.maximum(np.hypot(X + 96.0, Y) - (7.0 + np.maximum(0.0, Z - 155.0) * 0.75), np.maximum(155.0 - Z, Z - 182.0))
        down_pipe = sdf_cyl_z(X, Y, Z, -96.0, 0.0, 7.0, 2.0, 158.0)
        runner = sdf_box(X, Y, Z, -98.0, -54.0, -6.5, 6.5, 0.0, 12.0, r=3.0)
        return sdf_union(funnel, down_pipe, runner)

    bmin_m = np.array([-124.0, -90.0, -14.0], dtype=np.float32)
    bmax_m = np.array([+90.0, +90.0, 186.0], dtype=np.float32)
    im_vr = render_cel_inked_3d(
        776, 540,
        [
            {"sdf": clip_front(vine_cage_sdf), "bmin": bmin_m, "bmax": bmax_m, "color": PART_COLORS["concrete"], "alpha": 1.0},
            {"sdf": outer_sil_petal, "bmin": bmin_m, "bmax": bmax_m, "color": PART_COLORS["s_outer"], "alpha": 0.75},
            {"sdf": bladder_core_sil, "bmin": bmin_m, "bmax": bmax_m, "color": PART_COLORS["s_core"], "alpha": 0.88},
            {"sdf": u_tube_sprue, "bmin": bmin_m, "bmax": bmax_m, "color": (0.08, 0.68, 0.94), "alpha": 0.95},
        ],
        eye=(-45.0, -255.0, 130.0),
        target=(-14.0, 0.0, 84.0),
        ortho_half_h=112.0,
    )
    img.paste(im_vr, (c_right[0] + 14, c_right[1] + 74))
    draw_badge(draw, c_right[0] + 18, c_right[1] + 14, "B", "BOTTOM-UP U-TUBE SIPHON + DEFLATING BLADDER CORE", "Down-Sprue Fills Every Rejoining Branch From Below (0 Air Traps) + Hollow Core Collapses Inward", ACCENT_BLUE)
    draw_action_pill(draw, (c_right[0] + 225, c_right[1] + 618), "1. Pour Down Exterior U-Sprue →", bg_rgb=(224, 242, 254), border_rgb=ACCENT_BLUE, text_rgb=(7, 89, 133))
    draw_action_pill(draw, (c_right[0] + 575, c_right[1] + 618), "2. Rises Bottom-Up Through All Loops!", bg_rgb=(220, 252, 231), border_rgb=ACCENT_GREEN, text_rgb=(20, 83, 45))

    out2 = os.path.join(BRAIN_DIR, "v12_3d_vine_tracery_methodology_plate.png")
    img.save(out2, "PNG", optimize=True)
    print(f"Saved -> {out2}")


def main():
    fns, tb = make_opt2a_v3_r2_sdf_factories()
    render_four_upgrades_sheet(fns, tb)
    render_3d_vine_tracery_sheet()


if __name__ == "__main__":
    main()
