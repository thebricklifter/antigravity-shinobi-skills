#!/usr/bin/env python3
"""
Fast Multi-Angle & Macro-Zoom Binary .STL Visual & Topological Inspector.
Used by Shadow Clone visual QA agents and main build pipeline to render 100% honest
exported .STL triangle meshes (2x SSAA Z-buffer + optional crease/defect highlighting)
and compute quantitative mesh/crease quality metrics.
"""

import argparse
import json
import os
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def load_binary_stl(stl_path: str):
    with open(stl_path, "rb") as f:
        hdr = f.read(80)
        nt = struct.unpack("<I", f.read(4))[0]
        dt = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("a", "<u2")])
        data = np.fromfile(f, dtype=dt, count=nt)
    return data["v"].astype(np.float32), data["n"].astype(np.float32), hdr


def analyze_stl_topology_and_creases(tris: np.ndarray):
    """Computes watertightness, sliver triangles, and sharp/folded dihedral creases on raw STL."""
    pts = tris.reshape(-1, 3)
    q = np.round(pts * 10000.0).astype(np.int64)
    _, first_idx, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    verts = pts[first_idx]
    faces = inv.reshape(-1, 3)

    v0, v1, v2 = verts[faces[:, 0]], verts[faces[:, 1]], verts[faces[:, 2]]
    e0 = np.linalg.norm(v1 - v0, axis=1)
    e1 = np.linalg.norm(v2 - v1, axis=1)
    e2 = np.linalg.norm(v0 - v2, axis=1)
    max_e = np.maximum(e0, np.maximum(e1, e2))
    min_e = np.minimum(e0, np.minimum(e1, e2))
    cross = np.cross(v1 - v0, v2 - v0)
    dbl_area = np.linalg.norm(cross, axis=1)
    fnrm = cross / np.maximum(dbl_area[:, None], 1e-12)

    # Aspect ratio: max_edge / altitude
    alt = dbl_area / np.maximum(max_e, 1e-9)
    aspect = max_e / np.maximum(alt, 1e-9)

    # Directed half-edges -> check manifoldness & adjacent face dihedrals
    nv = int(verts.shape[0])
    f_idx = np.repeat(np.arange(faces.shape[0], dtype=np.int32), 3)
    u = faces[:, [0, 1, 2]].reshape(-1).astype(np.int64)
    v = faces[:, [1, 2, 0]].reshape(-1).astype(np.int64)
    emin = np.minimum(u, v)
    emax = np.maximum(u, v)
    ekey = emin * (nv + 1) + emax

    order = np.argsort(ekey)
    ekey_s = ekey[order]
    f_s = f_idx[order]
    u_s = u[order]
    v_s = v[order]

    # Count occurrences per undirected edge
    uniq_e, idx_start, counts = np.unique(ekey_s, return_index=True, return_counts=True)
    boundary_edges = int(np.sum(counts == 1))
    non_manifold_edges = int(np.sum(counts > 2))

    # Pairwise dihedral cosine on interior 2-manifold edges
    two_mask = counts == 2
    i0 = idx_start[two_mask]
    i1 = i0 + 1
    # Winding consistency check: one half-edge should have u<v and the other u>v
    winding_flips = int(np.sum((u_s[i0] == u_s[i1]) & (v_s[i0] == v_s[i1])))

    n0 = fnrm[f_s[i0]]
    n1 = fnrm[f_s[i1]]
    dots = np.einsum("ij,ij->i", n0, n1)
    folded_120 = int(np.sum(dots < -0.50))   # >120 deg sharp/folded crease!
    folded_150 = int(np.sum(dots < -0.866))  # >150 deg near-inverted fold!

    # Locate top worst folded edge midpoints so clones know exact (x,y,z) coordinates to zoom!
    bad_e = np.nonzero(dots < -0.50)[0]
    folded_samples = []
    if bad_e.size > 0:
        worst = bad_e[np.argsort(dots[bad_e])[:12]]
        for wi in worst:
            ea = u_s[i0[wi]]
            eb = v_s[i0[wi]]
            mid = 0.5 * (verts[ea] + verts[eb])
            folded_samples.append({
                "xyz": [round(float(c), 2) for c in mid],
                "dot": round(float(dots[wi]), 4),
                "angle_deg": round(float(np.rad2deg(np.arccos(np.clip(dots[wi], -1.0, 1.0)))), 1),
            })

    bmin = verts.min(axis=0).tolist()
    bmax = verts.max(axis=0).tolist()
    return {
        "vertices": nv,
        "triangles": int(faces.shape[0]),
        "bbox_min": [round(x, 2) for x in bmin],
        "bbox_max": [round(x, 2) for x in bmax],
        "span_xyz": [round(bmax[k] - bmin[k], 2) for k in range(3)],
        "boundary_edges": boundary_edges,
        "non_manifold_edges": non_manifold_edges,
        "winding_flips": winding_flips,
        "degenerate_tris": int(np.sum(dbl_area < 1e-8)),
        "sliver_aspect_gt_15": int(np.sum(aspect > 15.0)),
        "folded_edges_gt_120deg": folded_120,
        "folded_edges_gt_150deg": folded_150,
        "worst_folded_edge_locations": folded_samples,
        "min_edge_mm": round(float(min_e.min()), 4),
        "median_edge_mm": round(float(np.median(max_e)), 4),
        "max_edge_mm": round(float(max_e.max()), 4),
    }


def rasterize_stl(
    tris: np.ndarray,
    w: int,
    h: int,
    eye,
    target,
    up=(0.0, 0.0, 1.0),
    ortho_half_h=None,
    base_rgb=(0.86, 0.78, 0.66),
    show_edges: bool = False,
):
    eye = np.asarray(eye, dtype=np.float32)
    target = np.asarray(target, dtype=np.float32)
    up = np.asarray(up, dtype=np.float32)
    fwd = target - eye
    fwd /= np.linalg.norm(fwd)
    if abs(float(np.dot(fwd, up))) > 0.99:
        up = np.array([0.0, 1.0, 0.0], dtype=np.float32)
    right = np.cross(fwd, up)
    right /= np.linalg.norm(right)
    true_up = np.cross(right, fwd)

    W2, H2 = w * 2, h * 2
    aspect = float(W2) / float(H2)

    rel = tris - eye[None, None, :]
    cx = np.einsum("tvj,j->tv", rel, right)
    cy = np.einsum("tvj,j->tv", rel, true_up)
    cz = np.einsum("tvj,j->tv", rel, fwd)

    if ortho_half_h is None:
        pts_rel = tris.reshape(-1, 3) - target[None, :]
        py_span = np.max(np.abs(np.einsum("nj,j->n", pts_rel, true_up)))
        px_span = np.max(np.abs(np.einsum("nj,j->n", pts_rel, right))) / max(aspect, 1e-6)
        hh = float(max(py_span, px_span) * 1.14 + 2.0)
    else:
        hh = float(ortho_half_h)
    hw = hh * aspect

    vis = (
        (cx.max(axis=1) >= -hw - 1.5)
        & (cx.min(axis=1) <= hw + 1.5)
        & (cy.max(axis=1) >= -hh - 1.5)
        & (cy.min(axis=1) <= hh + 1.5)
        & (cz.min(axis=1) > 0.1)
    )
    tris_v = tris[vis]
    cx, cy, cz = cx[vis], cy[vis], cz[vis]
    if tris_v.shape[0] == 0:
        return Image.new("RGB", (w, h), (18, 24, 34))

    v0, v1, v2 = tris_v[:, 0], tris_v[:, 1], tris_v[:, 2]
    fnrm = np.cross(v1 - v0, v2 - v0)
    fln = np.linalg.norm(fnrm, axis=1, keepdims=True)
    fnrm /= np.maximum(fln, 1e-12)
    front = np.einsum("tj,j->t", fnrm, fwd) < 0.05
    cx, cy, cz, fnrm = cx[front], cy[front], cz[front], fnrm[front]

    px = ((cx / hw) * 0.5 + 0.5) * (W2 - 1)
    py = (0.5 - (cy / hh) * 0.5) * (H2 - 1)

    # Camera-relative studio key + fill + rim lighting so EVERY angle is brightly, evenly lit!
    L1 = -0.35 * fwd + 0.52 * right + 0.68 * true_up
    L1 /= np.linalg.norm(L1)
    L2 = -0.45 * fwd - 0.58 * right + 0.35 * true_up
    L2 /= np.linalg.norm(L2)
    L3 = -0.80 * fwd - 0.15 * true_up
    L3 /= np.linalg.norm(L3)

    d1 = np.maximum(0.0, np.einsum("tj,j->t", fnrm, L1))
    d2 = np.maximum(0.0, np.einsum("tj,j->t", fnrm, L2))
    d3 = np.maximum(0.0, np.einsum("tj,j->t", fnrm, L3))
    H1 = L1 - fwd
    H1 /= np.linalg.norm(H1)
    spec = (np.maximum(0.0, np.einsum("tj,j->t", fnrm, H1)) ** 32.0) * 0.26
    base = np.asarray(base_rgb, dtype=np.float32)[None, :]
    tri_col = np.clip(base * (0.24 + 0.50 * d1[:, None] + 0.25 * d2[:, None] + 0.14 * d3[:, None]) + spec[:, None], 0.0, 1.0)

    zbuf = np.full((H2, W2), 1e9, dtype=np.float32)
    cbuf = np.zeros((H2, W2, 3), dtype=np.float32)
    gy = np.linspace(0.0, 1.0, H2, dtype=np.float32)[:, None]
    cbuf[:] = ((1.0 - gy) * np.array([[0.07, 0.09, 0.13]]) + gy * np.array([[0.11, 0.14, 0.20]]))[:, None, :]

    x0 = np.maximum(0, np.floor(px.min(axis=1)).astype(np.int32))
    x1 = np.minimum(W2 - 1, np.ceil(px.max(axis=1)).astype(np.int32))
    y0 = np.maximum(0, np.floor(py.min(axis=1)).astype(np.int32))
    y1 = np.minimum(H2 - 1, np.ceil(py.max(axis=1)).astype(np.int32))

    ax, ay, az = px[:, 0], py[:, 0], cz[:, 0]
    bx, by, bz = px[:, 1], py[:, 1], cz[:, 1]
    cxp, cyp, czp = px[:, 2], py[:, 2], cz[:, 2]
    denom = (by - cyp) * (ax - cxp) + (cxp - bx) * (ay - cyp)
    ok = np.abs(denom) > 1e-6

    # Fast split: vectorized batching for small triangles (98% of mesh!) + fallback loop for large ones
    span_w = x1 - x0 + 1
    span_h = y1 - y0 + 1
    small_idx = np.nonzero(ok & (span_w <= 10) & (span_h <= 10))[0]
    large_idx = np.nonzero(ok & ((span_w > 10) | (span_h > 10)))[0]

    if small_idx.size > 0:
        inv_d_s = 1.0 / denom[small_idx]
        x0_s, y0_s = x0[small_idx], y0[small_idx]
        sw_s, sh_s = span_w[small_idx], span_h[small_idx]
        ax_s, ay_s, az_s = ax[small_idx], ay[small_idx], az[small_idx]
        bx_s, by_s, bz_s = bx[small_idx], by[small_idx], bz[small_idx]
        cx_s, cy_s, cz_s = cxp[small_idx], cyp[small_idx], czp[small_idx]
        col_s = tri_col[small_idx]

        # Sort back-to-front by centroid depth so vectorized writes respect painter/zbuffer cleanly!
        z_cent = (az_s + bz_s + cz_s) * (1.0 / 3.0)
        ord_btf = np.argsort(-z_cent)
        inv_d_s = inv_d_s[ord_btf]
        x0_s, y0_s, sw_s, sh_s = x0_s[ord_btf], y0_s[ord_btf], sw_s[ord_btf], sh_s[ord_btf]
        ax_s, ay_s, az_s = ax_s[ord_btf], ay_s[ord_btf], az_s[ord_btf]
        bx_s, by_s, bz_s = bx_s[ord_btf], by_s[ord_btf], bz_s[ord_btf]
        cx_s, cy_s, cz_s = cx_s[ord_btf], cy_s[ord_btf], cz_s[ord_btf]
        col_s = col_s[ord_btf]

        for dy in range(10):
            act_y = dy < sh_s
            if not np.any(act_y):
                break
            for dx in range(10):
                act = np.nonzero(act_y & (dx < sw_s))[0]
                if act.size == 0:
                    continue
                xx = (x0_s[act] + dx).astype(np.float32)
                yy = (y0_s[act] + dy).astype(np.float32)
                idv = inv_d_s[act]
                w0 = ((by_s[act] - cy_s[act]) * (xx - cx_s[act]) + (cx_s[act] - bx_s[act]) * (yy - cy_s[act])) * idv
                w1 = ((cy_s[act] - ay_s[act]) * (xx - cx_s[act]) + (ax_s[act] - cx_s[act]) * (yy - cy_s[act])) * idv
                w2 = 1.0 - w0 - w1
                inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
                if not np.any(inside):
                    continue
                ia = act[inside]
                xi = x0_s[ia] + dx
                yi = y0_s[ia] + dy
                zz = w0[inside] * az_s[ia] + w1[inside] * bz_s[ia] + w2[inside] * cz_s[ia]
                cols = col_s[ia]
                if show_edges:
                    bmin_w = np.minimum(w0[inside], np.minimum(w1[inside], w2[inside]))
                    edge_m = bmin_w < 0.08
                    cols = np.where(edge_m[:, None], cols * 0.55, cols)
                # Keep minimum z per pixel via lexsort on (yi*W2+xi, -zz) so last write is closest!
                pix = yi * W2 + xi
                s_idx = np.lexsort((-zz, pix))
                pix_s = pix[s_idx]
                # Take last occurrence per unique pixel (= minimum zz!)
                keep = np.empty(pix_s.size, dtype=bool)
                keep[:-1] = pix_s[:-1] != pix_s[1:]
                keep[-1] = True
                win_s = s_idx[keep]
                xw, yw, zw, cw = xi[win_s], yi[win_s], zz[win_s], cols[win_s]
                closer = zw < zbuf[yw, xw]
                if np.any(closer):
                    zbuf[yw[closer], xw[closer]] = zw[closer]
                    cbuf[yw[closer], xw[closer]] = cw[closer]

    for ti in large_idx:
        xa, xb_i, ya, yb_i = int(x0[ti]), int(x1[ti]), int(y0[ti]), int(y1[ti])
        if xa > xb_i or ya > yb_i:
            continue
        yy, xx = np.mgrid[ya : yb_i + 1, xa : xb_i + 1]
        inv_d = 1.0 / float(denom[ti])
        w0 = ((by[ti] - cyp[ti]) * (xx - cxp[ti]) + (cxp[ti] - bx[ti]) * (yy - cyp[ti])) * inv_d
        w1 = ((cyp[ti] - ay[ti]) * (xx - cxp[ti]) + (ax[ti] - cxp[ti]) * (yy - cyp[ti])) * inv_d
        w2 = 1.0 - w0 - w1
        m = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not np.any(m):
            continue
        zz = w0 * az[ti] + w1 * bz[ti] + w2 * czp[ti]
        sub_z = zbuf[ya : yb_i + 1, xa : xb_i + 1]
        win = m & (zz < sub_z)
        if np.any(win):
            sub_z[win] = zz[win]
            sub_c = cbuf[ya : yb_i + 1, xa : xb_i + 1]
            cval = tri_col[ti]
            if show_edges:
                bmin_w = np.minimum(w0, np.minimum(w1, w2))
                sub_c[win] = np.where((bmin_w[win] < 0.06)[:, None], cval * 0.55, cval)
            else:
                sub_c[win] = cval

    aa = cbuf.reshape(h, 2, w, 2, 3).mean(axis=(1, 3))
    return Image.fromarray((np.clip(aa, 0.0, 1.0) * 255.0).astype(np.uint8))


def render_diagnostic_sheet(stl_path: str, out_png: str, out_json: str = None, extra_macros=None, base_rgb=(0.86, 0.78, 0.66)):
    tris, _, _ = load_binary_stl(stl_path)
    stats = analyze_stl_topology_and_creases(tris)
    bmin = np.array(stats["bbox_min"], dtype=np.float32)
    bmax = np.array(stats["bbox_max"], dtype=np.float32)
    ctr = 0.5 * (bmin + bmax)
    diag = float(np.linalg.norm(bmax - bmin))

    views = [
        ("1 · ISO FRONT-RIGHT (+X,-Y,+Z)", ctr + np.array([0.75, -0.85, 0.68]) * diag, ctr, None, False),
        ("2 · ISO REAR-LEFT (-X,+Y,+Z)", ctr + np.array([-0.75, 0.85, 0.68]) * diag, ctr, None, False),
        ("3 · TOP PLAN (+Z -> -Z)", ctr + np.array([0.0, -0.02, 1.35]) * diag, ctr, None, False),
        ("4 · UNDERSIDE BED (-Z -> +Z)", ctr + np.array([0.0, 0.02, -1.35]) * diag, ctr, None, False),
    ]
    if extra_macros:
        for title, eye, target, hh, edges in extra_macros[:2]:
            views.append((title, np.asarray(eye, dtype=np.float32), np.asarray(target, dtype=np.float32), hh, edges))
    else:
        # Auto-zoom onto worst folded edge if any, plus center aperture/feature macro!
        if stats["worst_folded_edge_locations"]:
            wxyz = np.array(stats["worst_folded_edge_locations"][0]["xyz"], dtype=np.float32)
            views.append((
                f"5 · WORST CREASE ZOOM ({stats['worst_folded_edge_locations'][0]['angle_deg']}°) @ {wxyz.round(1).tolist()}",
                wxyz + np.array([28.0, -34.0, 28.0], dtype=np.float32),
                wxyz,
                16.0,
                True,
            ))
        else:
            views.append(("5 · CENTER APERTURE / FEATURE MACRO (22mm)", ctr + np.array([32.0, -38.0, 32.0]), ctr, 22.0, True))
        views.append(("6 · CORNER / CHAMFER / HOLE RIM MACRO (20mm)", np.array([bmax[0] - 18.0, bmin[1] + 18.0, bmax[2] - 8.0]) + np.array([30.0, -35.0, 30.0]), np.array([bmax[0] - 18.0, bmin[1] + 18.0, bmax[2] - 8.0]), 20.0, True))

    pw, ph = 560, 400
    cols, rows = 3, 2
    pad = 16
    hdr_h = 62
    card_h = ph + 38
    sheet = Image.new("RGB", (pad + cols * (pw + pad), hdr_h + rows * (card_h + pad) + pad), (11, 15, 23))
    draw = ImageDraw.Draw(sheet)
    try:
        f_h = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 18)
        f_s = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 13)
        f_t = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 13)
    except Exception:
        f_h = f_s = f_t = ImageFont.load_default()

    name = os.path.basename(stl_path)
    draw.text((pad, 12), f"ACTUAL .STL TRIANGLE AUDIT — {name}", fill=(248, 250, 252), font=f_h)
    sub = (
        f"Tris: {stats['triangles']:,} | Span: {stats['span_xyz']} mm | Boundary: {stats['boundary_edges']} | "
        f"NonManifold: {stats['non_manifold_edges']} | Slivers(>15): {stats['sliver_aspect_gt_15']} | "
        f"Folded(>120°/>150°): {stats['folded_edges_gt_120deg']}/{stats['folded_edges_gt_150deg']}"
    )
    draw.text((pad, 36), sub, fill=(148, 163, 184), font=f_s)

    for idx, (vtitle, eye, tgt, hh, edg) in enumerate(views):
        r, c = divmod(idx, cols)
        x = pad + c * (pw + pad)
        y = hdr_h + r * (card_h + pad)
        pimg = rasterize_stl(tris, pw, ph, eye, tgt, ortho_half_h=hh, base_rgb=base_rgb, show_edges=edg)
        draw.rounded_rectangle([x - 2, y - 2, x + pw + 2, y + ph + 34], radius=8, fill=(18, 24, 35), outline=(55, 68, 92), width=1)
        sheet.paste(pimg, (x, y))
        draw.text((x + 8, y + ph + 9), vtitle, fill=(226, 232, 240), font=f_t)

    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    sheet.save(out_png)
    if out_json:
        os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
        with open(out_json, "w", encoding="utf-8") as jf:
            json.dump(stats, jf, indent=2)
    return stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stl", required=True)
    ap.add_argument("--out-png", required=True)
    ap.add_argument("--out-json", default=None)
    args = ap.parse_args()
    stats = render_diagnostic_sheet(args.stl, args.out_png, args.out_json)
    print(json.dumps(stats))


if __name__ == "__main__":
    main()
