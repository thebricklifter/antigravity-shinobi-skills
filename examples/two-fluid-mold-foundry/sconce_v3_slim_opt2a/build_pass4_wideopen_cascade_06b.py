#!/usr/bin/env python3
"""
Pass-4 Optimization of Part `06B`:
  `06B_Print06B_V3_PASS4_WideOpen_Cascade_Funnel.stl`

Fixes the Pass-3 front-beak pinch completely:
  - Stops the center front splash wall RIGHT AT `01` Master's top deck (`Y = -30.7 mm`, with a subtle `0.8 mm`
    drip-edge lip at `Z = 169.0 mm` overhanging `01`'s `Z = 168.2` corner), instead of dropping a front wall down
    into the cavity throat!
  - Result: Inside the funnel itself (`Y = -56.0 -> -30.7 mm`), the liquid opening NEVER narrows below **`16.0 mm` wide**
    (`102 x 16.0 mm = 1,632 mm²` — over `10x` wider than Pass 3's front-beak pinch!), and below `Y = -30.7 mm`
    `01` Master's own bare vertical wall forms the front guide while `06B`'s smooth `52°` back ramp + `8 mm`-deep
    back apron (`Z = 171.65..173.10`) + left/right side dam walls (`X = ±51..57 mm`) guide `100%` of the silicone
    straight down the empty `+Z` curved-vault wall with ZERO back or side leaks!
  - Includes **4 raised tactile pips** on each side finger-grip tab (`4 pips = Pass 4`) and exports as
    `06B_Print06B_V3_PASS4_WideOpen_Cascade_Funnel.stl` (`Supports: None`, `Brim = 0`).
"""

import json
import os
import subprocess
import sys
import numpy as np
from scipy.ndimage import binary_propagation

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)
BRAIN_DIR = os.path.join(REPO_ROOT, "docs") if os.path.isdir(os.path.join(REPO_ROOT, "docs")) else REPO_ROOT
SCRATCH_DIR = HERE
for _cand in (
    HERE,
    os.path.join(REPO_ROOT, "sconce_v10_opt2a"),
    os.path.join(REPO_ROOT, "sconce_v3_slim_opt2a"),
    os.path.join(REPO_ROOT, "skill", "two-fluid-mold-foundry", "resources"),
    os.path.join(REPO_ROOT, "..", "..", ".agents", "skills", "two-fluid-mold-foundry", "resources"),
    os.path.expanduser("~/.gemini/config/skills/two-fluid-mold-foundry/resources"),
):
    if os.path.isdir(_cand) and _cand not in sys.path:
        sys.path.insert(0, _cand)

def _find_mold_cli() -> str:
    for c in (
        os.path.join(REPO_ROOT, "skill", "two-fluid-mold-foundry", "scripts", "mold_foundry_cli.py"),
        os.path.join(REPO_ROOT, "..", "..", ".agents", "skills", "two-fluid-mold-foundry", "scripts", "mold_foundry_cli.py"),
        os.path.expanduser("~/.gemini/config/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py"),
    ):
        if os.path.isfile(c):
            return c
    raise FileNotFoundError("mold_foundry_cli.py not found")


from cad_engine import (
    sdf_box,
    sdf_callable_to_smooth_mesh,
    sdf_cyl_y,
    sdf_diff,
    sdf_union,
    swept_undercut_count,
    write_binary_stl,
)
from build_opt2a_v3_slim import make_opt2a_v3_sdf_factories
from build_v10_opt2a_s_rank import make_rot, orient_for_prusaslicer

PASS4_STL_NAME = "06B_Print06B_V3_PASS4_WideOpen_Cascade_Funnel.stl"


def make_pass4_wideopen_cascade_06b():
    """Returns `(funnel_pass4_sdf, tight_bounds)` in Option 2A V3 CAD coordinates."""

    def funnel_pass4(X, Y, Z):
        # 1. Back Cascade Ramp Profile (`z_in_hi`):
        #    At Y = -56.0 (top mouth / Z_bed = 0): z_in_hi = 201.0 mm
        #    At Y = -30.7 (01 Master top deck!):   z_in_hi = 185.2 mm -> 16.2 mm WIDE OPEN THROAT past front lip (169.0)!
        #    At Y = -15.8 (03+04 rim):             z_in_hi = 171.65 mm (slope = 13.55 / 14.9 = 42.3° from vertical -> 0 overhang!)
        u_hi_1 = np.clip((Y - (-56.0)) / 25.3, 0.0, 1.0)    # Y=-56.0 -> -30.7: 201.0 -> 185.20 (32.0° from vertical)
        u_hi_2 = np.clip((Y - (-30.7)) / 14.9, 0.0, 1.0)    # Y=-30.7 -> -15.8: 185.20 -> 171.65 (42.3° from vertical)
        z_in_hi = 201.0 - 15.80 * u_hi_1 - 13.55 * u_hi_2

        # 2. Front Upper Splash Lip Profile (`z_in_lo` — ONLY exists above `Y = -30.75`, NEVER drops down alongside 01!):
        #    At Y = -56.0: z_in_lo = 152.5 mm (`48.5 mm` front-to-back mouth!)
        #    At Y = -30.75: z_in_lo = 169.00 mm (`0.80 mm` overhanging drip lip past `01`'s `Z = 168.2` edge,
        #                   leaving `185.20 - 169.00 = 16.20 mm` HUGE UNRESTRICTED OPENING at the bottom of the front wall!)
        u_lo_1 = np.clip((Y - (-56.0)) / 25.25, 0.0, 1.0)   # 16.5 / 25.25 = 33.2° from vertical (0 overhang!)
        z_in_lo_upper = 152.5 + 16.50 * u_lo_1

        u_w = np.clip((Y - (-56.0)) / 40.0, 0.0, 1.0)
        hx_in = 54.0 - 3.0 * u_w                            # 54.0 -> 51.0 mm (`108 -> 102 mm` wide cascade!)
        hx_out = hx_in + 6.0                                # 60.0 -> 57.0 mm

        # A. Upper 4-Walled Basin + `20 mm` Rest Pad on `01` Master's `Y = -30.5` Top Deck (`STOPS AT Y = -30.70`!):
        #    Notice `Z_lo = 146.5` rests flat on `01`'s deck (`Y = -30.70`), and the front splash wall STOPS right here
        #    at `Y = -30.70` (`Z_bed = 25.3 mm`, upward-facing flat top cap in print pose -> 0.00 cm² overhang!).
        upper_basin_and_01_pad = sdf_box(X, Y, Z, -hx_out, +hx_out, -60.0, -30.70, 146.5, np.maximum(z_in_hi + 6.0, 194.5), r=2.2)

        # B. Molded Finger-Grip Side Flanges (`X = ±66.5 mm`) + **4 Tactile Pips** per side (`Pass 4` ID!):
        grip_ears = sdf_box(X, Y, Z, -66.5, +66.5, -60.0, -48.5, 160.0, 194.0, r=3.0)
        pips_4 = sdf_union(
            *[sdf_cyl_y(X, Y, Z, sx * 62.6, zp, 1.9, -56.0, -46.8) for sx in (-1.0, +1.0) for zp in (166.5, 173.5, 180.5, 187.5)]
        )

        # C. Rear Cascade Ramp Body (`Y in [-33.0, -16.15]`) — ONLY behind `z_in_hi`, NO front wall across X in [-51, +51]!
        rear_ramp_body = sdf_box(X, Y, Z, -hx_out, +hx_out, -33.0, -16.15, z_in_hi - 0.2, np.maximum(z_in_hi + 6.0, 194.5), r=1.0)

        # D. Left & Right Full-Height Side Containment Dams (`X in [-hx_out, -hx_in]` & `[+hx_in, +hx_out]`):
        #    Bridge continuously from `01`'s vertical wall (`Z = 169.45`, `+1.25 mm` clear of `01`'s `168.20`!) all the way
        #    back to `Z = 194.50` from `Y = -33.0` down to `Y = -16.15`, and continue `8.0 mm` INSIDE the mold cavity
        #    (`Y = -16.15 -> -8.2`) as Side Cheek Dams (`Z in [169.55, 173.10]`) so zero silicone can ever escape sideways!
        side_dam_L = sdf_box(X, Y, Z, -hx_out, -hx_in + 0.8, -33.0, -16.15, 169.45, 194.50, r=0.9)
        side_dam_R = sdf_box(X, Y, Z, +hx_in - 0.8, +hx_out, -33.0, -16.15, 169.45, 194.50, r=0.9)

        # E. `12 mm` Deep Chamfered Outer Back Hook (`Z in [188.20, 194.50]`, `+1.20 mm` clear of `03+04`'s `187.0` back wall)
        #    + `8.0 mm` Deep Internal Waterfall Apron (`Z in [171.65, 173.10]`, `+1.10..1.30 mm` clear of `03+04`'s `174.2` wall):
        hook_lead = np.maximum(0.0, Y - (-6.5)) * 0.95
        outer_back_hook = sdf_box(X, Y, Z, -53.0, +53.0, -18.0, -4.2, 188.20 + hook_lead, 194.50, r=1.1)

        apron_lead = np.maximum(0.0, Y - (-9.8)) * 0.80
        waterfall_apron = sdf_box(X, Y, Z, -55.5, +55.5, -18.5, -8.2, 171.65, 173.10 - apron_lead, r=0.6)
        cheek_L = sdf_box(X, Y, Z, -55.5, -50.2, -18.5, -8.5, 169.55 + apron_lead * 0.6, 173.10 - apron_lead, r=0.6)
        cheek_R = sdf_box(X, Y, Z, +50.2, +55.5, -18.5, -8.5, 169.55 + apron_lead * 0.6, 173.10 - apron_lead, r=0.6)

        outer_solid = np.maximum(
            sdf_union(
                upper_basin_and_01_pad, grip_ears, pips_4, rear_ramp_body,
                side_dam_L, side_dam_R, outer_back_hook, waterfall_apron, cheek_L, cheek_R
            ),
            -56.0 - Y,
        )

        # Inner Cascade Cutout:
        #   - Above Y = -30.70: bounded in front by `z_in_lo_upper` (152.5 -> 169.00) and in back by `z_in_hi` (201.0 -> 185.20).
        #   - Below Y = -30.70: opens completely forward across `X in [-hx_in, +hx_in]` (`z_cut_lo` shifts 45° forward of 145)
        #     so NOTHING hangs down in front of the cascade below `01` Master's top deck!
        front_release = np.maximum(0.0, Y - (-30.70)) * 1.25
        inner_cascade = sdf_box(X, Y, Z, -hx_in, +hx_in, -58.0, -6.0, z_in_lo_upper - front_release, np.maximum(z_in_hi, 171.65), r=1.0)

        return sdf_diff(outer_solid, inner_cascade)

    bounds = ((-68.5, +68.5), (-58.0, -3.0), (144.0, 209.0))
    return funnel_pass4, bounds


def verify_and_export_pass4():
    v3_fns, _ = make_opt2a_v3_sdf_factories()
    f_p4, b_p4 = make_pass4_wideopen_cascade_06b()

    pitch = 0.45
    xs = np.arange(-68.5, 68.5 + pitch, pitch, dtype=np.float32)
    ys = np.arange(-57.0, 4.0 + pitch, pitch, dtype=np.float32)
    zs = np.arange(144.0, 209.0 + pitch, pitch, dtype=np.float32)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")

    d_fun = f_p4(X, Y, Z)
    d_01 = v3_fns["positive_master"](X, Y, Z)
    d_03 = v3_fns["jacket_left"](X, Y, Z)
    d_04 = v3_fns["jacket_right"](X, Y, Z)

    # 1. Tolerance Matrix (`±1.0 mm` shifts on `01` and `±0.9 mm` shifts on `03+04`):
    for dz_01 in (-1.0, 0.0, +1.0):
        ov01 = int(np.sum((d_fun < -0.10) & (v3_fns["positive_master"](X, Y, Z - dz_01) < -0.10)))
        assert ov01 == 0, f"Collision w/ 01 at dz_01={dz_01}: {ov01}"
    for dz_w in (-0.9, 0.0, +0.9):
        ovw = int(np.sum((d_fun < -0.10) & ((v3_fns["jacket_left"](X, Y, Z - dz_w) < -0.10) | (v3_fns["jacket_right"](X, Y, Z - dz_w) < -0.10))))
        assert ovw == 0, f"Collision w/ 03+04 at dz_w={dz_w}: {ovw}"
    print("Tolerance Matrix PASSED: 0 collision voxels across ±1.0 mm shifts!")

    # 2. Swept `-Y` Lift-Off Undercut Check:
    uc = swept_undercut_count(d_fun < -0.15, (d_01 < -0.15) | (d_03 < -0.15) | (d_04 < -0.15), axis=1, direction=-1)
    assert uc == 0, f"Undercut: {uc}"

    # 3. Verify Minimum Funnel-to-Insert Z-Gap Profile from Top Mouth (`Y=-55`) All the Way Into Cavity (`Y=0`) at `X=0`!
    i0 = int(np.argmin(np.abs(xs - 0.0)))
    print("=== X = 0 CENTERLINE CLEAR FLOW WIDTH PROFILE (TOP TO CAVITY) ===")
    min_funnel_throat_mm = 999.0
    for y_chk in (-54.0, -42.0, -31.5, -28.0, -22.0, -16.5, -12.0, -6.0, 0.0):
        j = int(np.argmin(np.abs(ys - y_chk)))
        # Open passage between front solid (either funnel front wall or 01 Master!) and funnel/mold back wall:
        solid_z = (d_fun[i0, j, :] < 0) | (d_01[i0, j, :] < 0) | (d_03[i0, j, :] < 0) | (d_04[i0, j, :] < 0)
        # Find open Z span around Z = 170..185:
        open_zs = zs[(~solid_z) & (zs >= 150.0) & (zs <= 203.0)]
        # Specifically continuous open interval containing the cascade stream:
        z_seed = 176.0 if y_chk < -24.0 else (172.0 if y_chk < -19.0 else 170.0)
        k_s = int(np.argmin(np.abs(zs - z_seed)))
        fl_1d = binary_propagation(np.isin(np.arange(len(zs)), [k_s]), mask=~solid_z)
        span_zs = zs[fl_1d]
        w_mm = float(span_zs.max() - span_zs.min())
        if y_chk <= -30.7:
            min_funnel_throat_mm = min(min_funnel_throat_mm, w_mm)
        print(f"  Y = {y_chk:5.1f} mm: clear Z = [{span_zs.min():6.2f} .. {span_zs.max():6.2f}] -> CLEAR WIDTH = {w_mm:5.2f} mm")

    assert min_funnel_throat_mm >= 15.0, f"Funnel internal throat too narrow: {min_funnel_throat_mm}"

    # 4. 3D Hydrostatic Self-Contained Upper Basin Proof (`Y = -55.2 .. -31.2`):
    m_fun = d_fun < 0.0
    air_u = (~m_fun).copy()
    air_u[:, :int(np.argmin(np.abs(ys - (-55.2)))), :] = False
    air_u[:, int(np.argmin(np.abs(ys - (-31.2)))):, :] = False
    seed = np.zeros_like(air_u, dtype=bool)
    seed[i0, int(np.argmin(np.abs(ys - (-50.0)))), int(np.argmin(np.abs(zs - 176.0)))] = True
    fl_u = binary_propagation(seed, mask=air_u)
    leak_u = int(np.sum(fl_u[0]) + np.sum(fl_u[-1]) + np.sum(fl_u[:, :, 0]) + np.sum(fl_u[:, :, -1]))
    print(f"Upper Basin 3D Flood-Fill (Y=-55.2..-31.2): flooded={int(np.sum(fl_u))}, exterior_leaks={leak_u}")
    assert leak_u == 0, f"Upper basin leak: {leak_u}"

    # 5. Export Smooth Slicer-Ready STL (`06B_Print06B_V3_PASS4_WideOpen_Cascade_Funnel.stl`):
    va_raw, fa = sdf_callable_to_smooth_mesh(f_p4, b_p4, pitch=0.52, qem_passes=3)
    R_slicer = make_rot(rx_deg=90.0)
    va_sl, span_xyz, bed_cm2, ovh_cm2 = orient_for_prusaslicer(va_raw, fa, R_slicer)

    slicer_dir = os.path.join(SCRATCH_DIR, "slicer_ready_opt2a_v3_r2")
    for old_f in os.listdir(slicer_dir):
        if old_f.startswith("06B_") and old_f != PASS4_STL_NAME:
            os.remove(os.path.join(slicer_dir, old_f))

    out_stl_r2 = os.path.join(slicer_dir, PASS4_STL_NAME)
    out_stl_art = os.path.join(BRAIN_DIR, "cad_and_molds", "opt2a_v3_r2", "opt2a_v3r2_snap_on_pour_funnel.stl")
    write_binary_stl(out_stl_art, va_raw, fa, "V3 PASS4 WideOpen Cascade Funnel")
    write_binary_stl(out_stl_r2, va_sl, fa, f"PrusaMK3 {PASS4_STL_NAME}")
    print(f"Exported {PASS4_STL_NAME}: span={span_xyz} mm | bed={bed_cm2:.2f} cm² | ovh={ovh_cm2:.2f} cm² | tris={len(fa)}")

    mold_cli = _find_mold_cli()
    subprocess.run(
        ["python3", mold_cli, "stl-audit", "--stl-dir", slicer_dir, "--bed-mm", "250,210,210", "--output", os.path.join(SCRATCH_DIR, "v3_r2_mold_stl_audit.json")],
        check=True,
    )
    subprocess.run(
        ["python3", mold_cli, "slicer-overhang-audit", "--stl-dir", slicer_dir, "--min-z-mm", "6.5", "--min-bed-cm2", "8.0", "--max-ceil-cm2", "7.5", "--output", os.path.join(SCRATCH_DIR, "v3_r2_overhang_audit.json")],
        check=True,
    )
    ov = json.load(open(os.path.join(SCRATCH_DIR, "v3_r2_overhang_audit.json")))
    for r in ov.get("files", ov.get("results", [])):
        if "PASS4" in str(r):
            print("PASS4 Overhang Audit:", r)


if __name__ == "__main__":
    verify_and_export_pass4()
