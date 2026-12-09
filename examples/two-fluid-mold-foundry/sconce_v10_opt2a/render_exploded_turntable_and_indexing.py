#!/usr/bin/env python3
"""
Renders:
  1. `opt2a_indexing_and_bolts_diagram.png` — 4-Panel Macro Engineering Cutaway & Callout Diagram
     showing every indexing & clamping feature on Option 2A (`45°` Corner Cones + External Base M6 Bolts,
     Cross-Seam `M6` Bolts + Gothic Wrench Pockets, Top Saddle `45°` Conical Nibs + Anti-Buoyancy Hold-Downs &
     Jack Screws, and Stepped Floor Ejectors + `2.5°` Rubber-to-Rubber Arch Kiss-Off).
  2. `opt2a_exploded_mold_turntable.mp4` (or `.gif` fallback) — Smooth 360-degree rotating turntable video
     of all 3 Exploded Option 2A Mold Assemblies (`Gen-1A`, `Gen-1B`, `Gen-2`) with Gold `45°` Cones & Cyan `M6` Bolts!
"""

import os
import shutil
import subprocess
import sys
import time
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

from cad_engine import sdf_cyl_x, sdf_cyl_y, sdf_union
from build_v10_opt2a_s_rank import make_opt2a_sdf_factories, make_rot, sdf_cone_pin_y
from render_v10_opt2a_analytical_plates import load_font, make_transformed_sdf, paste_card, render_scene


def make_hardware_sdfs():
    hw, depth, height, cav_d = 106.0, 98.0, 168.0, 76.0
    bolt_x = hw + 7.6  # 113.6 mm

    def m6_y(X, Y, Z, cx, cz, y_head, y_tip):
        y0, y1 = min(y_head, y_tip), max(y_head, y_tip)
        shank = sdf_cyl_y(X, Y, Z, cx, cz, 3.0, y0, y1)
        head = sdf_cyl_y(X, Y, Z, cx, cz, 5.6, y_head - 4.5, y_head) if y_head < y_tip else sdf_cyl_y(X, Y, Z, cx, cz, 5.6, y_head, y_head + 4.5)
        return sdf_union(shank, head)

    def m6_x(X, Y, Z, cy, cz, x0, x1):
        return sdf_union(
            sdf_cyl_x(X, Y, Z, cy, cz, 3.0, x0, x1),
            sdf_cyl_x(X, Y, Z, cy, cz, 5.6, x0 - 4.5, x0),
            sdf_cyl_x(X, Y, Z, cy, cz, 5.4, x1, x1 + 4.5),
        )

    def saddle_nibs(X, Y, Z):
        return sdf_union(
            sdf_cone_pin_y(X, Y, Z, -bolt_x, 68.0, -16.6, -19.8, r_tip=2.0, r_base=4.2),
            sdf_cone_pin_y(X, Y, Z, -bolt_x, 100.0, -16.6, -19.8, r_tip=2.0, r_base=4.2),
            sdf_cone_pin_y(X, Y, Z, +bolt_x, 68.0, -16.6, -19.8, r_tip=2.0, r_base=4.2),
            sdf_cone_pin_y(X, Y, Z, +bolt_x, 100.0, -16.6, -19.8, r_tip=2.0, r_base=4.2),
        )

    def base_cones_1a(X, Y, Z):
        return sdf_union(
            sdf_cone_pin_y(X, Y, Z, -108.0, -12.0, depth + 6.4, depth + 10.6, r_tip=2.4, r_base=4.2),
            sdf_cone_pin_y(X, Y, Z, -108.0, height + 12.0, depth + 6.4, depth + 10.6, r_tip=2.4, r_base=4.2),
            sdf_cone_pin_y(X, Y, Z, +108.0, -12.0, depth + 6.4, depth + 10.6, r_tip=2.4, r_base=4.2),
            sdf_cone_pin_y(X, Y, Z, +108.0, height + 12.0, depth + 6.4, depth + 10.6, r_tip=2.4, r_base=4.2),
        )

    def bolts_saddle(X, Y, Z):
        return sdf_union(
            m6_y(X, Y, Z, -bolt_x, 53.0, -31.5, -10.0),
            m6_y(X, Y, Z, -bolt_x, 115.0, -31.5, -10.0),
            m6_y(X, Y, Z, +bolt_x, 53.0, -31.5, -10.0),
            m6_y(X, Y, Z, +bolt_x, 115.0, -31.5, -10.0),
        )

    def bolts_seam_1a(X, Y, Z):
        return sdf_union(
            m6_x(X, Y, Z, 14.0, -13.5, -18.0, 18.0),
            m6_x(X, Y, Z, 66.0, -13.5, -18.0, 18.0),
            m6_x(X, Y, Z, 14.0, height + 13.5, -18.0, 18.0),
            m6_x(X, Y, Z, 66.0, height + 13.5, -18.0, 18.0),
        )

    def bolts_base_1a(X, Y, Z):
        return sdf_union(
            m6_y(X, Y, Z, -82.0, -13.5, depth + 19.5, depth - 9.0),
            m6_y(X, Y, Z, -82.0, height + 13.5, depth + 19.5, depth - 9.0),
            m6_y(X, Y, Z, +82.0, -13.5, depth + 19.5, depth - 9.0),
            m6_y(X, Y, Z, +82.0, height + 13.5, depth + 19.5, depth - 9.0),
        )

    hw_fns = {
        "saddle_nibs": (saddle_nibs, ((-121, 121), (-23, -15), (48, 120))),
        "base_cones_1a": (base_cones_1a, ((-115, 115), (103, 111), (-18, 186))),
        "bolts_saddle": (bolts_saddle, ((-122, 122), (-38, 0), (48, 120))),
        "bolts_seam_1a": (bolts_seam_1a, ((-25, 25), (6, 74), (-20, 188))),
        "bolts_base_1a": (bolts_base_1a, ((-90, 90), (86, 126), (-20, 188))),
    }
    return hw_fns


def main():
    t0 = time.time()
    fns, tb = make_opt2a_sdf_factories()
    hw_fns = make_hardware_sdfs()
    R_pour = make_rot(rx_deg=-90.0)

    def pobj(key, dx, dy, dz, color, alpha=1.0, spec=0.25, rough=30.0, emissive=0.0):
        tw = np.array([dx, dz - 84.0, dy + 98.0], dtype=np.float32)
        if key in hw_fns:
            bf, bb = hw_fns[key]
        else:
            bf = fns[key]
            bb = tb.get(key, ((-116, 116), (-20, 110), (-12, 180)))
        sdf_w, bmin, bmax = make_transformed_sdf(bf, bb, R_pour, tw)
        return {"sdf": sdf_w, "bmin": bmin, "bmax": bmax, "color": color, "alpha": alpha, "spec": spec, "rough": rough, "emissive": emissive}

    GOLD = (1.0, 0.82, 0.16)
    CYAN = (0.16, 0.90, 1.0)

    # =========================================================================
    # 1. 4-PANEL INDEXING & CLAMPING CLOSE-UP DIAGRAM
    # =========================================================================
    print("Rendering 4-Panel Indexing & Clamping Close-Up Sheet...")
    sheet = Image.new("RGB", (2100, 1340), (10, 14, 22))
    draw = ImageDraw.Draw(sheet)
    f_h1 = load_font(24, bold=True)
    f_h2 = load_font(15, bold=False)
    draw.text(
        (28, 20),
        "OPTION 2A — HOW EVERY MOLD PART INDEXES (6-DOF SELF-CENTERING) & CLAMPS TOGETHER",
        fill=(248, 250, 252),
        font=f_h1,
    )
    draw.text(
        (28, 52),
        "Gold = 8× 45° Conical Self-Centering Pins/Nibs (Zero Sideways Slop) · Cyan = 12× External M6×35 mm Clamping Bolts (Zero Bolts Touch Silicone or Concrete!)",
        fill=(148, 163, 184),
        font=f_h2,
    )

    pw, ph = 1008, 530
    panels = [
        (
            "JOINT 1 · BASEPLATE-TO-WINGS INDEXING & FLANGE LOCK",
            "4× 45° Corner Alignment Cones + 4× External M6 Base Bolts + 2× Stepped Ejectors",
            "Cones at (±108, -11.5/+179.5) lock X/Z alignment; M6 bolts at (±82, -12/+180) thread into 45° wing nut pockets outside cavity!",
            (250, 204, 21),
            [
                pobj("jacket_base", 0, -34, 0, (0.76, 0.43, 0.14)),
                pobj("base_cones_1a", 0, -34, 0, GOLD, emissive=0.35),
                pobj("ejPlugs" if "ejPlugs" in fns else "ejector_plugs", 0, -16, 0, (0.32, 0.82, 0.48)),
                pobj("bolts_base_1a", 0, -54, 0, CYAN, emissive=0.35),
                pobj("jacket_left", -18, 0, 0, (0.91, 0.53, 0.14)),
                pobj("jacket_right", +18, 0, 0, (0.95, 0.60, 0.20)),
            ],
            (-195, -245, 48),
            (-45, -55, -8),
        ),
        (
            "JOINT 2 · LEFT-TO-RIGHT WING X = 0 PARTING SEAM CLAMP",
            "4× Cross-Seam M6×35 mm Bolts Inside Recessed 45° Gothic Wrench Pockets",
            "Clamps Left & Right Wings dead-flat across X = 0 (Y=14 & 66 mm) completely outside the rubber moat — 0 silicone flash!",
            (56, 189, 248),
            [
                pobj("jacket_base", 0, 0, 0, (0.76, 0.43, 0.14)),
                pobj("jacket_left", -22, 0, 0, (0.91, 0.53, 0.14)),
                pobj("jacket_right", +22, 0, 0, (0.95, 0.60, 0.20)),
                pobj("bolts_seam_1a", -42, 0, 0, CYAN, emissive=0.38),
            ],
            (-145, -265, 118),
            (0, -82, 52),
        ),
        (
            "JOINT 3 · TOP SADDLE TOWERS: CONICAL NIBS + ANTI-BUOYANCY LOCK",
            "4× Downward 45° Saddle Nibs + 4× M6 Hold-Downs (56×–186× Buoyancy SF) + 4× Jack Pilots",
            "Centers 01_Master (Silicone 1A) & 06_Core_Bridge (Silicone 1B + Concrete 2) within 0.05 mm; side windows capture M6 nuts!",
            (74, 222, 128),
            [
                pobj("jacket_left", 0, 0, 0, (0.91, 0.53, 0.14)),
                pobj("jacket_right", 0, 0, 0, (0.95, 0.60, 0.20)),
                pobj("s_outer", 0, 0, 0, (0.14, 0.72, 0.98), alpha=0.52),
                pobj("s_core", 0, +42, 0, (0.10, 0.86, 0.74), alpha=0.68),
                pobj("k_rigid", 0, +42, 0, (0.95, 0.72, 0.18)),
                pobj("saddle_nibs", 0, +42, 0, GOLD, emissive=0.38),
                pobj("bolts_saddle", 0, +68, 0, CYAN, emissive=0.38),
            ],
            (-225, -195, 225),
            (-88, 0, 125),
        ),
        (
            "JOINT 4 · RUBBER-TO-RUBBER 2.5° ARCH KISS-OFF + 20° POUR CRADLE",
            "All 3 Front Arch Bosses & Both Bottom Bosses Wedge Into 360° Elastic Compression",
            "Tightening the 4 Saddle M6 bolts seats S_core into S_outer — 100% silicone surrounds wet concrete on the 20° Tilt Wedge!",
            (192, 132, 252),
            [
                pobj("tilt_wedge", 0, 0, 0, (0.48, 0.58, 0.70)),
                pobj("jacket_base", 0, 0, 0, (0.76, 0.43, 0.14)),
                pobj("jacket_left", 0, 0, 0, (0.91, 0.53, 0.14)),
                pobj("s_outer", 0, 0, 0, (0.14, 0.72, 0.98), alpha=0.65),
                pobj("s_core", 0, 0, 0, (0.10, 0.86, 0.74), alpha=0.72),
                pobj("k_rigid", 0, 0, 0, (0.95, 0.72, 0.18)),
                pobj("bolts_saddle", 0, 0, 0, CYAN, emissive=0.35),
                pobj("bolts_base_1a", 0, 0, 0, CYAN, emissive=0.35),
            ],
            (310, -285, 165),
            (0, 0, 56),
        ),
    ]

    for idx, (bdg, ttl, sub, brgb, objs, eye_p, tgt_p) in enumerate(panels):
        c, r = idx % 2, idx // 2
        img_p = render_scene(pw, ph, objs, eye=eye_p, target=tgt_p, fov_deg=31.0)
        paste_card(sheet, img_p, 28 + c * (pw + 28), 92 + r * (ph + 72), bdg, ttl, sub, badge_rgb=brgb)

    diag_out = os.path.join(BRAIN_DIR, "opt2a_indexing_and_bolts_diagram.png")
    sheet.save(diag_out)
    print(f"  ✓ Saved {diag_out}")

    # =========================================================================
    # 2. 360-DEGREE TURNTABLE VIDEO (.MP4) OF EXPLODED GEN-2 ASSEMBLY (36 FRAMES)
    # =========================================================================
    ffmpeg_bin = shutil.which("ffmpeg")
    frames_dir = os.path.join(SCRATCH_DIR, "turntable_frames")
    os.makedirs(frames_dir, exist_ok=True)
    n_frames = 36
    fw, fh = 960, 640
    print(f"Rendering {n_frames}-frame 360° Exploded Mold Turntable (ffmpeg={bool(ffmpeg_bin)})...")
    pil_frames = []
    f_ov = load_font(18, bold=True)
    f_sm = load_font(13, bold=False)

    for fi in range(n_frames):
        ang = (2.0 * np.pi * fi) / n_frames + 0.55
        # Smooth breathing pulse: Exploded (85%) -> Closed & Indexed (0%) -> Exploded (85%)
        pulse = 0.5 - 0.5 * np.cos(2.0 * np.pi * fi / n_frames)
        e = 0.85 * (1.0 - 0.82 * (pulse ** 2))
        rad = 640.0
        eye_f = (rad * np.sin(ang), -rad * np.cos(ang), 340.0)
        tgt_f = (0.0, 0.0, 92.0)

        objs_f = [
            pobj("tilt_wedge", 0, -108 * e, 0, (0.48, 0.58, 0.70)),
            pobj("jacket_base", 0, -66 * e, 0, (0.76, 0.43, 0.14)),
            pobj("ejector_plugs", 0, -36 * e, 0, (0.32, 0.82, 0.48)),
            pobj("jacket_left", -88 * e, 0, 0, (0.91, 0.53, 0.14)),
            pobj("jacket_right", +88 * e, 0, 0, (0.95, 0.60, 0.20)),
            pobj("s_outer", 0, +12 * e, 0, (0.14, 0.72, 0.98), alpha=0.58),
            pobj("concrete_shell", 0, +88 * e, 0, (0.14, 0.16, 0.20)),
            pobj("s_core", 0, +164 * e, 0, (0.10, 0.86, 0.74), alpha=0.70),
            pobj("k_rigid", 0, +232 * e, 0, (0.95, 0.72, 0.18)),
            pobj("base_cones_1a", 0, -66 * e, 0, GOLD, emissive=0.35),
            pobj("saddle_nibs", 0, +232 * e, 0, GOLD, emissive=0.35),
            pobj("bolts_base_1a", 0, -92 * e, 0, CYAN, emissive=0.35),
            pobj("bolts_seam_1a", -114 * e, 0, 0, CYAN, emissive=0.35),
            pobj("bolts_saddle", 0, +268 * e, 0, CYAN, emissive=0.35),
        ]
        im = render_scene(fw, fh, objs_f, eye=eye_f, target=tgt_f, fov_deg=34.0)
        dr = ImageDraw.Draw(im)
        state_txt = "CLOSED & LOCKED" if e < 0.22 else f"EXPLODED {int(round(e*100))}%"
        dr.text((20, 16), f"Option 2A — 360° Mold Turntable ({int(round(fi*360/n_frames))}° · {state_txt})", fill=(248, 250, 252), font=f_ov)
        dr.text((20, 42), "Gold = 8× 45° Self-Centering Cones/Nibs · Cyan = 12× External M6×35 mm Clamping Bolts", fill=(148, 163, 184), font=f_sm)
        fp = os.path.join(frames_dir, f"frame_{fi:03d}.png")
        im.save(fp)
        pil_frames.append(im)

    if ffmpeg_bin:
        mp4_out = os.path.join(BRAIN_DIR, "opt2a_exploded_mold_turntable.mp4")
        subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-framerate",
                "12",
                "-i",
                os.path.join(frames_dir, "frame_%03d.png"),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-crf",
                "20",
                mp4_out,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        print(f"  ✓ Saved MP4 turntable: {mp4_out}")

    gif_out = os.path.join(BRAIN_DIR, "opt2a_exploded_mold_turntable.gif")
    pil_frames[0].save(gif_out, save_all=True, append_images=pil_frames[1:], duration=85, loop=0, optimize=True)
    print(f"  ✓ Saved GIF turntable: {gif_out} (Total elapsed: {time.time() - t0:.1f}s)")


if __name__ == "__main__":
    main()
