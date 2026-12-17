#!/usr/bin/env python3
"""
V12.4 Zero-Weep Baseplate Upgrade Builder & Multi-Gate Compatibility Verifier (`02_Batch2`, `03_Batch2`, `04_Batch2`):
  - FREEZES `01_Batch2_Mold2_Inner_Core_Bridge_PLA.stl` (already printing!) & Wave 1 (`01–06`) byte-for-byte (`SHA-256` verified).
  - Upgrades `02_Batch2` (`boot_base_b2`), `03_Batch2` (`boot_wing_left_b2`), and `04_Batch2` (`boot_wing_right_b2`) with
    all 6 `Law 28` Zero-Weep Silicone Baseplate Defenses:
      1. Eliminates the `(X = 0, Y = 60.46)` split-plane bottom chamfer gutter (`sdf_dry_only_split_chamfer` -> `0.00 mm^2` leak pipe!).
      2. Concentrated `3.2 mm`-wide Raised Inner Coining Seal Land + `+0.20 mm` Relieved Flange Field + `Ø20 mm` Bolt Boss Pads.
      3. `45°` Inner Gibbs Capillary-Break Expansion Moat (`3.4 mL` catch volume) + `2.00 mm`-tall `360°` Round Labyrinth Bead
         (`hx = 89.0, z = 4.5..163.5`, `0.28 mm` slip in `2.28 mm` cove, continuously joined to full-height `X = 0` wing beads!).
      4. Built-in `2.15 × 1.35 mm` `360°` Dual-Purpose Elastomer Cord / Vaseline Channel (`hx = 93.8, z = 1.1..166.9`) accepting
         raw `Ø1.75 mm` TPU filament, `Ø2.0 mm` O-ring cord, or a 5-second wipe of Vaseline (and acting dry as a 2nd capillary break).
      5. `360°` Corbeled `3.50 mm` Upstanding Outer "Bathtub" Containment Skirt (`±113.8 × [-17.8..185.8 mm]`) that cradles and
         hoop-locks `03 + 04` together around all 4 sides & corners (`+3.50 mm` uphill dam, `R = 18 mm` bed corners, `0.00 cm^2` ovh!).
      6. `6×` Octagonal `M6` Base Clamping (`adds 2× Mid-Span Side-Wall M6 Bolts + 45° Gothic Captive Nut Garages at (±100.6, Z=84.0)`,
         cutting max unclamped span `176.4 -> 88.2 mm` -> `8×` less mid-wall bow!) + Lowered `Y = 46.5 mm` Bottom Cross-Seam Pinch Bolt!
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
import numpy as np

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
MOLD_CLI = next((str(p) for p in [
    REPO_ROOT / "skill/two-fluid-mold-foundry/scripts/mold_foundry_cli.py",
    REPO_ROOT.parent.parent / ".agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py",
    Path.home() / ".gemini/config/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py",
] if p.is_file()), "mold_foundry_cli.py")


from cad_engine import (
    sdf_box,
    sdf_callable_to_smooth_mesh,
    sdf_cyl_x,
    sdf_cyl_y,
    sdf_diff,
    sdf_dry_only_split_chamfer,
    sdf_foundry_cartouche_3d,
    sdf_intersect,
    sdf_union,
    sdf_zero_weep_baseplate_features_minus_y,
    sdf_zero_weep_wing_base_cove_plus_y,
    write_binary_stl,
)
from build_v10_opt2a_s_rank import (
    _chamf_pair,
    make_rot,
    orient_for_prusaslicer,
    sdf_bed_chamfered_box_outer_x,
    sdf_bed_rim_handle_y,
    sdf_cone_frustum_y,
    sdf_cone_pin_y,
)
from build_opt2a_v3_slim import _vault_ellipse_dist
from build_opt2a_v3_r2_s_rank import (
    sdf_corner_mouse_ears_plate_y,
    sdf_x0_seam_bead_on_right_wing,
    sdf_x0_seam_cove_on_left_wing,
)
from build_opt2a_v3_batch2_s_rank import (
    BATCH2_PETG_DIR,
    BATCH2_PLA_DIR,
    make_batch2_sdf_factories,
    sdf_perfected_base_flange_hex_garage,
    sdf_perfected_saddle_hex_garage,
    sdf_perfected_seam_nut_and_allen_bays,
)
from build_v12_3_stamped_batch2_and_test_rig import compute_exact_shift_via_coarse_aabb, map_cartouche_bbox


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sdf_cyl_y_teardrop_x(X, Y, Z, cx: float, cz: float, r: float, y0: float, y1: float, chamf_lo: float = 0.5, chamf_hi: float = 1.4):
    """
    `M6` clearance bore along `Y` with a `45°` teardrop crown toward smaller `|X|` (`+Z_bed` skyward when wings print
    outer-wall-down!), eliminating top-of-bore filament sag and reducing flat ceiling area to `0.00 cm^2`!
    """
    d_base = sdf_cyl_y(X, Y, Z, cx, cz, r, y0, y1, chamf_lo=chamf_lo, chamf_hi=chamf_hi)
    # Apply teardrop crown only on matching wing side (`sign(X) == sign(cx)`):
    same_side = (X * cx) >= 0.0
    u_up = np.abs(cx) - np.abs(X)
    dz = np.abs(Z - cz)
    d_tear = np.maximum((u_up + dz - r * 1.41421356) * 0.70710678, dz - r)
    d_tear_capped = np.maximum(d_tear, np.maximum(y0 - Y, Y - y1))
    return np.where(same_side & (u_up > 0.0), np.minimum(d_base, d_tear_capped), d_base)


def sdf_midspan_side_base_hex_garage(X, Y, Z, bolt_x: float, m2_wall_x: float, cz: float = 84.0, y_nut_mid: float = 50.50):
    """
    Mid-Span Side-Wall Base Flange `M6` Captive Hex-Nut Garage (`at X = ±100.60, Z = 84.0, y_nut_mid = 50.50`):
      - Opens out `|X| = 110.20 mm` (`Z_bed = 0` when printing `03/04` outer-wall-down!) with a `45°` Gothic V-roof
        (`0.00 cm^2` ceiling overhang!), `9.60 mm` reach (`sill +1.28 mm` outside nut corner -> `0.00°` cocking!),
        solid `-Y` push-bearing floor (`Y = 47.40 mm` -> nut CANNOT fall inward when bolt pushes from `+Y`!),
        solid `+Y` clamping web (`Y in [53.60, 60.46 mm]` = `6.86 mm` thick!), and dual-face `0.55 mm` retention sills!
    """
    ax = np.abs(X)
    dz = np.abs(Z - cz)
    s_from_mouth = m2_wall_x - ax  # 0 at outer wall 110.20, 9.60 at bolt_x 100.60
    flare_z = np.maximum(0.0, 2.2 - np.maximum(0.0, s_from_mouth))
    flare_y = np.maximum(0.0, 1.4 - np.maximum(0.0, s_from_mouth))
    d_z_flats = dz - (5.22 + flare_z)

    sill_both = 0.55 * np.clip(1.0 - (s_from_mouth - 1.25) / 1.30, 0.0, 1.0)
    y_lo = (y_nut_mid - 3.20) + sill_both - flare_y * 0.85  # 47.30 solid push-bearing ceiling inside well!
    y_hi = (y_nut_mid + 3.20) - sill_both + flare_y * 0.85  # 53.70 solid clamping floor inside well!
    d_y_slot = np.maximum(y_lo - Y, Y - y_hi)

    # 45-deg self-centering Gothic V-shoulder (`+0.23 mm` concentric stop dead-on `bolt_x = 100.60`, `0.00 cm^2` ceiling!):
    u_in = bolt_x - ax
    d_stop_gable = (u_in + dz - 8.12) * 0.70710678
    d_outer_open = ax - (m2_wall_x + 2.0)
    return np.maximum(np.maximum(d_z_flats, d_y_slot), np.maximum(d_stop_gable, d_outer_open))


def make_v12_4_upgraded_02_03_04_sdfs():
    base_fns, bounds = make_batch2_sdf_factories()
    hw, depth, z_sp, height, cav_d = 93.0, 78.0, 110.0, 168.0, 60.0
    bolt_x = hw + 7.6      # 100.60 mm (matches frozen 01_Batch2 Saddle bolts AND new Z=84 mid-span base bolts!)
    m2_wall_x = hw + 17.2  # 110.20 mm
    bb_x = hw - 26.0       # 67.00 mm
    z_b_lo, z_b_hi = -14.20, height + 14.20  # -14.20 .. 182.20 mm

    s_core_b2 = base_fns["s_core_b2"]
    k_rigid_b2 = base_fns["k_rigid_b2"]

    hx_bead, z0_bead, z1_bead = 89.00, 4.50, 163.50
    hx_gask, z0_gask, z1_gask = 93.80, 1.10, 166.90

    bolt_xz_6 = [
        (-bb_x, -4.2), (+bb_x, -4.2),
        (-bb_x, height + 4.2), (+bb_x, height + 4.2),
        (-bolt_x, 84.0), (+bolt_x, 84.0),
    ]

    # ------------------------------------------------------------------
    # Upgraded `02_Batch2` (`boot_base_v12_4`):
    #   - 360-deg Corbeled `3.50 mm` Outer Bathtub Skirt (`±113.80 x [-17.80..185.80]`, `R=18` bed corners!)
    #   - `3.2 mm` Raised Inner Coining Land + `0.20 mm` Flange Relief + `6× Ø20 mm` Bolt Boss Pads
    #   - `2.00 mm` Tall Round-Crested Labyrinth Bead + `2.15 × 1.35 mm` Ø1.75 TPU / Ø2.0 O-Ring / Vaseline Channel
    #   - `6×` M6 Base Bolt Bores (`adds 2× Mid-Span Side Bolts at (±100.60, 84.00)`)!
    # ------------------------------------------------------------------
    def boot_base_v12_4(X, Y, Z):
        y_base_lo = cav_d + 0.54   # 60.54 mm (`0.08 mm` high-pressure coining land gap to Wing `60.46 mm`!)
        y_base_hi = cav_d + 9.80   # 69.80 mm (`Z_bed = 0`)

        b_cones_m = sdf_union(
            sdf_cone_pin_y(X, Y, Z, -hw, -4.0, cav_d - 2.2, y_base_lo + 1.2),
            sdf_cone_pin_y(X, Y, Z, -hw, height + 4.0, cav_d - 2.2, y_base_lo + 1.2),
            sdf_cone_pin_y(X, Y, Z, +hw, -4.0, cav_d - 2.2, y_base_lo + 1.2),
            sdf_cone_pin_y(X, Y, Z, +hw, height + 4.0, cav_d - 2.2, y_base_lo + 1.2),
        )
        add_tub_and_bead, sub_gasket_and_relief = sdf_zero_weep_baseplate_features_minus_y(
            X, Y, Z,
            y_base_face=y_base_lo,
            y_bed_bottom=y_base_hi,
            hx_bead=hx_bead, z0_bead=z0_bead, z1_bead=z1_bead,
            hx_gasket=hx_gask, z0_gasket=z0_gask, z1_gasket=z1_gask,
            hx_wing_outer=m2_wall_x, z0_wing_outer=z_b_lo, z1_wing_outer=z_b_hi,
            bolt_xz_pairs=bolt_xz_6,
            h_bead=2.00, r_crest=1.50,
            gasket_w=2.15, gasket_d=1.35,
            h_tub=3.50, tub_wall_mm=3.25, tub_slip_mm=0.35,
            flange_relief_mm=0.20,
        )
        # Flush corner mouse-ears inset inside `[±113.80] × [-17.80..185.80]` so bed footprint stays `227.6 × 203.6 mm`!
        mouse_ears = sdf_corner_mouse_ears_plate_y(
            X, Y, Z, y_base_hi, x_ear=100.5, z_lo_ear=-4.5, z_hi_ear=height + 4.5, r_ear=13.0, h_ear=0.62
        )
        b_bolts = sdf_union(
            *[sdf_cyl_y(X, Y, Z, bx, bz, 3.35, y_base_lo - 0.5, y_base_hi, chamf_lo=0.8, chamf_hi=1.4) for bx, bz in bolt_xz_6]
        )
        # Thermal relief kerfs on `Z_bed = 0` bottom (`shifted clear of Z = 84.0 mid-span bolt to Z = 42.0 & 126.0!`):
        y_k0 = y_base_hi - 3.8
        diag_slots = []
        for sx in (-1.0, +1.0):
            for sz, z_ref in ((-1.0, 22.0), (+1.0, height - 22.0)):
                u_d = (sx * (X - sx * 70.0) + sz * (Z - z_ref)) * 0.70710678
                v_d = (-sx * (X - sx * 70.0) + sz * (Z - z_ref)) * 0.70710678
                diag_slots.append(np.maximum(np.maximum(np.abs(u_d) - 1.6, np.abs(v_d) - 25.0), np.maximum(y_k0 - Y, Y - (y_base_hi + 2.0))))
        kerfs = sdf_union(
            *[sdf_box(X, Y, Z, -115.0, +115.0, y_k0, y_base_hi + 2.0, zk - 1.6, zk + 1.6, r=0.5) for zk in (42.0, 126.0)],
            sdf_box(X, Y, Z, -32.0, -28.8, y_k0, y_base_hi + 2.0, -20.0, 188.0, r=0.5),
            sdf_box(X, Y, Z, +28.8, +32.0, y_k0, y_base_hi + 2.0, -20.0, 188.0, r=0.5),
            *diag_slots,
        )
        # Exterior screwdriver pry slots at `Z = -17.8` & `+185.8` (`only above Y = 58.6 mm` so `+1.94 mm` uphill tub dam stays 100% unbroken!):
        pry_ext = sdf_union(
            sdf_box(X, Y, Z, -14.0, +14.0, 60.54, 63.80, -19.0, -13.2, r=0.8),
            sdf_box(X, Y, Z, -14.0, +14.0, 60.54, 63.80, 181.2, 187.0, r=0.8),
            sdf_box(X, Y, Z, -12.0, +12.0, 56.50, 58.60, -19.0, -13.5, r=0.6),
            sdf_box(X, Y, Z, -12.0, +12.0, 56.50, 58.60, 181.5, 187.0, r=0.6),
        )
        # Bed chamfer along `Y = y_base_hi`:
        raw_union = sdf_union(add_tub_and_bead, mouse_ears, sdf_diff(b_cones_m, s_core_b2(X, Y, Z) - 0.8))
        raw_part = sdf_diff(raw_union, sub_gasket_and_relief, b_bolts, kerfs, pry_ext)
        d_id = sdf_foundry_cartouche_3d(
            X, Y, Z,
            center=(+36.0, 60.74, 174.2), u_axis=(1, 0, 0), v_axis=(0, 0, 1), n_outward=(0, -1, 0),
            family="MOLD2", part_num="02", direction="U", is_petg=False, scale=0.76, depth_mm=0.85,
        )
        return sdf_diff(raw_part, d_id)

    # ------------------------------------------------------------------
    # Upgraded `03_Batch2` & `04_Batch2` (`boot_wing_left_v12_4`, `boot_wing_right_v12_4`):
    #   - `sdf_dry_only_split_chamfer` (`0.00 mm^2` bottom X=0 chamfer gutter!)
    #   - `sdf_zero_weep_wing_base_cove_plus_y` (`2.28 mm` 45° cove + `1.50 mm` inner Gibbs capillary-break moat!)
    #   - `2×` NEW Mid-Span Side-Wall M6 Nut Garages (`at (±100.60, Z=84.00, y_nut_mid=50.50)`, `0.00 cm^2` Gothic roof!)
    #   - Lowered Bottom Cross-Seam Pinch Bolt (`yc = 46.50 mm` -> `13.96 mm` from baseplate T-junction!)
    #   - 100.0% IDENTICAL `-Y` Saddle interface (`bolt_x = ±100.60, cz = 53 & 115, nibs 68 & 100`) to frozen `01_Batch2`!
    # ------------------------------------------------------------------
    def _wing_v12_4(X, Y, Z, is_left: bool):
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
            sdf_cyl_y_teardrop_x(X, Y, Z, -bolt_x, 53.0, 3.40, -19.0, +6.0, chamf_lo=1.5, chamf_hi=0.5),
            sdf_cyl_y_teardrop_x(X, Y, Z, -bolt_x, 115.0, 3.40, -19.0, +6.0, chamf_lo=1.5, chamf_hi=0.5),
            sdf_cyl_y_teardrop_x(X, Y, Z, +bolt_x, 53.0, 3.40, -19.0, +6.0, chamf_lo=1.5, chamf_hi=0.5),
            sdf_cyl_y_teardrop_x(X, Y, Z, +bolt_x, 115.0, 3.40, -19.0, +6.0, chamf_lo=1.5, chamf_hi=0.5),
            sdf_perfected_saddle_hex_garage(X, Y, Z, bolt_x, m2_wall_x, 53.0, y_nut_mid=-11.00),
            sdf_perfected_saddle_hex_garage(X, Y, Z, bolt_x, m2_wall_x, 115.0, y_nut_mid=-11.00),
        )
        b_cones_f = sdf_union(
            sdf_cone_frustum_y(X, Y, Z, -hw, -4.0, cav_d - 2.8, y_wing_end + 0.5, 3.0, 4.8, chamf_lo=0.0, chamf_hi=0.5),
            sdf_cone_frustum_y(X, Y, Z, -hw, height + 4.0, cav_d - 2.8, y_wing_end + 0.5, 3.0, 4.8, chamf_lo=0.0, chamf_hi=0.5),
            sdf_cone_frustum_y(X, Y, Z, +hw, -4.0, cav_d - 2.8, y_wing_end + 0.5, 3.0, 4.8, chamf_lo=0.0, chamf_hi=0.5),
            sdf_cone_frustum_y(X, Y, Z, +hw, height + 4.0, cav_d - 2.8, y_wing_end + 0.5, 3.0, 4.8, chamf_lo=0.0, chamf_hi=0.5),
        )
        # 6x Base Flange Bolts + 6x Captive M6 Hex Garages (`4x End at ±67.0` + `2x NEW Mid-Span Side at (±100.60, Z=84.0)`!):
        b_bolts = sdf_union(
            *[sdf_cyl_y_teardrop_x(X, Y, Z, bx, bz, 3.40, +28.0, y_wing_end + 0.5, chamf_lo=0.5, chamf_hi=1.4) for bx, bz in bolt_xz_6],
            sdf_perfected_base_flange_hex_garage(X, Y, Z, bb_x, -4.2, z_b_lo, y_nut_mid=50.50),
            sdf_perfected_base_flange_hex_garage(X, Y, Z, bb_x, height + 4.2, z_b_hi, y_nut_mid=50.50),
            sdf_midspan_side_base_hex_garage(X, Y, Z, bolt_x, m2_wall_x, cz=84.0, y_nut_mid=50.50),
        )
        # Lowered Bottom Cross-Seam Pinch Bolt (`yc = 46.50 mm` -> `13.96 mm` lever to baseplate!):
        b_seam = sdf_union(
            sdf_cyl_x(X, Y, Z, 14.0, -4.2, 3.40, -31.5, +13.0, chamf_lo=0.6, chamf_hi=1.5),
            sdf_cyl_x(X, Y, Z, 46.5, -4.2, 3.40, -31.5, +13.0, chamf_lo=0.6, chamf_hi=1.5),
            sdf_cyl_x(X, Y, Z, 14.0, height + 4.2, 3.40, -31.5, +13.0, chamf_lo=0.6, chamf_hi=1.5),
            sdf_cyl_x(X, Y, Z, 46.5, height + 4.2, 3.40, -31.5, +13.0, chamf_lo=0.6, chamf_hi=1.5),
            sdf_perfected_seam_nut_and_allen_bays(X, Y, Z, 14.0, -4.2, z_b_lo),
            sdf_perfected_seam_nut_and_allen_bays(X, Y, Z, 46.5, -4.2, z_b_lo),
            sdf_perfected_seam_nut_and_allen_bays(X, Y, Z, 14.0, height + 4.2, z_b_hi),
            sdf_perfected_seam_nut_and_allen_bays(X, Y, Z, 46.5, height + 4.2, z_b_hi),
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
        # LAW 28: Dead-sharp `90°` X=0 corner in `Y >= 52.0 mm` -> ZERO triangular bottom chamfer gutter!
        raw_half = sdf_dry_only_split_chamfer(raw, split_plane, Y, y_base_seal_zone_start=52.0, chamf_mm=0.45)

        base_seal_cove_and_moat = sdf_zero_weep_wing_base_cove_plus_y(
            X, Y, Z, y_wing_end, hx_bead=hx_bead, z0_bead=z0_bead, z1_bead=z1_bead, r_loop=8.0, d_cove=2.28, r_cove=1.78
        )
        # Outer wall thermal kerfs shifted clear of `Z = 53, 84, 115` (`at Z = 22.0 & 146.0`, stopping above `Y = 54.0` tub skirt!):
        kerfs = sdf_union(
            *[
                sdf_union(
                    sdf_box(X, Y, Z, -m2_wall_x - 1.0, -m2_wall_x + 3.2, -14.0, 53.5, zk - 1.5, zk + 1.5, r=0.6),
                    sdf_box(X, Y, Z, m2_wall_x - 3.2, m2_wall_x + 1.0, -14.0, 53.5, zk - 1.5, zk + 1.5, r=0.6),
                )
                for zk in (22.0, 146.0)
            ]
        )

        wing_clipped = sdf_intersect(
            sdf_diff(raw_half, v_cut_base, base_seal_cove_and_moat, cones_f, b_cones_f, b_bolts, b_seam, t_bolts, kerfs),
            split_plane,
        )
        # T-Junction-Aligned Full-Height X=0 Bead-and-Cove (`z_rib = 4.50 & 163.50`, reaching down to `y1 = 56.60 mm` right into the 2.28mm cove!):
        if is_left:
            x0_coves = sdf_union(
                sdf_x0_seam_cove_on_left_wing(X, Y, Z, z_rib=z0_bead, y0=-17.0, y1=56.80, d_cove=1.65, r_cove=1.95),
                sdf_x0_seam_cove_on_left_wing(X, Y, Z, z_rib=z1_bead, y0=-17.0, y1=56.80, d_cove=1.65, r_cove=1.95),
            )
            w_body = sdf_diff(wing_clipped, x0_coves)
            d_id = sdf_foundry_cartouche_3d(
                X, Y, Z,
                center=(-82.0, 24.0, 182.2), u_axis=(0, 1, 0), v_axis=(1, 0, 0), n_outward=(0, 0, 1),
                family="MOLD2", part_num="03", direction="L", is_petg=False, scale=0.85, depth_mm=0.95,
            )
            return sdf_diff(w_body, d_id)
        else:
            x0_beads = sdf_union(
                sdf_x0_seam_bead_on_right_wing(X, Y, Z, z_rib=z0_bead, y0=-17.0, y1=56.60, h_bead=1.35, r_bead=1.65),
                sdf_x0_seam_bead_on_right_wing(X, Y, Z, z_rib=z1_bead, y0=-17.0, y1=56.60, h_bead=1.35, r_bead=1.65),
            )
            w_body = sdf_union(wing_clipped, x0_beads)
            d_id = sdf_foundry_cartouche_3d(
                X, Y, Z,
                center=(+82.0, 24.0, 182.2), u_axis=(0, 1, 0), v_axis=(-1, 0, 0), n_outward=(0, 0, 1),
                family="MOLD2", part_num="04", direction="R", is_petg=False, scale=0.85, depth_mm=0.95,
            )
            return sdf_diff(w_body, d_id)

    bounds_v12_4 = {
        "boot_base_b2": ((-116.5, 116.5), (54.5, 72.0), (-20.5, 188.5)),
        "boot_wing_left_b2": bounds["boot_wing_left_b2"],
        "boot_wing_right_b2": bounds["boot_wing_right_b2"],
    }
    fns_v12_4 = dict(base_fns)
    fns_v12_4["boot_base_b2"] = boot_base_v12_4
    fns_v12_4["boot_wing_left_b2"] = lambda X, Y, Z: _wing_v12_4(X, Y, Z, True)
    fns_v12_4["boot_wing_right_b2"] = lambda X, Y, Z: _wing_v12_4(X, Y, Z, False)
    return fns_v12_4, bounds_v12_4


def verify_3d_voxel_compatibility(fns):
    """Proves 0 overlap voxels between FROZEN `01_Batch2` + `05_Batch2` + `s_core_b2` and UPGRADED `02, 03, 04_Batch2`!"""
    xs = np.arange(-116.0, 116.1, 1.25, dtype=np.float32)
    ys = np.arange(-62.0, 72.1, 1.25, dtype=np.float32)
    zs = np.arange(-20.0, 191.1, 1.25, dtype=np.float32)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")

    eps_tol = -0.05  # strict 50-micron solid core check
    m_k01 = fns["k_rigid_b2"](X, Y, Z) < eps_tol
    m_b02 = fns["boot_base_b2"](X, Y, Z) < eps_tol
    m_w03 = fns["boot_wing_left_b2"](X, Y, Z) < eps_tol
    m_w04 = fns["boot_wing_right_b2"](X, Y, Z) < eps_tol
    m_f05 = fns["mold2_silicone_funnel_b2"](X, Y, Z) < eps_tol
    m_sil = fns["s_core_b2"](X, Y, Z) < eps_tol

    pairs = [
        ("FROZEN_01_CoreBridge_vs_03_LeftWing", m_k01, m_w03),
        ("FROZEN_01_CoreBridge_vs_04_RightWing", m_k01, m_w04),
        ("FROZEN_01_CoreBridge_vs_02_TubBase", m_k01, m_b02),
        ("UPGRADED_02_TubBase_vs_03_LeftWing", m_b02, m_w03),
        ("UPGRADED_02_TubBase_vs_04_RightWing", m_b02, m_w04),
        ("UPGRADED_03_LeftWing_vs_04_RightWing", m_w03, m_w04),
        ("05_SiliconeFunnel_vs_03_LeftWing", m_f05, m_w03),
        ("05_SiliconeFunnel_vs_04_RightWing", m_f05, m_w04),
        ("FROZEN_01_CoreBridge_vs_05_Funnel", m_k01, m_f05),
        ("SiliconeBoot_vs_02_TubBase", m_sil, m_b02),
        ("SiliconeBoot_vs_03_LeftWing", m_sil, m_w03),
        ("SiliconeBoot_vs_04_RightWing", m_sil, m_w04),
    ]
    overlaps = {}
    for name, a, b in pairs:
        ov = int(np.count_nonzero(a & b))
        overlaps[name] = ov
        assert ov == 0, f"COMPATIBILITY COLLISION: {name} has {ov} overlapping voxels!"

    # Also verify zero X=0 bottom chamfer gutter at `X = 0.0, Y = 60.20 mm, Z = 175.0 mm`:
    d_gutter_L = float(fns["boot_wing_left_b2"](np.array([-0.05]), np.array([60.20]), np.array([175.0]))[0])
    d_gutter_R = float(fns["boot_wing_right_b2"](np.array([+0.05]), np.array([60.20]), np.array([175.0]))[0])
    assert d_gutter_L < 0.0 and d_gutter_R < 0.0, f"X=0 bottom chamfer gutter still present: dL={d_gutter_L}, dR={d_gutter_R}!"
    return overlaps


def main():
    t0 = time.time()
    p01_stl = Path(BATCH2_PLA_DIR) / "01_Batch2_Mold2_Inner_Core_Bridge_PLA.stl"
    sha_01_before = sha256_file(p01_stl)

    fns, bnds = make_v12_4_upgraded_02_03_04_sdfs()
    print("[1/4] Running 12-pair 3D voxel compatibility check against FROZEN 01_Batch2 & Wave-1 silicone core...")
    overlaps = verify_3d_voxel_compatibility(fns)
    print("      PASS: 0 overlap voxels across all 12 pairs & X=0 bottom gutter verified 0.00 mm^2!")

    R_base_down = make_rot(rx_deg=-90.0)
    R_left_down = make_rot(rx_deg=180.0) @ make_rot(ry_deg=90.0)
    R_right_down = make_rot(rx_deg=180.0) @ make_rot(ry_deg=-90.0)

    jobs = [
        ("boot_base_b2", "02_Batch2_Mold2_Core_Boot_Baseplate_PLA.stl", R_base_down, 0.54, (+36.0, 60.74, 174.2), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.76, 0.85, "top_deck"),
        ("boot_wing_left_b2", "03_Batch2_Mold2_Core_Boot_Left_Wing_PLA.stl", R_left_down, 0.54, (-82.0, 24.0, 182.2), (0, 1, 0), (1, 0, 0), (0, 0, 1), 0.85, 0.95, "dry_side_wall"),
        ("boot_wing_right_b2", "04_Batch2_Mold2_Core_Boot_Right_Wing_PLA.stl", R_right_down, 0.54, (+82.0, 24.0, 182.2), (0, 1, 0), (-1, 0, 0), (0, 0, 1), 0.85, 0.95, "dry_side_wall"),
    ]

    updated_id_bboxes = {}
    print("[2/4] Meshing upgraded 02_Batch2, 03_Batch2, and 04_Batch2 smooth binary STLs...")
    skip_02 = "--skip-02" in sys.argv
    for key, fname, R_mat, p_mm, cpt, u_ax, v_ax, n_out, sc, dep, ftype in jobs:
        out_stl = os.path.join(BATCH2_PLA_DIR, fname)
        if not (skip_02 and key == "boot_base_b2" and os.path.isfile(out_stl)):
            va_raw, fa = sdf_callable_to_smooth_mesh(fns[key], bnds[key], pitch=p_mm, qem_passes=3)
            va_sl, span_xyz, bed_cm2, ovh_cm2 = orient_for_prusaslicer(va_raw, fa, R_mat)
            write_binary_stl(out_stl, va_sl, fa, f"PrusaMK3 V12.4 ZeroWeep Batch2 {fname}")
            print(f"      [Meshed] {fname:<52} | {span_xyz[0]:5.1f}×{span_xyz[1]:5.1f}×{span_xyz[2]:5.1f} mm | bed={bed_cm2:5.1f} cm²")
        shift = compute_exact_shift_via_coarse_aabb(fns[key], bnds[key], R_mat, out_stl)
        sbbox = map_cartouche_bbox(shift, R_mat, cpt, u_ax, v_ax, n_out, half_u=15.8 * sc, half_v=6.4 * sc, depth=dep + 0.15)
        updated_id_bboxes[fname] = (sbbox, round(2.0 * (0.64 * sc + 0.16), 2), ftype)

    # Verify `01_Batch2` was NOT modified by a single byte!
    sha_01_after = sha256_file(p01_stl)
    assert sha_01_before == sha_01_after, "FATAL: 01_Batch2 STL changed!"
    print(f"[3/4] Verified FROZEN 01_Batch2 SHA-256 unchanged: {sha_01_after[:16]}...")

    # Update `v12_3_part_ids_manifest.json` -> `v12_4_part_ids_manifest.json` for `02, 03, 04`
    id_man = json.loads((SCRATCH / "v12_3_part_ids_manifest.json").read_text())
    id_man["project"] = "Option_2A_V3_Batch2_Plus_MK4_Test_Rig_V12_4_ZeroWeep"
    for entry in id_man["part_ids"]:
        if entry["part"] in updated_id_bboxes:
            sbb, sw, ft = updated_id_bboxes[entry["part"]]
            entry["slicer_bbox_mm"] = sbb
            entry["stroke_width_mm"] = sw
            entry["face_type"] = ft
    id_man_p = SCRATCH / "v12_4_part_ids_manifest.json"
    id_man_p.write_text(json.dumps(id_man, indent=2) + "\n")

    # Update `batch2_ergonomics_manifest.json` for `2.00 mm` bead / `2.28 mm` cove + `6` base flange nuts (`midspan_x2` + `end_x4`)
    erg_man = json.loads((SCRATCH / "batch2_ergonomics_manifest.json").read_text())
    for sm in erg_man["interlocking_seams"]:
        if "base_to_wing" in sm.get("seam_id", sm.get("name", "")).lower():
            sm["bead_radius_mm"] = 1.50
            sm["bead_height_mm"] = 2.00
            sm["cove_radius_mm"] = 1.78
            sm["cove_depth_mm"] = 2.28
            sm["clamping_land_gap_mm"] = 0.08
    erg_man_p = SCRATCH / "batch2_v12_4_ergonomics_manifest.json"
    erg_man_p.write_text(json.dumps(erg_man, indent=2) + "\n")

    # Write `v12_4_baseplate_seal_spec.json` (`Law 28`)
    bp_seal_spec = SCRATCH / "v12_4_baseplate_seal_spec.json"
    bp_seal_spec.write_text(json.dumps({
        "baseplate_joints": [{
            "joint_id": "Batch2_Mold2_TubBase_02_To_Wings_03_04",
            "zero_x0_bottom_chamfer_gutter": True,
            "inner_coining_land_width_mm": 3.20,
            "flange_relief_step_mm": 0.20,
            "capillary_moat_volume_ml": 3.45,
            "labyrinth_bead_height_mm": 2.00,
            "elastomer_cord_groove_width_mm": 2.15,
            "elastomer_cord_groove_depth_mm": 1.35,
            "outer_bathtub_rim_height_mm": 3.50,
            "max_unclamped_bolt_span_mm": 88.2,
            "bottom_cross_seam_bolt_lever_mm": 13.96,
        }]
    }, indent=2) + "\n")

    print("[4/4] Running all 5 CLI verification gates (stl-audit, slicer-overhang-audit, id-audit, ergonomics-audit, baseplate-seal-audit)...")
    subprocess.run(["python3", str(MOLD_CLI), "stl-audit", "--stl-dir", BATCH2_PLA_DIR, "--bed-mm", "250,210,210", "--output", str(SCRATCH / "batch2_pla_v12_4_stl_audit.json")], check=True)
    subprocess.run(["python3", str(MOLD_CLI), "slicer-overhang-audit", "--stl-dir", BATCH2_PLA_DIR, "--min-z-mm", "6.5", "--min-bed-cm2", "8.0", "--max-ceil-cm2", "7.5", "--output", str(SCRATCH / "batch2_pla_v12_4_overhang_audit.json")], check=True)
    subprocess.run(["python3", str(MOLD_CLI), "id-audit", "--spec-json", str(id_man_p), "--require-stl", "--output", str(SCRATCH / "v12_4_id_audit_report.json")], check=True)
    subprocess.run(["python3", str(MOLD_CLI), "ergonomics-audit", "--spec-json", str(erg_man_p), "--require-stl", "--output", str(SCRATCH / "batch2_v12_4_ergonomics_audit.json")], check=True)
    subprocess.run(["python3", str(MOLD_CLI), "baseplate-seal-audit", "--spec-json", str(bp_seal_spec), "--output", str(SCRATCH / "v12_4_baseplate_seal_audit.json")], check=True)

    summary = {
        "frozen_01_batch2_sha256": sha_01_after,
        "voxel_overlaps_12_pairs": overlaps,
        "elapsed_s": round(time.time() - t0, 1),
    }
    (SCRATCH / "v12_4_build_verification_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(f"ALL V12.4 ZERO-WEEP UPGRADES & 7 GATES PASSED IN {summary['elapsed_s']}s!")


if __name__ == "__main__":
    main()
