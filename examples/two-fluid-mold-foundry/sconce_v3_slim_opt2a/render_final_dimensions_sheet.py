#!/usr/bin/env python3
"""
Renders a crisp 4-View Architectural Dimension Sheet (`23_Final_Sconce_Dimensions_Sheet.png`)
showing Front Elevation, Side Vault Profile, Bottom Cord/M5 Layout, and Rear Wall Drill Map
in both millimeters (mm) and inches (in) directly from the V11 Option 2A CAD.
"""

import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
BRAIN = REPO_ROOT / "docs" if (REPO_ROOT / "docs").is_dir() else REPO_ROOT
BRAIN_DIR = str(BRAIN)
SCRATCH = HERE
SCRATCH_DIR = str(HERE)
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
MOLD_CLI = next((str(p) for p in [
    REPO_ROOT / "skill/two-fluid-mold-foundry/scripts/mold_foundry_cli.py",
    REPO_ROOT.parent.parent / ".agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py",
    Path.home() / ".gemini/config/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py",
] if p.is_file()), "mold_foundry_cli.py")


from build_v10_opt2a_s_rank import make_opt2a_sdf_factories
from build_ikea_manual_opt2a import render_cel_inked_3d, make_transformed_sdf, PART_COLORS, font


def draw_dim(draw, p1, p2, label, off=(0, -18), color=(24, 28, 36), ext1=None, ext2=None):
    x1, y1 = p1
    x2, y2 = p2
    if ext1 is not None:
        draw.line([ext1, p1], fill=(148, 163, 184), width=2)
    if ext2 is not None:
        draw.line([ext2, p2], fill=(148, 163, 184), width=2)
    draw.line([p1, p2], fill=color, width=3)
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1.0
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    a = 10.0
    draw.polygon([(x1, y1), (x1 + ux * a + px * 5, y1 + uy * a + py * 5), (x1 + ux * a - px * 5, y1 + uy * a - py * 5)], fill=color)
    draw.polygon([(x2, y2), (x2 - ux * a + px * 5, y2 - uy * a + py * 5), (x2 - ux * a - px * 5, y2 - uy * a - py * 5)], fill=color)
    f = font(18, bold=True)
    mx = 0.5 * (x1 + x2) + off[0]
    my = 0.5 * (y1 + y2) + off[1]
    bb = draw.textbbox((0, 0), label, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.rounded_rectangle([mx - tw / 2 - 8, my - th / 2 - 4, mx + tw / 2 + 8, my + th / 2 + 5], radius=6, fill=(255, 255, 255), outline=color, width=2)
    draw.text((mx - tw / 2, my - th / 2 - 1), label, fill=color, font=f)


def main():
    fns, tb = make_opt2a_sdf_factories()

    def wobj(key, col, alpha=1.0, emissive=0.0):
        bb = tb.get(key, ((-109, 109), (-4, 101), (-3, 171)))
        sdf_w, bmin, bmax = make_transformed_sdf(fns[key], bb, None, np.array([0.0, 0.0, 0.0], dtype=np.float32))
        rgb = PART_COLORS[col] if isinstance(col, str) else col
        return {"sdf": sdf_w, "bmin": bmin, "bmax": bmax, "color": rgb, "alpha": alpha, "emissive": emissive}

    W, H = 2000, 1420
    sheet = Image.new("RGB", (W, H), (250, 248, 243))
    d = ImageDraw.Draw(sheet)

    # Header bar
    d.rectangle([0, 0, W, 110], fill=(24, 26, 31))
    d.rounded_rectangle([36, 22, 232, 88], radius=10, fill=(250, 204, 21))
    d.text((54, 38), "VÄLVA 2A", fill=(24, 26, 31), font=font(32, bold=True))
    d.text((258, 24), "FINAL CAST CONCRETE SCONCE — ARCHITECTURAL DIMENSIONS (MM & INCHES)", fill=(255, 255, 255), font=font(27, bold=True))
    d.text((258, 62), "Envelope: 212.0 × 98.0 × 168.0 mm (8.35\" × 3.86\" × 6.61\")  ·  Finished Weight: ~3.35 kg (7.4 lb)  ·  3× Glass Panes: 50.5 × 90.0 × 3.0 mm (1.99\" × 3.54\" × 1/8\")", fill=(203, 213, 225), font=font(18, bold=False))

    # 4 Panels: (1) 3/4 Isometric Hero + Summary, (2) Front Elevation, (3) Side Vault Profile, (4) Bottom & Wall Drill Map
    cards = [
        (36, 136, 944, 608, "1 · FINISHED 3/4 VIEW (FACING FIXTURE)"),
        (1020, 136, 944, 608, "2 · FRONT ELEVATION (ARCHES & WIDTH)"),
        (36, 776, 944, 608, "3 · SIDE PROFILE (VAULT CURVE & REVEAL DEPTH)"),
        (1020, 776, 944, 608, "4 · BOTTOM UNDERSIDE & WALL CLEAT DRILL MAP"),
    ]
    for cx, cy, cw, ch, title in cards:
        d.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=16, fill=(255, 255, 255), outline=(24, 26, 31), width=3)
        d.rounded_rectangle([cx + 3, cy + 3, cx + cw - 3, cy + 56], radius=13, fill=(242, 238, 229))
        d.text((cx + 22, cy + 16), title, fill=(24, 26, 31), font=font(21, bold=True))

    # Panel 1: 3D Cel-Inked Hero + Key Specs Table
    def dc_cord(X, Y, Z):
        rp = np.hypot(X - 58.0, Y - 28.0) - 6.8
        rw = np.hypot(X - 58.0, Y - 28.0) - 2.4
        return np.minimum(np.maximum(rp, np.maximum(-12.0 - Z, Z - 6.0)), np.maximum(rw, np.maximum(-52.0 - Z, Z + 10.0)))

    im_iso = render_cel_inked_3d(
        480,
        520,
        [
            wobj("concrete_shell", "concrete"),
            wobj("cartridge", "12", emissive=0.35),
            wobj("glass_cyan", (0.12, 0.90, 1.0), alpha=0.92, emissive=0.80),
            wobj("glass_yellow", (1.0, 0.90, 0.24), alpha=0.92, emissive=0.80),
            wobj("glass_magenta", (0.98, 0.34, 0.94), alpha=0.92, emissive=0.80),
            {"sdf": dc_cord, "bmin": np.array([48, 18, -54], dtype=np.float32), "bmax": np.array([68, 38, 8], dtype=np.float32), "color": (0.14, 0.16, 0.20)},
        ],
        eye=(+255.0, +355.0, +116.0),
        target=(+6.0, 42.0, 64.0),
        fov_deg=31.0,
    )
    sheet.paste(im_iso, (52, 204))
    specs = [
        ("Overall Width (X)", "212.0 mm  (8.35\" / 8-3/8\")"),
        ("Total Height (Z)", "168.0 mm  (6.61\" / 6-5/8\")"),
        ("Wall Projection (Y)", "98.0 mm   (3.86\" / 3-7/8\")"),
        ("Front Arch Openings", "35.0 × 76.0 mm (1.38\" × 3.00\")"),
        ("Arch Center Pitch", "58.0 mm   (2.28\" c-to-c)"),
        ("Stone Arch Reveal", "22.0 mm deep · 22° sill"),
        ("Cut Stained Glass ×3", "50.5 × 90.0 × 3.0 mm"),
        ("Solar DC Bay (Left)", "X = +58 mm · Y = 28 mm"),
        ("M5 Lock Hole (Right)", "X = -58 mm · Y = 28 mm"),
        ("Wall Screw Spacing", "56.0 mm (2.20\") @ Z = 72 mm"),
    ]
    for si, (sk, sv) in enumerate(specs):
        sy = 212 + si * 50
        d.rounded_rectangle([540, sy, 960, sy + 42], radius=8, fill=(248, 250, 252), outline=(203, 213, 225), width=1)
        d.text((552, sy + 11), sk, fill=(71, 85, 105), font=font(15, bold=True))
        d.text((735, sy + 11), sv, fill=(15, 23, 42), font=font(15, bold=True))

    # Panel 2: Front Orthographic Elevation (Scale S = 2.0 px/mm)
    S = 2.05
    cx2, yb2 = 1485, 650
    w2, h2, hsp2 = 212 * S, 168 * S, 108 * S
    xl2, xr2, yt2, ysp2 = cx2 - w2 / 2, cx2 + w2 / 2, yb2 - h2, yb2 - hsp2
    d.rounded_rectangle([xl2, yt2, xr2, yb2], radius=6, fill=(45, 52, 64), outline=(24, 26, 31), width=3)
    d.line([(xl2, ysp2), (xr2, ysp2)], fill=(148, 163, 184), width=2)
    for ax, acol in [(-58, (34, 211, 238)), (0, (250, 204, 21)), (58, (232, 121, 249))]:
        acx = cx2 + ax * S
        aw, ar = 35 * S, 17.5 * S
        ays = yb2 - 26 * S
        ayc = yb2 - 102 * S
        d.pieslice([acx - ar, ayc, acx + ar, ayc + 2 * ar], 180, 360, fill=acol, outline=(15, 23, 42), width=2)
        d.rectangle([acx - ar, ayc + ar, acx + ar, ays], fill=acol, outline=(15, 23, 42), width=2)
        d.line([(acx - ar + 2, ayc + ar), (acx + ar - 2, ayc + ar)], fill=acol, width=4)
    # Cord on Viewer-Left (cx2 - 58*S)
    cord_x = cx2 - 58 * S
    m5_x = cx2 + 58 * S
    d.rectangle([cord_x - 10, yb2, cord_x + 10, yb2 + 14], fill=(24, 26, 31))
    d.line([(cord_x, yb2 + 14), (cord_x, yb2 + 54)], fill=(29, 112, 216), width=6)
    d.text((cord_x - 85, yb2 + 58), "LEFT: Solar DC Cord", fill=(29, 112, 216), font=font(16, bold=True))
    d.text((m5_x - 65, yb2 + 58), "RIGHT: M5 Lock", fill=(71, 85, 105), font=font(16, bold=True))

    draw_dim(d, (xl2, yt2 - 36), (xr2, yt2 - 36), "212.0 mm (8.35\")", (0, -24), ext1=(xl2, yt2), ext2=(xr2, yt2))
    draw_dim(d, (xr2 + 44, yt2), (xr2 + 44, yb2), "168.0 mm (6.61\")", (92, 0), ext1=(xr2, yt2), ext2=(xr2, yb2))
    draw_dim(d, (xl2 - 42, ysp2), (xl2 - 42, yb2), "108 mm (4.25\")", (-86, 0), color=(71, 85, 105), ext1=(xl2, ysp2), ext2=(xl2, yb2))
    draw_dim(d, (xl2 - 42, yt2), (xl2 - 42, ysp2), "60 mm (2.36\")", (-84, 0), color=(71, 85, 105), ext1=(xl2, yt2), ext2=(xl2, ysp2))
    draw_dim(d, (cx2 - 58 * S, yb2 - 102 * S - 24), (cx2, yb2 - 102 * S - 24), "58 mm (2.28\")", (0, -22), color=(225, 45, 57))
    draw_dim(d, (cx2 + 58 * S - 17.5 * S, yb2 - 26 * S + 24), (cx2 + 58 * S + 17.5 * S, yb2 - 26 * S + 24), "35 mm (1.38\")", (0, 22), color=(24, 26, 31))

    # Panel 3: Side Vault Profile (Scale S3 = 2.25 px/mm)
    S3 = 2.25
    xw3, yb3 = 265, 1300
    d3, h3, hsp3, rv3 = 98 * S3, 168 * S3, 108 * S3, 60 * S3
    xf3, yt3, ysp3 = xw3 + d3, yb3 - h3, yb3 - hsp3
    d.rectangle([xw3 - 34, yt3 - 18, xw3, yb3 + 18], fill=(226, 232, 240), outline=(100, 116, 139), width=2)
    d.text((xw3 - 138, (yt3 + yb3) / 2 - 12), "EXTERIOR\nWALL", fill=(71, 85, 105), font=font(17, bold=True))

    pts_side = [(xw3, yb3), (xf3, yb3), (xf3, ysp3)]
    for k in range(33):
        ang = (k / 32.0) * (math.pi / 2.0)
        pts_side.append((xw3 + d3 * math.cos(ang), ysp3 - rv3 * math.sin(ang)))
    d.polygon(pts_side, fill=(45, 52, 64), outline=(24, 26, 31), width=3)
    xcav3 = xw3 + 76 * S3
    d.rectangle([xw3 + 6 * S3, yb3 - 145 * S3, xcav3, yb3 - 17 * S3], fill=(248, 250, 252), outline=(100, 116, 139), width=2)
    # 22 deg sloped arch reveal
    ysill_in = yb3 - 26 * S3
    ysill_out = ysill_in + math.tan(math.radians(22.0)) * (22 * S3)
    ycrown3 = yb3 - 102 * S3
    d.polygon([(xcav3, ysill_in), (xf3, ysill_out), (xf3, ycrown3), (xcav3, ycrown3)], fill=(186, 230, 253), outline=(29, 112, 216), width=2)

    draw_dim(d, (xw3, yb3 + 36), (xf3, yb3 + 36), "98.0 mm (3.86\")", (0, 26), ext1=(xw3, yb3), ext2=(xf3, yb3))
    draw_dim(d, (xcav3, ycrown3 - 22), (xf3, ycrown3 - 22), "22 mm (0.87\") Reveal", (-36, -24), color=(29, 112, 216), ext1=(xcav3, ycrown3), ext2=(xf3, ycrown3))
    draw_dim(d, (xf3 + 56, yt3), (xf3 + 56, yb3), "168.0 mm (6.61\")", (96, 0), ext1=(xf3, yt3), ext2=(xf3, yb3))
    d.text((625, 1165), "• 22° Sloped Rain-Shedding Arch Sills\n• 360° Bottom Capillary Drip Groove\n• Hidden Top COB Indirect Bounce\n• Flush Wall Fit (French Cleat Recessed)", fill=(51, 65, 85), font=font(17, bold=True))

    # Panel 4: Split Bottom Underside + Wall French Cleat Drill Map
    # Top half: Bottom Underside (S4 = 1.95)
    S4 = 1.95
    cx4, yw4 = 1492, 882
    w4, d4 = 212 * S4, 98 * S4
    xl4, xr4, yf4 = cx4 - w4 / 2, cx4 + w4 / 2, yw4 + d4
    d.rounded_rectangle([xl4, yw4, xr4, yf4], radius=6, fill=(45, 52, 64), outline=(24, 26, 31), width=3)
    d.rounded_rectangle([xl4 + 10 * S4, yw4 + 10 * S4, xr4 - 10 * S4, yf4 - 12 * S4], radius=4, outline=(148, 163, 184), width=2)
    py4 = yw4 + 28 * S4
    lx4, rx4 = cx4 - 58 * S4, cx4 + 58 * S4
    d.rounded_rectangle([lx4 - 11 * S4, yw4 + 18 * S4, lx4 + 11 * S4, yw4 + 46 * S4], radius=5, fill=(56, 189, 248), outline=(255, 255, 255), width=2)
    d.ellipse([rx4 - 10.6 * S4, py4 - 10.6 * S4, rx4 + 10.6 * S4, py4 + 10.6 * S4], fill=(148, 163, 184), outline=(255, 255, 255), width=2)
    d.text((lx4 - 78, yf4 + 12), "LEFT: DC Cord (+58 mm)", fill=(29, 112, 216), font=font(16, bold=True))
    d.text((rx4 - 72, yf4 + 12), "RIGHT: M5 Screw (-58 mm)", fill=(51, 65, 85), font=font(16, bold=True))
    draw_dim(d, (xr4 + 28, yw4), (xr4 + 28, py4), "28 mm (1.10\")", (76, 0), color=(29, 112, 216), ext1=(rx4, yw4), ext2=(rx4, py4))

    # Bottom half: Wall Drill Template Box
    d.rounded_rectangle([1056, 1140, 1928, 1356], radius=12, fill=(240, 253, 244), outline=(22, 163, 74), width=2)
    d.text((1080, 1156), "WALL DRILL TEMPLATE FOR FRENCH CLEAT 14 (2× #8 SCREWS):", fill=(20, 83, 45), font=font(19, bold=True))
    d.text((1080, 1192), "• Horizontal Screw Spacing:  56.0 mm (2.20\" / 2-3/16\") apart (±3 mm leveling slots!)", fill=(24, 26, 31), font=font(18, bold=True))
    d.text((1080, 1226), "• Vertical Screw Height:     72.0 mm (2.83\" / 2-13/16\") UP from desired bottom of sconce", fill=(24, 26, 31), font=font(18, bold=True))
    d.text((1080, 1260), "• Cleat Outer Size:          104.4 × 64.0 × 7.5 mm (4.11\" × 2.52\" × 0.30\") — 45° bevel UP!", fill=(71, 85, 105), font=font(17, bold=False))
    d.text((1080, 1296), "• Rear Condensation Weeps:   3 molded bottom-wall slots (X = -73.8, 0, +73.8 mm)", fill=(71, 85, 105), font=font(17, bold=False))

    out_png = os.path.join(BRAIN_DIR, "opt2a_final_part_dimensions_sheet.png")
    sheet.save(out_png, optimize=True)
    print(f"Saved {out_png}")


if __name__ == "__main__":
    main()
