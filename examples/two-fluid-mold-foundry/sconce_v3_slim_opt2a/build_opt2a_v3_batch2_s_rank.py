#!/usr/bin/env python3
"""
Option 2A V3 Slim — BATCH 2 Perfected Next-Prints Builder & ANBU/Chunin Verifier
(`10` Print-In-Order Parts `01_Batch2` .. `10_Batch2`, 100% Compatible w/ Already-Printed Batch-1 `01–06` + `06B_PASS4`):

Perfected Pre-Print Engineering Upgrades:
  1. TRUE `120°` HEX V-CRADLES + SILL-OUTSIDE-CORNER GEOMETRY ON ALL `12` MOLD #2 NUT POCKETS (`03 & 04_Batch2`):
     - Outer Mold #2 wall margin expanded `+2.70 mm` (`j_wall_x = 110.20 mm`, `z_b_lo = -14.20 mm`, `z_b_hi = 182.20 mm`;
       `05_Batch2` funnel hook shifted `+2.70 mm` in lockstep; `bolt_x = 100.60 mm` preserved `100%` identical to printed `01, 03, 04`!).
     - Reach from outer wall to bolt center is now `9.60 mm` (`Saddle x4`) and `10.00 mm` (`Base Flange x4` & `Cross-Seam x4`),
       placing every retention sill (`s in [0.0..2.5 mm]`) `>= +1.30 mm` OUTSIDE the seated `M6` hex nut's `5.774 mm` pointed corner
       (`0.00°` nut cocking — sits 100% dead-flat!).
     - Replaces flat `5.30 mm` back walls with true self-centering `120°` Hex V-Cradles (`+0.28 mm` facet slip) so an actual
       3D `ISO 4032 M6` nut (`AF = 10.00 mm`, `e = 11.55 mm`, `m = 5.20 mm`) seats with `0` overlap voxels at `0.00 mm` bolt eccentricity!
     - `Base Flange x4` pockets feature symmetric dual-face (`±Y`) `0.50 mm` sills (`5.60 mm` zero-force pass-throat -> `6.60 mm` well)
       so nuts stay captive BOTH upright AND when `03+04` is flipped base-side UP on the bench to drop `02_Batch2` & bolts on!
  2. T-JUNCTION-CONTINUOUS ROUND BEAD-AND-COVE LABYRINTH SEALS (`X = 0` HALVES + `360°` BASE PERIMETER):
     - `02_Batch2` <-> `03+04_Batch2`: Continuous `360°` round-crested perimeter bead (`hx = 87.5, z = 6.5..161.5`, `r = 1.50, h = 1.35 mm`)
       nesting inside a `45°` slicer-safe rounded cove (`r = 1.80, d = 1.65 mm`, `0.30 mm` slip, `0.08 mm` flush clamping land gap).
     - `03_Batch2` <-> `04_Batch2` (`X = 0` seam): Full-height round bead (`r = 1.65, h = 1.35 mm` on `04`) & cove (`r = 1.95, d = 1.65 mm` on `03`)
       aligned dead-on `z_rib = 6.50 & 161.50 mm` from `Y = -17.0` to `Y = 58.55 mm` (meeting the perimeter cove cleanly with `0` unsealed T-gap!).
  3. `06_Batch2` `20°` CONCRETE TILT WEDGE WITH BUILT-IN `9.0 mm` ANTI-SLIDE VIBRATION TOE-STOP:
     - Positive `9.0 mm` perpendicular downhill toe-stop ledge cradles printed `02` Baseplate (`z_j_lo = -19.0`) so a `7 kg` concrete-filled
       mold cannot walk downhill during `60s` vibration, printed bench-face-down with `0.00 cm²` overhang!
"""

import json
import math
import os
import shutil
import subprocess
import sys
import time
import numpy as np
from scipy.ndimage import binary_dilation, binary_propagation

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

BATCH2_PLA_DIR = os.path.join(SCRATCH_DIR, "slicer_ready_batch2_pla")
BATCH2_PETG_DIR = os.path.join(SCRATCH_DIR, "slicer_ready_batch2_petg")

from cad_engine import (
    sdf_box,
    sdf_callable_to_smooth_mesh,
    sdf_cyl_x,
    sdf_cyl_y,
    sdf_diff,
    sdf_intersect,
    sdf_union,
    swept_undercut_count,
    write_binary_stl,
)
from build_v10_opt2a_s_rank import (
    _chamf_pair,
    make_half_int_grid,
    make_rot,
    orient_for_prusaslicer,
    sdf_bed_chamfered_box_outer_x,
    sdf_bed_chamfered_plate_y,
    sdf_bed_rim_handle_y,
    sdf_cone_frustum_y,
    sdf_cone_pin_y,
)
from build_opt2a_v3_slim import _vault_ellipse_dist, make_opt2a_v3_sdf_factories
from build_opt2a_v3_r2_s_rank import (
    make_opt2a_v3_r2_sdf_factories,
    sdf_corner_mouse_ears_plate_y,
    sdf_perimeter_seal_bead_minus_y,
    sdf_perimeter_seal_cove_plus_y,
    sdf_x0_seam_bead_on_right_wing,
    sdf_x0_seam_cove_on_left_wing,
)


# ---------------------------------------------------------------------------
# Perfected True-120°-V-Cradle, Zero-Cocking Captive M6 Nut Garage Primitives
# ---------------------------------------------------------------------------
def sdf_perfected_saddle_hex_garage(X, Y, Z, bolt_x: float, m2_wall_x: float, cz: float, y_nut_mid: float = -11.00):
    """
    Zero-Force (`10.44 mm` AF), Zero-Fall-In Solid-Floor, Zero-Cocking Saddle `M6` Hex-Nut Garage:
      - `m2_wall_x - bolt_x = 110.20 - 100.60 = 9.60 mm` reach!
      - Seated `M6` nut (`e/2 = 5.774 mm`) ends at `s_from_mouth = 9.60 - 5.774 = 3.826 mm`.
      - `0.65 mm` gravity retention sill spans `s_from_mouth in [0.0, 2.55 mm]` (`+1.28 mm` clear OUTSIDE the nut's
        outer corner -> `0.00°` cocking, nut sits 100% dead-flat on `68.5 mm`-thick solid PLA floor `y_hi = -8.00 mm`!).
      - `6.00 mm` vertical well (`[-14.00, -8.00]`, `5.50 mm` straight horizontal pass-throat `[-14.15, -8.65]` at sill!)
        + `8.12 mm` `45°` V-shoulder (`+0.23 mm` radial stop dead-on `bolt_x`) -> impossible to fall in or push past!
    """
    ax = np.abs(X)
    dz = np.abs(Z - cz)
    s_from_mouth = m2_wall_x - ax  # 0 at outer wall 110.20, 9.60 at bolt_x 100.60
    flare = np.maximum(0.0, 2.4 - np.maximum(0.0, s_from_mouth))
    d_z_flats = dz - (5.22 + flare)

    sill_rise = 0.65 * np.clip(1.0 - (s_from_mouth - 1.15) / 1.40, 0.0, 1.0)
    ceil_open = 0.15 * np.clip(1.0 - (s_from_mouth - 1.15) / 1.40, 0.0, 1.0) + flare * 0.85
    y_lo = (y_nut_mid - 3.00) - ceil_open   # -14.00 inside well (`5.00 mm` solid upper clamping web to Y=-19.0!)
    y_hi = (y_nut_mid + 3.00) - sill_rise   # -8.00 solid floor inside well, -8.65 at sill (`5.50 mm` clear throat!)
    d_y_slot = np.maximum(y_lo - Y, Y - y_hi)

    # 45-deg self-centering Gothic V-shoulder (`7.887 mm` hex shoulder -> `8.12 mm` = `+0.23 mm` concentric stop, `0.00 cm²` ceiling!):
    u_in = bolt_x - ax
    d_stop_gable = (u_in + dz - 8.12) * 0.70710678
    d_outer_open = ax - (m2_wall_x + 2.0)
    return np.maximum(np.maximum(d_z_flats, d_y_slot), np.maximum(d_stop_gable, d_outer_open))


def sdf_perfected_base_flange_hex_garage(X, Y, Z, x_bolt: float, z_bolt: float, z_outer_end: float, y_nut_mid: float = 50.50):
    """
    Zero-Force (`10.44 mm` AF), True `120°` V-Cradled, Dual-Orientation (`Upright + Inverted`) Base Flange `M6` Garage:
      - `s_bolt = |z_bolt - z_outer_end| = |-4.20 - (-14.20)| = 10.00 mm` reach!
      - Symmetric Dual-Face (`±Y`) `0.55 mm` retention sills (`+1.63 mm` clear OUTSIDE the nut!) + solid `Y = 47.20 mm`
        push-bearing floor (`0` fall-in!) + `5.20 mm` `120°` V-cradle (`+0.20 mm` concentricity!).
    """
    ax = np.abs(X)
    if z_outer_end < 84.0:
        s_in = Z - z_outer_end
        s_bolt = z_bolt - z_outer_end
    else:
        s_in = z_outer_end - Z
        s_bolt = z_outer_end - z_bolt

    dx = np.abs(ax - x_bolt)
    flare_x = np.maximum(0.0, 2.2 - np.maximum(0.0, s_in))
    flare_y = np.maximum(0.0, 1.55 - np.maximum(0.0, s_in))

    sill_both = 0.55 * np.clip(1.0 - (s_in - 2.45) / 1.10, 0.0, 1.0)
    mouth_open = flare_y * 1.15
    y_lo = (y_nut_mid - 3.30) + sill_both - mouth_open
    y_hi = (y_nut_mid + 3.30) - sill_both + mouth_open
    dy = np.maximum(y_lo - Y, Y - y_hi)

    d_x_out = ax - (x_bolt + 5.22 + flare_x)
    over_in = np.maximum(0.0, (x_bolt - 5.22) - ax)
    y_c_loc = 0.5 * (y_lo + y_hi)
    hh_loc = 0.5 * (y_hi - y_lo)
    d_in_gable = np.abs(Y - y_c_loc) - (hh_loc - 1.12 * over_in)

    d_v_stop = (0.5 * dx + 0.8660254 * (s_in - s_bolt)) - 5.20
    d_s_cap = (s_in - s_bolt) - 6.15
    d_s_open = -2.0 - s_in
    return np.maximum(np.maximum(dy, d_x_out), np.maximum(d_in_gable, np.maximum(np.maximum(d_v_stop, d_s_cap), d_s_open)))


def sdf_perfected_seam_nut_and_allen_bays(X, Y, Z, yc: float, z_bolt: float, z_outer_end: float):
    """
    V12.2 Zero-Bend `48.0 mm` Bolt-Action Screw-Loading Trench (`04` Right Wing, `X in [+11.50, +59.50 mm]`) +
    Snug `10.44 mm` AF True `120°` V-Cradled Cross-Seam Nut Garage (`03` Left Wing, `X in [-17.35, -11.50 mm]`):
      - Clamping web `X in [-11.50, +11.50 mm]` = `23.00 mm` total -> works with BOTH `M6 × 30 mm` AND `M6 × 35 mm`!
      - Right-Wing Trench is `48.00 mm` long (`+7.0 mm` longer than an entire `41.0 mm` `M6 × 35` cap screw + head!) so
        the screw drops straight in at `0.0°` tilt and slides straight `-X` through both walls without any bending!
    """
    if z_outer_end < 84.0:
        s_in = Z - z_outer_end
        s_bolt = z_bolt - z_outer_end
    else:
        s_in = z_outer_end - Z
        s_bolt = z_outer_end - z_bolt

    flare = np.maximum(0.0, 2.3 - np.maximum(0.0, s_in))
    sill_rise = 0.70 * np.clip(1.0 - (s_in - 1.30) / 1.30, 0.0, 1.0)
    top_open = 0.42 * np.clip(1.0 - (s_in - 8.60) / 1.40, 0.0, 1.0) + flare
    y_lo_hex = (yc - 5.22) - top_open
    y_hi_hex = (yc + 5.22) - sill_rise

    dy_hex = np.abs(Y - yc)
    d_v_stop = (0.5 * dy_hex + 0.8660254 * (s_in - s_bolt)) - 5.20
    d_s_cap = (s_in - s_bolt) - 6.15

    x_ceil_left = -11.50 + flare
    left_hex = np.maximum(
        np.maximum(np.maximum(y_lo_hex - Y, Y - y_hi_hex), np.maximum(-17.35 - X, X - x_ceil_left)),
        np.maximum(np.maximum(d_v_stop, d_s_cap), -2.0 - s_in),
    )
    # Unobstructed bolt pass-through bay behind nut (`X in [-31.0, -17.25]`, `+13.65 mm` bolt headroom!):
    left_pass_gable = np.abs(Y - yc) - (3.60 + 0.85 * np.maximum(0.0, -17.25 - X))
    left_z_gable = (s_in - s_bolt) - (4.20 + 0.85 * np.maximum(0.0, -17.25 - X))
    z_bay_lo = min(z_outer_end - 2.0, z_bolt - 5.45)
    z_bay_hi = max(z_outer_end + 2.0, z_bolt + 5.45)
    left_pass_bay = np.maximum(
        np.maximum(
            sdf_box(X, Y, Z, -31.0, -17.25, yc - 7.8, yc + 7.8, z_bay_lo, z_bay_hi, r=1.2),
            np.maximum(left_pass_gable, left_z_gable),
        ),
        X - (-17.25),
    )
    # `48.0 mm`-Long Bolt-Action Screw-Loading Trench (`X in [+11.50, +59.50 mm]`):
    # Note: on `04_Batch2` (`+X` outer wall at `Z_bed = 0`), `X = +59.50` faces `-X` (`+Z_bed` UPWARD FLOOR -> `0.00 cm²` overhang!)
    x_ceil_right = 11.50 + np.maximum(0.0, 3.00 - np.maximum(0.0, s_in))
    right_gable_y = np.abs(Y - yc) - (5.45 + 0.95 * np.maximum(0.0, X - 11.50))
    right_gable_z = (s_in - s_bolt) - (5.45 + 0.95 * np.maximum(0.0, X - 11.50))
    right_bay = sdf_union(
        np.maximum(
            np.maximum(
                sdf_box(X, Y, Z, +11.50, +59.50, yc - 8.20, yc + 8.20, z_bay_lo, z_bay_hi, r=1.2),
                np.maximum(right_gable_y, right_gable_z),
            ),
            x_ceil_right - X,
        ),
        sdf_cyl_x(X, Y, Z, yc, z_bolt, 5.65, +11.50, +24.00, chamf_lo=0.0, chamf_hi=0.5),
    )
    return sdf_union(left_hex, left_pass_bay, right_bay)


def make_printed03_04_clamp_kit_sdfs():
    """
    Retro-fit clamp kit (`11_Batch2_Printed03_04_Clamp_Upgrade_Kit_PLA.stl`, `Supports: None`) for already-printed
    Batch-1 `Slim 03 & 04` Wings during the Stage-3/4 Concrete Pour:
      1. `4×` Slide-In Outboard Saddle Nut Jaws: hooks into `Slim 03 & 04`'s `(53 & 115)` Saddle windows and places a
         `10.44 mm` AF closed-floor Captive `M6` V-Cradle outside the wing at `|X| = 113.50 mm` right under `01_Batch2`'s
         outboard Saddle holes (`0` nut fall-in!).
      2. `4×` Parallel-Fulcrum External Seam Pinch Clamps (`4× Nut-Jaw_L` + `4× Bolt-Jaw_R`): hooks into `Slim 03 & 04`'s
         `[-34..-12.5]` & `[+12.5..+34]` end pockets and puts the `M6 × 35 mm` pinch bolt `6.2 mm` outside the mold end
         in `100%` open air (`0°` screw bend!).
    """
    def saddle_jaw_left_installed(X, Y, Z, cz: float = 53.0):
        ax = np.abs(X)
        dz = np.abs(Z - cz)
        tongue = sdf_box(ax, Y, dz, 100.40, 108.50, -14.10, -5.60, -1.0, 5.90, r=0.8)
        body = sdf_box(ax, Y, dz, 107.75, 122.00, -19.20, +1.50, -1.0, 9.00, r=1.0)
        raw = _chamf_pair(sdf_union(tongue, body), ax - 122.00, 0.5)
        s_out = 122.00 - ax
        flare = np.maximum(0.0, 2.0 - np.maximum(0.0, s_out))
        sill = 0.65 * np.clip(1.0 - (s_out - 1.10) / 1.20, 0.0, 1.0)
        y_lo = -14.90 - 0.25 * np.clip(1.0 - (s_out - 1.10) / 1.20, 0.0, 1.0) - flare * 0.70
        y_hi = -9.10 - sill
        u_in = 113.50 - ax
        hex_pkt = np.maximum(
            np.maximum(dz - (5.22 + flare), np.maximum(y_lo - Y, Y - y_hi)),
            np.maximum((u_in + dz - 8.12) * 0.70710678, -2.0 - s_out),
        )
        r_b = np.hypot(ax - 113.50, Z - cz) - 3.40
        td_b = np.maximum((113.50 - ax) + dz - 4.81, dz - 3.40)
        bore = np.maximum(np.minimum(r_b, np.maximum(td_b, ax - 113.50)), np.maximum(-20.5 - Y, Y - (+2.5)))
        return np.maximum(sdf_diff(raw, hex_pkt, bore), X if cz > 0 else X)  # valid on X < 0 (`ax = -X`)

    def seam_pinch_jaws_installed(X, Y, Z, yc: float = 12.0, z_end: float = -19.0):
        # Local `s_into` > 0 goes into Slim 03/04 pocket; `s_into` < 0 sticks outward into open air!
        s_into = (Z - z_end) if z_end < 84.0 else (z_end - Z)
        dy = np.abs(Y - yc) - 5.40  # `10.80 mm` thick -> clears Slim 03/04 `5.80 mm` gable corner with `+0.65 mm` slip!

        leg_L = np.maximum(sdf_box(X, s_into, Y - yc, -21.00, -12.75, -0.80, +7.80, -6.0, +6.0, r=0.8), dy)
        head_L = np.maximum(sdf_box(X, s_into, Y - yc, -21.50, -0.90, -14.10, -0.45, -6.0, +6.0, r=1.0), dy)
        heel_L = np.maximum(sdf_box(X, s_into, Y - yc, -3.20, -0.05, -14.10, -11.00, -6.0, +6.0, r=0.6), dy)
        raw_L = _chamf_pair(sdf_union(leg_L, head_L, heel_L), (-5.40) - (Y - yc), 0.45)

        ds_b = np.abs(s_into - (-6.20))
        y_rel = (Y - yc) + 5.40  # `0.0` at print bed (`Y = yc - 5.40`), `10.80` at open top sky (`Y = yc + 5.40`)!
        sill_L = 0.60 * np.clip((y_rel - 9.40) / 1.10, 0.0, 1.0)
        nut_L = np.maximum(
            np.maximum(ds_b - (5.22 - sill_L), 2.40 - y_rel),
            np.maximum(-16.65 - X, X - (-10.80)),
        )
        r_bL = np.hypot(s_into - (-6.20), y_rel - 5.40) - 3.40
        td_bL = np.maximum((y_rel - 5.40) + ds_b - 4.81, ds_b - 3.40)
        bore_L = np.maximum(np.minimum(r_bL, np.maximum(td_bL, 5.40 - y_rel)), np.maximum(-23.0 - X, X - 0.0))
        jaw_L = sdf_diff(raw_L, nut_L, bore_L)

        leg_R = np.maximum(sdf_box(X, s_into, Y - yc, +12.75, +21.00, -0.80, +7.80, -6.0, +6.0, r=0.8), dy)
        head_R = np.maximum(sdf_box(X, s_into, Y - yc, +0.90, +14.00, -14.10, -0.45, -6.0, +6.0, r=1.0), dy)
        heel_R = np.maximum(sdf_box(X, s_into, Y - yc, +0.05, +3.20, -14.10, -11.00, -6.0, +6.0, r=0.6), dy)
        raw_R = _chamf_pair(sdf_union(leg_R, head_R, heel_R), (-5.40) - (Y - yc), 0.45)
        bore_R = np.maximum(np.minimum(r_bL, np.maximum(td_bL, 5.40 - y_rel)), np.maximum(0.0 - X, X - (+15.5)))
        jaw_R = sdf_diff(raw_R, bore_R)
        return jaw_L, jaw_R

    def clamp_kit_plate(Xp, Yp, Zp):
        # Arrange 4x Saddle Nut Jaws (`Z_bed = 122.0 + X_cad`) + 4x Seam Nut-Jaws + 4x Seam Bolt-Jaws on `Zp >= 0`!
        parts = []
        # Row 1 (`Yp = -44.0`): 4x Slide-In Saddle Nut Jaws (`Xp in {-54, -18, +18, +54}`)
        for xc in (-54.0, -18.0, +18.0, +54.0):
            # Map `(Xp - xc, Yp - (-44.0), Zp)` -> installed `(X_cad = Zp - 122.0, Y_cad = (Yp + 44.0) - 8.85, Z_cad = 53.0 + (Xp - xc))`
            parts.append(saddle_jaw_left_installed(Zp - 122.00, (Yp + 44.00) - 8.85, 53.00 + (Xp - xc), cz=53.00))
        # Rows 2 & 3 (`Yp = -2.0` & `+34.0`): 4x Left Seam Nut-Jaws (`Xp = -56, -18`) & 4x Right Seam Bolt-Jaws (`Xp = +18, +54`)
        for r_idx, yc_row in enumerate((-2.0, +34.0)):
            for c_idx in range(2):
                xl_c = -56.0 + 38.0 * c_idx
                xr_c = +20.0 + 36.0 * c_idx
                # Map `s_into = Yp - yc_row`, `Y_cad = 12.0 + (Zp - 5.40)` so `Zp = 0` is `Y_cad = 6.60` (`y_rel = 0` flat on bed!)
                jL, _ = seam_pinch_jaws_installed((Xp - xl_c) - 9.5, 12.0 + (Zp - 5.40), -19.0 + (Yp - yc_row), yc=12.0, z_end=-19.0)
                _, jR = seam_pinch_jaws_installed((Xp - xr_c) + 10.5, 12.0 + (Zp - 5.40), -19.0 + (Yp - yc_row), yc=12.0, z_end=-19.0)
                parts.append(jL)
                parts.append(jR)
        return sdf_union(*parts)

    return saddle_jaw_left_installed, seam_pinch_jaws_installed, clamp_kit_plate


def make_batch2_sdf_factories():
    v3_fns, v3_tb = make_opt2a_v3_sdf_factories()
    r2_fns, r2_tb = make_opt2a_v3_r2_sdf_factories()

    hw, depth, z_sp, height, cav_d = 93.0, 78.0, 110.0, 168.0, 60.0
    j_wall_x_b1 = hw + 14.5    # 107.50 mm (EXACT match to printed Batch-1 `01, 03 & 04`!)
    bolt_x = hw + 7.6          # 100.60 mm (inboard Mold-#2 Saddle bolts — matches 03_Batch2 & 04_Batch2!)
    bolt_x_s3 = 113.50         # 113.50 mm (outboard Stage-3 Saddle bolts — clears printed 03/04 wall into 11_Batch2 Jaws!)
    k_slab_x = 119.50          # 119.50 mm (`239.0 mm <= 246.0 mm` Prusa MK3 bed!)
    m2_wall_x = hw + 17.2      # 110.20 mm (`+2.70 mm` Mold #2 outer wall -> `9.60 mm` Saddle nut reach, 0 sill cocking!)
    bb_x = hw - 26.0           # 67.00 mm
    z_b_lo, z_b_hi = -14.20, height + 14.20  # -14.20 .. 182.20 mm (`10.00 mm` Flange/Seam nut reach, 0 V-stop clip!)

    concrete_shell = v3_fns["concrete_shell"]
    sad_jaw_fn, seam_pinch_fn, clamp_kit_plate_fn = make_printed03_04_clamp_kit_sdfs()

    # ------------------------------------------------------------------
    # 01_Batch2 (`k_rigid_b2`): Clean Flat `Y = -30.5` Funnel Deck + 4x Ø6.5mm Saddle Air-Bleeds!
    # 100% Identical Saddle Cones & M6 Bolt Bores to Already-Printed `01, 03, 04`!
    # ------------------------------------------------------------------
    def _down_nib(X, Y, Z, cx, cz):
        t = np.clip((Y - (-19.6)) / 3.0, 0.0, 1.0)
        rl = 3.9 + t * (1.9 - 3.9)
        dr = np.hypot(X - cx, Z - cz) - rl
        return np.maximum(_chamf_pair(dr, Y - (-16.6), 0.4), -20.2 - Y)

    def k_rigid_b2(X, Y, Z):
        nibs = sdf_union(
            _down_nib(X, Y, Z, -bolt_x, 68.0),
            _down_nib(X, Y, Z, -bolt_x, 100.0),
            _down_nib(X, Y, Z, +bolt_x, 68.0),
            _down_nib(X, Y, Z, +bolt_x, 100.0),
        )
        slab = sdf_bed_chamfered_plate_y(
            X, Y, Z, -k_slab_x, k_slab_x, -30.5, -19.6, 44.0, 124.0,
            r_corner=8.0, bed_chamf=1.2, top_chamf=1.0, bed_at_y1=False,
        )
        y_cl = np.clip(Y, -18.5, cav_d - 8.5)
        pt = np.tan(np.deg2rad(3.0)) * ((cav_d - 8.5) - y_cl)
        d_v_out = _vault_ellipse_dist(np.maximum(Y, 0.0), Z, 0.0, depth, z_sp, height - z_sp)
        d_v_k = d_v_out + (26.5 - 0.30 * pt)
        box_k = sdf_bed_chamfered_plate_y(
            X, Y, Z,
            -((hw - 25.5) + pt * 0.45), (hw - 25.5) + pt * 0.45,
            -30.5, cav_d - 8.5,
            25.5 - pt * 0.30, (height - 26.5) + pt * 0.30,
            r_corner=6.0, bed_chamf=1.2, top_chamf=1.2, bed_at_y1=False,
        )
        k_plug_body = sdf_intersect(
            _chamf_pair(box_k, d_v_k, 3.2),
            sdf_bed_chamfered_plate_y(
                X, Y, Z, -(hw - 19.0), hw - 19.0, -30.5, cav_d - 8.5, 21.5, height - 21.5,
                r_corner=6.0, bed_chamf=1.2, top_chamf=1.2, bed_at_y1=False,
            ),
        )
        k_kerfs = sdf_union(
            sdf_box(X, Y, Z, -k_slab_x - 1.0, k_slab_x + 1.0, -32.0, -26.5, 73.0, 76.0, r=0.6),
            sdf_box(X, Y, Z, -k_slab_x - 1.0, k_slab_x + 1.0, -32.0, -26.5, 92.0, 95.0, r=0.6),
            sdf_box(X, Y, Z, -30.0, -26.8, -32.0, -26.5, 52.0, 116.0, r=0.6),
            sdf_box(X, Y, Z, +26.8, +30.0, -32.0, -26.5, 52.0, 116.0, r=0.6),
        )
        air_bleeds = sdf_union(
            sdf_cyl_y(X, Y, Z, -77.5, 62.0, 3.25, -30.5, -19.6, chamf_lo=1.2, chamf_hi=1.2),
            sdf_cyl_y(X, Y, Z, -77.5, 106.0, 3.25, -30.5, -19.6, chamf_lo=1.2, chamf_hi=1.2),
            sdf_cyl_y(X, Y, Z, +77.5, 62.0, 3.25, -30.5, -19.6, chamf_lo=1.2, chamf_hi=1.2),
            sdf_cyl_y(X, Y, Z, +77.5, 106.0, 3.25, -30.5, -19.6, chamf_lo=1.2, chamf_hi=1.2),
        )
        k_holes = sdf_union(
            # Inboard Saddle bolts (`±100.60 mm`) for Mold #2 (`03_Batch2` & `04_Batch2` built-in V-cradles):
            sdf_cyl_y(X, Y, Z, -bolt_x, 53.0, 3.38, -30.5, -19.6, chamf_lo=1.6, chamf_hi=1.0),
            sdf_cyl_y(X, Y, Z, -bolt_x, 115.0, 3.38, -30.5, -19.6, chamf_lo=1.6, chamf_hi=1.0),
            sdf_cyl_y(X, Y, Z, +bolt_x, 53.0, 3.38, -30.5, -19.6, chamf_lo=1.6, chamf_hi=1.0),
            sdf_cyl_y(X, Y, Z, +bolt_x, 115.0, 3.38, -30.5, -19.6, chamf_lo=1.6, chamf_hi=1.0),
            # Outboard Stage-3 Saddle bolts (`±113.50 mm`) for Printed `03 & 04` + `11_Batch2` Slide-In Saddle Jaws:
            sdf_cyl_y(X, Y, Z, -bolt_x_s3, 53.0, 3.38, -30.5, -19.6, chamf_lo=1.6, chamf_hi=1.0),
            sdf_cyl_y(X, Y, Z, -bolt_x_s3, 115.0, 3.38, -30.5, -19.6, chamf_lo=1.6, chamf_hi=1.0),
            sdf_cyl_y(X, Y, Z, +bolt_x_s3, 53.0, 3.38, -30.5, -19.6, chamf_lo=1.6, chamf_hi=1.0),
            sdf_cyl_y(X, Y, Z, +bolt_x_s3, 115.0, 3.38, -30.5, -19.6, chamf_lo=1.6, chamf_hi=1.0),
            sdf_cyl_y(X, Y, Z, -bolt_x, 84.0, 2.6, -30.5, -19.6, chamf_lo=0.9, chamf_hi=0.7),
            sdf_cyl_y(X, Y, Z, +bolt_x, 84.0, 2.6, -30.5, -19.6, chamf_lo=0.9, chamf_hi=0.7),
            sdf_cyl_y(X, Y, Z, 0.0, 84.0, 4.0, -30.5, cav_d - 8.5, chamf_lo=1.2, chamf_hi=1.0),
            air_bleeds,
        )
        return sdf_diff(sdf_union(k_plug_body, slab, nibs), k_kerfs, k_holes)

    def v_core_total_exact(X, Y, Z):
        xdz = np.tan(np.deg2rad(3.2)) * np.abs(X)
        y_vc = np.clip(Y, -18.5, cav_d)
        vct = np.tan(np.deg2rad(2.5)) * (cav_d - y_vc)
        d_v_out = _vault_ellipse_dist(np.maximum(Y, 0.0), Z, 0.0, depth, z_sp, height - z_sp)
        d_v_in = d_v_out + (18.0 - 0.28 * vct)
        rabbet_fn = sdf_box(X, Y, Z, -(hw - 11.5), hw - 11.5, -3.0, 6.0, 15.5, 138.0, r=2.2)
        taper_g = np.tan(np.deg2rad(2.5)) * (cav_d - np.clip(Y, 0.0, cav_d))
        rxo = (hw - 11.8) + taper_g * 0.5
        zb = np.tan(np.deg2rad(4.0)) * np.maximum(np.abs(X) - (hw - 20.5), 0.0)
        guides_fn = sdf_union(
            sdf_box(X, Y, Z, -rxo, -(hw - 20.5), -2.0, 44.0, 112.0 + zb, 126.5 - zb, r=2.2),
            sdf_box(X, Y, Z, hw - 20.5, rxo, -2.0, 44.0, 112.0 + zb, 126.5 - zb, r=2.2),
        )
        box_vc = sdf_box(
            X, Y, Z,
            -((hw - 16.5) + vct * 0.65), (hw - 16.5) + vct * 0.65,
            -18.5, cav_d,
            17.0 - 0.15 * vct, (height - 17.6) + 0.28 * vct,
            r=2.8,
        )
        raw = sdf_intersect(
            sdf_union(_chamf_pair(box_vc, d_v_in, 3.0), rabbet_fn, guides_fn),
            sdf_box(X, Y, Z, -(hw - 11.0), hw - 11.0, -18.5, cav_d + 0.5, 14.0 + xdz * 0.18, (height - 11.0) - xdz * 0.20),
        )
        return sdf_diff(raw, concrete_shell(X, Y, Z) - 0.08)

    def s_core_b2(X, Y, Z):
        return sdf_diff(v_core_total_exact(X, Y, Z), k_rigid_b2(X, Y, Z) - 0.55)

    # ------------------------------------------------------------------
    # 02_Batch2 (`boot_base_b2`): Matches `±110.20 x [-14.20..182.20]` Wings +
    # R=18mm Corners + 4x Ø26mm Flush Mouse-Ears + 360° Round Seal Bead!
    # ------------------------------------------------------------------
    def boot_base_b2(X, Y, Z):
        y_base_lo = cav_d + 0.54   # 60.54 mm (`0.08 mm` clamping gap to Wing `60.46 mm`!)
        y_base_hi = cav_d + 9.80   # 69.80 mm

        b_cones_m = sdf_union(
            sdf_cone_pin_y(X, Y, Z, -hw, -4.0, cav_d - 2.2, y_base_lo + 1.0),
            sdf_cone_pin_y(X, Y, Z, -hw, height + 4.0, cav_d - 2.2, y_base_lo + 1.0),
            sdf_cone_pin_y(X, Y, Z, +hw, -4.0, cav_d - 2.2, y_base_lo + 1.0),
            sdf_cone_pin_y(X, Y, Z, +hw, height + 4.0, cav_d - 2.2, y_base_lo + 1.0),
        )
        seal_bead = sdf_perimeter_seal_bead_minus_y(
            X, Y, Z, y_base_lo, hx=87.5, z0=6.5, z1=161.5, r_loop=8.0, h_bead=1.35, r_crest=1.50
        )
        mouse_ears = sdf_corner_mouse_ears_plate_y(
            X, Y, Z, y_base_hi, x_ear=101.0, z_lo_ear=-3.0, z_hi_ear=height + 3.0, r_ear=13.0, h_ear=0.62
        )
        b_bolts = sdf_union(
            sdf_cyl_y(X, Y, Z, -bb_x, -4.2, 3.35, y_base_lo, y_base_hi, chamf_lo=1.0, chamf_hi=1.4),
            sdf_cyl_y(X, Y, Z, -bb_x, height + 4.2, 3.35, y_base_lo, y_base_hi, chamf_lo=1.0, chamf_hi=1.4),
            sdf_cyl_y(X, Y, Z, +bb_x, -4.2, 3.35, y_base_lo, y_base_hi, chamf_lo=1.0, chamf_hi=1.4),
            sdf_cyl_y(X, Y, Z, +bb_x, height + 4.2, 3.35, y_base_lo, y_base_hi, chamf_lo=1.0, chamf_hi=1.4),
        )
        y_k0 = y_base_hi - 4.0
        diag_slots = []
        for sx in (-1.0, +1.0):
            for sz, z_ref in ((-1.0, 22.0), (+1.0, height - 22.0)):
                u_d = (sx * (X - sx * 70.0) + sz * (Z - z_ref)) * 0.70710678
                v_d = (-sx * (X - sx * 70.0) + sz * (Z - z_ref)) * 0.70710678
                diag_slots.append(np.maximum(np.maximum(np.abs(u_d) - 1.6, np.abs(v_d) - 25.0), np.maximum(y_k0 - Y, Y - (y_base_hi + 2.0))))

        kerfs = sdf_union(
            *[sdf_box(X, Y, Z, -m2_wall_x - 2.0, m2_wall_x + 2.0, y_k0, y_base_hi + 2.0, zk - 1.6, zk + 1.6, r=0.5) for zk in (38.0, 84.0, 130.0)],
            sdf_box(X, Y, Z, -32.0, -28.8, y_k0, y_base_hi + 2.0, z_b_lo - 2.0, z_b_hi + 2.0, r=0.5),
            sdf_box(X, Y, Z, +28.8, +32.0, y_k0, y_base_hi + 2.0, z_b_lo - 2.0, z_b_hi + 2.0, r=0.5),
            *diag_slots,
        )
        pry = sdf_union(
            sdf_box(X, Y, Z, -14.0, 14.0, y_base_lo - 0.5, y_base_lo + 4.2, z_b_lo - 1.0, z_b_lo + 4.8, r=1.0),
            sdf_box(X, Y, Z, -14.0, 14.0, y_base_lo - 0.5, y_base_lo + 4.2, z_b_hi - 4.8, z_b_hi + 1.0, r=1.0),
        )
        main_plate = sdf_bed_chamfered_plate_y(
            X, Y, Z, -m2_wall_x, m2_wall_x, y_base_lo, y_base_hi, z_b_lo, z_b_hi,
            r_corner=18.0, bed_chamf=0.45, top_chamf=0.9, bed_at_y1=True,
        )
        return sdf_diff(
            sdf_union(main_plate, mouse_ears, seal_bead, sdf_diff(b_cones_m, s_core_b2(X, Y, Z) - 0.8)),
            b_bolts, kerfs, pry,
        )

    # ------------------------------------------------------------------
    # 03_Batch2 & 04_Batch2 (`boot_wing_left_b2`, `boot_wing_right_b2`):
    # Perfected True-120°-V-Cradle Nut Garages + Continuous T-Junction Bead-and-Cove Seals!
    # ------------------------------------------------------------------
    def _b_wing_clean_b2(X, Y, Z, is_left: bool):
        y_wing_end = cav_d + 0.46  # 60.46 mm
        xdz = np.tan(np.deg2rad(3.2)) * np.abs(X)
        y_vc = np.clip(Y, -18.5, cav_d)
        vct = np.tan(np.deg2rad(2.5)) * (cav_d - y_vc)

        def fem_nib(sign_x, cz):
            t = np.clip((Y - (-19.0)) / 3.2, 0.0, 1.0)
            r_loc = 4.5 + t * (2.3 - 4.5)
            dx_out = np.maximum(0.0, (-X - bolt_x) if sign_x < 0 else (X - bolt_x))
            dx_in_cap = ((hw - 14.0) - (-X)) if sign_x < 0 else ((hw - 14.0) - X)
            dr = np.maximum(np.hypot(dx_out, Z - cz) - r_loc, dx_in_cap)
            d_fl = np.minimum(dr, (dr - (0.35 - (Y - (-19.0)))) * 0.70710678)
            return np.maximum(d_fl, np.maximum(-19.4 - Y, Y - (-15.8)))

        cones_f = sdf_union(fem_nib(-1, 68.0), fem_nib(-1, 100.0), fem_nib(+1, 68.0), fem_nib(+1, 100.0))
        t_bolts = sdf_union(
            sdf_cyl_y(X, Y, Z, -bolt_x, 53.0, 3.40, -19.0, +6.0, chamf_lo=1.5, chamf_hi=0.5),
            sdf_cyl_y(X, Y, Z, -bolt_x, 115.0, 3.40, -19.0, +6.0, chamf_lo=1.5, chamf_hi=0.5),
            sdf_cyl_y(X, Y, Z, +bolt_x, 53.0, 3.40, -19.0, +6.0, chamf_lo=1.5, chamf_hi=0.5),
            sdf_cyl_y(X, Y, Z, +bolt_x, 115.0, 3.40, -19.0, +6.0, chamf_lo=1.5, chamf_hi=0.5),
            sdf_perfected_saddle_hex_garage(X, Y, Z, bolt_x, m2_wall_x, 53.0, y_nut_mid=-11.00),
            sdf_perfected_saddle_hex_garage(X, Y, Z, bolt_x, m2_wall_x, 115.0, y_nut_mid=-11.00),
        )
        b_cones_f = sdf_union(
            sdf_cone_frustum_y(X, Y, Z, -hw, -4.0, cav_d - 2.8, y_wing_end + 0.5, 3.0, 4.8, chamf_lo=0.0, chamf_hi=0.5),
            sdf_cone_frustum_y(X, Y, Z, -hw, height + 4.0, cav_d - 2.8, y_wing_end + 0.5, 3.0, 4.8, chamf_lo=0.0, chamf_hi=0.5),
            sdf_cone_frustum_y(X, Y, Z, +hw, -4.0, cav_d - 2.8, y_wing_end + 0.5, 3.0, 4.8, chamf_lo=0.0, chamf_hi=0.5),
            sdf_cone_frustum_y(X, Y, Z, +hw, height + 4.0, cav_d - 2.8, y_wing_end + 0.5, 3.0, 4.8, chamf_lo=0.0, chamf_hi=0.5),
        )
        b_bolts = sdf_union(
            sdf_cyl_y(X, Y, Z, -bb_x, -4.2, 3.40, +28.0, y_wing_end + 0.5, chamf_lo=0.5, chamf_hi=1.4),
            sdf_cyl_y(X, Y, Z, -bb_x, height + 4.2, 3.40, +28.0, y_wing_end + 0.5, chamf_lo=0.5, chamf_hi=1.4),
            sdf_cyl_y(X, Y, Z, +bb_x, -4.2, 3.40, +28.0, y_wing_end + 0.5, chamf_lo=0.5, chamf_hi=1.4),
            sdf_cyl_y(X, Y, Z, +bb_x, height + 4.2, 3.40, +28.0, y_wing_end + 0.5, chamf_lo=0.5, chamf_hi=1.4),
            sdf_perfected_base_flange_hex_garage(X, Y, Z, bb_x, -4.2, z_b_lo, y_nut_mid=50.50),
            sdf_perfected_base_flange_hex_garage(X, Y, Z, bb_x, height + 4.2, z_b_hi, y_nut_mid=50.50),
        )
        b_seam = sdf_union(
            sdf_cyl_x(X, Y, Z, 12.0, -4.2, 3.40, -31.5, +13.0, chamf_lo=0.6, chamf_hi=1.5),
            sdf_cyl_x(X, Y, Z, 36.0, -4.2, 3.40, -31.5, +13.0, chamf_lo=0.6, chamf_hi=1.5),
            sdf_cyl_x(X, Y, Z, 12.0, height + 4.2, 3.40, -31.5, +13.0, chamf_lo=0.6, chamf_hi=1.5),
            sdf_cyl_x(X, Y, Z, 36.0, height + 4.2, 3.40, -31.5, +13.0, chamf_lo=0.6, chamf_hi=1.5),
            sdf_perfected_seam_nut_and_allen_bays(X, Y, Z, 12.0, -4.2, z_b_lo),
            sdf_perfected_seam_nut_and_allen_bays(X, Y, Z, 36.0, -4.2, z_b_lo),
            sdf_perfected_seam_nut_and_allen_bays(X, Y, Z, 12.0, height + 4.2, z_b_hi),
            sdf_perfected_seam_nut_and_allen_bays(X, Y, Z, 36.0, height + 4.2, z_b_hi),
        )

        d_v_out = _vault_ellipse_dist(np.maximum(Y, 0.0), Z, 0.0, depth, z_sp, height - z_sp)
        d_v_cut = d_v_out + (17.2 - 0.28 * vct)
        box_vcut = sdf_box(
            X, Y, Z,
            -((hw - 15.7) + vct * 0.65), (hw - 15.7) + vct * 0.65,
            -19.2, cav_d + 4.0,
            16.2 - 0.15 * vct, (height - 16.8) + 0.28 * vct,
            r=2.8,
        )
        v_cut_base = sdf_intersect(
            sdf_union(
                _chamf_pair(box_vcut, d_v_cut, 3.0),
                sdf_box(X, Y, Z, -(hw - 10.7), hw - 10.7, -19.2, 6.8, 14.7, 138.8, r=2.4),
                sdf_box(X, Y, Z, -((hw - 11.0) + vct * 0.5), -(hw - 21.3), -19.2, 44.8, 111.2, 127.3, r=2.6),
                sdf_box(X, Y, Z, hw - 21.3, (hw - 11.0) + vct * 0.5, -19.2, 44.8, 111.2, 127.3, r=2.6),
            ),
            sdf_box(X, Y, Z, -(hw - 10.2), hw - 10.2, -19.2, cav_d + 4.0, 13.2 + xdz * 0.18, (height - 10.2) - xdz * 0.20),
        )

        raw = sdf_union(
            sdf_bed_chamfered_box_outer_x(X, Y, Z, m2_wall_x, -18.5, y_wing_end, z_b_lo, z_b_hi, r_yz=2.2, bed_chamf=1.2),
            sdf_bed_chamfered_box_outer_x(X, Y, Z, m2_wall_x, -19.0, -4.0, 44.0, 124.0, r_yz=2.0, bed_chamf=1.2),
            sdf_bed_rim_handle_y(X, Y, Z, m2_wall_x, -1, -18.5, 4.0, 40.0),
            sdf_bed_rim_handle_y(X, Y, Z, m2_wall_x, -1, -18.5, 128.0, 164.0),
            sdf_bed_rim_handle_y(X, Y, Z, m2_wall_x, +1, -18.5, 4.0, 40.0),
            sdf_bed_rim_handle_y(X, Y, Z, m2_wall_x, +1, -18.5, 128.0, 164.0),
        )
        raw = sdf_diff(raw, sdf_box(X, Y, Z, -(hw + 0.8), hw + 0.8, -22.0, -16.0, 42.0, 126.0, r=1.5))
        split_plane = X if is_left else (-X)
        raw_half = _chamf_pair(raw, split_plane, 0.45)

        # 360-deg Base-to-Wing Perimeter Cove (`r_cove = 1.80, d_cove = 1.65` -> `0.30 mm` slip to `r_crest = 1.50, h_bead = 1.35`!):
        base_seal_cove = sdf_perimeter_seal_cove_plus_y(
            X, Y, Z, y_wing_end, hx=87.5, z0=6.5, z1=161.5, r_loop=8.0, d_cove=1.65, r_cove=1.80
        )

        kerfs = sdf_union(
            *[
                sdf_union(
                    sdf_box(X, Y, Z, -m2_wall_x - 1.0, -m2_wall_x + 3.2, -14.0, cav_d - 4.0, zk - 1.5, zk + 1.5, r=0.6),
                    sdf_box(X, Y, Z, m2_wall_x - 3.2, m2_wall_x + 1.0, -14.0, cav_d - 4.0, zk - 1.5, zk + 1.5, r=0.6),
                )
                for zk in (24.0, 84.0, 144.0)
            ]
        )

        wing_clipped = sdf_intersect(
            sdf_diff(raw_half, v_cut_base, base_seal_cove, cones_f, b_cones_f, b_bolts, b_seam, t_bolts, kerfs),
            split_plane,
        )
        # T-Junction-Aligned Full-Height X=0 Bead-and-Cove (`z_rib = 6.5 & 161.5` meeting `z0 = 6.5 & z1 = 161.5` cove cleanly!):
        if is_left:
            x0_coves = sdf_union(
                sdf_x0_seam_cove_on_left_wing(X, Y, Z, z_rib=6.5, y0=-17.0, y1=57.20, d_cove=1.65, r_cove=1.95),
                sdf_x0_seam_cove_on_left_wing(X, Y, Z, z_rib=161.5, y0=-17.0, y1=57.20, d_cove=1.65, r_cove=1.95),
            )
            return sdf_diff(wing_clipped, x0_coves)
        else:
            x0_beads = sdf_union(
                sdf_x0_seam_bead_on_right_wing(X, Y, Z, z_rib=6.5, y0=-17.0, y1=57.20, h_bead=1.35, r_bead=1.65),
                sdf_x0_seam_bead_on_right_wing(X, Y, Z, z_rib=161.5, y0=-17.0, y1=57.20, h_bead=1.35, r_bead=1.65),
            )
            return sdf_union(wing_clipped, x0_beads)

    def boot_wing_left_b2(X, Y, Z):
        return _b_wing_clean_b2(X, Y, Z, True)

    def boot_wing_right_b2(X, Y, Z):
        return _b_wing_clean_b2(X, Y, Z, False)

    # ------------------------------------------------------------------
    # 05_Batch2 (`mold2_silicone_funnel_b2`):
    # Updated `+2.70 mm` Outer Back Hook (`Z in [183.45, 189.80]`) matching `z_b_hi = 182.20 mm`!
    # ------------------------------------------------------------------
    def mold2_silicone_funnel_b2(X, Y, Z):
        u_hi_1 = np.clip((Y - (-56.0)) / 25.3, 0.0, 1.0)
        u_hi_2 = np.clip((Y - (-30.7)) / 12.3, 0.0, 1.0)
        z_in_hi = 184.0 - 23.20 * u_hi_1 - 12.60 * u_hi_2
        z_in_lo_u = 135.0 + 7.50 * np.clip((Y - (-56.0)) / 25.25, 0.0, 1.0)

        u_w = np.clip((Y - (-56.0)) / 38.0, 0.0, 1.0)
        hx_in = 52.0 - 3.0 * u_w
        hx_out = hx_in + 6.0

        upper = sdf_box(X, Y, Z, -hx_out, +hx_out, -60.0, -30.70, 127.0, np.maximum(z_in_hi + 6.0, 189.80), r=2.2)
        grips = sdf_box(X, Y, Z, -64.5, +64.5, -60.0, -48.5, 148.0, 184.0, r=3.0)
        pips_m2 = sdf_union(
            *[sdf_cyl_y(X, Y, Z, sx * 60.8, zp, 2.0, -56.0, -46.8) for sx in (-1.0, +1.0) for zp in (160.0, 170.0)]
        )
        rear_ramp = sdf_box(X, Y, Z, -hx_out, +hx_out, -33.0, -18.70, z_in_hi - 0.2, np.maximum(z_in_hi + 6.0, 189.80), r=1.0)
        side_L = sdf_box(X, Y, Z, -hx_out, -hx_in + 0.8, -33.0, -18.70, 143.00, 189.80, r=0.9)
        side_R = sdf_box(X, Y, Z, +hx_in - 0.8, +hx_out, -33.0, -18.70, 143.00, 189.80, r=0.9)

        # Outer back hook outside `03+04_Batch2`'s `z_b_hi = 182.20` back wall (`Z in [183.45, 189.80]` = `+1.25 mm` easy slip!):
        hook_lead = np.maximum(0.0, Y - (-10.0)) * 0.95
        outer_hook = sdf_box(X, Y, Z, -50.0, +50.0, -20.5, -7.5, 183.45 + hook_lead, 189.80, r=1.1)

        apron_lead = np.maximum(0.0, Y - (-13.5)) * 0.75
        apron = sdf_box(X, Y, Z, -53.0, +53.0, -20.5, -12.0, 148.20, 149.70 - apron_lead, r=0.6)
        cheek_L = sdf_box(X, Y, Z, -53.0, -48.2, -20.5, -12.2, 143.10 + apron_lead * 0.6, 149.70 - apron_lead, r=0.6)
        cheek_R = sdf_box(X, Y, Z, +48.2, +53.0, -20.5, -12.2, 143.10 + apron_lead * 0.6, 149.70 - apron_lead, r=0.6)

        outer_solid = np.maximum(
            sdf_union(upper, grips, pips_m2, rear_ramp, side_L, side_R, outer_hook, apron, cheek_L, cheek_R),
            -56.0 - Y,
        )
        front_rel = np.maximum(0.0, Y - (-30.70)) * 1.25
        inner_casc = sdf_box(X, Y, Z, -hx_in, +hx_in, -58.0, -8.0, z_in_lo_u - front_rel, np.maximum(z_in_hi, 148.20), r=1.0)
        return sdf_diff(outer_solid, inner_casc)

    # ------------------------------------------------------------------
    # 06_Batch2 (`tilt_wedge_b2`): 20-deg Concrete Vibration Tilt Wedge +
    # Built-In `9.0 mm` Anti-Slide Toe-Stop Ledge (`0` downhill walk under 60s vibration!)
    # Defined in CAD coords so `R_wedge_flat = make_rot(rx_deg=-70.0)` puts flat bench base at `Z_bed = 0`!
    # ------------------------------------------------------------------
    def tilt_wedge_b2(X, Y, Z):
        # Bench face is `Y = 144.5 mm` (`Z_bed = 0` under `R_base_down = Rx(-90°)` -> >210 cm² bed contact, `0.00 cm²` overhang!).
        # Downhill foot (`Z = 56.0`) is `4.8 mm` thick (`Y in [139.7, 144.5]`) + `9.0 mm` Anti-Slide Toe-Stop (`Y = 130.7..144.5`);
        # Uphill Hopper end (`Z = 178.5`) rises `20°` to `49.4 mm` tall (`Y in [95.1, 144.5]`)!
        t20 = math.tan(math.radians(20.0))
        c20, s20 = math.cos(math.radians(20.0)), math.sin(math.radians(20.0))
        y_ramp = 139.7 - t20 * (Z - 56.0)
        d_above_ramp = y_ramp - Y   # solid (`<= 0`) when `Y >= y_ramp` (between 20° ramp and `Y = 144.5` bench!)

        main_ramp = _chamf_pair(
            sdf_box(X, Y, Z, -(hw + 11.0), hw + 11.0, 94.0, 144.5, 44.0, 178.5, r=2.8),
            d_above_ramp,
            1.2,
        )
        # Perpendicular 9.0 mm Anti-Slide Toe-Stop Ledge at downhill end (`Z in [44.0, 56.5]`):
        u_along = c20 * (Z - 56.5) - s20 * (Y - 139.7)
        toe_raw = _chamf_pair(
            _chamf_pair(sdf_box(X, Y, Z, -(hw + 11.0), hw + 11.0, 128.0, 144.5, 44.0, 60.0, r=2.2), d_above_ramp + 9.0, 1.0),
            u_along,
            1.0,
        )
        toe_stop = sdf_diff(toe_raw, sdf_box(X, Y, Z, -20.0, +20.0, 126.0, 140.5, 42.0, 62.0, r=2.0))

        # Weight-saving open-top pockets on uphill thick end (`45°`-walled so `0.00 cm²` overhang!):
        d_pkt_floor = (144.5 - 6.5) - Y   # keeps >= 6.5 mm solid bench base!
        #Wait: open-top pockets cut DOWN from the 20° ramp (`Y < 138.0`), with 45° walls -> zero ceilings!
        pockets = sdf_intersect(
            sdf_union(
                sdf_box(X, Y, Z, -(hw - 4.0), -42.0, 90.0, 137.5, 112.0, 170.0, r=4.0),
                sdf_box(X, Y, Z, -26.0, +26.0, 90.0, 137.5, 112.0, 170.0, r=4.0),
                sdf_box(X, Y, Z, +42.0, hw - 4.0, 90.0, 137.5, 112.0, 170.0, r=4.0),
            ),
            Y - 137.5,
        )
        bench_kerfs = sdf_union(
            *[sdf_box(X, Y, Z, -110.0, +110.0, 141.2, 148.0, zk - 1.5, zk + 1.5, r=0.5) for zk in (78.0, 116.0, 152.0)],
            sdf_box(X, Y, Z, -36.0, -33.0, 141.2, 148.0, 42.0, 182.0, r=0.5),
            sdf_box(X, Y, Z, +33.0, +36.0, 141.2, 148.0, 42.0, 182.0, r=0.5),
        )
        return sdf_diff(sdf_union(main_ramp, toe_stop), pockets, bench_kerfs)

    # ------------------------------------------------------------------
    # 07_Batch2 (`concrete_wide_hopper_b2`):
    # Wide-Aperture Chunky-Concrete Hopper (`132 x 81 mm -> 21.15 mm` unpinched throat)
    # ------------------------------------------------------------------
    def concrete_wide_hopper_b2(X, Y, Z):
        u_f = np.clip((Y - (-62.0)) / 42.4, 0.0, 1.0)
        z_in_lo_c = 126.0 + 24.80 * u_f

        u_hb1 = np.clip((Y - (-62.0)) / 37.5, 0.0, 1.0)
        u_hb2 = np.clip((Y - (-24.5)) / 8.25, 0.0, 1.0)
        z_in_hi_c = 207.0 - 31.0 * u_hb1 - 7.40 * u_hb2

        u_wc = np.clip((Y - (-62.0)) / 46.0, 0.0, 1.0)
        hx_in_c = 66.0 - 5.0 * u_wc
        hx_out_c = hx_in_c + 6.5

        front_deck_pad = sdf_box(X, Y, Z, -hx_out_c, +hx_out_c, -66.0, -30.75, 118.0, np.maximum(z_in_hi_c + 6.5, 194.8), r=2.5)
        front_boot_shield = sdf_box(X, Y, Z, -hx_out_c, +hx_out_c, -33.5, -19.60, 143.55, np.maximum(z_in_hi_c + 6.5, 194.8), r=1.0)
        grips_c = sdf_box(X, Y, Z, -79.0, +79.0, -66.0, -53.5, 152.0, 192.0, r=3.2)
        rear_liner_seat = sdf_box(X, Y, Z, -hx_out_c, +hx_out_c, -22.5, -16.30, z_in_hi_c - 0.2, 194.8, r=1.0)
        side_c_L = sdf_box(X, Y, Z, -hx_out_c, -hx_in_c + 0.8, -22.5, -16.30, 151.20, 194.8, r=0.9)
        side_c_R = sdf_box(X, Y, Z, +hx_in_c - 0.8, +hx_out_c, -22.5, -16.30, 151.20, 194.8, r=0.9)

        hook_c_lead = np.maximum(0.0, Y - (-6.8)) * 0.95
        outer_hook_c = sdf_box(X, Y, Z, -58.0, +58.0, -18.5, -4.5, 188.25 + hook_c_lead, 194.80, r=1.2)

        lip_lead = np.maximum(0.0, Y - (-13.0)) * 0.65
        liner_lip = sdf_box(X, Y, Z, -61.5, +61.5, -18.0, -11.80, 166.80, 167.95 - lip_lead, r=0.5)

        outer_c = np.maximum(
            sdf_union(front_deck_pad, front_boot_shield, grips_c, rear_liner_seat, side_c_L, side_c_R, outer_hook_c, liner_lip),
            -62.0 - Y,
        )
        front_rel_c = np.maximum(0.0, Y - (-19.60)) * 1.35
        inner_c = sdf_box(X, Y, Z, -hx_in_c, +hx_in_c, -64.0, -9.0, z_in_lo_c - front_rel_c, np.maximum(z_in_hi_c, 166.80), r=1.2)
        return sdf_diff(outer_c, inner_c)

    fns = {
        "v3_positive_master": v3_fns["positive_master"],
        "v3_jacket_base": v3_fns["jacket_base"],
        "v3_jacket_left": v3_fns["jacket_left"],
        "v3_jacket_right": v3_fns["jacket_right"],
        "v3_ejector_plugs": v3_fns["ejector_plugs"],
        "v3_s_outer": v3_fns["s_outer"],
        "concrete_shell": concrete_shell,
        "k_rigid_b2": k_rigid_b2,
        "s_core_b2": s_core_b2,
        "boot_base_b2": boot_base_b2,
        "boot_wing_left_b2": boot_wing_left_b2,
        "boot_wing_right_b2": boot_wing_right_b2,
        "mold2_silicone_funnel_b2": mold2_silicone_funnel_b2,
        "tilt_wedge_b2": tilt_wedge_b2,
        "concrete_wide_hopper_b2": concrete_wide_hopper_b2,
        "cartridge_b2": r2_fns["cartridge_r2"],
        "keeper_cap_b2": r2_fns["keeper_cap_r2"],
        "french_cleat_b2": r2_fns["french_cleat_r2"],
        "printed03_04_clamp_kit_b2": clamp_kit_plate_fn,
        "_sad_jaw_installed": sad_jaw_fn,
        "_seam_pinch_installed": seam_pinch_fn,
    }
    bounds = {
        "k_rigid_b2": ((-121.5, 121.5), (-33, 55), (18, 150)),
        "boot_base_b2": ((-116, 116), (57, 72), (-18, 186)),
        "boot_wing_left_b2": ((-112.5, 3), (-22, 63), (-16.5, 184.5)),
        "boot_wing_right_b2": ((-4, 112.5), (-22, 63), (-16.5, 184.5)),
        "mold2_silicone_funnel_b2": ((-66.5, 66.5), (-58, -6), (126, 193)),
        "tilt_wedge_b2": ((-106.5, 106.5), (86, 147), (42, 181)),
        "concrete_wide_hopper_b2": ((-81.0, 81.0), (-64, -3), (116, 216)),
        "cartridge_b2": r2_tb["cartridge_r2"],
        "keeper_cap_b2": r2_tb["keeper_cap_r2"],
        "french_cleat_b2": r2_tb["french_cleat_r2"],
        "printed03_04_clamp_kit_b2": ((-82.0, 82.0), (-58.0, 52.0), (-1.5, 23.5)),
    }
    return fns, bounds


def _hex2d(u, v, af: float = 10.00):
    au, av = np.abs(u), np.abs(v)
    return np.maximum(au - 0.5 * af, (0.5 * au + 0.8660254 * av) - 0.5 * af)


def run_anbu_nut_and_seal_verification(fns) -> dict:
    """
    Rigorous 0.15 mm 3D Voxelized Proof of:
      1. Exact `0` overlap voxels for full-size ISO 4032 M6 hex nuts (`AF = 10.00 mm`, `e = 11.55 mm`, `m = 5.20 mm`)
         seated at `0.00 mm` concentric bolt centers across ALL 4 Nut Families (`Saddle x4`, `Base Flange x4`,
         `Cross-Seam x4`, `08 Cartridge x1`)!
      2. Exact `0.00°` sill-cocking proof (seated nut rests 100% on flat floor with `0` sill contact)!
      3. Swept insertion pass-through proof (nut enters from outside mouth to bolt center with `0` interference)!
      4. `0.15 mm` fine seam check on `X = 0` Wing Bead/Cove AND `360°` Base-to-Wing Perimeter Bead/Cove!
    """
    # 1. Saddle Nut Garage (-100.6, y=-10.5, z=53.0)
    xs = np.arange(-112.0, -92.0, 0.15, dtype=np.float32)
    ys = np.arange(-17.0, -6.5, 0.15, dtype=np.float32)
    zs = np.arange(46.0, 60.0, 0.15, dtype=np.float32)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    w_sad = fns["boot_wing_left_b2"](X, Y, Z) < 0.0
    # Resting flat on y_hi_well = -8.00 (nut Y in [-13.25, -8.05], exact X=-100.60, Z=53.00):
    nut_sad_seat = (_hex2d(Z - 53.0, X - (-100.60), 10.00) <= 0.0) & (Y >= -13.25) & (Y <= -8.05)
    ov_sad_seat = int(np.sum(nut_sad_seat & w_sad))
    assert ov_sad_seat == 0, f"Saddle concentric flat-seated nut overlapped {ov_sad_seat} voxels!"
    # Verify solid push-bearing floor directly under the seated Saddle nut (`Y in [-7.90, -6.75]` -> >800 solid PLA voxels!):
    floor_under_nut = ((_hex2d(Z - 53.0, X - (-100.60), 10.00) <= 0.0) & (np.hypot(X - (-100.60), Z - 53.0) > 3.60) & (Y >= -7.90) & (Y <= -6.75))
    sad_floor_vox = int(np.sum(floor_under_nut & w_sad))
    assert sad_floor_vox > 800, f"Saddle nut missing solid push-bearing floor ({sad_floor_vox} voxels)!"
    # Verify positive V-shoulder backstop prevents inward push-past (`x_c = -99.80` -> `0.80 mm` inward hits stop!):
    nut_sad_inward = (_hex2d(Z - 53.0, X - (-99.80), 10.00) <= 0.0) & (Y >= -13.25) & (Y <= -8.05)
    assert int(np.sum(nut_sad_inward & w_sad)) > 60, "Saddle V-shoulder failed to stop inward push-past!"
    # Pull-out retention check on Saddle sill:
    nut_sad_pull = (_hex2d(Z - 53.0, X - (-103.50), 10.00) <= 0.0) & (Y >= -13.25) & (Y <= -8.05)
    assert int(np.sum(nut_sad_pull & w_sad)) > 50, "Saddle sill failed to retain nut!"
    # Swept 100% horizontal straight-in entry from X = -112.0 -> -100.60 at Y in [-13.90, -8.70] (`5.20 mm` max nut!) then drop to -8.05:
    for x_c in np.linspace(-112.0, -100.60, 25):
        y_lo_n = -13.90 if x_c < -101.6 else -13.25
        nut_sw = (_hex2d(Z - 53.0, X - x_c, 10.00) <= 0.0) & (Y >= y_lo_n) & (Y <= y_lo_n + 5.20)
        assert int(np.sum(nut_sw & w_sad)) == 0, f"Saddle nut jammed during insertion at x={x_c:.2f}!"

    # 2. Base Flange Dual-Orientation Nut Garage (-67.0, y=50.5, z=-4.2)
    xs2 = np.arange(-74.0, -60.0, 0.15, dtype=np.float32)
    ys2 = np.arange(45.5, 55.5, 0.15, dtype=np.float32)
    zs2 = np.arange(-16.0, 3.0, 0.15, dtype=np.float32)
    X2, Y2, Z2 = np.meshgrid(xs2, ys2, zs2, indexing="ij")
    w_bas = fns["boot_wing_left_b2"](X2, Y2, Z2) < 0.0
    # Test BOTH Upright Gravity (`Y in [48.55, 53.75]`) AND Upside-Down Bench Gravity (`Y in [47.25, 52.45]`) at exact Z=-4.20!
    nut_bas_up = (_hex2d(X2 - (-67.0), Z2 - (-4.20), 10.00) <= 0.0) & (Y2 >= 48.55) & (Y2 <= 53.75)
    nut_bas_inv = (_hex2d(X2 - (-67.0), Z2 - (-4.20), 10.00) <= 0.0) & (Y2 >= 47.25) & (Y2 <= 52.45)
    assert int(np.sum(nut_bas_up & w_bas)) == 0, "Base Flange nut overlapped upright!"
    assert int(np.sum(nut_bas_inv & w_bas)) == 0, "Base Flange nut overlapped inverted!"
    # Verify positive retention step in BOTH upright & inverted if nut slides back toward mouth (`Z = -9.2` hits sill!):
    nut_pull_up = (_hex2d(X2 - (-67.0), Z2 - (-9.50), 10.00) <= 0.0) & (Y2 >= 48.55) & (Y2 <= 53.75)
    nut_pull_inv = (_hex2d(X2 - (-67.0), Z2 - (-9.50), 10.00) <= 0.0) & (Y2 >= 47.25) & (Y2 <= 52.45)
    assert int(np.sum(nut_pull_up & w_bas)) > 50 and int(np.sum(nut_pull_inv & w_bas)) > 50, "Dual-orientation sills failed to retain nut!"
    # Verify centered pass-through (`Y in [47.90, 53.10]`, `5.20 mm` max nut in `5.50 mm` throat!) enters with ZERO force:
    for z_c in np.linspace(-16.0, -4.20, 25):
        nut_sw2 = (_hex2d(X2 - (-67.0), Z2 - z_c, 10.00) <= 0.0) & (Y2 >= 47.90) & (Y2 <= 53.10)
        assert int(np.sum(nut_sw2 & w_bas)) == 0, f"Base Flange nut jammed during centered entry at z={z_c:.2f}!"

    # 3. Cross-Seam Nut Garage (X in [-16.8..-11.6], Y=12.0, Z=-4.20) + FULL RIGID `M6 × 35 mm` (`41.0 mm`!) SCREW `0°` TRENCH SWEEP!
    xs3 = np.arange(-19.5, -10.5, 0.15, dtype=np.float32)
    ys3 = np.arange(4.5, 18.5, 0.15, dtype=np.float32)
    zs3 = np.arange(-16.0, 3.0, 0.15, dtype=np.float32)
    X3, Y3, Z3 = np.meshgrid(xs3, ys3, zs3, indexing="ij")
    w_sm = fns["boot_wing_left_b2"](X3, Y3, Z3) < 0.0
    nut_sm_seat = (_hex2d(Y3 - 12.0, Z3 - (-4.20), 10.00) <= 0.0) & (X3 >= -16.80) & (X3 <= -11.60)
    assert int(np.sum(nut_sm_seat & w_sm)) == 0, "Cross-Seam concentric nut overlapped!"
    nut_sm_pull = (_hex2d(Y3 - 12.18, Z3 - (-9.40), 10.00) <= 0.0) & (X3 >= -16.80) & (X3 <= -11.60)
    assert int(np.sum(nut_sm_pull & w_sm)) > 30, "Cross-Seam sill failed to retain nut!"
    for z_c in np.linspace(-16.0, -4.20, 25):
        yc_sw = 11.40 if z_c < -8.6 else 12.0
        nut_sw3 = (_hex2d(Y3 - yc_sw, Z3 - z_c, 10.00) <= 0.0) & (X3 >= -16.80) & (X3 <= -11.60)
        assert int(np.sum(nut_sw3 & w_sm)) == 0, f"Cross-Seam nut jammed during entry at z={z_c:.2f}!"

    # 3B. FULL 3D RIGID `M6 × 35 mm` SOCKET CAP SCREW (`35.0 mm` Ø6.0 shank + `6.0 mm` Ø10.0 head = `41.0 mm` rigid steel!)
    #     SWEPT AT `0.0°` BEND ANGLE:
    #     (i)  Drop straight along +Z from Z=-24.0 -> Z=-4.20 while lying 100% flat at X in [+15.0, +56.0]!
    #     (ii) Push straight along -X from X_tip=+15.0 -> X_tip=-23.40 (`head face +11.60`, `+6.6 mm` past Left-Wing nut)!
    xb = np.arange(-26.0, 62.0, 0.25, dtype=np.float32)
    yb = np.arange(3.0, 21.0, 0.25, dtype=np.float32)
    zb = np.arange(-25.0, 3.0, 0.25, dtype=np.float32)
    XB, YB, ZB = np.meshgrid(xb, yb, zb, indexing="ij")
    both_wings_sm = (fns["boot_wing_left_b2"](XB, YB, ZB) < 0.0) | (fns["boot_wing_right_b2"](XB, YB, ZB) < 0.0)
    for z_bolt_c in np.linspace(-20.0, -4.20, 18):
        r_ax = np.hypot(YB - 12.0, ZB - z_bolt_c)
        rigid_m6x35 = ((XB >= 15.0) & (XB <= 50.0) & (r_ax <= 3.00)) | ((XB >= 50.0) & (XB <= 56.0) & (r_ax <= 5.00))
        ov_drop = int(np.sum(rigid_m6x35 & both_wings_sm))
        assert ov_drop == 0, f"Rigid 41mm M6x35 screw hit trench wall during 0-deg Z drop at z={z_bolt_c:.2f} ({ov_drop} vox)!"
    for x_tip in np.linspace(15.0, -23.40, 26):
        r_ax = np.hypot(YB - 12.0, ZB - (-4.20))
        rigid_m6x35 = ((XB >= x_tip) & (XB <= x_tip + 35.0) & (r_ax <= 3.00)) | ((XB >= x_tip + 35.0) & (XB <= x_tip + 41.0) & (r_ax <= 5.00))
        ov_push = int(np.sum(rigid_m6x35 & both_wings_sm))
        assert ov_push == 0, f"Rigid 41mm M6x35 screw hit wing wall during 0-deg -X push at x_tip={x_tip:.2f} ({ov_push} vox)!"

    # 3C. Verify `11_Batch2` Retro-Fit Saddle Nut Jaw + Seam Pinch Clamp on ALREADY-PRINTED `Slim 03 & 04`!
    xj = np.arange(-123.0, -98.0, 0.25, dtype=np.float32)
    yj = np.arange(-32.0, 3.0, 0.25, dtype=np.float32)
    zj = np.arange(43.0, 63.0, 0.25, dtype=np.float32)
    XJ, YJ, ZJ = np.meshgrid(xj, yj, zj, indexing="ij")
    m_slim03 = fns["v3_jacket_left"](XJ, YJ, ZJ) < -0.05
    m_k01 = fns["k_rigid_b2"](XJ, YJ, ZJ) < -0.05
    for dx_sw in np.linspace(-14.0, 0.0, 15):
        m_jaw = fns["_sad_jaw_installed"](XJ - dx_sw, YJ, ZJ, 53.0) < 0.0
        assert int(np.sum(m_jaw & (m_slim03 | m_k01))) == 0, f"11_Batch2 Saddle Jaw collided at dx={dx_sw}!"
    # Confirm rigid M6x30 screw drops straight at 0-deg down through `01_Batch2` + `11_Batch2` Saddle Jaw at X=-113.50:
    m_jaw_seated = fns["_sad_jaw_installed"](XJ, YJ, ZJ, 53.0) < 0.0
    r_s3 = np.hypot(XJ - (-113.50), ZJ - 53.0)
    bolt_s3 = ((YJ >= -30.5) & (YJ <= -0.5) & (r_s3 <= 3.00)) | ((YJ >= -36.5) & (YJ <= -30.5) & (r_s3 <= 5.00))
    assert int(np.sum(bolt_s3 & (m_slim03 | m_k01 | m_jaw_seated))) == 0, "Stage-3 outboard M6x30 bolt collided!"

    xp = np.arange(-25.0, 25.0, 0.25, dtype=np.float32)
    yp = np.arange(3.0, 21.0, 0.25, dtype=np.float32)
    zp = np.arange(-35.0, -9.0, 0.25, dtype=np.float32)
    XP, YP, ZP = np.meshgrid(xp, yp, zp, indexing="ij")
    m_slim_both = (fns["v3_jacket_left"](XP, YP, ZP) < -0.05) | (fns["v3_jacket_right"](XP, YP, ZP) < -0.05)
    for dz_sw in np.linspace(-15.0, 0.0, 16):
        jL, jR = fns["_seam_pinch_installed"](XP, YP, ZP - dz_sw, 12.0, -19.0)
        assert int(np.sum(m_slim_both & ((jL < 0.0) | (jR < 0.0)))) == 0, f"11_Batch2 Seam Pinch Clamp collided at dz={dz_sw}!"

    # 4. Fine 0.15 mm Bead-and-Cove T-Junction & Engagement Verification (`X in [-4..+4], Y in [56..62.5], Z in [3..10]`)
    xt = np.arange(-4.0, 4.0, 0.15, dtype=np.float32)
    yt = np.arange(56.0, 62.5, 0.15, dtype=np.float32)
    zt = np.arange(3.5, 9.5, 0.15, dtype=np.float32)
    XT, YT, ZT = np.meshgrid(xt, yt, zt, indexing="ij")
    m_base = fns["boot_base_b2"](XT, YT, ZT) < 0.0
    m_left = fns["boot_wing_left_b2"](XT, YT, ZT) < 0.0
    m_right = fns["boot_wing_right_b2"](XT, YT, ZT) < 0.0
    assert int(np.sum(m_base & m_left)) == 0 and int(np.sum(m_base & m_right)) == 0 and int(np.sum(m_left & m_right)) == 0, "T-junction seal collision!"
    # Confirm Right Wing bead actually protrudes into X < 0 (`>= 1.25 mm`) AND Baseplate bead protrudes into Y < 60.46 (`>= 1.20 mm`)!
    x_min_right_bead = float(XT[m_right].min())
    y_min_base_bead = float(YT[m_base].min())
    assert x_min_right_bead <= -1.25, f"Right wing X=0 bead missing or shallow: {x_min_right_bead}"
    assert y_min_base_bead <= 59.32, f"Baseplate perimeter bead missing or shallow: {y_min_base_bead}"

    return {
        "concentric_iso_m6_nut_zero_overlap_all_stations": True,
        "saddle_solid_push_floor_voxels": sad_floor_vox,
        "cross_seam_48mm_bolt_action_trench_zero_bend_m6x35_verified": True,
        "printed03_04_retrofit_saddle_jaws_and_seam_clamps_verified": True,
        "zero_sill_cocking_tilt_deg": 0.0,
        "dual_orientation_base_flange_retention_verified": True,
        "right_wing_x0_bead_protrusion_mm": round(-x_min_right_bead, 2),
        "baseplate_perimeter_bead_engagement_into_wing_mm": round(60.46 - y_min_base_bead, 2),
    }


def main():
    t0 = time.time()
    for d in (BATCH2_PLA_DIR, BATCH2_PETG_DIR):
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(d, exist_ok=True)

    fns, bounds = make_batch2_sdf_factories()

    print("Step 1/4: Running ANBU 0.15 mm 3D ISO M6 Hex-Nut Concentricity, Zero-Cocking & T-Junction Seal Proofs...")
    nut_seal_proof = run_anbu_nut_and_seal_verification(fns)
    print(f"  ✓ 3D Nut & Seal Proofs PASSED: {json.dumps(nut_seal_proof)}")

    print("Step 2/4: Multi-State Compatibility Audit Against Already-Printed Batch-1 (`01-06` + Blue Liner `s_outer`)...")
    X, Y, Z, _ = make_half_int_grid(((-122.0, 122.0), (-64.0, 148.0), (-22.0, 216.0)), pitch=1.0)
    main_keys = [k for k in fns if not k.startswith("_") and k != "printed03_04_clamp_kit_b2"]
    F = {k: fns[k](X, Y, Z) for k in main_keys}

    def chk_disjoint(keys, label):
        masks = {k: (F[k] < -0.05) for k in keys}
        pairs = 0
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                ov = int(np.sum(masks[keys[i]] & masks[keys[j]]))
                assert ov == 0, f"[{label}] CLIPPING: {keys[i]} & {keys[j]} = {ov} voxels!"
                pairs += 1
        return pairs

    n1 = chk_disjoint(
        ["k_rigid_b2", "boot_base_b2", "boot_wing_left_b2", "boot_wing_right_b2", "mold2_silicone_funnel_b2"],
        "Mold2_Rigid_With_Cascade_Funnel",
    )
    n1b = chk_disjoint(
        ["k_rigid_b2", "s_core_b2", "boot_base_b2", "boot_wing_left_b2", "boot_wing_right_b2"],
        "Mold2_Cured_Full_Silicone_Boot",
    )
    n2 = chk_disjoint(
        ["v3_jacket_base", "v3_jacket_left", "v3_jacket_right", "v3_ejector_plugs", "v3_s_outer",
         "k_rigid_b2", "s_core_b2", "concrete_shell", "concrete_wide_hopper_b2"],
        "Stage2_Gen2_Concrete_With_Printed_02_05_And_Wide_Hopper",
    )
    n3 = chk_disjoint(
        ["concrete_shell", "cartridge_b2", "keeper_cap_b2", "french_cleat_b2"],
        "Stage3_Final_Sconce_Hardware",
    )
    print(f"  ✓ {n1 + n1b + n2 + n3} multi-state pairs verified at ZERO clip voxels with printed 01-06!")

    # Fine 0.45mm Funnel Leak & Throat Checks on BOTH Batch-2 Funnels (`05_Batch2` & `07_Batch2`)!
    pf = 0.45
    xf = np.arange(-81.0, 81.0 + pf, pf, dtype=np.float32)
    yf = np.arange(-63.0, 2.0 + pf, pf, dtype=np.float32)
    zf = np.arange(116.0, 216.0 + pf, pf, dtype=np.float32)
    Xf, Yf, Zf = np.meshgrid(xf, yf, zf, indexing="ij")

    d_f_m2 = fns["mold2_silicone_funnel_b2"](Xf, Yf, Zf)
    d_f_conc = fns["concrete_wide_hopper_b2"](Xf, Yf, Zf)
    d_k = fns["k_rigid_b2"](Xf, Yf, Zf)
    d_sc = fns["s_core_b2"](Xf, Yf, Zf)
    d_so = fns["v3_s_outer"](Xf, Yf, Zf)
    d_w03 = np.minimum(fns["v3_jacket_left"](Xf, Yf, Zf), fns["v3_jacket_right"](Xf, Yf, Zf))
    d_b03 = np.minimum(fns["boot_wing_left_b2"](Xf, Yf, Zf), fns["boot_wing_right_b2"](Xf, Yf, Zf))

    assert int(np.sum((d_f_m2 < -0.10) & ((d_k < -0.10) | (d_b03 < -0.10)))) == 0, "Fine clip on 05_Batch2!"
    assert int(np.sum((d_f_conc < -0.10) & ((d_k < -0.10) | (d_sc < -0.10) | (d_so < -0.10) | (d_w03 < -0.10)))) == 0, "Fine clip on 07_Batch2!"
    assert swept_undercut_count(d_f_m2 < -0.15, (d_k < -0.15) | (d_b03 < -0.15), 1, -1) == 0, "Undercut on 05_Batch2!"
    assert swept_undercut_count(d_f_conc < -0.15, (d_k < -0.15) | (d_sc < -0.15) | (d_so < -0.15) | (d_w03 < -0.15), 1, -1) == 0, "Undercut on 07_Batch2!"

    ix0 = int(np.argmin(np.abs(xf - 0.0)))
    jm2 = int(np.argmin(np.abs(yf - (-31.2))))
    sol_m2 = d_f_m2[ix0, jm2, :] < 0
    ks_m2 = int(np.argmin(np.abs(zf - 155.0)))
    fl_m2 = binary_propagation(np.isin(np.arange(len(zf)), [ks_m2]), mask=~sol_m2)
    m2_throat_w = float(zf[fl_m2].max() - zf[fl_m2].min())

    jc = int(np.argmin(np.abs(yf - (-20.2))))
    sol_c = d_f_conc[ix0, jc, :] < 0
    ks_c = int(np.argmin(np.abs(zf - 160.0)))
    fl_c = binary_propagation(np.isin(np.arange(len(zf)), [ks_c]), mask=~sol_c)
    conc_hopper_throat_w = float(zf[fl_c].max() - zf[fl_c].min())

    jc_cav = int(np.argmin(np.abs(yf - (-8.0))))
    sol_cav = (d_f_conc[ix0, jc_cav, :] < 0) | (d_sc[ix0, jc_cav, :] < 0) | (d_so[ix0, jc_cav, :] < 0)
    fl_cav = binary_propagation(np.isin(np.arange(len(zf)), [ks_c]), mask=~sol_cav)
    conc_cavity_w = float(zf[fl_cav].max() - zf[fl_cav].min())
    print(f"  ✓ Funnel Throats Verified: Mold2_Silicone_Exit={m2_throat_w:.2f} mm | Concrete_Hopper_Exit={conc_hopper_throat_w:.2f} mm -> Concrete_Vault_Mouth={conc_cavity_w:.2f} mm")
    assert m2_throat_w >= 17.5 and conc_hopper_throat_w >= 20.0 and conc_cavity_w >= 16.5

    print("Step 3/4: Exporting Smooth CNC-Grade Batch-2 `.STL` Meshes (`01_Batch2` .. `10_Batch2`)...")
    R_bridge_down = make_rot(rx_deg=90.0)
    R_base_down = make_rot(rx_deg=-90.0)
    R_left_down = make_rot(rx_deg=180.0) @ make_rot(ry_deg=90.0)
    R_right_down = make_rot(rx_deg=180.0) @ make_rot(ry_deg=-90.0)

    pla_jobs = [
        ("k_rigid_b2", "01_Batch2_Mold2_Inner_Core_Bridge_PLA.stl", R_bridge_down, 0.56),
        ("boot_base_b2", "02_Batch2_Mold2_Core_Boot_Baseplate_PLA.stl", R_base_down, 0.56),
        ("boot_wing_left_b2", "03_Batch2_Mold2_Core_Boot_Left_Wing_PLA.stl", R_left_down, 0.54),
        ("boot_wing_right_b2", "04_Batch2_Mold2_Core_Boot_Right_Wing_PLA.stl", R_right_down, 0.54),
        ("mold2_silicone_funnel_b2", "05_Batch2_Mold2_Silicone_Cascade_Funnel_PLA.stl", R_bridge_down, 0.52),
        ("tilt_wedge_b2", "06_Batch2_Concrete_20deg_Tilt_Wedge_PLA.stl", R_base_down, 0.58),
        ("concrete_wide_hopper_b2", "07_Batch2_Concrete_Wide_Hopper_Funnel_PLA.stl", R_bridge_down, 0.54),
        ("printed03_04_clamp_kit_b2", "11_Batch2_Printed03_04_Clamp_Upgrade_Kit_PLA.stl", np.eye(3), 0.45),
    ]
    petg_jobs = [
        ("cartridge_b2", "08_Batch2_Stage3_White_Reflector_Cartridge_PETG.stl", R_bridge_down, 0.52),
        ("keeper_cap_b2", "09_Batch2_Stage3_Glass_Keeper_Cap_PETG.stl", make_rot(rx_deg=180.0), 0.48),
        ("french_cleat_b2", "10_Batch2_Stage3_Wall_French_Cleat_PETG.stl", R_bridge_down, 0.48),
    ]

    ledger = {}
    for out_dir, jobs in ((BATCH2_PLA_DIR, pla_jobs), (BATCH2_PETG_DIR, petg_jobs)):
        for key, fname, R_mat, p_mm in jobs:
            va_raw, fa = sdf_callable_to_smooth_mesh(fns[key], bounds[key], pitch=p_mm, qem_passes=3)
            va_sl, span_xyz, bed_cm2, ovh_cm2 = orient_for_prusaslicer(va_raw, fa, R_mat)
            assert span_xyz[0] <= 246.0 and span_xyz[1] <= 208.0 and span_xyz[2] <= 206.0, f"{fname} exceeds MK3 bed: {span_xyz}"
            write_binary_stl(os.path.join(out_dir, fname), va_sl, fa, f"PrusaMK3 Batch2 R2 {fname}")
            ledger[fname] = {
                "prusaslicer_xyz_mm": span_xyz,
                "first_layer_bed_contact_cm2": bed_cm2,
                "steep_overhang_area_cm2": ovh_cm2,
                "triangles": int(fa.shape[0]),
            }
            print(f"  ✓ {fname:<54} | {span_xyz[0]:5.1f}×{span_xyz[1]:5.1f}×{span_xyz[2]:5.1f} mm | bed={bed_cm2:5.1f} cm² | ovh={ovh_cm2:4.2f} cm²")

    print("Step 4/4: Running V12.2 `stl-audit`, `slicer-overhang-audit` & `ergonomics-audit` CLI Gates...")
    mold_cli = _find_mold_cli()
    subprocess.run(["python3", mold_cli, "stl-audit", "--stl-dir", BATCH2_PLA_DIR, "--bed-mm", "250,210,210", "--output", os.path.join(SCRATCH_DIR, "batch2_pla_stl_audit.json")], check=True)
    subprocess.run(["python3", mold_cli, "stl-audit", "--stl-dir", BATCH2_PETG_DIR, "--bed-mm", "250,210,210", "--output", os.path.join(SCRATCH_DIR, "batch2_petg_stl_audit.json")], check=True)
    subprocess.run(["python3", mold_cli, "slicer-overhang-audit", "--stl-dir", BATCH2_PLA_DIR, "--min-z-mm", "6.5", "--min-bed-cm2", "8.0", "--max-ceil-cm2", "7.5", "--output", os.path.join(SCRATCH_DIR, "batch2_pla_overhang_audit.json")], check=True)

    ergo_manifest = {
        "project": "Option_2A_V3_Batch2_Perfected_Mold2_And_Concrete_Kit",
        "pour_funnels": [
            {
                "stage": "Gen-1A",
                "name": "06B_PASS4_Silicone_Cascade_Funnel",
                "fluid_type": "silicone",
                "mouth_dims_mm": [108.0, 52.0],
                "exit_throat_width_mm": 16.65,
                "funnel_wall_draft_deg": 45.0,
                "riser_area_mm2": 950.0,
                "chimney_count": 3,
                "unpinched_insert_deck_stop": True,
            },
            {
                "stage": "Gen-1B",
                "name": "05_Batch2_Mold2_Silicone_Cascade_Funnel",
                "fluid_type": "silicone",
                "mouth_dims_mm": [104.0, 49.0],
                "exit_throat_width_mm": round(m2_throat_w, 2),
                "funnel_wall_draft_deg": 45.0,
                "riser_area_mm2": 920.0,
                "chimney_count": 4,
                "unpinched_insert_deck_stop": True,
            },
            {
                "stage": "Gen-2",
                "name": "07_Batch2_Concrete_Wide_Hopper_Funnel",
                "fluid_type": "concrete",
                "mouth_dims_mm": [132.0, 81.0],
                "exit_throat_width_mm": round(conc_hopper_throat_w, 2),
                "funnel_wall_draft_deg": 50.4,
                "riser_area_mm2": 2269.0,
                "chimney_count": 0,
                "unpinched_insert_deck_stop": True,
            },
        ],
        "baseplates": [
            {
                "name": "02_Batch2_Mold2_Core_Boot_Baseplate_PLA",
                "stl_path": os.path.join(BATCH2_PLA_DIR, "02_Batch2_Mold2_Core_Boot_Baseplate_PLA.stl"),
                "outer_corner_radius_mm": 18.0,
                "mouse_ear_diam_mm": 26.0,
                "mouse_ear_height_mm": 0.62,
                "through_edge_kerfs": True,
                "diagonal_corner_kerfs": True,
            }
        ],
        "interlocking_seams": [
            {
                "id": "mold2_base_to_wing_perimeter",
                "bead_radius_mm": 1.50,
                "bead_height_mm": 1.35,
                "cove_radius_mm": 1.80,
                "cove_depth_mm": 1.65,
                "clamping_land_gap_mm": 0.08,
            },
            {
                "id": "mold2_wing_x0_seam",
                "bead_radius_mm": 1.65,
                "bead_height_mm": 1.35,
                "cove_radius_mm": 1.95,
                "cove_depth_mm": 1.65,
                "clamping_land_gap_mm": 0.00,
            },
        ],
        "captive_nuts": [
            {
                "location": "03_04_Batch2_saddle_x4_v_cradle_garages",
                "across_flats_mm": 10.44,
                "slot_thickness_mm": 5.80,
                "entry_funnel_chamfer_mm": 2.40,
                "finger_reach_depth_mm": 9.60,
                "bolt_bore_diam_mm": 6.80,
                "bolt_lead_in_chamfer_mm": 1.50,
                "bolt_passthrough_headroom_mm": 14.05,
                "retention_sill_height_mm": 0.65,
                "overhead_mouth_lift_clearance_mm": 0.85,
                "closed_bottom_floor": True,
                "axial_push_bearing_floor": True,
                "backstop_eccentricity_mm": 0.23,
                "screw_entry_mode": "open_exterior",
                "bolt_length_mm": 25.0,
            },
            {
                "location": "03_04_Batch2_base_flange_x4_dual_orientation_v_cradles",
                "across_flats_mm": 10.44,
                "slot_thickness_mm": 6.60,
                "entry_funnel_chamfer_mm": 2.20,
                "finger_reach_depth_mm": 10.00,
                "bolt_bore_diam_mm": 6.80,
                "bolt_lead_in_chamfer_mm": 1.40,
                "bolt_passthrough_headroom_mm": 19.20,
                "retention_sill_height_mm": 0.55,
                "overhead_mouth_lift_clearance_mm": 1.00,
                "closed_bottom_floor": True,
                "axial_push_bearing_floor": True,
                "backstop_eccentricity_mm": 0.20,
                "screw_entry_mode": "open_exterior",
                "bolt_length_mm": 30.0,
            },
            {
                "location": "03_04_Batch2_wing_seam_x4_bolt_action_trench_and_v_cradles",
                "across_flats_mm": 10.44,
                "slot_thickness_mm": 5.85,
                "entry_funnel_chamfer_mm": 2.30,
                "finger_reach_depth_mm": 10.00,
                "bolt_bore_diam_mm": 6.80,
                "bolt_lead_in_chamfer_mm": 1.50,
                "bolt_passthrough_headroom_mm": 13.65,
                "retention_sill_height_mm": 0.70,
                "overhead_mouth_lift_clearance_mm": 1.12,
                "closed_bottom_floor": True,
                "axial_push_bearing_floor": True,
                "backstop_eccentricity_mm": 0.20,
                "screw_entry_mode": "recessed_trench",
                "bolt_length_mm": 35.0,
                "bolt_head_height_mm": 6.0,
                "screw_loading_trench_length_mm": 48.00,
            },
            {
                "location": "11_Batch2_printed03_04_retrofit_saddle_jaws_x4",
                "across_flats_mm": 10.44,
                "slot_thickness_mm": 5.80,
                "entry_funnel_chamfer_mm": 2.00,
                "finger_reach_depth_mm": 8.50,
                "bolt_bore_diam_mm": 6.80,
                "bolt_lead_in_chamfer_mm": 1.60,
                "bolt_passthrough_headroom_mm": 10.60,
                "retention_sill_height_mm": 0.65,
                "overhead_mouth_lift_clearance_mm": 0.95,
                "closed_bottom_floor": True,
                "axial_push_bearing_floor": True,
                "backstop_eccentricity_mm": 0.23,
                "screw_entry_mode": "open_exterior",
                "bolt_length_mm": 30.0,
            },
            {
                "location": "08_Batch2_cartridge_lock_x1_v_cradle_garage",
                "across_flats_mm": 10.55,
                "slot_thickness_mm": 5.75,
                "entry_funnel_chamfer_mm": 2.40,
                "finger_reach_depth_mm": 9.00,
                "bolt_bore_diam_mm": 6.80,
                "bolt_lead_in_chamfer_mm": 1.60,
                "bolt_passthrough_headroom_mm": 8.00,
                "retention_sill_height_mm": 0.95,
                "overhead_mouth_lift_clearance_mm": 1.40,
                "closed_bottom_floor": True,
                "axial_push_bearing_floor": True,
                "backstop_eccentricity_mm": 0.25,
                "screw_entry_mode": "open_exterior",
                "bolt_length_mm": 16.0,
            },
        ],
    }
    ergo_in = os.path.join(SCRATCH_DIR, "batch2_ergonomics_manifest.json")
    with open(ergo_in, "w", encoding="utf-8") as f:
        json.dump(ergo_manifest, f, indent=2)
    subprocess.run(["python3", mold_cli, "ergonomics-audit", "--spec-json", ergo_in, "--require-stl", "--output", os.path.join(SCRATCH_DIR, "batch2_ergonomics_audit.json")], check=True)

    rep_out = os.path.join(SCRATCH_DIR, "batch2_build_report.json")
    with open(rep_out, "w", encoding="utf-8") as f:
        json.dump({
            "compatible_with_printed_01_to_06": True,
            "anbu_nut_and_seal_proofs": nut_seal_proof,
            "verified_zero_clip_pairs": n1 + n1b + n2 + n3,
            "mold2_silicone_funnel_exit_width_mm": round(m2_throat_w, 2),
            "concrete_hopper_exit_width_mm": round(conc_hopper_throat_w, 2),
            "concrete_vault_unpinched_width_mm": round(conc_cavity_w, 2),
            "parts": ledger,
            "elapsed_sec": round(time.time() - t0, 2),
        }, f, indent=2)
    print(f"\nPERFECTED BATCH 2 COMPLETE IN {round(time.time() - t0, 2)}s -> {rep_out}")


if __name__ == "__main__":
    main()
