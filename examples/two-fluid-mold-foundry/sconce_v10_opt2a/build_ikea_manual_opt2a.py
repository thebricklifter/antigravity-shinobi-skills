#!/usr/bin/env python3
"""
Builds the IKEA / LEGO-Style Step-by-Step Visual Instruction Manual ("VÄLVA 2A")
for Option 2A (Front-3-Arch Deep-Vault Cast Concrete Solar Sconce):
  - True 3D Cel-Inked Technical Line-Art + Soft LEGO Part-Coloring rendered directly from
    the exact V11 Option 2A 3D CAD & Hardware SDFs (`1.5px` silhouette ink + crease lines!).
  - 6 Crisp High-Resolution Illustrated Pages (`1800 x 2400 px` portrait booklet):
      * Page 1: Cover, Visual Parts Map (`01`..`14` + Bolts/Supplies) & 3 `✓ / ✗` Golden Rules
      * Page 2: Steps 1–4 — Prep Master `01` & Pour Blue Outer Silicone (`Gen-1A`)
      * Page 3: Steps 5–8 — Pop Open w/ Press Tool `06` & Pour Green Core Silicone (`Gen-1B`)
      * Page 4: Steps 9–12 — Close Mold & Pour Matte-Black Concrete on `20°` Wedge `11` (`Gen-2`)
      * Page 5: Steps 13–16 — Easy Zero-Force Concrete Demold & Matte Stone Sealer
      * Page 6: Steps 17–19 — Stained Glass, Viewer-Left Solar Cord & Hang on Wall Cleat `14`!
  - Exports:
      1. Multi-page printable `00_IKEA_Style_Assembly_Manual_Option2A.pdf`
      2. Self-contained interactive flipbook `00B_Interactive_IKEA_Manual_Option2A.html`
      3. Individual high-res page PNGs (`page1..6`) for visual QA!
"""

import base64
import io
import math
import os
import sys
import textwrap
import time
import numpy as np
from scipy.ndimage import maximum_filter, minimum_filter
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)
BRAIN_DIR = os.path.join(REPO_ROOT, 'docs') if os.path.isdir(os.path.join(REPO_ROOT, 'docs')) else REPO_ROOT
SCRATCH_DIR = HERE
MAN_DIR = os.path.join(SCRATCH_DIR, "ikea_manual")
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

from cad_engine import sdf_box, sdf_cyl_x, sdf_cyl_y, sdf_cyl_z, sdf_union
from build_v10_opt2a_s_rank import make_opt2a_sdf_factories, make_rot
from render_v10_opt2a_analytical_plates import make_bed_aligned_transform, make_camera_rays, make_transformed_sdf, trace_single_solid
from render_exploded_turntable_and_indexing import make_hardware_sdfs


# ==============================================================================
# TYPOGRAPHY & COLOR PALETTE (AUTHENTIC NORDIC IKEA + LEGO PART COLORS)
# ==============================================================================
BG_PAGE = (250, 248, 243)       # Warm Nordic instruction paper
BG_CARD = (255, 255, 255)       # Crisp white step diagram box
BG_PARTS = (242, 238, 229)      # LEGO-style parts-needed callout strip
INK = (24, 26, 31)              # Technical pen ink
MUTED = (82, 88, 102)
ACCENT_RED = (225, 45, 57)      # Bold action arrow red
ACCENT_BLUE = (29, 112, 216)    # Fluid pour / secondary arrow blue
ACCENT_GREEN = (22, 163, 74)    # Checkmark DO green

# Distinct kid-friendly pastel colors matching every numbered part 01..14!
PART_COLORS = {
    "01": (0.94, 0.91, 0.84),         # 01 Master: Warm Cream
    "02": (0.92, 0.56, 0.34),         # 02 Outer Baseplate: Terracotta
    "03": (0.96, 0.67, 0.40),         # 03 Left Wing: Warm Apricot
    "04": (0.98, 0.72, 0.46),         # 04 Right Wing: Light Apricot
    "05": (0.44, 0.88, 0.62),         # 05 Ejector Plugs: Mint Green
    "06": (0.32, 0.82, 0.78),         # 06 Ejector Press Tool: Bright Teal
    "07": (0.98, 0.80, 0.28),         # 07 Gold Core Bridge: LEGO Yellow-Gold
    "08": (0.72, 0.58, 0.94),         # 08 Core Baseplate: Soft Violet
    "09": (0.80, 0.68, 0.97),         # 09 Core Left Wing: Pastel Lavender
    "10": (0.84, 0.73, 0.98),         # 10 Core Right Wing: Light Lavender
    "11": (0.58, 0.72, 0.86),         # 11 Tilt Wedge: Steel Periwinkle
    "12": (0.95, 0.97, 0.99),         # 12 White Cartridge: Crisp Snow
    "13": (0.90, 0.94, 0.98),         # 13 Keeper Cap: Ice White
    "14": (0.44, 0.83, 0.58),         # 14 Wall French Cleat: Sage Green
    "s_outer": (0.34, 0.78, 0.98),    # Blue Silicone #1A
    "s_core": (0.24, 0.86, 0.68),     # Seafoam Silicone #1B
    "concrete": (0.24, 0.27, 0.32),   # Matte Charcoal Concrete
    "bolt": (0.76, 0.82, 0.89),       # Stainless M6/M5 Bolts
    "cone": (0.99, 0.76, 0.16),       # 45-deg Alignment Cones
}


def font(size: int, bold: bool = False):
    cands = (
        [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Rounded MT Bold.ttf",
            "/System/Library/Fonts/HelveticaNeue.ttc",
        ]
        if bold
        else [
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ]
    )
    for p in cands:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


# ==============================================================================
# 3D CEL-INKED IKEA / LEGO ILLUSTRATION ENGINE
# ==============================================================================
def render_cel_inked_3d(
    w: int,
    h: int,
    objects,
    eye,
    target,
    up=(0.0, 0.0, 1.0),
    fov_deg=31.0,
    ortho_half_h=None,
    bg_rgb=(255, 255, 255),
    draw_table_grid=False,
):
    """
    Renders a 3D scene with crisp black IKEA technical-pen outlines (object silhouettes +
    depth jumps + surface-normal creases) and clean 2-tone LEGO pastel cel shading!
    """
    ro, rd = make_camera_rays(w, h, eye, target, up=up, fov_deg=fov_deg, ortho_half_h=ortho_half_h)
    N = ro.shape[0]

    bg_f = np.array(bg_rgb, dtype=np.float32) / 255.0
    canvas = np.broadcast_to(bg_f[None, :], (N, 3)).copy()
    best_t = np.full(N, 1e9, dtype=np.float32)
    obj_id = np.zeros(N, dtype=np.int32)
    surf_nrm = np.zeros((N, 3), dtype=np.float32)

    if draw_table_grid:
        dz = rd[:, 2]
        valid = dz < -1e-5
        tb = np.where(valid, -ro[:, 2] / np.where(valid, dz, -1.0), 1e9)
        bx = ro[:, 0] + rd[:, 0] * tb
        by = ro[:, 1] + rd[:, 1] * tb
        on_b = valid & (tb > 0.0) & (np.abs(bx) <= 145.0) & (np.abs(by) <= 125.0)
        ib = np.nonzero(on_b)[0]
        if ib.size > 0:
            g = (np.abs(((bx[ib] + 150.0) % 25.0) - 12.5) > 11.9) | (np.abs(((by[ib] + 150.0) % 25.0) - 12.5) > 11.9)
            c_b = np.broadcast_to(np.array([[0.955, 0.948, 0.932]], dtype=np.float32), (ib.size, 3)).copy()
            c_b[g] = np.array([0.87, 0.85, 0.81], dtype=np.float32)
            canvas[ib] = c_b

    # Camera-relative studio key light for bright, friendly cel-shaded faces
    eye_v = np.asarray(eye, dtype=np.float32)
    tgt_v = np.asarray(target, dtype=np.float32)
    fwd = tgt_v - eye_v
    fwd /= np.linalg.norm(fwd)
    up_v = np.asarray(up, dtype=np.float32)
    if abs(float(np.dot(fwd, up_v))) > 0.99:
        up_v = np.array([0.0, 1.0, 0.0], dtype=np.float32)
    right_v = np.cross(fwd, up_v)
    right_v /= np.linalg.norm(right_v)
    tup_v = np.cross(right_v, fwd)

    L_key = -0.42 * fwd + 0.48 * right_v + 0.76 * tup_v
    L_key /= np.linalg.norm(L_key)
    L_fill = -0.60 * fwd - 0.55 * right_v + 0.25 * tup_v
    L_fill /= np.linalg.norm(L_fill)

    def cel_shade(rgb_base, nrm_arr, rd_arr, emissive=0.0):
        # Use float64 dot products to avoid macOS Accelerate float32 AMX NaN/overflow patches!
        n64 = np.nan_to_num(nrm_arr.astype(np.float64), nan=0.0, posinf=0.0, neginf=0.0)
        r64 = np.nan_to_num(rd_arr.astype(np.float64), nan=0.0, posinf=0.0, neginf=0.0)
        flip = np.sum(n64 * r64, axis=1, keepdims=True) > 0.0
        Nn = np.where(flip, -n64, n64)
        dk = np.maximum(0.0, np.sum(Nn * L_key.astype(np.float64)[None, :], axis=1))
        df = np.maximum(0.0, np.sum(Nn * L_fill.astype(np.float64)[None, :], axis=1))
        raw_l = 0.44 + 0.44 * dk + 0.18 * df
        cel_l = np.where(raw_l > 0.82, 1.03, np.where(raw_l > 0.58, 0.89, 0.72))
        lit_f = (0.60 * cel_l + 0.40 * raw_l).astype(np.float32)
        base = np.asarray(rgb_base, dtype=np.float32)[None, :]
        col = base * lit_f[:, None]
        if emissive > 0.0:
            col = base * emissive + col * (1.0 - 0.65 * emissive)
        return np.clip(col, 0.0, 1.0)

    opaque = [(i + 1, o) for i, o in enumerate(objects) if o.get("alpha", 1.0) >= 0.99]
    trans = [(i + 101, o) for i, o in enumerate(objects) if o.get("alpha", 1.0) < 0.99]

    for oid, o in opaque:
        hit, th, nrm = trace_single_solid(ro, rd, o["sdf"], o["bmin"], o["bmax"], max_steps=130)
        closer = hit & (th < best_t)
        idx = np.nonzero(closer)[0]
        if idx.size > 0:
            best_t[idx] = th[idx]
            obj_id[idx] = oid
            surf_nrm[idx] = nrm[idx]
            canvas[idx] = cel_shade(o["color"], nrm[idx], rd[idx], emissive=o.get("emissive", 0.0))

    # Extract crisp technical-pen ink outlines on opaque geometry BEFORE transparent silicone overlay
    oid_2d = obj_id.reshape(h, w)
    t_2d = np.where(oid_2d > 0, best_t.reshape(h, w), 0.0)
    n_2d = np.nan_to_num(surf_nrm.reshape(h, w, 3).astype(np.float64), nan=0.0)
    n_len = np.linalg.norm(n_2d, axis=2)

    sil_edge = (maximum_filter(oid_2d, size=3) != minimum_filter(oid_2d, size=3))
    depth_jump = (oid_2d > 0) & (minimum_filter(oid_2d, size=3) > 0) & ((maximum_filter(t_2d, size=3) - minimum_filter(t_2d, size=3)) > 3.5)

    # Crease detection via horizontal & vertical normal dot product (only where both normals are valid unit vectors!)
    crease = np.zeros((h, w), dtype=bool)
    same_x = (oid_2d[:, :-1] > 0) & (oid_2d[:, :-1] == oid_2d[:, 1:]) & (n_len[:, :-1] > 0.5) & (n_len[:, 1:] > 0.5)
    dot_x = np.sum(n_2d[:, :-1] * n_2d[:, 1:], axis=2)
    cx_e = same_x & (dot_x < 0.82)
    crease[:, :-1] |= cx_e
    crease[:, 1:] |= cx_e

    same_y = (oid_2d[:-1, :] > 0) & (oid_2d[:-1] == oid_2d[1:, :]) & (n_len[:-1, :] > 0.5) & (n_len[1:, :] > 0.5)
    dot_y = np.sum(n_2d[:-1, :] * n_2d[1:, :], axis=2)
    cy_e = same_y & (dot_y < 0.82)
    crease[:-1, :] |= cy_e
    crease[1:, :] |= cy_e

    img_2d = canvas.reshape(h, w, 3)
    ink_col = np.array([0.10, 0.11, 0.14], dtype=np.float32)
    crease_col = np.array([0.20, 0.23, 0.28], dtype=np.float32)
    img_2d[crease] = img_2d[crease] * 0.28 + crease_col * 0.72
    bold_ink = sil_edge | depth_jump
    img_2d[bold_ink] = ink_col
    canvas = img_2d.reshape(N, 3)

    # Composite translucent silicone / glass with their own crisp silhouette ink!
    for tid, o in trans:
        hit, th, nrm = trace_single_solid(ro, rd, o["sdf"], o["bmin"], o["bmax"], max_steps=130)
        vis = hit & (th < best_t)
        idx = np.nonzero(vis)[0]
        if idx.size > 0:
            al = float(o["alpha"])
            sh = cel_shade(o["color"], nrm[idx], rd[idx], emissive=o.get("emissive", 0.0))
            canvas[idx] = canvas[idx] * (1.0 - al) + sh * al
            vis_2d = vis.reshape(h, w)
            tsil = maximum_filter(vis_2d, size=3) != minimum_filter(vis_2d, size=3)
            c2d = canvas.reshape(h, w, 3)
            c2d[tsil] = np.array([0.12, 0.24, 0.36], dtype=np.float32)
            canvas = c2d.reshape(N, 3)

    return Image.fromarray((np.clip(canvas.reshape(h, w, 3), 0.0, 1.0) * 255.0).astype(np.uint8))


# ==============================================================================
# VECTOR GRAPHIC PRIMITIVES (ARROWS, PART BADGES, LEGO CALLOUT PILLS, DO/DON'T)
# ==============================================================================
def draw_thick_arrow(draw: ImageDraw.ImageDraw, p0, p1, color=ACCENT_RED, width=7, head_len=20, head_w=13, dashed=False):
    x0, y0 = float(p0[0]), float(p0[1])
    x1, y1 = float(p1[0]), float(p1[1])
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    if ln < 4.0:
        return
    ux, uy = dx / ln, dy / ln
    px, py = -uy, ux

    sx1 = x1 - ux * (head_len * 0.75)
    sy1 = y1 - uy * (head_len * 0.75)

    # White halo for total legibility over 3D parts
    if not dashed:
        draw.line([(x0, y0), (sx1, sy1)], fill=(255, 255, 255), width=width + 5)
        draw.line([(x0, y0), (sx1, sy1)], fill=color, width=width)
    else:
        seg = 12.0
        n_seg = max(1, int((ln - head_len) / (seg * 1.8)))
        for k in range(n_seg):
            ta = k * seg * 1.8
            tb = min(ln - head_len * 0.8, ta + seg)
            if tb > ta:
                draw.line([(x0 + ux * ta, y0 + uy * ta), (x0 + ux * tb, y0 + uy * tb)], fill=color, width=max(3, width - 2))

    bx = x1 - ux * head_len
    by = y1 - uy * head_len
    tri_halo = [
        (x1 + ux * 3, y1 + uy * 3),
        (bx + px * (head_w + 3), by + py * (head_w + 3)),
        (bx - px * (head_w + 3), by - py * (head_w + 3)),
    ]
    tri = [(x1, y1), (bx + px * head_w, by + py * head_w), (bx - px * head_w, by - py * head_w)]
    draw.polygon(tri_halo, fill=(255, 255, 255))
    draw.polygon(tri, fill=color)


def draw_part_tag(draw: ImageDraw.ImageDraw, center_xy, label: str, target_xy=None, bg_rgb=(24, 26, 31), fg_rgb=(255, 255, 255)):
    cx, cy = int(center_xy[0]), int(center_xy[1])
    if target_xy is not None:
        tx, ty = int(target_xy[0]), int(target_xy[1])
        draw.line([(cx, cy), (tx, ty)], fill=(255, 255, 255), width=5)
        draw.line([(cx, cy), (tx, ty)], fill=INK, width=2)
        draw.ellipse([tx - 4, ty - 4, tx + 4, ty + 4], fill=INK, outline=(255, 255, 255), width=1)

    f_tag = font(16, bold=True)
    tw = int(draw.textlength(label, font=f_tag))
    rw = max(18, tw // 2 + 10)
    rh = 16
    draw.rounded_rectangle([cx - rw - 2, cy - rh - 2, cx + rw + 2, cy + rh + 2], radius=14, fill=(255, 255, 255))
    draw.rounded_rectangle([cx - rw, cy - rh, cx + rw, cy + rh], radius=12, fill=bg_rgb, outline=INK, width=2)
    draw.text((cx - tw // 2, cy - 10), label, fill=fg_rgb, font=f_tag)


def draw_check_badge(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int = 13):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ACCENT_GREEN)
    draw.line([(cx - 6, cy + 1), (cx - 1, cy + 6), (cx + 7, cy - 5)], fill=(255, 255, 255), width=3)


def draw_cross_badge(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int = 13):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ACCENT_RED)
    draw.line([(cx - 5, cy - 5), (cx + 5, cy + 5)], fill=(255, 255, 255), width=3)
    draw.line([(cx - 5, cy + 5), (cx + 5, cy - 5)], fill=(255, 255, 255), width=3)


def draw_action_pill(draw: ImageDraw.ImageDraw, xy, text: str, bg_rgb=(254, 243, 199), border_rgb=(217, 119, 6), text_rgb=(146, 64, 14)):
    cx, cy = int(xy[0]), int(xy[1])
    f_p = font(15, bold=True)
    tw = int(draw.textlength(text, font=f_p))
    pw = tw // 2 + 12
    ph = 15
    draw.rounded_rectangle([cx - pw, cy - ph, cx + pw, cy + ph], radius=8, fill=bg_rgb, outline=border_rgb, width=2)
    draw.text((cx - tw // 2, cy - 9), text, fill=text_rgb, font=f_p)


def draw_page_header(page: Image.Image, page_num: int, total_pages: int, chapter_tag: str, chapter_title: str):
    draw = ImageDraw.Draw(page)
    W, _ = page.size
    draw.rectangle([48, 36, W - 48, 134], fill=INK)
    # Iconic IKEA-style bold block logo on left + chapter title + page badge on right
    draw.rounded_rectangle([66, 52, 262, 118], radius=8, fill=(250, 204, 21))
    draw.text((82, 62), "VÄLVA 2A", fill=INK, font=font(34, bold=True))

    draw.text((286, 52), chapter_tag.upper(), fill=(250, 204, 21), font=font(15, bold=True))
    draw.text((286, 74), chapter_title, fill=(255, 255, 255), font=font(28, bold=True))

    pg_str = f"PAGE {page_num} / {total_pages}"
    f_pg = font(18, bold=True)
    pw = int(draw.textlength(pg_str, font=f_pg))
    draw.rounded_rectangle([W - 76 - pw - 24, 62, W - 68, 108], radius=8, fill=(55, 65, 81))
    draw.text((W - 76 - pw - 8, 73), pg_str, fill=(255, 255, 255), font=f_pg)


def draw_step_card(
    page: Image.Image,
    box_xywh,
    step_num: int,
    step_title: str,
    parts_needed: list,
    diagram_img: Image.Image,
    caption_lines: list,
    tip_text: str = None,
):
    """
    Renders a single LEGO / IKEA step card:
      - Giant black step number badge (`1`..`19`)
      - Cream LEGO "Parts Needed in This Step" strip (`[02] ×1`, `M6×35 ×8`, ...)
      - Crisp 3D Cel-Inked diagram (`diagram_img`)
      - 1–2 lines of dead-simple plain-English instruction at the bottom!
    """
    draw = ImageDraw.Draw(page)
    x, y, w, h = box_xywh
    draw.rounded_rectangle([x, y, x + w, y + h], radius=16, fill=BG_CARD, outline=INK, width=3)

    # Top LEGO header strip
    hdr_h = 84
    draw.rounded_rectangle([x + 3, y + 3, x + w - 3, y + hdr_h], radius=13, fill=BG_PARTS)
    draw.line([(x + 3, y + hdr_h), (x + w - 3, y + hdr_h)], fill=(208, 202, 190), width=2)

    # Giant Step Number Square
    draw.rounded_rectangle([x + 16, y + 14, x + 78, y + 72], radius=10, fill=INK)
    s_str = str(step_num)
    f_num = font(34, bold=True)
    nw = int(draw.textlength(s_str, font=f_num))
    draw.text((x + 47 - nw // 2, y + 23), s_str, fill=(255, 255, 255), font=f_num)

    # Step Title
    draw.text((x + 94, y + 14), step_title, fill=INK, font=font(22, bold=True))

    # LEGO Parts Needed Pills
    px = x + 94
    py = y + 46
    f_pill = font(14, bold=True)
    for p_lbl, p_bg in parts_needed:
        tw = int(draw.textlength(p_lbl, font=f_pill))
        rgb255 = tuple(int(round(c * 255)) for c in p_bg) if isinstance(p_bg[0], float) else p_bg
        # Contrast text color
        lum = 0.299 * rgb255[0] + 0.587 * rgb255[1] + 0.114 * rgb255[2]
        fg = INK if lum > 135 else (255, 255, 255)
        draw.rounded_rectangle([px, py, px + tw + 18, py + 26], radius=7, fill=rgb255, outline=INK, width=2)
        draw.text((px + 9, py + 5), p_lbl, fill=fg, font=f_pill)
        px += tw + 26

    # Paste 3D Cel-Inked Diagram
    dw, dh = diagram_img.size
    dx = x + (w - dw) // 2
    dy = y + hdr_h + 8
    page.paste(diagram_img, (dx, dy))

    # Bottom Plain-English Caption Area
    cap_y = y + h - (108 if tip_text else 86)
    draw.line([(x + 20, cap_y - 8), (x + w - 20, cap_y - 8)], fill=(229, 231, 235), width=2)
    f_cap = font(18, bold=False)
    for li, line in enumerate(caption_lines):
        draw.text((x + 22, cap_y + li * 25), line, fill=INK, font=f_cap)

    if tip_text:
        ty = y + h - 36
        draw.rounded_rectangle([x + 20, ty - 4, x + w - 20, y + h - 10], radius=6, fill=(239, 246, 255), outline=(147, 197, 253), width=1)
        draw.text((x + 30, ty), tip_text, fill=(30, 64, 175), font=font(15, bold=True))


# ==============================================================================
# MAIN MANUAL GENERATOR (6 PAGES, 1800 x 2400 PX PORTRAIT)
# ==============================================================================
def main():
    t0 = time.time()
    os.makedirs(MAN_DIR, exist_ok=True)

    fns, tb = make_opt2a_sdf_factories()
    hw_fns = make_hardware_sdfs()

    R_pour = make_rot(rx_deg=-90.0)       # Upright mold pour orientation (-Y_cad -> +Z_world)
    R_base_2a = make_rot(rx_deg=-90.0)
    R_left_down = make_rot(rx_deg=180.0) @ make_rot(ry_deg=90.0)
    R_right_down = make_rot(ry_deg=90.0)
    R_bridge_down = make_rot(rx_deg=90.0)
    R_wedge_flat = make_rot(rx_deg=-70.0)

    def pobj(key, dx=0.0, dy=0.0, dz=0.0, col_key="01", alpha=1.0, emissive=0.0, tilt_deg=0.0, cut_x0=False, z_fill_max=None):
        R_u = make_rot(rx_deg=-90.0 + tilt_deg)
        tw = np.array([dx, dz - 84.0, dy + 98.0], dtype=np.float32)
        if key in hw_fns:
            bf, bb = hw_fns[key]
        else:
            bf = fns[key]
            bb = tb.get(key, ((-118, 118), (-22, 112), (-14, 182)))

        def clip_fn(wx, wy, wz, lx, ly, lz):
            c = np.full_like(wx, -1e6)
            if cut_x0:
                c = np.maximum(c, wx)
            if z_fill_max is not None:
                c = np.maximum(c, wz - float(z_fill_max))
            return c

        use_clip = clip_fn if (cut_x0 or z_fill_max is not None) else None
        sdf_w, bmin, bmax = make_transformed_sdf(bf, bb, R_u, tw, clip_fn=use_clip)
        rgb = PART_COLORS[col_key] if isinstance(col_key, str) else col_key
        return {"sdf": sdf_w, "bmin": bmin, "bmax": bmax, "color": rgb, "alpha": alpha, "emissive": emissive}

    def sconce_wobj(key, dx=0.0, dy=0.0, dz=0.0, col_key="concrete", alpha=1.0, emissive=0.0):
        bf = fns[key]
        bb = tb.get(key, ((-109, 109), (-4, 101), (-3, 171)))
        sdf_w, bmin, bmax = make_transformed_sdf(bf, bb, None, np.array([dx, dy, dz], dtype=np.float32))
        rgb = PART_COLORS[col_key] if isinstance(col_key, str) else col_key
        return {"sdf": sdf_w, "bmin": bmin, "bmax": bmax, "color": rgb, "alpha": alpha, "emissive": emissive}

    def bed_thumb(key, R_m, col_key, w=196, h=136):
        Rb, tw = make_bed_aligned_transform(fns[key], tb[key], R_m)
        sdf_w, bmin, bmax = make_transformed_sdf(fns[key], tb[key], Rb, tw)
        zc = max(18.0, float(0.45 * bmax[2]))
        return render_cel_inked_3d(
            w,
            h,
            [{"sdf": sdf_w, "bmin": bmin, "bmax": bmax, "color": PART_COLORS[col_key]}],
            eye=(200.0, -225.0, zc + 155.0),
            target=(0.0, -2.0, zc * 0.68),
            fov_deg=34.0,
            bg_rgb=(255, 255, 255),
        )

    W_PG, H_PG = 1800, 2400
    TOTAL_PAGES = 6
    pages = []

    # ==========================================================================
    # PAGE 1: COVER, VISUAL PARTS INVENTORY (`01`..`14`) & 3 GOLDEN RULES
    # ==========================================================================
    print("Rendering IKEA Manual Page 1/6: Cover, Parts Inventory & Golden Rules...")
    p1 = Image.new("RGB", (W_PG, H_PG), BG_PAGE)
    draw_page_header(p1, 1, TOTAL_PAGES, "START HERE · CHECK YOUR PARTS & RULES", "LEGO-Simple Casting & Assembly Guide")
    d1 = ImageDraw.Draw(p1)

    # Top Hero Card: Finished Sconce Ink Illustration + Quick Roadmap
    d1.rounded_rectangle([48, 156, W_PG - 48, 636], radius=16, fill=BG_CARD, outline=INK, width=3)

    # DC Cord on Viewer-Left (+X = +58)
    def dc_cord(X, Y, Z):
        rp = np.hypot(X - 58.0, Y - 28.0) - 6.8
        rw = np.hypot(X - 58.0, Y - 28.0) - 2.4
        return np.minimum(np.maximum(rp, np.maximum(-12.0 - Z, Z - 6.0)), np.maximum(rw, np.maximum(-52.0 - Z, Z + 10.0)))

    hero_img = render_cel_inked_3d(
        680,
        452,
        [
            sconce_wobj("concrete_shell", col_key="concrete"),
            sconce_wobj("cartridge", col_key="12", emissive=0.35),
            sconce_wobj("glass_cyan", col_key=(0.12, 0.90, 1.0), alpha=0.92, emissive=0.80),
            sconce_wobj("glass_yellow", col_key=(1.0, 0.90, 0.24), alpha=0.92, emissive=0.80),
            sconce_wobj("glass_magenta", col_key=(0.98, 0.34, 0.94), alpha=0.92, emissive=0.80),
            {"sdf": dc_cord, "bmin": np.array([48, 18, -54], dtype=np.float32), "bmax": np.array([68, 38, 8], dtype=np.float32), "color": (0.14, 0.16, 0.20)},
        ],
        eye=(+255.0, +355.0, +116.0),
        target=(+6.0, 42.0, 64.0),
        fov_deg=32.0,
    )
    dh = ImageDraw.Draw(hero_img)
    draw_action_pill(dh, (152, 420), "LEFT SIDE = Solar Barrel Cord!", bg_rgb=(219, 234, 254), border_rgb=ACCENT_BLUE, text_rgb=(30, 58, 138))
    draw_action_pill(dh, (505, 420), "RIGHT SIDE = M5 Lock Screw", bg_rgb=(243, 244, 246), border_rgb=INK, text_rgb=INK)
    p1.paste(hero_img, (64, 170))

    # Right side of Hero Card: The 4-Stage Big Picture (Like LEGO Bag 1, 2, 3, 4!)
    bx0 = 770
    d1.text((bx0, 180), "HOW IT WORKS (4 EASY BAGS — JUST LIKE LEGOS!)", fill=INK, font=font(25, bold=True))
    bags = [
        ("BAG 1", "Parts 01 – 06", "Build the Orange Box around Cream Master 01 & pour BLUE Outer Rubber.", PART_COLORS["s_outer"]),
        ("BAG 2", "Parts 07 – 10", "Build the Purple Box around Gold Core 07 & pour GREEN Inner Rubber.", PART_COLORS["s_core"]),
        ("BAG 3", "Reuse 02–05, 07 + 11", "Snap Blue + Green Rubbers together on Wedge 11 & pour BLACK Concrete!", PART_COLORS["concrete"]),
        ("BAG 4", "Parts 12 – 14", "Pop in the 3 Stained-Glass Panes + LED Strip & hang on Wall Cleat 14!", PART_COLORS["14"]),
    ]
    for bi, (b_tag, b_pts, b_desc, b_col) in enumerate(bags):
        by = 232 + bi * 94
        c255 = tuple(int(round(c * 255)) for c in b_col)
        lum = 0.299 * c255[0] + 0.587 * c255[1] + 0.114 * c255[2]
        fg = INK if lum > 135 else (255, 255, 255)
        d1.rounded_rectangle([bx0, by, W_PG - 74, by + 80], radius=12, fill=BG_PARTS, outline=(205, 200, 190), width=2)
        d1.rounded_rectangle([bx0 + 12, by + 12, bx0 + 132, by + 68], radius=8, fill=c255, outline=INK, width=2)
        d1.text((bx0 + 28, by + 26), b_tag, fill=fg, font=font(22, bold=True))
        d1.text((bx0 + 150, by + 13), b_pts, fill=INK, font=font(19, bold=True))
        d1.text((bx0 + 150, by + 42), b_desc, fill=MUTED, font=font(17, bold=False))

    # Middle Section: Visual Grid of All 14 Printed Parts (7 cols x 2 rows!)
    d1.rounded_rectangle([48, 658, W_PG - 48, 1390], radius=16, fill=BG_CARD, outline=INK, width=3)
    d1.text((74, 676), "ALL 14 PRINTED PARTS IN YOUR DESKTOP FOLDER (PRINT IN ORDER 01 → 14!)", fill=INK, font=font(24, bold=True))
    d1.text((74, 708), "Parts 01–11 print in PLA with ZERO Supports!  ·  Parts 12–14 print in White PETG/ASA while your concrete cures.", fill=MUTED, font=font(17, bold=False))

    part_cards = [
        ("01", "positive_master", R_bridge_down, "Master", "×1 PLA"),
        ("02", "jacket_base", R_base_2a, "Outer Base", "×1 PLA"),
        ("03", "jacket_left", R_left_down, "Outer Left", "×1 PLA"),
        ("04", "jacket_right", R_right_down, "Outer Right", "×1 PLA"),
        ("05", "ejector_plugs", R_bridge_down, "Floor Plugs", "×2 PLA"),
        ("06", "ejector_press_tool", R_base_2a, "Press Tool", "×1 PLA"),
        ("07", "k_rigid", R_bridge_down, "Gold Core", "×1 PLA"),
        ("08", "boot_base", R_base_2a, "Core Base", "×1 PLA"),
        ("09", "boot_cup_left", R_left_down, "Core Left", "×1 PLA"),
        ("10", "boot_cup_right", R_right_down, "Core Right", "×1 PLA"),
        ("11", "tilt_wedge", R_wedge_flat, "20° Wedge", "×1 PLA"),
        ("12", "cartridge", R_bridge_down, "Cartridge", "×1 PETG"),
        ("13", "keeper_cap", make_rot(rx_deg=180.0), "Glass Cap", "×1 PETG"),
        ("14", "french_cleat", R_bridge_down, "Wall Cleat", "×1 PETG"),
    ]
    cw, ch = 224, 290
    for idx, (pnum, pkey, prm, pname, pqty) in enumerate(part_cards):
        r, c = divmod(idx, 7)
        cx = 72 + c * (cw + 16)
        cy = 748 + r * (ch + 20)
        d1.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=12, fill=(252, 251, 248), outline=(209, 213, 219), width=2)
        th_im = bed_thumb(pkey, prm, pnum, w=cw - 12, h=172)
        p1.paste(th_im, (cx + 6, cy + 44))
        c255 = tuple(int(round(v * 255)) for v in PART_COLORS[pnum])
        lum = 0.299 * c255[0] + 0.587 * c255[1] + 0.114 * c255[2]
        fg = INK if lum > 135 else (255, 255, 255)
        d1.rounded_rectangle([cx + 10, cy + 10, cx + 66, cy + 40], radius=7, fill=c255, outline=INK, width=2)
        d1.text((cx + 23, cy + 15), pnum, fill=fg, font=font(18, bold=True))
        d1.text((cx + 76, cy + 15), pqty, fill=MUTED, font=font(16, bold=True))
        d1.text((cx + 14, cy + 226), f"Print {pnum}: {pname}", fill=INK, font=font(17, bold=True))
        sup_txt = "Supports: Build Plate" if pnum == "12" else "Supports: NONE"
        d1.text((cx + 14, cy + 252), sup_txt, fill=(ACCENT_BLUE if pnum == "12" else ACCENT_GREEN), font=font(14, bold=True))

    # Hardware & Supplies Strip
    d1.rounded_rectangle([48, 1412, W_PG - 48, 1796], radius=16, fill=BG_CARD, outline=INK, width=3)
    d1.text((74, 1432), "BOLTS, TOOLS & SUPPLIES CHECKLIST (GRAB THESE BEFORE YOU START)", fill=INK, font=font(24, bold=True))
    hw_cols = [
        ("BOLTS & SCREWS", [
            "• 8×   M6 × 25 mm Bolts (4 top saddle)",
            "• 16×  M6 × 35 mm Bolts (8 base + seam)",
            "• 24×  M6 Hex Nuts + 24× M6 Washers",
            "• 2×   M6 × 50 mm Long Bolts (jack-out)",
            "• 1×   M5 × 16 mm Stainless + Washer",
            "• 2×   #8 × 1-1/2\" Wall Screws + 10mm Wrench",
        ]),
        ("SURFACE PREP & MOLD RUBBER", [
            "• Rust-Oleum Gray Filler Primer spray",
            "• 220-grit & 400-grit Wet/Dry Sandpaper",
            "• Mann Ease Release 200 spray",
            "• 100% NITRILE Gloves (NO Latex!)",
            "• 2.0 kg Shore 25A–30A Platinum Silicone",
            "  (1,240 g Blue Outer + 730 g Green Core)",
        ]),
        ("CONCRETE, GLASS & WEATHER SEAL", [
            "• 2,575 g White GFRC Premix + Superplasticizer",
            "• 155 g Black Iron Oxide + 48 g AR Glass Fiber",
            "• Miracle Sealants 511 Impregnator",
            "• GE Advanced Silicone 2 Clear (glass caulk)",
            "• XFasten 1\" Self-Fusing Silicone Tape",
            "• 3× Glass Panes (2.00\"×3.54\") + COB LED",
        ]),
    ]
    for hi, (htitle, hitems) in enumerate(hw_cols):
        hx = 74 + hi * 556
        d1.rounded_rectangle([hx, 1480, hx + 532, 1774], radius=12, fill=BG_PARTS, outline=(209, 203, 191), width=2)
        d1.text((hx + 18, 1496), htitle, fill=INK, font=font(19, bold=True))
        for ii, itxt in enumerate(hitems):
            d1.text((hx + 18, 1534 + ii * 37), itxt, fill=INK, font=font(17, bold=False))

    # Bottom: THE 3 GOLDEN IKEA DO / DON'T CARDS!
    d1.rounded_rectangle([48, 1818, W_PG - 48, 2356], radius=16, fill=BG_CARD, outline=INK, width=3)
    d1.text((74, 1838), "THE 3 GOLDEN RULES (READ IN 15 SECONDS — PREVENTS EVERY MISTAKE!)", fill=INK, font=font(24, bold=True))
    rules = [
        (
            "RULE 1 · SILICONE SAFETY",
            "WEAR NITRILE GLOVES ONLY",
            "NO Latex Gloves! Keep GE Caulk Tube in Another Room!",
            "Latex rubber and caulk fumes stop liquid mold silicone from hardening (leaves sticky goo).",
        ),
        (
            "RULE 2 · SLICER CHECK",
            "PRINT 01–11 WITH 0 SUPPORTS",
            "Set Skirt Loops = 0 on Wide Parts (01, 02, 07, 08)!",
            "Every mold piece is pre-rotated flat on Z = 0 to print cleanly overnight on your Prusa MK3.",
        ),
        (
            "RULE 3 · CONCRETE SECRET",
            "USE PLASTICIZER + 20° WEDGE",
            "NEVER Add Extra Water to Make Concrete Runny!",
            "Extra water causes air pinholes and chalky stone. Let plasticizer + vibration make it creamy!",
        ),
    ]
    for ri, (rtag, rdo, rdont, rwhy) in enumerate(rules):
        rx = 74 + ri * 556
        ry = 1892
        d1.rounded_rectangle([rx, ry, rx + 532, 2330], radius=14, fill=(252, 251, 248), outline=INK, width=2)
        d1.rounded_rectangle([rx + 16, ry + 16, rx + 516, ry + 62], radius=8, fill=INK)
        d1.text((rx + 28, ry + 27), rtag, fill=(250, 204, 21), font=font(19, bold=True))

        d1.rounded_rectangle([rx + 16, ry + 80, rx + 516, ry + 158], radius=10, fill=(220, 252, 231), outline=ACCENT_GREEN, width=2)
        draw_check_badge(d1, rx + 40, ry + 119, r=14)
        d1.text((rx + 64, ry + 107), rdo, fill=(20, 83, 45), font=font(19, bold=True))

        d1.rounded_rectangle([rx + 16, ry + 174, rx + 516, ry + 266], radius=10, fill=(254, 226, 226), outline=ACCENT_RED, width=2)
        draw_cross_badge(d1, rx + 40, ry + 218, r=14)
        dont_lines = textwrap.wrap(rdont, width=33)[:2]
        for dli, dline in enumerate(dont_lines):
            d1.text((rx + 64, ry + 192 + dli * 27), dline, fill=(153, 27, 27), font=font(18, bold=True))

        why_lines = textwrap.wrap(rwhy, width=46)[:3]
        for wli, wline in enumerate(why_lines):
            d1.text((rx + 22, ry + 284 + wli * 25), wline, fill=MUTED, font=font(16, bold=False))

    pages.append(p1)

    # ==========================================================================
    # HELPER FOR 2x2 STEP PAGES (PAGES 2..6): CARD SIZE = 836 x 1076 PX!
    # ==========================================================================
    CW, CH = 836, 1076
    DW, DH = 804, 862
    GRID_POS = [
        (48, 158),
        (916, 158),
        (48, 1266),
        (916, 1266),
    ]

    # ==========================================================================
    # PAGE 2: BAG 1 — PREP MASTER 01 & POUR BLUE OUTER SILICONE (STEPS 1–4)
    # ==========================================================================
    print("Rendering IKEA Manual Page 2/6: Steps 1–4 (Outer Blue Silicone Mold)...")
    p2 = Image.new("RGB", (W_PG, H_PG), BG_PAGE)
    draw_page_header(p2, 2, TOTAL_PAGES, "BAG 1 · OUTER BLUE SILICONE MOLD (PARTS 01–05)", "Prep Master 01 & Pour Outer Rubber Liner")

    # Step 1: Prep Master 01 (shown ARCHES-UP just like it comes off the printer so you see the vault & 3 arches you sand!)
    Rb_m1, tw_m1 = make_bed_aligned_transform(fns["positive_master"], tb["positive_master"], R_bridge_down)
    sdf_m1, bmin_m1, bmax_m1 = make_transformed_sdf(fns["positive_master"], tb["positive_master"], Rb_m1, tw_m1)
    im_s1 = render_cel_inked_3d(
        DW,
        DH,
        [{"sdf": sdf_m1, "bmin": bmin_m1, "bmax": bmax_m1, "color": PART_COLORS["01"]}],
        eye=(265, -315, 255),
        target=(0, 0, 56),
        fov_deg=31.0,
        draw_table_grid=True,
    )
    ds1 = ImageDraw.Draw(im_s1)
    draw_part_tag(ds1, (155, 265), "01 Master", target_xy=(265, 365), bg_rgb=INK)
    draw_action_pill(ds1, (535, 92), "1. Spray 2 Light Coats Gray Filler Primer", bg_rgb=(243, 244, 246), border_rgb=INK, text_rgb=INK)
    draw_action_pill(ds1, (535, 140), "2. Wet-Sand Vault & Arches w/ 400-Grit", bg_rgb=(219, 234, 254), border_rgb=ACCENT_BLUE, text_rgb=(30, 58, 138))
    draw_action_pill(ds1, (535, 188), "3. Mist Lightly w/ Ease Release 200", bg_rgb=(220, 252, 231), border_rgb=ACCENT_GREEN, text_rgb=(20, 83, 45))
    draw_step_card(
        p2,
        (*GRID_POS[0], CW, CH),
        1,
        "Smooth Master 01 (Erases Layer Lines)",
        [("01 ×1", PART_COLORS["01"]), ("400 Sandpaper", (229, 231, 235)), ("Release Spray", (220, 252, 231))],
        im_s1,
        [
            "Mist 2 light coats of Rust-Oleum Filler Primer onto Master 01. Once dry,",
            "wet-sand with 400-grit paper until silky matte, then mist Ease Release 200.",
        ],
        tip_text="PRO TIP: Stop at 400-grit! Polishing shiny makes concrete look like plastic.",
    )

    # Step 2: Plug Floor 05 into 02 + Bolt Wings 03 & 04
    im_s2 = render_cel_inked_3d(
        DW,
        DH,
        [
            pobj("jacket_base", 0, -48, 0, "02"),
            pobj("base_cones_1a", 0, -48, 0, "cone"),
            pobj("ejector_plugs", 0, -8, 0, "05"),
            pobj("jacket_left", -68, 0, 0, "03"),
            pobj("jacket_right", +68, 0, 0, "04"),
            pobj("bolts_base_1a", 0, -86, 0, "bolt"),
            pobj("bolts_seam_1a", -102, 0, 0, "bolt"),
        ],
        eye=(410, -470, 315),
        target=(0, 0, 48),
        fov_deg=33.0,
    )
    ds2 = ImageDraw.Draw(im_s2)
    draw_thick_arrow(ds2, (382, 492), (382, 565), ACCENT_RED)
    draw_thick_arrow(ds2, (165, 390), (255, 425), ACCENT_RED)
    draw_thick_arrow(ds2, (645, 355), (555, 395), ACCENT_RED)
    draw_part_tag(ds2, (395, 462), "05 ×2", target_xy=(385, 515), bg_rgb=(22, 163, 74))
    draw_part_tag(ds2, (525, 655), "02", target_xy=(445, 615))
    draw_part_tag(ds2, (135, 285), "03", target_xy=(215, 335))
    draw_part_tag(ds2, (665, 255), "04", target_xy=(585, 310))
    draw_action_pill(ds2, (400, 88), "Wide Lip of Plugs 05 Faces UP Inside Box!")
    draw_step_card(
        p2,
        (*GRID_POS[1], CW, CH),
        2,
        "Seat Floor Plugs 05 & Bolt Orange Box",
        [("02 ×1", PART_COLORS["02"]), ("05 ×2", PART_COLORS["05"]), ("03+04", PART_COLORS["03"]), ("M6×35 ×8", PART_COLORS["bolt"])],
        im_s2,
        [
            "Drop both green plugs 05 into Baseplate 02 (wide lip inside!). Click Wings",
            "03 & 04 onto the 4 gold corner cones and tighten 8× M6×35 bolts + nuts.",
        ],
    )

    # Step 3: Lock Master 01 onto Saddle Cones
    im_s3 = render_cel_inked_3d(
        DW,
        DH,
        [
            pobj("jacket_base", 0, 0, 0, "02"),
            pobj("ejector_plugs", 0, 0, 0, "05"),
            pobj("jacket_left", 0, 0, 0, "03"),
            pobj("jacket_right", 0, 0, 0, "04"),
            pobj("positive_master", 0, +88, 0, "01"),
            pobj("saddle_nibs", 0, +88, 0, "cone"),
            pobj("bolts_saddle", 0, +132, 0, "bolt"),
        ],
        eye=(410, -455, 335),
        target=(0, 0, 92),
        fov_deg=33.0,
    )
    ds3 = ImageDraw.Draw(im_s3)
    draw_thick_arrow(ds3, (235, 185), (235, 315), ACCENT_RED)
    draw_thick_arrow(ds3, (580, 185), (580, 315), ACCENT_RED)
    draw_part_tag(ds3, (405, 195), "01", target_xy=(405, 265))
    draw_action_pill(ds3, (402, 76), "CLICK! 4 Gold Cones Self-Center Master 01!", bg_rgb=(254, 243, 199), border_rgb=(217, 119, 6), text_rgb=(146, 64, 14))
    draw_step_card(
        p2,
        (*GRID_POS[2], CW, CH),
        3,
        "Drop Master 01 In & Bolt Saddle Towers",
        [("01 ×1", PART_COLORS["01"]), ("M6×25 ×4", PART_COLORS["bolt"]), ("M6 Nut ×4", PART_COLORS["bolt"])],
        im_s3,
        [
            "Lower Master 01 upside-down into the Orange Box until its 4 cones click",
            "into the side U-cradles. Slip 4× M6 nuts into side slots & tighten 4× M6×25!",
        ],
        tip_text="WHY BOLT IT? Liquid silicone pushes up with 6 lbs of float — bolts hold 01 rock-steady!",
    )

    # Step 4: Pour Blue Silicone #1A (Cross-section X=0 showing 3 chimneys!)
    im_s4 = render_cel_inked_3d(
        DW,
        DH,
        [
            pobj("jacket_base", 0, 0, 0, "02", cut_x0=True),
            pobj("ejector_plugs", 0, 0, 0, "05", cut_x0=True),
            pobj("jacket_left", 0, 0, 0, "03", cut_x0=True),
            pobj("positive_master", 0, 0, 0, "01", cut_x0=True),
            pobj("s_outer", 0, 0, 0, "s_outer", alpha=0.82, cut_x0=True, z_fill_max=92.0),
        ],
        eye=(295, -245, 145),
        target=(-18, -4, 54),
        fov_deg=34.0,
    )
    ds4 = ImageDraw.Draw(im_s4)
    draw_thick_arrow(ds4, (245, 95), (295, 255), ACCENT_BLUE, width=8)
    draw_thick_arrow(ds4, (425, 365), (425, 185), ACCENT_BLUE, width=6, dashed=True)
    draw_action_pill(ds4, (235, 65), "Pour 1,240 g Silicone Down Corner", bg_rgb=(219, 234, 254), border_rgb=ACCENT_BLUE, text_rgb=(30, 58, 138))
    draw_action_pill(ds4, (535, 150), "Air Escapes Out 3 Round Vent Holes!", bg_rgb=(220, 252, 231), border_rgb=ACCENT_GREEN, text_rgb=(20, 83, 45))
    draw_step_card(
        p2,
        (*GRID_POS[3], CW, CH),
        4,
        "Pour Blue Outer Silicone (1,240 g Total)",
        [("620g A + 620g B", PART_COLORS["s_outer"]), ("Nitrile Gloves!", (220, 252, 231))],
        im_s4,
        [
            "Wearing NITRILE gloves, mix 620 g Part A + 620 g Part B silicone. Pour a",
            "thin ribbon down one corner until rubber rises out all 3 vent holes. Cure 8h!",
        ],
    )

    pages.append(p2)

    # ==========================================================================
    # PAGE 3: POP OPEN OUTER MOLD (TOOL 06) & POUR GREEN CORE BOOT (STEPS 5–8)
    # ==========================================================================
    print("Rendering IKEA Manual Page 3/6: Steps 5–8 (Ejector Press & Inner Core Silicone)...")
    p3 = Image.new("RGB", (W_PG, H_PG), BG_PAGE)
    draw_page_header(p3, 3, TOTAL_PAGES, "BAG 2 · EJECTOR PRESS & GREEN INNER CORE MOLD (PARTS 06–10)", "Pop Out Blue Liner, Then Cast Green Inner Boot")

    # Step 5: Pop Floor Plugs with Press Tool 06 & Peel S_outer!
    im_s5 = render_cel_inked_3d(
        DW,
        DH,
        [
            pobj("ejector_press_tool", 0, -52, 0, "06"),
            pobj("jacket_base", 0, -18, 0, "02"),
            pobj("ejector_plugs", 0, +16, 0, "05"),
            pobj("jacket_left", -72, +48, 0, "03"),
            pobj("jacket_right", +72, +48, 0, "04"),
            pobj("s_outer", 0, +58, 0, "s_outer", alpha=0.80),
        ],
        eye=(385, -435, 265),
        target=(0, 0, 56),
        fov_deg=34.0,
    )
    ds5 = ImageDraw.Draw(im_s5)
    draw_thick_arrow(ds5, (402, 540), (402, 455), ACCENT_RED, width=8)
    draw_thick_arrow(ds5, (235, 360), (135, 320), ACCENT_RED)
    draw_thick_arrow(ds5, (575, 325), (675, 285), ACCENT_RED)
    draw_part_tag(ds5, (402, 688), "06 Press Stand", target_xy=(402, 625), bg_rgb=(13, 148, 136))
    draw_part_tag(ds5, (245, 585), "02", target_xy=(310, 555))
    draw_part_tag(ds5, (402, 235), "Blue S_outer", target_xy=(402, 310), bg_rgb=(2, 132, 199))
    draw_action_pill(ds5, (402, 74), "PUSH DOWN ON 06 → Both Green Plugs POP UP!")
    draw_step_card(
        p3,
        (*GRID_POS[0], CW, CH),
        5,
        "Pop Plugs on Tool 06 & Peel Blue Rubber",
        [("06 Press Tool", PART_COLORS["06"]), ("Scissors", (229, 231, 235))],
        im_s5,
        [
            "Unbolt all 12 bolts. Set Baseplate 02 onto Teal Press Tool 06 and press",
            "down — both plugs 05 pop out! Slide wings apart, peel Blue Rubber & snip 3 nubs.",
        ],
    )

    # Step 6: Bolt Purple Core Box 08 + 09 + 10
    im_s6 = render_cel_inked_3d(
        DW,
        DH,
        [
            pobj("boot_base", 0, -48, 0, "08"),
            pobj("boot_cup_left", -64, 0, 0, "09"),
            pobj("boot_cup_right", +64, 0, 0, "10"),
            pobj("bolts_seam_1a", -96, +18, 0, "bolt"),
        ],
        eye=(385, -435, 290),
        target=(0, 0, 52),
        fov_deg=32.0,
    )
    ds6 = ImageDraw.Draw(im_s6)
    draw_thick_arrow(ds6, (175, 380), (265, 415), ACCENT_RED)
    draw_thick_arrow(ds6, (635, 340), (545, 380), ACCENT_RED)
    draw_part_tag(ds6, (495, 645), "08 Sealed Base", target_xy=(425, 595), bg_rgb=(109, 40, 217))
    draw_part_tag(ds6, (145, 265), "09", target_xy=(225, 325), bg_rgb=(109, 40, 217))
    draw_part_tag(ds6, (655, 245), "10", target_xy=(575, 305), bg_rgb=(109, 40, 217))
    draw_step_card(
        p3,
        (*GRID_POS[1], CW, CH),
        6,
        "Bolt Purple Core Box (08 + 09 + 10)",
        [("08 ×1", PART_COLORS["08"]), ("09+10", PART_COLORS["09"]), ("M6×35 ×8", PART_COLORS["bolt"])],
        im_s6,
        [
            "Mist release spray inside 08, 09, 10. Click Purple Wings 09 & 10 onto",
            "Baseplate 08's 4 corner cones and tighten 8× M6×35 bolts + nuts.",
        ],
    )

    # Step 7: Lock Gold Core 07 Inside Purple Box
    im_s7 = render_cel_inked_3d(
        DW,
        DH,
        [
            pobj("boot_base", 0, 0, 0, "08"),
            pobj("boot_cup_left", 0, 0, 0, "09"),
            pobj("boot_cup_right", 0, 0, 0, "10"),
            pobj("k_rigid", 0, +82, 0, "07"),
            pobj("saddle_nibs", 0, +82, 0, "cone"),
            pobj("bolts_saddle", 0, +126, 0, "bolt"),
        ],
        eye=(385, -430, 315),
        target=(0, 0, 88),
        fov_deg=32.0,
    )
    ds7 = ImageDraw.Draw(im_s7)
    draw_thick_arrow(ds7, (240, 185), (240, 315), ACCENT_RED)
    draw_thick_arrow(ds7, (565, 185), (565, 315), ACCENT_RED)
    draw_part_tag(ds7, (402, 205), "07 Gold Core", target_xy=(402, 275), bg_rgb=(180, 83, 9))
    draw_action_pill(ds7, (402, 76), "Put a Piece of Tape Over Center 8mm Hole!")
    draw_step_card(
        p3,
        (*GRID_POS[2], CW, CH),
        7,
        "Drop Gold Core 07 In & Bolt Down",
        [("07 ×1", PART_COLORS["07"]), ("M6×25 ×4", PART_COLORS["bolt"]), ("1\" Tape", (254, 243, 199))],
        im_s7,
        [
            "Stick a small square of tape over the bottom of 07's center air hole. Lower",
            "Gold Core 07 onto the 4 top cones and tighten 4× M6×25 bolts + nuts.",
        ],
        tip_text="NOTE: Do NOT spray release on Gold Core 07 — we want Green Rubber to hug 07!",
    )

    # Step 8: Pour Green Core Silicone #1B (730 g)
    im_s8 = render_cel_inked_3d(
        DW,
        DH,
        [
            pobj("boot_base", 0, 0, 0, "08", cut_x0=True),
            pobj("boot_cup_left", 0, 0, 0, "09", cut_x0=True),
            pobj("k_rigid", 0, 0, 0, "07", cut_x0=True),
            pobj("s_core", 0, 0, 0, "s_core", alpha=0.84, cut_x0=True, z_fill_max=96.0),
        ],
        eye=(285, -235, 145),
        target=(-16, 0, 62),
        fov_deg=34.0,
    )
    ds8 = ImageDraw.Draw(im_s8)
    draw_thick_arrow(ds8, (250, 95), (305, 255), ACCENT_BLUE, width=8)
    draw_action_pill(ds8, (265, 65), "Pour 730 g Green Silicone Into Open Bay", bg_rgb=(209, 250, 229), border_rgb=ACCENT_GREEN, text_rgb=(20, 83, 45))
    draw_action_pill(ds8, (475, 785), "After Cure: Remove 08, 09, 10 — KEEP Rubber on 07!")
    draw_step_card(
        p3,
        (*GRID_POS[3], CW, CH),
        8,
        "Pour Green Core Boot (730 g) & Strip Box",
        [("365g A + 365g B", PART_COLORS["s_core"]), ("Keep on 07!", PART_COLORS["07"])],
        im_s8,
        [
            "Mix 365 g Part A + 365 g Part B silicone and pour into the open side bay",
            "up to the rim. After 8h cure, unbolt 08, 09, 10 — leave rubber seated on 07!",
        ],
    )

    pages.append(p3)

    # ==========================================================================
    # PAGE 4: BAG 3 — ASSEMBLE & POUR MATTE-BLACK CONCRETE (STEPS 9–12)
    # ==========================================================================
    print("Rendering IKEA Manual Page 4/6: Steps 9–12 (20° Matte-Black Concrete Pour)...")
    p4 = Image.new("RGB", (W_PG, H_PG), BG_PAGE)
    draw_page_header(p4, 4, TOTAL_PAGES, "BAG 3 · MATTE-BLACK CONCRETE POUR (REUSE 02–05, 07 + WEDGE 11)", "Snap Both Silicone Molds Together & Pour Stone")

    # Step 9: Nest Blue Rubber S_outer Back Into Orange Mother Box
    im_s9 = render_cel_inked_3d(
        DW,
        DH,
        [
            pobj("jacket_base", 0, -34, 0, "02"),
            pobj("ejector_plugs", 0, -10, 0, "05"),
            pobj("s_outer", 0, +18, 0, "s_outer", alpha=0.82),
            pobj("jacket_left", -58, +18, 0, "03"),
            pobj("jacket_right", +58, +18, 0, "04"),
        ],
        eye=(395, -455, 295),
        target=(0, 0, 56),
        fov_deg=33.0,
    )
    ds9 = ImageDraw.Draw(im_s9)
    draw_thick_arrow(ds9, (175, 365), (255, 395), ACCENT_RED)
    draw_thick_arrow(ds9, (635, 330), (555, 365), ACCENT_RED)
    draw_part_tag(ds9, (402, 265), "Blue S_outer", target_xy=(402, 345), bg_rgb=(2, 132, 199))
    draw_part_tag(ds9, (140, 265), "03")
    draw_part_tag(ds9, (660, 245), "04")
    draw_part_tag(ds9, (495, 650), "02 + 05 ×2", target_xy=(430, 595))
    draw_step_card(
        p4,
        (*GRID_POS[0], CW, CH),
        9,
        "Seat Blue Rubber Inside Orange Box",
        [("02+05", PART_COLORS["02"]), ("03+04", PART_COLORS["03"]), ("Blue S_outer", PART_COLORS["s_outer"]), ("M6×35 ×8", PART_COLORS["bolt"])],
        im_s9,
        [
            "Pop plugs 05 back into Baseplate 02, rest Blue Outer Rubber inside, and",
            "bolt Orange Wings 03 & 04 snugly around it using 8× M6×35 bolts + nuts.",
        ],
    )

    # Step 10: Close Mold — Lower Green Boot + Gold Core 07 Into Blue Rubber
    im_s10 = render_cel_inked_3d(
        DW,
        DH,
        [
            pobj("jacket_base", 0, 0, 0, "02", cut_x0=True),
            pobj("ejector_plugs", 0, 0, 0, "05", cut_x0=True),
            pobj("jacket_left", 0, 0, 0, "03", cut_x0=True),
            pobj("s_outer", 0, 0, 0, "s_outer", alpha=0.78, cut_x0=True),
            pobj("s_core", 0, 0, 0, "s_core", alpha=0.82, cut_x0=True),
            pobj("k_rigid", 0, 0, 0, "07", cut_x0=True),
        ],
        eye=(295, -245, 142),
        target=(-18, -4, 52),
        fov_deg=34.0,
    )
    ds10 = ImageDraw.Draw(im_s10)
    draw_thick_arrow(ds10, (405, 88), (405, 175), ACCENT_RED)
    draw_action_pill(ds10, (405, 58), "Tighten 4× Top Bolts — Rubber Kisses Rubber!", bg_rgb=(220, 252, 231), border_rgb=ACCENT_GREEN, text_rgb=(20, 83, 45))
    draw_action_pill(ds10, (495, 560), "Zero Concrete Touches Plastic Anywhere!", bg_rgb=(254, 243, 199), border_rgb=(217, 119, 6), text_rgb=(146, 64, 14))
    draw_step_card(
        p4,
        (*GRID_POS[1], CW, CH),
        10,
        "Lower Green Boot + 07 In & Bolt Tight",
        [("Green S_core + 07", PART_COLORS["s_core"]), ("M6×25 ×4", PART_COLORS["bolt"])],
        im_s10,
        [
            "Lower Green Rubber + Gold Core 07 straight down into Blue Rubber and",
            "tighten the 4× top M6×25 bolts. All 3 arch windows seal tight automatically!",
        ],
    )

    # Step 11: Tilt on 20° Wedge 11 & Pour Matte-Black GFRC Concrete
    im_s11 = render_cel_inked_3d(
        DW,
        DH,
        [
            pobj("tilt_wedge", 0, 0, 0, "11", cut_x0=True, tilt_deg=20.0),
            pobj("jacket_base", 0, 0, 0, "02", cut_x0=True, tilt_deg=20.0),
            pobj("jacket_left", 0, 0, 0, "03", cut_x0=True, tilt_deg=20.0),
            pobj("s_outer", 0, 0, 0, "s_outer", alpha=0.62, cut_x0=True, tilt_deg=20.0),
            pobj("s_core", 0, 0, 0, "s_core", alpha=0.68, cut_x0=True, tilt_deg=20.0),
            pobj("k_rigid", 0, 0, 0, "07", cut_x0=True, tilt_deg=20.0),
            pobj("concrete_shell", 0, 0, 0, "concrete", cut_x0=True, tilt_deg=20.0, z_fill_max=92.0),
        ],
        eye=(315, -255, 145),
        target=(-18, 4, 52),
        fov_deg=34.0,
    )
    ds11 = ImageDraw.Draw(im_s11)
    draw_thick_arrow(ds11, (225, 110), (295, 255), ACCENT_RED, width=8)
    draw_thick_arrow(ds11, (430, 445), (535, 245), ACCENT_BLUE, width=6, dashed=True)
    draw_part_tag(ds11, (235, 675), "11 (20° Wedge)", target_xy=(325, 615), bg_rgb=(51, 65, 85))
    draw_action_pill(ds11, (245, 74), "Pour Into LOWER Slot in 3 Stages!")
    draw_action_pill(ds11, (560, 205), "Air Bubbles Glide Uphill Out Top!", bg_rgb=(219, 234, 254), border_rgb=ACCENT_BLUE, text_rgb=(30, 58, 138))
    draw_step_card(
        p4,
        (*GRID_POS[2], CW, CH),
        11,
        "Rest on 20° Wedge 11 & Pour Black GFRC",
        [("11 Wedge", PART_COLORS["11"]), ("3.2 kg Black GFRC", PART_COLORS["concrete"]), ("Palm Sander", (229, 231, 235))],
        im_s11,
        [
            "Mix 2,575g GFRC + 155g black pigment + 465g water + plasticizer (fold in",
            "48g glass fiber last 45s!). Pour lower slot in 3 lifts; vibrate walls 60s each.",
        ],
        tip_text="NO SANDPAPER ON SANDER! Press smooth sander pad against outside PLA box to buzz bubbles out.",
    )

    # Step 12: Slide Wedge Out, Screed Flat & Cover w/ Plastic Wrap
    im_s12 = render_cel_inked_3d(
        DW,
        DH,
        [
            pobj("tilt_wedge", 0, -95, -90, "11"),
            pobj("jacket_base", 0, 0, 0, "02"),
            pobj("jacket_left", 0, 0, 0, "03"),
            pobj("jacket_right", 0, 0, 0, "04"),
            pobj("s_outer", 0, 0, 0, "s_outer", alpha=0.72),
            pobj("concrete_shell", 0, 0, 0, "concrete"),
            pobj("k_rigid", 0, 0, 0, "07"),
        ],
        eye=(395, -445, 305),
        target=(0, -15, 58),
        fov_deg=33.0,
    )
    ds12 = ImageDraw.Draw(im_s12)
    draw_thick_arrow(ds12, (335, 625), (215, 705), ACCENT_RED)
    draw_part_tag(ds12, (165, 735), "Pull 11 Out", bg_rgb=(51, 65, 85))
    draw_action_pill(ds12, (420, 145), "Scrape Top Rim Flat + Cover Tight w/ Plastic Wrap 24h!", bg_rgb=(220, 252, 231), border_rgb=ACCENT_GREEN, text_rgb=(20, 83, 45))
    draw_step_card(
        p4,
        (*GRID_POS[3], CW, CH),
        12,
        "Level Flat, Scrape Flush & Wrap 24 Hours",
        [("Straightedge", (229, 231, 235)), ("Plastic Wrap", (219, 234, 254)), ("24h Wait", (254, 243, 199))],
        im_s12,
        [
            "At 95% full, slide Wedge 11 out so the box sits level. Top off concrete,",
            "scrape the top rim flat with a ruler, and cover tightly with plastic wrap 24h.",
        ],
    )

    pages.append(p4)

    # ==========================================================================
    # PAGE 5: EASY ZERO-FORCE CONCRETE DEMOLD & SEALING (STEPS 13–16)
    # ==========================================================================
    print("Rendering IKEA Manual Page 5/6: Steps 13–16 (Zero-Force Concrete Demold & Sealer)...")
    p5 = Image.new("RGB", (W_PG, H_PG), BG_PAGE)
    draw_page_header(p5, 5, TOTAL_PAGES, "CHAPTER 4 · ZERO-FORCE CONCRETE DEMOLD & STONE SEALING", "Unmold Gently in 4 Easy Steps — Zero Prying!")

    # Step 13: Jack Out Gold Core 07 Using 2x Long M6x50 Bolts
    im_s13 = render_cel_inked_3d(
        DW,
        DH,
        [
            pobj("jacket_base", 0, 0, 0, "02", cut_x0=True),
            pobj("jacket_left", 0, 0, 0, "03", cut_x0=True),
            pobj("s_outer", 0, 0, 0, "s_outer", alpha=0.68, cut_x0=True),
            pobj("concrete_shell", 0, 0, 0, "concrete", cut_x0=True),
            pobj("s_core", 0, 0, 0, "s_core", alpha=0.80, cut_x0=True),
            pobj("k_rigid", 0, +72, 0, "07", cut_x0=True),
        ],
        eye=(345, -305, 195),
        target=(-15, 0, 82),
        fov_deg=34.0,
    )
    ds13 = ImageDraw.Draw(im_s13)
    draw_thick_arrow(ds13, (405, 295), (405, 145), ACCENT_RED, width=8)
    draw_part_tag(ds13, (505, 195), "07 Lifts Out!", target_xy=(425, 235), bg_rgb=(180, 83, 9))
    draw_action_pill(ds13, (402, 72), "Drop of Soapy Water in Center Hole + Turn 2× M6×50 Jack Bolts!")
    draw_step_card(
        p5,
        (*GRID_POS[0], CW, CH),
        13,
        "Pop Gold Core 07 Straight Up",
        [("M6×50 Long ×2", PART_COLORS["bolt"]), ("Drop Soapy Water", (219, 234, 254))],
        im_s13,
        [
            "Remove the 4× top bolts. Peel tape off center hole, add a drop of soapy",
            "water, and turn 2× long M6×50 bolts into the center side holes — 07 glides up!",
        ],
    )

    # Step 14: Pinch & Lift Hollow Green Rubber Boot Out
    im_s14 = render_cel_inked_3d(
        DW,
        DH,
        [
            pobj("jacket_base", 0, 0, 0, "02", cut_x0=True),
            pobj("jacket_left", 0, 0, 0, "03", cut_x0=True),
            pobj("s_outer", 0, 0, 0, "s_outer", alpha=0.68, cut_x0=True),
            pobj("concrete_shell", 0, 0, 0, "concrete", cut_x0=True),
            pobj("s_core", 0, +96, 0, "s_core", alpha=0.85, cut_x0=True),
        ],
        eye=(345, -305, 195),
        target=(-15, 0, 82),
        fov_deg=34.0,
    )
    ds14 = ImageDraw.Draw(im_s14)
    draw_thick_arrow(ds14, (495, 255), (430, 255), ACCENT_RED)
    draw_thick_arrow(ds14, (405, 225), (405, 110), ACCENT_RED, width=8)
    draw_action_pill(ds14, (405, 68), "Pinch Hollow Green Rubber Inward Like a Soft Shoe & Lift!", bg_rgb=(209, 250, 229), border_rgb=ACCENT_GREEN, text_rgb=(20, 83, 45))
    draw_step_card(
        p5,
        (*GRID_POS[1], CW, CH),
        14,
        "Pinch & Pull Hollow Green Boot Out",
        [("Hands Only — 0 Tools!", PART_COLORS["s_core"])],
        im_s14,
        [
            "With Gold Core 07 gone, Green Rubber S_core is hollow and squishy!",
            "Pinch its walls inward away from the concrete slots and lift it right out.",
        ],
    )

    # Step 15: Strip Orange Box & Peel Blue Outer Rubber Forward Off Arches
    im_s15 = render_cel_inked_3d(
        DW,
        DH,
        [
            pobj("jacket_base", 0, -56, 0, "02"),
            pobj("jacket_left", -82, 0, 0, "03"),
            pobj("jacket_right", +82, 0, 0, "04"),
            pobj("s_outer", 0, +10, 0, "s_outer", alpha=0.74),
            pobj("concrete_shell", 0, +118, 0, "concrete"),
        ],
        eye=(385, -415, 255),
        target=(0, 0, 72),
        fov_deg=34.0,
    )
    ds15 = ImageDraw.Draw(im_s15)
    draw_thick_arrow(ds15, (215, 425), (120, 385), ACCENT_RED)
    draw_thick_arrow(ds15, (595, 385), (685, 345), ACCENT_RED)
    draw_thick_arrow(ds15, (405, 315), (405, 205), ACCENT_RED, width=8)
    draw_part_tag(ds15, (405, 175), "Cast Concrete!", bg_rgb=(55, 65, 81))
    draw_step_card(
        p5,
        (*GRID_POS[2], CW, CH),
        15,
        "Strip Box & Peel Blue Rubber Off Stone",
        [("06 Press Tool", PART_COLORS["06"]), ("Reuse All Molds 50×!", PART_COLORS["s_outer"])],
        im_s15,
        [
            "Unbolt Baseplate 02 (pop plugs on Tool 06) and slide Wings 03 & 04 off.",
            "Gently peel soft Blue Rubber forward off the 3 sloped front arch sills!",
        ],
    )

    # Step 16: Bag-Cure 48h -> Dry 72h -> Wipe 2 Coats Miracle 511 Sealer
    im_s16 = render_cel_inked_3d(
        DW,
        DH,
        [sconce_wobj("concrete_shell", col_key="concrete")],
        eye=(+335.0, +455.0, +195.0),
        target=(0.0, 46.0, 68.0),
        fov_deg=31.0,
        draw_table_grid=True,
    )
    ds16 = ImageDraw.Draw(im_s16)
    draw_action_pill(ds16, (402, 84), "1. Mist w/ Water Inside Closed Bag for 48 Hours (Super Strong!)", bg_rgb=(219, 234, 254), border_rgb=ACCENT_BLUE, text_rgb=(30, 58, 138))
    draw_action_pill(ds16, (402, 132), "2. Air-Dry Indoors 72 Hours Until Deep Charcoal Matte", bg_rgb=(243, 244, 246), border_rgb=INK, text_rgb=INK)
    draw_action_pill(ds16, (402, 180), "3. Wipe On 2 Thin Coats Miracle 511 Sealer & Buff Dry!", bg_rgb=(220, 252, 231), border_rgb=ACCENT_GREEN, text_rgb=(20, 83, 45))
    draw_step_card(
        p5,
        (*GRID_POS[3], CW, CH),
        16,
        "Cure & Seal Your Matte-Black Concrete",
        [("Spray Bottle + Bag", (219, 234, 254)), ("Miracle 511 Sealer", (220, 252, 231))],
        im_s16,
        [
            "Keep concrete damp in a closed bag 48h, let air-dry 72h, then wipe on",
            "2 thin coats of Miracle 511 Impregnator (buff off excess after 5 min!).",
        ],
    )

    pages.append(p5)

    # ==========================================================================
    # PAGE 6: BAG 4 — STAINED GLASS, VIEWER-LEFT CORD & HANG ON WALL (STEPS 17–19 + CELEBRATION!)
    # ==========================================================================
    print("Rendering IKEA Manual Page 6/6: Steps 17–19 (Glass, Viewer-Left Cord & Wall Cleat)...")
    p6 = Image.new("RGB", (W_PG, H_PG), BG_PAGE)
    draw_page_header(p6, 6, TOTAL_PAGES, "BAG 4 · GLASS, SOLAR CORD & WALL MOUNTING (PARTS 12–14)", "Snap In Your Stained Glass & Hang Like a Picture!")

    # Step 17: Bed 3x Stained Glass Panes + Keeper Cap 13 + Top COB Strip into Cartridge 12
    im_s17 = render_cel_inked_3d(
        DW,
        DH,
        [
            sconce_wobj("cartridge", 0, 0, 0, "12"),
            sconce_wobj("glass_cyan", 0, +36, +26, (0.12, 0.90, 1.0), alpha=0.90, emissive=0.55),
            sconce_wobj("glass_yellow", 0, +36, +26, (1.0, 0.90, 0.24), alpha=0.90, emissive=0.55),
            sconce_wobj("glass_magenta", 0, +36, +26, (0.98, 0.34, 0.94), alpha=0.90, emissive=0.55),
            sconce_wobj("keeper_cap", 0, +18, +52, "13"),
        ],
        eye=(+235.0, +315.0, +168.0),
        target=(0.0, 38.0, 82.0),
        fov_deg=33.0,
    )
    ds17 = ImageDraw.Draw(im_s17)
    draw_thick_arrow(ds17, (402, 135), (402, 235), ACCENT_RED)
    draw_thick_arrow(ds17, (295, 295), (325, 365), ACCENT_RED)
    draw_part_tag(ds17, (402, 105), "13 Cap", bg_rgb=INK)
    draw_part_tag(ds17, (625, 485), "12 Cartridge", target_xy=(535, 465), bg_rgb=INK)
    draw_action_pill(ds17, (402, 795), "Left = Cyan  ·  Middle = Yellow  ·  Right = Magenta  (Facing Arches!)")
    draw_step_card(
        p6,
        (*GRID_POS[0], CW, CH),
        17,
        "Seat 3 Glass Panes + COB LED Into 12",
        [("12+13", PART_COLORS["12"]), ("3× Glass (2\"×3.5\")", (186, 230, 253)), ("GE Clear Caulk", (220, 252, 231))],
        im_s17,
        [
            "Run a thin bead of GE Silicone 2 in 12's front slots, drop in Cyan (Left),",
            "Yellow (Center), Magenta (Right), press Cap 13 on, & stick LED in top slot!",
        ],
    )

    # Step 18: Feed Cord Through Viewer-LEFT Hole, Slide Cartridge 12 In & Lock Right M5 Screw
    im_s18 = render_cel_inked_3d(
        DW,
        DH,
        [
            sconce_wobj("concrete_shell", 0, 0, 0, "concrete"),
            sconce_wobj("cartridge", 0, -92, 0, "12"),
            sconce_wobj("keeper_cap", 0, -92, 0, "13"),
        ],
        eye=(+245.0, -345.0, +95.0),
        target=(0.0, -18.0, 68.0),
        fov_deg=34.0,
    )
    ds18 = ImageDraw.Draw(im_s18)
    draw_thick_arrow(ds18, (355, 445), (435, 385), ACCENT_RED, width=8)
    draw_part_tag(ds18, (265, 485), "12 Slides In!", target_xy=(335, 435))
    draw_action_pill(ds18, (402, 76), "VIEWER-LEFT Hole = Solar Cord  ·  VIEWER-RIGHT Hole = M5 Screw!", bg_rgb=(219, 234, 254), border_rgb=ACCENT_BLUE, text_rgb=(30, 58, 138))
    draw_step_card(
        p6,
        (*GRID_POS[1], CW, CH),
        18,
        "Plug Viewer-Left Cord & Slide 12 Inside",
        [("XFasten Tape", (229, 231, 235)), ("M5×16 Screw ×1", PART_COLORS["bolt"])],
        im_s18,
        [
            "Push solar barrel plug up the LEFT bottom hole (facing front arches!), wrap",
            "joint in XFasten tape, slide Cartridge 12 in flat, & screw M5×16 in RIGHT hole.",
        ],
    )

    # Step 19: Screw French Cleat 14 To Wall & Hang Sconce! (Rear-3/4 view so green cleat 14 & screw slots are 100% visible!)
    im_s19 = render_cel_inked_3d(
        DW,
        DH,
        [
            sconce_wobj("french_cleat", 0, -105, -10, "14"),
            sconce_wobj("concrete_shell", 0, +15, +52, "concrete"),
            sconce_wobj("cartridge", 0, +15, +52, "12"),
            sconce_wobj("keeper_cap", 0, +15, +52, "13"),
        ],
        eye=(+315.0, -345.0, +185.0),
        target=(0.0, -35.0, 92.0),
        fov_deg=34.0,
    )
    ds19 = ImageDraw.Draw(im_s19)
    draw_thick_arrow(ds19, (345, 365), (205, 595), ACCENT_RED, width=8)
    draw_part_tag(ds19, (435, 685), "14 Wall Cleat (2× Screws)", target_xy=(235, 675), bg_rgb=(22, 163, 74))
    draw_action_pill(ds19, (402, 74), "Screw 14 Level to Wall (45° Lip UP), Then Lower Sconce Down!", bg_rgb=(220, 252, 231), border_rgb=ACCENT_GREEN, text_rgb=(20, 83, 45))
    draw_step_card(
        p6,
        (*GRID_POS[2], CW, CH),
        19,
        "Screw Cleat 14 To Wall & Hang It Up!",
        [("14 ×1", PART_COLORS["14"]), ("Wall Screws ×2", PART_COLORS["bolt"]), ("Bubble Level", (254, 243, 199))],
        im_s19,
        [
            "Mount Green Cleat 14 level on your exterior wall with 2× screws (45° hook",
            "pointing UP & away from wall). Lower sconce onto cleat — locks flush!",
        ],
    )

    # Panel 4 of Page 6: IKEA "HOORAY / ALL DONE!" Final Inspection & Troubleshooting Card!
    fx, fy = GRID_POS[3]
    d6 = ImageDraw.Draw(p6)
    d6.rounded_rectangle([fx, fy, fx + CW, fy + CH], radius=16, fill=BG_CARD, outline=INK, width=3)
    d6.rounded_rectangle([fx + 3, fy + 3, fx + CW - 3, fy + 84], radius=13, fill=(220, 252, 231))
    draw_check_badge(d6, fx + 38, fy + 43, r=15)
    d6.text((fx + 64, fy + 27), "ALL DONE! FINAL 5-POINT WEATHER & GLOW CHECK", fill=(20, 83, 45), font=font(22, bold=True))

    done_img = render_cel_inked_3d(
        DW,
        520,
        [
            sconce_wobj("concrete_shell", col_key="concrete"),
            sconce_wobj("cartridge", col_key="12", emissive=0.40),
            sconce_wobj("glass_cyan", col_key=(0.10, 0.92, 1.0), alpha=0.92, emissive=0.85),
            sconce_wobj("glass_yellow", col_key=(1.0, 0.91, 0.22), alpha=0.92, emissive=0.85),
            sconce_wobj("glass_magenta", col_key=(0.98, 0.30, 0.96), alpha=0.92, emissive=0.85),
            {"sdf": dc_cord, "bmin": np.array([48, 18, -54], dtype=np.float32), "bmax": np.array([68, 38, 8], dtype=np.float32), "color": (0.14, 0.16, 0.20)},
        ],
        eye=(+245.0, +355.0, +105.0),
        target=(+6.0, 42.0, 58.0),
        fov_deg=31.0,
    )
    p6.paste(done_img, (fx + 16, fy + 96))

    checks = [
        "Solar cord exits on the LEFT side of the bottom (with a small downward drip loop).",
        "All 3 front arches shed rainwater forward down their 22° sloped stone sills.",
        "Bottom M5 stainless screw is snug on the RIGHT side (prevents storm wind lift).",
        "Hidden top COB strip bounces off the curved white wall — zero visible LED dots!",
        "Your Blue & Green silicone molds are ready to cast 50+ matching sconces!",
    ]
    for ci, ctxt in enumerate(checks):
        cy_c = fy + 636 + ci * 78
        d6.rounded_rectangle([fx + 24, cy_c, fx + CW - 24, cy_c + 64], radius=10, fill=BG_PARTS, outline=(209, 203, 191), width=2)
        draw_check_badge(d6, fx + 48, cy_c + 32, r=12)
        d6.text((fx + 72, cy_c + 20), ctxt, fill=INK, font=font(17, bold=True))

    pages.append(p6)

    # ==========================================================================
    # SAVE PNG PAGES + PRINTABLE MULTI-PAGE PDF + INTERACTIVE FLIPBOOK HTML!
    # ==========================================================================
    png_paths = []
    b64_pages = []
    for idx, pg in enumerate(pages, start=1):
        pp = os.path.join(MAN_DIR, f"ikea_manual_page_{idx:02d}.png")
        pg.save(pp, optimize=True)
        png_paths.append(pp)

        # Also encode crisp 1200px-wide JPEG/PNG for instant zero-CDN interactive flipbook HTML!
        w_web = 1100
        h_web = int(round(H_PG * (w_web / float(W_PG))))
        web_im = pg.resize((w_web, h_web), Image.LANCZOS)
        buf = io.BytesIO()
        web_im.save(buf, format="JPEG", quality=88, optimize=True)
        b64_pages.append(base64.b64encode(buf.getvalue()).decode("ascii"))
        print(f"  ✓ Saved {pp}")

    pdf_path = os.path.join(MAN_DIR, "00_IKEA_Style_Assembly_Manual_Option2A.pdf")
    pages[0].save(pdf_path, "PDF", resolution=150.0, save_all=True, append_images=pages[1:])
    print(f"  ✓ Saved Printable 6-Page PDF Manual: {pdf_path}")

    html_path = os.path.join(MAN_DIR, "00B_Interactive_IKEA_Manual_Option2A.html")
    titles_js = [
        "Page 1 · Parts Map & 3 Golden Rules",
        "Page 2 · Bag 1: Outer Blue Silicone (Steps 1–4)",
        "Page 3 · Bag 2: Press Tool & Green Core (Steps 5–8)",
        "Page 4 · Bag 3: 20° Black Concrete Pour (Steps 9–12)",
        "Page 5 · Demold Concrete & Wipe Sealer (Steps 13–16)",
        "Page 6 · Bag 4: Glass, Cord & Hang on Wall (Steps 17–19)",
    ]
    imgs_js = ",\n".join(f'  "data:image/jpeg;base64,{b}"' for b in b64_pages)
    ttls_js = ",\n".join(f'  "{t}"' for t in titles_js)

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>VÄLVA 2A — IKEA/LEGO Step-by-Step Visual Manual</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: #141821;
    color: #F8FAFC;
    display: flex;
    flex-direction: column;
    align-items: center;
    min-height: 100vh;
    padding: 16px;
  }}
  .topbar {{
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    align-items: center;
    justify-content: space-between;
    width: min(1080px, 100%);
    background: #1E2533;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 12px 16px;
    margin-bottom: 14px;
  }}
  .brand {{
    display: flex;
    align-items: center;
    gap: 12px;
  }}
  .badge {{
    background: #FACC15;
    color: #18181B;
    font-weight: 900;
    padding: 6px 12px;
    border-radius: 6px;
    letter-spacing: 0.5px;
  }}
  .controls {{
    display: flex;
    gap: 8px;
    align-items: center;
    flex-wrap: wrap;
  }}
  button {{
    background: #334155;
    color: #F8FAFC;
    border: 1px solid #475569;
    padding: 8px 14px;
    border-radius: 8px;
    font-weight: 700;
    cursor: pointer;
    font-size: 14px;
  }}
  button:hover {{ background: #475569; }}
  button.active {{ background: #FACC15; color: #18181B; border-color: #FACC15; }}
  .viewer {{
    width: min(1080px, 100%);
    background: #FAF8F3;
    border-radius: 14px;
    box-shadow: 0 20px 50px rgba(0,0,0,0.45);
    overflow: hidden;
  }}
  .viewer img {{
    display: block;
    width: 100%;
    height: auto;
  }}
  @media print {{
    body {{ background: #FFF; padding: 0; }}
    .topbar {{ display: none; }}
    .viewer {{ width: 100%; box-shadow: none; }}
  }}
</style>
</head>
<body>
  <div class="topbar">
    <div class="brand">
      <span class="badge">VÄLVA 2A</span>
      <div>
        <div id="pgTitle" style="font-weight:700;font-size:16px;">Page 1</div>
        <div style="font-size:12px;color:#94A3B8;">Use ← / → Arrow Keys or Click Page Tabs Below</div>
      </div>
    </div>
    <div class="controls">
      <button onclick="step(-1)">◀ Prev</button>
      <span id="tabs" style="display:flex;gap:5px;">
        <button onclick="show(0)">1</button>
        <button onclick="show(1)">2</button>
        <button onclick="show(2)">3</button>
        <button onclick="show(3)">4</button>
        <button onclick="show(4)">5</button>
        <button onclick="show(5)">6</button>
      </span>
      <button onclick="step(1)">Next ▶</button>
    </div>
  </div>
  <div class="viewer">
    <img id="pgImg" alt="IKEA Manual Page">
  </div>
<script>
const PAGES = [
{imgs_js}
];
const TITLES = [
{ttls_js}
];
let cur = 0;
const tabsEl = document.getElementById("tabs");
function show(idx) {{
  cur = (idx + PAGES.length) % PAGES.length;
  document.getElementById("pgImg").src = PAGES[cur];
  document.getElementById("pgTitle").textContent = TITLES[cur];
  Array.from(tabsEl.children).forEach((b, i) => b.classList.toggle("active", i === cur));
  window.scrollTo({{ top: 0, behavior: "smooth" }});
}}
function step(d) {{ show(cur + d); }}
window.addEventListener("keydown", (e) => {{
  if (e.key === "ArrowRight") step(1);
  if (e.key === "ArrowLeft") step(-1);
}});
show(0);
</script>
</body>
</html>
"""
    with open(html_path, "w", encoding="utf-8") as hf:
        hf.write(html_doc)
    print(f"  ✓ Saved Interactive Flipbook HTML: {html_path} (Total render time: {time.time() - t0:.1f}s)")


if __name__ == "__main__":
    main()
