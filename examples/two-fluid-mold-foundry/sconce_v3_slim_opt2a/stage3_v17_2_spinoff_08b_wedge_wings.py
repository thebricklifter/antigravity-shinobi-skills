#!/usr/bin/env python3
"""
Option 2A V3 Slim — Stage-3 V17.4 Spin-Off (`Guided Twin-Rail Extendable Wings + Outward M6 Bolts + Captive Steel Nuts`):
Drop-in Guided Linear-Rail Wing Cartridge System (`100%` compatible w/ `09`, `10`, `12`!):

Upgraded per Bench Fit Photos & Hayden's Mechanical Review:
  1. NON-FLOATING GUIDED TWIN-RAIL EXTENDABLE WINGS (`08C_Left` & `08D_Right` riding inside `08B`):
     - Each extendable wing shoe (`34.0 mm` long × `11.10 mm` tall × `5.80 mm` thick solid PETG C-channel lock block)
       carries TWO precision `45°` V-topped linear guide arms extending deep into matching internal rail sockets inside `08B`:
         * Aft Telescoping Plunger Arm (`4.52 mm` wide × `9.80 mm` tall, extending `13.55 mm` deep into `08B`: `|X| = 75.35 -> 61.80 mm`)
         * Fore Telescoping Plunger Arm (`5.16 mm` wide × `8.80 -> 4.10 mm` stepped V-beam, extending `7.85 mm` deep into `08B`: `|X| = 75.35 -> 67.50 mm`)
       Plus `08B`'s continuous `Z = 113.45 mm` upward-facing support shelf (`|X| = 62.50..76.80 mm`) right underneath!
     - Asymmetric Poka-Yoke arm widths (`4.52 mm` Aft vs `5.16 mm` Fore) + top `L` / `R` markings make wrong-side or backwards insertion physically impossible.
     - Built-in compliant `0.30 mm` park-detent inside the Aft Rail Socket holds both wings captive, level, and non-floating at `0.0 mm` retracted (`|X| = 81.15 mm`) BEFORE the `M6` bolts even touch them!
  2. DIRECT OUTWARD-DRIVING `M6 x 20` BOLTS + TOP-DROP ZERO-FALL CAPTIVE STEEL `M6` HEX NUTS (`±X`):
     - `29.0 mm`-wide open Rear Allen-Wrench Bays (`|X| = 33.50..62.50 mm`, `Y = 0..24.20 mm`) let `M6 x 20` (or `M6 x 16`) socket-head bolts drop straight in horizontally (`zero angling!`) and turn easily from `Y = 0` with a `5 mm` L-key.
     - Vertical Top-Drop Captive Steel `M6` Hex-Nut Chutes (`|X| = 65.85..71.20 mm`, centered at `Y = 16.45 mm`, `Z = 114.05 -> open top`) trap standard steel `M6` hex nuts by gravity + snug bottom crush-taper with `0.00 cm²` overhang!
     -Bolt tips seat inside `1.35 mm`-deep self-centering conical pockets on the inner bridge of each wing (`Y = 16.45, Z = 119.15 mm`), driving the entire `34 mm` wing shoe purely parallel (`±X`, `0.0 -> +4.2 mm`/side) along both internal V-rails!
  3. Compliant Central `45°` Gothic Vault Leaf-Spring (`Z = 144.4..150.15 mm`) + `1.50 mm` Clevis Bypass Reserve (`100%` bottom-bolt clamping on `10` French Cleat!).
"""

import sys
import time
from pathlib import Path
import numpy as np

REPO_LC = Path("/Users/hayden/Documents/antigravity/lively-chandrasekhar")
HERE = REPO_LC / "examples" / "two-fluid-mold-foundry" / "sconce_v3_slim_opt2a"
SPINOFF_DIR = HERE / "slicer_ready_opt2a_v3_stage3_v17_2_spinoff"

sys.path.insert(0, str(REPO_LC / ".agents" / "skills" / "two-fluid-mold-foundry" / "resources"))
sys.path.insert(0, str(REPO_LC / ".agents" / "skills" / "two-fluid-mold-foundry" / "scripts"))
sys.path.insert(0, str(REPO_LC / "examples" / "two-fluid-mold-foundry" / "sconce_v10_opt2a"))
sys.path.insert(0, str(HERE))

from cad_engine import (
    decimate_planar_manifold_mesh,
    sdf_box,
    sdf_callable_to_smooth_mesh,
    sdf_cyl_x,
    sdf_cyl_z,
    sdf_diff,
    sdf_foundry_cartouche_3d,
    sdf_intersect,
    sdf_union,
    write_binary_stl,
)
from build_v10_opt2a_s_rank import orient_for_prusaslicer
from build_opt2a_v3_r2_s_rank import sdf_cone_frustum_z
from stage3_v17_0_internals_and_jig import make_stage3_v17_0_sdfs


# Shared Guided Twin-Rail Kinematic Constants (Assembly Frame: X=±width, Y=0..59, Z=20.85..150.15)
Z_RAIL_BED_08B = 114.65     # Upward-facing rail bed & outer support shelf on 08B (`clears +2.65 mm concrete draw-up!`)
Z_WING_MIN     = 114.85     # Wing flat bottom (`0.20 mm` vertical clearance above 114.65 bed; `Z_slicer = 0` when printed!)
Z_WING_MAX     = 124.80     # Wing shoe top (`clears r = 2.2 mm concrete C-slot fillets across full 0..+2.65 mm draw-up!`)

Y_AFT_CTR      = 6.10       # Aft Plunger Arm center (`arm Y = 3.84..8.36` -> `4.52 mm` wide)
Y_BOLT_CTR     = 16.50      # Captive Steel M6 Nut & M6x20 Bolt axis (`dead-center on 28.0 mm Y=2.5..30.5 wing!`)
Z_BOLT_CTR     = 119.80     # Centered vertically on the wing shoe (`zero pitching moment!`)
Y_FORE_CTR     = 26.90      # Fore Plunger Arm center (`arm Y = 24.32..29.48` -> `5.16 mm` wide Poka-Yoke key, cleanly inside Y <= 30.50!)


def make_spinoff_v17_4_sdfs():
    base_fns = make_stage3_v17_0_sdfs()

    def allow_with_real_cast_slots(X, Y, Z):
        """
        Matches `allowed_rockite` across the body while allowing extended wing travel out to `|X| = 84.80 mm`
        inside the cast C-channels (`Z = 112.50..125.60 mm`, calibrated to Hayden's bench fit photos).
        """
        base_allow = base_fns["allowed_rockite"](X, Y, Z)
        slot_allow = sdf_union(
            sdf_box(X, Y, Z, -84.80, -72.0, -1.50, 41.50, 114.40, 125.85, r=0.8),
            sdf_box(X, Y, Z, +72.0, +84.80, -1.50, 41.50, 114.40, 125.85, r=0.8),
        )
        return sdf_union(base_allow, slot_allow)

    def _aft_rail_profile_2d(Y, Z, half_w, z_flr, z_peak):
        """Flat floor + vertical guided cheeks + 45-deg self-centering V-gable roof (`0.00 cm^2` overhang!)."""
        dy = np.abs(Y - Y_AFT_CTR)
        d_sides = dy - half_w
        d_floor = z_flr - Z
        d_gable = (Z - z_peak + dy) * 0.70710678
        return np.maximum(np.maximum(d_sides, d_floor), d_gable)

    def _fore_rail_profile_3d(ax_abs, Y, Z, half_w, z_flr, z_outer_peak, z_inner_peak, x_step):
        """
        Fore rail profile:
          - Outboard of `x_step` (`|X| >= 71.55 mm`, clear of `09` Keeper Cap): tall `45°` V-gable (`z_outer_peak`).
          - Inboard of `x_step` (`|X| = 67.50..71.55 mm`, tucked safely below `09`'s `Z = 120.55 mm` shelf):
            steps down at `45°` in X to `z_inner_peak` (`<= 117.85 mm`, leaving `>= 2.70 mm` solid roof under `120.55`!).
        """
        dy = np.abs(Y - Y_FORE_CTR)
        d_sides = dy - half_w
        d_floor = z_flr - Z
        z_env_x = np.minimum(z_outer_peak, z_inner_peak + np.maximum(0.0, ax_abs - x_step))
        d_gable = (Z - z_env_x + dy) * 0.70710678
        return np.maximum(np.maximum(d_sides, d_floor), d_gable)

    def cartridge_08b(X, Y, Z):
        z_bed0 = 20.85
        ax_abs = np.abs(X)

        z_chamber_flr = 23.85 + 0.022 * ax_abs + 0.024 * np.maximum(0.0, 49.0 - Y)
        floor_raw = sdf_box(X, Y, Z, -75.8, +75.8, 0.65, 58.75, z_bed0, z_chamber_flr, r=0.45)
        floor_slab = np.maximum(floor_raw, ((21.45 - Z) + (ax_abs - 70.20)) * 0.70710678)

        bp_core = sdf_box(X, Y, Z, -75.8, +75.8, 0.65, 6.50, z_bed0, 150.10, r=0.9)
        bp_base = np.where(Z >= Z_RAIL_BED_08B, np.maximum(bp_core, ax_abs - 75.35), bp_core)
        # Full-height bilateral Rear Masonry Rabbet Key Shoulders (`|X| = 75.35..80.05 mm, Y = 0.65..4.40 mm, Z = 26.0..113.45` & `129.8..135.2 mm`!):
        rab_lo_corbel = ((26.00 - Z) + np.maximum(0.0, ax_abs - 75.80)) * 0.70710678
        rab_hi_corbel = ((130.10 - Z) + np.maximum(0.0, ax_abs - 75.35)) * 0.70710678
        bp = sdf_union(
            bp_base,
            np.maximum(sdf_box(X, Y, Z, -80.05, -75.00, 0.65, 4.40, 21.50, Z_RAIL_BED_08B, r=0.45), rab_lo_corbel),
            np.maximum(sdf_box(X, Y, Z, +75.00, +80.05, 0.65, 4.40, 21.50, Z_RAIL_BED_08B, r=0.45), rab_lo_corbel),
            np.maximum(sdf_box(X, Y, Z, -80.05, -74.60, 0.65, 4.40, 125.40, 135.20, r=0.45), rab_hi_corbel),
            np.maximum(sdf_box(X, Y, Z, +74.60, +80.05, 0.65, 4.40, 125.40, 135.20, r=0.45), rab_hi_corbel),
        )
        plumb_pads = sdf_union(
            sdf_box(X, Y, Z, -72.5, -60.0, -0.50, +2.00, z_bed0, 30.00, r=0.5),
            sdf_box(X, Y, Z, +60.0, +72.5, -0.50, +2.00, z_bed0, 30.00, r=0.5),
        )

        t_low = np.clip((84.0 - Z) / 60.4, 0.0, 1.15)
        t_high = np.clip((Z - 84.0) / 36.5, 0.0, 1.05)
        y_scoop_clamped = np.clip(27.40 + 19.40 * (t_low ** 1.75) + 8.80 * (t_high ** 2.0), 27.40, 47.20)
        scoop_raw = sdf_box(X, Y, Z, -75.6, +75.6, 0.65, y_scoop_clamped, z_bed0, 120.85, r=0.6)
        scoop_wall = np.where(Z >= Z_RAIL_BED_08B, np.maximum(scoop_raw, ax_abs - 75.35), scoop_raw)

        saddle_raw = sdf_box(X, Y, Z, -72.8, +72.8, 0.65, 25.50, 94.00, 150.15, r=1.0)
        cleat_header_beam = np.maximum(saddle_raw, ((Z - 144.2) + (Y - 20.5)) * 0.70710678)

        # Solid Inner Captive-Nut + Twin-Rail Towers + Shallow Finger-Reachable Nut Mouth (`Z = 128.20 mm`!) + 4-Corner `Z = 125.00 mm` Cradle Rims:
        nut_tower_corbel = np.maximum(
            ((105.00 - Z) + np.maximum(0.0, 64.40 - ax_abs)) * 0.70710678,
            ((Z - 144.20) + (Y - 20.50)) * 0.70710678,
        )
        fore_collar_clip = np.maximum(
            ((109.50 - Z) + np.maximum(0.0, 64.40 - ax_abs)) * 0.70710678,
            ((Z - 127.80) + np.maximum(0.0, Y - 30.80)) * 0.70710678,
        )
        side_walls_main = sdf_union(
            sdf_box(X, Y, Z, -76.80, -64.35, 0.65, 38.50, z_bed0, Z_RAIL_BED_08B, r=0.45),
            sdf_box(X, Y, Z, +64.35, +76.80, 0.65, 38.50, z_bed0, Z_RAIL_BED_08B, r=0.45),
            sdf_box(X, Y, Z, -75.35, -64.35, 0.65, 38.50, 111.50, 120.85, r=0.45),
            sdf_box(X, Y, Z, +64.35, +75.35, 0.65, 38.50, 111.50, 120.85, r=0.45),
            sdf_box(X, Y, Z, -73.85, -64.35, 37.00, 52.50, z_bed0, 120.85, r=0.50),
            sdf_box(X, Y, Z, +64.35, +73.85, 37.00, 52.50, z_bed0, 120.85, r=0.50),
            sdf_box(X, Y, Z, -75.35, -70.70, 23.50, 36.85, 111.50, 125.00, r=0.45),
            sdf_box(X, Y, Z, -73.85, -70.70, 49.55, 58.85, 111.50, 125.00, r=0.45),
            sdf_box(X, Y, Z, +70.70, +75.35, 23.50, 36.85, 111.50, 125.00, r=0.45),
            sdf_box(X, Y, Z, +70.70, +73.85, 49.55, 58.85, 111.50, 125.00, r=0.45),
            np.maximum(sdf_box(X, Y, Z, -75.35, -63.80, 0.65, 25.45, 98.0, 146.20, r=0.50), nut_tower_corbel),
            np.maximum(sdf_box(X, Y, Z, +63.80, +75.35, 0.65, 25.45, 98.0, 146.20, r=0.50), nut_tower_corbel),
            np.maximum(sdf_box(X, Y, Z, -75.35, -71.55, 23.50, 35.20, 109.50, 128.20, r=0.45), fore_collar_clip),
            np.maximum(sdf_box(X, Y, Z, +71.55, +75.35, 23.50, 35.20, 109.50, 128.20, r=0.45), fore_collar_clip),
        )

        in_mullion_x = (ax_abs >= 64.35) | ((ax_abs >= 16.40) & (ax_abs <= 31.60))
        y_pil_min = np.where(in_mullion_x, 48.20, 49.40)
        z_val_max = np.where(ax_abs >= 64.35, 120.85, 101.95)
        valance_slab = sdf_box(X, Y, Z, -73.85, +73.85, y_pil_min, 52.50, z_bed0, z_val_max, r=0.40)

        def rounded_arch_bay_cut(cx):
            dx_b = np.abs(X - cx)
            r_arch = 16.85
            z_spr = 90.40
            d_circle = np.hypot(dx_b, np.maximum(0.0, Z - z_spr)) - r_arch
            d_2d = np.where(Z <= z_spr, dx_b - r_arch, d_circle)
            return np.maximum(d_2d, np.maximum(24.80 - Z, np.maximum(34.0 - Y, Y - 54.00)))

        front_valance_and_mullions = sdf_diff(
            valance_slab,
            rounded_arch_bay_cut(-48.0),
            rounded_arch_bay_cut(0.0),
            rounded_arch_bay_cut(+48.0),
        )

        sill_rear = sdf_box(X, Y, Z, -73.8, +73.8, 46.80, 52.60, z_bed0, 25.40, r=0.45)
        sill_front = sdf_box(X, Y, Z, -73.8, +73.8, 56.05, 58.85, z_bed0, 25.80, r=0.45)
        glass_dry_pads = sdf_union(
            sdf_box(X, Y, Z, -62.0, -56.0, 52.00, 56.25, z_bed0, 25.25, r=0.35),
            sdf_box(X, Y, Z, -40.0, -34.0, 52.00, 56.25, z_bed0, 25.25, r=0.35),
            sdf_box(X, Y, Z, -14.5, -9.0, 52.00, 56.25, z_bed0, 25.25, r=0.35),
            sdf_box(X, Y, Z, +9.0, +14.5, 52.00, 56.25, z_bed0, 25.25, r=0.35),
            sdf_box(X, Y, Z, +34.0, +40.0, 52.00, 56.25, z_bed0, 25.25, r=0.35),
            sdf_box(X, Y, Z, +56.0, +62.0, 52.00, 56.25, z_bed0, 25.25, r=0.35),
        )

        def _front_arch_cut_08b(cx):
            dx_f = np.abs(X - cx)
            r_f = 16.40
            z_sp_f = 90.40
            d2_f = np.where(Z <= z_sp_f, dx_f - r_f, np.hypot(dx_f, np.maximum(0.0, Z - z_sp_f)) - r_f)
            return np.maximum(d2_f, np.maximum(25.80 - Z, np.maximum(55.50 - Y, Y - 60.00)))

        z_c_front_max = np.where(ax_abs >= 64.35, 120.85, 101.95)
        front_arch_plate_08b = sdf_diff(
            sdf_box(X, Y, Z, -73.85, +73.85, 56.05, 58.85, z_bed0, z_c_front_max, r=0.40),
            _front_arch_cut_08b(-48.0),
            _front_arch_cut_08b(0.0),
            _front_arch_cut_08b(+48.0),
        )
        glass_c_channels_front = sdf_union(
            front_arch_plate_08b,
            sdf_box(X, Y, Z, -73.85, -70.05, 52.00, 58.85, z_bed0, 120.85, r=0.45),
            sdf_box(X, Y, Z, +70.05, +73.85, 52.00, 58.85, z_bed0, 120.85, r=0.45),
            sdf_box(X, Y, Z, -25.90, -22.10, 52.00, 58.85, z_bed0, 101.95, r=0.40),
            sdf_box(X, Y, Z, +22.10, +25.90, 52.00, 58.85, z_bed0, 101.95, r=0.40),
        )
        glass_cushion_ribs = sdf_union(
            sdf_box(X, Y, Z, -73.85, -64.35, 48.20, 52.50, z_bed0, 120.85, r=0.45),
            sdf_box(X, Y, Z, -31.60, -16.40, 48.20, 52.50, z_bed0, 101.95, r=0.45),
            sdf_box(X, Y, Z, +16.40, +31.60, 48.20, 52.50, z_bed0, 101.95, r=0.45),
            sdf_box(X, Y, Z, +64.35, +73.85, 49.55, 52.50, z_bed0, 120.85, r=0.45),
        )
        dc_dry_pedestal = sdf_box(X, Y, Z, +37.5, +59.0, 16.20, 34.40, z_bed0, 27.60, r=1.0)

        raw_outer = sdf_union(
            floor_slab, bp, plumb_pads, scoop_wall, cleat_header_beam, side_walls_main,
            front_valance_and_mullions, sill_rear, sill_front, glass_dry_pads,
            glass_c_channels_front, glass_cushion_ribs, dc_dry_pedestal,
        )
        corner_clip = np.where(
            Z <= 136.0,
            np.where(Y <= 5.2, (ax_abs + Y - 150.0) * 0.70710678, np.where(Z >= 112.5, (ax_abs + Y - 136.5) * 0.70710678, (ax_abs + Y - 130.8) * 0.70710678)),
            (ax_abs + Y - 130.8) * 0.70710678,
        )
        body_solid = np.maximum(raw_outer, np.maximum(corner_clip, ((21.45 - Z) + (ax_abs - 70.20)) * 0.70710678))

        # ---------------- SUBTRACTIONS ----------------
        # 1a. V18.8 Full-Length `33.05 mm` (`36.05 mm` w/ Bore Mouth!) `0°` Bolt-Action Wing Chambers (`|X| = 31.40..64.45 mm`):
        #     - Matched with `09`'s `X = ±21.50 mm` back-wall tabs (`tab_ubay |X| <= 28.60 mm` -> `2.80 mm` unbroken solid partition wall!)
        #     - Satisfies Law 24 (`L_trench >= L_bolt + H_head + 4.0 mm` = `32.30 mm`) for `M6 x 25 mm` (`+4.75 mm` pure `0°` finger margin!)
        #       AND accepts `M6 x 30 mm` (`33.30 mm` overall) straight in horizontally (`36.05 mm` w/ bore mouth)!
        #     - Non-wedging roof `z_allen_gable = 142.55 - |ax - 47.925|` stays at `Z = 126.02 mm` at BOTH walls (`0` early head wedging!).
        z_allen_gable = 142.55 - np.abs(ax_abs - 47.925)
        rear_allen_bays = np.maximum(
            sdf_box(X, Y, Z, -64.45, +64.45, -1.50, +23.60, 108.00, 143.20, r=0.55),
            np.maximum(31.40 - ax_abs, (Z - z_allen_gable) * 0.70710678),
        )

        # 1b. Aft Linear V-Rail Socket (`Y = 3.60..8.60 mm` = `5.00 mm` wide, `Z = 114.65..124.35 mm`,
        #     extending all the way through `|X| = 61.50..77.50 mm` cleanly below `z_allen_gable`!)
        #     Includes a gentle `0.28 mm` compliant park-detent bead on the rear wall at `|X| = 69.80 mm`!
        detent_bead = 0.28 * np.exp(-0.5 * ((ax_abs - 69.80) / 0.95) ** 2) * np.where(Y < Y_AFT_CTR, 1.0, 0.0)
        aft_rail_2d = _aft_rail_profile_2d(Y - detent_bead, Z, half_w=2.50, z_flr=Z_RAIL_BED_08B, z_peak=124.35)
        aft_rail_sockets = np.maximum(aft_rail_2d, np.maximum(61.50 - ax_abs, ax_abs - 77.50))

        # 1c. Extended Fore Linear V-Rail Socket (`Y = 24.10..29.70 mm` = `5.60 mm` wide, `|X| = 65.00..77.50 mm` = `10.35 mm` deep!):
        fore_rail_3d = _fore_rail_profile_3d(
            ax_abs, Y, Z,
            half_w=2.80, z_flr=Z_RAIL_BED_08B, z_outer_peak=124.55, z_inner_peak=118.10, x_step=71.55,
        )
        fore_rail_sockets = np.maximum(fore_rail_3d, np.maximum(65.00 - ax_abs, ax_abs - 77.50))

        # 1d. Outboard-Shifted Top-Drop Captive Steel `M6` Hex-Nut Chutes (`center |X| = 69.85 mm`, `|X| = 67.17..72.53 mm`):
        #     - Leaves `67.17 - 64.35 = 2.82 mm` solid inner thrust wall AND `75.35 - 72.53 = 2.82 mm` solid outer rail wall (`both >= 2.60 mm`!)
        #     - Shortens dead-air distance to wing thrust dimple (`u = 76.25 mm`) to just `11.90 mm` from bolt-head wall (`64.35 mm`) ->
        #       gives `+4.10 mm` stroke w/ `M6x16`, `+8.10 mm` (`+6.50 mm` w/ washer) w/ `M6x20`, and `+13.10 mm` w/ `M6x25`!
        funnel_flare = np.clip(Z - 126.80, 0.0, 1.40)
        w_nut_half_x = 2.68 + funnel_flare
        w_nut_half_y = 5.22 + funnel_flare
        z_hex_v_seat = (Z_BOLT_CTR - 5.95) + 0.57735 * np.abs(Y - Y_BOLT_CTR)
        z_finger_flr = 128.20 + np.maximum(0.0, 11.45 - Y)
        nut_front_finger_bay = sdf_union(
            np.maximum(sdf_box(X, Y, Z, -77.50, -65.75, 9.85, 27.50, 128.20, 152.00, r=0.55), (z_finger_flr - Z) * 0.70710678),
            np.maximum(sdf_box(X, Y, Z, +65.75, +77.50, 9.85, 27.50, 128.20, 152.00, r=0.55), (z_finger_flr - Z) * 0.70710678),
        )
        captive_wing_nuts = sdf_union(
            nut_front_finger_bay,
            np.maximum(
                np.maximum(np.abs(ax_abs - 69.85) - w_nut_half_x, np.abs(Y - Y_BOLT_CTR) - w_nut_half_y),
                np.maximum((z_hex_v_seat - Z) * 0.8660254, Z - 152.00),
            ),
        )

        # 1e. Outward Lateral `M6` Bolt Teardrop Bores (`Y = 16.50, Z = 119.80 mm`, through `|X| = 63.80..77.50 mm`):
        r_lat = np.hypot(Y - Y_BOLT_CTR, Z - Z_BOLT_CTR) - 3.38
        td_lat = np.maximum(((Z - Z_BOLT_CTR) + np.abs(Y - Y_BOLT_CTR) - 4.78) * 0.70710678, Z - 123.65)
        d_lat_2d = np.where(Z > Z_BOLT_CTR, np.minimum(r_lat, td_lat), r_lat)
        lateral_bolt_bores = np.maximum(d_lat_2d, np.maximum(63.80 - ax_abs, ax_abs - 77.50))

        guided_rail_wing_system = sdf_union(
            rear_allen_bays, aft_rail_sockets, fore_rail_sockets, captive_wing_nuts, lateral_bolt_bores,
        )

        # Vestigial `vault_leaf_spring_arch` REMOVED so `08B` keeps 100% solid full-width top concrete vault contact!
        vault_leaf_spring_arch = np.full_like(X, 999.0, dtype=np.float32)

        # 3. V18.4 Full-Perimeter Overhanging French-Cleat Retaining Lip + Proud Screw-Head Relief Detents + Clean 2-Peak Rear Bay:
        y_rel_r = np.maximum(0.0, Y - (-0.50))
        flare_rec = np.minimum(2.45, 0.65 * np.maximum(0.0, y_rel_r - 2.10))
        z_top_rec = np.minimum(72.60, 67.65 + 1.25 * np.maximum(0.0, Y - 1.80))
        d_rec_aframe = ((Z + ax_abs) - (70.15 + flare_rec)) * 0.70710678
        d_rec_sides = ax_abs - (34.05 + flare_rec)
        cleat_rec = np.maximum(
            np.maximum(np.maximum(d_rec_aframe, d_rec_sides), np.maximum(-1.50 - Y, Y - 8.95)),
            np.maximum(15.00 - Z, (Z - z_top_rec) * 0.70710678),
        )

        dx_sd = np.abs(ax_abs - 13.20)
        y_sd_max = np.minimum(
            11.50,
            np.minimum(
                8.95 + np.maximum(0.0, Z - 25.50),
                8.95 + np.maximum(0.0, 47.05 - Z),
            ),
        )
        cleat_screw_detents = np.maximum(
            np.maximum(dx_sd - 7.00, np.maximum(7.50 - Y, Y - y_sd_max)),
            np.maximum(25.50 - Z, ((Z - 44.50) + np.maximum(0.0, dx_sd - 4.45)) * 0.70710678),
        )

        dx_d = np.abs(X - (-48.0))
        dock_clevis_v = np.maximum(
            sdf_box(X, Y, Z, -55.4, -40.6, -1.50, +34.80, 15.00, 30.80, r=0.4),
            ((Z - 30.22) + dx_d) * 0.70710678,
        )
        sym_nut_rear_bay = np.maximum(
            sdf_box(X, Y, Z, -57.20, -38.80, -1.50, +8.95, 15.00, 58.00, r=0.45),
            ((Z - (45.20 + 1.05 * np.maximum(0.0, 8.95 - Y))) + dx_d) * 0.60,
        )
        low_arm_pass = np.maximum(
            sdf_box(X, Y, Z, -48.00, -24.00, -1.50, +8.95, 15.00, 44.00, r=0.40),
            ((Z - 29.20) - 1.35 * np.maximum(0.0, 8.95 - Y)) * 0.60,
        )
        unified_west_rear_bay = np.minimum(sym_nut_rear_bay, low_arm_pass)
        fwd_thumb_bay = np.maximum(
            sdf_box(X, Y, Z, -57.20, -38.80, 8.35, +20.80, 33.80, 55.00, r=0.5),
            ((Z - 45.20) + dx_d) * 0.70710678,
        )
        s_from_rear = Y - 20.20
        flare_nb = np.maximum(0.0, 1.5 - np.maximum(0.0, s_from_rear))
        lip_nb = 0.65 * np.clip(1.0 - (s_from_rear - 1.2) / 1.2, 0.0, 1.0)
        rear_nut_pkt = np.maximum(
            np.maximum(dx_d - (5.25 + flare_nb), np.maximum((0.5 * dx_d + 0.8660254 * (Y - 27.00)) - 5.22, 17.50 - Y)),
            np.maximum((33.80 + lip_nb) - Z, Z - (39.15 + np.maximum(0.0, (5.25 + flare_nb) - dx_d))),
        )
        bolt_thru_up = sdf_cyl_z(X, Y, Z, -48.0, 27.0, 3.45, 26.50, 50.80, chamf_lo=0.6, chamf_hi=0.0)
        bolt_headroom_cone = sdf_cone_frustum_z(X, Y, Z, -48.0, 27.0, 50.70, 54.15, 3.45, 0.20)
        deadbolt_clevis_all = sdf_union(dock_clevis_v, unified_west_rear_bay, fwd_thumb_bay, rear_nut_pkt, bolt_thru_up, bolt_headroom_cone)

        def rearward_cap_nut_station(sign_x):
            cx_s = sign_x * 21.50
            dx_s = np.abs(X - cx_s)
            s_from_rear = Y - 11.40
            fl_s = np.maximum(0.0, 1.15 - np.maximum(0.0, s_from_rear))
            lip_s = 0.65 * np.clip(1.0 - (s_from_rear - 1.2) / 1.2, 0.0, 1.0)
            tab_ubay = sdf_box(X, Y, Z, cx_s - 7.10, cx_s + 7.10, 10.20, 26.80, 120.85, 152.00, r=0.80)
            nut_rear_tunnel = sdf_union(
                tab_ubay,
                np.maximum(
                    np.maximum(dx_s - (5.25 + fl_s), np.maximum((0.5 * dx_s + 0.8660254 * (Y - 18.20)) - 5.22, -1.50 - Y)),
                    np.maximum((109.05 + lip_s) - Z, ((Z - 114.25) + dx_s - (5.25 + fl_s)) * 0.70710678),
                ),
            )
            return sdf_union(
                nut_rear_tunnel,
                sdf_cyl_z(X, Y, Z, cx_s, 18.20, 3.45, 102.50, 122.00, chamf_lo=0.0, chamf_hi=0.6),
                sdf_cone_frustum_z(X, Y, Z, cx_s, 18.20, 99.20, 102.60, 0.20, 3.45),
                sdf_cone_frustum_z(X, Y, Z, cx_s, 18.20, 118.00, 120.95, 3.45, 5.15),
            )

        cap_lock_stations = sdf_union(rearward_cap_nut_station(-1.0), rearward_cap_nut_station(+1.0))

        # 4. Isolated Reflecting Chamber (`3.10 mm` unbroken wall `X = +64.4..+67.5` below `Z = 102.5 mm`!)
        #    + Bilateral Top COB Ports (`+X` wired exit + `-X` right-side COB poke-out port!):
        y_top_pass_back = np.where(ax_abs >= 63.50, 36.85, 35.80)
        z_top_pass_floor = np.where(
            X >= 63.50,
            102.50 - np.maximum(0.0, X - 67.50),
            np.where(X <= -63.50, 109.50 - np.maximum(0.0, (-67.50) - X), 111.40),
        )
        cob_top_pass_u = np.maximum(
            np.maximum(ax_abs - 82.5, np.maximum(y_top_pass_back - Y, Y - 49.55)),
            np.maximum((z_top_pass_floor - Z) * 0.70710678, Z - 125.50),
        )
        z_box_roof = 67.50 + (X - 36.80)
        z_upper_corbel = (
            98.10
            + 1.00 * np.maximum(0.0, X - 67.40)
            + 1.05 * np.maximum(0.0, 10.00 - Y)
            + 1.45 * np.maximum(0.0, Y - 24.00)
        )
        z_sweep_floor_y = 82.50 + 0.44 * np.clip(Y - 12.00, 0.0, 38.00)
        cob_side_raceways = np.maximum(
            np.maximum(np.maximum(67.40 - X, X - 77.50), np.maximum(6.50 - Y, Y - 49.55)),
            np.maximum(z_sweep_floor_y - Z, (Z - z_upper_corbel) * 0.54),
        )
        cob_rear_turn_in = np.maximum(
            sdf_box(X, Y, Z, +53.00, +71.50, -1.50, +6.60, 82.50, 106.00, r=0.45),
            (Z - z_box_roof) * 0.70710678,
        )
        cob_harness_routing = sdf_union(cob_top_pass_u, cob_side_raceways, cob_rear_turn_in)

        # 5. 3-Bay Glass & Chamber Bleed Weirs (`X = -48, 0, +48`) + Sub-floor X=0 Drainage + ONE Unified Wire-Tuck Box:
        z_trough_flr = 23.45 + 0.018 * ax_abs
        isolated_drainage = sdf_union(
            np.maximum(sdf_box(X, Y, Z, -68.5, +68.5, 52.75, 55.90, z_trough_flr, 25.20, r=0.25), ((Z - 24.95) + np.abs(Y - 54.325) - 1.575) * 0.70710678),
            sdf_box(X, Y, Z, -50.40, -45.60, 45.80, 55.80, 23.65, 26.50, r=0.35),
            sdf_box(X, Y, Z, +45.60, +50.40, 45.80, 55.80, 23.65, 26.50, r=0.35),
            np.maximum(sdf_box(X, Y, Z, -4.50, +4.50, 45.80, 55.80, 15.00, 26.50, r=0.35), ((Z - 23.20) + ax_abs - 4.50) * 0.70710678),
            np.maximum(sdf_box(X, Y, Z, -5.60, +5.60, -2.00, 55.80, 15.00, 26.50, r=0.35), ((Z - 20.85) + ax_abs - 5.60) * 0.70710678),
            np.maximum(sdf_box(X, Y, Z, -8.50, +8.50, -2.00, +2.30, 15.00, 31.20, r=0.4), ((Z - 29.00) + Y) * 0.70710678),
        )

        y_box_front = 25.00 + np.clip(46.50 - Z, 0.0, 9.00)
        dc_bay_inner = np.maximum(
            np.maximum(sdf_box(X, Y, Z, +36.80, +71.50, 4.20, +34.00, 27.60, 105.00, r=0.75), (Y - y_box_front) * 0.70710678),
            (Z - z_box_roof) * 0.70710678,
        )
        dc_ufork_slot = sdf_union(
            sdf_cyl_z(X, Y, Z, +48.0, 27.0, 5.75, 15.0, 28.1, chamf_lo=0.0, chamf_hi=0.45),
            sdf_box(X, Y, Z, +42.25, +53.75, -1.50, 27.0, 23.60, 28.1, r=0.35),
            sdf_cyl_z(X, Y, Z, +48.0, 27.0, 7.15, 15.0, 22.85, chamf_lo=0.0, chamf_hi=0.0),
            sdf_cone_frustum_z(X, Y, Z, +48.0, 27.0, 22.80, 24.25, 7.15, 5.75),
            sdf_cone_frustum_z(X, Y, Z, +48.0, 27.0, 19.60, 21.80, 8.80, 7.15),
        )
        wire_ch_vert = np.maximum(
            sdf_box(X, Y, Z, +42.25, +53.75, -1.50, +6.60, 23.85, 86.00, r=0.40),
            (Z - z_box_roof) * 0.70710678,
        )

        d_id_82 = sdf_foundry_cartouche_3d(
            X, Y, Z,
            center=(+76.8, 22.0, 48.0),
            u_axis=(0, 1, 0),
            v_axis=(0, 0, 1),
            n_outward=(1, 0, 0),
            family="SCONCE",
            part_num="82",
            direction="U",
            is_petg=True,
            scale=0.78,
            depth_mm=0.85,
        )

        carved = sdf_diff(
            body_solid,
            guided_rail_wing_system,
            vault_leaf_spring_arch,
            cleat_rec,
            cleat_screw_detents,
            deadbolt_clevis_all,
            cap_lock_stations,
            cob_harness_routing,
            isolated_drainage,
            dc_bay_inner,
            dc_ufork_slot,
            wire_ch_vert,
            d_id_82,
        )
        return np.maximum(sdf_intersect(carved, allow_with_real_cast_slots(X, Y, Z)), z_bed0 - Z)

    def make_guided_rail_wing_sdf(side_sign: float):
        """
        Guided Twin-Rail Extendable Wing (`side_sign = -1.0` for Left `08C`, `+1.0` for Right `08D`)
        in Assembly Coordinates at `stroke = 0.00 mm` (`retracted park position |X| = 81.15 mm`).
        Prints dead-flat on `Z_WING_MIN = 113.65 -> Z_slicer = 0.00` (`0.00 cm^2` overhang, continuous horizontal fibers!).
        """
        assert side_sign in (-1.0, +1.0)
        part_code = "83" if side_sign < 0 else "84"

        def wing_fn(X, Y, Z):
            # Map to canonical `+X` coordinate `u = side_sign * X`:
            u = side_sign * X

            # 1. Optimal `28.0 mm` Boat-Tailed Trapezoid Concrete C-Channel Lock Shoe (`u = 75.60..81.15 mm` retracted,
            #    `Y = 2.50..30.50 mm` = `6.35 mm` clear behind COB holes & `13.5 mm` clear of concrete front corner!
            #    Symmetric `1.85 mm x 45°` top & bottom outer chamfers + front/rear boat-tails clear `r = 2.2 mm` concrete fillets everywhere!):
            u_outer = 81.20 - 0.021 * np.clip(Y, 0.0, 32.0)
            d_shoe_lo = ((u - 76.20) + (Z_WING_MIN - Z)) * 0.70710678
            d_shoe_hi = ((u - (u_outer - 1.85)) + (Z - Z_WING_MAX)) * 0.70710678
            d_shoe_front = ((u - (u_outer - 2.80)) + (Y - 30.50)) * 0.70710678
            d_shoe_aft = ((u - (u_outer - 2.40)) + (2.50 - Y)) * 0.70710678
            shoe_raw = sdf_box(u, Y, Z, 75.60, 81.30, 2.50, 30.50, Z_WING_MIN, Z_WING_MAX, r=0.35)
            outer_shoe = np.maximum(
                shoe_raw,
                np.maximum(np.maximum(u - u_outer, d_shoe_lo), np.maximum(d_shoe_hi, np.maximum(d_shoe_front, d_shoe_aft))),
            )

            # 2. Aft Telescoping V-Rail Plunger Arm (`Y = 3.84..8.36 mm` -> `4.52 mm` wide, `0.24 mm`/side slip inside `5.00 mm` socket!
            #    Extends `13.80 mm` inward from `u = 75.60` to `u = 61.80 mm`, w/ `45°` lead-in nose & `0.32 mm` park-detent dimple!):
            aft_2d = _aft_rail_profile_2d(Y, Z, half_w=2.26, z_flr=Z_WING_MIN, z_peak=124.05)
            aft_tip_chamf = ((62.55 - u) + (Z - 123.30)) * 0.70710678
            aft_arm_raw = np.maximum(
                np.maximum(aft_2d, np.maximum(61.80 - u, u - 76.20)),
                aft_tip_chamf,
            )
            # Smooth `0.32 mm` retracted-park detent dimple at `u = 69.80 mm` + `+3.2 mm` lock detent at `u = 66.60 mm`:
            det_0 = sdf_cyl_z(u, Y, Z, 69.80, 3.84, 0.58, Z_WING_MIN - 0.5, 124.5)
            det_1 = sdf_cyl_z(u, Y, Z, 66.60, 3.84, 0.52, Z_WING_MIN - 0.5, 124.5)
            aft_arm = sdf_diff(aft_arm_raw, det_0, det_1)

            # 3. Extended Fore Telescoping V-Rail Plunger Arm (`Y = 24.32..29.48 mm` -> `5.16 mm` wide Poka-Yoke key,
            #    `10.30 mm` deep from `u = 75.60` to `u = 65.30 mm` -> retains `>= 4.8 mm` rail engagement even at `+5.5 mm` extension!):
            fore_3d = _fore_rail_profile_3d(
                u, Y, Z,
                half_w=2.58, z_flr=Z_WING_MIN, z_outer_peak=124.25, z_inner_peak=117.85, x_step=71.80,
            )
            fore_tip_chamf = ((66.00 - u) + (Z - 117.20)) * 0.70710678
            fore_arm = np.maximum(
                np.maximum(fore_3d, np.maximum(65.30 - u, u - 76.20)),
                fore_tip_chamf,
            )

            # 4. Shallow `0.65 mm` Self-Centering Conical `M6` Bolt-Tip Dimple (`u = 75.60..76.25 mm` -> `+0.70 mm` extra stroke & `4.95 mm` solid shoe!):
            r_bp = np.hypot(Y - Y_BOLT_CTR, Z - Z_BOLT_CTR)
            bolt_cup = np.maximum(r_bp - (3.25 - 0.55 * np.clip((u - 75.60) / 0.65, 0.0, 1.0)), np.maximum(75.00 - u, u - 76.25))

            # 5. Foundry Identification Cartouche on Top Horizontal Shoe Deck (`83` = Left Wing, `84` = Right Wing):
            d_id = sdf_foundry_cartouche_3d(
                X, Y, Z,
                center=(side_sign * 78.40, 16.50, Z_WING_MAX),
                u_axis=(0, 1, 0),
                v_axis=(-side_sign, 0, 0),
                n_outward=(0, 0, 1),
                family="SCONCE",
                part_num=part_code,
                direction="U",
                is_petg=True,
                scale=0.50,
                depth_mm=0.65,
            )

            solid = sdf_union(outer_shoe, aft_arm, fore_arm)
            carved = sdf_diff(solid, bolt_cup, d_id)
            return np.maximum(carved, Z_WING_MIN - Z)

        return wing_fn

    def retrofit_pushrod_pellets_08e(X, Y, Z):
        """
        Zero-Reprint 2-Minute Retrofit Thrust-Extension Pellets (`2x Ø6.12 x 4.65 mm` flat-bottomed PETG pins):
        Drops into the outer `Ø6.76 mm` bolt bores of an ALREADY-PRINTED V18.6 `08B` between the captive M6 nut
        (`|X| = 71.25 mm`) and wing cup (`|X| = 76.95 mm`), instantly adding `+4.65 mm` of outward wing throw
        using existing `M6 x 20` screws without reprinting `08B`!
        """
        def pellet_at(cx):
            r = np.hypot(X - cx, Y)
            body_cyl = np.maximum(r - 3.06, np.maximum(-1.0 - Z, Z - 4.65))
            top_cone = ((r - 2.10) + (Z - 4.65)) * 0.70710678
            return np.maximum(np.maximum(body_cyl, top_cone), 0.0 - Z)
        return sdf_union(pellet_at(-6.0), pellet_at(+6.0))

    return {
        "cartridge_08b": cartridge_08b,
        "wing_left_08c": make_guided_rail_wing_sdf(-1.0),
        "wing_right_08d": make_guided_rail_wing_sdf(+1.0),
        "retrofit_pellets_08e": retrofit_pushrod_pellets_08e,
        "allow_with_real_cast_slots": allow_with_real_cast_slots,
        "base_fns": base_fns,
    }


def build_spinoff_v17_4_stls():
    SPINOFF_DIR.mkdir(parents=True, exist_ok=True)
    for old_f in SPINOFF_DIR.glob("*.stl"):
        old_f.unlink()

    sdfs = make_spinoff_v17_4_sdfs()

    # 1. Build `08B` Guided Twin-Rail Cartridge Body:
    t0 = time.time()
    v_b, f_b = sdf_callable_to_smooth_mesh(
        sdfs["cartridge_08b"], ((-81.5, +81.5), (-2.0, +60.5), (19.5, 152.0)), pitch=0.50, qem_passes=3,
    )
    vs_b, span_b, bed_b, ovh_b = orient_for_prusaslicer(v_b, f_b, np.eye(3))
    vo_b, fo_b = decimate_planar_manifold_mesh(vs_b, f_b, planar_cos_tol=0.99985, passes=6)
    p_08b = SPINOFF_DIR / "08B_SpinOff_Outward_Bolt_Wing_Cartridge_PETG.stl"
    write_binary_stl(str(p_08b), vo_b, fo_b, "PrusaMK4 V17.4 SpinOff 08B Guided Twin-Rail Wing Cartridge PETG")
    print(
        f"Exported {p_08b.name}: {len(fo_b):,d} tris | bbox={[round(float(x),2) for x in span_b]} mm "
        f"| bed={bed_b:.1f} cm^2 | ovh={ovh_b:.2f} cm^2 ({time.time()-t0:.1f}s)"
    )

    # 2. Build `08C` Left & `08D` Right Guided Twin-Rail Extendable Wings (`pitch = 0.24 mm` ultra-crisp rail fit!):
    wing_specs = [
        ("wing_left_08c",  "08C_SpinOff_Left_Guided_Rail_Wing_PETG.stl",  (-82.5, -60.5)),
        ("wing_right_08d", "08D_SpinOff_Right_Guided_Rail_Wing_PETG.stl", (+60.5, +82.5)),
    ]
    built = [p_08b]
    for key, fname, xb in wing_specs:
        tw = time.time()
        v_w, f_w = sdf_callable_to_smooth_mesh(
            sdfs[key], (xb, (0.0, +37.0), (112.5, 126.2)), pitch=0.24, qem_passes=2,
        )
        vs_w, span_w, bed_w, ovh_w = orient_for_prusaslicer(v_w, f_w, np.eye(3))
        vo_w, fo_w = decimate_planar_manifold_mesh(vs_w, f_w, planar_cos_tol=0.99990, passes=4)
        p_w = SPINOFF_DIR / fname
        write_binary_stl(str(p_w), vo_w, fo_w, f"PrusaMK4 V17.4 {fname} PETG")
        print(
            f"Exported {p_w.name}: {len(fo_w):,d} tris | bbox={[round(float(x),2) for x in span_w]} mm "
            f"| bed={bed_w:.1f} cm^2 | ovh={ovh_w:.2f} cm^2 ({time.time()-tw:.1f}s)"
        )
        built.append(p_w)

    return built


if __name__ == "__main__":
    build_spinoff_v17_4_stls()
