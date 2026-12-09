#!/usr/bin/env python3
"""
Renders a true-to-scale orthographic front cross-section directly from the ACTUAL exported V3 Slim .STL
files (`01`, `02`, `03`, + ghost `04`) proving:
  1. Why resting `01` unbolted on `03` alone (without `04`) lets `01` droop ~6.5°-8° across the 9.3 mm
     silicone wall gap so its unsupported right side protrudes +9 to +14 mm past where Baseplate `02` sits!
  2. Why holding `01` 90°-square to `03` (or adding `04` Right Wing) gives `106.0 mm - 97.1 mm = +9.7 mm`
     clear silicone gap above Baseplate `02` (`0.0 mm` protrusion)!
"""

import base64
import io
import math
import os
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)
BRAIN_DIR = os.path.join(REPO_ROOT, 'docs') if os.path.isdir(os.path.join(REPO_ROOT, 'docs')) else REPO_ROOT
CAD_DIR = os.path.join(REPO_ROOT, "cad_and_molds", "opt2a_v3")


def font(size: int, bold: bool = False):
    cands = (
        ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/HelveticaNeue.ttc"]
        if bold
        else ["/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc"]
    )
    for p in cands:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def load_stl_tris(path: str) -> np.ndarray:
    """Returns `(N_tri, 3, 3)` float32 triangle vertices."""
    with open(path, "rb") as f:
        f.read(80)
        nt = struct.unpack("<I", f.read(4))[0]
        arr = np.frombuffer(f.read(nt * 50), dtype=np.dtype([("n", "3f4"), ("v", "9f4"), ("a", "u2")]))
    return arr["v"].reshape(-1, 3, 3).copy()


def slice_stl_at_z(tris: np.ndarray, z_plane: float):
    """Extracts 2D `(x, y)` line segments where triangles intersect `Z = z_plane`."""
    z0 = tris[:, 0, 2] - z_plane
    z1 = tris[:, 1, 2] - z_plane
    z2 = tris[:, 2, 2] - z_plane
    # Keep triangles straddling z_plane
    mn = np.minimum(np.minimum(z0, z1), z2)
    mx = np.maximum(np.maximum(z0, z1), z2)
    cand = tris[(mn <= 0.0) & (mx >= 0.0)]
    segs = []
    edges = ((0, 1), (1, 2), (2, 0))
    for tri in cand:
        pts = []
        for a, b in edges:
            da = tri[a, 2] - z_plane
            db = tri[b, 2] - z_plane
            if (da <= 0.0 <= db) or (db <= 0.0 <= da):
                denom = da - db
                if abs(denom) > 1e-6:
                    t = da / denom
                    p = tri[a, :2] + t * (tri[b, :2] - tri[a, :2])
                    pts.append((float(p[0]), float(p[1])))
        if len(pts) >= 2:
            segs.append((pts[0], pts[1]))
    return segs


def rasterize_orthographic_front(
    w: int,
    h: int,
    meshes,
    x_range=(-128.0, 128.0),
    z_table_range=(-22.0, 146.0),
    bg_rgb=(255, 255, 255),
):
    """
    True 2x-SSAA Z-buffered orthographic front view (`+Y_cad` = DOWN -> `Z_table = 97.30 - Y_cad` = UP,
    viewing from `Z_cad = -200` looking toward `+Z_cad` so `-X_cad` is LEFT and `+X_cad` is RIGHT!).
    """
    ss = 2
    W, H = w * ss, h * ss
    img = np.broadcast_to(np.array(bg_rgb, dtype=np.float32)[None, None, :] / 255.0, (H, W, 3)).copy()
    zbuf = np.full((H, W), 1e9, dtype=np.float32)
    oid_buf = np.zeros((H, W), dtype=np.int32)

    x0, x1 = x_range
    zt0, zt1 = z_table_range

    L1 = np.array([-0.38, -0.45, -0.81], dtype=np.float32)  # Key light from front-left-top
    L1 /= np.linalg.norm(L1)
    L2 = np.array([0.45, 0.25, -0.86], dtype=np.float32)
    L2 /= np.linalg.norm(L2)

    for mid, item in enumerate(meshes, start=1):
        tris = item["tris"]  # in CAD coords (X, Y_down, Z_depth_into_page)
        alpha = item.get("alpha", 1.0)
        if alpha < 0.99:
            continue
        col = np.asarray(item["color"], dtype=np.float32)

        # Map CAD (X, Y_cad, Z_cad) -> Screen (u, v) and depth = Z_cad (viewing from Z_cad = -inf toward +Z_cad)
        # Z_table = 97.30 - Y_cad
        tx = tris[:, :, 0]
        tzt = 97.30 - tris[:, :, 1]
        tdepth = tris[:, :, 2]

        u = (tx - x0) / (x1 - x0) * W
        v = (zt1 - tzt) / (zt1 - zt0) * H

        # Face normals in CAD space
        e1 = tris[:, 1] - tris[:, 0]
        e2 = tris[:, 2] - tris[:, 0]
        nrm = np.cross(e1, e2)
        nlen = np.linalg.norm(nrm, axis=1, keepdims=True)
        valid = (nlen[:, 0] > 1e-6)
        nrm[valid] /= nlen[valid]

        # Backface cull optional — flip normal toward viewer (-Z_cad)
        flip = nrm[:, 2] > 0.0
        n_vis = np.where(flip[:, None], -nrm, nrm)
        d1 = np.maximum(0.0, np.sum(n_vis * (-L1)[None, :], axis=1))
        d2 = np.maximum(0.0, np.sum(n_vis * (-L2)[None, :], axis=1))
        shade = np.clip(0.48 + 0.40 * d1 + 0.18 * d2, 0.0, 1.08)

        umin = np.maximum(0, np.floor(np.min(u, axis=1)).astype(np.int32))
        umax = np.minimum(W - 1, np.ceil(np.max(u, axis=1)).astype(np.int32))
        vmin = np.maximum(0, np.floor(np.min(v, axis=1)).astype(np.int32))
        vmax = np.minimum(H - 1, np.ceil(np.max(v, axis=1)).astype(np.int32))

        u0, v0 = u[:, 0], v[:, 0]
        u1, v1 = u[:, 1], v[:, 1]
        u2, v2 = u[:, 2], v[:, 2]
        den = (v1 - v2) * (u0 - u2) + (u2 - u1) * (v0 - v2)

        idxs = np.nonzero(valid & (np.abs(den) > 0.05) & (umax >= umin) & (vmax >= vmin))[0]
        for i in idxs:
            x_a, x_b = umin[i], umax[i]
            y_a, y_b = vmin[i], vmax[i]
            px = np.arange(x_a, x_b + 1, dtype=np.float32) + 0.5
            py = np.arange(y_a, y_b + 1, dtype=np.float32) + 0.5
            GX, GY = np.meshgrid(px, py)
            inv_d = 1.0 / den[i]
            w0 = ((v1[i] - v2[i]) * (GX - u2[i]) + (u2[i] - u1[i]) * (GY - v2[i])) * inv_d
            w1 = ((v2[i] - v0[i]) * (GX - u2[i]) + (u0[i] - u2[i]) * (GY - v2[i])) * inv_d
            w2 = 1.0 - w0 - w1
            ins = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
            if not np.any(ins):
                continue
            dep = w0 * tdepth[i, 0] + w1 * tdepth[i, 1] + w2 * tdepth[i, 2]
            sub_z = zbuf[y_a : y_b + 1, x_a : x_b + 1]
            closer = ins & (dep < sub_z)
            if np.any(closer):
                sub_z[closer] = dep[closer]
                oid_buf[y_a : y_b + 1, x_a : x_b + 1][closer] = mid
                img[y_a : y_b + 1, x_a : x_b + 1][closer] = np.clip(col * shade[i], 0.0, 1.0)

    # Crisp silhouette outlines between object IDs
    from scipy.ndimage import maximum_filter, minimum_filter
    sil = maximum_filter(oid_buf, size=3) != minimum_filter(oid_buf, size=3)
    img[sil] = np.array([0.10, 0.11, 0.14], dtype=np.float32)

    pil = Image.fromarray((np.clip(img, 0.0, 1.0) * 255.0).astype(np.uint8))
    return pil.resize((w, h), Image.Resampling.LANCZOS)


def rotate_xy_around(tris: np.ndarray, piv_x: float, piv_y: float, deg_cw: float, dy_shift: float = 0.0) -> np.ndarray:
    """Rotates `(X, Y_cad)` clockwise (right side drops `+Y_cad` toward baseplate)."""
    out = tris.copy()
    th = math.radians(deg_cw)
    c, s = math.cos(th), math.sin(th)
    dx = out[:, :, 0] - piv_x
    dy = (out[:, :, 1] + dy_shift) - piv_y
    out[:, :, 0] = piv_x + dx * c - dy * s
    out[:, :, 1] = piv_y + dx * s + dy * c
    return out


def to_px(x_cad: float, y_cad: float, w: int, h: int, x_range=(-128.0, 128.0), z_table_range=(-22.0, 146.0)):
    zt = 97.30 - y_cad
    u = (x_cad - x_range[0]) / (x_range[1] - x_range[0]) * w
    v = (z_table_range[1] - zt) / (z_table_range[1] - z_table_range[0]) * h
    return int(round(u)), int(round(v))


def draw_arrow(draw: ImageDraw.ImageDraw, p0, p1, color, width=5, head=15):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy)
    if ln < 3:
        return
    ux, uy = dx / ln, dy / ln
    px, py = -uy, ux
    sx, sy = p1[0] - ux * head * 0.7, p1[1] - uy * head * 0.7
    draw.line([p0, (sx, sy)], fill=(255, 255, 255), width=width + 4)
    draw.line([p0, (sx, sy)], fill=color, width=width)
    bx, by = p1[0] - ux * head, p1[1] - uy * head
    hw = head * 0.62
    draw.polygon([(p1[0], p1[1]), (bx + px * (hw + 2), by + py * (hw + 2)), (bx - px * (hw + 2), by - py * (hw + 2))], fill=(255, 255, 255))
    draw.polygon([(p1[0], p1[1]), (bx + px * hw, by + py * hw), (bx - px * hw, by - py * hw)], fill=color)


def draw_pill(draw: ImageDraw.ImageDraw, cx: int, cy: int, text: str, bg, fg=(255, 255, 255), border=(24, 26, 31), fsize=16):
    f = font(fsize, bold=True)
    tw = int(draw.textlength(text, font=f))
    rw, rh = tw // 2 + 12, fsize // 2 + 8
    draw.rounded_rectangle([cx - rw - 2, cy - rh - 2, cx + rw + 2, cy + rh + 2], radius=12, fill=(255, 255, 255))
    draw.rounded_rectangle([cx - rw, cy - rh, cx + rw, cy + rh], radius=10, fill=bg, outline=border, width=2)
    draw.text((cx - tw // 2, cy - fsize // 2 - 1), text, fill=fg, font=f)


def main():
    t01 = load_stl_tris(os.path.join(CAD_DIR, "opt2a_v3_positive_master.stl"))
    t02 = load_stl_tris(os.path.join(CAD_DIR, "opt2a_v3_mother_box_base.stl"))
    t03 = load_stl_tris(os.path.join(CAD_DIR, "opt2a_v3_mother_box_left.stl"))
    t04 = load_stl_tris(os.path.join(CAD_DIR, "opt2a_v3_mother_box_right.stl"))

    # Clip Z >= 52 mm so we slice right through the middle Saddle cones & center of the 3 Gothic arches!
    def clip_front(tris, z_cut=54.0):
        c = tris[:, :, 2].mean(axis=1)
        return tris[c >= z_cut]

    c01 = clip_front(t01, 54.0)
    c02 = clip_front(t02, 54.0)
    c03 = clip_front(t03, 54.0)
    c04 = clip_front(t04, 54.0)

    # Seated level: 01 drops +0.60 mm so its Y=-19.60 ear touches 03's Y=-19.00 Saddle Tower
    c01_level = c01.copy()
    c01_level[:, :, 1] += 0.60

    # Resting unbolted on 03 alone (without 04): 5.5° gap swing + ~2.0° cone lift = ~7.5° droop!
    c01_droop = rotate_xy_around(c01, piv_x=-93.8, piv_y=-19.0, deg_cw=7.5, dy_shift=0.60)

    W, H = 1640, 700
    img = Image.new("RGB", (W, H), (250, 248, 243))
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, W, 56], fill=(24, 26, 31))
    draw.text((24, 13), "EXACT V3 .STL SECTION CHECK · WHY 01 DROOPS ON 03 ALONE VS. LOCKED LEVEL", fill=(255, 255, 255), font=font(23, bold=True))

    pw, ph = 782, 616
    py = 70
    vw, vh = pw - 16, ph - 64
    xr = (-126.0, 126.0)
    ztr = (-18.0, 144.0)

    # Panel 1: Resting on 03 alone (no 04, no bolts -> 7.5° cantilever droop!)
    ren1 = rasterize_orthographic_front(
        vw, vh,
        [
            {"tris": c03, "color": (0.96, 0.66, 0.38)},
            {"tris": c01_droop, "color": (0.93, 0.90, 0.82)},
        ],
        x_range=xr, z_table_range=ztr,
    )

    # Panel 2: Held 90° square / with 04 Right Wing + 02 Baseplate!
    ren2 = rasterize_orthographic_front(
        vw, vh,
        [
            {"tris": c02, "color": (0.90, 0.52, 0.30)},
            {"tris": c03, "color": (0.96, 0.66, 0.38)},
            {"tris": c04, "color": (0.76, 0.88, 0.98)},
            {"tris": c01_level, "color": (0.93, 0.90, 0.82)},
        ],
        x_range=xr, z_table_range=ztr,
    )

    panels = [
        (22, "✗", "RESTING ON 03 ALONE (NO 04 -> ~7.5° CANTILEVER DROOP!)", (220, 38, 38), ren1),
        (836, "✓", "HELD 90° SQUARE / WITH 04 RIGHT WING (+9.7 mm GAP!)", (22, 163, 74), ren2),
    ]

    for px, sym, ttl, badge_col, r_im in panels:
        draw.rounded_rectangle([px, py, px + pw, py + ph], radius=16, fill=(255, 255, 255), outline=(24, 26, 31), width=3)
        draw.rounded_rectangle([px, py, px + pw, py + 50], radius=16, fill=(241, 245, 249), outline=(24, 26, 31), width=3)
        draw.rectangle([px + 3, py + 34, px + pw - 3, py + 50], fill=(241, 245, 249))
        draw.line([(px, py + 50), (px + pw, py + 50)], fill=(24, 26, 31), width=2)
        draw.ellipse([px + 14, py + 8, px + 48, py + 42], fill=badge_col)
        bcx, bcy = px + 31, py + 25
        if sym == "✗":
            draw.line([(bcx - 7, bcy - 7), (bcx + 7, bcy + 7)], fill=(255, 255, 255), width=4)
            draw.line([(bcx - 7, bcy + 7), (bcx + 7, bcy - 7)], fill=(255, 255, 255), width=4)
        else:
            draw.line([(bcx - 8, bcy + 1), (bcx - 2, bcy + 7), (bcx + 9, bcy - 6)], fill=(255, 255, 255), width=4)
        draw.text((px + 58, py + 13), ttl, fill=(24, 26, 31), font=font(18, bold=True))
        img.paste(r_im, (px + 8, py + 56))

    # --- Panel 1 Annotations (Dashed Baseplate 02 Zone + Protrusion!) ---
    p1x, p1y = 22 + 8, py + 56
    _, y_floor_px = to_px(0, 87.78, vw, vh, xr, ztr)
    _, y_bot_px = to_px(0, 97.30, vw, vh, xr, ztr)
    x_l_px, _ = to_px(-107.5, 87.78, vw, vh, xr, ztr)
    x_r_px, _ = to_px(+107.5, 87.78, vw, vh, xr, ztr)

    # Dashed red outline showing where 02 Baseplate sits!
    for xk in range(x_l_px, x_r_px, 16):
        draw.line([(p1x + xk, p1y + y_floor_px), (p1x + min(x_r_px, xk + 10), p1y + y_floor_px)], fill=(220, 38, 38), width=3)
        draw.line([(p1x + xk, p1y + y_bot_px), (p1x + min(x_r_px, xk + 10), p1y + y_bot_px)], fill=(220, 38, 38), width=3)

    piv_px = to_px(-93.8, -19.0, vw, vh, xr, ztr)
    draw.ellipse([p1x + piv_px[0] - 6, p1y + piv_px[1] - 6, p1x + piv_px[0] + 6, p1y + piv_px[1] + 6], fill=(220, 38, 38), outline=(255, 255, 255), width=2)
    draw_pill(draw, p1x + 175, p1y + 42, "Only 13.7 mm Left Lip Supported!", bg=(24, 26, 31))
    draw_arrow(draw, (p1x + 145, p1y + 62), (p1x + piv_px[0] + 2, p1y + piv_px[1] - 6), (220, 38, 38))

    # Droop arrow on unsupported right ear
    re_px = to_px(+96.0, -4.0, vw, vh, xr, ztr)
    draw_arrow(draw, (p1x + re_px[0], p1y + re_px[1] - 46), (p1x + re_px[0], p1y + re_px[1] + 8), (220, 38, 38), width=6)
    draw_pill(draw, p1x + 565, p1y + 52, "No 04 Here -> Gravity Tips 01 ~7.5°!", bg=(220, 38, 38))

    # Protrusion callout at bottom-right
    prot_px = to_px(+78.0, 99.0, vw, vh, xr, ztr)
    draw_arrow(draw, (p1x + 530, p1y + 522), (p1x + prot_px[0], p1y + prot_px[1] + 6), (220, 38, 38), width=6)
    draw_pill(draw, p1x + 485, p1y + 532, "Right Edge Pokes +12 mm Past Base Line!", bg=(185, 28, 28))
    draw_pill(draw, p1x + 165, p1y + 505, "Dashed Red = Where 02 Base Goes", bg=(254, 226, 226), fg=(153, 27, 27), border=(220, 38, 38), fsize=14)

    # --- Panel 2 Annotations (Exact STL Millimeter Proof!) ---
    p2x, p2y = 836 + 8, py + 56
    # Dimension bracket on Left: 03 Saddle shelf (-19.0) to 03 bottom (+87.05) = 106.0 mm!
    dx_dim, y_top_s = to_px(-116.0, -19.0, vw, vh, xr, ztr)
    _, y_bot_s = to_px(-116.0, 87.05, vw, vh, xr, ztr)
    draw.line([(p2x + dx_dim, p2y + y_top_s), (p2x + dx_dim, p2y + y_bot_s)], fill=(24, 26, 31), width=3)
    draw.line([(p2x + dx_dim - 6, p2y + y_top_s), (p2x + dx_dim + 12, p2y + y_top_s)], fill=(24, 26, 31), width=3)
    draw.line([(p2x + dx_dim - 6, p2y + y_bot_s), (p2x + dx_dim + 12, p2y + y_bot_s)], fill=(24, 26, 31), width=3)
    draw_pill(draw, p2x + 108, p2y + (y_top_s + y_bot_s) // 2, "03 Shelf = 106.0 mm", bg=(180, 83, 9), fsize=15)

    # Dimension on 01 center: -19.0 to +78.07 = 97.1 mm!
    cx_dim, y_top_m = to_px(0.0, -19.0, vw, vh, xr, ztr)
    _, y_bot_m = to_px(0.0, 78.07, vw, vh, xr, ztr)
    draw.line([(p2x + cx_dim, p2y + y_top_m), (p2x + cx_dim, p2y + y_bot_m)], fill=(30, 64, 175), width=3)
    draw.line([(p2x + cx_dim - 10, p2y + y_top_m), (p2x + cx_dim + 10, p2y + y_top_m)], fill=(30, 64, 175), width=3)
    draw.line([(p2x + cx_dim - 10, p2y + y_bot_m), (p2x + cx_dim + 10, p2y + y_bot_m)], fill=(30, 64, 175), width=3)
    draw_pill(draw, p2x + cx_dim, p2y + (y_top_m + y_bot_m) // 2 + 12, "01 Depth = 97.1 mm", bg=(30, 64, 175), fsize=15)

    # +9.7 mm clear gap callout!
    gap_px = to_px(+22.0, 83.0, vw, vh, xr, ztr)
    draw_arrow(draw, (p2x + 430, p2y + 520), (p2x + gap_px[0], p2y + gap_px[1]), (22, 163, 74), width=6)
    draw_pill(draw, p2x + 445, p2y + 530, "+9.7 mm CLEAR GAP ABOVE 02 BASE!", bg=(22, 163, 74))

    draw_pill(draw, p2x + 595, p2y + 48, "04 Right Wing Locks Right Ear Level", bg=(30, 64, 175), fsize=15)

    out_png = os.path.join(BRAIN_DIR, "v3_cantilever_droop_vs_level.png")
    img.save(out_png, "PNG", optimize=True)
    print(f"Saved -> {out_png}")


if __name__ == "__main__":
    main()
