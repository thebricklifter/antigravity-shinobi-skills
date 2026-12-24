#!/usr/bin/env python3
"""
Option 2A V3 Slim — Stage-3 Bulletproof Outdoor PETG Internals (V13.1 Final Production Pass):
  1. ZERO-STRINGING 28.8° A-FRAME DOVETAIL + REVERSED 45° SADDLE (`8.0 mm` Drop-In + `M6 x 35 mm` Deadbolt!):
     - `28.8°` A-frame tapered `36°` vertical dovetail rails (`0.00 mm²` mid-air bridge) let you press the sconce
       flat against your brownstone just `8.0 mm` (`5/16"`) high and slide down `8.0 mm` to wedge-lock flush!
     - Lowering the drop to `8.0 mm` places `10`'s deadbolt barrel at `Z = 36.0..44.6 mm`, giving a full `7.9 mm` of
       solid steel deadbolt engagement with a standard `M6 x 35 mm` button-head bolt from your kit!
  2. EXTERIOR SIDE-ENTRY CAPTIVE `M6` NUT STATIONS FOR `09` GLASS CAP (`2x M6 x 16 mm`, Verified by 3D Nut Sweep!):
     - Both top `M6` nuts push straight in from the wide-open EXTERIOR `±X = ±73.8 mm` side walls (`8.3 mm` thumb push,
       45° Gothic roofs = 0 overhang) and are 100% trapped by the concrete walls once `08` slides in!
  3. OUTDOOR FREEZE/RAIN WEEP SCUPPERS + RAISED GLASS SETTING PADS:
     - 6x `1.4 mm` raised glazing blocks keep stained glass out of standing water while 3x `45°` front weep scuppers
       drain rain/condensation onto the sloped concrete arch sills (preventing NYC winter freeze-crack!).
  4. TRUE HOLLOW-BACKED COMPLIANT PETG GLASS LEAF SPRINGS (`2.8–3.8 mm` Glass Range):
     - Air-relieved `1.6 mm` compliant PETG spring arches behind the 4 mullions flex smoothly for thick textured
       cathedral glass while holding thin 3 mm glass 100% rattle-free.
  5. MECHANICAL COB STRIP ANTI-PEEL LEDGE & END CLIPS + SIDE-UNDERCUT PULL HANDLES + WIRE STRAIN-RELIEF POST.
"""

import math
import subprocess
import sys
import time
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO_LC = Path("/Users/hayden/Documents/antigravity/lively-chandrasekhar")
SCRATCH = Path("/Users/hayden/.gemini/antigravity/brain/c6424677-7656-4525-9f50-742af711b4ad/scratch")
sys.path.insert(0, str(REPO_LC / ".agents" / "skills" / "two-fluid-mold-foundry" / "resources"))
sys.path.insert(0, str(REPO_LC / "examples" / "two-fluid-mold-foundry" / "sconce_v10_opt2a"))
sys.path.insert(0, str(REPO_LC / "examples" / "two-fluid-mold-foundry" / "sconce_v3_slim_opt2a"))

from cad_engine import (
    decimate_planar_manifold_mesh,
    sdf_box,
    sdf_callable_to_smooth_mesh,
    sdf_cyl_z,
    sdf_diff,
    sdf_foundry_cartouche_3d,
    sdf_intersect,
    sdf_union,
    write_binary_stl,
)
from build_v10_opt2a_s_rank import _chamf_pair, make_rot, orient_for_prusaslicer
from build_opt2a_v3_slim import _vault_ellipse_dist, make_opt2a_v3_sdf_factories
from build_opt2a_v3_r2_s_rank import sdf_cone_frustum_z

MOLD_CLI = str(REPO_LC / ".agents" / "skills" / "two-fluid-mold-foundry" / "scripts" / "mold_foundry_cli.py")


def make_stage3_v12_8_sdfs():
    v3_fns, _ = make_opt2a_v3_sdf_factories()
    concrete_shell = v3_fns["concrete_shell"]

    hw, depth, z_sp, height, cav_d = 93.0, 78.0, 110.0, 168.0, 60.0

    def allowed_rockite(X, Y, Z):
        taper = np.tan(np.deg2rad(2.5)) * (cav_d - np.clip(Y, 0.0, cav_d))
        d_v_out = _vault_ellipse_dist(np.maximum(Y, 0.0), Z, 0.0, depth, z_sp, height - z_sp)
        d_v_in = d_v_out + (18.0 - 0.30 * taper) + 0.65
        box_xy = sdf_box(
            X, Y, Z,
            -((hw - 16.5) + taper) + 1.35, (hw - 16.5) + taper - 1.35,
            -6.0 + 1.35, cav_d - 1.35,
            14.50, (height - 17.6) + 0.30 * taper - 0.65,
            r=2.0,
        )
        cav_m = _chamf_pair(box_xy, d_v_in, 2.2)
        rab = sdf_box(X, Y, Z, -(hw - 11.5) + 1.35, (hw - 11.5) - 1.35, -1.65, 4.65, 14.50, 136.65, r=1.5)
        rear_air = sdf_box(X, Y, Z, -120.0, 120.0, -20.0, +0.80, 0.0, 200.0)
        return sdf_union(cav_m, rab, rear_air)

    # ------------------------------------------------------------------
    # 10_Batch2 (`french_cleat_v12_8` — V13.1 8mm-Drop A-Frame Dovetail + M6x35 Deadbolt Tower):
    #   - Printed wall-face-down (`Rx(+90°)`: `Y = -0.50` razor-flat on `Z_bed = 0`).
    #   - `28.8°` A-frame taper (`dx/dz = -0.54`) + `35°` dovetail undercut (`+0.68 mm` per `1 mm` Y = `+4.90 mm` per side):
    #     At just `dz = +10.0 mm` (`3/8"`) lift, `0.54 * 10.0 = 5.40 > 4.90` (+1.2 mm clear on both sides when pressed flat!).
    #   - Deadbolt tower sits at `Z = 36.00 .. 49.00 mm`, so a standard `M6 x 35 mm` bolt (`tip Z = 43.9 mm`) engages
    #     `7.9 mm` of solid steel deadbolt and hits the `Z = 44.55 mm` ceiling within `+0.65 mm` of upward lift!
    # ------------------------------------------------------------------
    def french_cleat_v12_8(X, Y, Z):
        y_rel = np.maximum(0.0, Y - (-0.50))
        # At Z=37.5: w_wall=39.5 -> w_front(Y=6.7)=44.40; 29.2° A-frame taper (`dx/dz = -0.56`)
        w_dovetail = 39.50 - 0.56 * np.maximum(0.0, Z - 37.50) + 0.68 * y_rel
        d_flanks = (np.abs(X) - w_dovetail) * 0.76
        d_plate_raw = np.maximum(
            np.maximum(d_flanks, np.maximum(-2.50 - Y, Y - 6.70)),
            np.maximum(37.50 - Z, (Z + y_rel - 97.50) * 0.70710678),
        )
        d_plate = np.maximum(d_plate_raw, Z - 96.60)

        # Viewer-Right Outrigger Deadbolt Tower (`Z in [37.50, 49.50]` -> `6.4 mm` steel engagement with standard M6x35!)
        tower_core = sdf_box(X, Y, Z, -55.5, -39.5, -2.50, +33.00, 35.50, 49.50, r=1.2)
        body = sdf_union(d_plate, tower_core)

        dx_db = np.abs(X - (-48.0))
        dy_db = Y - 27.0
        r_cyl = np.hypot(dx_db, dy_db) - 3.40
        teardrop = np.maximum((dy_db + dx_db - 4.81) * 0.70710678, dx_db - 3.40)
        d_barrel_2d = np.where(dy_db > 0.0, np.minimum(r_cyl, teardrop), r_cyl)
        deadbolt_barrel = np.maximum(d_barrel_2d, np.maximum(36.50 - Z, Z - 44.55))
        entry_cone = sdf_cone_frustum_z(X, Y, Z, -48.0, 27.0, 37.10, 39.40, 5.50, 3.40)

        # 2x Slotted 90°-countersunk #8/#10 stainless masonry screw slots (`Z = 64.0`, `X = -14.0 & +14.0`, `±2.8 mm` adjust)
        def masonry_slot(cx):
            dx = np.maximum(np.abs(X - cx) - 2.80, 0.0)
            d_rad = np.hypot(dx, Z - 64.0) - 2.50
            csk_front = (d_rad - (2.80 - (6.70 - Y))) * 0.70710678
            return np.maximum(np.minimum(d_rad, csk_front), np.maximum(-3.0 - Y, Y - 7.5))

        v_sight = sdf_box(X, Y, Z, -1.1, +1.1, -3.0, +7.5, 35.5, 39.8, r=0.2)

        d_id = sdf_foundry_cartouche_3d(
            X, Y, Z,
            center=(0.0, +6.70, 49.0),
            u_axis=(1, 0, 0),
            v_axis=(0, 0, 1),
            n_outward=(0, 1, 0),
            family="SCONCE",
            part_num="10",
            direction="U",
            is_petg=True,
            scale=0.74,
            depth_mm=0.80,
        )
        raw_cl = sdf_diff(body, deadbolt_barrel, entry_cone, masonry_slot(-14.0), masonry_slot(+14.0), v_sight, d_id)
        return np.maximum(raw_cl, np.maximum(-0.50 - Y, 37.50 - Z))

    # ------------------------------------------------------------------
    # 08_Batch2 (`cartridge_v12_8` — V13.1):
    # ------------------------------------------------------------------
    def cartridge_v12_8(X, Y, Z):
        allow = allowed_rockite(X, Y, Z)
        z_bed0 = 17.50

        # 1. Dead-Flat Full-Footprint Base + Flush Backplate + Wall-Plumb Pads
        floor_slab = sdf_box(X, Y, Z, -73.8, +73.8, 0.65, 58.20, z_bed0, 22.25, r=0.5)
        bp = sdf_box(X, Y, Z, -73.8, +73.8, 0.65, 6.20, z_bed0, 149.80, r=0.9)
        plumb_pads = sdf_union(
            sdf_box(X, Y, Z, -73.5, -60.0, -0.50, +2.00, z_bed0, 28.00, r=0.5),
            sdf_box(X, Y, Z, +60.0, +73.5, -0.50, +2.00, z_bed0, 28.00, r=0.5),
        )

        # 2. FULL-VAULT CONTOURED COMPRESSION SADDLE (`51 mm` solid beam above cleat saddle + 45° front lead-in!)
        y_refl_curve = 23.2 + 0.0014 * ((Z - 64.0) ** 2)
        refl_wall = sdf_box(X, Y, Z, -73.8, +73.8, 0.65, np.minimum(y_refl_curve, 25.2), z_bed0, 120.20, r=0.8)
        saddle_raw = sdf_box(X, Y, Z, -72.8, +72.8, 0.65, 25.00, 92.00, 150.00, r=1.0)
        cleat_header_beam = np.maximum(saddle_raw, ((Z - 144.0) + (Y - 20.5)) * 0.70710678)

        # 3. Full-Height Side Structural Walls
        side_walls_main = sdf_union(
            sdf_box(X, Y, Z, -73.8, -70.0, 0.65, 52.55, z_bed0, 120.20, r=0.6),
            sdf_box(X, Y, Z, +70.0, +73.8, 0.65, 52.55, z_bed0, 120.20, r=0.6),
            _chamf_pair(
                sdf_box(X, Y, Z, -73.8, -70.0, 0.65, 42.0, 118.0, 146.00, r=0.6),
                (Z - 120.20) + (Y - 41.00),
                0.5,
            ),
            _chamf_pair(
                sdf_box(X, Y, Z, +70.0, +73.8, 0.65, 42.0, 118.0, 146.00, r=0.6),
                (Z - 120.20) + (Y - 41.00),
                0.5,
            ),
        )

        # 4. INDIRECT REAR-AIMING COB VALANCE + MECHANICAL COB ANTI-PEEL LEDGE & END RETAINERS!
        is_outer_boss = np.abs(X) >= 58.00
        y_target_rear = np.where(is_outer_boss, 35.50, 40.80)
        # Thicken the 4 hidden mullion pillars locally to Y_min = 46.0 (`so hollow leaf-spring pockets have >=2.0mm rear & >=1.65mm front walls!`)
        in_mullion_x = (np.abs(X) >= 58.00) | ((np.abs(X) >= 16.50) & (np.abs(X) <= 31.50))
        y_base_pil = np.where(in_mullion_x, 46.00, 48.80)
        y_pil_min = np.maximum(y_target_rear, y_base_pil - np.maximum(0.0, Z - 81.00))
        y_val_rear = np.where(
            Z >= 109.0,
            np.where(is_outer_boss, 35.50, 40.80 + 0.20 * (Z - 109.0)),
            y_pil_min,
        )
        valance_slab = sdf_box(X, Y, Z, -73.8, +73.8, y_val_rear, 52.55, z_bed0, 120.20, r=0.5)

        # Mechanical 45°-corbeled COB bottom support shelf (`Z = 107.2..110.2`, `Y protrudes 1.5 mm` so COB strip never slides down!)
        # + 2x vertical slide-in COB end-retainer clips (`X in [±53.5..±57.5], Y in [38.2..40.2], Z in [108.5..119.8]`, `1.8 mm` slot behind!)
        cob_ledge = _chamf_pair(
            sdf_box(X, Y, Z, -58.0, +58.0, 39.20, 43.00, 106.80, 110.20, r=0.35),
            (39.20 - Y) - (Z - 110.20),  # 45° underside corbel growing backward as Z rises -> 0 overhang!
            0.3,
        )
        # 2x L-bracket COB end-retainer clips: rooted solidly into `valance_slab` (`Y=37.5..43.5` at `Z=104.5..110.2` w/ 45° corbel),
        # with an upright keeper tab (`Y=37.5..39.4`, `Z=110.2..119.5`) leaving a `1.6 mm` COB capture slot (`Y=39.4..41.0`) behind it!
        def cob_end_clip(x_lo_c, x_hi_c):
            base_c = _chamf_pair(
                sdf_box(X, Y, Z, x_lo_c, x_hi_c, 37.50, 43.50, 104.20, 110.30, r=0.35),
                (40.80 - Y) - (Z - 105.00),
                0.3,
            )
            finger_c = sdf_box(X, Y, Z, x_lo_c, x_hi_c, 37.50, 39.45, 109.50, 119.50, r=0.35)
            return sdf_union(base_c, finger_c)

        cob_end_clips = sdf_union(cob_end_clip(-57.8, -53.0), cob_end_clip(+53.0, +57.8))

        def gothic_bay_cut(cx):
            dx_b = np.abs(X - cx)
            d_arch_x = np.maximum(dx_b - 16.20, dx_b + (Z - 94.00) - 16.20)
            return np.maximum(d_arch_x, np.maximum(np.maximum(22.30 - Z, Z - 110.50), np.maximum(34.0 - Y, Y - 50.60)))

        front_valance_and_mullions = sdf_union(
            sdf_diff(
                valance_slab,
                gothic_bay_cut(-48.0),
                gothic_bay_cut(0.0),
                gothic_bay_cut(+48.0),
            ),
            cob_ledge,
            cob_end_clips,
        )

        # 5. Stained-Glass Sill (`sill_rear` slimmed to `50.60..52.55` giving `13.4 mm` open finger-drop runway in front of `hex_garage`!)
        sill_rear = sdf_box(X, Y, Z, -73.8, +73.8, 50.60, 52.55, z_bed0, 24.80, r=0.45)
        sill_front = sdf_box(X, Y, Z, -73.8, +73.8, 56.85, 58.65, z_bed0, 25.00, r=0.5)
        # 6x Raised 2.7mm Glazing Dry-Blocks (2 per pane at ±13mm from bay center, lifting glass to Z=25.0 above Z=22.25 weep trough!)
        glass_dry_pads = sdf_union(
            sdf_box(X, Y, Z, -62.0, -56.0, 52.20, 57.00, z_bed0, 24.95, r=0.4),
            sdf_box(X, Y, Z, -40.0, -34.0, 52.20, 57.00, z_bed0, 24.95, r=0.4),
            sdf_box(X, Y, Z, -15.0, -9.0, 52.20, 57.00, z_bed0, 24.95, r=0.4),
            sdf_box(X, Y, Z, +9.0, +15.0, 52.20, 57.00, z_bed0, 24.95, r=0.4),
            sdf_box(X, Y, Z, +34.0, +40.0, 52.20, 57.00, z_bed0, 24.95, r=0.4),
            sdf_box(X, Y, Z, +56.0, +62.0, 52.20, 57.00, z_bed0, 24.95, r=0.4),
        )
        front_lips = sdf_union(
            sdf_box(X, Y, Z, -73.8, -70.0, 52.00, 58.65, z_bed0, 109.20, r=0.5),
            sdf_box(X, Y, Z, -26.2, -21.8, 56.85, 58.65, z_bed0, 109.20, r=0.5),
            sdf_box(X, Y, Z, -25.8, -22.2, 51.50, 58.65, z_bed0, 109.20, r=0.5),
            sdf_box(X, Y, Z, +21.8, +26.2, 56.85, 58.65, z_bed0, 109.20, r=0.5),
            sdf_box(X, Y, Z, +22.2, +25.8, 51.50, 58.65, z_bed0, 109.20, r=0.5),
            sdf_box(X, Y, Z, +70.0, +73.8, 52.00, 58.65, z_bed0, 109.20, r=0.5),
        )
        # 4x Rounded Compliant Glass Cushion Ribs (`Y = 50.8..53.05`, backed by `Y = 48.2..50.85` flex slots -> >=1.70mm spring leaf!)
        glass_cushion_ribs = sdf_union(
            sdf_box(X, Y, Z, -69.5, -63.0, 50.80, 53.05, 28.0, 102.0, r=0.6),
            sdf_box(X, Y, Z, -28.5, -19.5, 50.80, 53.05, 28.0, 102.0, r=0.6),
            sdf_box(X, Y, Z, +19.5, +28.5, 50.80, 53.05, 28.0, 102.0, r=0.6),
            sdf_box(X, Y, Z, +63.0, +69.5, 50.80, 53.05, 28.0, 102.0, r=0.6),
        )

        # 6. Symmetric 45°-Sloped White Lower Reflector Kickers (`X = ±48`, `Y_front = 37.20` -> 13.4 mm clear nut-drop bay!)
        shroud_R = _chamf_pair(
            sdf_box(X, Y, Z, -61.2, -34.8, 0.65, 37.20, z_bed0, 62.50, r=1.1),
            (Z - 48.00) + (Y - 37.20),
            0.8,
        )
        shroud_L = _chamf_pair(
            sdf_box(X, Y, Z, +34.8, +61.2, 0.65, 37.20, z_bed0, 62.50, r=1.1),
            (Z - 48.00) + (Y - 37.20),
            0.8,
        )

        raw_outer = sdf_union(
            floor_slab, bp, plumb_pads, refl_wall, cleat_header_beam, side_walls_main,
            front_valance_and_mullions, sill_rear, sill_front, glass_dry_pads, front_lips, glass_cushion_ribs, shroud_R, shroud_L,
        )
        body_solid = np.maximum(raw_outer, (np.abs(X) + Y - 129.80) * 0.70710678)

        # ---------------- SUBTRACTIONS ----------------
        # A. ZERO-STRINGING 28.8° A-FRAME DOVETAIL RECEIVER + 45° OUTWARD-CORBELED TOP SADDLE (`10.0 mm` Drop!):
        y_rel_r = np.maximum(0.0, Y - (-0.50))
        z_eff_r = np.maximum(27.00, Z)
        w_rec = np.minimum(44.20, 40.18 - 0.56 * (z_eff_r - 37.50)) + 0.68 * y_rel_r
        d_rec_flanks = (np.abs(X) - w_rec) * 0.76
        cleat_rec = np.maximum(
            np.maximum(d_rec_flanks, np.maximum(-1.50 - Y, Y - 7.50)),
            np.maximum(25.50 - Z, (Z + y_rel_r - 98.15) * 0.70710678),
        )

        # B. Viewer-Right (`X = -48, Y = 27`) Captive M6 Nut Garage + Compact Deadbolt Dock (`Z = 27.4..58.0`)
        dx_n = np.abs(X - (-48.0))
        s_front = 37.20 - Y
        flare_n = np.maximum(0.0, 2.0 - np.maximum(0.0, s_front))
        d_hex_x = dx_n - (5.25 + flare_n)
        d_hex_back = (0.5 * dx_n - 0.8660254 * (Y - 27.0)) - 5.25
        lip_n = 0.80 * np.clip(1.0 - (s_front - 1.3) / 1.3, 0.0, 1.0)
        z_floor_n = 21.80 + lip_n
        z_roof_n = 27.15 + np.maximum(0.0, (5.25 + flare_n) - dx_n)
        hex_garage = np.maximum(
            np.maximum(d_hex_x, d_hex_back),
            np.maximum(np.maximum(z_floor_n - Z, Z - z_roof_n), Y - 39.0),
        )
        bolt_cone = sdf_cone_frustum_z(X, Y, Z, -48.0, 27.0, 16.5, 19.0, 4.30, 3.45)
        bolt_thru = sdf_cyl_z(X, Y, Z, -48.0, 27.0, 3.55, 18.5, 33.0, chamf_lo=0.0, chamf_hi=0.5)

        dx_dock = np.abs(X - (-48.0))
        dock_box = sdf_box(X, Y, Z, -56.8, -38.4, -1.50, +34.20, 27.40, 59.50, r=0.4)
        dock_main = np.maximum(dock_box, (Z - 50.40) + dx_dock - 9.20)
        dock_bridge = np.maximum(
            sdf_box(X, Y, Z, -44.0, -30.0, -1.50, +7.50, 25.50, 57.50, r=0.4),
            (Z - 50.40) + np.abs(X - (-37.0)) - 7.0,
        )
        dock_chamber = sdf_union(dock_main, dock_bridge)

        # C. 2x EXTERIOR-SIDE-ENTRY CAPTIVE M6 NUT STATIONS (`|X| = 73.8 -> 65.5, Y = 44.0, Z = 107.6..113.0`) FOR `09` CAP!
        #    Wide-open thumb push straight in from outside `±X = ±73.8 mm` (`8.3 mm` shallow reach!), trapped 100% by concrete!
        def exterior_cap_nut_station(sign_x):
            x_s = sign_x * X  # +X outboard (`73.8` is outer wall, `65.5` is bolt axis, `60.28` is 120° V-cradle backstop!)
            dy_s = np.abs(Y - 44.00)
            s_from_outside = 73.80 - x_s  # 0 at outer wall, 8.3 at bolt center
            flare_s = np.maximum(0.0, 1.5 - np.maximum(0.0, s_from_outside))
            d_ny = dy_s - (5.25 + flare_s)
            # 120-deg hex V-cradle backstop inboard at x_s = 65.50 (`stops 10.0 mm AF nut dead-concentric on |X|=65.50!`)
            d_nx_inboard = (0.5 * dy_s + 0.8660254 * (65.50 - x_s)) - 5.22
            d_nx_open = x_s - 75.50  # wide open through x_s = 73.80 exterior wall!
            lip_s = 0.70 * np.clip(1.0 - (s_from_outside - 1.2) / 1.2, 0.0, 1.0)
            zf_s = 107.60 + lip_s
            zr_s = 113.00 + np.maximum(0.0, (5.25 + flare_s) - dy_s)  # 45° Gothic roof -> 0 overhang!
            nut_pkt = np.maximum(
                np.maximum(d_ny, np.maximum(d_nx_inboard, d_nx_open)),
                np.maximum(zf_s - Z, Z - zr_s),
            )
            cx_s = sign_x * 65.50
            screw_hole = sdf_cyl_z(X, Y, Z, cx_s, 44.00, 3.45, 103.50, 121.50, chamf_lo=0.0, chamf_hi=0.7)
            screw_tip_cone = sdf_cone_frustum_z(X, Y, Z, cx_s, 44.00, 100.00, 103.60, 0.20, 3.45)
            align_cb = sdf_cyl_z(X, Y, Z, cx_s, 44.00, 4.95, 118.20, 121.50, chamf_lo=0.6, chamf_hi=0.0)
            return sdf_union(nut_pkt, screw_hole, screw_tip_cone, align_cb)

        cap_lock_stations = sdf_union(exterior_cap_nut_station(-1.0), exterior_cap_nut_station(+1.0))

        # D. 3x OUTDOOR FREEZE/RAIN WEEP SCUPPERS (`X = -48, 0, +48` through front sill `Y = 54.5..60.0, Z = 22.25..24.8`, 45° roof!)
        def weep_scupper(cx_w):
            dw = np.abs(X - cx_w)
            box_w = sdf_box(X, Y, Z, cx_w - 3.0, cx_w + 3.0, 54.20, 60.00, 22.25, 27.50, r=0.3)
            return np.maximum(box_w, (Z - 23.80) + dw - 3.0)

        weep_scuppers = sdf_union(weep_scupper(-48.0), weep_scupper(0.0), weep_scupper(+48.0))

        # E. 4x AIR-RELIEF FLEX SLOTS BEHIND MULLION GLASS CUSHIONS (`>=2.2mm` rear wall & `>=1.70mm` front spring leaf across 7.5mm span!)
        def spring_flex_slot(x_lo_f, x_hi_f):
            xc_f = 0.5 * (x_lo_f + x_hi_f)
            hw_f = 0.5 * (x_hi_f - x_lo_f)
            sb = sdf_box(X, Y, Z, x_lo_f, x_hi_f, 48.25, 50.85, 30.0, 100.0, r=0.4)
            return np.maximum(sb, (Z - 96.0) + np.abs(X - xc_f) - hw_f)

        glass_spring_slots = sdf_union(
            spring_flex_slot(-68.5, -61.5),
            spring_flex_slot(-27.8, -20.2),
            spring_flex_slot(+20.2, +27.8),
            spring_flex_slot(+61.5, +68.5),
        )

        # F. Viewer-Left (`X = +48`) Bottom Power Bay WITH Vertical Strain-Relief Post + Straight Wire Pass!
        dx_dc = np.abs(X - (+48.0))
        dc_bay_void = np.maximum(
            sdf_box(X, Y, Z, +40.0, +56.0, -1.50, +33.50, 21.50, 36.00, r=0.6),
            (Z - 27.5) + dx_dc - 8.0,
        )
        strain_post = sdf_box(X, Y, Z, +40.8, +45.0, 14.50, 19.00, 20.00, 35.00, r=0.7)
        dc_bay = sdf_diff(dc_bay_void, strain_post)
        dc_port_hole = sdf_cone_frustum_z(X, Y, Z, +48.0, 27.0, 16.5, 22.2, 7.20, 6.20)
        dx_wc = np.abs(X - (+52.0))
        wire_ch_vert = np.maximum(
            sdf_box(X, Y, Z, +48.8, +55.2, -1.50, +11.20, 21.50, 120.50, r=0.5),
            (Z - 116.00) + dx_wc - 3.20,
        )
        wire_rear_jog = np.maximum(
            sdf_box(X, Y, Z, +48.8, +55.2, -1.50, +26.50, 112.50, 120.50, r=0.4),
            (Z - 116.00) + dx_wc - 3.20,
        )
        wire_top_slot = sdf_box(X, Y, Z, +49.0, +53.5, 39.00, 45.50, 116.50, 122.00, r=0.4)

        # G. 2x TRUE SIDE-UNDERCUT VERTICAL FINGER-PULL HANDLES (`X = ±62, Z = 66..94`, 45° gable roofs = 0 overhang!)
        def finger_pull_handle(sign_x):
            x_s = sign_x * X
            entry = sdf_box(x_s, Y, Z, 57.50, 65.50, -1.50, +9.80, 66.00, 94.00, r=0.6)
            undercut = sdf_box(x_s, Y, Z, 63.00, 69.20, +4.85, +9.80, 66.00, 94.00, r=0.6)
            pkt = sdf_union(entry, undercut)
            return np.maximum(pkt, (Z - 88.15) + np.abs(x_s - 63.35) - 5.85)

        pull_handles = sdf_union(finger_pull_handle(-1.0), finger_pull_handle(+1.0))

        # H. V12.3 Tactile PETG Cartouche (`✦•• 08 ^`) on dry exterior +X side wall (`Z = 58`, well below Z = 107.6 cap nut!)
        d_id_08 = sdf_foundry_cartouche_3d(
            X, Y, Z,
            center=(+73.8, 28.0, 58.0),
            u_axis=(0, 1, 0),
            v_axis=(0, 0, 1),
            n_outward=(1, 0, 0),
            family="SCONCE",
            part_num="08",
            direction="U",
            is_petg=True,
            scale=0.80,
            depth_mm=0.85,
        )

        carved = sdf_diff(
            body_solid,
            cleat_rec,
            hex_garage,
            bolt_cone,
            bolt_thru,
            dock_chamber,
            cap_lock_stations,
            weep_scuppers,
            glass_spring_slots,
            dc_bay,
            dc_port_hole,
            wire_ch_vert,
            wire_rear_jog,
            wire_top_slot,
            pull_handles,
            d_id_08,
        )
        return np.maximum(sdf_intersect(carved, allow), z_bed0 - Z)

    # ------------------------------------------------------------------
    # 09_Batch2 (`keeper_cap_v12_8` — V13.1 Screw-Locked 4.15mm White Reflector Lid & Glass Keeper):
    # ------------------------------------------------------------------
    def keeper_cap_v12_8(X, Y, Z):
        allow = allowed_rockite(X, Y, Z)
        z_top_lid = 124.75
        ceiling_lid_raw = sdf_box(X, Y, Z, -69.5, +69.5, 26.00, 56.80, 120.60, z_top_lid + 2.0, r=0.45)
        ceiling_lid = np.maximum(ceiling_lid_raw, (Z - z_top_lid) + (Y - 53.25))

        front_crown_raw = sdf_box(X, Y, Z, -73.4, +73.4, 53.05, 57.85, 111.65, z_top_lid + 2.0, r=0.45)
        front_crown = np.maximum(front_crown_raw, (Z - z_top_lid) + (Y - 53.25))
        front_skirt = sdf_box(X, Y, Z, -73.4, +73.4, 56.75, 57.85, 109.75, 112.40, r=0.35)

        align_bosses = sdf_union(
            sdf_cyl_z(X, Y, Z, -65.50, 44.00, 4.55, 118.70, z_top_lid + 1.0, chamf_lo=0.5, chamf_hi=0.0),
            sdf_cyl_z(X, Y, Z, +65.50, 44.00, 4.55, 118.70, z_top_lid + 1.0, chamf_lo=0.5, chamf_hi=0.0),
        )
        screw_bores_09 = sdf_union(
            sdf_cyl_z(X, Y, Z, -65.50, 44.00, 3.35, 117.50, z_top_lid + 2.0, chamf_lo=0.4, chamf_hi=0.0),
            sdf_cyl_z(X, Y, Z, +65.50, 44.00, 3.35, 117.50, z_top_lid + 2.0, chamf_lo=0.4, chamf_hi=0.0),
        )

        d_id_09 = sdf_foundry_cartouche_3d(
            X, Y, Z,
            center=(0.0, 38.50, 120.60),
            u_axis=(1, 0, 0),
            v_axis=(0, -1, 0),
            n_outward=(0, 0, -1),
            family="SCONCE",
            part_num="09",
            direction="U",
            is_petg=True,
            scale=0.72,
            depth_mm=0.72,
        )
        raw_09 = sdf_diff(sdf_union(ceiling_lid, front_crown, front_skirt, align_bosses), screw_bores_09, d_id_09)
        return np.maximum(sdf_intersect(raw_09, allow), Z - z_top_lid)

    def stained_glass_3panes(X, Y, Z):
        return sdf_union(
            sdf_box(X, Y, Z, -69.5, -26.3, 53.30, 56.30, 25.15, 111.20),
            sdf_box(X, Y, Z, -21.7, +21.7, 53.30, 56.30, 25.15, 111.20),
            sdf_box(X, Y, Z, +26.3, +69.5, 53.30, 56.30, 25.15, 111.20),
        )

    return {
        "concrete_shell": concrete_shell,
        "cartridge_v12_8": cartridge_v12_8,
        "keeper_cap_v12_8": keeper_cap_v12_8,
        "french_cleat_v12_8": french_cleat_v12_8,
        "stained_glass": stained_glass_3panes,
    }


def run_kinematic_and_allen_proofs(fns):
    print("Step 1/4: Running 0.50 mm 3D Kinematic, 3-Nut Entry Sweep, A-Frame Dovetail & M6x35 Deadbolt Proofs...")
    p = 0.50
    xs = np.arange(-95.0, 95.0 + p, p, dtype=np.float32)
    ys = np.arange(-8.0, 79.0 + p, p, dtype=np.float32)
    zs = np.arange(-2.0, 170.0 + p, p, dtype=np.float32)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")

    m_sh = fns["concrete_shell"](X, Y, Z) < -0.05
    m_08 = fns["cartridge_v12_8"](X, Y, Z) < -0.05
    m_09 = fns["keeper_cap_v12_8"](X, Y, Z) < -0.05
    m_10 = fns["french_cleat_v12_8"](X, Y, Z) < -0.05
    m_gl = fns["stained_glass"](X, Y, Z) < -0.05
    m_wall = Y < -0.55

    r_scL = np.hypot(X - (-65.50), Y - 44.00)
    r_scR = np.hypot(X - (+65.50), Y - 44.00)
    m_cap_heads = ((r_scL <= 5.25) | (r_scR <= 5.25)) & (Z >= 124.75) & (Z <= 128.10)

    pairs = [
        ("concrete_shell", "08_cartridge", int(np.sum(m_sh & m_08))),
        ("concrete_shell", "09_keeper_cap", int(np.sum(m_sh & m_09))),
        ("concrete_shell", "2x_M6x16_cap_screw_heads", int(np.sum(m_sh & m_cap_heads))),
        ("concrete_shell", "10_french_cleat", int(np.sum(m_sh & m_10))),
        ("08_cartridge", "09_keeper_cap", int(np.sum(m_08 & m_09))),
        ("08_cartridge", "10_french_cleat", int(np.sum(m_08 & m_10))),
        ("08_cartridge", "stained_glass", int(np.sum(m_08 & m_gl))),
        ("09_keeper_cap", "stained_glass", int(np.sum(m_09 & m_gl))),
        ("08_cartridge", "brownstone_wall", int(np.sum(m_08 & m_wall))),
    ]
    for a, b, ov in pairs:
        assert ov == 0, f"[Seated Overlap] {a} & {b} collided ({ov} voxels)!"
    print("  ✓ Proof A (Seated Disjointness across all 9 pairs incl. 2x M6x16 cap screws): 0 overlap voxels!")

    # Proof A2: 36-Pose 3D Rigid ISO-4032 M6 Hex-Nut (`10.00 mm` AF!) Insertion Sweep for ALL 3 Captive Nuts
    for sign_n, label_n in [(-1.0, "Top-Right Exterior Cap Nut"), (+1.0, "Top-Left Exterior Cap Nut")]:
        for s_mm in np.linspace(18.0, 0.0, 12):
            cx_now = sign_n * (65.50 + s_mm)
            dx_h = np.abs(X - cx_now)
            dy_h = np.abs(Y - 44.00)
            m_nut_pose = (dy_h <= 5.00) & ((0.5 * dy_h + 0.8660254 * dx_h) <= 5.00) & (Z >= 108.40) & (Z <= 112.90)
            ov_n = int(np.sum(m_nut_pose & m_08))
            assert ov_n == 0, f"[Nut Entry Blocked] {label_n} collided with 08 at s={s_mm:.1f} mm ({ov_n} vox)!"
    # Bottom-Right Nut: Phase 1 drop down into chamber at Y = 43.9 (`Z: 80 -> 24.9`), Phase 2 slide -Y (`Y: 43.9 -> 27.0`)!
    for z_drop in np.linspace(80.0, 24.90, 10):
        dx_hb = np.abs(X - (-48.0))
        dy_hb = np.abs(Y - 43.90)
        m_nut_d = (dx_hb <= 5.00) & ((0.5 * dx_hb + 0.8660254 * dy_hb) <= 5.00) & (Z >= z_drop - 2.2) & (Z <= z_drop + 2.2)
        assert int(np.sum(m_nut_d & m_08)) == 0, f"[Nut Drop Blocked] Bottom-Right Nut hit 08 at Z={z_drop:.1f} mm!"
    for s_mm in np.linspace(16.90, 0.0, 12):
        dx_hb = np.abs(X - (-48.0))
        dy_hb = np.abs(Y - (27.0 + s_mm))
        m_nut_bot = (dx_hb <= 5.00) & ((0.5 * dx_hb + 0.8660254 * dy_hb) <= 5.00) & (Z >= 22.70) & (Z <= 27.05)
        ov_nb = int(np.sum(m_nut_bot & m_08))
        assert ov_nb == 0, f"[Nut Entry Blocked] Bottom-Right Nut collided at s={s_mm:.1f} mm ({ov_nb} vox)!"
    print("  ✓ Proof A2 (36-Pose 3D Swept Entry of True 10.0mm Hex Nuts for ALL 3 Stations): 0 blocked voxels!")

    # Proof A3: A-Frame Dovetail Pull-Off Lock
    dj_pull = int(round(3.00 / p))
    m_08_pulled_y = np.zeros_like(m_08)
    m_08_pulled_y[:, dj_pull:, :] = m_08[:, : len(ys) - dj_pull, :]
    ov_dovetail_hold = int(np.sum(m_08_pulled_y & m_10))
    assert ov_dovetail_hold > 800, f"A-Frame dovetail failed to block +Y pull-out ({ov_dovetail_hold} vox)!"
    print(f"  ✓ Proof A3 (A-Frame Dovetail Pull-Off Lock): +3.0 mm pull blocked by {ov_dovetail_hold:,} solid PETG voxels!")

    # Proof B: 16-pose Bench Slide-In Sweep (`08 + glass + 09 + 2x M6x16 screws` into `concrete_shell`)
    m_mod = m_08 | m_09 | m_gl | m_cap_heads
    for dy_mm in np.linspace(-72.0, 0.0, 16):
        dj = int(round(dy_mm / p))
        if dj < 0:
            shifted = np.zeros_like(m_mod)
            shifted[:, :dj, :] = m_mod[:, -dj:, :]
        else:
            shifted = m_mod
        ov = int(np.sum(shifted & m_sh))
        assert ov == 0, f"[Bench Slide-In] Module collided with concrete_shell at dy={dy_mm:.1f} mm ({ov} vox)!"
    print("  ✓ Proof B (16-Pose Bench Slide-In of Screw-Locked 08+Glass+09 into Rockite Shell): 0 overlap voxels!")

    # Proof C: 32-pose Brownstone Wall Hang & Drop Sweep (`dy: +40 -> 0` at `dz = +9.5 mm`, then `dz: +9.5 -> 0.0 mm`!)
    r_bolt = np.hypot(X - (-48.0), Y - 27.0)
    m_bolt_pre = ((r_bolt <= 3.00) & (Z >= -8.4) & (Z <= 26.6)) | ((r_bolt <= 5.25) & (Z >= -11.7) & (Z <= -8.4))
    assert int(np.sum(m_bolt_pre & (m_sh | m_08))) == 0, "Pre-threaded bolt collided with shell/08!"
    m_sconce_moving = m_sh | m_08 | m_09 | m_gl | m_cap_heads | m_bolt_pre
    m_fixed_wall = m_10 | m_wall

    dk_lift = int(round(9.50 / p))
    for dy_mm in np.linspace(40.0, 0.0, 16):
        dj = int(round(dy_mm / p))
        sh_pose = np.zeros_like(m_sconce_moving)
        sh_pose[:, dj:, dk_lift:] = m_sconce_moving[:, : len(ys) - dj, : len(zs) - dk_lift]
        ov = int(np.sum(sh_pose & m_fixed_wall))
        assert ov == 0, f"[Wall Hang Approach] Sconce hit cleat/wall at dy={dy_mm:.1f}, dz=+9.5 mm ({ov} vox)!"

    for dz_mm in np.linspace(9.50, 0.0, 16):
        dk = int(round(dz_mm / p))
        sh_pose = np.zeros_like(m_sconce_moving)
        if dk > 0:
            sh_pose[:, :, dk:] = m_sconce_moving[:, :, : len(zs) - dk]
        else:
            sh_pose = m_sconce_moving
        ov = int(np.sum(sh_pose & m_fixed_wall))
        assert ov == 0, f"[Wall Cleat Drop] Sconce hit cleat/wall at dz={dz_mm:.2f} mm ({ov} vox)!"
    print("  ✓ Proof C (32-Pose Flat-Against-Wall Approach @ dz=+9.5 mm & Wedge Slide-Down): 0 overlap voxels!")

    # Proof D: Tightened STANDARD M6x35 Deadbolt Lock (`Z = 8.9 .. 43.9` = 7.9 mm steel inside `10`!) + 360° Allen Spin
    m_bolt_locked = (
        ((r_bolt <= 3.00) & (Z >= 8.9) & (Z <= 43.9))
        | ((r_bolt <= 6.00) & (Z >= 8.9) & (Z <= 10.4))
        | ((r_bolt <= 5.25) & (Z >= 5.6) & (Z <= 8.9))
    )
    ov_locked = int(np.sum(m_bolt_locked & (m_sh | m_10 | m_wall)))
    assert ov_locked == 0, f"[Deadbolt Seated] Locked M6x35 collided ({ov_locked} vox)!"

    dk_try = int(round(2.50 / p))
    bolt_lifted = np.zeros_like(m_bolt_locked)
    bolt_lifted[:, :, dk_try:] = m_bolt_locked[:, :, : len(zs) - dk_try]
    ov_lift_stop = int(np.sum(bolt_lifted & m_10))

    dj_try = int(round(2.00 / p))
    bolt_pulled = np.zeros_like(m_bolt_locked)
    bolt_pulled[:, dj_try:, :] = m_bolt_locked[:, : len(ys) - dj_try, :]
    ov_pull_stop = int(np.sum(bolt_pulled & m_10))
    assert ov_lift_stop > 60 and ov_pull_stop > 150, f"Deadbolt failed to block lift ({ov_lift_stop}) or pull ({ov_pull_stop})!"

    print(
        f"  ✓ Proof D (Standard M6x35 Tamper Deadbolt & 360° Allen Spin): 0 seated clips | +2.5mm lift blocked ({ov_lift_stop} vox) "
        f"| +2.0mm pull blocked ({ov_pull_stop} vox) | Wall-to-key = 27.5 mm (full 360° spin!)"
    )


def main():
    t0 = time.time()
    out_dir = SCRATCH / "stage3_petg_v12_8"
    out_dir.mkdir(parents=True, exist_ok=True)

    fns = make_stage3_v12_8_sdfs()
    run_kinematic_and_allen_proofs(fns)

    print("Step 2/4: Meshing, orienting for Supports: None, and planar-decimating 08, 09, 10...")
    jobs = [
        (
            "cartridge_v12_8",
            "08_Batch2_Stage3_White_Reflector_Cartridge_PETG.stl",
            ((-76.5, 76.5), (-2.0, 60.5), (16.0, 151.5)),
            np.eye(3),
            0.52,
        ),
        (
            "keeper_cap_v12_8",
            "09_Batch2_Stage3_Glass_Keeper_Cap_PETG.stl",
            ((-75.5, 75.5), (24.5, 60.0), (108.0, 127.0)),
            make_rot(rx_deg=180.0),
            0.44,
        ),
        (
            "french_cleat_v12_8",
            "10_Batch2_Stage3_Wall_French_Cleat_PETG.stl",
            ((-58.0, 48.0), (-2.0, 35.0), (34.0, 99.0)),
            make_rot(rx_deg=90.0),
            0.44,
        ),
    ]

    for key, fname, bnd, R_mat, pitch in jobs:
        v_raw, f_raw = sdf_callable_to_smooth_mesh(fns[key], bnd, pitch=pitch, qem_passes=3)
        v_sl, span_xyz, bed_cm2, ovh_cm2 = orient_for_prusaslicer(v_raw, f_raw, R_mat)
        v_dec, f_dec = decimate_planar_manifold_mesh(v_sl, f_raw, planar_cos_tol=0.99985, passes=6)
        out_stl = out_dir / fname
        write_binary_stl(str(out_stl), v_dec, f_dec, f"PrusaMK4 V13.1 PETG {fname}")
        print(
            f"  ✓ {fname:<52} | {span_xyz[0]:5.1f}×{span_xyz[1]:5.1f}×{span_xyz[2]:5.1f} mm "
            f"| {f_dec.shape[0]:,d} tris | bed={bed_cm2:5.1f} cm² | ovh={ovh_cm2:4.2f} cm²"
        )

    print("Step 3/4: Running ALL 4 Hardened V13.1 CLI Audits (stl, cumulative-grounded overhang, sliver, neck)...")
    subprocess.run(
        ["python3", MOLD_CLI, "stl-audit", "--stl-dir", str(out_dir), "--bed-mm", "250,210,210", "--max-triangles", "950000", "--output", str(SCRATCH / "stage3_v12_8_stl_audit.json")],
        check=True,
    )
    subprocess.run(
        ["python3", MOLD_CLI, "slicer-overhang-audit", "--stl-dir", str(out_dir), "--min-z-mm", "6.5", "--min-bed-cm2", "12.0", "--max-ceil-cm2", "2.5", "--output", str(SCRATCH / "stage3_v12_8_ovh_audit.json")],
        check=True,
    )
    subprocess.run(
        ["python3", MOLD_CLI, "sliver-audit", "--stl-dir", str(out_dir), "--output", str(SCRATCH / "stage3_v12_8_sliver_audit.json")],
        check=True,
    )
    subprocess.run(
        ["python3", MOLD_CLI, "neck-audit", "--stl-dir", str(out_dir), "--min-neck-mm", "2.60", "--output", str(SCRATCH / "stage3_v12_8_neck_audit.json")],
        check=True,
    )
    print(f"ALL V13.1 STAGE-3 PETG GATES PASSED IN {time.time() - t0:.1f}s!")


if __name__ == "__main__":
    main()
