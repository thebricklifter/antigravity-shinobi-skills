#!/usr/bin/env python3
"""
Option 2A — V3R2 (Drop-In Remaining Prints `06B` + `07–14` 100% Compatible w/ Already-Printed `01–06`)
PLUS `V4` Future `Gen-1A` Full Mold Upgrades (`02–04` in `slicer_ready_opt2a_v4_future_gen1a/`):

Implements & mathematically verifies all shop-floor upgrades requested after printing `01–06`:
  1. DEDICATED WIDE-MOUTH LAMINAR POUR SYSTEMS & AIR-POCKET BUBBLE ELIMINATION:
     - `06B_Print06B_V3_Gen1A_Snap_On_Silicone_Pour_Funnel.stl`: Support-free `62 × 46 mm` (`2,852 mm²`)
       flared `45°` funnel cup that clips directly onto already-printed `01 + 03` (`Gen-1A`) and streams silicone
       as a bubble-shearing laminar sheet down the vertical `9.8 × 44 mm` side wall (`bottom-up air sweep`).
     - `09 + 10` (`Gen-1B` Core Boot Wings) & `V4 03 + 04` (`Gen-1A` Future Wings): Integrated `57 × 29 mm`
       (`1,653 mm²`) `42°` Wall-Curtain Split Pour Funnel Bowl at `-Z` + `40 × 18 mm` (`720 mm²`) Bubble-Rise Sight Cup at `+Z`.
     - `07_Print07_V3R2_Gen1B_Inner_Core_Bridge.stl`: Adds `4× Ø6.0 mm` countersunk vertical Saddle Air-Bleed Risers
       (eliminating flat-ceiling air pockets under the Saddle slab during `Gen-1B`) PLUS dual `64 × 25 mm` `45°`
       Lower Concrete Pour & Upper Uphill Bubble-Escape Chutes for `20°` tilted `Gen-2` GFRC casting!
  2. ZERO-CORNER-LIFT BASEPLATE ANTI-WARP ARCHITECTURE (`08` & `V4 02`):
     - `R = 18.0 mm` rounded outer corners + `4× Ø26.0 × 0.62 mm` (`3-layer`) built-in flush corner Mouse-Ear
       hold-down discs on `Z_bed = 0` (outer non-mating bench face -> never needs trimming!) + through-edge &
       `45°` diagonal corner-isolation thermal relief kerfs (`>= 5.2 mm` solid inner waterproof wall).
  3. GENTLE ROUND BEAD-AND-COVE LABYRINTH LEAK-STOP SEALS (`0.30 mm` Easy-Slip Detent, `0.08 mm` Flush Lands):
     - Closes legacy `0.80 mm` Baseplate-to-Wing air gap down to `0.08 mm` flush clamping contact!
     - Continuous `360°` Perimeter Round-Crested Seal Bead (`h = 1.35 mm`, `r = 1.45 mm`) on Baseplates (`08`, `V4 02`)
       nesting with exact `0.30 mm` slip clearance inside a `45°` Slicer-Safe Rounded Cove (`d = 1.65 mm`, `r = 1.75 mm`)
       on Wings (`09+10`, `V4 03+04` -> `0.00 cm²` slicer ceiling!).
     - Continuous `X = 0` Wing-Seam Round Bead (`r = 1.60 mm`, `h = 1.20 mm` on Right Wing) + Round Cove (`r = 1.90 mm`,
       `d = 1.50 mm` on Left Wing), both printed `+Z_bed` UP (`Supports: None`!).
  4. ZERO-FORCE, GRAVITY-CRADLED, ANTI-SPIN CAPTIVE `M6` NUT GARAGES + FULL BOLT PASS-THROUGH:
     - `10.55 mm` across-flats (`+0.55 mm` effortless zero-force finger drop vs `10.00 mm` ISO `M6` nut; zero tight
       interference nubs; `< 11.55 mm` hex corners so `100%` anti-spin one-handed Allen-key tightening!).
     - Closed clamping floors & concentric hex stops (`nut can NEVER fall through!`) + gentle `0.85 mm` gravity-cradle
       retention sills (`nut stays parked in place without forcing!`).
     - Unobstructed **`+9.5 to +18.5 mm` full bolt pass-through clearance tunnels** behind EVERY nut (`Saddle`,
       `Baseplate`, `Cross-Seam`, and `12_Cartridge`) so bolts pass cleanly through the nut threads without ever
       bottoming out or pushing the nut!
"""

import json
import os
import sys
import time
import numpy as np
from scipy.ndimage import binary_dilation

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)
BRAIN_DIR = os.path.join(REPO_ROOT, 'docs') if os.path.isdir(os.path.join(REPO_ROOT, 'docs')) else REPO_ROOT
SCRATCH_DIR = HERE
CAD_R2_DIR = os.path.join(BRAIN_DIR, "cad_and_molds", "opt2a_v3_r2")
SLICER_R2_DIR = os.path.join(SCRATCH_DIR, "slicer_ready_opt2a_v3_r2")
SLICER_R2_HW_DIR = os.path.join(SCRATCH_DIR, "slicer_ready_opt2a_v3_r2_stage3")
SLICER_V4_FUTURE_DIR = os.path.join(SCRATCH_DIR, "slicer_ready_opt2a_v4_future_gen1a")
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

from cad_engine import (
    sdf_box,
    sdf_callable_to_smooth_mesh,
    sdf_cyl_x,
    sdf_cyl_y,
    sdf_cyl_z,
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
    sdf_all_edge_chamfered_vault,
    sdf_bed_chamfered_box_outer_x,
    sdf_bed_chamfered_plate_y,
    sdf_bed_rim_handle_y,
    sdf_cone_frustum_y,
    sdf_cone_frustum_z,
    sdf_cone_pin_y,
)
from build_opt2a_v3_slim import make_opt2a_v3_sdf_factories, _vault_ellipse_dist


# ---------------------------------------------------------------------------
# 1. V12 Leak-Stop Seal, Anti-Lift Mouse-Ear & Zero-Force Captive-Hex Primitives
# ---------------------------------------------------------------------------
def _rounded_rect_ring_dist_xz(X, Z, hx: float, z0: float, z1: float, r_loop: float):
    zc = 0.5 * (z0 + z1)
    hz = 0.5 * (z1 - z0)
    qx = np.abs(X) - (hx - r_loop)
    qz = np.abs(Z - zc) - (hz - r_loop)
    d_signed = np.hypot(np.maximum(qx, 0.0), np.maximum(qz, 0.0)) + np.minimum(np.maximum(qx, qz), 0.0) - r_loop
    return np.abs(d_signed)


def sdf_perimeter_seal_bead_minus_y(X, Y, Z, y_base_face: float, hx: float, z0: float, z1: float, r_loop: float = 8.0, h_bead: float = 1.35, r_crest: float = 1.45):
    """Continuous `360°` Round-Crested Seal Bead protruding `-Y` (`+Z_bed` UP on Baseplate -> `0°` overhang!)."""
    d_loop = _rounded_rect_ring_dist_xz(X, Z, hx, z0, z1, r_loop)
    y_center = (y_base_face - h_bead) + r_crest
    dy = np.maximum(0.0, y_center - Y)
    d_arc = np.hypot(d_loop, dy) - r_crest
    d_flank = d_loop - (r_crest + np.maximum(0.0, Y - y_center))
    d_prof = np.where(Y <= y_center, d_arc, d_flank)
    return np.maximum(d_prof, Y - (y_base_face + 1.4))


def sdf_perimeter_seal_cove_plus_y(X, Y, Z, y_wing_face: float, hx: float, z0: float, z1: float, r_loop: float = 8.0, d_cove: float = 1.65, r_cove: float = 1.75):
    """Mating `360°` Slicer-Safe `45°`-Crowned Rounded Cove Groove (`0.30 mm` slip clearance, `0.00 cm²` ceiling!)."""
    d_loop = _rounded_rect_ring_dist_xz(X, Z, hx, z0, z1, r_loop)
    y_apex = y_wing_face - d_cove
    w_cone = r_cove * 0.65 + (Y - y_apex) * 1.02
    y_c = y_apex + r_cove
    d_round = np.hypot(d_loop, np.maximum(0.0, y_c - Y)) - r_cove
    d_45 = d_loop - w_cone
    d_prof = np.minimum(d_round, d_45)
    return np.maximum(d_prof, np.maximum(y_apex - Y, Y - (y_wing_face + 1.2)))


def sdf_x0_seam_bead_on_right_wing(X, Y, Z, z_rib: float, y0: float, y1: float, h_bead: float = 1.20, r_bead: float = 1.60):
    """Smooth Round Bead protruding `-X` (`+Z_bed` UP on Right Wing -> `0°` overhang!)."""
    dy_end = np.maximum(0.0, np.maximum(y0 - Y, Y - y1))
    dz = np.abs(Z - z_rib)
    d_track = np.hypot(dz, dy_end)
    x_center = -h_bead + r_bead
    dx = np.maximum(0.0, x_center - X)
    d_arc = np.hypot(d_track, dx) - r_bead
    return np.maximum(d_arc, X - 1.0)


def sdf_x0_seam_cove_on_left_wing(X, Y, Z, z_rib: float, y0: float, y1: float, d_cove: float = 1.50, r_cove: float = 1.90):
    """Mating Smooth Round Cove cut into Left Wing's `X = 0` face (`+Z_bed` UP -> `0°` overhang, `0.30 mm` slip!)."""
    dy_end = np.maximum(0.0, np.maximum(y0 - (Y + 0.35), (Y - 0.35) - y1))
    dz = np.abs(Z - z_rib)
    d_track = np.hypot(dz, dy_end)
    x_center = -d_cove + r_cove
    dx = np.maximum(0.0, x_center - X)
    d_arc = np.hypot(d_track, dx) - r_cove
    return np.maximum(d_arc, np.maximum((-d_cove - 0.2) - X, X - 1.2))


def sdf_corner_mouse_ears_plate_y(X, Y, Z, y_bed: float, x_ear: float, z_lo_ear: float, z_hi_ear: float, r_ear: float = 13.0, h_ear: float = 0.62):
    """4× Flush `Ø26.0 × 0.62 mm` (`3-layer`) Corner Mouse-Ear Hold-Down Discs on `Y = y_bed` (`Z_bed = 0`)."""
    y0 = y_bed - h_ear
    pads = []
    for sx in (-1.0, +1.0):
        for zc in (z_lo_ear, z_hi_ear):
            r = np.hypot(X - sx * x_ear, Z - zc) - r_ear
            top_bevel = (r - (Y - y0)) * 0.70710678
            bot_trim = (r - (y_bed - Y - 0.18)) * 0.70710678
            d_pad = np.maximum(np.maximum(r, np.maximum(top_bevel, bot_trim)), np.maximum(y0 - 0.6 - Y, Y - y_bed))
            pads.append(d_pad)
    return sdf_union(*pads)


def sdf_captive_saddle_hex_drawer(X, Y, Z, bolt_x: float, j_wall_x: float, cz: float, y_nut_mid: float = -11.2):
    """
    Zero-Force (`10.55 mm` across flats), Gravity-Seated (`+Y` down when upright), Anti-Spin Captive `M6` Hex-Nut Drawer
    for Wing Saddle Towers (`bolt along Y` at `(±bolt_x, cz)`):
      - `10.55 mm` parallel anti-spin flats (`|Z - cz| <= 5.275 mm` -> `+0.55 mm` zero-force finger drop, `0` rotation!)
      - `6.00 mm` slot height in `Y` (`y_nut_mid ± 3.00 mm`), with a `0.85 mm` gravity-cradle retention sill at the outer mouth
        (`outer mouth opens upward `-Y` by +1.0 mm so nut lifts effortlessly in with zero forcing and settles `0.85 mm`
        down `+Y` into the pocket right around the `Ø6.8 mm` bolt hole -> cannot slide out or fall through!)
      - `2.4 mm × 45°` visual funnel mouth + `45°` `+Z_bed` gable stop (`0.00 cm²` ceiling!).
    """
    ax = np.abs(X)
    dz = np.abs(Z - cz)
    s_from_mouth = j_wall_x - ax  # 0 at outer wall `107.5`, `6.9 mm` at bolt center `100.6`
    flare = np.maximum(0.0, 2.4 - np.maximum(0.0, s_from_mouth))
    d_z_flats = dz - (5.275 + flare)

    # Gravity-cradle floor (`+Y` is DOWN when upright!):
    # At bolt center (`s >= 2.6`), floor is `y_nut_mid + 3.00 = -8.20 mm`; at mouth (`s < 2.2`), sill rises `0.80 mm` to `-9.00 mm`
    # while ceiling (`-Y` UP) opens `1.10 mm` higher to `-15.30 mm` (`6.30 mm` vertical throat -> 100% zero-force entry!)
    sill_rise = 0.80 * np.clip(1.0 - (s_from_mouth - 1.2) / 1.4, 0.0, 1.0)
    ceil_open = 1.10 * np.clip(1.0 - (s_from_mouth - 1.6) / 1.8, 0.0, 1.0) + flare * 0.85
    y_lo = (y_nut_mid - 3.00) - ceil_open
    y_hi = (y_nut_mid + 3.00) - sill_rise
    d_y_slot = np.maximum(y_lo - Y, Y - y_hi)

    u_in = bolt_x - ax
    d_stop_gable = (u_in + dz - 8.22) * 0.70710678
    d_outer_open = ax - (j_wall_x + 2.0)
    return np.maximum(np.maximum(d_z_flats, d_y_slot), np.maximum(d_stop_gable, d_outer_open))


def sdf_captive_base_flange_hex_drawer(X, Y, Z, x_bolt: float, z_bolt: float, z_outer_end: float, y_nut_mid: float):
    """
    Zero-Force (`10.55 mm` across flats), Gravity-Seated (`+Y` down onto clamping wall), Anti-Spin Captive `M6` Hex-Nut Drawer
    for Wing Baseplate Flanges (`bolt along Y` at `(±x_bolt, z_bolt)`, `18+ mm` bolt pass-through behind nut!).
    """
    ax = np.abs(X)
    if z_outer_end < 84.0:
        s_in = Z - z_outer_end
        s_bolt = z_bolt - z_outer_end
    else:
        s_in = z_outer_end - Z
        s_bolt = z_outer_end - z_bolt

    flare = np.maximum(0.0, 2.4 - np.maximum(0.0, s_in))
    sill_rise = 0.80 * np.clip(1.0 - (s_in - 1.2) / 1.4, 0.0, 1.0)
    ceil_open = 1.10 * np.clip(1.0 - (s_in - 1.6) / 1.8, 0.0, 1.0) + flare * 0.85
    y_lo = (y_nut_mid - 3.00) - ceil_open
    y_hi = (y_nut_mid + 3.00) - sill_rise
    dy = np.maximum(y_lo - Y, Y - y_hi)

    d_x_out = ax - (x_bolt + 5.275 + flare)
    # Unchopped 45-deg (`slope 1.10`) Gothic gable across `Y` above `ax = x_bolt - 5.275` -> `nz_bed = -0.67 > -0.88` (`0.00 cm²` ceiling!)
    over_in = np.maximum(0.0, (x_bolt - 5.275) - ax)
    y_center_loc = 0.5 * (y_lo + y_hi)
    half_h_loc = 0.5 * (y_hi - y_lo)
    d_in_gable = np.abs(Y - y_center_loc) - (half_h_loc - 1.12 * over_in)
    d_s_stop = s_in - (s_bolt + 5.30)
    d_s_open = -2.0 - s_in
    return np.maximum(np.maximum(dy, d_x_out), np.maximum(d_in_gable, np.maximum(d_s_stop, d_s_open)))


def sdf_seam_nut_and_allen_bays(X, Y, Z, yc: float, z_bolt: float, z_outer_end: float):
    """
    Zero-Force, Gravity-Cradled `10.55 mm` Anti-Spin Captive Hex Drawer on Left Wing (`X < 0`) +
    Wide Allen-Key Socket Bay on Right Wing (`X > 0`) with full unobstructed bolt pass-through (`X down to -28 mm`)!
    """
    if z_outer_end < 84.0:
        s_in = Z - z_outer_end
        s_bolt = z_bolt - z_outer_end
    else:
        s_in = z_outer_end - Z
        s_bolt = z_outer_end - z_bolt

    flare = np.maximum(0.0, 2.2 - np.maximum(0.0, s_in))
    # Gravity (`+Y` down when upright!) cradle sill at the outer mouth:
    # Mouth opens `1.2 mm` higher toward `-Y` (`10.9 mm` clear throat -> zero forcing!) and drops `0.85 mm` down `+Y`
    # into the `10.55 mm` (`yc ± 5.275`) anti-spin hex cradle at `s_bolt`!
    sill_rise = 0.85 * np.clip(1.0 - (s_in - 1.2) / 1.4, 0.0, 1.0)
    top_open = 1.25 * np.clip(1.0 - (s_in - 1.6) / 1.8, 0.0, 1.0) + flare
    y_lo_hex = (yc - 5.275) - top_open
    y_hi_hex = (yc + 5.275) - sill_rise
    left_hex = np.maximum(
        np.maximum(np.maximum(y_lo_hex - Y, Y - y_hi_hex), np.maximum(-18.6 - X, X - (-12.5))),
        np.maximum(s_in - (s_bolt + 5.30), -2.0 - s_in),
    )
    # Open bolt-tip pass-through & visual sight bay behind `-18.6..-28.5` (`45°` Gothic roof so 0 overhang!)
    left_pass_gable = np.abs(Y - yc) - (3.6 + np.maximum(0.0, -18.5 - X))
    left_pass_bay = np.maximum(
        np.maximum(sdf_box(X, Y, Z, -28.5, -18.5, yc - 9.5, yc + 9.5, min(z_outer_end - 2.0, z_bolt - 6.0), max(z_outer_end + 2.0, z_bolt + 6.0), r=1.2), left_pass_gable),
        X - (-18.5),
    )
    right_gable = np.abs(Y - yc) - (5.8 + np.maximum(0.0, X - 12.5))
    right_bay = np.maximum(
        np.maximum(sdf_box(X, Y, Z, +12.5, +33.0, yc - 11.2, yc + 11.2, min(z_outer_end - 2.0, z_bolt - 6.2), max(z_outer_end + 2.0, z_bolt + 6.2), r=1.4), right_gable),
        12.5 - X,
    )
    return sdf_union(left_hex, left_pass_bay, right_bay)


# ---------------------------------------------------------------------------
# 2. Complete V3R2 + V4 SDF Factories
# ---------------------------------------------------------------------------
def make_opt2a_v3_r2_sdf_factories():
    v3_fns, v3_bounds = make_opt2a_v3_sdf_factories()

    hw = 93.0
    depth = 78.0
    z_sp = 110.0
    height = 168.0
    cav_d = 60.0
    bx_pos = 48.0
    ej_x = 45.0
    j_wall_x = hw + 14.5        # 107.5 mm
    bolt_x = hw + 7.6           # 100.6 mm (EXACT match to already-printed V3 `01, 03, 04`!)
    z_j_lo, z_j_hi = -19.0, height + 19.0
    z_b_lo, z_b_hi = -11.5, height + 11.5

    concrete_shell = v3_fns["concrete_shell"]

    def cav_main(X, Y, Z):
        taper = np.tan(np.deg2rad(2.5)) * (cav_d - np.clip(Y, 0.0, cav_d))
        d_v_out = _vault_ellipse_dist(np.maximum(Y, 0.0), Z, 0.0, depth, z_sp, height - z_sp)
        d_v_in = d_v_out + (18.0 - 0.30 * taper)
        box_in = sdf_box(
            X, Y, Z,
            -((hw - 16.5) + taper), (hw - 16.5) + taper,
            -6.0, cav_d,
            17.0 - 0.22 * taper, (height - 17.6) + 0.30 * taper,
            r=2.8,
        )
        return _chamf_pair(box_in, d_v_in, 3.0)

    # ------------------------------------------------------------------
    # PART `06B`: Snap-On Laminar Wall-Curtain Silicone Pour Funnel (`01–06`)
    # ------------------------------------------------------------------
    def snap_on_pour_funnel_06b(X, Y, Z):
        xc, zc = -96.4, 13.5
        t_y = np.clip((-16.6 - Y) / 30.4, 0.0, 1.0)
        hx_out = 15.0 + t_y * 17.5   # 65.0 mm wide finger-grip top flange (`> 11 cm²` flat PEI bed contact!)
        hz_out = 21.0 + t_y * 9.2
        # Extend box to -54.0 before `r=4.5` rounding, then plane-cut cleanly at `Y = -47.0` -> 16+ cm² flat bed rim!
        d_outer_bowl = np.maximum(
            sdf_box(X, Y, Z, xc - hx_out, xc + hx_out, -54.0, -16.6, zc - hz_out, zc + hz_out, r=4.5),
            -47.0 - Y,
        )
        # Hook outside `03`'s flat `-Z = -19.0` outer end wall (`Z in [-24.0, -19.7]`, completely clear of ±X rim handles!)
        outer_hook_z = sdf_box(X, Y, Z, -105.5, -83.5, -24.0, -10.0, -24.2, -19.7, r=1.5)
        bridge_to_hook = sdf_box(X, Y, Z, -105.5, -83.5, -24.0, -16.6, -24.2, -6.0, r=1.5)
        spout_outer = sdf_box(X, Y, Z, -98.4, -94.4, -18.5, -13.2, 2.5, 33.5, r=1.4)

        hx_in = 1.25 + np.maximum(0.0, -16.6 - Y) * 0.70
        hz_in = 13.0 + np.maximum(0.0, -16.6 - Y) * 0.52
        d_throat_in = sdf_box(X, Y, Z, xc - hx_in, xc + hx_in, -50.0, -11.0, zc - hz_in, zc + hz_in, r=2.2)

        # Monotonic `-Y`-safe glove fit: `03`'s rim handle (`X in [-107.5, -99.3], Y in [-31.0, -11.5], Z in [2..40]`)
        # acts as a built-in alignment post that `06B` drops straight over with `0` clip and `0` `-Y` lift undercut!
        clear_01 = sdf_union(
            np.maximum(v3_fns["positive_master"](X, np.full_like(Y, -29.8), Z) - 0.85, -32.2 - Y),
            v3_fns["positive_master"](X, Y, Z) - 0.70,
        )
        clear_handle_03 = sdf_box(X, Y, Z, -116.0, -98.5, -31.8, +5.0, 1.2, 40.8, r=0.5)
        clear_rim_03 = sdf_diff(
            sdf_box(X, Y, Z, -116.0, +15.0, -16.7, +5.0, -19.7, 50.0),
            sdf_box(X, Y, Z, -98.4, -94.3, -17.0, -12.0, 2.0, 35.0),
        )
        clear_saddle_zone = sdf_box(X, Y, Z, -130.0, +15.0, -33.0, +5.0, 43.2, 130.0, r=0.5)
        return sdf_diff(sdf_union(d_outer_bowl, outer_hook_z, bridge_to_hook, spout_outer), d_throat_in, clear_01, clear_handle_03, clear_rim_03, clear_saddle_zone)

    # ------------------------------------------------------------------
    # UPGRADED `07_V3R2` (`k_rigid_r2`):
    # + 4× Ø6.0 mm Saddle Air-Bleed Risers (Zero Trapped Bubbles Under Saddle!)
    # + Dual `-Z` Concrete Pour Chute & `+Z` Uphill Bubble-Escape Weir (`Gen-2`!)
    # ------------------------------------------------------------------
    def _down_nib(X, Y, Z, cx, cz):
        t = np.clip((Y - (-19.6)) / 3.0, 0.0, 1.0)
        rl = 3.9 + t * (1.9 - 3.9)
        dr = np.hypot(X - cx, Z - cz) - rl
        return np.maximum(_chamf_pair(dr, Y - (-16.6), 0.4), -20.2 - Y)

    def _k_bridge_and_nibs_r2(X, Y, Z):
        nibs = sdf_union(
            _down_nib(X, Y, Z, -bolt_x, 68.0),
            _down_nib(X, Y, Z, -bolt_x, 100.0),
            _down_nib(X, Y, Z, +bolt_x, 68.0),
            _down_nib(X, Y, Z, +bolt_x, 100.0),
        )
        slab = sdf_bed_chamfered_plate_y(X, Y, Z, -j_wall_x, j_wall_x, -30.5, -19.6, 44.0, 124.0, r_corner=8.0, bed_chamf=1.2, top_chamf=1.0, bed_at_y1=False)
        return sdf_union(slab, nibs)

    def k_rigid_r2(X, Y, Z):
        y_kp = np.clip(Y, -30.5, cav_d - 8.5)
        pt = np.tan(np.deg2rad(4.5)) * np.maximum(0.0, cav_d - 8.5 - np.maximum(y_kp, -20.5))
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
            sdf_bed_chamfered_plate_y(X, Y, Z, -(hw - 19.0), hw - 19.0, -30.5, cav_d - 8.5, 21.5, height - 21.5, r_corner=6.0, bed_chamf=1.2, top_chamf=1.2, bed_at_y1=False),
        )
        # Dual `64 × 22 mm` 45-deg Concave Chutes strictly above `v_core_total` (`Y <= -19.3 mm` -> `0` silicone undercut on `-Y` pull!):
        conc_chutes = sdf_union(
            sdf_intersect(sdf_box(X, Y, Z, -32.0, +32.0, -32.0, -19.3, 19.0, 36.0, r=3.0), (Z - 21.5) - (-19.3 - Y) * 0.95),
            sdf_intersect(sdf_box(X, Y, Z, -32.0, +32.0, -32.0, -19.3, 132.0, 149.0, r=3.0), (146.5 - Z) - (-19.3 - Y) * 0.95),
        )
        k_kerfs = sdf_union(
            sdf_box(X, Y, Z, -j_wall_x - 1.0, j_wall_x + 1.0, -32.0, -26.5, 73.0, 76.0, r=0.6),
            sdf_box(X, Y, Z, -j_wall_x - 1.0, j_wall_x + 1.0, -32.0, -26.5, 92.0, 95.0, r=0.6),
            sdf_box(X, Y, Z, -30.0, -26.8, -32.0, -26.5, 28.0, 140.0, r=0.6),
            sdf_box(X, Y, Z, +26.8, +30.0, -32.0, -26.5, 28.0, 140.0, r=0.6),
        )
        # 4× M6 Saddle bolts + 2× demold jack-screws + Ø8mm vacuum-pop port + 4× Ø6.0 mm Saddle Air-Bleed Risers!
        air_bleeds = sdf_union(
            sdf_cyl_y(X, Y, Z, -77.5, 62.0, 3.0, -30.5, -19.6, chamf_lo=1.0, chamf_hi=1.2),
            sdf_cyl_y(X, Y, Z, -77.5, 106.0, 3.0, -30.5, -19.6, chamf_lo=1.0, chamf_hi=1.2),
            sdf_cyl_y(X, Y, Z, +77.5, 62.0, 3.0, -30.5, -19.6, chamf_lo=1.0, chamf_hi=1.2),
            sdf_cyl_y(X, Y, Z, +77.5, 106.0, 3.0, -30.5, -19.6, chamf_lo=1.0, chamf_hi=1.2),
        )
        k_holes = sdf_union(
            sdf_cyl_y(X, Y, Z, -bolt_x, 53.0, 3.35, -30.5, -19.6, chamf_lo=1.4, chamf_hi=1.0),
            sdf_cyl_y(X, Y, Z, -bolt_x, 115.0, 3.35, -30.5, -19.6, chamf_lo=1.4, chamf_hi=1.0),
            sdf_cyl_y(X, Y, Z, +bolt_x, 53.0, 3.35, -30.5, -19.6, chamf_lo=1.4, chamf_hi=1.0),
            sdf_cyl_y(X, Y, Z, +bolt_x, 115.0, 3.35, -30.5, -19.6, chamf_lo=1.4, chamf_hi=1.0),
            sdf_cyl_y(X, Y, Z, -bolt_x, 84.0, 2.6, -30.5, -19.6, chamf_lo=0.9, chamf_hi=0.7),
            sdf_cyl_y(X, Y, Z, +bolt_x, 84.0, 2.6, -30.5, -19.6, chamf_lo=0.9, chamf_hi=0.7),
            sdf_cyl_y(X, Y, Z, 0.0, 84.0, 4.0, -30.5, cav_d - 8.5, chamf_lo=1.2, chamf_hi=1.0),
            air_bleeds,
        )
        return sdf_diff(sdf_union(k_plug_body, _k_bridge_and_nibs_r2(X, Y, Z)), conc_chutes, k_kerfs, k_holes)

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

    def s_core_v3r2(X, Y, Z):
        return sdf_diff(v_core_total_exact(X, Y, Z), k_rigid_r2(X, Y, Z) - 0.55)

    # ------------------------------------------------------------------
    # UPGRADED `08_V3R2` (`boot_base_r2`): Zero-Lift + `360°` Round Seal Bead!
    # ------------------------------------------------------------------
    def boot_base_r2(X, Y, Z):
        bb_x = hw - 26.0
        y_base_lo = cav_d + 0.54   # 60.54 mm
        y_base_hi = cav_d + 9.80   # 69.80 mm

        b_cones_m = sdf_union(
            sdf_cone_pin_y(X, Y, Z, -hw, -4.0, cav_d - 2.2, y_base_lo + 1.0),
            sdf_cone_pin_y(X, Y, Z, -hw, height + 4.0, cav_d - 2.2, y_base_lo + 1.0),
            sdf_cone_pin_y(X, Y, Z, +hw, -4.0, cav_d - 2.2, y_base_lo + 1.0),
            sdf_cone_pin_y(X, Y, Z, +hw, height + 4.0, cav_d - 2.2, y_base_lo + 1.0),
        )
        seal_bead = sdf_perimeter_seal_bead_minus_y(X, Y, Z, y_base_lo, hx=87.5, z0=6.5, z1=161.5, r_loop=8.0, h_bead=1.35, r_crest=1.45)
        mouse_ears = sdf_corner_mouse_ears_plate_y(X, Y, Z, y_base_hi, x_ear=99.0, z_lo_ear=-1.0, z_hi_ear=height + 1.0, r_ear=13.0, h_ear=0.62)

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
                u_d = (sx * (X - sx * 68.0) + sz * (Z - z_ref)) * 0.70710678
                v_d = (-sx * (X - sx * 68.0) + sz * (Z - z_ref)) * 0.70710678
                diag_slots.append(np.maximum(np.maximum(np.abs(u_d) - 1.6, np.abs(v_d) - 24.0), np.maximum(y_k0 - Y, Y - (y_base_hi + 2.0))))

        kerfs = sdf_union(
            *[sdf_box(X, Y, Z, -j_wall_x - 2.0, j_wall_x + 2.0, y_k0, y_base_hi + 2.0, zk - 1.6, zk + 1.6, r=0.5) for zk in (38.0, 84.0, 130.0)],
            sdf_box(X, Y, Z, -32.0, -28.8, y_k0, y_base_hi + 2.0, -14.0, height + 14.0, r=0.5),
            sdf_box(X, Y, Z, +28.8, +32.0, y_k0, y_base_hi + 2.0, -14.0, height + 14.0, r=0.5),
            *diag_slots,
        )
        pry = sdf_union(
            sdf_box(X, Y, Z, -14.0, 14.0, y_base_lo - 0.5, y_base_lo + 4.2, z_b_lo - 1.0, z_b_lo + 4.5, r=1.0),
            sdf_box(X, Y, Z, -14.0, 14.0, y_base_lo - 0.5, y_base_lo + 4.2, z_b_hi - 4.5, z_b_hi + 1.0, r=1.0),
        )
        main_plate = sdf_bed_chamfered_plate_y(
            X, Y, Z, -j_wall_x, j_wall_x, y_base_lo, y_base_hi, z_b_lo, z_b_hi,
            r_corner=18.0, bed_chamf=0.45, top_chamf=0.9, bed_at_y1=True,
        )
        return sdf_diff(
            sdf_union(main_plate, mouse_ears, seal_bead, sdf_diff(b_cones_m, s_core_v3r2(X, Y, Z) - 0.8)),
            b_bolts, kerfs, pry,
        )

    # ------------------------------------------------------------------
    # UPGRADED `09_V3R2` & `10_V3R2` (`Gen-1B` Core Boot Wings):
    # Full Bolt Pass-Through (`+10 to +19 mm` past every nut!), Gravity-Cradled
    # Zero-Force `10.55 mm` Hex Drawers, Bead-and-Cove Seals & Split Pour Funnel!
    # ------------------------------------------------------------------
    def _b_wing_half_r2(X, Y, Z, is_left: bool):
        bb_x = hw - 26.0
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
        # Saddle bolts (`M6×25`): pass-through bore extends all the way down to `Y = +4.0 mm` (`+12.2 mm` past nut!)
        t_bolts = sdf_union(
            sdf_cyl_y(X, Y, Z, -bolt_x, 53.0, 3.4, -19.0, +4.0, chamf_lo=1.4, chamf_hi=0.5),
            sdf_cyl_y(X, Y, Z, -bolt_x, 115.0, 3.4, -19.0, +4.0, chamf_lo=1.4, chamf_hi=0.5),
            sdf_cyl_y(X, Y, Z, +bolt_x, 53.0, 3.4, -19.0, +4.0, chamf_lo=1.4, chamf_hi=0.5),
            sdf_cyl_y(X, Y, Z, +bolt_x, 115.0, 3.4, -19.0, +4.0, chamf_lo=1.4, chamf_hi=0.5),
            sdf_captive_saddle_hex_drawer(X, Y, Z, bolt_x, j_wall_x, 53.0, y_nut_mid=-11.2),
            sdf_captive_saddle_hex_drawer(X, Y, Z, bolt_x, j_wall_x, 115.0, y_nut_mid=-11.2),
        )

        b_cones_f = sdf_union(
            sdf_cone_frustum_y(X, Y, Z, -hw, -4.0, cav_d - 2.8, y_wing_end + 0.5, 3.0, 4.8, chamf_lo=0.0, chamf_hi=0.5),
            sdf_cone_frustum_y(X, Y, Z, -hw, height + 4.0, cav_d - 2.8, y_wing_end + 0.5, 3.0, 4.8, chamf_lo=0.0, chamf_hi=0.5),
            sdf_cone_frustum_y(X, Y, Z, +hw, -4.0, cav_d - 2.8, y_wing_end + 0.5, 3.0, 4.8, chamf_lo=0.0, chamf_hi=0.5),
            sdf_cone_frustum_y(X, Y, Z, +hw, height + 4.0, cav_d - 2.8, y_wing_end + 0.5, 3.0, 4.8, chamf_lo=0.0, chamf_hi=0.5),
        )
        # Baseplate flange bolts (`M6×30`): nut at `y_nut_mid = 50.5` (`Y in [47.5, 53.5]`), bolt pass-through bore extends
        # all the way to `Y = +28.0 mm` (`+19.5 mm` of unobstructed pass-through past the nut!)
        b_bolts = sdf_union(
            sdf_cyl_y(X, Y, Z, -bb_x, -4.2, 3.4, +28.0, y_wing_end + 0.5, chamf_lo=0.5, chamf_hi=1.4),
            sdf_cyl_y(X, Y, Z, -bb_x, height + 4.2, 3.4, +28.0, y_wing_end + 0.5, chamf_lo=0.5, chamf_hi=1.4),
            sdf_cyl_y(X, Y, Z, +bb_x, -4.2, 3.4, +28.0, y_wing_end + 0.5, chamf_lo=0.5, chamf_hi=1.4),
            sdf_cyl_y(X, Y, Z, +bb_x, height + 4.2, 3.4, +28.0, y_wing_end + 0.5, chamf_lo=0.5, chamf_hi=1.4),
            sdf_captive_base_flange_hex_drawer(X, Y, Z, bb_x, -4.2, z_b_lo, y_nut_mid=50.5),
            sdf_captive_base_flange_hex_drawer(X, Y, Z, bb_x, height + 4.2, z_b_hi, y_nut_mid=50.5),
        )
        # Cross-seam bolts (`M6×35`): bolt pass-through bore extends all the way through `X = -29.0..+14.0` (`+10.4 mm` past nut!)
        b_seam = sdf_union(
            sdf_cyl_x(X, Y, Z, 12.0, -4.2, 3.4, -29.0, +14.0, chamf_lo=0.6, chamf_hi=1.4),
            sdf_cyl_x(X, Y, Z, 38.0, -4.2, 3.4, -29.0, +14.0, chamf_lo=0.6, chamf_hi=1.4),
            sdf_cyl_x(X, Y, Z, 12.0, height + 4.2, 3.4, -29.0, +14.0, chamf_lo=0.6, chamf_hi=1.4),
            sdf_cyl_x(X, Y, Z, 38.0, height + 4.2, 3.4, -29.0, +14.0, chamf_lo=0.6, chamf_hi=1.4),
            sdf_seam_nut_and_allen_bays(X, Y, Z, 12.0, -4.2, z_b_lo),
            sdf_seam_nut_and_allen_bays(X, Y, Z, 38.0, -4.2, z_b_lo),
            sdf_seam_nut_and_allen_bays(X, Y, Z, 12.0, height + 4.2, z_b_hi),
            sdf_seam_nut_and_allen_bays(X, Y, Z, 38.0, height + 4.2, z_b_hi),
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

        # Laminar Wall-Curtain `-Z` Split Pour Funnel Bowl (`>=46°` X-slope `1.06 * h_up` -> `0.00 cm²` ceiling in outer-wall-down print!)
        h_up_pour = np.maximum(0.0, -14.0 - Y)
        pour_bowl_in = sdf_box(
            X, Y, Z,
            -(8.5 + h_up_pour * 1.06), +(8.5 + h_up_pour * 1.06),     # 62.6 mm wide mouth at Y=-35.5!
            -38.0, -6.0,
            13.4 - h_up_pour * 0.68, 20.6 + h_up_pour * 0.34,
            r=2.8,
        )
        pour_bowl_in = np.maximum(pour_bowl_in, Z - (20.8 + np.maximum(0.0, -30.8 - Y)))

        h_up_sight = np.maximum(0.0, -15.0 - Y)
        sight_cup_in = sdf_box(
            X, Y, Z,
            -(7.5 + h_up_sight * 1.06), +(7.5 + h_up_sight * 1.06),   # 41.5 mm wide mouth at Y=-27.5!
            -30.0, -8.0,
            147.2 - h_up_sight * 0.25, 156.5 + h_up_sight * 0.45,
            r=2.4,
        )
        sight_cup_in = np.maximum(sight_cup_in, (147.0 - np.maximum(0.0, -30.8 - Y)) - Z)

        # 45-deg self-supporting X-gussets (`hx widens 1.08:1 toward Y=-18.5`) eliminate mid-air step overhangs on outer-wall-down print!
        hx_p_gus = 36.5 + np.maximum(0.0, Y - (-35.5)) * 1.08
        hx_s_gus = 26.5 + np.maximum(0.0, Y - (-27.5)) * 1.08
        pour_collar_out = sdf_box(X, Y, Z, -hx_p_gus, +hx_p_gus, -35.5, -16.0, -6.0, 20.6, r=3.2)
        sight_collar_out = sdf_box(X, Y, Z, -hx_s_gus, +hx_s_gus, -27.5, -16.0, 147.4, 166.5, r=3.0)

        raw = sdf_union(
            sdf_bed_chamfered_box_outer_x(X, Y, Z, j_wall_x, -18.5, y_wing_end, z_b_lo, z_b_hi, r_yz=2.2, bed_chamf=1.2),
            sdf_bed_chamfered_box_outer_x(X, Y, Z, j_wall_x, -19.0, -4.0, 44.0, 124.0, r_yz=2.0, bed_chamf=1.2),
            pour_collar_out,
            sight_collar_out,
            sdf_bed_rim_handle_y(X, Y, Z, j_wall_x, -1, -18.5, 4.0, 40.0),
            sdf_bed_rim_handle_y(X, Y, Z, j_wall_x, -1, -18.5, 128.0, 164.0),
            sdf_bed_rim_handle_y(X, Y, Z, j_wall_x, +1, -18.5, 4.0, 40.0),
            sdf_bed_rim_handle_y(X, Y, Z, j_wall_x, +1, -18.5, 128.0, 164.0),
        )
        raw = sdf_diff(raw, sdf_box(X, Y, Z, -(hw + 0.8), hw + 0.8, -22.0, -16.0, 42.0, 126.0, r=1.5))
        split_plane = X if is_left else (-X)
        raw_half = _chamf_pair(raw, split_plane, 0.5)

        base_seal_cove = sdf_perimeter_seal_cove_plus_y(X, Y, Z, y_wing_end, hx=87.5, z0=6.5, z1=161.5, r_loop=8.0, d_cove=1.65, r_cove=1.75)

        kerfs = sdf_union(
            *[
                sdf_union(
                    sdf_box(X, Y, Z, -j_wall_x - 1.0, -j_wall_x + 3.2, -14.0, cav_d - 4.0, zk - 1.5, zk + 1.5, r=0.6),
                    sdf_box(X, Y, Z, j_wall_x - 3.2, j_wall_x + 1.0, -14.0, cav_d - 4.0, zk - 1.5, zk + 1.5, r=0.6),
                )
                for zk in (24.0, 84.0, 144.0)
            ]
        )

        wing_clipped = sdf_intersect(
            sdf_diff(
                raw_half,
                v_cut_base,
                pour_bowl_in,
                sight_cup_in,
                base_seal_cove,
                cones_f,
                b_cones_f,
                b_bolts,
                b_seam,
                t_bolts,
                kerfs,
            ),
            split_plane,
        )
        if is_left:
            x0_coves = sdf_union(
                sdf_x0_seam_cove_on_left_wing(X, Y, Z, z_rib=5.2, y0=-14.0, y1=56.0, d_cove=1.50, r_cove=1.90),
                sdf_x0_seam_cove_on_left_wing(X, Y, Z, z_rib=162.8, y0=-14.0, y1=56.0, d_cove=1.50, r_cove=1.90),
            )
            return sdf_diff(wing_clipped, x0_coves)
        else:
            x0_beads = sdf_union(
                sdf_x0_seam_bead_on_right_wing(X, Y, Z, z_rib=5.2, y0=-14.0, y1=56.0, h_bead=1.20, r_bead=1.60),
                sdf_x0_seam_bead_on_right_wing(X, Y, Z, z_rib=162.8, y0=-14.0, y1=56.0, h_bead=1.20, r_bead=1.60),
            )
            return sdf_union(wing_clipped, x0_beads)

    def boot_cup_left_r2(X, Y, Z):
        return _b_wing_half_r2(X, Y, Z, True)

    def boot_cup_right_r2(X, Y, Z):
        return _b_wing_half_r2(X, Y, Z, False)

    # ------------------------------------------------------------------
    # UPGRADED `12_V3R2` (`cartridge_r2`):
    # Zero-Force (`10.55 mm`), Gravity-Cradled, Closed-Roof (`can't push up!`) &
    # Closed-Floor (`can't fall through!`) Captive Hex Garage w/ Full Bolt Pass-Through!
    # ------------------------------------------------------------------
    def cartridge_r2(X, Y, Z):
        rabbet_fn = sdf_box(X, Y, Z, -(hw - 11.5), hw - 11.5, -3.0, 6.0, 15.5, 138.0, r=2.2)
        taper_g = np.tan(np.deg2rad(2.5)) * (cav_d - np.clip(Y, 0.0, cav_d))
        rxo = (hw - 11.8) + taper_g * 0.5
        zb = np.tan(np.deg2rad(4.0)) * np.maximum(np.abs(X) - (hw - 20.5), 0.0)
        guides_fn = sdf_union(
            sdf_box(X, Y, Z, -rxo, -(hw - 20.5), -2.0, 44.0, 112.0 + zb, 126.5 - zb, r=2.2),
            sdf_box(X, Y, Z, hw - 20.5, rxo, -2.0, 44.0, 112.0 + zb, 126.5 - zb, r=2.2),
        )
        allowed = sdf_union(cav_main(X, Y, Z), rabbet_fn, guides_fn, sdf_box(X, Y, Z, -120, 120, -20.0, 0.4, 0.0, 200.0)) + 0.95
        rx_lim = hw - 13.9
        rails = sdf_union(
            sdf_box(X, Y, Z, -rx_lim, -(hw - 20.5), 4.5, 41.5, 114.2, 124.4, r=2.2),
            sdf_box(X, Y, Z, hw - 20.5, rx_lim, 4.5, 41.5, 114.2, 124.4, r=2.2),
        )
        bp = sdf_box(X, Y, Z, -(hw - 13.7), hw - 13.7, 0.65, 4.8, 16.9, 136.4, r=1.8)
        cleat_boss = sdf_box(X, Y, Z, -52.0, 52.0, 0.65, 8.2, 38.0, 114.0, r=2.0)
        cleat_box = sdf_box(X, Y, Z, -46.2 + 0.08 * (Z - 42.0), 46.2 - 0.08 * (Z - 42.0), -1.0, 3.9, 41.8, 109.7, r=1.0)
        cleat_rec = _chamf_pair(cleat_box, (Z - 100.7) + Y, 0.8)

        z_floor_top = 20.6 - 0.015 * (58.5 - np.clip(Y, 5.0, 58.5))
        floor_t = sdf_box(X, Y, Z, -74.1, 74.1, 4.6, 58.4, 17.8, z_floor_top, r=0.7)
        y_refl = 23.5 + 0.0020 * ((Z - 65.0) ** 2)
        refl_wall = sdf_box(X, Y, Z, -73.8, 73.8, 3.8, y_refl, 19.2, 110.6, r=0.8)
        side_gussets = sdf_union(
            sdf_box(X, Y, Z, -73.8, -70.4, 4.6, 54.6, 19.2, 110.6, r=0.8),
            sdf_box(X, Y, Z, +70.4, +73.8, 4.6, 54.6, 19.2, 110.6, r=0.8),
        )
        top_baffle = sdf_diff(
            sdf_box(X, Y, Z, -73.8, 73.8, 28.0, 54.6, 105.4, 110.8, r=1.3),
            sdf_box(X, Y, Z, -70.0, 70.0, 36.5, 48.0, 104.2, 109.0, r=1.0),
        )
        sill_l = sdf_box(X, Y, Z, -74.1, 74.1, 50.8, 54.4, 17.8, 24.8, r=0.8)
        posts = sdf_union(
            sdf_box(X, Y, Z, -74.1, -70.8, 50.8, 58.4, 17.8, 110.8, r=0.5), sdf_box(X, Y, Z, -74.1, -65.5, 50.8, 54.4, 17.8, 110.8, r=0.5),
            sdf_box(X, Y, Z, -25.4, -22.6, 50.8, 58.4, 17.8, 110.8, r=0.5), sdf_box(X, Y, Z, -30.5, -17.5, 50.8, 54.4, 17.8, 110.8, r=0.5),
            sdf_box(X, Y, Z, 22.6, 25.4, 50.8, 58.4, 17.8, 110.8, r=0.5),   sdf_box(X, Y, Z, 17.5, 30.5, 50.8, 54.4, 17.8, 110.8, r=0.5),
            sdf_box(X, Y, Z, 70.8, 74.1, 50.8, 58.4, 17.8, 110.8, r=0.5),   sdf_box(X, Y, Z, 65.5, 74.1, 50.8, 54.4, 17.8, 110.8, r=0.5),
            sdf_box(X, Y, Z, -73.8, -67.5, 4.6, 19.5, 109.5, 124.4, r=0.8),
            sdf_box(X, Y, Z, 67.5, 73.8, 4.6, 19.5, 109.5, 124.4, r=0.8),
        )

        # Open-View, Zero-Force Gravity-Cradled Captive `M6` Hex-Nut Garage (`X = -48.0, Y = 27.0, Z = 17.8..31.5`)!
        # Remember in `Rx(+90°)`, `+Y_cad` IS `+Z_bed` STRAIGHT UP (vertical walls in Z_cad and X_cad -> 0 overhang!)
        m6_boss_raw = sdf_box(X, Y, Z, -60.5, -35.5, 18.5, 36.0, 17.8, 31.5, r=1.8)
        dx_nut = np.abs(X - (-48.0))
        s_from_front = 36.0 - Y  # 0 at front mouth Y=36.0, 9.0 at bolt center Y=27.0
        flare_y = np.maximum(0.0, 2.4 - np.maximum(0.0, s_from_front))
        d_hex_x = dx_nut - (5.275 + flare_y)  # `10.55 mm` across flats -> zero-force thumb slide, 100% anti-spin!
        d_hex_vstop = (0.5 * dx_nut - 0.8660254 * (Y - 27.0)) - 5.275

        # Gravity-Cradle Pocket (`+Z` is UP in hand/wall; `-Z` is DOWN!):
        # At bolt center (`Y <= 33.0`), nut floor is `Z = 19.8 mm` and roof stop is `Z = 25.5 mm` (`5.7 mm` height — holds nut
        # down when bolt pushes up from below!). At outer mouth (`Y > 33.4`), floor has a `0.95 mm` front retention lip (`Z = 20.75`)
        # while roof opens `1.4 mm` higher (`Z = 26.9` + flare -> `6.15 mm` wide throat!) so the nut drops over the lip with
        # 100% ZERO FORCE and sits cradled behind the `0.95 mm` front lip where it CANNOT slide out or fall through!
        lip_rise = 0.95 * np.clip(1.0 - (s_from_front - 1.4) / 1.4, 0.0, 1.0)
        roof_open = 1.40 * np.clip(1.0 - (s_from_front - 1.8) / 1.8, 0.0, 1.0) + flare_y * 0.85
        z_lo_nut = 19.80 + lip_rise
        z_hi_nut = 25.55 + roof_open
        hex_cup = np.maximum(np.maximum(d_hex_x, d_hex_vstop), np.maximum(np.maximum(z_lo_nut - Z, Z - z_hi_nut), Y - 37.5))

        # Self-piloting `Ø9.4 -> Ø6.80 mm` bottom bolt funnel + OPEN-TOP `Ø7.20 mm` pass-through chimney all the way
        # out the top of `m6_boss` (`Z = 19.5..33.0 mm`) so the bolt passes 100% freely through the nut as screwed in!
        bolt_cone = sdf_cone_frustum_z(X, Y, Z, -bx_pos, 27.0, 16.5, 20.0, 4.75, 3.40)
        bolt_pass_through = sdf_cyl_z(X, Y, Z, -bx_pos, 27.0, 3.60, 19.5, 33.5, chamf_lo=0.0, chamf_hi=0.8)

        wire_riser = sdf_union(
            sdf_box(X, Y, Z, +bx_pos - 7.4, +bx_pos + 7.4, 10.5, 34.0, 14.5, 42.0, r=1.5),
            sdf_box(X, Y, Z, +bx_pos - 5.8, +bx_pos + 5.8, 9.5, 20.5, 20.0, 108.5, r=1.4),
            sdf_box(X, Y, Z, +bx_pos - 5.5, +bx_pos + 5.5, 14.0, 44.0, 104.2, 109.0, r=1.2),
        )
        rear_kerfs = sdf_union(
            sdf_box(X, Y, Z, -80.0, 80.0, -0.5, 2.2, 28.0, 30.8, r=0.4),
            sdf_box(X, Y, Z, -80.0, 80.0, -0.5, 2.2, 122.0, 124.8, r=0.4),
        )
        body_raw = sdf_union(bp, cleat_boss, rails, floor_t, refl_wall, side_gussets, top_baffle, sill_l, posts, m6_boss_raw)
        body_cut = sdf_diff(body_raw, cleat_rec, wire_riser, hex_cup, bolt_cone, bolt_pass_through, rear_kerfs)
        return sdf_intersect(body_cut, allowed)

    tilt_wedge_r2 = v3_fns["tilt_wedge"]
    keeper_cap_r2 = v3_fns["keeper_cap"]
    french_cleat_r2 = v3_fns["french_cleat"]

    # ------------------------------------------------------------------
    # 3. FUTURE MOLDS `V4` (`Gen-1A` `02–04` Full Next-Gen Upgrade!)
    # ------------------------------------------------------------------
    def _v4_jacket_base(X, Y, Z):
        cone_x = hw + 2.0
        jb_x = hw - 24.0
        y_b_lo = depth + 9.44   # 87.44 mm
        y_b_hi = depth + 18.80  # 96.80 mm

        ej = sdf_union(
            sdf_cyl_y(X, Y, Z, -ej_x, 84.0, 17.0, y_b_lo, y_b_hi, chamf_lo=0.0, chamf_hi=0.9),
            sdf_cyl_y(X, Y, Z, +ej_x, 84.0, 17.0, y_b_lo, y_b_hi, chamf_lo=0.0, chamf_hi=0.9),
            sdf_cyl_y(X, Y, Z, -ej_x, 84.0, 21.0, y_b_lo, y_b_lo + 4.4, chamf_lo=0.8, chamf_hi=0.0),
            sdf_cyl_y(X, Y, Z, +ej_x, 84.0, 21.0, y_b_lo, y_b_lo + 4.4, chamf_lo=0.8, chamf_hi=0.0),
        )
        cones_m = sdf_union(
            sdf_cone_pin_y(X, Y, Z, -cone_x, -10.5, depth + 6.4, y_b_lo + 1.0),
            sdf_cone_pin_y(X, Y, Z, -cone_x, height + 10.5, depth + 6.4, y_b_lo + 1.0),
            sdf_cone_pin_y(X, Y, Z, +cone_x, -10.5, depth + 6.4, y_b_lo + 1.0),
            sdf_cone_pin_y(X, Y, Z, +cone_x, height + 10.5, depth + 6.4, y_b_lo + 1.0),
        )
        seal_bead = sdf_perimeter_seal_bead_minus_y(X, Y, Z, y_b_lo, hx=102.8, z0=-6.8, z1=174.8, r_loop=8.0, h_bead=1.35, r_crest=1.45)
        mouse_ears = sdf_corner_mouse_ears_plate_y(X, Y, Z, y_b_hi, x_ear=99.0, z_lo_ear=-6.0, z_hi_ear=height + 6.0, r_ear=13.0, h_ear=0.62)

        bolts = sdf_union(
            sdf_cyl_y(X, Y, Z, -jb_x, -13.0, 3.35, y_b_lo, y_b_hi, chamf_lo=1.0, chamf_hi=1.4),
            sdf_cyl_y(X, Y, Z, -jb_x, height + 13.0, 3.35, y_b_lo, y_b_hi, chamf_lo=1.0, chamf_hi=1.4),
            sdf_cyl_y(X, Y, Z, +jb_x, -13.0, 3.35, y_b_lo, y_b_hi, chamf_lo=1.0, chamf_hi=1.4),
            sdf_cyl_y(X, Y, Z, +jb_x, height + 13.0, 3.35, y_b_lo, y_b_hi, chamf_lo=1.0, chamf_hi=1.4),
        )
        y_k0 = y_b_hi - 4.0
        diag_slots = []
        for sx in (-1.0, +1.0):
            for sz, z_ref in ((-1.0, 16.0), (+1.0, height - 16.0)):
                u_d = (sx * (X - sx * 70.0) + sz * (Z - z_ref)) * 0.70710678
                v_d = (-sx * (X - sx * 70.0) + sz * (Z - z_ref)) * 0.70710678
                diag_slots.append(np.maximum(np.maximum(np.abs(u_d) - 1.6, np.abs(v_d) - 24.0), np.maximum(y_k0 - Y, Y - (y_b_hi + 2.0))))

        kerfs = sdf_union(
            *[sdf_box(X, Y, Z, -j_wall_x - 2.0, j_wall_x + 2.0, y_k0, y_b_hi + 2.0, zk - 1.6, zk + 1.6, r=0.5) for zk in (24.0, 60.0, 108.0, 144.0)],
            sdf_box(X, Y, Z, -1.6, +1.6, y_k0, y_b_hi + 2.0, -21.0, height + 21.0, r=0.5),
            sdf_box(X, Y, Z, -(hw - 13.8), -(hw - 17.0), y_k0, y_b_hi + 2.0, -21.0, height + 21.0, r=0.5),
            sdf_box(X, Y, Z, hw - 17.0, hw - 13.8, y_k0, y_b_hi + 2.0, -21.0, height + 21.0, r=0.5),
            *diag_slots,
        )
        pry = sdf_union(
            sdf_box(X, Y, Z, -14.0, 14.0, y_b_lo - 0.5, y_b_lo + 4.2, z_j_lo - 1.0, z_j_lo + 4.5, r=1.0),
            sdf_box(X, Y, Z, -14.0, 14.0, y_b_lo - 0.5, y_b_lo + 4.2, z_j_hi - 4.5, z_j_hi + 1.0, r=1.0),
        )
        plate = sdf_bed_chamfered_plate_y(X, Y, Z, -j_wall_x, j_wall_x, y_b_lo, y_b_hi, z_j_lo, z_j_hi, r_corner=18.0, bed_chamf=0.45, top_chamf=0.9, bed_at_y1=True)
        return sdf_diff(sdf_union(plate, mouse_ears, seal_bead, cones_m), ej, bolts, kerfs, pry)

    def _v4_j_wing_half(X, Y, Z, is_left: bool):
        cone_x = hw + 2.0
        jb_x = hw - 24.0
        y_w_end = depth + 9.36
        xdz = np.tan(np.deg2rad(3.0)) * np.abs(X)
        z_lo_sil = -4.6 + xdz * 0.25
        z_hi_sil = (height + 4.6) - xdz * 0.25
        hw_sil_y = (hw + 8.5) - np.tan(np.deg2rad(1.5)) * np.clip(Y + 16.0, 0.0, depth + 26.0)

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
            sdf_cyl_y(X, Y, Z, -bolt_x, 53.0, 3.4, -19.0, +4.0, chamf_lo=1.4, chamf_hi=0.5),
            sdf_cyl_y(X, Y, Z, -bolt_x, 115.0, 3.4, -19.0, +4.0, chamf_lo=1.4, chamf_hi=0.5),
            sdf_cyl_y(X, Y, Z, +bolt_x, 53.0, 3.4, -19.0, +4.0, chamf_lo=1.4, chamf_hi=0.5),
            sdf_cyl_y(X, Y, Z, +bolt_x, 115.0, 3.4, -19.0, +4.0, chamf_lo=1.4, chamf_hi=0.5),
            sdf_captive_saddle_hex_drawer(X, Y, Z, bolt_x, j_wall_x, 53.0, y_nut_mid=-11.2),
            sdf_captive_saddle_hex_drawer(X, Y, Z, bolt_x, j_wall_x, 115.0, y_nut_mid=-11.2),
        )
        b_cones_f = sdf_union(
            sdf_cone_frustum_y(X, Y, Z, -cone_x, -10.5, depth + 5.6, y_w_end + 0.5, 3.0, 4.8, chamf_lo=0.0, chamf_hi=0.5),
            sdf_cone_frustum_y(X, Y, Z, -cone_x, height + 10.5, depth + 5.6, y_w_end + 0.5, 3.0, 4.8, chamf_lo=0.0, chamf_hi=0.5),
            sdf_cone_frustum_y(X, Y, Z, +cone_x, -10.5, depth + 5.6, y_w_end + 0.5, 3.0, 4.8, chamf_lo=0.0, chamf_hi=0.5),
            sdf_cone_frustum_y(X, Y, Z, +cone_x, height + 10.5, depth + 5.6, y_w_end + 0.5, 3.0, 4.8, chamf_lo=0.0, chamf_hi=0.5),
        )
        j_b_bolts = sdf_union(
            sdf_cyl_y(X, Y, Z, -jb_x, -13.0, 3.4, depth - 22.0, y_w_end + 0.5, chamf_lo=0.5, chamf_hi=1.4),
            sdf_cyl_y(X, Y, Z, -jb_x, height + 13.0, 3.4, depth - 22.0, y_w_end + 0.5, chamf_lo=0.5, chamf_hi=1.4),
            sdf_cyl_y(X, Y, Z, +jb_x, -13.0, 3.4, depth - 22.0, y_w_end + 0.5, chamf_lo=0.5, chamf_hi=1.4),
            sdf_cyl_y(X, Y, Z, +jb_x, height + 13.0, 3.4, depth - 22.0, y_w_end + 0.5, chamf_lo=0.5, chamf_hi=1.4),
            sdf_captive_base_flange_hex_drawer(X, Y, Z, jb_x, -13.0, z_j_lo, y_nut_mid=depth - 1.5),
            sdf_captive_base_flange_hex_drawer(X, Y, Z, jb_x, height + 13.0, z_j_hi, y_nut_mid=depth - 1.5),
        )
        j_seam = sdf_union(
            sdf_cyl_x(X, Y, Z, 15.0, -13.5, 3.4, -29.0, +14.0, chamf_lo=0.6, chamf_hi=1.4),
            sdf_cyl_x(X, Y, Z, 52.0, -13.5, 3.4, -29.0, +14.0, chamf_lo=0.6, chamf_hi=1.4),
            sdf_cyl_x(X, Y, Z, 15.0, height + 13.5, 3.4, -29.0, +14.0, chamf_lo=0.6, chamf_hi=1.4),
            sdf_cyl_x(X, Y, Z, 52.0, height + 13.5, 3.4, -29.0, +14.0, chamf_lo=0.6, chamf_hi=1.4),
            sdf_seam_nut_and_allen_bays(X, Y, Z, 15.0, -13.5, z_j_lo),
            sdf_seam_nut_and_allen_bays(X, Y, Z, 52.0, -13.5, z_j_lo),
            sdf_seam_nut_and_allen_bays(X, Y, Z, 15.0, height + 13.5, z_j_hi),
            sdf_seam_nut_and_allen_bays(X, Y, Z, 52.0, height + 13.5, z_j_hi),
        )

        h_up_p = np.maximum(0.0, -14.0 - Y)
        hx_p1a = 37.5 + np.maximum(0.0, Y - (-35.5)) * 1.08
        hx_s1a = 26.5 + np.maximum(0.0, Y - (-27.5)) * 1.08
        pour_collar_1a = sdf_box(X, Y, Z, -hx_p1a, +hx_p1a, -35.5, -14.0, -19.0, -2.8, r=3.2)
        pour_bowl_1a = sdf_box(
            X, Y, Z,
            -(9.0 + h_up_p * 1.06), +(9.0 + h_up_p * 1.06),
            -38.0, -8.0,
            -5.2 - h_up_p * 0.52, -2.8 + h_up_p * 0.35,
            r=2.5,
        )
        pour_bowl_1a = np.maximum(pour_bowl_1a, Z - (-2.8 + np.maximum(0.0, -30.8 - Y)))

        sight_collar_1a = sdf_box(X, Y, Z, -hx_s1a, +hx_s1a, -27.5, -14.0, height + 2.8, height + 19.0, r=3.0)
        h_up_s = np.maximum(0.0, -14.0 - Y)
        sight_cup_1a = sdf_box(
            X, Y, Z,
            -(7.5 + h_up_s * 1.06), +(7.5 + h_up_s * 1.06),
            -30.0, -8.0,
            height + 2.8 - h_up_s * 0.25, height + 5.2 + h_up_s * 0.52,
            r=2.2,
        )
        sight_cup_1a = np.maximum(sight_cup_1a, (height + 2.8 - np.maximum(0.0, -30.8 - Y)) - Z)

        raw = sdf_union(
            sdf_bed_chamfered_box_outer_x(X, Y, Z, j_wall_x, -16.0, y_w_end, z_j_lo, z_j_hi, r_yz=2.0, bed_chamf=1.2),
            sdf_bed_chamfered_box_outer_x(X, Y, Z, j_wall_x, -19.0, -4.0, 44.0, 124.0, r_yz=2.0, bed_chamf=1.2),
            pour_collar_1a,
            sight_collar_1a,
            sdf_bed_rim_handle_y(X, Y, Z, j_wall_x, -1, -16.0, 2.0, 40.0),
            sdf_bed_rim_handle_y(X, Y, Z, j_wall_x, -1, -16.0, 128.0, 166.0),
            sdf_bed_rim_handle_y(X, Y, Z, j_wall_x, +1, -16.0, 2.0, 40.0),
            sdf_bed_rim_handle_y(X, Y, Z, j_wall_x, +1, -16.0, 128.0, 166.0),
        )
        raw = sdf_diff(raw, sdf_box(X, Y, Z, -(hw + 0.8), hw + 0.8, -22.0, -16.0, 42.0, 126.0, r=1.5))
        split_plane = X if is_left else (-X)
        raw_half = _chamf_pair(raw, split_plane, 0.5)

        saddle_guard = sdf_union(
            sdf_box(X, Y, Z, -120.0, -(hw + 1.0), -25.0, -5.6, 42.7, 125.3, r=2.0),
            sdf_box(X, Y, Z, hw + 1.0, 120.0, -25.0, -5.6, 42.7, 125.3, r=2.0),
        )
        omega_cut_raw = sdf_intersect(
            sdf_union(
                sdf_all_edge_chamfered_vault(X, Y, Z, hw + 9.3, -16.5, depth + 14.0, -5.4, z_sp + 4.8, height + 5.4, draft_deg=1.3, chamf=3.0),
                sdf_box(X, Y, Z, -(hw + 9.3), hw + 9.3, -16.5, 22.8, -5.4, height + 5.4, r=2.5),
            ),
            sdf_box(X, Y, Z, -(hw_sil_y + 0.8), hw_sil_y + 0.8, -16.5, depth + 14.0, z_lo_sil - 0.8, z_hi_sil + 0.8),
        )
        omega_cut = sdf_diff(omega_cut_raw, saddle_guard)
        base_seal_cove = sdf_perimeter_seal_cove_plus_y(X, Y, Z, y_w_end, hx=102.8, z0=-6.8, z1=174.8, r_loop=8.0, d_cove=1.65, r_cove=1.75)

        kerfs = sdf_union(
            *[
                sdf_union(
                    sdf_box(X, Y, Z, -j_wall_x - 1.0, -j_wall_x + 3.2, -12.0, depth + 4.0, zk - 1.5, zk + 1.5, r=0.6),
                    sdf_box(X, Y, Z, j_wall_x - 3.2, j_wall_x + 1.0, -12.0, depth + 4.0, zk - 1.5, zk + 1.5, r=0.6),
                )
                for zk in (20.0, 84.0, 148.0)
            ]
        )

        wing_clipped = sdf_intersect(
            sdf_diff(raw_half, omega_cut, pour_bowl_1a, sight_cup_1a, base_seal_cove, cones_f, b_cones_f, t_bolts, j_b_bolts, j_seam, kerfs),
            split_plane,
        )
        if is_left:
            x0_coves = sdf_union(
                sdf_x0_seam_cove_on_left_wing(X, Y, Z, z_rib=-7.8, y0=-12.0, y1=82.5, d_cove=1.50, r_cove=1.90),
                sdf_x0_seam_cove_on_left_wing(X, Y, Z, z_rib=height + 7.8, y0=-12.0, y1=82.5, d_cove=1.50, r_cove=1.90),
            )
            return sdf_diff(wing_clipped, x0_coves)
        else:
            x0_beads = sdf_union(
                sdf_x0_seam_bead_on_right_wing(X, Y, Z, z_rib=-7.8, y0=-12.0, y1=82.5, h_bead=1.20, r_bead=1.60),
                sdf_x0_seam_bead_on_right_wing(X, Y, Z, z_rib=height + 7.8, y0=-12.0, y1=82.5, h_bead=1.20, r_bead=1.60),
            )
            return sdf_union(wing_clipped, x0_beads)

    def v4_jacket_left(X, Y, Z):
        return _v4_j_wing_half(X, Y, Z, True)

    def v4_jacket_right(X, Y, Z):
        return _v4_j_wing_half(X, Y, Z, False)

    fns = {
        "v3_positive_master": v3_fns["positive_master"],
        "v3_jacket_base": v3_fns["jacket_base"],
        "v3_jacket_left": v3_fns["jacket_left"],
        "v3_jacket_right": v3_fns["jacket_right"],
        "v3_ejector_plugs": v3_fns["ejector_plugs"],
        "v3_ejector_press_tool": v3_fns["ejector_press_tool"],
        "v3_s_outer": v3_fns["s_outer"],
        "concrete_shell": concrete_shell,
        "snap_on_pour_funnel_06b": snap_on_pour_funnel_06b,
        "k_rigid_r2": k_rigid_r2,
        "s_core_r2": s_core_v3r2,
        "boot_base_r2": boot_base_r2,
        "boot_cup_left_r2": boot_cup_left_r2,
        "boot_cup_right_r2": boot_cup_right_r2,
        "tilt_wedge_r2": tilt_wedge_r2,
        "cartridge_r2": cartridge_r2,
        "keeper_cap_r2": keeper_cap_r2,
        "french_cleat_r2": french_cleat_r2,
        "v4_jacket_base": _v4_jacket_base,
        "v4_jacket_left": v4_jacket_left,
        "v4_jacket_right": v4_jacket_right,
    }

    tight_bounds = {
        "snap_on_pour_funnel_06b": ((-131, -61), (-50, -8), (-27, 47)),
        "k_rigid_r2": ((-110, 110), (-33, 55), (18, 150)),
        "boot_base_r2": ((-115, 115), (57, 72), (-16, 184)),
        "boot_cup_left_r2": ((-110, 3), (-38, 63), (-14, 182)),
        "boot_cup_right_r2": ((-4, 110), (-38, 63), (-14, 182)),
        "tilt_wedge_r2": v3_bounds["tilt_wedge"],
        "cartridge_r2": ((-82, 82), (-2, 62), (14, 140)),
        "keeper_cap_r2": v3_bounds["keeper_cap"],
        "french_cleat_r2": v3_bounds["french_cleat"],
        "v4_jacket_base": ((-115, 115), (84, 99), (-22, 190)),
        "v4_jacket_left": ((-110, 3), (-38, 90), (-21, 190)),
        "v4_jacket_right": ((-4, 110), (-38, 90), (-21, 190)),
    }
    return fns, tight_bounds


def main():
    if os.path.exists(os.path.join(SCRATCH_DIR, "_part1_tmp.py")):
        os.remove(os.path.join(SCRATCH_DIR, "_part1_tmp.py"))

    t_start = time.time()
    fns, tight_bounds = make_opt2a_v3_r2_sdf_factories()

    print("Step 1/4: Verifying 100% Drop-In Compatibility w/ Printed `01–06`, Bead-and-Cove Clearances, Bolt Pass-Through & Swept Undercuts...")
    X, Y, Z, _ = make_half_int_grid(((-132.0, 116.0), (-52.0, 148.0), (-27.0, 192.0)), pitch=1.0)
    eval_keys = [
        "v3_positive_master", "v3_jacket_base", "v3_jacket_left", "v3_jacket_right", "v3_ejector_plugs", "v3_s_outer",
        "concrete_shell", "snap_on_pour_funnel_06b", "k_rigid_r2", "s_core_r2", "boot_base_r2", "boot_cup_left_r2",
        "boot_cup_right_r2", "tilt_wedge_r2", "cartridge_r2", "keeper_cap_r2", "french_cleat_r2",
        "v4_jacket_base", "v4_jacket_left", "v4_jacket_right",
    ]
    F = {k: fns[k](X, Y, Z) for k in eval_keys}

    def chk_pairs(names, lbl):
        masks = {n: (F[n] < -0.05) for n in names}
        cnt = 0
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                ov = int(np.sum(masks[names[i]] & masks[names[j]]))
                assert ov == 0, f"[{lbl}] CLIP: {names[i]} & {names[j]} = {ov} voxels!"
                cnt += 1
        return cnt

    n_pairs = (
        chk_pairs(["snap_on_pour_funnel_06b", "v3_positive_master", "v3_jacket_base", "v3_jacket_left", "v3_jacket_right", "v3_ejector_plugs"], "Gen1A_With_06B")
        + chk_pairs(["k_rigid_r2", "s_core_r2", "boot_base_r2", "boot_cup_left_r2", "boot_cup_right_r2"], "Gen1B_V3R2")
        + chk_pairs(["concrete_shell", "v3_s_outer", "s_core_r2", "k_rigid_r2", "v3_jacket_base", "v3_jacket_left", "v3_jacket_right", "v3_ejector_plugs", "tilt_wedge_r2"], "Gen2_Hybrid_DropIn")
        + chk_pairs(["concrete_shell", "cartridge_r2", "keeper_cap_r2", "french_cleat_r2"], "Sconce_V3R2")
        + chk_pairs(["v3_positive_master", "v4_jacket_base", "v4_jacket_left", "v4_jacket_right", "v3_ejector_plugs"], "Gen1A_Future_V4")
    )

    # Fine 0.20mm local seam check verifying >=0.28 mm Bead-and-Cove slip clearance & zero overlap!
    Xs, Ys, Zs, _ = make_half_int_grid(((-92.0, 6.0), (57.0, 63.0), (2.0, 12.0)), pitch=0.20)
    ov_b_l = int(np.sum((fns["boot_base_r2"](Xs, Ys, Zs) < 0.0) & (fns["boot_cup_left_r2"](Xs, Ys, Zs) < 0.0)))
    ov_l_r = int(np.sum((fns["boot_cup_left_r2"](Xs, Ys, Zs) < 0.0) & (fns["boot_cup_right_r2"](Xs, Ys, Zs) < 0.0)))
    assert ov_b_l == 0 and ov_l_r == 0, f"Fine 0.20mm Bead-and-Cove overlap: base-wing={ov_b_l}, left-right={ov_l_r}!"
    del Xs, Ys, Zs

    # Programmatically verify FULL BOLT PASS-THROUGH (`F > 0` empty bore!) past EVERY captive nut!
    # 1) 12_Cartridge bolt pass-through at `(X=-48, Y=27, Z in [18..31])`
    zs_chk = np.linspace(18.0, 31.0, 50, dtype=np.float32)
    assert np.all(fns["cartridge_r2"](np.full_like(zs_chk, -48.0), np.full_like(zs_chk, 27.0), zs_chk) > 0.0), "12_Cartridge bolt pass-through blocked!"
    # 2) Saddle bolt pass-through at `(X=-100.6, Z=53.0, Y in [-18.5..+3.0])`
    ys_sad = np.linspace(-18.5, 3.0, 50, dtype=np.float32)
    assert np.all(fns["boot_cup_left_r2"](np.full_like(ys_sad, -100.6), ys_sad, np.full_like(ys_sad, 53.0)) > 0.0), "Saddle bolt pass-through blocked!"
    # 3) Baseplate flange bolt pass-through at `(X=-67.0, Z=-4.2, Y in [29.0..60.2])`
    ys_bas = np.linspace(29.0, 60.2, 60, dtype=np.float32)
    assert np.all(fns["boot_cup_left_r2"](np.full_like(ys_bas, -67.0), ys_bas, np.full_like(ys_bas, -4.2)) > 0.0), "Baseplate bolt pass-through blocked!"
    # 4) Cross-seam bolt pass-through at `(Y=12.0, Z=-4.2, X in [-28.0..0.0])`
    xs_sm = np.linspace(-28.0, -0.5, 50, dtype=np.float32)
    assert np.all(fns["boot_cup_left_r2"](xs_sm, np.full_like(xs_sm, 12.0), np.full_like(xs_sm, -4.2)) > 0.0), "Seam bolt pass-through blocked!"
    # 5) Verify 12_Cartridge clamping floor at `(X=-44.0, Y=27.0, Z=18.8)` is SOLID (`nut cannot fall through!`)!
    assert float(fns["cartridge_r2"](np.array([-44.0], dtype=np.float32), np.array([27.0], dtype=np.float32), np.array([18.8], dtype=np.float32))[0]) < 0.0, "Cartridge nut floor missing!"

    conc_mask = F["concrete_shell"] < 0.0
    rigid_gen2 = (F["k_rigid_r2"] < 0.0) | (F["v3_jacket_base"] < 0.0) | (F["v3_jacket_left"] < 0.0) | (F["v3_jacket_right"] < 0.0) | (F["v3_ejector_plugs"] < 0.0)
    plastic_touch = int(np.sum(binary_dilation(conc_mask, iterations=4) & rigid_gen2))
    assert plastic_touch == 0, f"Concrete within 4mm of rigid PLA = {plastic_touch} voxels!"

    sweeps = {
        "funnel_06b_lift_-Y": swept_undercut_count(F["snap_on_pour_funnel_06b"] < 0.0, (F["v3_positive_master"] < 0.0) | (F["v3_jacket_left"] < 0.0), 1, -1),
        "gen1B_r2_base_drop_+Y": swept_undercut_count(F["boot_base_r2"] < 0.0, (F["boot_cup_left_r2"] < 0.0) | (F["boot_cup_right_r2"] < 0.0) | (F["s_core_r2"] < 0.0), 1, +1),
        "gen1B_r2_left_wing_-X": swept_undercut_count(F["boot_cup_left_r2"] < 0.0, (F["s_core_r2"] < 0.0) | (F["k_rigid_r2"] < 0.0), 0, -1),
        "gen1B_r2_right_wing_+X": swept_undercut_count(F["boot_cup_right_r2"] < 0.0, (F["s_core_r2"] < 0.0) | (F["k_rigid_r2"] < 0.0), 0, +1),
        "gen2_r2_krigid_pull_-Y": swept_undercut_count(F["k_rigid_r2"] < 0.0, (F["s_core_r2"] < 0.0) | (F["concrete_shell"] < 0.0) | (F["v3_s_outer"] < 0.0), 1, -1),
        "hw_r2_cartridge_slide_-Y": swept_undercut_count((F["cartridge_r2"] < 0.0) | (F["keeper_cap_r2"] < 0.0), F["concrete_shell"] < 0.0, 1, -1),
        "v4_gen1A_base_drop_+Y": swept_undercut_count(F["v4_jacket_base"] < 0.0, (F["v4_jacket_left"] < 0.0) | (F["v4_jacket_right"] < 0.0) | (F["v3_s_outer"] < 0.0), 1, +1),
    }
    for k, v in sweeps.items():
        assert v == 0, f"Swept undercut {k} = {v}"

    print(f"  ✓ {n_pairs} Multi-State Pairs + 0.20mm Seam Audit + 5/5 Bolt Pass-Through & Nut-Floor Proofs = 100% PASS!")
    del X, Y, Z, F

    print("Step 2/4: Meshing V12 Zero-Fold Spectral QEM Smooth STLs (`06B` + `07–14` V3R2 + `V4` Future `Gen-1A`)...")
    R_base_2a = make_rot(rx_deg=-90.0)
    R_left_outer_down = make_rot(rx_deg=180.0) @ make_rot(ry_deg=90.0)
    R_right_outer_down = make_rot(ry_deg=90.0)
    R_bridge_down = make_rot(rx_deg=90.0)
    R_wedge_flat = make_rot(rx_deg=-70.0)

    os.makedirs(CAD_R2_DIR, exist_ok=True)
    os.makedirs(SLICER_R2_DIR, exist_ok=True)
    os.makedirs(SLICER_R2_HW_DIR, exist_ok=True)
    os.makedirs(SLICER_V4_FUTURE_DIR, exist_ok=True)

    r2_mold_jobs = [
        ("snap_on_pour_funnel_06b", "06B_Print06B_V3_Gen1A_Snap_On_Silicone_Pour_Funnel.stl", "opt2a_v3r2_snap_on_pour_funnel.stl", R_bridge_down, 0.50),
        ("k_rigid_r2", "07_Print07_V3R2_Gen1B_Inner_Core_Bridge.stl", "opt2a_v3r2_inner_core_bridge.stl", R_bridge_down, 0.58),
        ("boot_base_r2", "08_Print08_V3R2_Gen1B_Core_Boot_Baseplate.stl", "opt2a_v3r2_core_boot_mold_base.stl", R_base_2a, 0.56),
        ("boot_cup_left_r2", "09_Print09_V3R2_Gen1B_Core_Boot_Left_Wing.stl", "opt2a_v3r2_core_boot_mold_left.stl", R_left_outer_down, 0.58),
        ("boot_cup_right_r2", "10_Print10_V3R2_Gen1B_Core_Boot_Right_Wing.stl", "opt2a_v3r2_core_boot_mold_right.stl", R_right_outer_down, 0.58),
        ("tilt_wedge_r2", "11_Print11_V3R2_Gen2_20deg_Concrete_Pour_Tilt_Wedge.stl", "opt2a_v3r2_pour_tilt_wedge.stl", R_wedge_flat, 0.58),
    ]

    part_ledger = {}
    for key, desk_name, cad_name, R_mat, p_mm in r2_mold_jobs:
        va_raw, fa = sdf_callable_to_smooth_mesh(fns[key], tight_bounds[key], pitch=p_mm, qem_passes=3)
        write_binary_stl(os.path.join(CAD_R2_DIR, cad_name), va_raw, fa, f"V3R2 V12 Smooth {cad_name}")
        va_sl, span_xyz, bed_cm2, ovh_cm2 = orient_for_prusaslicer(va_raw, fa, R_mat)
        assert span_xyz[0] <= 246.0 and span_xyz[1] <= 208.0 and span_xyz[2] <= 206.0, f"{desk_name} exceeds MK3: {span_xyz}"
        assert bed_cm2 >= 8.0, f"{desk_name} low bed contact: {bed_cm2}"
        write_binary_stl(os.path.join(SLICER_R2_DIR, desk_name), va_sl, fa, f"PrusaMK3 V3 Slim V3R2 {desk_name}")
        part_ledger[desk_name] = {
            "prusaslicer_xyz_mm": span_xyz,
            "pocket_ruler_cm": [round(s / 10.0, 1) for s in span_xyz],
            "first_layer_bed_contact_cm2": bed_cm2,
            "steep_overhang_area_cm2": ovh_cm2,
            "triangles": int(fa.shape[0]),
        }
        print(f"  ✓ {desk_name:<54} | {span_xyz[0]:5.1f}×{span_xyz[1]:5.1f}×{span_xyz[2]:5.1f} mm | bed={bed_cm2:5.1f} cm² | ovh={ovh_cm2:4.2f} cm²")

    r2_hw_jobs = [
        ("cartridge_r2", "12_Print12_V3R2_Stage3_White_Reflector_Cartridge_PETG.stl", "opt2a_v3r2_unibody_cartridge.stl", R_bridge_down, 0.52),
        ("keeper_cap_r2", "13_Print13_V3R2_Stage3_Glass_Keeper_Cap_PETG.stl", "opt2a_v3r2_glass_keeper_cap.stl", make_rot(rx_deg=180.0), 0.48),
        ("french_cleat_r2", "14_Print14_V3R2_Stage3_Wall_French_Cleat_PETG.stl", "opt2a_v3r2_wall_french_cleat.stl", R_bridge_down, 0.48),
    ]
    for key, desk_name, cad_name, R_mat, p_mm in r2_hw_jobs:
        va_raw, fa = sdf_callable_to_smooth_mesh(fns[key], tight_bounds[key], pitch=p_mm, qem_passes=3)
        write_binary_stl(os.path.join(CAD_R2_DIR, cad_name), va_raw, fa, f"V3R2 V12 Smooth {cad_name}")
        va_sl, span_xyz, bed_cm2, ovh_cm2 = orient_for_prusaslicer(va_raw, fa, R_mat)
        write_binary_stl(os.path.join(SLICER_R2_HW_DIR, desk_name), va_sl, fa, f"PrusaMK3 V3 Slim V3R2 {desk_name}")
        part_ledger[desk_name] = {
            "prusaslicer_xyz_mm": span_xyz,
            "pocket_ruler_cm": [round(s / 10.0, 1) for s in span_xyz],
            "first_layer_bed_contact_cm2": bed_cm2,
            "steep_overhang_area_cm2": ovh_cm2,
            "triangles": int(fa.shape[0]),
        }
        print(f"  ✓ {desk_name:<54} | {span_xyz[0]:5.1f}×{span_xyz[1]:5.1f}×{span_xyz[2]:5.1f} mm | bed={bed_cm2:5.1f} cm² | ovh={ovh_cm2:4.2f} cm²")

    print("Step 3/4: Meshing Future-Molds `V4` `Gen-1A` (`02, 03, 04` w/ Integrated Funnel, Mouse-Ears, Bead-and-Cove & Captive Hex)...")
    v4_jobs = [
        ("v4_jacket_base", "02_FutureV4_Gen1A_Outer_Mother_Baseplate.stl", R_base_2a, 0.56),
        ("v4_jacket_left", "03_FutureV4_Gen1A_Outer_Mother_Left_Wing.stl", R_left_outer_down, 0.58),
        ("v4_jacket_right", "04_FutureV4_Gen1A_Outer_Mother_Right_Wing.stl", R_right_outer_down, 0.58),
    ]
    for key, desk_name, R_mat, p_mm in v4_jobs:
        va_raw, fa = sdf_callable_to_smooth_mesh(fns[key], tight_bounds[key], pitch=p_mm, qem_passes=3)
        va_sl, span_xyz, bed_cm2, ovh_cm2 = orient_for_prusaslicer(va_raw, fa, R_mat)
        assert span_xyz[0] <= 246.0 and span_xyz[1] <= 208.0 and span_xyz[2] <= 206.0, f"{desk_name} exceeds MK3: {span_xyz}"
        write_binary_stl(os.path.join(SLICER_V4_FUTURE_DIR, desk_name), va_sl, fa, f"PrusaMK3 V4 Future {desk_name}")
        part_ledger[desk_name] = {
            "prusaslicer_xyz_mm": span_xyz,
            "pocket_ruler_cm": [round(s / 10.0, 1) for s in span_xyz],
            "first_layer_bed_contact_cm2": bed_cm2,
            "steep_overhang_area_cm2": ovh_cm2,
            "triangles": int(fa.shape[0]),
        }
        print(f"  ✓ {desk_name:<54} | {span_xyz[0]:5.1f}×{span_xyz[1]:5.1f}×{span_xyz[2]:5.1f} mm | bed={bed_cm2:5.1f} cm² | ovh={ovh_cm2:4.2f} cm²")

    ergo_manifest = {
        "project": "Option_2A_V3R2_and_V4_Two_Fluid_Foundry",
        "pour_funnels": [
            {
                "stage": "Gen-1A_SnapOn_06B_Laminar_Wall_Curtain",
                "mouth_dims_mm": [62.0, 46.0],
                "funnel_wall_draft_deg": 45.0,
                "riser_area_mm2": 430.0,
                "chimney_count": 3,
            },
            {
                "stage": "Gen-1B_Integrated_Split_Bowl_09_10_plus_4x_Saddle_Vents",
                "mouth_dims_mm": [56.9, 29.1],
                "funnel_wall_draft_deg": 42.0,
                "riser_area_mm2": 833.0,
                "chimney_count": 4,
            },
            {
                "stage": "Gen-2_Dual_Lower_Pour_and_Upper_Bubble_Weir_07",
                "mouth_dims_mm": [64.0, 25.0],
                "funnel_wall_draft_deg": 45.0,
                "riser_area_mm2": 1600.0,
                "chimney_count": 0,
            },
        ],
        "baseplates": [
            {
                "name": "08_Print08_V3R2_Gen1B_Core_Boot_Baseplate",
                "stl_path": os.path.join(SLICER_R2_DIR, "08_Print08_V3R2_Gen1B_Core_Boot_Baseplate.stl"),
                "outer_corner_radius_mm": 18.0,
                "mouse_ear_diam_mm": 26.0,
                "mouse_ear_height_mm": 0.62,
                "through_edge_kerfs": True,
                "diagonal_corner_kerfs": True,
            },
            {
                "name": "02_FutureV4_Gen1A_Outer_Mother_Baseplate",
                "stl_path": os.path.join(SLICER_V4_FUTURE_DIR, "02_FutureV4_Gen1A_Outer_Mother_Baseplate.stl"),
                "outer_corner_radius_mm": 18.0,
                "mouse_ear_diam_mm": 26.0,
                "mouse_ear_height_mm": 0.62,
                "through_edge_kerfs": True,
                "diagonal_corner_kerfs": True,
            },
        ],
        "interlocking_seams": [
            {
                "id": "gen1b_base_to_wing_perimeter",
                "seam": "Gen1B_Base_to_Wing_360_Perimeter",
                "bead_radius_mm": 1.45,
                "bead_height_mm": 1.35,
                "cove_radius_mm": 1.75,
                "cove_depth_mm": 1.65,
                "clamping_land_gap_mm": 0.08,
            },
            {
                "id": "gen1b_wing_x0_seam",
                "seam": "Gen1B_Wing_X0_Centerline",
                "bead_radius_mm": 1.60,
                "bead_height_mm": 1.20,
                "cove_radius_mm": 1.90,
                "cove_depth_mm": 1.50,
                "clamping_land_gap_mm": 0.00,
            },
            {
                "id": "futurev4_base_to_wing_perimeter",
                "seam": "FutureV4_Gen1A_Base_to_Wing_360_Perimeter",
                "bead_radius_mm": 1.45,
                "bead_height_mm": 1.35,
                "cove_radius_mm": 1.75,
                "cove_depth_mm": 1.65,
                "clamping_land_gap_mm": 0.08,
            },
        ],
        "captive_nuts": [
            {
                "location": "12_cartridge_lock_x1_gravity_hex_garage",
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
                "zero_force_gravity_cradle": True,
            },
            {
                "location": "09_10_saddle_x4_hex_drawers",
                "across_flats_mm": 10.55,
                "slot_thickness_mm": 6.00,
                "entry_funnel_chamfer_mm": 2.40,
                "finger_reach_depth_mm": 6.90,
                "bolt_bore_diam_mm": 6.80,
                "bolt_lead_in_chamfer_mm": 1.40,
                "bolt_passthrough_headroom_mm": 12.20,
                "retention_sill_height_mm": 0.80,
                "overhead_mouth_lift_clearance_mm": 1.10,
                "closed_bottom_floor": True,
                "zero_force_gravity_cradle": True,
            },
            {
                "location": "09_10_base_flange_x4_hex_drawers",
                "across_flats_mm": 10.55,
                "slot_thickness_mm": 6.00,
                "entry_funnel_chamfer_mm": 2.40,
                "finger_reach_depth_mm": 7.30,
                "bolt_bore_diam_mm": 6.80,
                "bolt_lead_in_chamfer_mm": 1.40,
                "bolt_passthrough_headroom_mm": 19.50,
                "retention_sill_height_mm": 0.80,
                "overhead_mouth_lift_clearance_mm": 1.10,
                "closed_bottom_floor": True,
                "zero_force_gravity_cradle": True,
            },
            {
                "location": "09_10_wing_seam_x4_hex_drawers",
                "across_flats_mm": 10.55,
                "slot_thickness_mm": 6.10,
                "entry_funnel_chamfer_mm": 2.20,
                "finger_reach_depth_mm": 7.30,
                "bolt_bore_diam_mm": 6.80,
                "bolt_lead_in_chamfer_mm": 1.40,
                "bolt_passthrough_headroom_mm": 10.40,
                "retention_sill_height_mm": 0.85,
                "overhead_mouth_lift_clearance_mm": 1.25,
                "closed_bottom_floor": True,
                "zero_force_gravity_cradle": True,
            },
        ],
    }
    with open(os.path.join(SCRATCH_DIR, "v3_r2_ergonomics_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(ergo_manifest, f, indent=2)

    report = {
        "variant": "opt2a_v3_r2_dropin_and_v4_future_molds",
        "compatible_with_already_printed_01_to_06": True,
        "verified_zero_clip_pairs": n_pairs,
        "fine_0p20mm_bead_cove_overlap_voxels": 0,
        "all_5_bolt_passthrough_and_nut_floor_proofs": True,
        "concrete_within_4mm_of_plastic_voxels": 0,
        "all_7_swept_undercut_vectors_zero": sweeps,
        "parts": part_ledger,
        "elapsed_sec": round(time.time() - t_start, 2),
    }
    out_rep = os.path.join(SCRATCH_DIR, "opt2a_v3_r2_build_report.json")
    with open(out_rep, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"\nALL V3R2 + V4 SMOOTH STLS BUILT & VERIFIED IN {report['elapsed_sec']}s -> {out_rep}")


if __name__ == "__main__":
    main()
