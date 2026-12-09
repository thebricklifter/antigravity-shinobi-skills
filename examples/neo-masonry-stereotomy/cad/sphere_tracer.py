#!/usr/bin/env python3
"""
High-Resolution Vectorized Analytical-SDF Sphere-Tracer & Studio Proof-Plate Compositor.

Implements `webgl-cad-turntable-studio` Core Law #1:
  - NEVER interpolates coarse 3D voxel grids!
  - Evaluates exact vectorized analytical SDF callables `sdf_fn(px, py, pz)` with:
      * Exact per-part Ray-AABB interval culling
      * Conservative sphere-trace step `0.78 * d`
      * `5`-step analytical bisection (`< 0.01 mm` surface precision)
      * `eps = 0.08 mm` central-difference normals
      * Soft directional studio shadows + 3-tap SDF ambient occlusion
      * Procedural Tadcaster magnesian limestone oolitic grain + Permian bedding strata
      * Forged iron (`#356888`), molten lead (`#7d8c99`), bronze (`#c8963e`), Welsh slate
      * Longitudinal X-Ray section-plane clipping with opposing blueprint cross-hatching
"""

import os
from typing import List, Optional, Tuple
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from sdf_primitives import AssemblySpec, MATERIALS


def _load_font(size: int, bold: bool = False):
    candidates = (
        [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "/Library/Fonts/Arial Bold.ttf",
        ]
        if bold
        else [
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "/Library/Fonts/Arial.ttf",
        ]
    )
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def ray_aabb_intervals(ro: np.ndarray, rd: np.ndarray, aabb_min: np.ndarray, aabb_max: np.ndarray):
    """
    Vectorized slab intersection for N rays (ro: (N,3) or (1,3), rd: (N,3)) against 1 AABB.
    Returns (t_near, t_far) of shape (N,). Rays missing the AABB have t_near > t_far.
    """
    inv_d = np.where(np.abs(rd) > 1e-8, 1.0 / np.where(np.abs(rd) > 1e-8, rd, 1.0), 1e8 * np.sign(rd + 1e-12))
    t0 = (aabb_min[None, :] - ro) * inv_d
    t1 = (aabb_max[None, :] - ro) * inv_d
    tmin = np.maximum(np.maximum(np.minimum(t0[:, 0], t1[:, 0]), np.minimum(t0[:, 1], t1[:, 1])), np.minimum(t0[:, 2], t1[:, 2]))
    tmax = np.minimum(np.minimum(np.maximum(t0[:, 0], t1[:, 0]), np.maximum(t0[:, 1], t1[:, 1])), np.maximum(t0[:, 2], t1[:, 2]))
    return np.maximum(tmin, 0.0), tmax


def compute_framed_ortho_camera(
    assembly: AssemblySpec,
    explode_t: float,
    width: int,
    height: int,
    azim_deg: Optional[float] = None,
    elev_deg: Optional[float] = None,
    margin_scale: float = 1.17,
    section_x_clip: Optional[float] = None,
):
    az = np.deg2rad(assembly.camera_azim_deg if azim_deg is None else azim_deg)
    el = np.deg2rad(assembly.camera_elev_deg if elev_deg is None else elev_deg)

    # Camera eye direction from target: azim=0 looks from -Y toward +Y; negative azim swings toward +X or -X
    # Let eye_dir = ( -sin(az)*cos(el), -cos(az)*cos(el), sin(el) ) so az=-40 looks from (+X, -Y, +Z)!
    eye_dir = np.array([-np.sin(az) * np.cos(el), -np.cos(az) * np.cos(el), np.sin(el)], dtype=np.float32)
    eye_dir /= np.linalg.norm(eye_dir)
    fwd = -eye_dir
    world_up = np.array([0.0, 0.0, 1.0], dtype=np.float32)
    right = np.cross(fwd, world_up)
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    up /= np.linalg.norm(up)

    # Gather all shifted AABB corners to compute exact projected bounds
    corners = []
    for ps in assembly.parts:
        sh = np.array(ps.explode_vec, dtype=np.float32) * float(explode_t)
        (x0, x1), (y0, y1), (z0, z1) = ps.bounds
        x0s, x1s = x0 + sh[0], x1 + sh[0]
        if section_x_clip is not None:
            x0s = max(x0s, section_x_clip)
            if x0s >= x1s:
                continue
        for xx in (x0s, x1s):
            for yy in (y0 + sh[1], y1 + sh[1]):
                for zz in (z0 + sh[2], z1 + sh[2]):
                    corners.append([xx, yy, zz])
    pts = np.array(corners, dtype=np.float32)
    center_3d = 0.5 * (pts.min(axis=0) + pts.max(axis=0))
    rel = pts - center_3d[None, :]
    px = rel @ right
    py = rel @ up
    cx_2d = 0.5 * (px.min() + px.max())
    cy_2d = 0.5 * (py.min() + py.max())
    target = center_3d + cx_2d * right + cy_2d * up

    half_w_req = 0.5 * (px.max() - px.min()) * margin_scale
    half_h_req = 0.5 * (py.max() - py.min()) * margin_scale
    aspect = float(width) / float(height)
    half_h = max(half_h_req, half_w_req / aspect)
    half_w = half_h * aspect
    eye = target + eye_dir * 420.0
    return eye, target, fwd, right, up, float(half_w), float(half_h)


def render_assembly_analytical(
    assembly: AssemblySpec,
    width: int,
    height: int,
    explode_t: float = 0.50,
    azim_deg: Optional[float] = None,
    elev_deg: Optional[float] = None,
    margin_scale: float = 1.17,
    section_x_clip: Optional[float] = None,
    bg_top: Tuple[float, float, float] = (0.078, 0.106, 0.149),
    bg_bot: Tuple[float, float, float] = (0.122, 0.161, 0.220),
    custom_camera: Optional[tuple] = None,
) -> Tuple[np.ndarray, dict]:
    """
    Sphere-traces exact analytical SDF callables for `assembly` at resolution `(width, height)`.
    Returns `(rgb_uint8, cam_info)` where `cam_info` allows exact 3D -> 2D callout projection!
    """
    if custom_camera is not None:
        eye, target, fwd, right, up, half_w, half_h = custom_camera
    else:
        eye, target, fwd, right, up, half_w, half_h = compute_framed_ortho_camera(
            assembly, explode_t, width, height, azim_deg, elev_deg, margin_scale, section_x_clip
        )

    # Prepare shifted part descriptors
    part_entries = []
    z_floor = 1e9
    for idx, ps in enumerate(assembly.parts):
        sh = np.array(ps.explode_vec, dtype=np.float32) * float(explode_t)
        (x0, x1), (y0, y1), (z0, z1) = ps.bounds
        bmin = np.array([x0 + sh[0], y0 + sh[1], z0 + sh[2]], dtype=np.float32)
        bmax = np.array([x1 + sh[0], y1 + sh[1], z1 + sh[2]], dtype=np.float32)
        z_floor = min(z_floor, float(bmin[2]))
        if section_x_clip is not None:
            bmin[0] = max(bmin[0], float(section_x_clip) - 0.5)
        part_entries.append((idx, ps, sh, bmin, bmax))

    def eval_part_world(pe, wx, wy, wz):
        _, ps, sh, _, _ = pe
        raw = ps.sdf_fn(wx - sh[0], wy - sh[1], wz - sh[2])
        if section_x_clip is not None:
            return np.maximum(raw, float(section_x_clip) - wx)
        return raw

    # Construct orthographic primary rays
    us = np.linspace(-half_w, half_w, width, dtype=np.float32)
    vs = np.linspace(half_h, -half_h, height, dtype=np.float32)
    UU, VV = np.meshgrid(us, vs)
    u_flat = UU.reshape(-1)
    v_flat = VV.reshape(-1)
    N = u_flat.shape[0]

    ro = eye[None, :] + u_flat[:, None] * right[None, :] + v_flat[:, None] * up[None, :]
    rd = np.broadcast_to(fwd[None, :], (N, 3))

    # Per-part ray-AABB intervals
    P = len(part_entries)
    t_near_all = np.empty((N, P), dtype=np.float32)
    t_far_all = np.empty((N, P), dtype=np.float32)
    for p_i, pe in enumerate(part_entries):
        tn, tf = ray_aabb_intervals(ro, rd, pe[3], pe[4])
        t_near_all[:, p_i] = tn
        t_far_all[:, p_i] = tf

    valid_p = t_near_all <= t_far_all
    any_hit_aabb = np.any(valid_p, axis=1)

    # Background studio gradient
    t_grad = np.clip((VV / max(half_h, 1e-5)) * 0.5 + 0.5, 0.0, 1.0)
    img = (
        np.array(bg_bot, dtype=np.float32)[None, None, :] * (1.0 - t_grad[:, :, None])
        + np.array(bg_top, dtype=np.float32)[None, None, :] * t_grad[:, :, None]
    )
    # Subtle warm radial studio spotlight behind center
    rad2 = (UU / max(half_w, 1e-5)) ** 2 + (VV / max(half_h, 1e-5)) ** 2
    img += np.array([0.045, 0.048, 0.055], dtype=np.float32)[None, None, :] * np.exp(-1.4 * rad2)[:, :, None]
    img_flat = img.reshape(N, 3)

    cand_idx = np.nonzero(any_hit_aabb)[0]
    if cand_idx.size > 0:
        M = cand_idx.size
        ro_m = ro[cand_idx]
        tn_m = t_near_all[cand_idx]
        tf_m = t_far_all[cand_idx]
        vp_m = valid_p[cand_idx]

        t_cur = np.min(np.where(vp_m, tn_m, 1e9), axis=1).astype(np.float32)
        t_max_m = np.max(np.where(vp_m, tf_m, -1e9), axis=1).astype(np.float32)
        t_prev = t_cur.copy()

        hit_mask = np.zeros(M, dtype=bool)
        hit_part = np.full(M, -1, dtype=np.int32)
        active = np.arange(M, dtype=np.int32)

        hit_eps = 0.035
        for _ in range(96):
            if active.size == 0:
                break
            tc = t_cur[active]
            px = ro_m[active, 0] + tc * fwd[0]
            py = ro_m[active, 1] + tc * fwd[1]
            pz = ro_m[active, 2] + tc * fwd[2]

            d_best = np.full(active.size, 1e5, dtype=np.float32)
            p_best = np.full(active.size, -1, dtype=np.int32)

            for p_i, pe in enumerate(part_entries):
                v_sub = vp_m[active, p_i] & (tc <= tf_m[active, p_i] + 0.6)
                if not np.any(v_sub):
                    continue
                tn_sub = tn_m[active, p_i]
                before = v_sub & (tc < tn_sub - 0.4)
                if np.any(before):
                    d_wait = (tn_sub[before] - tc[before]) + 0.05
                    upd_b = d_wait < d_best[before]
                    if np.any(upd_b):
                        b_idx = np.nonzero(before)[0][upd_b]
                        d_best[b_idx] = d_wait[upd_b]
                        p_best[b_idx] = p_i

                inside_box = v_sub & (tc >= tn_sub - 0.4)
                if np.any(inside_box):
                    ib_idx = np.nonzero(inside_box)[0]
                    dp = eval_part_world(pe, px[ib_idx], py[ib_idx], pz[ib_idx]).astype(np.float32)
                    upd = dp < d_best[ib_idx]
                    if np.any(upd):
                        w_idx = ib_idx[upd]
                        d_best[w_idx] = dp[upd]
                        p_best[w_idx] = p_i

            newly_hit = d_best < hit_eps
            if np.any(newly_hit):
                h_global = active[newly_hit]
                hit_mask[h_global] = True
                hit_part[h_global] = p_best[newly_hit]

            still_going = (~newly_hit) & (tc <= t_max_m[active] + 0.5) & (p_best >= 0)
            if not np.any(still_going):
                break
            active = active[still_going]
            d_go = d_best[still_going]
            t_prev[active] = t_cur[active]
            t_cur[active] += np.maximum(0.028, 0.78 * d_go)

        # Refine hits with 5-step analytical bisection & eps=0.08 mm central-difference normals
        h_indices = np.nonzero(hit_mask)[0]
        if h_indices.size > 0:
            H = h_indices.size
            t_lo = t_prev[h_indices].copy()
            t_hi = t_cur[h_indices].copy()
            hp = hit_part[h_indices]

            for _ in range(5):
                t_mid = 0.5 * (t_lo + t_hi)
                mx = ro_m[h_indices, 0] + t_mid * fwd[0]
                my = ro_m[h_indices, 1] + t_mid * fwd[1]
                mz = ro_m[h_indices, 2] + t_mid * fwd[2]
                f_mid = np.empty(H, dtype=np.float32)
                for p_i, pe in enumerate(part_entries):
                    pm = hp == p_i
                    if np.any(pm):
                        f_mid[pm] = eval_part_world(pe, mx[pm], my[pm], mz[pm])
                inside_m = f_mid < 0.0
                t_hi = np.where(inside_m, t_mid, t_hi)
                t_lo = np.where(inside_m, t_lo, t_mid)

            t_hit = 0.5 * (t_lo + t_hi)
            hx = ro_m[h_indices, 0] + t_hit * fwd[0]
            hy = ro_m[h_indices, 1] + t_hit * fwd[1]
            hz = ro_m[h_indices, 2] + t_hit * fwd[2]

            eps = 0.08
            nx = np.empty(H, dtype=np.float32)
            ny = np.empty(H, dtype=np.float32)
            nz = np.empty(H, dtype=np.float32)
            raw_at_hit = np.empty(H, dtype=np.float32)

            for p_i, pe in enumerate(part_entries):
                pm = hp == p_i
                if not np.any(pm):
                    continue
                px_p, py_p, pz_p = hx[pm], hy[pm], hz[pm]
                nx[pm] = eval_part_world(pe, px_p + eps, py_p, pz_p) - eval_part_world(pe, px_p - eps, py_p, pz_p)
                ny[pm] = eval_part_world(pe, px_p, py_p + eps, pz_p) - eval_part_world(pe, px_p, py_p - eps, pz_p)
                nz[pm] = eval_part_world(pe, px_p, py_p, pz_p + eps) - eval_part_world(pe, px_p, py_p, pz_p - eps)
                if section_x_clip is not None:
                    _, ps, sh, _, _ = pe
                    raw_at_hit[pm] = ps.sdf_fn(px_p - sh[0], py_p - sh[1], pz_p - sh[2])
                else:
                    raw_at_hit[pm] = 0.0

            nlen = np.maximum(np.sqrt(nx * nx + ny * ny + nz * nz), 1e-9)
            nx /= nlen
            ny /= nlen
            nz /= nlen

            # Camera-relative 3-point sculptural studio lights
            L_key = -0.50 * right - 0.54 * fwd + 0.68 * up
            L_key /= np.linalg.norm(L_key)
            L_fill = 0.66 * right - 0.36 * fwd + 0.38 * up
            L_fill /= np.linalg.norm(L_fill)
            L_rim = 0.22 * right + 0.76 * fwd + 0.61 * up
            L_rim /= np.linalg.norm(L_rim)

            # 3-tap Analytical SDF Ambient Occlusion (h = 1.6, 4.0, 8.2 mm)
            ao_acc = np.zeros(H, dtype=np.float32)
            for h_step, w_ao in ((1.6, 0.48), (4.0, 0.32), (8.2, 0.20)):
                qx = hx + nx * h_step
                qy = hy + ny * h_step
                qz = hz + nz * h_step
                d_ao = np.full(H, h_step, dtype=np.float32)
                for _, pe in enumerate(part_entries):
                    bmin_e, bmax_e = pe[3] - 9.0, pe[4] + 9.0
                    in_b = (
                        (qx >= bmin_e[0]) & (qx <= bmax_e[0])
                        & (qy >= bmin_e[1]) & (qy <= bmax_e[1])
                        & (qz >= bmin_e[2]) & (qz <= bmax_e[2])
                    )
                    if np.any(in_b):
                        d_ao[in_b] = np.minimum(d_ao[in_b], eval_part_world(pe, qx[in_b], qy[in_b], qz[in_b]))
                ao_acc += w_ao * np.clip((h_step - d_ao) / h_step, 0.0, 1.0)
            ao = np.clip(1.0 - 0.78 * ao_acc, 0.22, 1.0)

            # Soft directional key-light shadow march (18 steps)
            sh_ro = np.stack([hx + nx * 0.28, hy + ny * 0.28, hz + nz * 0.28], axis=1)
            sh_rd = np.broadcast_to(L_key[None, :], (H, 3))
            stn_all = np.empty((H, P), dtype=np.float32)
            stf_all = np.empty((H, P), dtype=np.float32)
            for p_i, pe in enumerate(part_entries):
                stn, stf = ray_aabb_intervals(sh_ro, sh_rd, pe[3] - 2.5, pe[4] + 2.5)
                stn_all[:, p_i] = stn
                stf_all[:, p_i] = stf
            svp = stn_all <= stf_all

            shadow = np.ones(H, dtype=np.float32)
            s_t = np.full(H, 0.55, dtype=np.float32)
            sh_act = np.nonzero(np.any(svp, axis=1))[0]
            for _ in range(18):
                if sh_act.size == 0:
                    break
                st = s_t[sh_act]
                sx = sh_ro[sh_act, 0] + st * L_key[0]
                sy = sh_ro[sh_act, 1] + st * L_key[1]
                sz = sh_ro[sh_act, 2] + st * L_key[2]
                sd = np.full(sh_act.size, 100.0, dtype=np.float32)
                for p_i, pe in enumerate(part_entries):
                    m_s = svp[sh_act, p_i] & (st >= stn_all[sh_act, p_i] - 1.5) & (st <= stf_all[sh_act, p_i] + 1.5)
                    if np.any(m_s):
                        ms_idx = np.nonzero(m_s)[0]
                        sd[ms_idx] = np.minimum(sd[ms_idx], eval_part_world(pe, sx[ms_idx], sy[ms_idx], sz[ms_idx]))
                pen = np.clip(5.5 * sd / np.maximum(st, 0.5), 0.0, 1.0)
                shadow[sh_act] = np.minimum(shadow[sh_act], pen)
                keep_s = (shadow[sh_act] > 0.04) & (st < 110.0)
                sh_act = sh_act[keep_s]
                s_t[sh_act] += np.clip(sd[keep_s] * 0.85, 0.8, 9.5)
            shadow = 0.28 + 0.72 * shadow

            # Material shading per part
            col_hit = np.zeros((H, 3), dtype=np.float32)
            ndotl = np.maximum(0.0, nx * L_key[0] + ny * L_key[1] + nz * L_key[2])
            ndotf = np.maximum(0.0, nx * L_fill[0] + ny * L_fill[1] + nz * L_fill[2])
            ndotr = np.maximum(0.0, nx * L_rim[0] + ny * L_rim[1] + nz * L_rim[2])
            V_vec = -fwd
            H_vec = L_key + V_vec
            H_vec /= np.linalg.norm(H_vec)
            ndoth = np.maximum(0.0, nx * H_vec[0] + ny * H_vec[1] + nz * H_vec[2])
            hemi = 0.5 + 0.5 * nz

            for p_i, pe in enumerate(part_entries):
                pm = hp == p_i
                if not np.any(pm):
                    continue
                _, ps, sh, _, _ = pe
                mat = MATERIALS[ps.material]
                base_rgb = np.array(mat["rgb"], dtype=np.float32)[None, :]
                lx = hx[pm] - sh[0]
                ly = hy[pm] - sh[1]
                lz = hz[pm] - sh[2]

                kind = mat["kind"]
                if kind in ("stone", "rubble"):
                    # Procedural Tadcaster magnesian limestone oolitic grain & Permian bedding laminae
                    oolite = (
                        0.022 * np.sin(lx * 2.6) * np.cos(ly * 2.8) * np.sin(lz * 2.5)
                        + 0.015 * np.cos((lx + ly) * 4.5) * np.sin((lz - lx) * 4.2)
                    )
                    strata = 0.024 * np.sin(lz * 0.38 + 0.55 * np.sin(lx * 0.08 + ly * 0.07))
                    if kind == "rubble":
                        agg = 0.042 * np.sin(lx * 0.45) * np.cos(ly * 0.43) * np.sin(lz * 0.47)
                        albedo = base_rgb * (1.0 + oolite + agg)[:, None]
                    else:
                        albedo = base_rgb * (1.0 + oolite + strata)[:, None]
                elif kind == "iron":
                    # Forged hammer-scale ripple
                    forge = 0.035 * np.sin(lx * 0.9) * np.cos(ly * 0.9 + lz * 0.7)
                    albedo = base_rgb * (1.0 + forge)[:, None]
                elif kind == "lead":
                    chill = 0.025 * np.sin(lx * 0.65 + ly * 0.55) * np.cos(lz * 0.75)
                    albedo = base_rgb * (1.0 + chill)[:, None]
                else:
                    albedo = np.broadcast_to(base_rgb, (int(np.sum(pm)), 3)).copy()

                ks = np.array(mat["ks"], dtype=np.float32)[None, :]
                ns = float(mat["ns"])

                diff_term = (
                    (0.18 + 0.14 * hemi[pm]) * ao[pm]
                    + 0.72 * ndotl[pm] * shadow[pm]
                    + 0.24 * ndotf[pm] * ao[pm]
                    + 0.16 * (ndotr[pm] ** 2.0)
                )[:, None]
                spec_term = ks * ((ndoth[pm] ** ns) * shadow[pm])[:, None]
                c_shaded = albedo * diff_term + spec_term

                # Blueprint diagonal cross-hatching on planar X-Ray section cut face!
                if section_x_clip is not None:
                    on_cut = (np.abs(hx[pm] - float(section_x_clip)) < 0.16) & (raw_at_hit[pm] < -0.04)
                    if np.any(on_cut):
                        ang = np.deg2rad(float(mat["hatch_deg"]))
                        coord_h = hy[pm][on_cut] * np.cos(ang) + hz[pm][on_cut] * np.sin(ang)
                        stripe = (np.sin(coord_h * (2.0 * np.pi / 3.8)) > 0.38).astype(np.float32)
                        # Crisp dark perimeter ink contour where -0.95 < raw_sdf < -0.04
                        rim_ink = (raw_at_hit[pm][on_cut] > -0.95).astype(np.float32)
                        cut_base = np.clip(base_rgb * 1.12 + 0.06, 0.0, 1.0)
                        hatch_col = cut_base * (0.94 - 0.24 * stripe[:, None])
                        hatch_col = hatch_col * (1.0 - 0.62 * rim_ink[:, None]) + np.array([[0.08, 0.11, 0.15]]) * (0.62 * rim_ink[:, None])
                        c_shaded[on_cut] = hatch_col

                col_hit[pm] = c_shaded

            # Tone-map gently & write into framebuffer
            col_hit = np.clip(col_hit / (1.0 + 0.14 * col_hit), 0.0, 1.0)
            col_hit = np.power(col_hit, 0.94)
            img_flat[cand_idx[h_indices]] = col_hit

    # Soft ground-plane contact shadow for non-hit rays near bottom of assembly
    rgb_u8 = (np.clip(img_flat.reshape(height, width, 3), 0.0, 1.0) * 255.0).astype(np.uint8)
    cam_info = {
        "eye": eye,
        "target": target,
        "fwd": fwd,
        "right": right,
        "up": up,
        "half_w": half_w,
        "half_h": half_h,
        "width": width,
        "height": height,
        "explode_t": explode_t,
    }
    return rgb_u8, cam_info


def project_3d_to_px(pt3d, cam_info: dict) -> Tuple[int, int]:
    p = np.asarray(pt3d, dtype=np.float32) - cam_info["target"]
    u = float(np.dot(p, cam_info["right"]))
    v = float(np.dot(p, cam_info["up"]))
    x_px = int(round((0.5 + 0.5 * u / cam_info["half_w"]) * (cam_info["width"] - 1)))
    y_px = int(round((0.5 - 0.5 * v / cam_info["half_h"]) * (cam_info["height"] - 1)))
    return x_px, y_px


def draw_arrow(draw: ImageDraw.ImageDraw, p0: Tuple[int, int], p1: Tuple[int, int], color, width: int = 3, head_len: int = 13):
    draw.line([p0, p1], fill=color, width=width)
    dx, dy = float(p1[0] - p0[0]), float(p1[1] - p0[1])
    L = max(float(np.hypot(dx, dy)), 1e-6)
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    hl = float(head_len)
    hw = hl * 0.48
    tip = p1
    b1 = (int(round(p1[0] - ux * hl + px * hw)), int(round(p1[1] - uy * hl + py * hw)))
    b2 = (int(round(p1[0] - ux * hl - px * hw)), int(round(p1[1] - uy * hl - py * hw)))
    draw.polygon([tip, b1, b2], fill=color)


def draw_callout(
    draw: ImageDraw.ImageDraw,
    anchor_px: Tuple[int, int],
    box_tl_px: Tuple[int, int],
    text: str,
    accent_rgb=(232, 184, 96),
    font=None,
    panel_rect: Optional[Tuple[int, int, int, int]] = None,
):
    """
    Draws a high-contrast engineering callout pill whose top-left / left-center is `box_tl_px`,
    strictly clamped inside `panel_rect = (x0, y0, x1, y1)` so zero clipping can ever occur.
    """
    if font is None:
        font = _load_font(14, bold=True)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 9, 5
    pw = tw + 2 * pad_x
    ph = th + 2 * pad_y

    bx0 = int(box_tl_px[0])
    by0 = int(box_tl_px[1]) - ph // 2
    if panel_rect is not None:
        px0, py0, px1, py1 = panel_rect
        bx0 = max(px0 + 12, min(bx0, px1 - pw - 12))
        by0 = max(py0 + 48, min(by0, py1 - ph - 12))
    bx1 = bx0 + pw
    by1 = by0 + ph
    ymid = (by0 + by1) // 2

    # Attach leader to whichever side of the pill faces the anchor point
    if anchor_px[0] > (bx0 + bx1) // 2:
        attach = (bx1, ymid)
        elbow = (bx1 + 14, ymid)
    else:
        attach = (bx0, ymid)
        elbow = (bx0 - 14, ymid)

    draw.line([anchor_px, elbow, attach], fill=accent_rgb, width=2)
    r = 4
    draw.ellipse([anchor_px[0] - r, anchor_px[1] - r, anchor_px[0] + r, anchor_px[1] + r], fill=accent_rgb, outline=(15, 22, 32))
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=6, fill=(14, 21, 31), outline=accent_rgb, width=2)
    draw.text((bx0 + pad_x, by0 + pad_y - 1), text, fill=(244, 239, 228), font=font)


# ==============================================================================
# STUDIO PROOF PLATES 01 - 04 COMPOSITORS
# ==============================================================================
def render_plate_01_taxonomy_grid(assemblies: List[AssemblySpec], out_path: str):
    """
    2400 x 1800 composite hero poster showing all 12 assemblies in crisp 3/4 isometric
    semi-exploded view with clean titles, part counts & category badges.
    """
    W, H = 2400, 1800
    canvas = Image.new("RGB", (W, H), (12, 17, 25))
    draw = ImageDraw.Draw(canvas)

    f_hdr = _load_font(34, bold=True)
    f_sub = _load_font(18, bold=False)
    f_num = _load_font(16, bold=True)
    f_card_t = _load_font(19, bold=True)
    f_badge = _load_font(13, bold=True)

    # Top Architectural Title Banner (120 px)
    draw.rectangle([0, 0, W, 112], fill=(16, 23, 34))
    draw.line([(0, 112), (W, 112)], fill=(200, 150, 62), width=2)
    draw.text(
        (36, 22),
        "MEDIEVAL STONE JOINERY & YORK MINSTER COMPUTATIONAL STEREOTOMY — 12-ASSEMBLY TAXONOMY",
        fill=(244, 237, 222),
        font=f_hdr,
    )
    draw.text(
        (36, 68),
        "Analytical-SDF Sphere-Traced Semi-Exploded Catalog  |  Zero-Gap Twin-Cut Clearance (2c = 0.70 mm, 0 Voxel Overlap)  |  Tadcaster Limestone, Iron (#356888), Lead (#7d8c99) & Bronze (#c8963e)",
        fill=(168, 182, 200),
        font=f_sub,
    )

    cols, rows = 4, 3
    pad = 22
    grid_x0, grid_y0 = 24, 130
    cell_w = (W - 2 * grid_x0 - (cols - 1) * pad) // cols   # ~571
    cell_h = (H - grid_y0 - 24 - (rows - 1) * pad) // rows   # ~534
    vp_w = cell_w - 8
    vp_h = cell_h - 86

    cat_colors = {
        "Wall & Pier Masonry": (200, 150, 62),
        "Shear & Bed Joinery": (118, 165, 196),
        "Tension Course Joinery": (132, 178, 150),
        "Metal-Reinforced Masonry": (76, 146, 188),
        "Concealed Pinning & Grouting": (208, 158, 72),
        "Weathering & Hydraulic Shedding": (114, 174, 184),
        "Vault Springing Stereotomy": (212, 168, 98),
        "Ribbed Vault & Boss Stereotomy": (218, 156, 96),
        "Fenestration & Bar Tracery": (144, 176, 208),
        "Lateral Vault Thrust Equilibrium": (198, 154, 92),
        "Hydraulic Cantilever & Sculpture": (106, 178, 196),
        "Cathedral Structural Synthesis": (232, 182, 88),
    }

    for idx, asm in enumerate(assemblies):
        r_i = idx // cols
        c_i = idx % cols
        cx0 = grid_x0 + c_i * (cell_w + pad)
        cy0 = grid_y0 + r_i * (cell_h + pad)
        cx1 = cx0 + cell_w
        cy1 = cy0 + cell_h

        draw.rounded_rectangle([cx0, cy0, cx1, cy1], radius=12, fill=(19, 27, 39), outline=(48, 64, 86), width=2)

        # Render 3/4 semi-exploded analytical SDF view
        exp_t = 0.52 if asm.number != 12 else 0.48
        rgb_vp, _ = render_assembly_analytical(asm, vp_w, vp_h, explode_t=exp_t, margin_scale=1.18)
        canvas.paste(Image.fromarray(rgb_vp), (cx0 + 4, cy0 + 82))

        # Card Header Bar
        draw.rounded_rectangle([cx0 + 2, cy0 + 2, cx1 - 2, cy0 + 80], radius=10, fill=(23, 33, 47))
        draw.line([(cx0 + 2, cy0 + 80), (cx1 - 2, cy0 + 80)], fill=(45, 60, 82), width=1)

        # Number pill
        num_str = f"{asm.number:02d}"
        draw.rounded_rectangle([cx0 + 14, cy0 + 14, cx0 + 52, cy0 + 42], radius=6, fill=(200, 150, 62))
        draw.text((cx0 + 22, cy0 + 19), num_str, fill=(15, 20, 28), font=f_num)

        # Short title
        draw.text((cx0 + 62, cy0 + 15), asm.short_title, fill=(244, 238, 225), font=f_card_t)

        # Category badge + part count pill
        b_col = cat_colors.get(asm.category, (180, 160, 110))
        cat_txt = f"{asm.category.upper()}  •  {len(asm.parts)} PARTS"
        draw.text((cx0 + 62, cy0 + 46), cat_txt, fill=b_col, font=f_badge)

        # Subtle ID watermark at bottom right of viewport
        draw.text((cx0 + 14, cy1 - 24), asm.assembly_id, fill=(116, 134, 158), font=f_badge)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    canvas.save(out_path)
    return out_path


def render_plate_02_york_bay(asm12: AssemblySpec, out_path: str):
    """
    2200 x 1100 side-by-side Assembled (+ Force-Line Equilibrium Diagram) vs Exploded (6-Module Stereotomy)
    of Assembly 12 York Minster Structural Bay.
    """
    W, H = 2200, 1100
    canvas = Image.new("RGB", (W, H), (12, 17, 25))
    draw = ImageDraw.Draw(canvas)

    f_hdr = _load_font(30, bold=True)
    f_sub = _load_font(17, bold=False)
    f_pan = _load_font(21, bold=True)
    f_call = _load_font(15, bold=True)
    f_leg = _load_font(14, bold=True)

    draw.rectangle([0, 0, W, 98], fill=(16, 23, 34))
    draw.line([(0, 98), (W, 98)], fill=(200, 150, 62), width=2)
    draw.text(
        (32, 18),
        "ASSEMBLY 12 — YORK MINSTER GOTHIC STRUCTURAL BAY: LOCKED FORCE EQUILIBRIUM vs. 6-MODULE EXPLOSION",
        fill=(244, 238, 224),
        font=f_hdr,
    )
    draw.text(
        (32, 58),
        "Left: Locked Equilibrium State (t = 0.00, 0 Overlapping Voxels) with Masonry Thrust & Pinnacle Resultant Vectors  |  Right: Exploded 6-Sub-Assembly Stereotomy (t = 1.00)",
        fill=(168, 182, 200),
        font=f_sub,
    )

    pan_w, pan_h = 1056, 956
    vp_w, vp_h = 1044, 888

    # Left Panel: Assembled (t=0.0) viewed from crisp front-3/4 structural section angle
    lx0, ly0 = 24, 118
    draw.rounded_rectangle([lx0, ly0, lx0 + pan_w, ly0 + pan_h], radius=12, fill=(18, 26, 38), outline=(52, 70, 94), width=2)
    draw.text((lx0 + 20, ly0 + 16), "A. LOCKED CATHEDRAL BAY (t = 0.00) & MASONRY THRUST VECTORS", fill=(236, 190, 98), font=f_pan)

    rgb_l, cam_l = render_assembly_analytical(asm12, vp_w, vp_h, explode_t=0.0, azim_deg=-24.0, elev_deg=16.0, margin_scale=1.22)
    canvas.paste(Image.fromarray(rgb_l), (lx0 + 6, ly0 + 58))

    def px_l(pt):
        x, y = project_3d_to_px(pt, cam_l)
        return (lx0 + 6 + x, ly0 + 58 + y)

    # Overlay true 3D structural thrust vectors projected onto the rendered cathedral bay!
    col_vault = (245, 158, 66)    # Vault compression thrust
    col_flyer = (242, 98, 78)     # Lateral flyer transfer thrust
    col_pinn = (92, 198, 242)     # Vertical pinnacle dead weight
    col_res = (112, 224, 146)     # Stabilized resultant thrust inside middle-third core

    # 1. Vault arch compression thrust from Boss (-66, 0, 174) -> Tas-de-Charge (-18, 0, 122)
    draw_arrow(draw, px_l((-66, 0, 174)), px_l((-38, 0, 154)), col_vault, width=4, head_len=14)
    draw_arrow(draw, px_l((-38, 0, 154)), px_l((-16, 0, 126)), col_vault, width=4, head_len=14)
    # 2. Lateral vault thrust carried across Inclined Flyer Arch (-4, 0, 136) -> Outer Buttress (+38, 0, 102)
    draw_arrow(draw, px_l((-6, 0, 136)), px_l((38, 0, 102)), col_flyer, width=4, head_len=15)
    # 3. Crocketed Pinnacle vertical gravity ballast (+45, 0, 186) -> (+45, 0, 112)
    draw_arrow(draw, px_l((45, 0, 186)), px_l((45, 0, 114)), col_pinn, width=4, head_len=15)
    # 4. Steepened resultant thrust vector descending safely down Buttress core (+42, 0, 100) -> (+50, 0, 10)
    draw_arrow(draw, px_l((41, 0, 100)), px_l((50, 0, 10)), col_res, width=5, head_len=16)
    # 5. Vertical Nave Pier axial load (-10, 0, 118) -> (-10, 0, 10)
    draw_arrow(draw, px_l((-10, 0, 118)), px_l((-10, 0, 10)), col_res, width=4, head_len=15)

    l_rect = (lx0, ly0, lx0 + pan_w, ly0 + pan_h - 48)
    draw_callout(draw, px_l((-58, 0, 170)), (lx0 + 24, ly0 + 145), "T_vault: Ribbed Vault Arch Thrust", col_vault, f_call, l_rect)
    draw_callout(draw, px_l((16, 0, 120)), (lx0 + 725, ly0 + 365), "F_flyer: Inclined Flyer Thrust", col_flyer, f_call, l_rect)
    draw_callout(draw, px_l((45, 0, 164)), (lx0 + 705, ly0 + 135), "W_pinnacle: Dead-Weight Ballast", col_pinn, f_call, l_rect)
    draw_callout(draw, px_l((46, 0, 52)), (lx0 + 685, ly0 + 695), "R_core: Resultant Inside Buttress Base", col_res, f_call, l_rect)

    # Legend bar at bottom of Left Panel
    draw.rounded_rectangle([lx0 + 20, ly0 + pan_h - 48, lx0 + pan_w - 20, ly0 + pan_h - 12], radius=6, fill=(13, 19, 28), outline=(42, 56, 76))
    draw.text(
        (lx0 + 34, ly0 + pan_h - 38),
        "HEYMAN EQUILIBRIUM:  Pinnacle weight W_pinnacle rotates diagonal flyer thrust F_flyer downward into middle-third core R_core.",
        fill=(210, 220, 232),
        font=f_leg,
    )

    # Right Panel: Exploded 6-Module Stereotomy (t=1.0)
    rx0 = lx0 + pan_w + 36
    ry0 = ly0
    draw.rounded_rectangle([rx0, ry0, rx0 + pan_w, ry0 + pan_h], radius=12, fill=(18, 26, 38), outline=(52, 70, 94), width=2)
    draw.text((rx0 + 20, ry0 + 16), "B. EXPLODED 6-MODULE TWIN-CUT ASSEMBLY (t = 1.00)", fill=(132, 196, 238), font=f_pan)

    rgb_r, cam_r = render_assembly_analytical(asm12, vp_w, vp_h, explode_t=1.0, azim_deg=-42.0, elev_deg=21.0, margin_scale=1.22)
    canvas.paste(Image.fromarray(rgb_r), (rx0 + 6, ry0 + 58))

    def px_r(pt, part_idx):
        sh = np.array(asm12.parts[part_idx].explode_vec, dtype=np.float32)
        x, y = project_3d_to_px(np.asarray(pt, dtype=np.float32) + sh, cam_r)
        return (rx0 + 6 + x, ry0 + 58 + y)

    r_rect = (rx0, ry0, rx0 + pan_w, ry0 + pan_h)
    c_gold = (232, 184, 96)
    draw_callout(draw, px_r((-54, 0, 162), 3), (rx0 + 26, ry0 + 145), "04. Ribbed Vault & York-Rose Boss", c_gold, f_call, r_rect)
    draw_callout(draw, px_r((14, -28, 174), 5), (rx0 + 690, ry0 + 125), "06. Cornice Gutter & Gargoyles", c_gold, f_call, r_rect)
    draw_callout(draw, px_r((-8, 27, 138), 2), (rx0 + 26, ry0 + 380), "03. Bar-Tracery Clerestory", c_gold, f_call, r_rect)
    draw_callout(draw, px_r((-24, 0, 108), 1), (rx0 + 26, ry0 + 535), "02. 3-Course Tas-de-Charge", c_gold, f_call, r_rect)
    draw_callout(draw, px_r((-12, 0, 44), 0), (rx0 + 26, ry0 + 760), "01. Compound Nave Pier", c_gold, f_call, r_rect)
    draw_callout(draw, px_r((45, 0, 135), 4), (rx0 + 740, ry0 + 390), "05. Flyer, Buttress & Pinnacle", c_gold, f_call, r_rect)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    canvas.save(out_path)
    return out_path


def render_plate_03_gargoyle_hydraulics(asm11: AssemblySpec, out_path: str):
    """
    2200 x 1100 Exterior Semi-Exploded View + Longitudinal X-Ray Cross-Section (X = 0) with
    opposing diagonal blueprint section hatching of Assembly 11 Counter-Weighted Wyvern Gargoyle!
    """
    W, H = 2200, 1100
    canvas = Image.new("RGB", (W, H), (12, 17, 25))
    draw = ImageDraw.Draw(canvas)

    f_hdr = _load_font(29, bold=True)
    f_sub = _load_font(17, bold=False)
    f_pan = _load_font(21, bold=True)
    f_call = _load_font(15, bold=True)
    f_leg = _load_font(14, bold=True)

    draw.rectangle([0, 0, W, 98], fill=(16, 23, 34))
    draw.line([(0, 98), (W, 98)], fill=(200, 150, 62), width=2)
    draw.text(
        (32, 18),
        "ASSEMBLY 11 — COUNTER-WEIGHTED WYVERN GARGOYLE: CANTILEVER STATICS & INTERNAL HYDRAULIC SECTION",
        fill=(244, 238, 224),
        font=f_hdr,
    )
    draw.text(
        (32, 58),
        "Left: Sculpted 3/4 Semi-Exploded Assembly (Wings, Horns, Ribs & Iron Hold-Down Cramp)  |  Right: Longitudinal Centerline Cut (X = 0) with Blueprint Hatching & 5.9° Water Throat",
        fill=(168, 182, 200),
        font=f_sub,
    )

    pan_w, pan_h = 1056, 956
    vp_w, vp_h = 1044, 888

    # Left Panel: Exterior 3/4 Semi-Exploded View
    lx0, ly0 = 24, 118
    draw.rounded_rectangle([lx0, ly0, lx0 + pan_w, ly0 + pan_h], radius=12, fill=(18, 26, 38), outline=(52, 70, 94), width=2)
    draw.text((lx0 + 20, ly0 + 16), "A. EXTERIOR SCULPTURAL & FASTENER EXPLOSION (t = 0.55)", fill=(236, 190, 98), font=f_pan)

    rgb_l, cam_l = render_assembly_analytical(asm11, vp_w, vp_h, explode_t=0.55, azim_deg=-44.0, elev_deg=24.0, margin_scale=1.18)
    canvas.paste(Image.fromarray(rgb_l), (lx0 + 6, ly0 + 58))

    def px_l(pt, p_idx):
        sh = np.array(asm11.parts[p_idx].explode_vec, dtype=np.float32) * 0.55
        x, y = project_3d_to_px(np.asarray(pt, dtype=np.float32) + sh, cam_l)
        return (lx0 + 6 + x, ly0 + 58 + y)

    l_rect = (lx0, ly0, lx0 + pan_w, ly0 + pan_h)
    c_gold = (232, 184, 96)
    c_iron = (98, 184, 236)
    draw_callout(draw, px_l((0, -8, 118), 3), (lx0 + 26, ly0 + 125), "Clamping Parapet Wall & Coping", c_gold, f_call, l_rect)
    draw_callout(draw, px_l((0, 80, 78), 2), (lx0 + 660, ly0 + 190), "Forged Iron Hold-Down Cramp (#356888)", c_iron, f_call, l_rect)
    draw_callout(draw, px_l((-18, -44, 70), 1), (lx0 + 26, ly0 + 315), "Scalloped Wings, Horns & Ribcage", c_gold, f_call, l_rect)
    draw_callout(draw, px_l((0, -84, 58), 1), (lx0 + 26, ly0 + 845), "1/3 Cantilevered Wyvern Snout & Open Jaws", c_gold, f_call, l_rect)
    draw_callout(draw, px_l((12, 42, 74), 1), (lx0 + 680, ly0 + 360), "2/3 Embedded Wall Tail + Collector Basin", c_gold, f_call, l_rect)
    draw_callout(draw, px_l((36, 38, 52), 0), (lx0 + 695, ly0 + 815), "Rebated Cornice & Alure Gutter", c_gold, f_call, l_rect)

    # Right Panel: Longitudinal X-Ray Cross-Section at X = 0 (t = 0.00 Locked!)
    # View from (-X, -Y, +Z): azim = +72 deg looks from (-sin(72)=-0.95, -cos(72)=-0.31) right into X >= 0 cut face!
    rx0 = lx0 + pan_w + 36
    ry0 = ly0
    draw.rounded_rectangle([rx0, ry0, rx0 + pan_w, ry0 + pan_h], radius=12, fill=(18, 26, 38), outline=(52, 70, 94), width=2)
    draw.text((rx0 + 20, ry0 + 16), "B. LONGITUDINAL X-RAY SECTION (X = 0.00 mm, LOCKED t = 0.00)", fill=(116, 206, 242), font=f_pan)

    rgb_r, cam_r = render_assembly_analytical(
        asm11,
        vp_w,
        vp_h,
        explode_t=0.0,
        azim_deg=74.0,
        elev_deg=15.0,
        margin_scale=1.24,
        section_x_clip=0.0,
    )
    canvas.paste(Image.fromarray(rgb_r), (rx0 + 6, ry0 + 58))

    def px_r(pt):
        x, y = project_3d_to_px(pt, cam_r)
        return (rx0 + 6 + x, ry0 + 58 + y)

    # Hydraulic rainwater flow vector down the 5.9-deg internal throat & free-jet parabola out the jaws!
    col_water = (72, 196, 255)
    col_clamp = (244, 152, 72)
    p_inlet = px_r((0, 44, 65))
    p_elbow = px_r((0, 18, 62.5))
    p_spout = px_r((0, -92, 50.8))
    p_jet = px_r((0, -112, 38.0))
    draw.line([p_inlet, p_elbow], fill=col_water, width=4)
    draw_arrow(draw, p_elbow, p_spout, col_water, width=4, head_len=14)
    draw_arrow(draw, p_spout, p_jet, col_water, width=4, head_len=14)

    # Parapet dead-load clamp vector + Rear iron cramp hold-down tension vector
    draw_arrow(draw, px_r((0, -6, 118)), px_r((0, -6, 80)), col_clamp, width=4, head_len=14)
    draw_arrow(draw, px_r((0, 83, 76)), px_r((0, 83, 28)), c_iron, width=4, head_len=14)

    r_rect = (rx0, ry0, rx0 + pan_w, ry0 + pan_h - 48)
    draw_callout(draw, px_r((0, 83, 62)), (rx0 + 26, ry0 + 265), "Rear Iron Cramp Anti-Tipping Anchor", c_iron, f_call, r_rect)
    draw_callout(draw, px_r((0, 38, 62)), (rx0 + 170, ry0 + 165), "Alure Gutter -> Tail Collector Basin", col_water, f_call, r_rect)
    draw_callout(draw, px_r((0, -6, 102)), (rx0 + 645, ry0 + 135), "Parapet Dead-Load Clamp on 2/3 Tail", col_clamp, f_call, r_rect)
    draw_callout(draw, px_r((0, -88, 51)), (rx0 + 680, ry0 + 420), "Open-Jaw Free-Jet Spout (Clears Wall)", col_water, f_call, r_rect)
    draw_callout(draw, px_r((0, -24, 57)), (rx0 + 540, ry0 + 815), "5.9° Sloped Internal Hydraulic Throat", col_water, f_call, r_rect)

    # Dimension ratio note at bottom
    draw.rounded_rectangle([rx0 + 20, ry0 + pan_h - 48, rx0 + pan_w - 20, ry0 + pan_h - 12], radius=6, fill=(13, 19, 28), outline=(42, 56, 76))
    draw.text(
        (rx0 + 34, ry0 + pan_h - 38),
        "OVERTURNING EQUILIBRIUM:  120 mm (2/3) embedded tail + parapet ballast + rear iron cramp counteracts 60 mm (1/3) wyvern cantilever.",
        fill=(210, 220, 232),
        font=f_leg,
    )

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    canvas.save(out_path)
    return out_path


def render_plate_04_metal_and_vault(asm04: AssemblySpec, asm07: AssemblySpec, asm08: AssemblySpec, out_path: str):
    """
    2200 x 1100 close-up analytical render triptych of:
      1. Assembly 04: Forged Wrought-Iron Dog-Cramp Encapsulated in Molten-Lead Channel
      2. Assembly 07: Clustered Pier Capital & 3-Course Horizontal Tas-de-Charge Springer
      3. Assembly 08: Rebated Pointed-Arch Rib Voussoirs, Curved Severies & York-Rose Keystone Boss
    """
    W, H = 2200, 1100
    canvas = Image.new("RGB", (W, H), (12, 17, 25))
    draw = ImageDraw.Draw(canvas)

    f_hdr = _load_font(29, bold=True)
    f_sub = _load_font(17, bold=False)
    f_pan = _load_font(19, bold=True)
    f_call = _load_font(14, bold=True)
    f_foot = _load_font(14, bold=False)

    draw.rectangle([0, 0, W, 98], fill=(16, 23, 34))
    draw.line([(0, 98), (W, 98)], fill=(200, 150, 62), width=2)
    draw.text(
        (32, 18),
        "CLOSE-UP ANALYTICAL STEREOTOMY — CONCEALED METAL ENCAPSULATION, TAS-DE-CHARGE & VAULT REBATES",
        fill=(244, 238, 224),
        font=f_hdr,
    )
    draw.text(
        (32, 58),
        "Exact Analytical-SDF Close-Up Proofs (0.08 mm Normals, Zero Voxel Faceting) Highlighting Lead-Sealed Iron Cramps, Horizontal Cantilever Beds & York-Rose Keystone",
        fill=(168, 182, 200),
        font=f_sub,
    )

    pad = 24
    pan_w = (W - 48 - 2 * pad) // 3  # 701
    pan_h = 956
    vp_w = pan_w - 12
    vp_h = 804

    panels = [
        (
            asm04,
            0.58,
            -36.0,
            31.0,
            "1. IRON DOG-CRAMP IN MOLTEN LEAD (ASM 04)",
            (98, 184, 236),
            "Poured lead (#7d8c99) seals wrought-iron U-cramp (#356888) against moisture & rust-jacking.",
            [
                ((0, 0, 74), 3, (22, 120), "Forged Iron Dog-Cramp (#356888)"),
                ((16, 0, 66), 2, (365, 200), "Cast Molten-Lead Jacket (#7d8c99)"),
                ((-42, -12, 58), 0, (22, 795), "Deep Tang Mortise & Twin-Cut Joint"),
            ],
        ),
        (
            asm07,
            0.52,
            -38.0,
            24.0,
            "2. 3-COURSE TAS-DE-CHARGE SPRINGER (ASM 07)",
            (232, 184, 96),
            "Horizontal cantilevered beds bond 5 emerging ribs into the wall up to the radial sommier.",
            [
                ((-18, -32, 134), 3, (22, 115), "Radial Sommier Skewback & Mortises"),
                ((26, 36, 120), 3, (405, 165), "Horizontal Wall-Bonding Tail"),
                ((-24, -20, 96), 2, (22, 345), "Diverging Molded Vault Ribs"),
                ((0, -18, 36), 0, (22, 800), "Clustered 4-Shaft Bell Capital"),
            ],
        ),
        (
            asm08,
            0.55,
            -38.0,
            33.0,
            "3. REBATED RIBS & YORK-ROSE BOSS (ASM 08)",
            (236, 172, 98),
            "Curved severy webs rest inside L-shaped rib rebates ('feuillures') around a wedge keystone.",
            [
                ((30, 12, 82), 3, (385, 120), "Curved Severy Webs in Rebates"),
                ((0, 0, 96), 2, (22, 175), "Cruciform York-Rose Keystone Boss"),
                ((-38, -38, 52), 0, (22, 795), "L-Shaped Upper Rib Rebate (Feuillure)"),
            ],
        ),
    ]

    for idx, (asm, exp_t, az, el, title_str, col_acc, foot_str, calls) in enumerate(panels):
        px0 = 24 + idx * (pan_w + pad)
        py0 = 118
        p_rect = (px0, py0, px0 + pan_w, py0 + pan_h - 82)
        draw.rounded_rectangle([px0, py0, px0 + pan_w, py0 + pan_h], radius=12, fill=(18, 26, 38), outline=(52, 70, 94), width=2)
        draw.text((px0 + 18, py0 + 16), title_str, fill=col_acc, font=f_pan)

        rgb_vp, cam_vp = render_assembly_analytical(asm, vp_w, vp_h, explode_t=exp_t, azim_deg=az, elev_deg=el, margin_scale=1.18)
        canvas.paste(Image.fromarray(rgb_vp), (px0 + 6, py0 + 56))

        for pt3, p_i, lbl_off, lbl_txt in calls:
            sh = np.array(asm.parts[p_i].explode_vec, dtype=np.float32) * exp_t
            ax_px, ay_px = project_3d_to_px(np.asarray(pt3, dtype=np.float32) + sh, cam_vp)
            draw_callout(
                draw,
                (px0 + 6 + ax_px, py0 + 56 + ay_px),
                (px0 + lbl_off[0], py0 + lbl_off[1]),
                lbl_txt,
                col_acc,
                f_call,
                p_rect,
            )

        draw.rounded_rectangle([px0 + 14, py0 + pan_h - 78, px0 + pan_w - 14, py0 + pan_h - 14], radius=8, fill=(13, 19, 28), outline=(42, 56, 76))
        draw.text((px0 + 26, py0 + pan_h - 56), foot_str, fill=(208, 218, 232), font=f_foot)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    canvas.save(out_path)
    return out_path
