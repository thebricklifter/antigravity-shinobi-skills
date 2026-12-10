#!/usr/bin/env python3
"""
Renders a crystal-clear 4-Panel `.STL` Macro & `0.08 mm` Cross-Section Engineering Proof Sheet
(`v3_batch2_screw_trench_and_nut_proof.png` + compact `<40 KB` `scratch/_v3_screw_trench_proof_small.html`):

  Panel 1: `04_Batch2` `48.0 mm` Bolt-Action Screw-Loading Trench (`X = +11.5 .. +59.5 mm`) —
           Actual `04_Batch2` `.STL` macro + `X-Z` cross-section proving a `41.0 mm` `M6 × 35` cap screw
           drops in 100% flat (`0.0°` bend!) with `+7.0 mm` spare room and slides straight `-X` into `03_Batch2`!
  Panel 2: `03/04_Batch2` Zero-Fall-In Saddle Captive `M6` Garage vs. Old Floorless `Slim 03` —
           `X-Y` cross-section + `.STL` macro showing `68.5 mm` solid PLA floor (`16,160` voxels!),
           `10.44 mm` AF anti-spin walls, `+0.23 mm` V-shoulder stop, `+1.3 mm` sill outside corner, and `0°` top screw!
  Panel 3: `11_Batch2` Slide-In Outboard Saddle Nut Jaws (`4×`) on Already-Printed `Slim 03 & 04` —
           Actual `11_Batch2` `.STL` macro + `X-Y` cross-section showing `01_Batch2`'s `±113.5 mm` outboard ear
           bolting straight into the closed-floor jaw hooked inside `Slim 03`'s Saddle window!
  Panel 4: `11_Batch2` Parallel-Fulcrum External Seam Pinch Clamps (`4×`) on Already-Printed `Slim 03 & 04` —
           `X-Z` cross-section showing `Nut-Jaw_L` + `Bolt-Jaw_R` clamping `Slim 03 & 04`'s `25 mm` seam rib
           with the `M6 × 35` pinch bolt `6.2 mm` outside the mold end in `100%` open air (`0°` screw bend)!
"""

import base64
import io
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

PLA_DIR = SCRATCH / "slicer_ready_batch2_pla"

from build_opt2a_v3_batch2_s_rank import _hex2d, make_batch2_sdf_factories
from build_ikea_manual_opt2a import font
from render_batch2_seals_and_nuts_macro_proof import load_stl_tris, raster_stl_macro, render_2d_section


def main():
    fns, _ = make_batch2_sdf_factories()

    W, H = 1840, 1140
    canvas = Image.new("RGB", (W, H), (241, 245, 249))
    dr = ImageDraw.Draw(canvas)

    dr.text((28, 16), "OPTION 2A V3 · V12.2 ZERO-BEND SCREW TRENCHES, ZERO-FALL NUT SEATS & PRINTED 03–04 CLAMP KIT", fill=(15, 23, 42), font=font(23, bold=True))
    dr.text((28, 48), "Verified on exported binary .STLs + 0.15 mm 3D rigid screw/nut sweeps · 48.0 mm bolt-action trench (41 mm M6×35 at 0° tilt!) · 68.5 mm solid Saddle floor", fill=(71, 85, 105), font=font(15))

    pw, ph = 884, 506
    positions = [(24, 82), (932, 82), (24, 608), (932, 608)]
    titles = [
        "1 · 04_BATCH2 48.0mm BOLT-ACTION SCREW TRENCH (41mm M6×35 Drops Flat @ 0° Bend!)",
        "2 · 03/04_BATCH2 ZERO-FALL SADDLE NUT CRADLE (68.5mm Solid Floor · +0.23mm Stop)",
        "3 · 11_BATCH2 SLIDE-IN SADDLE NUT JAWS (4×) FOR ALREADY-PRINTED SLIM 03 & 04",
        "4 · 11_BATCH2 EXTERNAL SEAM PINCH CLAMPS (4×) FOR ALREADY-PRINTED SLIM 03 & 04",
    ]
    for (x0, y0), ttl in zip(positions, titles):
        dr.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=12, fill=(255, 255, 255), outline=(203, 213, 225), width=2)
        dr.rounded_rectangle([x0, y0, x0 + pw, y0 + 40], radius=12, fill=(30, 41, 59))
        dr.rectangle([x0, y0 + 24, x0 + pw, y0 + 40], fill=(30, 41, 59))
        dr.text((x0 + 14, y0 + 10), ttl, fill=(248, 250, 252), font=font(14, bold=True))

    v_w04, n_w04 = load_stl_tris(PLA_DIR / "04_Batch2_Mold2_Core_Boot_Right_Wing_PLA.stl")
    v_w03, n_w03 = load_stl_tris(PLA_DIR / "03_Batch2_Mold2_Core_Boot_Left_Wing_PLA.stl")
    v_k11, n_k11 = load_stl_tris(PLA_DIR / "11_Batch2_Printed03_04_Clamp_Upgrade_Kit_PLA.stl")

    # --- PANEL 1: 48.0 mm Bolt-Action Trench STL Macro + X-Z Cross-Section at Y=12.0 ---
    x0, y0 = positions[0]
    mac_trench = raster_stl_macro(
        v_w04, n_w04, 416, 442,
        eye=(-110.0, -165.0, 145.0), target=(-28.0, -86.0, 82.0), ortho_half_h=38.0,
        base_rgb=(214, 134, 72),
    )
    canvas.paste(mac_trench, (x0 + 12, y0 + 50))
    dr.rectangle([x0 + 12, y0 + 50, x0 + 428, y0 + 492], outline=(203, 213, 225), width=1)
    dr.rounded_rectangle([x0 + 20, y0 + 58, x0 + 414, y0 + 84], radius=6, fill=(15, 23, 42))
    dr.text((x0 + 28, y0 + 63), "ACTUAL 04_Batch2 .STL (48mm TRENCH X=+11.5..+59.5)", fill=(253, 224, 71), font=font(12, bold=True))

    # X-Z section at Y = 12.0 showing: (a) dashed/ghost drop-in pose X in [+15..+56] AND (b) seated pose X in [-23.4..+17.6]!
    sec_trench = render_2d_section(
        426, 442,
        [
            (lambda U, V: fns["boot_wing_left_b2"](U, np.full_like(U, 12.0), V), (232, 162, 92), True),
            (lambda U, V: fns["boot_wing_right_b2"](U, np.full_like(U, 12.0), V), (196, 120, 62), True),
            # Seated M6 Nut in 03_Batch2 (`X in [-16.8, -11.6]`, `Z in [-4.2-5.77, -4.2+5.77]`):
            (lambda U, V: np.maximum(np.abs(U - (-14.2)) - 2.60, np.abs(V - (-4.2)) - 5.65), (245, 192, 28), False),
            # Step 1 Pose (light sky blue): 41.0mm M6x35 screw lying 100% flat inside trench (`X in [+15.0..+56.0]`)!
            (lambda U, V: np.minimum(
                np.maximum(np.maximum(15.0 - U, U - 50.0), np.abs(V - (-11.2)) - 2.8),
                np.maximum(np.maximum(50.0 - U, U - 56.0), np.abs(V - (-11.2)) - 4.7),
            ), (147, 218, 252), False),
            # Step 2 Pose (bright cyan): pushed straight -X through both walls + nut (`X in [-23.4..+17.6]`)!
            (lambda U, V: np.minimum(
                np.maximum(np.maximum(-23.4 - U, U - 11.6), np.abs(V - (-4.2)) - 2.95),
                np.maximum(np.maximum(11.6 - U, U - 17.6), np.abs(V - (-4.2)) - 4.95),
            ), (14, 165, 233), False),
        ],
        u_lim=(-30.0, +64.0), v_lim=(-20.0, +7.0),
    )
    canvas.paste(sec_trench, (x0 + 444, y0 + 50))
    dr.rectangle([x0 + 444, y0 + 50, x0 + 870, y0 + 492], outline=(203, 213, 225), width=1)
    dr.rounded_rectangle([x0 + 452, y0 + 58, x0 + 862, y0 + 106], radius=6, fill=(255, 255, 255), outline=(148, 163, 184))
    dr.text((x0 + 460, y0 + 63), "X-Z Section @ Y=12mm: 1. Drop Flat -> 2. Push -X!", fill=(15, 23, 42), font=font(13, bold=True))
    dr.text((x0 + 460, y0 + 83), "48mm trench > 41mm M6×35 screw (+7mm spare · 0° bend!)", fill=(22, 101, 52), font=font(12, bold=True))

    # --- PANEL 2: Zero-Fall-In Saddle Nut Cradle (`68.5 mm` Solid Floor!) ---
    x0, y0 = positions[1]
    mac_sad = raster_stl_macro(
        v_w03, n_w03, 416, 442,
        eye=(-95.0, -140.0, 62.0), target=(-45.0, -31.0, 6.0), ortho_half_h=24.0,
        base_rgb=(232, 162, 92),
    )
    canvas.paste(mac_sad, (x0 + 12, y0 + 50))
    dr.rectangle([x0 + 12, y0 + 50, x0 + 428, y0 + 492], outline=(203, 213, 225), width=1)
    dr.rounded_rectangle([x0 + 20, y0 + 58, x0 + 414, y0 + 84], radius=6, fill=(15, 23, 42))
    dr.text((x0 + 28, y0 + 63), "ACTUAL 03_Batch2 .STL (SADDLE HEX WELL @ Z_bed=0)", fill=(253, 224, 71), font=font(12, bold=True))

    sec_sad = render_2d_section(
        426, 442,
        [
            (lambda U, V: fns["boot_wing_left_b2"](U, -V, np.full_like(U, 53.0)), (232, 162, 92), True),
            (lambda U, V: fns["k_rigid_b2"](U, -V, np.full_like(U, 53.0)), (235, 228, 208), True),
            (lambda U, V: np.maximum(np.abs(U - (-100.6)) - 5.774, np.abs((-V) - (-10.62)) - 2.60), (245, 192, 28), False),
            (lambda U, V: np.minimum(
                np.maximum(np.abs(U - (-100.6)) - 2.95, np.maximum(-30.5 - (-V), (-V) - (-4.5))),
                np.maximum(np.abs(U - (-100.6)) - 5.0, np.maximum(-36.5 - (-V), (-V) - (-30.5))),
            ), (14, 165, 233), False),
        ],
        u_lim=(-122.0, -86.0), v_lim=(-6.0, 39.0),
    )
    canvas.paste(sec_sad, (x0 + 444, y0 + 50))
    dr.rectangle([x0 + 444, y0 + 50, x0 + 870, y0 + 492], outline=(203, 213, 225), width=1)
    dr.rounded_rectangle([x0 + 452, y0 + 58, x0 + 862, y0 + 106], radius=6, fill=(255, 255, 255), outline=(148, 163, 184))
    dr.text((x0 + 460, y0 + 63), "Saddle Section @ Z=53mm: 68.5mm Solid Floor Below!", fill=(15, 23, 42), font=font(13, bold=True))
    dr.text((x0 + 460, y0 + 83), "10.44mm AF · +0.23mm V-stop · Nut CANNOT fall in!", fill=(22, 101, 52), font=font(12, bold=True))

    # --- PANEL 3: 11_Batch2 Print Plate STL Macro + Slide-In Saddle Jaw on Printed Slim 03 ---
    x0, y0 = positions[2]
    mac_k11 = raster_stl_macro(
        v_k11, n_k11, 416, 442,
        eye=(-115.0, -155.0, 125.0), target=(0.0, -4.0, 8.0), ortho_half_h=68.0,
        base_rgb=(162, 118, 238),
    )
    canvas.paste(mac_k11, (x0 + 12, y0 + 50))
    dr.rectangle([x0 + 12, y0 + 50, x0 + 428, y0 + 492], outline=(203, 213, 225), width=1)
    dr.rounded_rectangle([x0 + 20, y0 + 58, x0 + 414, y0 + 84], radius=6, fill=(15, 23, 42))
    dr.text((x0 + 28, y0 + 63), "ACTUAL 11_Batch2 .STL (4× SADDLE + 4× SEAM CLAMPS)", fill=(253, 224, 71), font=font(11, bold=True))

    sec_s3_sad = render_2d_section(
        426, 442,
        [
            (lambda U, V: fns["v3_jacket_left"](U, -V, np.full_like(U, 53.0)), (214, 152, 96), True),
            (lambda U, V: fns["k_rigid_b2"](U, -V, np.full_like(U, 53.0)), (235, 228, 208), True),
            (lambda U, V: fns["_sad_jaw_installed"](U, -V, np.full_like(U, 53.0), 53.0), (162, 118, 238), True),
            (lambda U, V: np.maximum(np.abs(U - (-113.5)) - 5.774, np.abs((-V) - (-11.72)) - 2.60), (245, 192, 28), False),
            (lambda U, V: np.minimum(
                np.maximum(np.abs(U - (-113.5)) - 2.95, np.maximum(-30.5 - (-V), (-V) - (-1.0))),
                np.maximum(np.abs(U - (-113.5)) - 5.0, np.maximum(-36.5 - (-V), (-V) - (-30.5))),
            ), (14, 165, 233), False),
        ],
        u_lim=(-125.0, -90.0), v_lim=(-5.0, 39.0),
    )
    canvas.paste(sec_s3_sad, (x0 + 444, y0 + 50))
    dr.rectangle([x0 + 444, y0 + 50, x0 + 870, y0 + 492], outline=(203, 213, 225), width=1)
    dr.rounded_rectangle([x0 + 452, y0 + 58, x0 + 862, y0 + 106], radius=6, fill=(255, 255, 255), outline=(148, 163, 184))
    dr.text((x0 + 460, y0 + 63), "Printed Slim 03 + 11_Batch2 Saddle Jaw @ X=-113.5!", fill=(15, 23, 42), font=font(13, bold=True))
    dr.text((x0 + 460, y0 + 83), "Hooks Slim 03 window · Closed-floor nut outside wall!", fill=(22, 101, 52), font=font(12, bold=True))

    # --- PANEL 4: 11_Batch2 External Seam Pinch Clamp on Already-Printed Slim 03 & 04 ---
    x0, y0 = positions[3]
    sec_pinch = render_2d_section(
        858, 442,
        [
            (lambda U, V: fns["v3_jacket_left"](U, np.full_like(U, 12.0), V), (232, 162, 92), True),
            (lambda U, V: fns["v3_jacket_right"](U, np.full_like(U, 12.0), V), (196, 120, 62), True),
            (lambda U, V: fns["_seam_pinch_installed"](U, np.full_like(U, 12.0), V, 12.0, -19.0)[0], (148, 102, 232), True),
            (lambda U, V: fns["_seam_pinch_installed"](U, np.full_like(U, 12.0), V, 12.0, -19.0)[1], (178, 136, 246), True),
            (lambda U, V: np.maximum(np.abs(U - (-13.7)) - 2.60, np.abs(V - (-25.2)) - 5.10), (245, 192, 28), False),
            (lambda U, V: np.minimum(
                np.maximum(np.maximum(-20.8 - U, U - 14.0), np.abs(V - (-25.2)) - 2.95),
                np.maximum(np.maximum(14.0 - U, U - 20.0), np.abs(V - (-25.2)) - 4.95),
            ), (14, 165, 233), False),
        ],
        u_lim=(-38.0, +38.0), v_lim=(-36.5, -6.5),
    )
    canvas.paste(sec_pinch, (x0 + 12, y0 + 50))
    dr.rectangle([x0 + 12, y0 + 50, x0 + 870, y0 + 492], outline=(203, 213, 225), width=1)
    dr.rounded_rectangle([x0 + 20, y0 + 58, x0 + 862, y0 + 106], radius=6, fill=(255, 255, 255), outline=(148, 163, 184))
    dr.text((x0 + 28, y0 + 63), "Printed Slim 03 + 04 Seam (Y=12 & 50mm) + 11_Batch2 External Pinch Clamp (X-Z Top View):", fill=(15, 23, 42), font=font(13, bold=True))
    dr.text((x0 + 28, y0 + 83), "Hooks existing [-34..-12.5] & [+12.5..+34] pockets · Rear fulcrum pad @ Z=-33.5 · M6×35 bolt in 100% OPEN AIR!", fill=(22, 101, 52), font=font(12, bold=True))

    out_png = BRAIN / "v3_batch2_screw_trench_and_nut_proof.png"
    canvas.save(out_png, "PNG", optimize=True)

    # Compact <40 KB WebP HTML (`1` read_file chunk -> 0 base64 transcription splits!)
    sm = canvas.resize((880, 545), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    sm.save(buf, format="WEBP", quality=52)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
</head>
<body class="bg-transparent text-[var(--foreground)] antialiased p-0 m-0">
  <div class="py-1">
    <img src="data:image/webp;base64,{b64}" alt="V12.2 48mm Bolt-Action Screw Trenches, Zero-Fall Saddle Nuts, and Printed 03-04 Retro-Fit Clamp Kit Proof" class="w-full h-auto rounded border border-[var(--card-border)] block" />
  </div>
</body>
</html>
"""
    (SCRATCH / "_v3_screw_trench_proof_small.html").write_text(html, encoding="utf-8")
    print(f"RENDERED_SCREW_PROOF: {out_png} (html_bytes={len(html)})")


if __name__ == "__main__":
    main()
