#!/usr/bin/env python3
"""
Renders two ultra-minimal, near-wordless visual diagrams for Option 2A V3 Slim:
  1. `v3_minimal_end_state_target.png` — Mounted Target Result + Clean Cutaway/Assembly (minimal labels!)
  2. `v3_minimal_mold_process.png`     — ① Blue Silicone -> ② Green Silicone -> ③ 20° Black Concrete -> ④ Peel & Glow!
"""

import base64
import io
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

from build_opt2a_v3_slim import make_opt2a_v3_sdf_factories
from build_v10_opt2a_s_rank import make_rot
from build_ikea_manual_opt2a import (
    ACCENT_BLUE,
    ACCENT_GREEN,
    ACCENT_RED,
    INK,
    PART_COLORS,
    draw_action_pill,
    draw_thick_arrow,
    font,
    make_transformed_sdf,
    render_cel_inked_3d,
)


def main():
    fns, tb = make_opt2a_v3_sdf_factories()

    def sconce_obj(key, dx=0.0, dy=0.0, dz=0.0, col="concrete", alpha=1.0, emissive=0.0, cut_x0=False):
        bb = tb.get(key, ((-98, 98), (-4, 82), (-4, 172)))

        def clip_fn(wx, wy, wz, lx, ly, lz):
            return wx - dx if cut_x0 else np.full_like(wx, -1e6)

        sdf_w, bmin, bmax = make_transformed_sdf(
            fns[key], bb, None, np.array([dx, dy, dz], dtype=np.float32), clip_fn=(clip_fn if cut_x0 else None)
        )
        rgb = PART_COLORS[col] if isinstance(col, str) else col
        return {"sdf": sdf_w, "bmin": bmin, "bmax": bmax, "color": rgb, "alpha": alpha, "emissive": emissive}

    def mold_obj(key, dx=0.0, dy=0.0, dz=0.0, col="01", alpha=1.0, tilt_deg=0.0, cut_x0=False, z_fill=None):
        R_u = make_rot(rx_deg=-90.0 + tilt_deg)
        tw = np.array([dx, dz - 84.0, dy + 78.0], dtype=np.float32)
        bb = tb.get(key, ((-110, 110), (-34, 92), (-16, 184)))

        def clip_fn(wx, wy, wz, lx, ly, lz):
            c = np.full_like(wx, -1e6)
            if cut_x0:
                c = np.maximum(c, wx - dx)
            if z_fill is not None:
                c = np.maximum(c, wz - float(z_fill))
            return c

        use_clip = clip_fn if (cut_x0 or z_fill is not None) else None
        sdf_w, bmin, bmax = make_transformed_sdf(fns[key], bb, R_u, tw, clip_fn=use_clip)
        rgb = PART_COLORS[col] if isinstance(col, str) else col
        return {"sdf": sdf_w, "bmin": bmin, "bmax": bmax, "color": rgb, "alpha": alpha}

    def dc_cord(X, Y, Z):
        rp = np.hypot(X - 48.0, Y - 27.0) - 6.5
        rw = np.hypot(X - 48.0, Y - 27.0) - 2.3
        return np.minimum(np.maximum(rp, np.maximum(-12.0 - Z, Z - 6.0)), np.maximum(rw, np.maximum(-52.0 - Z, Z + 10.0)))

    # ==========================================================================
    # DIAGRAM 1: MINIMAL END-STATE TARGET (`1520 x 720 px` — Ultra-Clean 2-Up)
    # ==========================================================================
    W1, H1 = 1520, 720
    im1 = Image.new("RGB", (W1, H1), (250, 248, 243))
    d1 = ImageDraw.Draw(im1)

    # Left Card: Mounted Night Glow on Wall
    d1.rounded_rectangle([24, 24, 744, 696], radius=18, fill=(26, 31, 42), outline=INK, width=3)
    lit_render = render_cel_inked_3d(
        696,
        590,
        [
            sconce_obj("concrete_shell", col=(0.19, 0.22, 0.27)),
            sconce_obj("cartridge", col="12", emissive=0.45),
            sconce_obj("glass_cyan", col=(0.10, 0.92, 1.0), alpha=0.93, emissive=0.90),
            sconce_obj("glass_yellow", col=(1.0, 0.90, 0.22), alpha=0.93, emissive=0.90),
            sconce_obj("glass_magenta", col=(0.98, 0.32, 0.95), alpha=0.93, emissive=0.90),
            {"sdf": dc_cord, "bmin": np.array([38, 17, -54], dtype=np.float32), "bmax": np.array([58, 37, 8], dtype=np.float32), "color": (0.10, 0.12, 0.15)},
        ],
        eye=(235.0, 325.0, 108.0),
        target=(4.0, 34.0, 62.0),
        fov_deg=31.0,
        bg_rgb=(26, 31, 42),
    )
    im1.paste(lit_render, (36, 42))
    d1.text((52, 46), "END-STATE TARGET", fill=(250, 204, 21), font=font(22, bold=True))
    draw_action_pill(d1, (384, 654), "186 × 78 × 168 mm  (7.3\" × 3.1\" × 6.6\")", bg_rgb=(255, 255, 255), border_rgb=INK, text_rgb=INK)
    draw_action_pill(d1, (205, 592), "LEFT: Solar Cord", bg_rgb=(219, 234, 254), border_rgb=ACCENT_BLUE, text_rgb=(30, 58, 138))

    # Right Card: Exploded Slide-Together Anatomy (Wall Cleat -> Cartridge + Glass -> Cast Concrete Shell)
    d1.rounded_rectangle([776, 24, 1496, 696], radius=18, fill=(255, 255, 255), outline=INK, width=3)
    exp_render = render_cel_inked_3d(
        696,
        590,
        [
            sconce_obj("french_cleat", 0, -148, 0, col="14"),
            sconce_obj("cartridge", 0, -72, 0, col="12"),
            sconce_obj("keeper_cap", 0, -72, +26, col="13"),
            sconce_obj("glass_cyan", 0, -48, 0, col=(0.12, 0.90, 1.0), alpha=0.90, emissive=0.55),
            sconce_obj("glass_yellow", 0, -48, 0, col=(1.0, 0.90, 0.24), alpha=0.90, emissive=0.55),
            sconce_obj("glass_magenta", 0, -48, 0, col=(0.98, 0.34, 0.94), alpha=0.90, emissive=0.55),
            sconce_obj("concrete_shell", 0, +42, 0, col="concrete"),
        ],
        eye=(340.0, -345.0, 185.0),
        target=(0.0, -35.0, 74.0),
        fov_deg=34.0,
        bg_rgb=(255, 255, 255),
    )
    im1.paste(exp_render, (788, 42))
    d1.text((804, 46), "HOW IT SLIDES TOGETHER", fill=INK, font=font(22, bold=True))
    # Crisp minimal arrows
    draw_thick_arrow(d1, (1055, 425), (1145, 365), ACCENT_RED, width=7)
    draw_thick_arrow(d1, (935, 505), (1015, 452), ACCENT_GREEN, width=7)
    draw_action_pill(d1, (918, 565), "Wall Cleat", bg_rgb=(220, 252, 231), border_rgb=ACCENT_GREEN, text_rgb=(20, 83, 45))
    draw_action_pill(d1, (1120, 565), "Reflector + LED + Glass", bg_rgb=(241, 245, 249), border_rgb=INK, text_rgb=INK)
    draw_action_pill(d1, (1350, 565), "Cast Stone + M6×16", bg_rgb=(226, 232, 240), border_rgb=INK, text_rgb=INK)

    p_target = os.path.join(BRAIN_DIR, "v3_minimal_end_state_target.png")
    im1.save(p_target, optimize=True)
    print(f"Saved {p_target}")

    # ==========================================================================
    # DIAGRAM 2: MINIMAL 4-STEP MOLD PROCESS (`1520 x 720 px` — ① -> ② -> ③ -> ④)
    # ==========================================================================
    W2, H2 = 1520, 720
    im2 = Image.new("RGB", (W2, H2), (250, 248, 243))
    d2 = ImageDraw.Draw(im2)

    cw, ch = 350, 672
    xs = [24 + i * (cw + 24) for i in range(4)]

    # Step 1: Pour Blue Outer Silicone (X=0 cutaway)
    s1 = render_cel_inked_3d(
        cw - 16,
        520,
        [
            mold_obj("jacket_base", 0, 0, 0, "02", cut_x0=True),
            mold_obj("ejector_plugs", 0, 0, 0, "05", cut_x0=True),
            mold_obj("jacket_left", 0, 0, 0, "03", cut_x0=True),
            mold_obj("positive_master", 0, 0, 0, "01", cut_x0=True),
            mold_obj("s_outer", 0, 0, 0, "s_outer", alpha=0.84, cut_x0=True, z_fill=76.0),
        ],
        eye=(345, -310, 185),
        target=(-10, -4, 46),
        fov_deg=33.0,
    )
    ds1 = ImageDraw.Draw(s1)
    draw_thick_arrow(ds1, (118, 92), (145, 205), ACCENT_BLUE, width=8)

    # Step 2: Pour Green Inner Silicone Boot (X=0 cutaway)
    s2 = render_cel_inked_3d(
        cw - 16,
        520,
        [
            mold_obj("boot_base", 0, 0, 0, "08", cut_x0=True),
            mold_obj("boot_cup_left", 0, 0, 0, "09", cut_x0=True),
            mold_obj("k_rigid", 0, 0, 0, "07", cut_x0=True),
            mold_obj("s_core", 0, 0, 0, "s_core", alpha=0.86, cut_x0=True, z_fill=78.0),
        ],
        eye=(335, -300, 185),
        target=(-8, 0, 48),
        fov_deg=33.0,
    )
    ds2 = ImageDraw.Draw(s2)
    draw_thick_arrow(ds2, (118, 92), (148, 205), ACCENT_GREEN, width=8)

    # Step 3: Nest Blue + Green on 20° Wedge & Pour Black Concrete!
    s3 = render_cel_inked_3d(
        cw - 16,
        520,
        [
            mold_obj("tilt_wedge", 0, 0, 0, "11", cut_x0=True, tilt_deg=20.0),
            mold_obj("jacket_base", 0, 0, 0, "02", cut_x0=True, tilt_deg=20.0),
            mold_obj("jacket_left", 0, 0, 0, "03", cut_x0=True, tilt_deg=20.0),
            mold_obj("s_outer", 0, 0, 0, "s_outer", alpha=0.64, cut_x0=True, tilt_deg=20.0),
            mold_obj("s_core", 0, 0, 0, "s_core", alpha=0.70, cut_x0=True, tilt_deg=20.0),
            mold_obj("k_rigid", 0, 0, 0, "07", cut_x0=True, tilt_deg=20.0),
            mold_obj("concrete_shell", 0, 0, 0, "concrete", cut_x0=True, tilt_deg=20.0, z_fill=76.0),
        ],
        eye=(375, -325, 190),
        target=(-10, 4, 46),
        fov_deg=34.0,
    )
    ds3 = ImageDraw.Draw(s3)
    draw_thick_arrow(ds3, (104, 96), (138, 204), ACCENT_RED, width=8)
    draw_thick_arrow(ds3, (175, 305), (225, 190), ACCENT_BLUE, width=5, dashed=True)

    # Step 4: Strip Box & Peel Both Soft Silicone Rubbers Off Stone!
    s4 = render_cel_inked_3d(
        cw - 16,
        520,
        [
            mold_obj("jacket_left", -68, -28, 0, "03"),
            mold_obj("jacket_right", +68, -28, 0, "04"),
            mold_obj("s_outer", 0, -10, 0, "s_outer", alpha=0.74),
            mold_obj("concrete_shell", 0, +72, 0, "concrete"),
            mold_obj("s_core", 0, +138, 0, "s_core", alpha=0.84),
            mold_obj("k_rigid", 0, +192, 0, "07"),
        ],
        eye=(495, -535, 325),
        target=(0, +48, 56),
        fov_deg=34.0,
    )
    ds4 = ImageDraw.Draw(s4)
    draw_thick_arrow(ds4, (167, 175), (167, 88), ACCENT_RED, width=8)
    draw_thick_arrow(ds4, (108, 365), (48, 390), ACCENT_RED, width=6)
    draw_thick_arrow(ds4, (228, 345), (288, 320), ACCENT_RED, width=6)

    steps_meta = [
        ("1", "POUR BLUE RUBBER", "Outer Mold (955 g)", (29, 112, 216), s1),
        ("2", "POUR GREEN RUBBER", "Inner Core (550 g)", (22, 163, 74), s2),
        ("3", "POUR BLACK STONE", "Nest on 20° Wedge", (30, 41, 59), s3),
        ("4", "PEEL & REUSE 50×", "Zero Concrete on PLA!", (225, 45, 57), s4),
    ]

    for idx, (num, ttl, sub, badge_col, simg) in enumerate(steps_meta):
        cx = xs[idx]
        d2.rounded_rectangle([cx, 24, cx + cw, 696], radius=18, fill=(255, 255, 255), outline=INK, width=3)
        im2.paste(simg, (cx + 8, 96))
        d2.ellipse([cx + 16, 38, cx + 68, 90], fill=badge_col, outline=INK, width=2)
        d2.text((cx + 33, 49), num, fill=(255, 255, 255), font=font(26, bold=True))
        d2.text((cx + 82, 42), ttl, fill=INK, font=font(20, bold=True))
        d2.text((cx + 82, 68), sub, fill=(100, 116, 139), font=font(16, bold=True))

        # Big chevron arrow between cards
        if idx < 3:
            ax = cx + cw + 4
            ay = 360
            d2.polygon([(ax, ay - 16), (ax + 16, ay), (ax, ay + 16)], fill=INK)

    p_proc = os.path.join(BRAIN_DIR, "v3_minimal_mold_process.png")
    im2.save(p_proc, optimize=True)
    print(f"Saved {p_proc}")

    # Encode compact high-DPI base64 JPEGs so we can write a crisp <=425px inline HTML viewer!
    b64_map = {}
    for key, im in [("target", im1), ("process", im2)]:
        w_out = 1280
        h_out = int(round(im.height * (w_out / float(im.width))))
        im_r = im.resize((w_out, h_out), Image.LANCZOS)
        buf = io.BytesIO()
        im_r.save(buf, format="JPEG", quality=90, optimize=True)
        b64_map[key] = base64.b64encode(buf.getvalue()).decode("ascii")

    with open(os.path.join(SCRATCH_DIR, "minimal_diagrams_b64.py"), "w", encoding="utf-8") as f:
        f.write(f'B64_TARGET = "{b64_map["target"]}"\nB64_PROCESS = "{b64_map["process"]}"\n')
    print("Encoded base64 payloads cleanly.")


if __name__ == "__main__":
    main()
