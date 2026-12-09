#!/usr/bin/env python3
"""
Medieval Stone Joinery & York Minster Stereotomy — Assemblies 07 to 12:
  07_tas_de_charge_springer       (4 parts)
  08_rib_vault_boss_severies      (4 parts)
  09_bar_tracery_saddle_glazing   (4 parts)
  10_flying_buttress_pinnacle     (4 parts)
  11_gargoyle_parapet_hydraulics  (4 parts)
  12_york_minster_bay_synthesis   (6 parts)

All shared joints enforce Complementary Zero-Gap Twin-Cut Stereotomy (`c = 0.35 mm`).
"""

import numpy as np
from sdf_primitives import (
    CLEARANCE,
    PartSpec,
    AssemblySpec,
    smin,
    sdf_box,
    sdf_cyl_x,
    sdf_cyl_y,
    sdf_cyl_z,
    sdf_union,
    sdf_intersect,
    sdf_diff,
    sdf_plane,
    sdf_capsule,
    sdf_ellipsoid,
    sdf_torus_y,
    sdf_octagonal_prism_z,
    sdf_diamond_prism_z,
    sdf_gable_coping_x,
    sdf_pointed_arch_xz,
    sdf_pointed_arch_yz,
    sdf_york_rose_relief_z,
    twin_cut_pos,
    twin_cut_neg,
)


# ==============================================================================
# 07. CLUSTERED 4-SHAFT GOTHIC PIER CAPITAL & 3-COURSE TAS-DE-CHARGE SPRINGER
# ==============================================================================
def build_07_tas_de_charge_springer() -> AssemblySpec:
    c = CLEARANCE

    def single_rib_arch(X, Y, Z, azim_deg: float):
        # Rib radiates forward (-Y) rotated by azim_deg around Z axis from (X=0, Y=2)
        th = np.deg2rad(azim_deg)
        sn, cs = float(np.sin(th)), float(np.cos(th))
        # u = forward radial distance along rib plan, v = lateral offset across rib
        u = -X * sn - (Y - 4.0) * cs
        v = X * cs - (Y - 4.0) * sn

        # Pointed arch curve: center at u = 152, z = 46; intrados R_in = 142, extrados R_out = 164
        r_arc = np.hypot(152.0 - u, np.maximum(Z - 46.0, 0.0))
        # Inside rib radial band: r_arc between 140 (extrados/wall side) and 160 (intrados nose)
        # Wait: at Z=46, u_intrados = 10 -> 152 - 10 = 142; as Z rises to 144, 152 - u = sqrt(142^2 - 98^2) = 102.7 -> u = 49.3!
        # Extrados (behind intrados, smaller u): R_ext = 164 -> at Z=46, u_ext = -12!
        d_rad_in = 142.0 - r_arc   # <=0 when r_arc >= 142 (i.e. u <= 152 - sqrt(142^2 - dz^2))
        d_rad_out = r_arc - 166.0  # <=0 when r_arc <= 166
        d_web = np.maximum(np.maximum(d_rad_in, d_rad_out), np.abs(v) - 10.5)

        # Molded Gothic roll-and-fillet nose along the intrados (r_arc ~ 142)
        d_roll = np.hypot(r_arc - 142.5, v) - 6.8
        d_fillet = np.maximum(np.abs(r_arc - 137.0) - 2.2, np.abs(v) - 3.2)
        rib = np.minimum(d_web, np.minimum(d_roll, d_fillet))
        return np.maximum(rib, 46.0 - Z)

    def tas_ribs_and_tail(X, Y, Z):
        r0 = single_rib_arch(X, Y, Z, 0.0)
        r_l = single_rib_arch(X, Y, Z, -42.0)
        r_r = single_rib_arch(X, Y, Z, 42.0)
        r_wl = single_rib_arch(X, Y, Z, -76.0)
        r_wr = single_rib_arch(X, Y, Z, 76.0)
        ribs = smin(r0, smin(r_l, r_r, 2.2), 2.2)
        ribs = smin(ribs, np.minimum(r_wl, r_wr), 2.0)
        # Embedded horizontal wall-bonding tail (Y in [6, 56])
        wall_tail = sdf_box(X, Y, Z, -58.0, 58.0, 6.0, 56.0, 46.0, 146.0, r=1.0)
        return np.minimum(ribs, wall_tail)

    def j_bed_tabled(X, Y, Z, z_level: float):
        d_rect = np.maximum(np.abs(X) - 30.0, np.abs(Y - 24.0) - 16.0)
        z_surf = z_level + np.clip(-d_rect, 0.0, 5.0)
        return (Z - z_surf) * 0.70710678

    def sdf_pier_capital(X, Y, Z):
        # Clustered 4-shaft responder + rear wall pier + flared bell capital + octagonal abacus
        wall_base = sdf_box(X, Y, Z, -58.0, 58.0, 6.0, 56.0, 0.0, 52.0, r=1.0)
        core_shaft = sdf_octagonal_prism_z(X, Y, Z, 0.0, -2.0, 18.0, 0.0, 26.0, r=0.8)
        s_front = sdf_cyl_z(X, Y, Z, 0.0, -16.0, 8.5, 0.0, 26.0)
        s_left = sdf_cyl_z(X, Y, Z, -16.0, -2.0, 8.0, 0.0, 26.0)
        s_right = sdf_cyl_z(X, Y, Z, 16.0, -2.0, 8.0, 0.0, 26.0)
        shafts = sdf_union(core_shaft, s_front, s_left, s_right)
        # Necking ring at Z=25..28
        neck = sdf_octagonal_prism_z(X, Y, Z, 0.0, -4.0, 24.5, 24.5, 28.0, r=1.2)
        # Flared Gothic bell capital (Z=28..40) expanding from R=21 to R=31
        t_cap = np.clip((Z - 28.0) / 12.0, 0.0, 1.0)
        r_bell = 21.0 + 10.5 * (t_cap ** 0.85)
        bell = np.maximum(np.hypot(X, (Y + 4.0) * 1.05) - r_bell, np.maximum(28.0 - Z, Z - 40.5))
        # Molded octagonal abacus (Z=40..46)
        abacus = sdf_octagonal_prism_z(X, Y, Z, 0.0, -4.0, 33.5, 40.0, 48.0, r=1.0)
        cap_all = sdf_union(wall_base, shafts, neck, bell, abacus)
        return twin_cut_pos(cap_all, j_bed_tabled(X, Y, Z, 46.0), c)

    def sdf_tas_1(X, Y, Z):
        base = tas_ribs_and_tail(X, Y, Z)
        d = twin_cut_neg(base, j_bed_tabled(X, Y, Z, 46.0), c)
        d = twin_cut_pos(d, j_bed_tabled(X, Y, Z, 78.0), c)
        return np.maximum(d, sdf_box(X, Y, Z, -62.0, 62.0, -58.0, 56.0, 44.0, 85.0, r=0.6))

    def sdf_tas_2(X, Y, Z):
        base = tas_ribs_and_tail(X, Y, Z)
        d = twin_cut_neg(base, j_bed_tabled(X, Y, Z, 78.0), c)
        d = twin_cut_pos(d, j_bed_tabled(X, Y, Z, 110.0), c)
        return np.maximum(d, sdf_box(X, Y, Z, -62.0, 62.0, -58.0, 56.0, 76.0, 117.0, r=0.6))

    def sdf_tas_3_skewback(X, Y, Z):
        base = tas_ribs_and_tail(X, Y, Z)
        d = twin_cut_neg(base, j_bed_tabled(X, Y, Z, 110.0), c)
        # Front ribs terminate at an inclined radial skewback plane (sommier) while wall tail stays horizontal at Z=144!
        skew_plane = sdf_plane(X, Y, Z, 0.0, -0.46, 0.888, 0.888 * 144.0 - 0.46 * 4.0)
        top_cut = np.maximum(Z - 144.0, np.minimum(skew_plane, 6.0 - Y))
        d = np.maximum(d, top_cut)
        # Square dowel mortises on the skewback face for upper independent voussoirs
        m_c = sdf_capsule(X, Y, Z, 0.0, -34.0, 120.0, 0.0, -42.0, 136.0, 4.2, 4.2)
        m_l = sdf_capsule(X, Y, Z, -24.0, -22.0, 122.0, -30.0, -28.0, 138.0, 4.0, 4.0)
        m_r = sdf_capsule(X, Y, Z, 24.0, -22.0, 122.0, 30.0, -28.0, 138.0, 4.0, 4.0)
        d = sdf_diff(d, m_c, m_l, m_r)
        return np.maximum(d, sdf_box(X, Y, Z, -62.0, 62.0, -58.0, 56.0, 108.0, 146.0, r=0.6))

    return AssemblySpec(
        assembly_id="07_tas_de_charge_springer",
        number=7,
        title="Clustered 4-Shaft Gothic Pier Capital & 3-Course Horizontal Tas-de-Charge Springer",
        short_title="Tas-de-Charge Springer",
        category="Vault Springing Stereotomy",
        historical_note=(
            "Lower vault courses ('tas-de-charge') are laid on horizontal cantilevered beds tailed into the wall, "
            "carving 5 emerging ribs out of single blocks before transitioning to radial skewback beds ('sommier')."
        ),
        camera_azim_deg=-36.0,
        camera_elev_deg=23.0,
        parts=[
            PartSpec(
                part_id="01_clustered_pier_capital",
                name="Clustered Gothic Pier & Abacus",
                material="limestone_dressed",
                sdf_fn=sdf_pier_capital,
                bounds=((-60.0, 60.0), (-39.0, 58.0), (-2.0, 53.0)),
                explode_vec=(0.0, 0.0, -24.0),
                pitch=0.68,
            ),
            PartSpec(
                part_id="02_tas_course_1_plinth",
                name="Tas-de-Charge Course I (Fused Base)",
                material="limestone_ashlar_alt",
                sdf_fn=sdf_tas_1,
                bounds=((-60.0, 60.0), (-38.0, 58.0), (45.0, 85.0)),
                explode_vec=(0.0, 0.0, 18.0),
                pitch=0.66,
            ),
            PartSpec(
                part_id="03_tas_course_2_corbel",
                name="Tas-de-Charge Course II (Diverging)",
                material="limestone_dressed",
                sdf_fn=sdf_tas_2,
                bounds=((-60.0, 60.0), (-48.0, 58.0), (77.0, 117.0)),
                explode_vec=(0.0, 0.0, 36.0),
                pitch=0.66,
            ),
            PartSpec(
                part_id="04_tas_course_3_skewback",
                name="Tas-de-Charge Course III (Sommier)",
                material="limestone_ashlar_alt",
                sdf_fn=sdf_tas_3_skewback,
                bounds=((-60.0, 60.0), (-58.0, 58.0), (109.0, 146.0)),
                explode_vec=(0.0, 0.0, 54.0),
                pitch=0.66,
            ),
        ],
    )


# ==============================================================================
# 08. 4 REBATED POINTED-ARCH RIB VOUSSOIRS, 4 SEVERIES & YORK-ROSE KEYSTONE BOSS
# ==============================================================================
def build_08_rib_vault_boss_severies() -> AssemblySpec:
    c = CLEARANCE

    def diag_rib_solid(u_along, v_perp, Z):
        """
        Pointed diagonal rib along horizontal coordinate u_along, transverse v_perp:
        - Lower molded soffit body: |v_perp| <= 11.5 mm, z in [z_in, z_in + 10.5] + soffit roll
        - Upper rebated spine:      |v_perp| <= 5.2 mm,  z in [z_in + 10.5, z_in + 19.5]
        Creates crisp 6.3 mm x 9.0 mm L-shaped severy rebates ('feuillures') on both upper flanks!
        """
        au = np.abs(u_along)
        # Pointed two-centered arch: center at u = -16, z = -22, R_in = 108
        r_arc = np.hypot(au + 16.0, Z + 22.0)
        # Intrados at r_arc = 108 (at u=0, z_in = -22 + sqrt(108^2 - 16^2) = 84.8 mm; at u=82, z_in = 24.4 mm)
        d_in = 108.0 - r_arc
        d_mid = r_arc - 118.5
        d_top = r_arc - 127.5

        lower_cheek = np.maximum(np.maximum(d_in, d_mid), np.abs(v_perp) - 11.5)
        soffit_roll = np.hypot(r_arc - 108.2, v_perp) - 5.4
        upper_spine = np.maximum(np.maximum(117.5 - r_arc, d_top), np.abs(v_perp) - 5.2)

        rib = np.minimum(np.minimum(lower_cheek, soffit_roll), upper_spine)
        return np.maximum(rib, np.maximum(au - 86.0, 12.0 - Z))

    def j_boss_wedge_u(u_coord, Z):
        # Downward-converging keystone wedge plane at |u| = 25 + 0.25*(Z - 85): wider at top so boss drops in from +Z!
        u_lim = 25.0 + 0.26 * (Z - 85.0)
        return (np.abs(u_coord) - u_lim) * 0.94

    def phi_ribs_1(X, Y, Z):
        u1 = (X + Y) * 0.70710678
        v1 = (X - Y) * 0.70710678
        return diag_rib_solid(u1, v1, Z)

    def phi_ribs_2(X, Y, Z):
        u2 = (X - Y) * 0.70710678
        v2 = (X + Y) * 0.70710678
        return diag_rib_solid(u2, v2, Z)

    def phi_boss_raw(X, Y, Z):
        u1 = (X + Y) * 0.70710678
        v1 = (X - Y) * 0.70710678
        arm1 = np.maximum(diag_rib_solid(u1, v1, Z), j_boss_wedge_u(u1, Z))
        arm2 = np.maximum(diag_rib_solid(v1, u1, Z), j_boss_wedge_u(v1, Z))
        # Central circular carved boss medallion + extrados key block
        r_xy = np.hypot(X, Y)
        drum = np.maximum(r_xy - 19.5, np.maximum(79.5 - Z, Z - 105.0))
        rose = sdf_york_rose_relief_z(X, Y, Z, 0.0, 0.0, z_face=80.0, R_outer=17.5, depth=5.2, sign_z=-1.0)
        return sdf_union(arm1, arm2, drum, rose)

    def sdf_ribs_ne_sw(X, Y, Z):
        u1 = (X + Y) * 0.70710678
        d = twin_cut_neg(phi_ribs_1(X, Y, Z), j_boss_wedge_u(u1, Z), c)
        return twin_cut_neg(d, phi_boss_raw(X, Y, Z), c)

    def sdf_ribs_nw_se(X, Y, Z):
        u2 = (X - Y) * 0.70710678
        d = twin_cut_neg(phi_ribs_2(X, Y, Z), j_boss_wedge_u(u2, Z), c)
        d = twin_cut_neg(d, phi_boss_raw(X, Y, Z), c)
        # Ensure strict separation from ribs_1 just in case outside boss zone
        return twin_cut_neg(d, phi_ribs_1(X, Y, Z), c)

    def sdf_york_rose_boss(X, Y, Z):
        return phi_boss_raw(X, Y, Z) + c

    def sdf_severy_webs(X, Y, Z):
        # 4 curved English Gothic severy webs resting directly inside the L-shaped rib rebates!
        u1 = (X + Y) * 0.70710678
        u2 = (X - Y) * 0.70710678
        # Match vault dome height to the rib rebate shelf (r_arc = 118.5 along diagonals, arching slightly to ridges)
        r_dom = np.maximum(np.abs(u1), np.abs(u2))
        z_shelf = -22.0 + np.sqrt(np.maximum(118.5 ** 2 - (r_dom + 16.0) ** 2, 25.0))
        # Subtle upward ploughshare crowning along cardinal ridges (X=0 or Y=0)
        crown_lift = 4.5 * (1.0 - (np.minimum(np.abs(u1), np.abs(u2)) / np.maximum(r_dom, 8.0)) ** 2)
        z_bot = z_shelf + crown_lift * np.clip((r_dom - 18.0) / 40.0, 0.0, 1.0)
        z_top = z_bot + 7.8

        shell = np.maximum(z_bot - Z, Z - z_top)
        # Trim to square bay |X|<=62, |Y|<=62 AND stop outside central spine (|u1|>=6, |u2|>=6) so the 4 severies
        # sit cleanly in the 4 rebates as 4 crisp vault compartments!
        bay_box = np.maximum(np.abs(X) - 61.0, np.abs(Y) - 61.0)
        # Keep severy webs >= 5.9 mm clear of BOTH diagonal rib spines (|u1|>=5.9 AND |u2|>=5.9)
        gap_diag = np.maximum(5.9 - np.abs(u1), 5.9 - np.abs(u2))
        d = np.maximum(shell, np.maximum(bay_box, gap_diag))
        # Twin-cut seat into both rib pairs and the central boss!
        d = twin_cut_neg(d, phi_ribs_1(X, Y, Z), c)
        d = twin_cut_neg(d, phi_ribs_2(X, Y, Z), c)
        d = twin_cut_neg(d, phi_boss_raw(X, Y, Z), c)
        return d

    return AssemblySpec(
        assembly_id="08_rib_vault_boss_severies",
        number=8,
        title="4 Rebated Pointed-Arch Rib Voussoirs, 4 Curved Severies & York-Rose Keystone Boss",
        short_title="Rib Vault & York-Rose Boss",
        category="Ribbed Vault & Boss Stereotomy",
        historical_note=(
            "Molded pointed-arch diagonal ribs feature L-shaped upper rebates ('feuillures') carrying the curved "
            "stone severy webs, wedged into compression at the apex by a cruciform carved York-Rose keystone boss."
        ),
        camera_azim_deg=-38.0,
        camera_elev_deg=32.0,
        parts=[
            PartSpec(
                part_id="01_rebated_ribs_ne_sw",
                name="NE–SW Rebated Diagonal Rib Voussoirs",
                material="limestone_dressed",
                sdf_fn=sdf_ribs_ne_sw,
                bounds=((-68.0, 68.0), (-68.0, 68.0), (10.0, 102.0)),
                explode_vec=(0.0, 0.0, -20.0),
                pitch=0.72,
            ),
            PartSpec(
                part_id="02_rebated_ribs_nw_se",
                name="NW–SE Rebated Diagonal Rib Voussoirs",
                material="limestone_dressed",
                sdf_fn=sdf_ribs_nw_se,
                bounds=((-68.0, 68.0), (-68.0, 68.0), (10.0, 102.0)),
                explode_vec=(0.0, 0.0, -12.0),
                pitch=0.72,
            ),
            PartSpec(
                part_id="03_york_rose_keystone_boss",
                name="Cruciform York-Rose Keystone Boss",
                material="limestone_ashlar_alt",
                sdf_fn=sdf_york_rose_boss,
                bounds=((-32.0, 32.0), (-32.0, 32.0), (72.0, 107.0)),
                explode_vec=(0.0, 0.0, 16.0),
                pitch=0.46,
            ),
            PartSpec(
                part_id="04_curved_severy_webs",
                name="Four Curved Gothic Severy Webs",
                material="limestone_warm_dark",
                sdf_fn=sdf_severy_webs,
                bounds=((-63.0, 63.0), (-63.0, 63.0), (34.0, 106.0)),
                explode_vec=(0.0, 0.0, 42.0),
                pitch=0.70,
            ),
        ],
    )


# ==============================================================================
# 09. GOTHIC MULLIONS, HEART OF YORKSHIRE BAR TRACERY, DOWELS & IRON SADDLE BAR
# ==============================================================================
def build_09_bar_tracery_saddle_glazing() -> AssemblySpec:
    c = CLEARANCE

    def glazing_groove_slot(X, Y, Z):
        # Continuous 4.6 mm wide glazing groove along the window mid-plane Y = 0
        return sdf_box(X, Y, Z, -52.0, 52.0, -2.3, 2.3, 20.0, 166.0, r=0.2)

    def molded_mullion_section_2d(dx, dy, half_wx=7.5, half_wy=15.0):
        # Double-chamfered Gothic mullion section in XY
        d_rect = np.maximum(np.abs(dx) - half_wx, np.abs(dy) - half_wy)
        d_ch = (np.abs(dx) * 1.15 + np.abs(dy) * 0.72) - 14.2
        return np.maximum(d_rect, d_ch)

    def phi_copper_dowels(X, Y, Z):
        d_l = sdf_diamond_prism_z(X, Y, Z, -53.0, 0.0, 4.6, 84.0, 112.0, r=0.5)
        d_c = sdf_diamond_prism_z(X, Y, Z, 0.0, 0.0, 4.4, 84.0, 112.0, r=0.5)
        d_r = sdf_diamond_prism_z(X, Y, Z, 53.0, 0.0, 4.6, 84.0, 112.0, r=0.5)
        return sdf_union(d_l, d_c, d_r)

    def phi_saddle_bar_raw(X, Y, Z, y_back_ext=22.0):
        # Forged horizontal iron wind saddle bar behind glazing plane (Y = +13..+19), cranked around central mullion
        bar_l = sdf_box(X, Y, Z, -54.0, -9.0, 11.5, 17.0, 57.0, 63.0, r=1.0)
        bar_r = sdf_box(X, Y, Z, 9.0, 54.0, 11.5, 17.0, 57.0, 63.0, r=1.0)
        # Central U-saddle loop wrapping behind the central mullion
        loop_back = sdf_box(X, Y, Z, -11.5, 11.5, 15.5, y_back_ext, 57.0, 63.0, r=1.0)
        loop_l = sdf_box(X, Y, Z, -11.5, -6.5, 11.5, y_back_ext, 57.0, 63.0, r=1.0)
        loop_r = sdf_box(X, Y, Z, 6.5, 11.5, 11.5, y_back_ext, 57.0, 63.0, r=1.0)
        # Jamb socket tangs at X = +/- 54
        tang_l = sdf_box(X, Y, Z, -56.0, -45.0, 7.0, y_back_ext, 57.0, 63.0, r=1.0)
        tang_r = sdf_box(X, Y, Z, 45.0, 56.0, 7.0, y_back_ext, 57.0, 63.0, r=1.0)
        return sdf_union(bar_l, bar_r, loop_back, loop_l, loop_r, tang_l, tang_r)

    def sdf_sill_and_mullions(X, Y, Z):
        # Weathered sloped sill (Z=0..24)
        sill_box = sdf_box(X, Y, Z, -66.0, 66.0, -24.0, 22.0, 0.0, 24.0, r=0.9)
        weath = sdf_plane(X, Y, Z, 0.0, -0.34, 0.94, 0.94 * 24.0 - 0.34 * (-4.0))
        sill = np.maximum(sill_box, np.maximum(weath, Z - 24.0))

        # Left jamb, central mullion, right jamb (Z=20..98)
        z_band = np.maximum(20.0 - Z, Z - 98.0)
        jamb_l = np.maximum(sdf_box(X, Y, Z, -62.0, -45.0, -20.0, 20.0, 20.0, 98.0, r=0.8), (X + 45.0 + np.abs(Y) * 0.35 - 3.5))
        jamb_r = np.maximum(sdf_box(X, Y, Z, 45.0, 62.0, -20.0, 20.0, 20.0, 98.0, r=0.8), (-X + 45.0 + np.abs(Y) * 0.35 - 3.5))
        mull_c = np.maximum(molded_mullion_section_2d(X, Y, 7.8, 15.0), z_band)

        base = sdf_union(sill, jamb_l, jamb_r, mull_c)
        # Glazing grooves inside both lights (X in [-47, -6] and [6, 47])
        gg_l = sdf_box(X, Y, Z, -47.5, -5.5, -2.3, 2.3, 21.5, 100.0, r=0.2)
        gg_r = sdf_box(X, Y, Z, 5.5, 47.5, -2.3, 2.3, 21.5, 100.0, r=0.2)
        d = sdf_diff(base, gg_l, gg_r)
        d = twin_cut_pos(d, Z - 98.0, c)
        d = twin_cut_neg(d, phi_copper_dowels(X, Y, Z), c)
        # Open-rear saddle bar sockets so saddle bar slides out cleanly along +Y
        d = twin_cut_neg(d, phi_saddle_bar_raw(X, Y, Z, y_back_ext=26.0), c)
        return d

    def sdf_dowels(X, Y, Z):
        return phi_copper_dowels(X, Y, Z) + c

    def sdf_saddle_bar(X, Y, Z):
        return phi_saddle_bar_raw(X, Y, Z, y_back_ext=21.0) + c

    def tracery_bar_ring(d_curve_2d, Y, half_t=4.6, half_wy=13.5):
        # Turns a 2D curve distance into a chamfered Gothic tracery bar in 3D
        dc = np.abs(d_curve_2d) - half_t
        dy = np.abs(Y) - half_wy
        ch = (np.abs(d_curve_2d) * 1.05 + np.abs(Y) * 0.65) - 11.2
        return np.maximum(np.maximum(dc, dy), ch)

    def sdf_tracery_head(X, Y, Z):
        # Outer pointed Gothic hood & jamb arch (Z=98..174, springing at Z=98, half_span=62 -> apex ~ 174)
        outer_arch = sdf_pointed_arch_xz(X, Y, Z, 0.0, 62.0, 98.0, 98.0, 76.0, -20.0, 20.0)
        inner_void = sdf_pointed_arch_xz(X, Y, Z, 0.0, 45.0, 95.0, 98.0, 62.0, -24.0, 24.0)
        arch_frame = sdf_diff(outer_arch, inner_void)

        # Twin lower pointed sub-lancet arches (centers at X = -22.5 and +22.5, springing Z=98, rise=30)
        d_sub_l = sdf_pointed_arch_xz(X, Y, Z, -22.5, 22.5, 96.0, 98.0, 30.0, -30.0, 30.0)
        d_sub_r = sdf_pointed_arch_xz(X, Y, Z, 22.5, 22.5, 96.0, 98.0, 30.0, -30.0, 30.0)
        bar_sub_l = tracery_bar_ring(d_sub_l, Y, half_t=4.4, half_wy=14.0)
        bar_sub_r = tracery_bar_ring(d_sub_r, Y, half_t=4.4, half_wy=14.0)

        # Flowing 'Heart of Yorkshire' central heart bar-tracery (Z=120..158):
        # Parametric implicit heart curve in (x_h, z_h):
        xh = X / 23.0
        zh = (Z - 137.0) / 18.5
        # Classic heart implicit: (xh^2 + zh^2 - 1)^3 - xh^2 * zh^3 = 0, normalized to approximate mm distance
        f_heart = (xh * xh + (zh - 0.35 * np.sqrt(np.abs(xh) + 0.04)) ** 2) - 0.82
        d_heart_mm = f_heart * 14.5
        bar_heart = tracery_bar_ring(d_heart_mm, Y, half_t=4.3, half_wy=13.5)

        # Internal Gothic trefoil/quatrefoil cusps ('redents') inside the Heart & sub-lancets
        cusp_1 = sdf_cyl_y(X, Y, Z, -11.0, 140.0, 4.2, -11.0, 11.0)
        cusp_2 = sdf_cyl_y(X, Y, Z, 11.0, 140.0, 4.2, -11.0, 11.0)
        cusp_3 = sdf_cyl_y(X, Y, Z, 0.0, 127.0, 4.2, -11.0, 11.0)
        cusp_sl = sdf_cyl_y(X, Y, Z, -22.5, 118.0, 4.0, -11.0, 11.0)
        cusp_sr = sdf_cyl_y(X, Y, Z, 22.5, 118.0, 4.0, -11.0, 11.0)
        cusps = sdf_union(cusp_1, cusp_2, cusp_3, cusp_sl, cusp_sr)

        bars_inside = np.maximum(sdf_union(bar_sub_l, bar_sub_r, bar_heart, cusps), outer_arch)
        head = np.minimum(arch_frame, bars_inside)
        head = twin_cut_neg(head, Z - 98.0, c)
        head = twin_cut_neg(head, phi_copper_dowels(X, Y, Z), c)
        # Glazing groove slot along Y=0 inside open tracery lights (stopping 6 mm clear of outer extrados)
        gg_mask = sdf_pointed_arch_xz(X, Y, Z, 0.0, 48.0, 99.0, 99.0, 65.0, -2.2, 2.2)
        head = sdf_diff(head, gg_mask)
        return head

    return AssemblySpec(
        assembly_id="09_bar_tracery_saddle_glazing",
        number=9,
        title="Gothic Molded Mullions, Heart of Yorkshire Bar Tracery, Copper Dowels & Saddle Bar",
        short_title="Bar Tracery & Saddle Bar",
        category="Fenestration & Bar Tracery",
        historical_note=(
            "Inspired by York Minster's 1338 Great West Window: slender chamfered mullions with glazing grooves "
            "are pinned by non-rusting copper dowels and braced against wind load by a cranked iron saddle bar."
        ),
        camera_azim_deg=-32.0,
        camera_elev_deg=20.0,
        parts=[
            PartSpec(
                part_id="01_sill_and_mullion_jambs",
                name="Weathered Sill, Jambs & Molded Mullion",
                material="limestone_dressed",
                sdf_fn=sdf_sill_and_mullions,
                bounds=((-68.0, 68.0), (-26.0, 24.0), (-2.0, 100.0)),
                explode_vec=(0.0, 0.0, -22.0),
                pitch=0.66,
            ),
            PartSpec(
                part_id="02_copper_joint_dowels",
                name="Non-Corroding Copper Joint Dowels",
                material="cast_bronze",
                sdf_fn=sdf_dowels,
                bounds=((-60.0, 60.0), (-8.0, 8.0), (82.0, 114.0)),
                explode_vec=(0.0, 0.0, 20.0),
                pitch=0.42,
            ),
            PartSpec(
                part_id="03_iron_wind_saddle_bar",
                name="Cranked Wrought-Iron Saddle Bar",
                material="forged_iron",
                sdf_fn=sdf_saddle_bar,
                bounds=((-58.0, 58.0), (5.0, 23.0), (55.0, 65.0)),
                explode_vec=(0.0, 28.0, 0.0),
                pitch=0.42,
            ),
            PartSpec(
                part_id="04_heart_of_yorkshire_tracery_head",
                name="Cusped Heart of Yorkshire Tracery Head",
                material="limestone_ashlar_alt",
                sdf_fn=sdf_tracery_head,
                bounds=((-64.0, 64.0), (-22.0, 22.0), (96.0, 176.0)),
                explode_vec=(0.0, 0.0, 44.0),
                pitch=0.64,
            ),
        ],
    )


# ==============================================================================
# 10. CLERESTORY WALL PIER, STEPPED BUTTRESS, INCLINED FLYER & CROCKETED PINNACLE
# ==============================================================================
def build_10_flying_buttress_pinnacle() -> AssemblySpec:
    c = CLEARANCE

    def phi_flyer_raw(X, Y, Z):
        # Inclined flying buttress spanning from Outer Buttress (X=+28, Z~88) up to Clerestory (X=-36, Z~126)
        # Top sloped coping plane: Z_top(X) = 108.0 - 0.56 * X (at X=-36 -> 128.2; at X=+28 -> 92.3)
        z_top = 109.0 - 0.56 * X
        d_top = (Z - z_top) * 0.872
        # Curved arch intrados below: circle centered at (X=+18, Z=22), R = 96 -> at X=+28, Z_in=117? Wait:
        # Let circle center be (X=+26, Z=8), R_in = 74 -> at X=+28, Z_in = 8 + 74 = 82; at X=-36 (dx=-62),
        # sqrt(74^2 - 62^2) = sqrt(5476 - 3844) = 40.4 -> Z_in = 48.4? Let's place circle center perpendicular
        # to the chord (-36, 114) -> (+28, 78): chord midpoint=(-4, 96), chord len=73.4; center at (+18, +57),
        # R_in = 65 -> at (-36, 114): hypot(-54, 57) = 78.5! Let's check exact circle through (-36, 113) and (+28, 77):
        # Midpoint M = (-4, 95), dir = (64, -36), perp_down = (-36, -64)/73.43 = (-0.490, -0.8715).
        # Let center C = M + 68.0 * perp_down = (-37.3, 35.7), then R_in = hypot(68.0, 36.71) = 77.28!
        # Check: at (-36, 113): hypot(1.3, 77.3) = 77.31! At (+28, 77): hypot(65.3, 41.3) = 77.26!
        # Midspan (-4, Z_mid): (-4 - -37.3)=33.3 -> Z_mid = 35.7 + sqrt(77.28^2 - 33.3^2) = 35.7 + 69.7 = 105.4,
        # while z_top(-4) = 109 + 2.24 = 111.2 -> wait, 111.2 - 105.4 = 5.8 mm! Raise z_top by +7 mm so waist is 13 mm thick!
        z_top_strong = 116.5 - 0.56 * X
        d_top_s = (Z - z_top_strong) * 0.872
        r_intrados = np.hypot(X + 37.3, Z - 35.7)
        d_intrados = 77.3 - r_intrados

        # Main flyer arch web (|Y| <= 11.5) + overhanging weathered top coping cap (|Y| <= 14.5 near z_top)
        web = np.maximum(np.maximum(d_top_s, d_intrados), np.abs(Y) - 11.5)
        cap = np.maximum(
            np.maximum((Z - (z_top_strong + 3.8)) * 0.872, (z_top_strong - 3.2 - Z) * 0.872),
            np.abs(Y) - 14.2,
        )
        raw = np.minimum(web, cap)
        # True masonry skewback seats: wider toward +Z so flyer rests on inclined ledges & lifts cleanly along +Z!
        end_hi = (-39.0 - X) * 0.88 - (Z - 126.0) * 0.47
        end_lo = (X - 31.0) * 0.88 - (Z - 88.0) * 0.47
        box_lim = np.maximum(np.maximum(-43.0 - X, X - 35.0), 76.0 - Z)
        return np.maximum(raw, np.maximum(box_lim, np.maximum(end_hi, end_lo)))

    def phi_pinnacle_tenon(X, Y, Z):
        return sdf_box(X, Y, Z, 38.0, 54.0, -8.0, 8.0, 108.0, 124.0, r=1.0)

    def crocketed_spire_solid(X, Y, Z, cx, cy, z_base, z_tip, half_w_base=13.5):
        # Gabled tabernacle base (z_base .. z_base + 18) + tapered octagonal spire + 12 leaf crockets + finial
        tab = sdf_box(X, Y, Z, cx - half_w_base, cx + half_w_base, cy - half_w_base, cy + half_w_base, z_base, z_base + 18.0, r=0.8)
        # Tapered octagonal spire
        h_sp = float(z_tip - (z_base + 16.0) - 6.0)
        t_sp = np.clip((Z - (z_base + 16.0)) / max(h_sp, 1.0), 0.0, 1.0)
        r_sp = (half_w_base - 1.0) * (1.0 - 0.78 * t_sp)
        ax, ay = np.abs(X - cx), np.abs(Y - cy)
        d_oct = np.maximum(np.maximum(ax, ay), (ax + ay) * 0.70710678) - r_sp
        spire = np.maximum(d_oct * 0.92, np.maximum((z_base + 16.0) - Z, Z - (z_tip - 5.0)))

        # 3 tiers of Gothic leaf crockets ('crochets') projecting from the 4 cardinal/diagonal arrises
        crockets = np.full_like(X, 1e4, dtype=np.float32)
        for k_tier, frac in enumerate([0.22, 0.50, 0.76]):
            zc = (z_base + 16.0) + frac * h_sp
            rc = (half_w_base - 1.0) * (1.0 - 0.78 * frac)
            sz = 3.2 - 0.55 * k_tier
            c1 = sdf_capsule(X, Y, Z, cx + rc * 0.8, cy, zc - 2.0, cx + rc + 3.2, cy, zc + 2.6, sz, sz * 0.65)
            c2 = sdf_capsule(X, Y, Z, cx - rc * 0.8, cy, zc - 2.0, cx - rc - 3.2, cy, zc + 2.6, sz, sz * 0.65)
            c3 = sdf_capsule(X, Y, Z, cx, cy + rc * 0.8, zc - 2.0, cx, cy + rc + 3.2, zc + 2.6, sz, sz * 0.65)
            c4 = sdf_capsule(X, Y, Z, cx, cy - rc * 0.8, zc - 2.0, cx, cy - rc - 3.2, zc + 2.6, sz, sz * 0.65)
            crockets = np.minimum(crockets, sdf_union(c1, c2, c3, c4))

        # Cruciform poppyhead finial ('fleuron') at apex
        fin_stem = sdf_cyl_z(X, Y, Z, cx, cy, 3.0, z_tip - 8.0, z_tip)
        fin_bud_x = sdf_capsule(X, Y, Z, cx - 5.2, cy, z_tip - 4.2, cx + 5.2, cy, z_tip - 4.2, 2.4, 2.4)
        fin_bud_y = sdf_capsule(X, Y, Z, cx, cy - 5.2, z_tip - 4.2, cx, cy + 5.2, z_tip - 4.2, 2.4, 2.4)
        return smin(sdf_union(tab, spire, fin_stem, fin_bud_x, fin_bud_y), crockets, 1.2)

    def sdf_clerestory_pier(X, Y, Z):
        wall = sdf_box(X, Y, Z, -72.0, -36.0, -34.0, 34.0, 0.0, 154.0, r=0.9)
        # Twin interior vault-springer corbels on the solid flanking bay piers (|Y| in [19, 33])
        ay = np.abs(Y)
        corbel = sdf_box(X, ay, Z, -77.5, -70.0, 19.0, 33.0, 92.0, 132.0, r=1.2)
        corbel_slope = sdf_plane(X, Y, Z, -0.78, 0.0, -0.62, -0.78 * (-72.0) - 0.62 * 94.0)
        corbel = np.maximum(corbel, corbel_slope)
        # Top cornice & parapet molding (notched flush over |Y|<=15 flyer seat so flyer drops vertically!)
        cornice_raw = sdf_box(X, Y, Z, -74.0, -33.0, -35.0, 35.0, 140.0, 154.0, r=0.9)
        flyer_chute = sdf_box(X, Y, Z, -44.0, -30.0, -15.0, 15.0, 120.0, 158.0, r=0.0)
        cornice = sdf_diff(cornice_raw, flyer_chute)
        # Pointed Gothic clerestory window opening cleanly between the flanking corbel piers
        win = sdf_pointed_arch_yz(X, Y, Z, 0.0, 15.0, 46.0, 102.0, 26.0, -76.0, -30.0)
        d = sdf_union(sdf_diff(wall, win), corbel, cornice)
        return twin_cut_neg(d, phi_flyer_raw(X, Y, Z), c)

    def sdf_exterior_buttress(X, Y, Z):
        # 3-tier stepped exterior buttress with sloped Gothic weatherings ('glacis')
        s1 = sdf_box(X, Y, Z, 28.0, 78.0, -28.0, 28.0, 0.0, 48.0, r=0.9)
        s1 = np.maximum(s1, sdf_plane(X, Y, Z, 0.65, 0.0, 0.76, 0.65 * 70.0 + 0.76 * 48.0))
        s2 = sdf_box(X, Y, Z, 28.0, 70.0, -25.0, 25.0, 44.0, 92.0, r=0.9)
        s2 = np.maximum(s2, sdf_plane(X, Y, Z, 0.65, 0.0, 0.76, 0.65 * 62.0 + 0.76 * 92.0))
        s3 = sdf_box(X, Y, Z, 28.0, 62.0, -22.0, 22.0, 88.0, 120.0, r=0.9)
        base = sdf_union(s1, s2, s3)
        d = twin_cut_neg(base, phi_flyer_raw(X, Y, Z), c)
        d = twin_cut_neg(d, phi_pinnacle_tenon(X, Y, Z), c)
        return d

    def sdf_flyer_arch(X, Y, Z):
        return phi_flyer_raw(X, Y, Z) + c

    def sdf_pinnacle_spire(X, Y, Z):
        tenon = phi_pinnacle_tenon(X, Y, Z) + c
        spire = crocketed_spire_solid(X, Y, Z, cx=46.0, cy=0.0, z_base=120.0 + c, z_tip=180.0, half_w_base=14.0)
        return np.minimum(tenon, spire)

    return AssemblySpec(
        assembly_id="10_flying_buttress_pinnacle",
        number=10,
        title="Clerestory Wall Pier, Stepped Buttress, Inclined Flyer Arch & Crocketed Pinnacle",
        short_title="Flying Buttress & Pinnacle",
        category="Lateral Vault Thrust Equilibrium",
        historical_note=(
            "An inclined flying buttress arch leaps from the clerestory haunch to a 3-stage stepped exterior pier, "
            "whose dowelled crocketed pinnacle adds vertical dead load to steer resultant thrust inside the base."
        ),
        camera_azim_deg=-48.0,
        camera_elev_deg=21.0,
        parts=[
            PartSpec(
                part_id="01_clerestory_wall_pier",
                name="Clerestory Wall & Vault Corbel",
                material="limestone_dressed",
                sdf_fn=sdf_clerestory_pier,
                bounds=((-79.0, -31.0), (-37.0, 37.0), (-2.0, 156.0)),
                explode_vec=(-20.0, 0.0, -10.0),
                pitch=0.74,
            ),
            PartSpec(
                part_id="02_inclined_flyer_arch",
                name="Inclined Weathered Flyer Arch",
                material="limestone_dressed",
                sdf_fn=sdf_flyer_arch,
                bounds=((-42.0, 35.0), (-16.0, 16.0), (74.0, 142.0)),
                explode_vec=(28.0, 0.0, -4.0),
                pitch=0.58,
            ),
            PartSpec(
                part_id="03_stepped_exterior_buttress",
                name="3-Stage Stepped Exterior Buttress",
                material="limestone_ashlar_alt",
                sdf_fn=sdf_exterior_buttress,
                bounds=((26.0, 80.0), (-30.0, 30.0), (-2.0, 122.0)),
                explode_vec=(36.0, 0.0, -20.0),
                pitch=0.72,
            ),
            PartSpec(
                part_id="04_crocketed_pinnacle_spire",
                name="Dowelled Crocketed Pinnacle Spire",
                material="limestone_ashlar_alt",
                sdf_fn=sdf_pinnacle_spire,
                bounds=((28.0, 64.0), (-18.0, 18.0), (107.0, 182.0)),
                explode_vec=(0.0, 0.0, 36.0),
                pitch=0.54,
            ),
        ],
    )


# ==============================================================================
# 11. COUNTER-WEIGHTED MONOLITHIC GARGOYLE, CORNICE GUTTER, IRON CRAMP & PARAPET
# ==============================================================================
def sculpted_wyvern_gargoyle_raw(X, Y, Z):
    """
    Monolithic 180 mm Gothic Gargoyle (`Y in [-92, +88]`):
      - `2/3` Embedded Wall Tail Counterweight (`120 mm`, `Y in [-32, +88]`, `X in [-23, 23]`, `Z in [42, 78]`)
      - `1/3` Projecting Sculpted Winged Hound/Wyvern (`60 mm`, `Y in [-92, -32]`) with:
          * muscular chest + 3 anatomical rib ridges + gripped forelegs/claws
          * folded scalloped bat/wyvern wings with 3 wing-finger struts
          * craned neck, brow ridges, swept-back horns, pointed ears, snarling snout & open fanged jaws
          * continuous sloped (`5.9 deg`) internal rainwater collector basin & hydraulic spout throat!
    """
    # 1. 2/3 Embedded Wall Tail Counterweight (120 mm: Y = -32 .. +88)
    tail_block = sdf_box(X, Y, Z, -23.0, 23.0, -32.0, 88.0, 42.0, 78.0, r=1.1)

    # 2. 1/3 Projecting Sculpted Wyvern/Hound Body (60 mm: Y = -92 .. -32)
    ax = np.abs(X)
    chest = sdf_capsule(X, Y, Z, 0.0, -28.0, 58.0, 0.0, -60.0, 61.5, 19.0, 14.2)
    corbel_belly = sdf_capsule(X, Y, Z, 0.0, -30.0, 44.0, 0.0, -54.0, 49.0, 14.5, 10.5)
    # Anatomical rib ridges (3 ribs per flank)
    r1 = sdf_capsule(ax, Y, Z, 13.5, -37.0, 49.0, 17.5, -39.0, 63.0, 2.6, 2.2)
    r2 = sdf_capsule(ax, Y, Z, 13.0, -44.0, 50.0, 16.5, -46.0, 63.5, 2.5, 2.1)
    r3 = sdf_capsule(ax, Y, Z, 12.0, -51.0, 51.0, 15.2, -53.0, 63.5, 2.3, 1.9)
    ribs = sdf_union(r1, r2, r3)

    # Forelegs & talons gripping lower corbel
    foreleg = sdf_capsule(ax, Y, Z, 13.0, -34.0, 43.5, 10.5, -60.0, 44.0, 5.2, 4.0)
    paw = sdf_box(ax, Y, Z, 6.5, 14.5, -65.0, -57.0, 40.5, 46.5, r=1.4)

    # Folded scalloped Wyvern Wings sweeping back from shoulders (Y=-58) over cornice interface (Y=-28)
    w_strut1 = sdf_capsule(ax, Y, Z, 14.5, -57.0, 67.0, 23.5, -30.0, 77.5, 3.4, 2.4)
    w_strut2 = sdf_capsule(ax, Y, Z, 15.0, -56.0, 64.0, 25.0, -31.0, 66.5, 3.0, 2.2)
    w_strut3 = sdf_capsule(ax, Y, Z, 14.5, -54.0, 60.0, 23.0, -34.0, 55.5, 2.8, 2.0)
    # Wing membrane plate spanning between the 3 struts
    w_web = sdf_box(ax, Y, Z, 15.0, 22.8, -56.0, -31.5, 56.0, 75.0, r=1.5)
    w_web = np.maximum(w_web, sdf_plane(ax, Y, Z, 0.0, -0.45, 0.89, -0.45 * (-58.0) + 0.89 * 68.0))
    wings = smin(sdf_union(w_strut1, w_strut2, w_strut3), w_web, 1.6)

    # Cranium, Supraorbital Brows, Swept Horns & Pointed Hound Ears
    skull = sdf_ellipsoid(X, Y, Z, 0.0, -66.0, 64.0, 13.5, 12.5, 11.5)
    brow = sdf_capsule(ax, Y, Z, 4.0, -71.0, 69.5, 10.5, -66.0, 68.5, 3.2, 2.8)
    horn = sdf_capsule(ax, Y, Z, 7.0, -66.0, 71.5, 12.0, -43.0, 84.5, 4.0, 1.8)
    ear = sdf_capsule(ax, Y, Z, 11.0, -64.0, 67.5, 16.5, -49.0, 75.0, 3.1, 1.6)

    # Upper Snarling Snout + Flared Nostrils + Lower Open Jaw + Canine Fangs
    upper_snout = sdf_box(X, Y, Z, -9.2, 9.2, -92.0, -65.0, 55.2, 66.8, r=2.4)
    nasal_ridge = sdf_capsule(X, Y, Z, 0.0, -67.0, 67.0, 0.0, -90.0, 63.5, 4.8, 3.4)
    nostril = sdf_capsule(ax, Y, Z, 5.2, -89.5, 62.5, 6.2, -85.0, 63.5, 2.4, 1.8)

    # Lower jaw angled downward so mouth gapes wide around Z = 48..55.5 for water spout!
    lower_jaw = sdf_capsule(X, Y, Z, 0.0, -63.0, 49.5, 0.0, -88.5, 44.0, 8.6, 6.2)
    lower_jaw = np.maximum(lower_jaw, Z - 49.0)
    # Lateral stone fangs at |X| = 7.0 (stout sculpted relief clear of central hydraulic mouth slot!)
    fang_up = sdf_capsule(ax, Y, Z, 7.2, -85.0, 57.0, 6.8, -85.0, 52.0, 2.3, 1.6)
    fang_lo = sdf_capsule(ax, Y, Z, 6.8, -82.0, 44.5, 6.6, -82.0, 49.0, 2.2, 1.5)

    wyvern_front = smin(chest, corbel_belly, 3.0)
    wyvern_front = smin(wyvern_front, sdf_union(ribs, foreleg, paw, wings), 1.8)
    head_all = smin(skull, sdf_union(brow, horn, ear, upper_snout, nasal_ridge, nostril), 2.0)
    head_all = smin(head_all, lower_jaw, 2.2)

    monolith = smin(tail_block, smin(wyvern_front, head_all, 3.2), 2.5)

    # 3. Continuous Hydraulic Rainwater Collector Basin (Y=+16..+60) & Sloped Internal Throat (5.9 deg)
    basin = sdf_box(X, Y, Z, -11.5, 11.5, 16.0, 60.0, 58.5, 86.0, r=2.5)
    # Throat slopes continuously from (Y=+22, Z=62.5) down to open jaws at (Y=-95, Z=50.5)
    throat_bore = sdf_capsule(X, Y, Z, 0.0, 22.0, 62.5, 0.0, -95.0, 50.5, 6.0, 5.0)
    # Open mouth slot between jaws at tip (Y=-95..-74, |X|<=4.8 so lateral fangs stay solid & uncut!)
    mouth_open = sdf_box(X, Y, Z, -4.8, 4.8, -96.0, -74.0, 48.2, 55.0, r=1.5)
    hydraulics = sdf_union(basin, throat_bore, mouth_open)

    carved = sdf_diff(monolith, hydraulics)
    return smin(carved, np.minimum(fang_up, fang_lo), 0.8)


def build_11_gargoyle_parapet_hydraulics() -> AssemblySpec:
    c = CLEARANCE

    def phi_gargoyle_seat(X, Y, Z):
        # Housing across the cornice & parapet matching both the 2/3 tail block and sculpted wyvern corbel shoulders
        box_housing = sdf_box(X, Y, Z, -23.0, 23.0, -35.0, 88.0, 42.0, 78.0, r=1.0)
        return np.minimum(box_housing, sculpted_wyvern_gargoyle_raw(X, Y, Z))

    def phi_holddown_cramp(X, Y, Z, z_top_ext=83.0):
        # Forged wrought-iron hold-down cramp at rear tail (|X| <= 6.8, Y in [66, 87]):
        # Top strap + front toe nib gripping gargoyle tail + deep rear anchor leg into cornice masonry!
        strap = sdf_box(X, Y, Z, -6.8, 6.8, 66.0, 87.0, 72.5, z_top_ext, r=1.1)
        toe_nib = sdf_box(X, Y, Z, -6.8, 6.8, 66.0, 73.0, 63.0, z_top_ext, r=1.1)
        rear_leg = sdf_box(X, Y, Z, -6.8, 6.8, 79.5, 87.0, 32.0, z_top_ext, r=1.1)
        return sdf_union(strap, toe_nib, rear_leg)

    def sdf_cornice_gutter(X, Y, Z):
        # Molded Gothic cornice + roofward alure gutter trough (X in [-64, 64], Y in [-34, 94], Z in [0, 62])
        block = sdf_box(X, Y, Z, -64.0, 64.0, -34.0, 94.0, 0.0, 62.0, r=1.0)
        # Overhanging front Gothic cavetto molding below Z=40 (recessing back from Y=-34 to Y=-18)
        cavetto = sdf_cyl_x(X, Y, Z, -34.0, 18.0, 18.0, -70.0, 70.0)
        lower_wall_cut = sdf_box(X, Y, Z, -70.0, 70.0, -38.0, -18.0, -4.0, 20.0, r=0.5)
        # Undercut soffit drip throat ('larmier') beneath cornice nose
        drip = sdf_cyl_x(X, Y, Z, -27.5, 39.5, 3.6, -70.0, 70.0)
        # Transverse roofward rainwater gutter trough ('alure', Y in [18, 58], sloping down toward center X=0!)
        z_gutter_floor = 47.0 + 0.055 * np.abs(X)
        gutter = np.maximum(
            np.maximum(z_gutter_floor - Z, Z - 68.0),
            np.maximum(np.abs(X) - 60.0, np.abs(Y - 38.0) - 20.0),
        )
        d = sdf_diff(block, cavetto, lower_wall_cut, drip, gutter)
        # Twin-cut saddle housing for gargoyle tail & deep mortise for rear iron hold-down cramp!
        d = twin_cut_neg(d, phi_gargoyle_seat(X, Y, Z), c)
        d = twin_cut_neg(d, phi_holddown_cramp(X, Y, Z, z_top_ext=88.0), c)
        return d

    def sdf_gargoyle_monolith(X, Y, Z):
        raw = sculpted_wyvern_gargoyle_raw(X, Y, Z)
        # Subtract open-top mortise at rear tail (Y=66..88) for the iron hold-down cramp!
        return twin_cut_neg(raw + c, phi_holddown_cramp(X, Y, Z, z_top_ext=88.0), c)

    def sdf_iron_cramp(X, Y, Z):
        return phi_holddown_cramp(X, Y, Z, z_top_ext=81.5) + c

    def sdf_clamping_parapet(X, Y, Z):
        # Heavy parapet wall + weathered gable coping (Y in [-28, +14], Z in [62, 126]) clamping down onto
        # the front half of the gargoyle's 2/3 tail while leaving the Y=[18, 58] alure gutter open behind!
        wall = sdf_box(X, Y, Z, -64.0, 64.0, -24.0, 14.0, 62.0, 106.0, r=0.9)
        coping = sdf_gable_coping_x(X, Y, Z, -64.0, 64.0, 26.0, 104.0, 114.0, 126.0, r=0.8)
        # Shift gable coping center to Y = -5.0
        coping = sdf_gable_coping_x(X, Y + 5.0, Z, -64.0, 64.0, 26.0, 104.0, 114.0, 126.0, r=0.8)
        drip_f = sdf_cyl_x(X, Y, Z, -26.5, 104.0, 3.2, -68.0, 68.0)
        drip_b = sdf_cyl_x(X, Y, Z, 16.5, 104.0, 3.2, -68.0, 68.0)
        parapet = sdf_diff(np.minimum(wall, coping), drip_f, drip_b)

        # Twin-cut bearing over cornice top (Z=62) AND over gargoyle's 2/3 tail housing!
        d = twin_cut_neg(parapet, Z - 62.0, c)
        d = twin_cut_neg(d, phi_gargoyle_seat(X, Y, Z), c)
        return d

    return AssemblySpec(
        assembly_id="11_gargoyle_parapet_hydraulics",
        number=11,
        title="Counter-Weighted Winged Wyvern Gargoyle, Cornice Gutter, Iron Cramp & Clamping Parapet",
        short_title="Gargoyle & Hydraulics",
        category="Hydraulic Cantilever & Sculpture",
        historical_note=(
            "A monolithic stone spout with 2/3 embedded tail counterweight and 1/3 cantilevered winged wyvern "
            "drains the parapet gutter down a 5.9-deg internal throat, clamped by parapet dead load and a rear iron cramp."
        ),
        camera_azim_deg=-42.0,
        camera_elev_deg=24.0,
        parts=[
            PartSpec(
                part_id="01_molded_cornice_gutter",
                name="Rebated Cornice & Alure Gutter Trough",
                material="limestone_dressed",
                sdf_fn=sdf_cornice_gutter,
                bounds=((-66.0, 66.0), (-36.0, 96.0), (-2.0, 64.0)),
                explode_vec=(0.0, 0.0, -28.0),
                pitch=0.72,
            ),
            PartSpec(
                part_id="02_counterweighted_wyvern_gargoyle",
                name="2/3 Counter-Weighted Wyvern Gargoyle",
                material="limestone_ashlar_alt",
                sdf_fn=sdf_gargoyle_monolith,
                bounds=((-28.0, 28.0), (-94.0, 90.0), (28.0, 87.0)),
                explode_vec=(0.0, 0.0, 2.0),
                pitch=0.56,
            ),
            PartSpec(
                part_id="03_rear_iron_holddown_cramp",
                name="Rear Wrought-Iron Hold-Down Cramp",
                material="forged_iron",
                sdf_fn=sdf_iron_cramp,
                bounds=((-9.0, 9.0), (64.0, 89.0), (30.0, 84.0)),
                explode_vec=(0.0, 0.0, 50.0),
                pitch=0.42,
            ),
            PartSpec(
                part_id="04_clamping_parapet_coping",
                name="Clamping Parapet Wall & Coping",
                material="limestone_dressed",
                sdf_fn=sdf_clamping_parapet,
                bounds=((-66.0, 66.0), (-33.0, 23.0), (60.0, 128.0)),
                explode_vec=(0.0, 0.0, 38.0),
                pitch=0.70,
            ),
        ],
    )


# ==============================================================================
# 12. COMPLETE YORK MINSTER GOTHIC STRUCTURAL BAY MACRO-ASSEMBLY (6 MODULES)
# ==============================================================================
def build_12_york_minster_bay_synthesis() -> AssemblySpec:
    c = CLEARANCE

    # Shared locating tenons & interfaces so all 6 modules physically socket together with 0 overlap!
    def tenons_pier_to_tas(X, Y, Z):
        t_c = sdf_box(X, Y, Z, -14.0, -6.0, -7.5, 7.5, 84.0, 98.0, r=0.8)
        t_l = sdf_box(X, Y, Z, -12.8, -6.2, -33.0, -24.0, 84.0, 98.0, r=0.8)
        t_r = sdf_box(X, Y, Z, -12.8, -6.2, 24.0, 33.0, 84.0, 98.0, r=0.8)
        return sdf_union(t_c, t_l, t_r)

    def tenons_clerestory_to_cornice(X, Y, Z):
        t_l = sdf_box(X, Y, Z, -13.0, -5.0, -34.0, -24.0, 160.0, 172.0, r=0.8)
        t_c = sdf_box(X, Y, Z, -13.0, -5.0, -6.0, 6.0, 160.0, 172.0, r=0.8)
        t_r = sdf_box(X, Y, Z, -13.0, -5.0, 24.0, 34.0, 160.0, 172.0, r=0.8)
        return sdf_union(t_l, t_c, t_r)

    def phi_bay_flyer_and_buttress(X, Y, Z):
        # Stepped Exterior Buttress Pier (X in [34, 68], |Y| <= 14, Z in [0, 132])
        b1 = sdf_box(X, Y, Z, 34.0, 68.0, -14.0, 14.0, 0.0, 52.0, r=0.9)
        b1 = np.maximum(b1, sdf_plane(X, Y, Z, 0.65, 0.0, 0.76, 0.65 * 62.0 + 0.76 * 52.0))
        b2 = sdf_box(X, Y, Z, 34.0, 62.0, -12.5, 12.5, 48.0, 96.0, r=0.9)
        b2 = np.maximum(b2, sdf_plane(X, Y, Z, 0.65, 0.0, 0.76, 0.65 * 56.0 + 0.76 * 96.0))
        b3 = sdf_box(X, Y, Z, 34.0, 56.0, -11.5, 11.5, 92.0, 132.0, r=0.9)
        buttress = sdf_union(b1, b2, b3)

        # Inclined Flying Buttress Arch spanning X = -4.5 (clerestory skewback) to X = +36 (buttress)
        z_top = 142.0 - 0.82 * X
        d_top = (Z - z_top) * 0.77
        # Curved arch intrados under flyer (abutting exterior X = +0.2 clerestory face cleanly for monotonic +X assembly!)
        r_in = np.hypot(X + 18.0, Z - 62.0)
        d_in = 68.0 - r_in
        flyer = np.maximum(np.maximum(d_top, d_in), np.maximum(np.abs(Y) - 8.5, np.maximum(0.2 - X, X - 38.0)))

        # Crocketed Pinnacle Spire rising from Z=130 to Z=192 at (X=45, Y=0)
        p_tab = sdf_box(X, Y, Z, 35.5, 54.5, -9.5, 9.5, 130.0, 146.0, r=0.8)
        t_sp = np.clip((Z - 144.0) / 43.0, 0.0, 1.0)
        r_sp = 8.8 * (1.0 - 0.76 * t_sp)
        ax, ay = np.abs(X - 45.0), np.abs(Y)
        spire = np.maximum((np.maximum(ax, ay) * 0.95 - r_sp), np.maximum(144.0 - Z, Z - 187.0))
        fin_v = sdf_cyl_z(X, Y, Z, 45.0, 0.0, 2.5, 184.0, 192.0)
        fin_h = sdf_capsule(X, Y, Z, 40.5, 0.0, 188.0, 49.5, 0.0, 188.0, 2.0, 2.0)
        # 2 tiers of crockets
        cr1 = sdf_capsule(X, Y, Z, 45.0 - 6.0, 0.0, 156.0, 45.0 - 9.5, 0.0, 159.5, 2.2, 1.5)
        cr2 = sdf_capsule(X, Y, Z, 45.0 + 6.0, 0.0, 156.0, 45.0 + 9.5, 0.0, 159.5, 2.2, 1.5)
        cr3 = sdf_capsule(X, Y, Z, 45.0 - 4.0, 0.0, 170.0, 45.0 - 7.0, 0.0, 173.0, 1.9, 1.3)
        cr4 = sdf_capsule(X, Y, Z, 45.0 + 4.0, 0.0, 170.0, 45.0 + 7.0, 0.0, 173.0, 1.9, 1.3)
        pinnacle = smin(sdf_union(p_tab, spire, fin_v, fin_h), sdf_union(cr1, cr2, cr3, cr4), 1.0)

        return sdf_union(buttress, flyer, pinnacle)

    # 1. Compound Nave Pier + Arcade Spandrels & Triforium (Z = 0 .. 92)
    def sdf_01_pier(X, Y, Z):
        plinth = sdf_octagonal_prism_z(X, Y, Z, -10.0, 0.0, 12.5, 0.0, 14.0, r=0.9)
        core = sdf_octagonal_prism_z(X, Y, Z, -10.0, 0.0, 9.5, 0.0, 92.0, r=0.8)
        s_in = sdf_cyl_z(X, Y, Z, -19.0, 0.0, 4.8, 12.0, 92.0)
        s_out = sdf_cyl_z(X, Y, Z, -1.5, 0.0, 4.5, 12.0, 92.0)
        s_l = sdf_cyl_z(X, Y, Z, -10.0, -9.5, 4.5, 12.0, 92.0)
        s_r = sdf_cyl_z(X, Y, Z, -10.0, 9.5, 4.5, 12.0, 92.0)
        cap = sdf_octagonal_prism_z(X, Y, Z, -11.0, 0.0, 13.0, 85.0, 92.0, r=0.9)

        # Nave arcade wall & spandrel (Z=42..92 across Y in [-44, 44]) pierced by twin pointed half-arches
        spandrel = sdf_box(X, Y, Z, -16.0, -3.0, -44.0, 44.0, 38.0, 92.0, r=0.8)
        arch_l = sdf_pointed_arch_yz(X, Y, Z, -44.0, 29.0, -5.0, 38.0, 32.0, -20.0, 0.0)
        arch_r = sdf_pointed_arch_yz(X, Y, Z, 44.0, 29.0, -5.0, 38.0, 32.0, -20.0, 0.0)
        # Triforium gallery recesses (Z=72..87)
        trif_l = sdf_pointed_arch_yz(X, Y, Z, -27.0, 10.5, 72.0, 79.0, 8.5, -18.0, -9.5)
        trif_r = sdf_pointed_arch_yz(X, Y, Z, 27.0, 10.5, 72.0, 79.0, 8.5, -18.0, -9.5)
        spandrel = sdf_diff(spandrel, arch_l, arch_r, trif_l, trif_r)

        pier_all = sdf_union(plinth, core, s_in, s_out, s_l, s_r, cap, spandrel)
        d = twin_cut_pos(pier_all, Z - 92.0, c)
        d = twin_cut_neg(d, tenons_pier_to_tas(X, Y, Z), c)
        return d

    # 2. Horizontal Tas-de-Charge Springer + Clerestory Stringcourse (Z = 92 .. 120)
    def phi_tas_raw(X, Y, Z):
        stringcourse = sdf_box(X, Y, Z, -17.5, -2.5, -44.0, 44.0, 92.0, 102.0, r=0.8)
        # Central cantilevered tas-de-charge block springing toward -X (X out to -30)
        t_curve = np.clip((Z - 92.0) / 28.0, 0.0, 1.0)
        x_nose = -18.0 - 13.0 * (t_curve ** 0.85)
        w_rib = 11.0 + 7.5 * t_curve
        corbel = np.maximum(
            np.maximum(x_nose - X, X - (-3.5)),
            np.maximum(np.abs(Y) - w_rib, np.maximum(92.0 - Z, Z - 120.0)),
        )
        tenons = tenons_pier_to_tas(X, Y, Z)
        return sdf_union(stringcourse, corbel, tenons)

    def sdf_02_tas(X, Y, Z):
        raw = phi_tas_raw(X, Y, Z)
        bed_with_tenons = np.minimum((92.0 + c) - Z, tenons_pier_to_tas(X, Y, Z) + c)
        d = np.maximum(raw, bed_with_tenons)
        d = twin_cut_neg(d, phi_bay_flyer_and_buttress(X, Y, Z), c)
        return d

    # 3. Bar-Tracery Clerestory Wall (Z = 102 .. 166)
    def phi_clerestory_raw(X, Y, Z):
        wall = sdf_box(X, Y, Z, -16.0, 0.0, -44.0, 44.0, 102.0, 166.0, r=0.8)
        # Twin pointed clerestory windows at Y = -27 and Y = +27
        for yc in (-27.0, 27.0):
            win = sdf_pointed_arch_yz(X, Y, Z, yc, 11.5, 109.0, 142.0, 17.5, -20.0, 4.0)
            mull = sdf_box(X, Y, Z, -12.5, -3.5, yc - 2.0, yc + 2.0, 108.0, 145.0, r=0.5)
            # Circular tracery oculus ring in window head
            d_oc = np.abs(np.hypot(Y - yc, Z - 149.0) - 5.2) - 1.9
            oculus = np.maximum(d_oc, np.maximum(np.abs(X + 8.0) - 4.5, 141.0 - Z))
            wall = np.minimum(sdf_diff(wall, win), np.maximum(np.minimum(mull, oculus), win))
        return wall

    def sdf_03_clerestory(X, Y, Z):
        d = phi_clerestory_raw(X, Y, Z)
        d = twin_cut_neg(d, Z - 102.0, c)
        d = twin_cut_neg(d, phi_tas_raw(X, Y, Z), c)
        d = twin_cut_pos(d, Z - 166.0, c)
        d = twin_cut_neg(d, tenons_clerestory_to_cornice(X, Y, Z), c)
        d = twin_cut_neg(d, phi_bay_flyer_and_buttress(X, Y, Z), c)
        return d

    # 4. High Quadripartite Ribbed Vault & York-Rose Boss (X in [-75, -16], Z in [118, 182])
    def phi_vault_raw(X, Y, Z):
        # Vault arches from springing X = -20 (Z~120) up to nave centerline X = -74 (Z~176)
        dx = np.maximum(-16.0 - X, 0.0)  # 0 at wall X=-16, 58 at crown X=-74
        # Pointed transverse arch height z_arch(dx): circle center at dx = 66, z = 104, R = 72
        z_arch = 104.0 + np.sqrt(np.maximum(72.0 ** 2 - (66.0 - dx) ** 2, 16.0))
        # Longitudinal ridge lift toward |Y|=0 and groin dip toward pier line Y=0 at springing
        bay_dome = 4.0 * (1.0 - (Y / 45.0) ** 2) * np.clip(dx / 35.0, 0.0, 1.0)
        z_in = z_arch + bay_dome

        # Curved severy vault shell (6.8 mm thick)
        severy = np.maximum(np.maximum(z_in - Z, Z - (z_in + 6.8)), np.maximum(np.abs(Y) - 43.5, np.maximum(-74.5 - X, X - (-16.5))))

        # Transverse rib along Y = 0 + Two diagonal ribs from (-20, 0) to (-74, +/- 43)
        rib_trans = np.maximum(np.maximum((z_in - 5.2) - Z, Z - (z_in + 4.0)), np.maximum(np.abs(Y) - 4.5, np.maximum(-74.5 - X, X - (-17.0))))
        # Diagonal line in XY: Y_diag(dx) = +/- (43.0 / 54.0) * (dx - 4.0)
        d_diag_xy = np.abs(np.abs(Y) - 0.78 * np.maximum(dx - 3.0, 0.0)) * 0.79
        rib_diag = np.maximum(np.maximum((z_in - 4.8) - Z, Z - (z_in + 4.0)), np.maximum(d_diag_xy - 4.2, np.maximum(-74.5 - X, X - (-17.0))))

        # York-Rose Boss at vault crown (X = -68, Y = 0, Z ~ z_in)
        boss_drum = sdf_cyl_z(X, Y, Z, -67.5, 0.0, 9.5, 168.5, 181.5)
        rose = sdf_york_rose_relief_z(X, Y, Z, -67.5, 0.0, z_face=169.5, R_outer=8.8, depth=3.2, sign_z=-1.0)
        return sdf_union(severy, rib_trans, rib_diag, boss_drum, rose)

    def sdf_04_vault(X, Y, Z):
        d = phi_vault_raw(X, Y, Z)
        d = twin_cut_neg(d, phi_tas_raw(X, Y, Z), c)
        d = twin_cut_neg(d, phi_clerestory_raw(X, Y, Z), c)
        return d

    # 5. Stepped Exterior Buttress, Inclined Flyer Arch & Crocketed Pinnacle
    def sdf_05_buttress_flyer(X, Y, Z):
        return phi_bay_flyer_and_buttress(X, Y, Z) + c

    # 6. Clerestory Cornice, Alure Gutter, Parapet & Twin Projecting Gargoyles (Z = 166 .. 188)
    def sdf_06_cornice_gargoyle(X, Y, Z):
        cornice = sdf_box(X, Y, Z, -17.5, 5.0, -44.5, 44.5, 166.0, 175.0, r=0.8)
        parapet = sdf_box(X, Y, Z, -4.0, 5.0, -44.5, 44.5, 174.0, 187.5, r=0.8)
        # Gutter channel behind parapet (X in [-13.5, -5.0])
        gutter = sdf_box(X, Y, Z, -13.5, -5.0, -41.0, 41.0, 170.5, 180.0, r=0.6)
        # Crenellated / gabled parapet coping notches
        cren = sdf_box(X, Y, Z, -6.0, 7.0, -9.0, 9.0, 183.0, 190.0, r=0.5)
        body = sdf_diff( np.minimum(cornice, parapet), gutter, cren)

        # Twin projecting sculpted gargoyle spouts at Y = -28 and Y = +28 (clear of central Y=0 buttress!)
        ay_g = np.abs(np.abs(Y) - 28.0)
        g_tail = np.maximum(np.maximum(-13.0 - X, X - 6.0), np.maximum(ay_g - 5.2, np.maximum(168.5 - Z, Z - 178.5)))
        g_body = sdf_capsule(X, ay_g, Z, 4.0, 0.0, 173.5, 21.0, 0.0, 171.8, 5.4, 4.4)
        g_head = sdf_capsule(X, ay_g, Z, 19.5, 0.0, 172.2, 27.5, 0.0, 170.0, 4.6, 3.8)
        g_wing = sdf_box(X, ay_g, Z, 6.0, 16.5, 2.5, 6.8, 173.0, 179.0, r=0.9)
        g_spout = sdf_capsule(X, ay_g, Z, 22.0, 0.0, 170.8, 30.0, 0.0, 169.6, 1.5, 1.5)
        gargoyles = sdf_diff(smin(sdf_union(g_tail, g_body, g_head), g_wing, 1.2), g_spout)

        raw = sdf_union(body, gargoyles, tenons_clerestory_to_cornice(X, Y, Z) + c)
        bed_166_with_tenons = np.minimum((166.0 + c) - Z, tenons_clerestory_to_cornice(X, Y, Z) + c)
        d = np.maximum(raw, bed_166_with_tenons)
        d = twin_cut_neg(d, phi_vault_raw(X, Y, Z), c)
        d = twin_cut_neg(d, phi_bay_flyer_and_buttress(X, Y, Z), c)
        return d

    return AssemblySpec(
        assembly_id="12_york_minster_bay_synthesis",
        number=12,
        title="Complete York Minster Gothic Structural Bay Synthesis (6 Interlocking Modules)",
        short_title="York Minster Bay Synthesis",
        category="Cathedral Structural Synthesis",
        historical_note=(
            "Full-height York Minster structural bay uniting Compound Nave Pier, Tas-de-Charge Springer, "
            "Bar-Tracery Clerestory, Quadripartite Ribbed Vault & Boss, Flying Buttress + Pinnacle, and Gargoyle Cornice."
        ),
        camera_azim_deg=-52.0,
        camera_elev_deg=20.0,
        parts=[
            PartSpec(
                part_id="01_compound_nave_pier",
                name="Compound Nave Pier & Triforium",
                material="limestone_dressed",
                sdf_fn=sdf_01_pier,
                bounds=((-26.0, 5.0), (-46.0, 46.0), (-2.0, 94.0)),
                explode_vec=(0.0, 0.0, -24.0),
                pitch=0.76,
            ),
            PartSpec(
                part_id="02_tas_de_charge_springer",
                name="Tas-de-Charge Vault Springer",
                material="limestone_ashlar_alt",
                sdf_fn=sdf_02_tas,
                bounds=((-34.0, 0.0), (-46.0, 46.0), (83.0, 122.0)),
                explode_vec=(0.0, 0.0, 22.0),
                pitch=0.70,
            ),
            PartSpec(
                part_id="03_bar_tracery_clerestory",
                name="Cusped Bar-Tracery Clerestory",
                material="limestone_dressed",
                sdf_fn=sdf_03_clerestory,
                bounds=((-18.0, 2.0), (-46.0, 46.0), (100.0, 168.0)),
                explode_vec=(24.0, 0.0, 6.0),
                pitch=0.72,
            ),
            PartSpec(
                part_id="04_ribbed_vault_and_boss",
                name="Quadripartite Ribbed Vault & Boss",
                material="limestone_ashlar_alt",
                sdf_fn=sdf_04_vault,
                bounds=((-77.0, -15.0), (-46.0, 46.0), (116.0, 184.0)),
                explode_vec=(-24.0, 0.0, 24.0),
                pitch=0.76,
            ),
            PartSpec(
                part_id="05_buttress_flyer_pinnacle",
                name="Stepped Buttress, Flyer & Pinnacle",
                material="limestone_warm_dark",
                sdf_fn=sdf_05_buttress_flyer,
                bounds=((-2.0, 70.0), (-16.0, 16.0), (-2.0, 194.0)),
                explode_vec=(32.0, 0.0, 0.0),
                pitch=0.76,
            ),
            PartSpec(
                part_id="06_cornice_gutter_gargoyle",
                name="Cornice Gutter & Projecting Gargoyles",
                material="limestone_ashlar_alt",
                sdf_fn=sdf_06_cornice_gargoyle,
                bounds=((-19.0, 30.0), (-46.5, 46.5), (159.0, 190.0)),
                explode_vec=(0.0, 0.0, 32.0),
                pitch=0.68,
            ),
        ],
    )
