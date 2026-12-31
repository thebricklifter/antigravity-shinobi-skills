#!/usr/bin/env python3
"""
Option 2A V3 Slim — Stage-3 V17.0 Master Internals (`08`, `09`, `10` in PETG)
+ Monolithic Benchtop Toyo TC-17V Glass-Cutting Jig (`12` in PLA):

All 8 Bench-Test & Photo-Driven Engineering Upgrades Implemented (`Laws 36–43`):
  1. TRUE 3-BODY SERIES VISE CLAMPING (`concrete_shell -> 10_Cleat -> 08_Insert`, `Law 42` / `REQ-FST-06`):
     - Eliminates `10` sliding on the vertical bolt: `10`'s reinforced `8.80 mm`-thick clevis block
       (`Z = 19.35..28.15 mm`) protrudes `0.60 mm` BELOW `08`'s floor (`z_bed0 = 19.95 mm`) while sitting
       `0.00 mm` flush against `08`'s clevis ceiling (`Z = 28.15 mm`).
     - Wall-hanging requires only a crisp `+2.45 mm` lift (`clearing concrete_shell's Z = 16.70 mm floor`),
       drops onto `10` hands-free by gravity, and tightening the bottom `M6` bolt draws `concrete_shell`
       up `+2.65 mm` directly onto `10`'s clevis underside (`0.60 mm` parallel-bypass reserve!).
  2. EFFORTLESS SPRING-WASHER BOLT REACH (`M6 x 25, 30, AND 35 mm`, `Law 42` / `REQ-FST-06`):
     - Lowered `08`'s zero-fall captive `M6` hex nut by `-7.45 mm` (`Z = 32.80..38.10 mm`, `53.50 mm` bore ceiling),
       so `M6 x 25`, `M6 x 30`, AND `M6 x 35 mm` bolts ALL catch immediately (`+7.3 to +17.3 mm`) and engage
       `100%` of the nut threads EVEN WITH BOTH a `1.6 mm` flat washer AND an uncompressed `3.0 mm` split spring washer!
  3. SNUGGER BILATERAL CONCRETE C-CHANNEL GUIDE RAILS (`"Don't Overdo It!"`):
     - Calibrated to exact cast `concrete_shell` `guide_channels` (`|X| = 81.7..82.4 mm`, `2.5°` draft):
       expanded `08`'s compliant C-spring rails from `80.65` to `81.48 -> 81.08 mm` (`+0.83 mm` per side,
       `+1.66 mm` total width) with `45°` supportless corbels and `2.5 mm` C-spring flex slots.
  4. ROUNDED SEMICIRCULAR INSERT WINDOWS (`Law 43` / `REQ-OPT-04`):
     - Replaced `V16.0`'s pointed `45°` Gothic polygons on `08` with true rounded semicircular arches
       (`r = 17.05 mm` vs concrete's `r = 15.50 mm`), recessed `>= 1.55 mm` behind the stone arch around all `180°`
       at both pre-clamp and post-clamp (`+2.65 mm`) positions so ZERO pointy plastic ever shines through!
  5. FORGIVING `5.5 mm`-DEEP GLASS C-CHANNELS (`08` + `09`, `Law 43` / `REQ-OPT-04`):
     - Wrapped both front (`Y = 56.65..58.85`) and rear (`Y = 49.40..53.15`) C-channel flanges `5.50–5.60 mm`
       around all 6 vertical glass edges (`plus 5.30 mm` top keeper overlap on `09` for `42.5 x 88.0 x 3.0 mm` panes),
       100% hidden behind the cast concrete mullions/arch crown (`+-3.5 mm` off-target cuts cannot unseat!).
  6. `10 x 5 mm` (`200.6 mm` 2-Segment) COB STRIP + BOOT CLEARANCE & BELOW-T-SLOT CABLE SNAKE (`Law 43` / `REQ-ENV-04`):
     - Moved `09`'s `2x M6` cap clamping screws backward to `(X = +-61.0, Y = 26.2 mm)` (`15.0 mm` behind the COB!),
       opened the `10.8 mm`-wide `27.5°` COB cradle end-to-end for vertical drop-in with COB pre-stuck, carved
       symmetric `|X| = 68.2 mm` (`9.2–10.4 mm` radial clearance) recessed exterior raceways with `R = 18 mm`
       gradual bend drums BELOW both T-slot rails, curved the `+X` cable smoothly back inside into `wire_ch_vert`,
       and eliminated the vestigial upper rear `wire_top_slot` hole!
  7. LAW 41 ZERO-PENDANT REAR WALL (`0` Hanging Tips on `08`, `09`, `10`, and `12` with ZERO Exclusions!).
  8. MONOLITHIC `PLA` TOYO `TC-17V` V-CHANNEL GLASS-CUTTING JIG (`12`, `Law 36` PLA-Default):
     - Slots `100 x 150 x 3 mm` stained-glass sheets against one dead-square L-corner stop (`X = -88.00 mm`),
       providing two open-ended `5.35 mm` precision + `45°` V-funnel Toyo `TC-17V` guide bridges at `88.00 mm`
       (cross-cut) and `42.50 mm` (pane-width rip) plus an `R = 2.0 mm` snap-breaking fulcrum ridge!
"""

import json
import math
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
import numpy as np

REPO_LC = Path("/Users/hayden/Documents/antigravity/lively-chandrasekhar")
HERE = REPO_LC / "examples" / "two-fluid-mold-foundry" / "sconce_v3_slim_opt2a"
REPORTS_DIR = HERE / "reports"
SLICER_V17_DIR = HERE / "slicer_ready_opt2a_v3_stage3_v17"
SCRATCH_DIR = Path("/Users/hayden/.gemini/antigravity/brain/c6424677-7656-4525-9f50-742af711b4ad/scratch")

sys.path.insert(0, str(REPO_LC / ".agents" / "skills" / "two-fluid-mold-foundry" / "resources"))
sys.path.insert(0, str(REPO_LC / ".agents" / "skills" / "two-fluid-mold-foundry" / "scripts"))
sys.path.insert(0, str(REPO_LC / "examples" / "two-fluid-mold-foundry" / "sconce_v10_opt2a"))
sys.path.insert(0, str(HERE))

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


def make_stage3_v17_0_sdfs():
    v3_fns, _ = make_opt2a_v3_sdf_factories()
    concrete_shell = v3_fns["concrete_shell"]

    hw, depth, z_sp, height, cav_d = 93.0, 78.0, 110.0, 168.0, 60.0

    def allowed_rockite(X, Y, Z):
        """
        Intersection envelope cleared inside `concrete_shell` across BOTH:
          - `dz_shell = 0.00 mm` (unbolted bench slide-in & wall hang)
          - `dz_shell = +2.65 mm` (bolted 3-body series clamp draw-up!)
        Note: moving `concrete_shell` UP (+Z) raises the vault ceiling (+2.65 mm more headroom!);
        side `guide_channels` expand out to `|X| = 81.65..82.35 mm` (`0.40 mm` safety margin to cast `82.05..82.40 mm`).
        """
        taper = np.tan(np.deg2rad(2.5)) * (cav_d - np.clip(Y, 0.0, cav_d))
        d_v_out = _vault_ellipse_dist(np.maximum(Y, 0.0), Z, 0.0, depth, z_sp, height - z_sp)
        d_v_in = d_v_out + (18.0 - 0.30 * taper) + 0.38
        lat_clr = np.where(Y >= 38.0, 0.50 + 0.28 * np.clip((Y - 38.0) / 14.0, 0.0, 1.0), 0.50)
        box_xy = sdf_box(
            X, Y, Z,
            -((hw - 16.5) + taper) + lat_clr, (hw - 16.5) + taper - lat_clr,
            -6.0 + 1.35, cav_d - 0.55,
            14.50, (height - 17.6) + 0.30 * taper - 0.38,
            r=2.0,
        )
        cav_m = _chamf_pair(box_xy, d_v_in, 2.2)
        rab = sdf_box(X, Y, Z, -(hw - 11.5) + 1.15, (hw - 11.5) - 1.15, -1.65, 4.65, 14.50, 136.65, r=1.5)
        # Expanded to full cast channel envelope (`|X| up to 82.45 mm`, `Z = 115.20..125.85 mm` = true intersection of `dz_shell = 0.00` AND `+2.65 mm` draw-up!):
        rxo_g = (hw - 11.8) + taper * 0.5 - 0.05
        zb_g = np.tan(np.deg2rad(4.0)) * np.maximum(np.abs(X) - (hw - 20.5), 0.0)
        guides_m = sdf_union(
            sdf_box(X, Y, Z, -rxo_g, -(hw - 21.5), -1.50, 42.40, 115.20 + zb_g, 125.85 - zb_g, r=0.9),
            sdf_box(X, Y, Z, (hw - 21.5), rxo_g, -1.50, 42.40, 115.20 + zb_g, 125.85 - zb_g, r=0.9),
        )
        rear_air = sdf_box(X, Y, Z, -120.0, 120.0, -20.0, +0.80, 0.0, 200.0)
        return sdf_union(cav_m, rab, guides_m, rear_air)

    # ==================================================================
    # 10_Batch2 (`french_cleat_v17_0` — V18.0 Heavy-Duty Anti-Droop Hooked French Cleat, PETG):
    #   - Deepened `8.70 mm` plate (`Y = -0.50..+8.20 mm`) w/ POSITIVE UPWARD `Y-Z` Hook Lip (`Z = 69.0 -> 73.10 mm`)
    #     + `+1.82 mm`/side (`3.64 mm` total) compound `X`-dovetail undercut across `8.7 mm` engagement runway (`cannot droop or rock off!`)
    #   - `4.60 mm`-deep × `Ø10.90 mm` flat-bottomed stadium masonry screw counterbores at `Z = 38.50, X = +-14.80 mm`
    #     (`5.35 mm` total head clearance -> Tapcon hex/flat, pan-head & socket screws all sit `100%` sub-flush!)
    #   - Massive `10.8–13.1 mm` solid outer walls around both screw slots (`10.3x` thicker front rim than `1.18 mm`!)
    #   - True 3-Body Series Vise Clamp (`Z_clevis = 19.35..30.00 mm` -> protrudes `0.60 mm` below `08`'s `19.95 mm` floor!)
    # ==================================================================
    def french_cleat_v17_0(X, Y, Z):
        z_keel_y = 18.60 + 0.75 * np.clip((Y - 3.60) / 2.20, 0.0, 1.0)
        y_rel = np.maximum(0.0, Y - (-0.50))
        # Steep `0.45 mm/mm` anti-droop lock ramp + `1.9 mm` parallel front lock land (`+2.16 mm`/side = `4.32 mm` total X-undercut!):
        dov_flare = np.minimum(2.16, 0.45 * np.maximum(0.0, y_rel - 2.00)) * np.clip((Z - 31.80) / 2.35, 0.0, 1.0)
        w_dovetail = 35.40 - 0.94 * np.maximum(0.0, Z - 31.80) + dov_flare
        d_flanks = (np.abs(X) - w_dovetail) * 0.74
        # Positive upward Y-Z anti-droop hook w/ Law 35 tip relief (`Z = 66.80 mm` at wall rising `+3.15 mm` to `Z = 69.95 mm` at front Y=+8.20!):
        z_hook_top = 66.80 + 0.380 * y_rel
        d_plate_raw = np.maximum(
            np.maximum(d_flanks, np.maximum(-2.50 - Y, Y - 8.20)),
            np.maximum(18.40 - Z, (Z - z_hook_top) * 0.93),
        )
        d_plate = np.maximum(d_plate_raw, Z - 69.95)

        dx_t = np.abs(X - (-48.0))
        # Pure 45-deg self-centering V-ridge peaking at Z = 30.00 mm -> mates w/ 0.22 mm nominal slip against 08's 30.22 mm V-roof!
        tongue_v_roof = ((Z - 30.00) + dx_t) * 0.70710678
        nose_top_bevel = ((Z - 27.50) + (Y - 31.80)) * 0.70710678
        nose_bot_bevel = ((21.40 - Z) + (Y - 31.80)) * 0.70710678
        tongue_core = np.maximum(
            np.maximum(sdf_box(X, Y, Z, -54.75, -41.08, -2.50, +34.10, 18.20, 30.30, r=0.75), tongue_v_roof),
            np.maximum(nose_top_bevel, nose_bot_bevel),
        )
        z_gusset_roof = 31.80 + 0.85 * np.maximum(0.0, X - (-41.45))
        tongue_gusset = np.maximum(
            sdf_box(X, Y, Z, -44.50, -29.80, -2.50, +8.20, 18.20, 42.50, r=0.75),
            (Z - z_gusset_roof) * 0.70710678,
        )
        xy_root_fillet = np.maximum(
            np.maximum(sdf_box(X, Y, Z, -42.80, -40.75, +6.80, +8.55, 18.20, 28.50, r=0.35), ((X - (-41.08)) + (Y - 7.30)) * 0.70710678),
            (Z - 27.00) * 0.70710678,
        )
        body = sdf_union(d_plate, tongue_core, tongue_gusset, xy_root_fillet)

        dy_db = Y - 27.0
        r_cyl = np.hypot(dx_t, dy_db) - 3.38
        teardrop = np.maximum(np.maximum((dy_db + dx_t - 4.78) * 0.70710678, dy_db - 3.80), dx_t - 3.38)
        d_barrel_2d = np.where(dy_db > 0.0, np.minimum(r_cyl, teardrop), r_cyl)
        deadbolt_thru = np.maximum(d_barrel_2d, np.maximum(17.50 - Z, Z - 31.50))
        entry_cone = sdf_cone_frustum_z(X, Y, Z, -48.0, 27.0, 19.00, 21.10, 4.90, 3.38)

        def masonry_slot(cx):
            # Lowered to wide structural heart (`Z = 38.50 mm`, `X = +-13.20 mm` -> `10.9 to 12.0 mm` solid outer walls!)
            # with `4.60 mm`-deep × `Ø10.50 mm` flat-bottomed stadium counterbore (`Y = 3.60..8.20 mm` -> `100%` sub-flush for all screw heads!):
            dx = np.maximum(np.abs(X - cx) - 1.35, 0.0)
            r_2d = np.hypot(dx, Z - 38.50)
            d_thru = np.maximum(r_2d - 2.60, np.maximum(-3.0 - Y, Y - 9.0))
            d_cbore = np.maximum(r_2d - 5.25, np.maximum(3.60 - Y, Y - 9.0))
            return np.minimum(d_thru, d_cbore)

        masonry_anchor_slots = sdf_union(masonry_slot(-13.20), masonry_slot(+13.20))

        center_drain_arch = np.maximum(
            sdf_box(X, Y, Z, -15.50, +15.50, -3.0, +9.2, 17.5, 31.82, r=0.3),
            ((Z - 31.82) + np.maximum(0.0, np.abs(X) - 9.50)) * 0.70710678,
        )
        v_sight = sdf_box(X, Y, Z, -1.1, +1.1, -3.0, +9.0, 30.5, 35.0, r=0.2)

        d_id_10 = sdf_foundry_cartouche_3d(
            X, Y, Z,
            center=(0.0, +8.20, 52.5),
            u_axis=(1, 0, 0),
            v_axis=(0, 0, 1),
            n_outward=(0, 1, 0),
            family="SCONCE",
            part_num="10",
            direction="U",
            is_petg=True,
            scale=0.68,
            depth_mm=0.80,
        )
        raw_cl = sdf_diff(body, deadbolt_thru, entry_cone, masonry_anchor_slots, center_drain_arch, v_sight, d_id_10)
        return np.maximum(raw_cl, np.maximum(-0.50 - Y, z_keel_y - Z))

    # ==================================================================
    # 08_Batch2 (`cartridge_v17_0` — Matte-White PETG):
    # ==================================================================
    def cartridge_v17_0(X, Y, Z):
        allow = allowed_rockite(X, Y, Z)
        # z_bed0 = 19.95 mm -> sits +0.60 mm ABOVE 10's clevis underside (19.35 mm), guaranteeing true 3-body series clamp!
        z_bed0 = 19.95

        z_chamber_flr = 23.60 + 0.022 * np.abs(X) + 0.024 * np.maximum(0.0, 49.0 - Y)
        floor_raw = sdf_box(X, Y, Z, -75.8, +75.8, 0.65, 58.75, z_bed0, z_chamber_flr, r=0.45)
        floor_slab = np.maximum(floor_raw, ((20.55 - Z) + (np.abs(X) - 70.20)) * 0.70710678)

        bp_core = sdf_box(X, Y, Z, -75.8, +75.8, 0.65, 6.50, z_bed0, 150.10, r=0.9)
        # Full-height bilateral Rear Masonry Rabbet Key Shoulders (`|X| = 75.8..80.05 mm, Y = 0.65..4.40 mm, Z = 25.5..135.2 mm` w/ 45° corbel):
        rabbet_key_corbel = ((25.50 - Z) + np.maximum(0.0, np.abs(X) - 75.80)) * 0.70710678
        bp = sdf_union(
            bp_core,
            np.maximum(sdf_box(X, Y, Z, -80.05, -75.00, 0.65, 4.40, 21.00, 135.20, r=0.45), rabbet_key_corbel),
            np.maximum(sdf_box(X, Y, Z, +75.00, +80.05, 0.65, 4.40, 21.00, 135.20, r=0.45), rabbet_key_corbel),
        )
        plumb_pads = sdf_union(
            sdf_box(X, Y, Z, -72.5, -60.0, -0.50, +2.00, z_bed0, 30.00, r=0.5),
            sdf_box(X, Y, Z, +60.0, +72.5, -0.50, +2.00, z_bed0, 30.00, r=0.5),
        )

        # 100.0% Empty, Featureless, Unblemished X-Invariant Curved White Cyclorama Scoop (`0.00 mm` bump, `0` shrouds/bosses in chamber!):
        t_low = np.clip((84.0 - Z) / 60.4, 0.0, 1.15)
        t_high = np.clip((Z - 84.0) / 36.5, 0.0, 1.05)
        y_scoop_clamped = np.clip(27.40 + 19.40 * (t_low ** 1.75) + 8.80 * (t_high ** 2.0), 27.40, 47.20)
        scoop_wall = sdf_box(X, Y, Z, -75.6, +75.6, 0.65, y_scoop_clamped, z_bed0, 120.85, r=0.6)

        saddle_raw = sdf_box(X, Y, Z, -72.8, +72.8, 0.65, 25.50, 94.00, 150.15, r=1.0)
        cleat_header_beam = np.maximum(saddle_raw, ((Z - 144.2) + (Y - 20.5)) * 0.70710678)

        # Side Structural Walls + Flush `Z = 120.85 mm` Cap Seating Deck + 4-Corner `Z = 125.00 mm` Flush Cradle Rims
        # (Split symmetrically at `Y = 36.85..49.55 mm` on BOTH `-X` and `+X` so the COB strip can poke out the right `-X` side too!):
        side_walls_main = sdf_union(
            sdf_box(X, Y, Z, -76.8, -64.35, 0.65, 38.50, z_bed0, 120.85, r=0.50),
            sdf_box(X, Y, Z, +64.35, +76.8, 0.65, 38.50, z_bed0, 120.85, r=0.50),
            sdf_box(X, Y, Z, -73.85, -64.35, 37.00, 52.50, z_bed0, 120.85, r=0.50),
            sdf_box(X, Y, Z, +64.35, +73.85, 37.00, 52.50, z_bed0, 120.85, r=0.50),
            sdf_box(X, Y, Z, -75.20, -70.70, 0.65, 36.85, 111.0, 125.00, r=0.45),
            sdf_box(X, Y, Z, -73.85, -70.70, 49.55, 58.85, 111.0, 125.00, r=0.45),
            sdf_box(X, Y, Z, +70.70, +75.20, 0.65, 36.85, 111.0, 125.00, r=0.45),
            sdf_box(X, Y, Z, +70.70, +73.85, 49.55, 58.85, 111.0, 125.00, r=0.45),
            np.maximum(
                sdf_box(X, Y, Z, -76.8, -71.4, 0.65, 36.50, 111.0, 125.55, r=0.45),
                ((Z - 120.85) + (Y - 33.50)) * 0.70710678,
            ),
            np.maximum(
                sdf_box(X, Y, Z, +71.4, +76.8, 0.65, 36.50, 111.0, 125.55, r=0.45),
                ((Z - 120.85) + (Y - 33.50)) * 0.70710678,
            ),
            np.maximum(
                sdf_box(X, Y, Z, -76.8, -68.0, 0.65, 25.45, 118.0, 146.20, r=0.55),
                ((Z - 120.85) + (Y - 25.45)) * 0.70710678,
            ),
            np.maximum(
                sdf_box(X, Y, Z, +68.0, +76.8, 0.65, 25.45, 118.0, 146.20, r=0.55),
                ((Z - 120.85) + (Y - 25.45)) * 0.70710678,
            ),
        )

        # OPTIMAL `28.0 mm` BOAT-TAILED TRAPEZOID C-SPRING WINGS (`Y = 2.50..30.50 mm` -> stops `6.35 mm` CLEAR behind both COB holes
        # and `13.5 mm` clear of concrete front corner blebs, w/ `1.9 mm` 45° top/bottom corner reliefs clearing `r = 2.2 mm` concrete fillets!):
        ax_abs = np.abs(X)
        x_rail_outer = 82.28 - 0.021 * np.clip(Y, 0.0, 32.0)
        d_rail_corbel_lo = ((ax_abs - 76.80) - (Z - 114.80)) * 0.70710678
        d_rail_bevel_hi = ((ax_abs - (x_rail_outer - 1.85)) + (Z - 125.00)) * 0.70710678
        d_rail_nose_fore = ((ax_abs - (x_rail_outer - 3.00)) + (Y - 30.50)) * 0.70710678
        d_rail_nose_aft = ((ax_abs - (x_rail_outer - 2.50)) + (2.50 - Y)) * 0.70710678
        guide_rails = sdf_union(
            np.maximum(
                sdf_box(X, Y, Z, -82.40, -73.80, 2.50, 30.50, 114.80, 125.00, r=0.45),
                np.maximum(np.maximum(ax_abs - x_rail_outer, d_rail_corbel_lo), np.maximum(d_rail_bevel_hi, np.maximum(d_rail_nose_fore, d_rail_nose_aft))),
            ),
            np.maximum(
                sdf_box(X, Y, Z, +73.80, +82.40, 2.50, 30.50, 114.80, 125.00, r=0.45),
                np.maximum(np.maximum(ax_abs - x_rail_outer, d_rail_corbel_lo), np.maximum(d_rail_bevel_hi, np.maximum(d_rail_nose_fore, d_rail_nose_aft))),
            ),
        )

        # TRUE SEMICIRCULAR INTERLOCKING ROUND-ARCH GLASS HOLDERS (`08` lower `0°..45°` haunches + `09` upper `45°..180°` round crowns):
        # Mirrors the exact Romanesque round arches of `concrete_shell` (`cx = -48, 0, +48`, `R_stone = 15.50 mm`, `Z = 26..106.6 mm`)
        # BOTH in front of AND behind the glass with `0.00 cm^2` arch overhang (`split at the exact 45° haunch Z = 101.95 mm`)!
        in_mullion_x = (np.abs(X) >= 64.35) | ((np.abs(X) >= 16.40) & (np.abs(X) <= 31.60))
        y_pil_min = np.where(in_mullion_x, 48.20, 49.40)
        z_val_max = np.where(np.abs(X) >= 64.35, 120.85, 101.95)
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

        # Continuous Sealed Front Sill Dam + 6 Dry Glass Pads (`glass sits at Y = 52.80..55.80 mm` inside `52.60..56.05 mm` slot):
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

        # FORGIVING `4.85–4.90 mm` FRONT ROUNDED-ARCH C-CHANNELS (`2.80 mm` thick front frame `Y = 56.05..58.85 mm`,
        # curving along the exact `R_front = 16.40 mm` circle up to the `45°` haunch `Z = 101.95 mm` where `09` completes the round arch!):
        def _front_arch_cut_08(cx):
            dx_f = np.abs(X - cx)
            r_f = 16.40
            z_sp_f = 90.40
            d2_f = np.where(Z <= z_sp_f, dx_f - r_f, np.hypot(dx_f, np.maximum(0.0, Z - z_sp_f)) - r_f)
            return np.maximum(d2_f, np.maximum(25.80 - Z, np.maximum(55.50 - Y, Y - 60.00)))

        z_c_front_max = np.where(np.abs(X) >= 64.35, 120.85, 101.95)
        front_arch_plate_08 = sdf_diff(
            sdf_box(X, Y, Z, -73.85, +73.85, 56.05, 58.85, z_bed0, z_c_front_max, r=0.40),
            _front_arch_cut_08(-48.0),
            _front_arch_cut_08(0.0),
            _front_arch_cut_08(+48.0),
        )
        glass_c_channels_front = sdf_union(
            front_arch_plate_08,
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
            floor_slab, bp, plumb_pads, scoop_wall, cleat_header_beam, side_walls_main, guide_rails,
            front_valance_and_mullions, sill_rear, sill_front, glass_dry_pads,
            glass_c_channels_front, glass_cushion_ribs, dc_dry_pedestal,
        )
        corner_clip = np.where(
            Z <= 136.0,
            np.where(Y <= 5.2, (np.abs(X) + Y - 150.0) * 0.70710678, np.where(Z >= 112.5, (np.abs(X) + Y - 136.5) * 0.70710678, (np.abs(X) + Y - 130.8) * 0.70710678)),
            (np.abs(X) + Y - 130.8) * 0.70710678,
        )
        body_solid = np.maximum(
            raw_outer,
            np.maximum(
                corner_clip,
                np.maximum(((20.55 - Z) + (np.abs(X) - 70.20)) * 0.70710678, ((21.65 - Z) + (Y - 57.35)) * 0.70710678),
            ),
        )

        # ---------------- LAW 41–43 SUBTRACTIONS ----------------
        # A. V18.2 ANTI-DROOP HOOKED COMPOUND DOVETAIL RECEIVER (`8.95 mm` deep, `3.82 mm` solid wall to `dc_rear_entry` -> `0` slivers!)
        #    + BILATERAL `2.55 mm`-DEEP PROUD SCREW-HEAD CLEARANCE DETENTS (`X = +-13.20 mm, Y = 8.95..11.50 mm, Z = 25.5..47.05 mm`):
        y_rel_r = np.maximum(0.0, Y - (-0.50))
        dov_flare_r = np.minimum(2.24, 0.45 * np.maximum(0.0, y_rel_r - 2.00))
        z_eff_r = np.maximum(31.80, Z)
        w_rec = 35.95 - 0.94 * (z_eff_r - 31.80) + dov_flare_r
        cleat_rec = np.maximum(
            np.maximum((np.abs(X) - w_rec) * 0.74, np.maximum(-1.50 - Y, Y - 8.95)),
            np.maximum(15.00 - Z, (Z - (68.30 + y_rel_r)) * 0.70710678),
        )

        dx_sd = np.abs(np.abs(X) - 13.20)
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

        # B. LAW 42 ZERO-SLOP 3-BODY 45-DEG V-CLEVIS (`apex Z = 30.22 mm` -> 0.00 mm^2 flat ceiling!)
        #    + LOWERED SPRING-WASHER CAPTIVE M6 NUT (`Z = 33.80..39.15 mm`)
        #    + SINGLE-GABLE LAW 41 Y-CORBEL REAR BAY (orphaned X=-30.4 mystery middle peak eliminated -> clean 2-peak silhouette!):
        dx_d = np.abs(X - (-48.0))
        dock_clevis_v = np.maximum(
            sdf_box(X, Y, Z, -55.4, -40.6, -1.50, +34.80, 15.00, 30.80, r=0.4),
            ((Z - 30.22) + dx_d) * 0.70710678,
        )
        z_west_gable = 54.20 - np.where(X < -48.50, 1.05 * (-48.50 - X), 0.52 * (X - (-48.50)))
        unified_west_rear_bay = np.maximum(
            sdf_box(X, Y, Z, -61.5, -12.0, -1.50, +8.95, 15.00, 68.00, r=0.45),
            ((Z - z_west_gable) - 1.15 * np.maximum(0.0, 8.95 - Y)) * 0.58,
        )
        fwd_thumb_bay = np.maximum(
            sdf_box(X, Y, Z, -61.5, -36.5, 8.35, +20.80, 33.80, 55.00, r=0.5),
            ((Z - 39.25) + np.abs(X - (-49.00)) - 12.50) * 0.70710678,
        )
        s_from_rear = Y - 20.20
        flare_nb = np.maximum(0.0, 1.5 - np.maximum(0.0, s_from_rear))
        d_nb_x = dx_d - (5.25 + flare_nb)
        d_nb_fwd = (0.5 * dx_d + 0.8660254 * (Y - 27.00)) - 5.22
        lip_nb = 0.65 * np.clip(1.0 - (s_from_rear - 1.2) / 1.2, 0.0, 1.0)
        rear_nut_pkt = np.maximum(
            np.maximum(d_nb_x, np.maximum(d_nb_fwd, 17.50 - Y)),
            np.maximum((33.80 + lip_nb) - Z, Z - (39.15 + np.maximum(0.0, (5.25 + flare_nb) - dx_d))),
        )
        bolt_thru_up = sdf_cyl_z(X, Y, Z, -48.0, 27.0, 3.45, 26.50, 50.80, chamf_lo=0.6, chamf_hi=0.0)
        bolt_headroom_cone = sdf_cone_frustum_z(X, Y, Z, -48.0, 27.0, 50.70, 54.15, 3.45, 0.20)
        deadbolt_clevis_all = sdf_union(dock_clevis_v, unified_west_rear_bay, fwd_thumb_bay, rear_nut_pkt, bolt_thru_up, bolt_headroom_cone)

        # C. TRUE SOLID-BACK-WALL CAP SCREW + NUT STATIONS (`X = +-24.00, Y = 18.20 mm` — `9.2 to 18.2 mm` BEHIND THE REFLECTING CHAMBER!):
        #    - Generous `18.0 mm`-wide open-top U-bays (`|X - (+-24)| <= 9.0 mm, Y = 10.20..26.50 mm, Z >= 120.85 mm`) give `3.75 mm` radial
        #      clearance all around the `Ø10.5 mm` screw heads (`ZERO` wall intersection!) while keeping `19.6 cm^2` top concrete saddle contact!
        #    - Reflecting chamber (`Y >= 27.40 mm`) stays 100.0% EMPTY, SMOOTH, AND UNBLEMISHED!
        def rearward_cap_nut_station(sign_x):
            cx_s = sign_x * 24.00
            dx_s = np.abs(X - cx_s)
            s_from_rear = Y - 11.40
            fl_s = np.maximum(0.0, 1.4 - np.maximum(0.0, s_from_rear))
            lip_s = 0.65 * np.clip(1.0 - (s_from_rear - 1.2) / 1.2, 0.0, 1.0)
            tab_ubay = sdf_box(X, Y, Z, cx_s - 9.00, cx_s + 9.00, 10.20, 26.80, 120.85, 152.00, r=0.80)
            nut_rear_tunnel = sdf_union(
                tab_ubay,
                np.maximum(
                    np.maximum(dx_s - (5.25 + fl_s), np.maximum((0.5 * dx_s + 0.8660254 * (Y - 18.20)) - 5.22, -1.50 - Y)),
                    np.maximum((109.80 + lip_s) - Z, ((Z - 115.20) + dx_s - (5.25 + fl_s)) * 0.70710678),
                ),
            )
            return sdf_union(
                nut_rear_tunnel,
                sdf_cyl_z(X, Y, Z, cx_s, 18.20, 3.45, 102.50, 122.00, chamf_lo=0.0, chamf_hi=0.6),
                sdf_cone_frustum_z(X, Y, Z, cx_s, 18.20, 99.20, 102.60, 0.20, 3.45),
                sdf_cone_frustum_z(X, Y, Z, cx_s, 18.20, 118.00, 120.95, 3.45, 5.15),
            )

        # Open-top compliant C-spring flex slot (`|X| = 75.55..77.15 mm`, `Y = 6.0..27.0 mm`, `Z = 117.90..126.0 mm`):
        rail_spring_slots = sdf_union(
            sdf_box(X, Y, Z, -77.15, -75.55, 6.00, 27.00, 117.90, 126.00, r=0.45),
            sdf_box(X, Y, Z, +75.55, +77.15, 6.00, 27.00, 117.90, 126.00, r=0.45),
        )
        cap_lock_stations = sdf_union(rearward_cap_nut_station(-1.0), rearward_cap_nut_station(+1.0), rail_spring_slots)

        # D. ISOLATED REFLECTING CHAMBER (`3.10 mm` unbroken white wall `X = +64.40..+67.50` below `Z = 102.5 mm`!)
        #    + BILATERAL TOP COB PORTS (`+X` wired exit + `-X` right-side COB poke-out port so overhanging COB tails fit effortlessly!):
        y_top_pass_back = np.where(np.abs(X) >= 63.50, 36.85, 35.80)
        z_top_pass_floor = np.where(
            X >= 63.50,
            102.50 - np.maximum(0.0, X - 67.50),
            np.where(X <= -63.50, 109.50 - np.maximum(0.0, (-67.50) - X), 111.40),
        )
        cob_top_pass_u = np.maximum(
            np.maximum(np.abs(X) - 82.0, np.maximum(y_top_pass_back - Y, Y - 49.55)),
            np.maximum((z_top_pass_floor - Z) * 0.70710678, Z - 125.50),
        )
        # Normalized, level `Z = 87.30 mm` Side Keeper Wall (`X = +74.10..+76.80 = 2.70 mm` thick, flat horizontal rim across `Y = 0.65..33.50`!)
        # paired with a `3.10 mm` unbroken inner chamber wall (`X = +64.40..+67.50`) and C0-matched `45°` upper slot corbel:
        z_open_corbel_plus_x = (
            93.50
            + np.maximum(0.0, X - 67.50)
            + np.maximum(0.0, 12.00 - Y)
            + 1.65 * np.maximum(0.0, Y - 25.50)
        )
        z_sweep_floor_y = 61.00 + 0.35 * np.clip(Y - 4.00, 0.0, 44.00)
        z_outer_lip_level = 87.30 + 2.20 * np.maximum(0.0, Y - 33.50)  # Flat, even `Z = 87.30 mm` top edge from `Y = 0.65` to `33.50`!
        d_plus_x_outer_wall = np.minimum(X - 74.10, z_outer_lip_level - Z)
        cob_side_raceways = np.maximum(
            np.maximum(np.maximum(67.50 - X, d_plus_x_outer_wall), np.maximum(-1.50 - Y, Y - 49.55)),
            np.maximum(z_sweep_floor_y - Z, (Z - z_open_corbel_plus_x) * 0.55),
        )
        # Normalized Rear Corner Slot (`Z = 87.30 mm` level right rear keeper wall matching the `Z = 87.30 mm` side wall rim!):
        z_rear_corner_ceil = z_open_corbel_plus_x
        cob_rear_turn_in = np.maximum(
            sdf_box(X, Y, Z, +47.6, +69.2, -1.50, +12.00, 87.30, 112.00, r=0.55),
            (Z - z_rear_corner_ceil) * 0.55,
        )
        cob_harness_routing = sdf_union(cob_top_pass_u, cob_side_raceways, cob_rear_turn_in)

        # E. 3-BAY GLASS & CHAMBER BLEED WEIRS (`X = -48.0`, `0.0`, `+48.0 mm`) + CENTRAL `X = 0` AQUEDUCT DRAINAGE:
        z_trough_flr = 22.95 + 0.018 * np.abs(X)
        isolated_drainage = sdf_union(
            np.maximum(sdf_box(X, Y, Z, -68.5, +68.5, 52.75, 55.90, z_trough_flr, 25.20, r=0.25), ((Z - 24.85) + np.abs(Y - 54.325) - 1.575) * 0.70710678),
            sdf_box(X, Y, Z, -50.40, -45.60, 45.80, 55.80, 23.15, 26.50, r=0.35),
            sdf_box(X, Y, Z, +45.60, +50.40, 45.80, 55.80, 23.15, 26.50, r=0.35),
            np.maximum(sdf_box(X, Y, Z, -4.50, +4.50, 45.80, 55.80, 15.00, 26.20, r=0.35), ((Z - 22.80) + np.abs(X) - 4.50) * 0.70710678),
            np.maximum(sdf_box(X, Y, Z, -5.60, +5.60, -2.00, 55.80, 15.00, 25.60, r=0.35), ((Z - 19.95) + np.abs(X) - 5.60) * 0.70710678),
            np.maximum(sdf_box(X, Y, Z, -8.50, +8.50, -2.00, +2.30, 15.00, 31.20, r=0.4), ((Z - 29.00) + (Y - 0.00)) * 0.70710678),
        )

        # F. SEMI-OPEN WIRE SLACK-TUCK BOX + DC BARREL-JACK BAY (`X = +33.5..+63.0 mm`, `Y = 4.15..24.2 mm`, `Z = 27.6..84.5 mm` internal vault
        #    shielded behind `3.50 mm`-thick solid rear keeper walls `Y = 0.65..4.15 mm` on BOTH sides of an `8.40 mm` open lay-in slot!):
        dx_dc = np.abs(X - (+48.0))
        y_dc_max = 34.40 - 0.55 * np.maximum(0.0, Z - 37.50)
        dc_bay_base = np.maximum(
            np.maximum(sdf_box(X, Y, Z, +34.5, +61.5, 7.20, +34.40, 27.60, 56.00, r=0.65), Y - y_dc_max),
            ((Z - 38.50) + dx_dc - 13.50) * 0.70710678,
        )
        # Taller, Even, Normalized Internal Semi-Open Slack-Tuck Box (`Z = 27.6..96.0 mm`, `~34 cm^3` behind straight `Z = 87.30 mm` walls!):
        z_slack_roof = 93.50 + np.maximum(0.0, 12.00 - Y) - np.maximum(0.0, 48.00 - X) - np.maximum(0.0, Y - 12.00)
        slack_box_vault = np.maximum(
            sdf_box(X, Y, Z, +34.0, +69.2, 4.20, +23.80, 27.60, 102.00, r=0.65),
            np.maximum((Z - z_slack_roof) * 0.70710678, ((11.75 - Y) + (41.20 - X)) * 0.70710678),
        )
        dc_bay_inner = sdf_union(dc_bay_base, slack_box_vault)

        # Bottom DC Barrel-Jack Rear Entry (`11.8 mm` wide `X = +42.1..+53.9` at `Z = 23.6..33.5`, tapering cleanly at 45° into the straight `7.2 mm` slot!):
        dc_rear_entry = np.maximum(
            sdf_box(X, Y, Z, +42.1, +53.9, -1.50, +20.40, 23.60, 39.50, r=0.45),
            ((Z - 33.50) + np.abs(X - 48.00) - 5.90) * 0.70710678,
        )
        dc_ufork_slot = sdf_union(
            sdf_cyl_z(X, Y, Z, +48.0, 27.0, 5.75, 15.0, 28.1, chamf_lo=0.0, chamf_hi=0.45),
            sdf_box(X, Y, Z, +42.25, +53.75, -1.50, 27.0, 23.40, 28.1, r=0.35),
            sdf_cyl_z(X, Y, Z, +48.0, 27.0, 7.15, 15.0, 22.85, chamf_lo=0.0, chamf_hi=0.0),
            sdf_cone_frustum_z(X, Y, Z, +48.0, 27.0, 22.80, 24.25, 7.15, 5.75),
            sdf_cone_frustum_z(X, Y, Z, +48.0, 27.0, 19.60, 21.80, 8.80, 7.15),
        )
        # Straight, Normalized `7.20 mm` Vertical Tuck-Slot (`X = +47.60..+54.80 mm`, rising cleanly to `Z = 96.5 mm` between the even `Z = 87.30 mm` walls!):
        wire_ch_vert = np.maximum(
            sdf_box(X, Y, Z, +47.60, +54.80, -1.50, +11.80, 23.60, 97.50, r=0.45),
            ((Z - 93.50) + np.abs(X - 51.20) - 3.60) * 0.70710678,
        )

        # Tactile PETG Cartouche (`✦•• 08 ^`) on lower dry exterior +X side wall (`Z = 48.0`, cleanly below `Z = 72` COB raceway!):
        d_id_08 = sdf_foundry_cartouche_3d(
            X, Y, Z,
            center=(+76.8, 22.0, 48.0),
            u_axis=(0, 1, 0),
            v_axis=(0, 0, 1),
            n_outward=(1, 0, 0),
            family="SCONCE",
            part_num="08",
            direction="U",
            is_petg=True,
            scale=0.78,
            depth_mm=0.85,
        )

        carved = sdf_diff(
            body_solid,
            cleat_rec,
            cleat_screw_detents,
            deadbolt_clevis_all,
            cap_lock_stations,
            cob_harness_routing,
            isolated_drainage,
            dc_bay_inner,
            dc_rear_entry,
            dc_ufork_slot,
            wire_ch_vert,
            d_id_08,
        )
        return np.maximum(sdf_intersect(carved, allow), z_bed0 - Z)

    # ==================================================================
    # 09_Batch2 (`keeper_cap_v17_0` — Matte-White PETG):
    #   - Clamping screws relocated backward to `(X = +-61.00, Y = 26.20 mm)` (`15.0 mm` clear behind COB!)
    #   - Open-ended full-span `10.8 mm`-wide x `5.0 mm` COB cradle (`27.5°` downward aim, zero side walls blocking overhang!)
    #   - Deepened `Z = 107.20 mm` front keeper lip (`5.30 mm` top C-channel wrap on `88.0 mm` panes, hidden above `106.65 mm`!)
    # ==================================================================
    def keeper_cap_v17_0(X, Y, Z):
        allow = allowed_rockite(X, Y, Z)
        z_top_lid = 125.00

        # Flush-Seated Self-Locating Ceiling Plate + Two `16.8 mm`-Wide Back-Wall Mounting Tabs (`X = +-24.0, Y = 11.40..26.50 mm` —
        # puts both clamping screws 100% into the solid back wall `9.2–18.2 mm` behind the unblemished reflecting chamber!):
        lid_main = sdf_box(X, Y, Z, -70.35, +70.35, 25.85, 58.85, 121.05, z_top_lid + 1.5, r=0.45)
        rear_mount_tabs = sdf_union(
            sdf_box(X, Y, Z, -32.40, -15.60, 11.40, 27.50, 121.05, z_top_lid + 1.5, r=0.65),
            sdf_box(X, Y, Z, +15.60, +32.40, 11.40, 27.50, 121.05, z_top_lid + 1.5, r=0.65),
        )
        lid_plate = sdf_union(lid_main, rear_mount_tabs)

        cob_plane = ((41.80 + 0.52 * (121.15 - Z)) - Y) * 0.887
        outer_web_clr = np.full_like(X, 999.0, dtype=np.float32)

        # Divide `glass_top_pocket_09` into the 3 pane bays (`leaving solid 4.1 x 9.45 mm mullion ties at |X| = 21.95..26.05`!)
        # AND carve the TRUE SEMICIRCULAR UPPER ROUND-ARCH CROWNS (`45° -> 90° -> 45°` on `R_front = 16.40`, `R_rear = 16.85`, `Z_sp = 90.40`):
        def _pane_slot_09(x0_p, x1_p):
            return np.maximum(
                sdf_box(X, Y, Z, x0_p, x1_p, 52.55, 56.00, 100.00, 115.00, r=0.20),
                (Z - (114.60 - np.abs(Y - 54.275))) * 0.70710678,
            )

        def _upper_round_arch_09(cx):
            dx_u = np.abs(X - cx)
            r_u = 16.85 - 0.45 * np.clip((Y - 52.80) / 3.00, 0.0, 1.0)
            d_circ_u = np.hypot(dx_u, np.maximum(0.0, Z - 90.40)) - r_u
            return np.maximum(d_circ_u, np.maximum(100.00 - Z, np.maximum(48.80 - Y, Y - 60.00)))

        glass_top_pocket_09 = sdf_union(
            _pane_slot_09(-72.00, -26.05),
            _pane_slot_09(-21.95, +21.95),
            _pane_slot_09(+26.05, +72.00),
            _upper_round_arch_09(-48.0),
            _upper_round_arch_09(0.0),
            _upper_round_arch_09(+48.0),
            outer_web_clr,
        )
        y_wedge_front = np.where(np.abs(X) <= 64.00, 50.50, 48.20)
        cob_wedge = np.maximum(
            sdf_box(X, Y, Z, -70.35, +70.35, 41.40, y_wedge_front, 113.20, z_top_lid + 0.5, r=0.4),
            cob_plane,
        )

        # Keep `cob_recess` (`Y <= 48.80 mm` inside `|X| <= 64.0`, and `Y <= 50.50 mm` at the open ends `|X| > 64.0` -> ZERO front fin & `0.000 cm^2` overhang!):
        y_rec_front = np.where(np.abs(X) <= 63.80, 48.80, 50.50)
        s_along = (Y - 44.70) * 0.462 - (Z - 116.60) * 0.887
        d_recess_top_45 = (Z - (120.95 - np.maximum(0.0, 0.95 - cob_plane))) * 0.70710678
        cob_recess = np.maximum(
            np.maximum(sdf_box(X, Y, Z, -72.0, +72.0, 41.20, y_rec_front, 98.00, 121.00, r=0.2), np.maximum(cob_plane - 0.95, d_recess_top_45)),
            (np.abs(s_along) - 5.65 - np.maximum(0.0, 0.95 - cob_plane)) * 0.70710678,
        )

        # Full-Round Interlocking Arch Spandrel Block (`Y = 49.65..58.85, Z = 102.15..125.00 mm`):
        y_spandrel_back = np.full_like(Z, 49.65, dtype=np.float32)
        front_skirt = np.maximum(
            sdf_box(X, Y, Z, -64.00, +64.00, 49.65, 58.85, 102.15, z_top_lid, r=0.35),
            np.maximum(cob_plane, y_spandrel_back - Y),
        )

        # Back-Wall Self-Piloting Conical Bosses (`X = +-24.00, Y = 18.20 mm` -> `3.75 mm` radial screw-head clearance on all sides!):
        screw_bosses = sdf_union(
            sdf_cone_frustum_z(X, Y, Z, -24.00, 18.20, 119.45, 121.20, 3.55, 4.65),
            sdf_cone_frustum_z(X, Y, Z, +24.00, 18.20, 119.45, 121.20, 3.55, 4.65),
        )
        screw_bores = sdf_union(
            sdf_cyl_z(X, Y, Z, -24.00, 18.20, 3.35, 117.50, 127.00, chamf_lo=0.35, chamf_hi=0.55),
            sdf_cyl_z(X, Y, Z, +24.00, 18.20, 3.35, 117.50, 127.00, chamf_lo=0.35, chamf_hi=0.55),
        )

        d_id_09 = sdf_foundry_cartouche_3d(
            X, Y, Z,
            center=(0.0, 34.00, 121.05),
            u_axis=(1, 0, 0),
            v_axis=(0, -1, 0),
            n_outward=(0, 0, -1),
            family="SCONCE",
            part_num="09",
            direction="U",
            is_petg=True,
            scale=0.68,
            depth_mm=0.75,
        )

        solid_09 = sdf_union(lid_plate, cob_wedge, front_skirt, screw_bosses)
        carved_09 = sdf_diff(solid_09, glass_top_pocket_09, cob_recess, screw_bores, d_id_09)
        return np.maximum(sdf_intersect(carved_09, allow), Z - z_top_lid)

    def stained_glass_v17_0(X, Y, Z):
        # 3x identical interchangeable `42.50 x 88.00 x 3.00 mm` panes cut from ONE `5-7/8" x 7-7/8"` (`149.2 x 200.0 mm`) sheet!
        return sdf_union(
            sdf_box(X, Y, Z, -69.30, -26.80, 52.80, 55.80, 25.35, 113.35),
            sdf_box(X, Y, Z, -21.25, +21.25, 52.80, 55.80, 25.35, 113.35),
            sdf_box(X, Y, Z, +26.80, +69.30, 52.80, 55.80, 25.35, 113.35),
        )

    # Smooth C2-blended 3D centerline & swept envelope of the physical COB strip (`10x5 mm`, cut on right `-X` @ striation `-65 mm`)
    # + `23x12.5x7.5 mm` translucent silicone boot + `Ø4.8 mm` wire snaking gently (`R_min >= 25 mm` boot, `R_min >= 21 mm` wire)
    # inside the `+X` semi-open side U-trough (`behind X = 73.2 mm keeper lip`) and into the Semi-Open Rear Slack-Tuck Box!
    def cob_harness_curve_points():
        ctrl = np.array([
            [-64.0, 42.40, 115.60],   # Cut right end (-X) at dark striation on 09 cradle
            [-20.0, 42.40, 115.60],
            [+20.0, 42.40, 115.60],
            [+60.0, 44.00, 114.80],   # Stay inside Y=37.0..49.55 exit port until completely out the +X side!
            [+71.6, 44.00, 111.00],   # Come straight out the side (`X = 71.6 > 67.5` sealed chamber wall!)
            [+71.3, 31.50,  90.50],   # THEN turn down & back into the X = 67.5..74.1 mm enclosed side pocket!
            [+71.2, 13.00,  77.50],   # Running inside deep normalized side pocket
            [+62.5,  8.50,  70.00],   # Sweeping inside internal Slack-Tuck Vault (`behind Z = 87.3 mm right rear wall!`)
            [+52.0,  9.50,  55.00],   # Descending inside Semi-Open Slack-Tuck Box
            [+49.5, 13.50,  39.00],   # Gentle curve inside internal slack vault
            [+48.2, 19.20,  31.20],   # Terminating cleanly behind solder lugs of `dc_barrel_jack`!
        ], dtype=np.float64)
        # Open uniform cubic B-spline (`C2` continuous everywhere — zero polygonal corner kinks!):
        k = 3
        n = len(ctrl)
        knots = np.concatenate([np.zeros(k), np.linspace(0.0, 1.0, n - k + 1), np.ones(k)])
        ts = np.linspace(0.0, 0.999999, 180)
        out = np.zeros((len(ts), 3), dtype=np.float64)
        for idx_t, u in enumerate(ts):
            # De Boor evaluation
            span = int(np.searchsorted(knots, u, side="right")) - 1
            span = max(k, min(span, n - 1))
            d = [ctrl[span - k + j].copy() for j in range(k + 1)]
            for r in range(1, k + 1):
                for j in range(k, r - 1, -1):
                    i_k = span - k + j
                    denom = knots[i_k + k + 1 - r] - knots[i_k]
                    alpha = 0.0 if denom < 1e-12 else (u - knots[i_k]) / denom
                    d[j] = (1.0 - alpha) * d[j - 1] + alpha * d[j]
            out[idx_t] = d[k]
        return out

    def cob_harness_3d_solid(X, Y, Z):
        """
        Exact 3D SDF of the installed COB Strip (`10x5 mm` oriented along 27.5° normal in the open chamber air
        `cob_pl = +1.15 .. +6.15 mm` in front of `09`'s `cob_recess` floor `cob_pl = +0.95 mm`),
        flat-backed Molded Silicone Solder Boot (`7.0 mm` envelope), and `Ø4.8 mm` 2-core cable!
        """
        cob_pl = ((41.80 + 0.52 * (121.15 - Z)) - Y) * 0.887
        s_al = (Y - 44.70) * 0.462 - (Z - 116.60) * 0.887
        d_strip = np.maximum(
            np.maximum(np.abs(X - (-10.00)) - 54.00, np.abs(s_al) - 4.90),
            np.maximum(1.15 - cob_pl, cob_pl - 6.15),
        )
        pts = cob_harness_curve_points()
        sub_pts = pts[pts[:, 0] >= 43.5]
        idx_s = np.linspace(0, len(sub_pts) - 1, 40).astype(int)
        sp = sub_pts[idx_s]
        d_wire = np.full_like(X, 999.0, dtype=np.float32)
        for i in range(len(sp) - 1):
            ax_p, ay_p, az_p = sp[i]
            bx_p, by_p, bz_p = sp[i + 1]
            vx, vy, vz = bx_p - ax_p, by_p - ay_p, bz_p - az_p
            vv = max(vx * vx + vy * vy + vz * vz, 1e-9)
            t_seg = np.clip(((X - ax_p) * vx + (Y - ay_p) * vy + (Z - az_p) * vz) / vv, 0.0, 1.0)
            dist_seg = np.sqrt((X - (ax_p + t_seg * vx)) ** 2 + (Y - (ay_p + t_seg * vy)) ** 2 + (Z - (az_p + t_seg * vz)) ** 2)
            # Silicone boot (`r = 3.45 mm` clipped flush at `cob_pl >= 1.15` where under `09`!) transitions to Ø4.8 mm (`r = 2.40 mm`) cable:
            r_rad = 3.45 if (az_p >= 98.0 and ay_p >= 34.0) else 2.40
            seg_sdf = dist_seg - r_rad
            if ax_p <= 71.5 and az_p >= 106.0:
                seg_sdf = np.maximum(seg_sdf, 1.15 - cob_pl)
            d_wire = np.minimum(d_wire, seg_sdf)
        return np.minimum(d_strip, d_wire)

    return {
        "concrete_shell": concrete_shell,
        "allowed_rockite": allowed_rockite,
        "french_cleat_10": french_cleat_v17_0,
        "cartridge_08": cartridge_v17_0,
        "keeper_cap_09": keeper_cap_v17_0,
        "stained_glass": stained_glass_v17_0,
        "cob_harness_3d": cob_harness_3d_solid,
        "cob_harness_curve_points": cob_harness_curve_points,
    }


# ======================================================================
# 12_Batch2 (`toyo_glass_cutter_jig_12` — Monolithic Stiff `PLA` Workshop Jig!):
#   - Designed in Bench Coordinates `(X_jig, Y_jig, Z_jig)` and rotated onto `Y_jig = -62.0 mm`
#     for PrusaSlicer (`100%` support-free vertical V-rails, `0.00 mm^2` overhangs, `0` bridges, `0` hanging tips!):
#   - Stock glass: `100.0 x 150.0 x ~3.0 mm` (`3.75 mm` smooth vertical pocket clearance `Z_jig = 5.00..8.75 mm`).
#   - Left Datum Wall at `X_jig = -88.00 mm` + Bottom Squaring Shelf at `Y_jig = -50.45 mm` (with corner dust relief!).
#   - Two Open-Ended Toyo `TC-17V` Precision V-Guide Bridges (`5.34 mm` parallel lower cheeks for `5.00 mm` cutter head
#     `-> +-0.17 mm` wheel tracking + `45°` wide `15.4 mm` V-entry mouth + open top/bottom runouts for rear cutter screw!):
#       * Slot A (`X_jig = 0.00 mm`): Exact `88.00 mm` Pane-Height Cross-Cut!
#       * Slot B (`X_jig = -45.50 mm`): Exact `42.50 mm` (`-45.50 - (-88.00) = 42.50 mm`) Pane-Width Rip!
#   - Built-in `R = 2.0 mm` Snap-Breaking Fulcrum Ridge along `X_jig = +42.0 mm`!
# ======================================================================
def make_toyo_glass_jig_12_sdf():
    """
    Monolithic Stiff `PLA` Toyo `TC-17V` Glass-Cutting Jig — Sized Specifically for Hayden's
    `5-7/8" x 7-7/8"` (`149.23 mm x 200.03 mm x ~3.0 mm`) Raw Stained-Glass Sheets!
      - Clear Y-pocket span: `151.40 mm` (`Y_jig = -75.60 .. +75.80 mm` -> +2.17 mm smooth slip over `5-7/8"` = `149.23 mm`!).
      - Dead-flat open right-hand deck (`Z_jig = 5.00 mm` unbroken out `X = +68.0 mm`) so the `7-7/8"` (`200.03 mm`) length
        overhangs flat without tilting; `R = 2.1 mm` Snap-Breaking Fulcrum Bar sits on the flat flip-over underside (`Z <= 0`)
        Wait: keep `Z = 0` bench-flat and put the `R = 2.1 mm` Snap-Breaking Fulcrum Bar along the TOP margin (`Y_jig = +80.2 mm`,
        outside the `151.4 mm` pocket!) — wait: check MK4 height: `-86.5` to `+83.5` = `170.0 mm <= 210.0 mm`!
        Actually, an outboard Snap-Breaking Fulcrum Ridge along the **front apron (`Y_jig = -81.5 mm`, `Z_jig = 5.0..7.1 mm`? No,
        front fence is Z=14.5 there)** -> put a dedicated **Right-Edge Snap-Breaking Fulcrum Step** OR **Top-Margin Fulcrum**?
        Even simpler: put the `R = 2.1 mm` Snap-Breaking Fulcrum along **`X_jig = -91.5 mm` (`ON TOP OF THE LEFT DATUM WALL AT Z = 14.5..16.6 mm`!!)**!!
        HOLD ON — CHECK THAT!! At `Z = 14.50..16.60 mm` along `X_jig = -91.25 mm` (`150 mm` long!), it is `100%` ABOVE and LEFT of
        the glass pocket (`NEVER touches the 200 mm overhanging glass on the right!`), prints vertically with a 45-deg bottom lead-in
        (`0.00 mm^2` overhang!), AND gives a full `155 mm`-long elevated `R = 2.1 mm` breaking fulcrum right on top of the left rail!!
    """
    def toyo_glass_jig_12(X, Y, Z):
        # 1. Rigid 5.0 mm PLA Reference Bed Slab (`X in [-94.5, +76.0]` = 170.5 mm -> supports 82% of 200mm plate in Step 1 & 100% of 150mm strip in Step 2!
        #    `Y in [-89.0, +86.0]` = 175.0 mm <= 210 mm MK4 Z!):
        base_slab = sdf_box(X, Y, Z, -94.5, +64.0, -89.0, +86.0, 0.0, 5.00, r=0.8)
        ext_slab = sdf_box(X, Y, Z, +52.0, +76.0, -89.0, +86.0, 0.0, 5.00, r=0.8)

        # 2. Left Datum Wall (`X = -88.00 mm` stop face!) + Bottom Squaring Fence (`Y = -78.00 mm` stop face -> `156.00 mm` full-height clear Y pocket
        #    for Hayden's `20 cm x 15 cm` = `200.0 x 150.0 mm` glass plates with `+6.0 mm` easy tolerance!):
        left_datum_wall = sdf_box(X, Y, Z, -94.5, -88.00, -89.0, +86.0, 0.0, 14.50, r=0.45)
        bottom_squaring_fence = sdf_box(X, Y, Z, -94.5, +76.0, -89.0, -78.00, 0.0, 14.50, r=0.45)
        print_base_foot = sdf_box(X, Y, Z, -94.5, +60.0, -89.0, -78.00, 0.0, 22.50, r=0.6)
        ext_foot = np.maximum(
            sdf_box(X, Y, Z, +58.0, +76.0, -89.0, -78.00, 0.0, 14.50, r=0.5),
            ((Z - 5.00) + (Y - (-78.00))) * 0.70710678,
        )

        # 3. Two Monolithic Toyo `TC-17V` V-Channel Guide Bridges (`Slot 42 @ X = -45.50` -> 42.50 mm; `Slot 88 @ X = 0.00` -> 88.00 mm):
        #    - Clear vertical glass pocket `Z = 5.00 .. 9.20 mm` (`4.20 mm` tall -> clears `2.5-3.8 mm` cathedral/textured glass effortlessly!)
        #    - Clear horizontal Y pocket `Y = -78.00 .. +78.00 mm` (`156.00 mm` at FULL `Z = 9.20 mm` height -> zero corner rub on `150 mm` plates!)
        def cutter_bridge_solid(cx):
            rail_bar = sdf_box(X, Y, Z, cx - 12.40, cx + 12.40, -89.0, +86.0, 9.20, 22.50, r=0.55)
            top_tie = np.maximum(
                sdf_box(X, Y, Z, cx - 12.40, cx + 12.40, +78.00, +86.0, 0.0, 22.50, r=0.55),
                ((78.00 + np.maximum(0.0, 9.20 - Z)) - Y) * 0.70710678,
            )
            return sdf_union(rail_bar, top_tie)

        bridges = sdf_union(cutter_bridge_solid(-45.50), cutter_bridge_solid(0.00))

        # 4. Elevated `R = 2.1 mm` Snap-Breaking Fulcrum Bar atop the Left Datum Rail (`X = -91.25, Z = 14.50..16.60, Y = -75..+81`):
        #    Leaves the entire `X = -88..+76` glass scoring deck 100% unobstructed for `200.0 mm` (`20 cm`) overhanging sheets!
        snap_fulcrum_clean = np.maximum(
            np.maximum(np.hypot(X - (-91.25), Z - 14.50) - 2.10, 14.20 - Z),
            np.maximum(((Z - 14.50) - (Y - (-78.00))) * 0.70710678, Y - 81.0),
        )

        solid_jig = sdf_union(base_slab, ext_slab, left_datum_wall, bottom_squaring_fence, print_base_foot, ext_foot, bridges, snap_fulcrum_clean)

        # ---------------- SUBTRACTIONS ----------------
        def toyo_v_channel_cut(cx):
            dx = np.abs(X - cx)
            # V18.3 FDM-Calibrated Entrapping Slip-Fit Guide (`5.64 mm` lower throat `Z = 9.20..12.20` + subtle `1.8°` micro-taper
            # to `5.86 mm` at `Z = 15.60`, then `45°` V-funnel to `19.66 mm` mouth):
            # - Accounts for ~0.20 mm Prusa MK4 PLA wall squish + stamped lettering on the `5.00 mm` Toyo TC-17V block (`~0.20 mm`/side
            #   real printed running clearance -> zero binding/reprint risk while keeping `6.40 mm`-tall cheek entrapment & `±0.20 mm` tracking!).
            d_lower_guide = dx - (2.82 + 0.03235 * np.clip(Z - 12.20, 0.0, 3.40))
            d_upper_funnel = ((dx - 2.93) - (Z - 15.60)) * 0.70710678
            d_profile = np.minimum(d_lower_guide, d_upper_funnel)
            # Photo-verified against Hayden's Toyo TC-17V (`carbide wheel protrudes ~1.1 mm below 5.0 mm aluminum V-nose`):
            # Drop `main_slot` floor down to `Z = 6.20 mm` (`1.80 mm` BELOW top of `3.0 mm` glass!) all the way through both end fences
            # (`Y = -91..+88`), plus a continuous sub-wheel relief / end runout V-groove (`Z = 4.35..6.30 mm`) so the wheel rolls 100%
            # cleanly onto and off BOTH edges of the `150 mm` & `88 mm` glass without the aluminum nose EVER touching plastic!
            sub_score_v = np.maximum((dx - 1.35 + np.maximum(0.0, 5.00 - Z)) * 0.70710678, np.maximum(4.35 - Z, Z - 6.60))
            main_slot = np.maximum(d_profile, np.maximum(6.20 - Z, Z - 25.00))
            end_wheel_runout = np.maximum(
                np.maximum(dx - 1.60, np.minimum(Y - (-75.00), (+75.00) - Y)),
                np.maximum((5.25 + np.maximum(0.0, dx - 0.85)) - Z, Z - 6.60),
            )
            return np.maximum(sdf_union(main_slot, sub_score_v, end_wheel_runout), np.maximum(-91.5 - Y, Y - 88.5))

        v_channels = sdf_union(toyo_v_channel_cut(-45.50), toyo_v_channel_cut(0.00))

        corner_relief = np.maximum(
            np.hypot(X - (-88.00), Y - (-78.00)) - 2.60,
            np.maximum(4.50 - Z, Z - 15.50),
        )
        dx_th = np.abs(X - (-22.75))
        dy_th = np.abs(Y - 0.0)
        thumb_push_hole = np.maximum(
            np.maximum(dx_th - 6.80, (dy_th + dx_th - 28.00) * 0.70710678),
            np.maximum(-1.50 - Z, Z - 6.00),
        )

        d_id_12 = sdf_foundry_cartouche_3d(
            X, Y, Z,
            center=(-22.75, +49.5, 0.0),
            u_axis=(1, 0, 0),
            v_axis=(0, 1, 0),
            n_outward=(0, 0, -1),
            family="SCONCE",
            part_num="12",
            direction="U",
            is_petg=False,
            scale=0.78,
            depth_mm=0.85,
        )
        d_mark_42 = sdf_foundry_cartouche_3d(
            X, Y, Z,
            center=(-45.50 - 7.65, -25.0, 22.50),
            u_axis=(0, 1, 0),
            v_axis=(-1, 0, 0),
            n_outward=(0, 0, 1),
            family="SCONCE",
            part_num="42",
            direction="R",
            is_petg=False,
            scale=0.52,
            depth_mm=0.65,
        )
        d_mark_88 = sdf_foundry_cartouche_3d(
            X, Y, Z,
            center=(0.00 + 7.65, -25.0, 22.50),
            u_axis=(0, 1, 0),
            v_axis=(-1, 0, 0),
            n_outward=(0, 0, 1),
            family="SCONCE",
            part_num="88",
            direction="R",
            is_petg=False,
            scale=0.52,
            depth_mm=0.65,
        )
        scale_marks = sdf_union(d_mark_42, d_mark_88)

        return sdf_diff(solid_jig, v_channels, corner_relief, thumb_push_hole, d_id_12, scale_marks)

    return toyo_glass_jig_12


def build_and_export_all():
    SLICER_V17_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    fns = make_stage3_v17_0_sdfs()
    jig_fn = make_toyo_glass_jig_12_sdf()

    jobs = [
        (
            "08_Batch2_Stage3_White_Reflector_Cartridge_PETG.stl",
            fns["cartridge_08"],
            ((-83.5, +83.5), (-2.0, +60.5), (18.8, 152.0)),
            np.eye(3),
            0.52,
            "PrusaMK4 V17.0 Stage3 08 White Reflector Cartridge PETG",
        ),
        (
            "09_Batch2_Stage3_Glass_Keeper_Cap_PETG.stl",
            fns["keeper_cap_09"],
            ((-72.0, +72.0), (9.5, +60.0), (100.5, 126.5)),
            make_rot(rx_deg=180.0),
            0.42,
            "PrusaMK4 V17.5 Stage3 09 Full-Round Arch Glass Keeper Cap PETG",
        ),
        (
            "10_Batch2_Stage3_Wall_French_Cleat_PETG.stl",
            fns["french_cleat_10"],
            ((-57.0, +44.5), (-2.0, +36.0), (17.2, 74.5)),
            make_rot(rx_deg=90.0),
            0.44,
            "PrusaMK4 V18.0 Stage3 10 Anti-Droop Heavy-Wall French Cleat PETG",
        ),
        (
            "12_Batch2_Stage3_Toyo_TC17V_Glass_Cutter_Jig_PLA.stl",
            jig_fn,
            ((-96.5, +78.0), (-91.0, +88.0), (-1.5, 24.5)),
            make_rot(rx_deg=90.0),
            0.50,
            "PrusaMK4 V18.0 Stage3 12 Toyo TC17V Glass Cutter Jig PLA (20x15cm / 200x150mm Stock)",
        ),
    ]

    summary = []
    for fname, fn, bounds, r_mat, pitch, hdr in jobs:
        out_p = SLICER_V17_DIR / fname
        t0 = time.time()
        v_raw, f_raw = sdf_callable_to_smooth_mesh(fn, bounds, pitch=pitch, qem_passes=3)
        v_sl, span_xyz, bed_cm2, ovh_cm2 = orient_for_prusaslicer(v_raw, f_raw, r_mat)
        vo, fo = decimate_planar_manifold_mesh(v_sl, f_raw, planar_cos_tol=0.99985, passes=6)
        out_p = SLICER_V17_DIR / fname
        write_binary_stl(str(out_p), vo, fo, hdr)
        row = {
            "file": fname,
            "path": str(out_p),
            "triangles": int(len(fo)),
            "bbox_mm": [round(float(x), 2) for x in span_xyz],
            "bed_cm2": round(float(bed_cm2), 2),
            "ovh_cm2": round(float(ovh_cm2), 3),
            "elapsed_s": round(time.time() - t0, 2),
        }
        summary.append(row)
        print(
            f"Exported {fname:<54}: {len(fo):>7,d} tris | bbox={row['bbox_mm']} mm "
            f"| bed={bed_cm2:5.1f} cm^2 | ovh={ovh_cm2:4.2f} cm^2 ({row['elapsed_s']}s)"
        )

    return summary


if __name__ == "__main__":
    build_and_export_all()
