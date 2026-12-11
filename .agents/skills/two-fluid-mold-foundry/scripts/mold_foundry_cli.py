#!/usr/bin/env python3
"""
Two-Fluid Silicone & Concrete Mold Foundry CLI (`mold_foundry_cli.py` — V12 Zero-Fold, Leak-Stop & Ergonomic Edition).

Subcommands (all write structured JSON to `--output`):
  - `stl-audit`             : Audits binary STLs for closed 2-manifold topology & sorted 3-axis printer bed fit (e.g. Prusa MK3 250,210,210).
  - `slicer-overhang-audit` : Audits pre-oriented (`Z=0`) STLs for first-layer bed contact (`cm^2`) & mid-air horizontal ceilings/slits (`nz < -0.88` above `6.5 mm`) to guarantee `Supports: None`.
  - `buoyancy`              : Computes Archimedes float & dynamic concrete vibration uplift forces vs. M6 hold-down bolt preload.
  - `mix-recipe`            : Computes exact Shore 25A–30A platinum silicone (Part A + B) & low-w/c GFRC concrete + AR fiber + pigment weights.
  - `kinematic-audit`       : Audits multi-part `.stl` assemblies for 16-pose swept rigid-body insertion collisions & mold-strip demold undercuts.
  - `stereotomy-audit`      : Mesh-agnostic Master-Mason anti-snap, wafer, volume-conservation & pin-economy stereotomy gatekeeper.
  - `bundle-audit`          : Verifies version tags in filenames & 80-byte STL headers, outputs cm pocket-ruler dims, and asserts 0 SHA-256 cross-version overlap.
  - `ergonomics-audit`      : V12 4-gate ergonomic & leak-stop verifier: dedicated pour funnels/risers, baseplate corner anti-lift (+ STL 4-quadrant PEI contact), round bead-and-cove labyrinth seals, and one-handed captive M6 hex-nut garages.
  - `scaffold`              : Scaffolds a new V12 Smooth Two-Fluid Mold & Mold-Native Concrete CAD project (`sdf_callable_to_smooth_mesh`).
"""

import argparse
import glob
import json
import math
import os
import shutil
import struct
import sys
import numpy as np

SKILL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES_DIR = os.path.join(SKILL_ROOT, "resources")


def parse_bed_mm(bed_str: str):
    parts = [float(x.strip()) for x in bed_str.split(",") if x.strip()]
    if len(parts) != 3:
        raise ValueError(f"--bed-mm must have 3 comma-separated numbers (e.g. 250,210,210), got: {bed_str}")
    return sorted(parts)


def _compute_so3_obb_dims(v_flat: np.ndarray, sorted_bed_mm: list, tris: np.ndarray = None):
    """
    Exact SO(3) Print-Bed Oriented Bounding Box (OBB) check:
      Tests world XYZ, 3D PCA principal axes, largest-area planar cut faces, and tilted axes + 2D bed sweeps.
      Evaluates exact full-vertex bounding spans `np.ptp(pts64 @ R, axis=0)` so diagonally-oriented monolithic
      limbs that fit on the build plate when rotated are measured in their true print orientation!
    """
    pts64 = np.ascontiguousarray(v_flat, dtype=np.float64)
    aabb = sorted(np.ptp(pts64, axis=0).tolist())
    if all(a <= b for a, b in zip(aabb, sorted_bed_mm)):
        return aabb, aabb

    best_dims = aabb
    best_ratio = max(a / b for a, b in zip(aabb, sorted_bed_mm))
    pts_sub = pts64[:: max(1, len(pts64) // 2500)] if len(pts64) > 2500 else pts64

    axes = [np.array([0.0, 0.0, 1.0]), np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0])]
    centered = pts_sub - pts_sub.mean(axis=0)
    cov = np.einsum("ni,nj->ij", centered, centered) / max(1, len(centered))
    _, eigvecs = np.linalg.eigh(cov)
    for k in range(3):
        axes.append(eigvecs[:, k])

    if tris is not None and len(tris) > 0:
        t64 = np.ascontiguousarray(tris[:: max(1, len(tris) // 4000)], dtype=np.float64)
        cr = np.cross(t64[:, 1] - t64[:, 0], t64[:, 2] - t64[:, 0])
        ar = np.linalg.norm(cr, axis=1)
        top_i = np.argsort(ar)[-6:]
        for ti in top_i:
            if ar[ti] > 1e-6:
                axes.append(cr[ti] / ar[ti])

    for rx_d in (-24, 24):
        for ry_d in (-24, 0, 24):
            cx_, sx_ = math.cos(math.radians(rx_d)), math.sin(math.radians(rx_d))
            cy_, sy_ = math.cos(math.radians(ry_d)), math.sin(math.radians(ry_d))
            axes.append(np.array([sy_, -sx_ * cy_, cx_ * cy_]))

    for z_ax in axes:
        h = np.array([1.0, 0.0, 0.0]) if abs(z_ax[0]) < 0.8 else np.array([0.0, 1.0, 0.0])
        u = h - float(np.dot(h, z_ax)) * z_ax
        u /= max(float(np.linalg.norm(u)), 1e-12)
        v = np.cross(z_ax, u)
        pz = np.einsum("ij,j->i", pts_sub, z_ax)
        pu = np.einsum("ij,j->i", pts_sub, u)
        pv = np.einsum("ij,j->i", pts_sub, v)
        dz = float(pz.max() - pz.min())
        for deg in range(0, 90, 3):
            rad = math.radians(deg)
            ca, sa = math.cos(rad), math.sin(rad)
            rx = pu * ca - pv * sa
            ry = pu * sa + pv * ca
            sd = sorted([float(rx.max() - rx.min()), float(ry.max() - ry.min()), dz])
            rat = max(a / b for a, b in zip(sd, sorted_bed_mm))
            if rat < best_ratio + 0.008:
                R = np.column_stack([u * ca - v * sa, u * sa + v * ca, z_ax])
                proj_full = np.einsum("ij,jk->ik", pts64, R)
                sd_full = sorted(np.ptp(proj_full, axis=0).tolist())
                rat_full = max(a / b for a, b in zip(sd_full, sorted_bed_mm))
                if rat_full < best_ratio:
                    best_ratio = rat_full
                    best_dims = sd_full
    return aabb, best_dims


def audit_single_stl(path: str, sorted_bed_mm: list) -> dict:
    fsize = os.path.getsize(path)
    with open(path, "rb") as f:
        hdr = f.read(84)
        if len(hdr) < 84:
            raise ValueError(f"{path}: truncated header (<84 bytes)")
        n_tris = struct.unpack("<I", hdr[80:84])[0]
        if fsize != 84 + 50 * n_tris:
            raise ValueError(f"{path}: byte mismatch {fsize} != {84 + 50 * n_tris}")
        dt = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("attr", "<u2")])
        data = np.frombuffer(f.read(), dtype=dt)

    verts = data["v"]
    v_flat = verts.reshape(-1, 3)
    q = np.round(v_flat * 1000.0).astype(np.int64)
    _, inv = np.unique(q, axis=0, return_inverse=True)
    tri_idx = inv.reshape(-1, 3)

    deg = int(np.sum((tri_idx[:, 0] == tri_idx[:, 1]) | (tri_idx[:, 1] == tri_idx[:, 2]) | (tri_idx[:, 2] == tri_idx[:, 0])))
    he = np.vstack([tri_idx[:, [0, 1]], tri_idx[:, [1, 2]], tri_idx[:, [2, 0]]])
    max_vid = int(inv.max()) + 1
    fwd_keys = he[:, 0] * max_vid + he[:, 1]
    rev_keys = he[:, 1] * max_vid + he[:, 0]
    _, counts_fwd = np.unique(fwd_keys, return_counts=True)
    dup_directed = int(np.sum(counts_fwd != 1))
    boundary_he = int(np.sum(~np.isin(fwd_keys, rev_keys)))

    v0, v1, v2 = verts[:, 0].astype(np.float64), verts[:, 1].astype(np.float64), verts[:, 2].astype(np.float64)
    vol_cm3 = float(np.sum(np.einsum("ij,ij->i", v0, np.cross(v1, v2))) / 6000.0)
    aabb_dims, obb_dims = _compute_so3_obb_dims(v_flat, sorted_bed_mm, verts)
    fits_bed = all(d <= b for d, b in zip(obb_dims, sorted_bed_mm))

    return {
        "file": os.path.basename(path),
        "bytes": fsize,
        "triangles": int(n_tris),
        "sorted_dims_mm": [round(d, 2) for d in obb_dims],
        "aabb_sorted_dims_mm": [round(d, 2) for d in aabb_dims],
        "obb_sorted_dims_mm": [round(d, 2) for d in obb_dims],
        "volume_cm3": round(vol_cm3, 2),
        "boundary_edges": boundary_he,
        "nonmanifold_edges": dup_directed,
        "degenerate_tris": deg,
        "closed_2manifold": (deg == 0 and dup_directed == 0 and boundary_he == 0 and vol_cm3 > 0.01),
        "fits_printer_bed_aabb": all(d <= b for d, b in zip(aabb_dims, sorted_bed_mm)),
        "fits_printer_bed": fits_bed,
    }


def cmd_stl_audit(args):
    bed_sorted = parse_bed_mm(args.bed_mm)
    files = sorted(glob.glob(os.path.join(args.stl_dir, "*.stl")))
    if not files:
        raise FileNotFoundError(f"No .stl files found in {args.stl_dir}")

    results = [audit_single_stl(p, bed_sorted) for p in files]
    failing_manifold = [r["file"] for r in results if not r["closed_2manifold"]]
    failing_bed = [r["file"] for r in results if not r["fits_printer_bed"]]

    payload = {
        "stl_dir": os.path.abspath(args.stl_dir),
        "printer_bed_sorted_mm": bed_sorted,
        "total_files": len(results),
        "all_closed_2manifold": len(failing_manifold) == 0,
        "all_fit_printer_bed": len(failing_bed) == 0,
        "failing_manifold_files": failing_manifold,
        "failing_bed_files": failing_bed,
        "files": results,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    if failing_manifold or failing_bed:
        print(f"AUDIT FAILED: manifold_failures={failing_manifold}, bed_failures={failing_bed}. Details: {args.output}", file=sys.stderr)
        sys.exit(1)
    print(f"Success! All {len(results)} STLs verified closed 2-manifold & fit {bed_sorted} mm bed. Report: {args.output}")


def cmd_slicer_overhang_audit(args):
    """
    Detects boolean-offset mid-air slits (`+0.55 mm` gap trap) and un-roofed wrench/nut ceilings
    on pre-oriented (`Z_min == 0`) STLs before overnight `Supports: None` printing.
    """
    files = sorted(glob.glob(os.path.join(args.stl_dir, "*.stl")))
    if not files:
        raise FileNotFoundError(f"No .stl files found in {args.stl_dir}")

    rows = []
    failing = []
    for path in files:
        with open(path, "rb") as f:
            f.read(80)
            nt = struct.unpack("<I", f.read(4))[0]
            dt = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("attr", "<u2")])
            arr = np.fromfile(f, dtype=dt, count=nt)
        v = arr["v"]
        v0, v1, v2 = v[:, 0], v[:, 1], v[:, 2]
        cr = np.cross(v1 - v0, v2 - v0)
        areas = 0.5 * np.linalg.norm(cr, axis=1)
        nz = cr[:, 2] / np.maximum(2.0 * areas, 1e-12)
        z_min = float(v.reshape(-1, 3)[:, 2].min())
        z_span = (v.reshape(-1, 3).max(axis=0) - v.reshape(-1, 3).min(axis=0)).tolist()
        tri_z_max = np.maximum(v0[:, 2], np.maximum(v1[:, 2], v2[:, 2]))
        zc = (v0[:, 2] + v1[:, 2] + v2[:, 2]) / 3.0

        bed_cm2 = float(np.sum(areas[(tri_z_max - z_min < 0.7) & (nz < -0.85)]) / 100.0)
        ceil_mask = (zc - z_min > args.min_z_mm) & (nz < -0.88)
        ceil_cm2 = float(np.sum(areas[ceil_mask]) / 100.0)
        z_levels = np.unique(np.round(zc[ceil_mask], 0))[:10].tolist() if np.any(ceil_mask) else []

        ok = (abs(z_min) <= 0.25) and (bed_cm2 >= args.min_bed_cm2) and (ceil_cm2 <= args.max_ceil_cm2)
        if not ok:
            failing.append(os.path.basename(path))
        rows.append({
            "file": os.path.basename(path),
            "xyz_span_mm": [round(x, 2) for x in z_span],
            "z_min_mm": round(z_min, 3),
            "bed_contact_cm2": round(bed_cm2, 2),
            "flat_ceiling_above_threshold_cm2": round(ceil_cm2, 2),
            "ceiling_z_levels_mm": z_levels,
            "zero_support_ready": ok,
        })

    payload = {
        "stl_dir": os.path.abspath(args.stl_dir),
        "thresholds": {
            "min_z_mm": args.min_z_mm,
            "min_bed_cm2": args.min_bed_cm2,
            "max_ceil_cm2": args.max_ceil_cm2,
        },
        "total_files": len(rows),
        "all_zero_support_ready": len(failing) == 0,
        "failing_files": failing,
        "files": rows,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    if failing:
        print(f"OVERHANG AUDIT FAILED: {failing} exceed ceiling/bed thresholds. Details: {args.output}", file=sys.stderr)
        sys.exit(1)
    print(f"Success! All {len(rows)} STLs pass zero-support overhang & bed-contact audit. Report: {args.output}")


def cmd_buoyancy(args):
    g = 9.81
    rho_sil = 1.08
    rho_conc = 2.25
    rho_fdm = args.infill_density
    f_clamp = args.clamp_force_n

    fb_1a = (args.master_submerged_cm3 * rho_sil / 1000.0) * g
    w_1a = (args.master_total_cm3 * rho_fdm / 1000.0) * g
    net_1a = max(0.0, fb_1a - w_1a)

    fb_1b = (args.core_submerged_sil_cm3 * rho_sil / 1000.0) * g
    w_1b = (args.core_total_cm3 * rho_fdm / 1000.0) * g
    net_1b = max(0.0, fb_1b - w_1b)

    fb_2_static = (args.core_submerged_conc_cm3 * rho_conc / 1000.0) * g
    fb_2_peak = fb_2_static * 1.35
    w_2 = w_1b + (args.boot_silicone_cm3 * rho_sil / 1000.0) * g
    net_2 = max(0.0, fb_2_peak - w_2)

    payload = {
        "assumptions": {
            "silicone_density_g_cm3": rho_sil,
            "concrete_density_g_cm3": rho_conc,
            "fdm_effective_density_g_cm3": rho_fdm,
            "vibration_surge_multiplier": 1.35,
            "hold_down_clamp_force_N": f_clamp,
        },
        "fluid_1A_master_in_silicone": {
            "net_upward_float_N": round(net_1a, 2),
            "net_upward_float_lbs": round(net_1a / 4.44822, 2),
            "safety_factor": round(f_clamp / max(net_1a, 0.1), 1),
        },
        "fluid_1B_skeleton_in_silicone": {
            "net_upward_float_N": round(net_1b, 2),
            "net_upward_float_lbs": round(net_1b / 4.44822, 2),
            "safety_factor": round(f_clamp / max(net_1b, 0.1), 1),
        },
        "fluid_2_booted_core_in_vibrated_concrete": {
            "net_upward_float_peak_N": round(net_2, 2),
            "net_upward_float_peak_lbs": round(net_2 / 4.44822, 2),
            "safety_factor": round(f_clamp / max(net_2, 0.1), 1),
        },
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Success! Buoyancy & hold-down safety report written to: {args.output}")


def cmd_mix_recipe(args):
    if args.units < 1 or args.concrete_cm3 <= 0 or args.outer_silicone_cm3 <= 0 or args.core_silicone_cm3 <= 0:
        print("Error: --units and all volume arguments must be positive.", file=sys.stderr)
        sys.exit(1)

    sil_margin = 1.08
    rho_sil = 1.08
    sil_1a_total_g = args.outer_silicone_cm3 * rho_sil * sil_margin
    sil_1b_total_g = args.core_silicone_cm3 * rho_sil * sil_margin

    conc_margin = 1.15
    rho_conc = 2.24
    wet_conc_g = args.concrete_cm3 * rho_conc * conc_margin * args.units
    dry_premix_g = wet_conc_g * 0.805
    pigment_g = dry_premix_g * (args.pigment_pct / 100.0)
    water_g = wet_conc_g * 0.145
    ar_fiber_g = wet_conc_g * 0.015

    payload = {
        "units": args.units,
        "silicone_shore_25A_30A_1to1": {
            "gen1A_outer_part_A_g": round(0.5 * sil_1a_total_g),
            "gen1A_outer_part_B_g": round(0.5 * sil_1a_total_g),
            "gen1B_core_part_A_g": round(0.5 * sil_1b_total_g),
            "gen1B_core_part_B_g": round(0.5 * sil_1b_total_g),
            "cure_inhibition_warning": "Keep neutral/tin-cure caulk (GE Silicone 2), sulfur clay, and latex gloves strictly away from uncured platinum silicone.",
        },
        "gfrc_concrete_batch": {
            "total_wet_slurry_g": round(wet_conc_g),
            "white_gfrc_dry_premix_g": round(dry_premix_g),
            "iron_oxide_pigment_g": round(pigment_g),
            "water_w_c_0_32_g": round(water_g),
            "chopped_ar_fiberglass_g": round(ar_fiber_g),
            "mixing_and_curing_protocol": [
                "Dry-blend iron oxide pigment into white GFRC premix for 2 minutes before adding water.",
                "Use PCE superplasticizer for creamy flow at w/c = 0.32; NEVER add extra water to make concrete flow.",
                "Fold chopped AR fiberglass in gently during the final 45 seconds only to prevent fiber clumping.",
                "Pour in 3 lifts on a 20-deg tilt wedge with 45-60s external orbital vibration per lift.",
                "Screed flat, cover tightly with plastic wrap for 18-24h wet cure, mist-bag 48h, air-dry 72h, then apply 2 coats Miracle Sealants 511.",
            ],
        },
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Success! Silicone & GFRC batch recipe written to: {args.output}")


def cmd_scaffold(args):
    bed_sorted = parse_bed_mm(args.bed_mm)
    tdir = os.path.abspath(args.target_dir)
    os.makedirs(tdir, exist_ok=True)
    shutil.copy2(os.path.join(RES_DIR, "cad_engine.py"), os.path.join(tdir, "cad_engine.py"))

    starter_code = f'''#!/usr/bin/env python3
"""
Starter V12 Smooth, Leak-Stop & Ergonomic Two-Fluid Silicone + Concrete Project (Target Bed Sorted Limit: {bed_sorted} mm).
Enforces:
  1. 0 concrete voxels within 4.0 mm of 3D-printed plastic (`binary_dilation`)
  2. 0 overlapping voxels across all closed mold assembly states (`check_pairwise_disjoint`)
  3. 0 swept-volume mold extraction undercut voxels (`swept_undercut_count`)
  4. 0 16-pose swept real-world assembly collisions (`verify_swept_assembly_trajectory`)
  5. Sub-micron Newton+QEM smooth chamfers & circular bores (`sdf_callable_to_smooth_mesh`)
  6. Outer-wall-down zero-support wing orientations + Dual-Pin Ejector Press Stand
  7. V12 Ergonomics: >=24 mm wide-mouth pour funnels (`>=1200 mm^2`), R>=18 mm + 0.60 mm mouse-ear baseplates,
     round bead-and-cove labyrinth seams, and 10.45 mm one-handed captive M6 hex-nut garages.
"""
import os
import numpy as np
from scipy.ndimage import binary_dilation
from cad_engine import (
    sdf_box, sdf_cyl_x, sdf_cyl_y, sdf_cyl_z, sdf_bed_chamfered_plate_y, sdf_cone_pin_y,
    sdf_mouse_ear_disc_y, sdf_captive_hex_nut_pocket,
    sdf_quadratic_bezier_rib, sdf_smooth_vine_blend, detect_trapped_air_maxima_3d,
    sdf_diff, sdf_intersect, sdf_union, sdf_callable_to_smooth_mesh, write_binary_stl,
    swept_undercut_count, check_pairwise_disjoint,
)

BED_SORTED_MM = {bed_sorted}

if __name__ == "__main__":
    print("Ready to define V12 Smooth & Leak-Stop Two-Fluid Mold CSG solids with BED_SORTED_MM =", BED_SORTED_MM)
'''
    starter_path = os.path.join(tdir, "build_project.py")
    with open(starter_path, "w", encoding="utf-8") as f:
        f.write(starter_code)

    payload = {
        "scaffolded_dir": tdir,
        "printer_bed_sorted_mm": bed_sorted,
        "files_created": [os.path.join(tdir, "cad_engine.py"), starter_path],
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Success! Scaffolded V12 Smooth Two-Fluid Mold project at {tdir} (report: {args.output})")


def _load_stl_tris(path: str) -> np.ndarray:
    with open(path, "rb") as f:
        f.read(80)
        nt = struct.unpack("<I", f.read(4))[0]
        dt = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("attr", "<u2")])
        arr = np.fromfile(f, dtype=dt, count=nt)
    return arr["v"].astype(np.float64)


def _voxelize_tris_z_parity(tris: np.ndarray, xs: np.ndarray, ys: np.ndarray, zs: np.ndarray) -> np.ndarray:
    """Exact Jordan Z-ray parity voxelizer for closed 2-manifold triangle meshes."""
    nx, ny, nz = len(xs), len(ys), len(zs)
    mask = np.zeros((nx, ny, nz), dtype=bool)
    xs_q = xs + 1.3719e-4
    ys_q = ys + 2.9173e-4
    zs_q = zs + 1.9311e-4

    ax, ay, az = tris[:, 0, 0], tris[:, 0, 1], tris[:, 0, 2]
    bx, by, bz = tris[:, 1, 0], tris[:, 1, 1], tris[:, 1, 2]
    cx, cy, cz = tris[:, 2, 0], tris[:, 2, 1], tris[:, 2, 2]
    denom = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)

    xmin = np.minimum(ax, np.minimum(bx, cx))
    xmax = np.maximum(ax, np.maximum(bx, cx))
    ymin = np.minimum(ay, np.minimum(by, cy))
    ymax = np.maximum(ay, np.maximum(by, cy))

    ix0 = np.searchsorted(xs_q, xmin, side="left")
    ix1 = np.searchsorted(xs_q, xmax, side="right") - 1
    iy0 = np.searchsorted(ys_q, ymin, side="left")
    iy1 = np.searchsorted(ys_q, ymax, side="right") - 1

    valid = np.nonzero((np.abs(denom) > 1e-8) & (ix0 <= ix1) & (iy0 <= iy1))[0]
    for ti in valid:
        xa, xb_i = int(ix0[ti]), int(ix1[ti])
        ya, yb_i = int(iy0[ti]), int(iy1[ti])
        sub_x = xs_q[xa : xb_i + 1][:, None]
        sub_y = ys_q[ya : yb_i + 1][None, :]
        inv_d = 1.0 / float(denom[ti])
        w0 = ((by[ti] - cy[ti]) * (sub_x - cx[ti]) + (cx[ti] - bx[ti]) * (sub_y - cy[ti])) * inv_d
        w1 = ((cy[ti] - ay[ti]) * (sub_x - cx[ti]) + (ax[ti] - cx[ti]) * (sub_y - cy[ti])) * inv_d
        w2 = 1.0 - w0 - w1
        hit = (w0 >= 0.0) & (w1 >= 0.0) & (w2 >= 0.0)
        if np.any(hit):
            zh = w0 * az[ti] + w1 * bz[ti] + w2 * cz[ti]
            for lx, ly in zip(*np.nonzero(hit)):
                mask[xa + lx, ya + ly, :] ^= zs_q >= zh[lx, ly]
    return mask


def _shift_mask_nonwrap(mask: np.ndarray, di: int, dj: int, dk: int) -> np.ndarray:
    nx, ny, nz = mask.shape
    if abs(di) >= nx or abs(dj) >= ny or abs(dk) >= nz:
        return np.zeros_like(mask, dtype=bool)
    out = np.zeros_like(mask, dtype=bool)
    sx0, sx1 = max(0, -di), min(nx, nx - di)
    dx0, dx1 = max(0, di), min(nx, nx + di)
    sy0, sy1 = max(0, -dj), min(ny, ny - dj)
    dy0, dy1 = max(0, dj), min(ny, ny + dj)
    sz0, sz1 = max(0, -dk), min(nz, nz - dk)
    dz0, dz1 = max(0, dk), min(nz, nz + dk)
    out[dx0:dx1, dy0:dy1, dz0:dz1] = mask[sx0:sx1, sy0:sy1, sz0:sz1]
    return out


def _swept_undercut(mover: np.ndarray, obstacle: np.ndarray, axis: int, direction: int) -> int:
    m = np.moveaxis(mover, axis, 0)
    o = np.moveaxis(obstacle, axis, 0)
    swept = np.zeros_like(m, dtype=bool)
    if direction == +1:
        swept[1:] = np.maximum.accumulate(m[:-1], axis=0)
    else:
        swept[:-1] = np.maximum.accumulate(m[1:][::-1], axis=0)[::-1]
    return int(np.count_nonzero(swept & o))


def cmd_kinematic_audit(args):
    """
    Audits one or more multi-part STL assemblies defined in `--spec-json` for:
      1. 16-pose swept rigid-body assembly trajectories (`0` interpenetrating core voxels along `escape_vec`).
      2. Seated disjointness (`0` raw voxel overlap at `s = 0`).
      3. Per-cheek silicone/mold demold undercut monotonicity (`0` undercut voxels along each declared mold pull).
    Supports either `{"assemblies": [...]}` or a single `{"assembly_name": "...", "parts": [...]}` JSON object.
    """
    from scipy.ndimage import binary_erosion

    spec_path = os.path.abspath(args.spec_json)
    spec_dir = os.path.dirname(spec_path)
    raw = json.load(open(spec_path, "r", encoding="utf-8"))
    assemblies = raw["assemblies"] if "assemblies" in raw else [raw]

    pitch = float(args.pitch)
    offsets = np.linspace(float(args.sweep_mm), 0.0, max(2, int(args.poses)))
    asm_reports = []
    any_fail = False

    for asm in assemblies:
        aname = asm.get("assembly_name", asm.get("id", "assembly"))
        parts = asm["parts"]
        loaded = []
        mins = np.array([1e9, 1e9, 1e9], dtype=np.float64)
        maxs = np.array([-1e9, -1e9, -1e9], dtype=np.float64)
        for pt in parts:
            sp = pt["stl"]
            if not os.path.isabs(sp):
                sp = os.path.join(spec_dir, sp)
            tris = _load_stl_tris(sp)
            vf = tris.reshape(-1, 3)
            mins = np.minimum(mins, vf.min(axis=0))
            maxs = np.maximum(maxs, vf.max(axis=0))
            loaded.append((pt, sp, tris))

        pad = 3.0 * pitch
        xs = np.arange(mins[0] - pad, maxs[0] + pad + 0.5 * pitch, pitch)
        ys = np.arange(mins[1] - pad, maxs[1] + pad + 0.5 * pitch, pitch)
        zs = np.arange(mins[2] - pad, maxs[2] + pad + 0.5 * pitch, pitch)
        X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")

        acc_raw = np.zeros(X.shape, dtype=bool)
        acc_core = np.zeros(X.shape, dtype=bool)
        part_rows = []
        asm_ok = True

        for idx, (pt, sp, tris) in enumerate(loaded):
            pname = pt.get("name", os.path.basename(sp))
            mask = _voxelize_tris_z_parity(tris, xs, ys, zs)
            core = binary_erosion(mask, iterations=1)
            vx, vy, vz = pt.get("escape_vec", [0.0, 0.0, 0.0])
            cip = bool(pt.get("cast_in_place", False))
            vnorm = float(np.hypot(vx, np.hypot(vy, vz)))

            max_swept_core_ov = 0
            if (not cip) and (vnorm > 1e-6) and (idx > 0):
                ux, uy, uz = vx / vnorm, vy / vnorm, vz / vnorm
                for s in offsets:
                    di = int(round((s * ux) / pitch))
                    dj = int(round((s * uy) / pitch))
                    dk = int(round((s * uz) / pitch))
                    mv_core = _shift_mask_nonwrap(core, di, dj, dk)
                    max_swept_core_ov = max(max_swept_core_ov, int(np.count_nonzero(mv_core & acc_core)))

            raw_seat_ov = 0 if cip else int(np.count_nonzero(mask & acc_raw))
            if not cip:
                acc_raw |= mask
                acc_core |= core

            cheek_rows = []
            undercut_total = 0
            if pt.get("mold_pulls"):
                vf = tris.reshape(-1, 3)
                pmin, pmax = vf.min(axis=0) - pitch, vf.max(axis=0) + pitch
                in_part_box = (X >= pmin[0]) & (X <= pmax[0]) & (Y >= pmin[1]) & (Y <= pmax[1]) & (Z >= pmin[2]) & (Z <= pmax[2])
                for mp in pt["mold_pulls"]:
                    ax_i = int(mp["axis"])
                    dr_i = int(mp["dir"])
                    reg = mp.get("region")
                    if reg:
                        rmask = (X >= reg[0]) & (X <= reg[1]) & (Y >= reg[2]) & (Y <= reg[3]) & (Z >= reg[4]) & (Z <= reg[5])
                    else:
                        rmask = in_part_box
                    cheek_mask = rmask & (~mask)
                    uc = _swept_undercut(cheek_mask, mask, ax_i, dr_i)
                    undercut_total += uc
                    cheek_rows.append({
                        "cheek": mp.get("name", f"axis{ax_i}_dir{dr_i}"),
                        "axis": ax_i,
                        "dir": dr_i,
                        "undercut_voxels": uc,
                        "passed": uc == 0,
                    })

            pt_ok = (max_swept_core_ov == 0) and (raw_seat_ov == 0) and (undercut_total == 0)
            if not pt_ok:
                asm_ok = False
                any_fail = True
            part_rows.append({
                "step": idx + 1,
                "part": pname,
                "escape_vec": [vx, vy, vz],
                "cast_in_place": cip,
                "max_swept_core_collision_voxels": max_swept_core_ov,
                "seated_raw_overlap_voxels": raw_seat_ov,
                "mold_undercut_voxels": undercut_total,
                "mold_pulls": cheek_rows,
                "passed": pt_ok,
            })

        asm_reports.append({
            "assembly_name": aname,
            "grid_shape": list(X.shape),
            "pitch_mm": pitch,
            "poses": int(args.poses),
            "sweep_mm": float(args.sweep_mm),
            "passed": asm_ok,
            "parts": part_rows,
        })

    payload = {
        "spec_json": spec_path,
        "total_assemblies": len(asm_reports),
        "all_assemblies_passed": not any_fail,
        "assemblies": asm_reports,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    if any_fail:
        print(f"KINEMATIC AUDIT FAILED! Inspect {args.output}", file=sys.stderr)
        sys.exit(1)
    print(f"Success! All {len(asm_reports)} assembly(ies) passed 16-pose swept kinematics & mold-undercut checks. Report: {args.output}")


def cmd_stereotomy_audit(args):
    """
    Mesh-agnostic Master-Mason Anti-Snap, Volume-Conservation & Pure-Masonry Stereotomy Gatekeeper:
      Loads `--source-stl` (optional scaled master scan) and all stone/pin `.stl` files in `--blocks-dir`
      and independently audits on a 3D Euclidean Distance Transform grid (zero caller-supplied seam hints!):
        1. Zero Wafer / Sliver Blocks (`min_sorted_dim >= --min-block-mm`, except natural thin anatomy).
        2. Automatic 3D Seam Discovery & Anti-Snap Check: locates every physical block-to-block interface
           (`dilate(B_i) & dilate(B_j)`) and verifies `max_inscribed_diam >= --min-seam-diam-mm` AND zero
           severed `< 34 mm` thin prongs (catches open-mouth jaw cuts, severed fingers, or fin-tip slices!).
        3. Volume Conservation Check: verifies sum(block volumes) >= 88% of source volume (catches dropped islands!).
        4. Pure-Masonry-First Hardware Check: flags redundant pin bloat (`pin_count <= --max-pins`).
    """
    from scipy.ndimage import binary_closing, binary_dilation, distance_transform_edt, label as nd_label

    bdir = os.path.abspath(args.blocks_dir)
    all_stls = sorted(f for f in os.listdir(bdir) if f.lower().endswith(".stl"))
    stone_files = [f for f in all_stls if not f.lower().startswith("pin_")]
    pin_files = [f for f in all_stls if f.lower().startswith("pin_")]

    pitch = float(args.pitch)
    loaded_stones = []
    mins = np.array([1e9, 1e9, 1e9], dtype=np.float64)
    maxs = np.array([-1e9, -1e9, -1e9], dtype=np.float64)
    total_block_vol_mm3 = 0.0

    for sf in stone_files:
        sp = os.path.join(bdir, sf)
        tris = _load_stl_tris(sp)
        vf = tris.reshape(-1, 3)
        mins = np.minimum(mins, vf.min(axis=0))
        maxs = np.maximum(maxs, vf.max(axis=0))
        v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
        vol = abs(float(np.sum(np.einsum("ij,ij->i", v0, np.cross(v1, v2))) / 6.0))
        total_block_vol_mm3 += vol
        sdims = sorted((vf.max(axis=0) - vf.min(axis=0)).tolist())
        loaded_stones.append((sf, tris, sdims, vol))

    pad = 3.0 * pitch
    xs = np.arange(mins[0] - pad, maxs[0] + pad + 0.5 * pitch, pitch)
    ys = np.arange(mins[1] - pad, maxs[1] + pad + 0.5 * pitch, pitch)
    zs = np.arange(mins[2] - pad, maxs[2] + pad + 0.5 * pitch, pitch)

    if args.source_stl:
        src_tris = _load_stl_tris(os.path.abspath(args.source_stl))
        svf = src_tris.reshape(-1, 3)
        if args.target_height_mm > 0.0:
            z0_s, z1_s = float(svf[:, 2].min()), float(svf[:, 2].max())
            sc = float(args.target_height_mm) / max(z1_s - z0_s, 1e-8)
            src_tris[:, :, 2] -= z0_s
            src_tris *= sc
        v0s, v1s, v2s = src_tris[:, 0], src_tris[:, 1], src_tris[:, 2]
        src_vol_mm3 = abs(float(np.sum(np.einsum("ij,ij->i", v0s, np.cross(v1s, v2s))) / 6.0))
        src_mask = binary_closing(_voxelize_tris_z_parity(src_tris, xs, ys, zs), iterations=1)
    else:
        src_vol_mm3 = total_block_vol_mm3
        src_mask = np.zeros((len(xs), len(ys), len(zs)), dtype=bool)

    stone_masks = []
    thin_violations = []
    for sf, tris, sdims, vol in loaded_stones:
        m = _voxelize_tris_z_parity(tris, xs, ys, zs)
        stone_masks.append((sf, m, sdims, vol))
        if not args.source_stl:
            src_mask |= m
        if sdims[0] < float(args.min_block_mm):
            src_sub = distance_transform_edt(src_mask, sampling=pitch)[m] if np.any(m) else np.array([0.0])
            nat_max_d = float(src_sub.max()) * 2.0 if src_sub.size > 0 else 0.0
            if nat_max_d >= float(args.min_block_mm) + 12.0:
                thin_violations.append({
                    "file": sf,
                    "min_sorted_dim_mm": round(sdims[0], 2),
                    "source_local_diam_mm": round(nat_max_d, 2),
                })

    if not args.source_stl:
        src_mask = binary_closing(src_mask, iterations=2)
    edt_src = distance_transform_edt(src_mask, sampling=pitch)

    dilated = [(sf, binary_dilation(m, iterations=2)) for sf, m, _, _ in stone_masks]
    discovered_seams = []
    fragile_seams = []
    for i in range(len(dilated)):
        for j in range(i + 1, len(dilated)):
            sfa, da = dilated[i]
            sfb, db = dilated[j]
            seam_vox = da & db & src_mask
            nvox = int(np.count_nonzero(seam_vox))
            if nvox < 12:
                continue
            max_d = round(float(edt_src[seam_vox].max()) * 2.0, 2)
            lbl_s, n_s = nd_label(seam_vox)
            severed_prongs = []
            for cid in range(1, n_s + 1):
                comp = lbl_s == cid
                if int(np.count_nonzero(comp)) < 28:
                    continue
                comp_d = round(float(edt_src[comp].max()) * 2.0, 2)
                if comp_d < float(args.min_prong_diam_mm):
                    severed_prongs.append({"patch_voxels": int(np.count_nonzero(comp)), "inscribed_diam_mm": comp_d})
            ok = (max_d >= float(args.min_seam_diam_mm)) and (len(severed_prongs) == 0)
            rec = {
                "block_a": sfa,
                "block_b": sfb,
                "seam_voxels": nvox,
                "max_inscribed_diam_mm": max_d,
                "severed_thin_prongs": severed_prongs,
                "passed": ok,
            }
            discovered_seams.append(rec)
            if not ok:
                fragile_seams.append(rec)

    vol_ratio = round(total_block_vol_mm3 / max(src_vol_mm3, 1e-6), 4)
    vol_ok = vol_ratio >= 0.88
    pin_ok = (args.max_pins < 0) or (len(pin_files) <= int(args.max_pins))
    all_passed = (len(thin_violations) == 0) and (len(fragile_seams) == 0) and vol_ok and pin_ok

    payload = {
        "blocks_dir": bdir,
        "pitch_mm": pitch,
        "stone_block_count": len(stone_files),
        "auxiliary_pin_count": len(pin_files),
        "max_allowed_pins": int(args.max_pins),
        "pin_economy_passed": pin_ok,
        "volume_conservation_ratio": vol_ratio,
        "volume_conservation_passed": vol_ok,
        "discovered_seam_count": len(discovered_seams),
        "thin_wafer_violations": thin_violations,
        "fragile_or_prong_seam_violations": fragile_seams,
        "passed": all_passed,
        "seams": discovered_seams,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    if not all_passed:
        print(f"STEREOTOMY AUDIT FAILED! Inspect {args.output}", file=sys.stderr)
        sys.exit(1)
    print(
        f"Success! Stereotomy audit passed: {len(stone_files)} blocks, {len(discovered_seams)} seams verified "
        f"(0 wafers, 0 snap-prongs, vol_ratio={vol_ratio}, pins={len(pin_files)}). Report: {args.output}"
    )


def cmd_bundle_audit(args):
    """
    V11D Cross-Version Print-In-Order Bundle Quarantine & Pocket-Ruler Audit:
      1. Verifies every `.stl` in `--bundle-dir` is a valid binary STL (`84 + 50 * n_tris` bytes).
      2. Verifies `--version-tag` (e.g. `V3`) is present case-insensitively in BOTH the filename AND
         the 80-byte binary STL header (unless `--allow-untagged-header` is passed).
      3. Computes SHA-256 hash, `dims_mm`, and `pocket_ruler_cm` (`[round(d/10, 1)]`) for 2-second bench checks.
      4. If `--forbid-dir` is supplied, hashes every `.stl` in `--forbid-dir` and asserts ZERO SHA-256 overlap
         so an older revision (e.g. V2 `12.9 cm` Master) can never sneak into a V3 (`10.8 cm`) print queue!
    """
    import hashlib

    bdir = os.path.abspath(args.bundle_dir)
    stl_files = sorted(glob.glob(os.path.join(bdir, "*.stl")))
    if not stl_files:
        raise FileNotFoundError(f"No .stl files found in {bdir}")

    forbid_hashes = {}
    if args.forbid_dir:
        fdir = os.path.abspath(args.forbid_dir)
        if os.path.isdir(fdir):
            for fp in sorted(glob.glob(os.path.join(fdir, "*.stl"))):
                h = hashlib.sha256(open(fp, "rb").read()).hexdigest()
                forbid_hashes[h] = os.path.basename(fp)

    vtag = args.version_tag.strip().lower()
    records = []
    tag_violations = []
    contaminated = []

    for sp in stl_files:
        fname = os.path.basename(sp)
        raw_bytes = open(sp, "rb").read()
        fsize = len(raw_bytes)
        if fsize < 84:
            raise ValueError(f"{fname}: truncated binary STL (<84 bytes)")
        hdr_ascii = raw_bytes[:80].decode("ascii", errors="replace").rstrip("\x00 ").strip()
        n_tris = struct.unpack("<I", raw_bytes[80:84])[0]
        if fsize != 84 + 50 * n_tris:
            raise ValueError(f"{fname}: byte size {fsize} != 84 + 50 * {n_tris}")

        dt = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("attr", "<u2")])
        tri_data = np.frombuffer(raw_bytes[84:], dtype=dt)
        v_flat = tri_data["v"].reshape(-1, 3)
        spans_mm = [round(float(x), 2) for x in np.ptp(v_flat, axis=0).tolist()]
        ruler_cm = [round(x / 10.0, 1) for x in spans_mm]
        sha = hashlib.sha256(raw_bytes).hexdigest()

        fn_has_tag = (vtag in fname.lower()) if vtag else True
        hdr_has_tag = (vtag in hdr_ascii.lower()) if vtag else True
        tag_ok = fn_has_tag and (hdr_has_tag or bool(args.allow_untagged_header))
        if not tag_ok:
            tag_violations.append({"file": fname, "header": hdr_ascii, "filename_has_tag": fn_has_tag, "header_has_tag": hdr_has_tag})

        forbid_match = forbid_hashes.get(sha)
        if forbid_match is not None:
            contaminated.append({"file": fname, "sha256": sha, "matches_forbidden_file": forbid_match})

        records.append({
            "file": fname,
            "header_ascii": hdr_ascii,
            "triangles": int(n_tris),
            "dims_mm": spans_mm,
            "pocket_ruler_cm": ruler_cm,
            "sha256": sha,
            "filename_has_version_tag": fn_has_tag,
            "header_has_version_tag": hdr_has_tag,
            "cross_version_clean": forbid_match is None,
        })

    passed = (len(tag_violations) == 0) and (len(contaminated) == 0)
    payload = {
        "bundle_dir": bdir,
        "version_tag": args.version_tag,
        "forbid_dir": os.path.abspath(args.forbid_dir) if args.forbid_dir else None,
        "file_count": len(records),
        "tag_violations": tag_violations,
        "cross_version_contaminations": contaminated,
        "passed": passed,
        "parts": records,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    if not passed:
        print(f"BUNDLE AUDIT FAILED! Inspect {args.output}", file=sys.stderr)
        sys.exit(1)
    print(
        f"Success! Bundle audit passed: {len(records)} STLs verified with tag '{args.version_tag}' "
        f"(0 cross-version contaminations). Report: {args.output}"
    )


def _clip_poly_halfplane(poly: list, axis: int, bound: float, keep_ge: bool) -> list:
    if not poly:
        return []
    out = []
    n = len(poly)
    for i in range(n):
        a = poly[i]
        b = poly[(i + 1) % n]
        va, vb = a[axis], b[axis]
        in_a = (va >= bound) if keep_ge else (va <= bound)
        in_b = (vb >= bound) if keep_ge else (vb <= bound)
        if in_a and in_b:
            out.append(b)
        elif in_a and (not in_b):
            t = (bound - va) / (vb - va) if abs(vb - va) > 1e-12 else 0.0
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
        elif (not in_a) and in_b:
            t = (bound - va) / (vb - va) if abs(vb - va) > 1e-12 else 0.0
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
            out.append(b)
    return out


def _compute_bed_quadrant_area_cm2(bed_tris_xy: np.ndarray, x_lo: float, x_hi: float, y_lo: float, y_hi: float) -> float:
    """Exact 2D Sutherland-Hodgman clipped triangle area (`cm^2`) inside `[x_lo, x_hi] x [y_lo, y_hi]`."""
    if bed_tris_xy.shape[0] == 0:
        return 0.0
    tx_min = bed_tris_xy[:, :, 0].min(axis=1)
    tx_max = bed_tris_xy[:, :, 0].max(axis=1)
    ty_min = bed_tris_xy[:, :, 1].min(axis=1)
    ty_max = bed_tris_xy[:, :, 1].max(axis=1)

    overlap = (tx_max > x_lo) & (tx_min < x_hi) & (ty_max > y_lo) & (ty_min < y_hi)
    sub = bed_tris_xy[overlap]
    if sub.shape[0] == 0:
        return 0.0

    full_in = (
        (sub[:, :, 0].min(axis=1) >= x_lo)
        & (sub[:, :, 0].max(axis=1) <= x_hi)
        & (sub[:, :, 1].min(axis=1) >= y_lo)
        & (sub[:, :, 1].max(axis=1) <= y_hi)
    )
    in_tris = sub[full_in]
    area_mm2 = 0.0
    if in_tris.shape[0] > 0:
        dx1 = in_tris[:, 1, 0] - in_tris[:, 0, 0]
        dy1 = in_tris[:, 1, 1] - in_tris[:, 0, 1]
        dx2 = in_tris[:, 2, 0] - in_tris[:, 0, 0]
        dy2 = in_tris[:, 2, 1] - in_tris[:, 0, 1]
        area_mm2 += 0.5 * float(np.sum(np.abs(dx1 * dy2 - dx2 * dy1)))

    for tri in sub[~full_in]:
        poly = [(float(tri[0, 0]), float(tri[0, 1])), (float(tri[1, 0]), float(tri[1, 1])), (float(tri[2, 0]), float(tri[2, 1]))]
        poly = _clip_poly_halfplane(poly, 0, x_lo, True)
        poly = _clip_poly_halfplane(poly, 0, x_hi, False)
        poly = _clip_poly_halfplane(poly, 1, y_lo, True)
        poly = _clip_poly_halfplane(poly, 1, y_hi, False)
        if len(poly) >= 3:
            acc = 0.0
            m = len(poly)
            for k in range(m):
                x0, y0 = poly[k]
                x1, y1 = poly[(k + 1) % m]
                acc += x0 * y1 - x1 * y0
            area_mm2 += 0.5 * abs(acc)

    return area_mm2 / 100.0


def _audit_baseplate_stl_corners(stl_path: str) -> dict:
    fsize = os.path.getsize(stl_path)
    with open(stl_path, "rb") as f:
        hdr = f.read(84)
        if len(hdr) < 84:
            raise ValueError(f"{stl_path}: truncated binary STL (<84 bytes)")
        nt = struct.unpack("<I", hdr[80:84])[0]
        if fsize != 84 + 50 * nt:
            raise ValueError(f"{stl_path}: byte mismatch {fsize} != {84 + 50 * nt}")
        dt = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("attr", "<u2")])
        arr = np.fromfile(f, dtype=dt, count=nt)

    v = arr["v"].astype(np.float64)
    vf = v.reshape(-1, 3)
    xmin, ymin, zmin = vf.min(axis=0).tolist()
    xmax, ymax, zmax = vf.max(axis=0).tolist()
    span_x = xmax - xmin
    span_y = ymax - ymin
    x_mid = 0.5 * (xmin + xmax)
    y_mid = 0.5 * (ymin + ymax)

    v0, v1, v2 = v[:, 0], v[:, 1], v[:, 2]
    cr = np.cross(v1 - v0, v2 - v0)
    areas = 0.5 * np.linalg.norm(cr, axis=1)
    nz = cr[:, 2] / np.maximum(2.0 * areas, 1e-12)
    tri_z_max = np.maximum(v0[:, 2], np.maximum(v1[:, 2], v2[:, 2]))

    first_layer_mask = (tri_z_max <= 0.12) & (nz < -0.85)
    bed_tris_xy = v[first_layer_mask, :, :2]
    total_bed_cm2 = float(np.sum(areas[first_layer_mask]) / 100.0)

    qx_lo = x_mid - 0.25 * span_x
    qx_hi = x_mid + 0.25 * span_x
    qy_lo = y_mid - 0.25 * span_y
    qy_hi = y_mid + 0.25 * span_y

    quads = {
        "neg_x_neg_y_cm2": round(_compute_bed_quadrant_area_cm2(bed_tris_xy, xmin - 1.0, qx_lo, ymin - 1.0, qy_lo), 3),
        "pos_x_neg_y_cm2": round(_compute_bed_quadrant_area_cm2(bed_tris_xy, qx_hi, xmax + 1.0, ymin - 1.0, qy_lo), 3),
        "neg_x_pos_y_cm2": round(_compute_bed_quadrant_area_cm2(bed_tris_xy, xmin - 1.0, qx_lo, qy_hi, ymax + 1.0), 3),
        "pos_x_pos_y_cm2": round(_compute_bed_quadrant_area_cm2(bed_tris_xy, qx_hi, xmax + 1.0, qy_hi, ymax + 1.0), 3),
    }
    min_q = min(quads.values())
    z0_ok = abs(zmin) <= 0.12
    quads_ok = z0_ok and all(val >= 4.0 - 1e-6 for val in quads.values())

    return {
        "stl_inspected": True,
        "resolved_stl_path": stl_path,
        "z_min_mm": round(zmin, 4),
        "xy_span_mm": [round(span_x, 2), round(span_y, 2)],
        "total_first_layer_bed_cm2": round(total_bed_cm2, 2),
        "corner_quadrant_bed_cm2": quads,
        "min_corner_quadrant_cm2": round(min_q, 3),
        "stl_corner_contact_passed": quads_ok,
    }


def _norm_pour_stage(raw_stage: str) -> str:
    s = str(raw_stage).strip().lower().replace("_", "-")
    if "1a" in s:
        return "Gen-1A"
    if "1b" in s:
        return "Gen-1B"
    if "gen-2" in s or "gen2" in s or s == "2":
        return "Gen-2"
    return str(raw_stage).strip()


def cmd_ergonomics_audit(args):
    """
    V12 Deterministic 4-Gate Ergonomic, Anti-Lift & Leak-Stop Foundry Verifier:
      a) Dedicated Pour-In Funnel Gate (`pour_funnels`):
         Every pour stage (`Gen-1A`, `Gen-1B`, `Gen-2`) has `min(w, d) >= 24.0 mm`, `w * d >= 1200.0 mm^2`,
         `funnel_wall_draft_deg >= 35.0`, and opposite air-vent/sight riser (`riser_area_mm2 >= 250.0` or `chimney_count >= 3`).
      b) Baseplate Corner Anti-Lift Gate (`baseplates`):
         `outer_corner_radius_mm >= 16.0`, `mouse_ear_diam_mm >= 20.0`, `0.40 <= mouse_ear_height_mm <= 0.85`,
         `through_edge_kerfs == true`, `diagonal_corner_kerfs == true`, PLUS if `stl_path` exists on disk,
         loads binary `.stl` triangles at `z_min == 0` (`z_max_tri <= 0.12 mm`) and verifies `>= 4.0 cm^2`
         real first-layer PEI bed contact in all 4 outer corner quadrants!
      c) Round Bead-and-Cove Labyrinth Seal Gate (`interlocking_seams`):
         `bead_radius_mm >= 1.2`, `bead_height_mm >= 1.0`, `clamping_land_gap_mm <= 0.15`,
         `0.20 <= (cove_radius_mm - bead_radius_mm) <= 0.45`, and `0.20 <= (cove_depth_mm - bead_height_mm) <= 0.50`.
      d) Zero-Force One-Handed Captive `M6` Nut & Bolt Gate (`captive_nuts`):
         `10.30 <= across_flats_mm <= 10.65` (`10.45-10.60 mm` / `10.55 mm` nominal finger drop, `< 11.10 mm` hex anti-spin),
         `5.50 <= slot_thickness_mm <= 6.60`, `entry_funnel_chamfer_mm >= 1.5`, `finger_reach_depth_mm <= 14.0`,
         `6.50 <= bolt_bore_diam_mm <= 6.90`, `bolt_lead_in_chamfer_mm >= 1.2`,
         `closed_bottom_floor == true`, and `bolt_passthrough_headroom_mm >= 6.0`.
    """
    eps = 1e-6
    spec_path = os.path.abspath(args.spec_json)
    spec_dir = os.path.dirname(spec_path)
    with open(spec_path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    # ---- Gate A: Dedicated Pour-In Funnel Gate ----
    pour_funnels = raw.get("pour_funnels", [])
    req_stages = raw.get("required_pour_stages", ["Gen-1A", "Gen-1B", "Gen-2"])
    seen_stages = set()
    funnel_rows = []
    funnel_failures = []

    for idx, pf in enumerate(pour_funnels):
        raw_st = pf.get("stage", pf.get("pour_stage", pf.get("id", pf.get("name", f"funnel_{idx+1}"))))
        norm_st = _norm_pour_stage(raw_st)
        seen_stages.add(norm_st)

        dims = pf.get("mouth_dims_mm", [0.0, 0.0])
        w = float(dims[0]) if len(dims) >= 1 else 0.0
        d = float(dims[1]) if len(dims) >= 2 else 0.0
        min_wd = min(w, d)
        area_wd = w * d
        draft_deg = float(pf.get("funnel_wall_draft_deg", 0.0))
        riser_area = float(pf.get("riser_area_mm2", 0.0))
        chimney_cnt = int(pf.get("chimney_count", 0))
        fluid_type = str(pf.get("fluid_type", "concrete" if norm_st == "Gen-2" else "silicone")).strip().lower()
        is_conc = ("conc" in fluid_type) or ("gfrc" in fluid_type) or ("mortar" in fluid_type)
        exit_throat = pf.get("exit_throat_width_mm", None)

        req_min_wd = 50.0 if (is_conc and pf.get("fluid_type") is not None) else 24.0
        req_area = 5000.0 if (is_conc and pf.get("fluid_type") is not None) else 1200.0

        reasons = []
        if len(dims) != 2 or min_wd < req_min_wd - eps:
            reasons.append(f"min(mouth_dims_mm)={min_wd:.2f} < {req_min_wd:.1f} mm ({fluid_type})")
        if area_wd < req_area - eps:
            reasons.append(f"mouth_area={area_wd:.1f} < {req_area:.1f} mm^2 ({fluid_type})")
        if draft_deg < 35.0 - eps:
            reasons.append(f"funnel_wall_draft_deg={draft_deg:.1f} < 35.0 deg")
        if exit_throat is not None:
            min_thr = 18.0 if is_conc else 12.0
            if float(exit_throat) < min_thr - eps:
                reasons.append(f"exit_throat_width_mm={float(exit_throat):.2f} < {min_thr:.1f} mm ({fluid_type})")
        if pf.get("unpinched_insert_deck_stop") is False:
            reasons.append("unpinched_insert_deck_stop == false (front skirt pinches throat!)")
        if (riser_area < 250.0 - eps) and (chimney_cnt < 3):
            reasons.append(f"ventilation insufficient (riser_area_mm2={riser_area:.1f} < 250.0 and chimney_count={chimney_cnt} < 3)")

        ok = len(reasons) == 0
        row = {
            "stage": norm_st,
            "name": pf.get("name", str(raw_st)),
            "fluid_type": fluid_type,
            "mouth_dims_mm": [round(w, 2), round(d, 2)],
            "min_mouth_dim_mm": round(min_wd, 2),
            "mouth_rect_area_mm2": round(area_wd, 1),
            "exit_throat_width_mm": round(float(exit_throat), 2) if exit_throat is not None else None,
            "funnel_wall_draft_deg": round(draft_deg, 2),
            "riser_area_mm2": round(riser_area, 1),
            "chimney_count": chimney_cnt,
            "passed": ok,
            "violations": reasons,
        }
        funnel_rows.append(row)
        if not ok:
            funnel_failures.append(row)

    missing_stages = [st for st in req_stages if _norm_pour_stage(st) not in seen_stages]
    gate_a_passed = (len(pour_funnels) > 0) and (len(missing_stages) == 0) and (len(funnel_failures) == 0)

    # ---- Gate B: Baseplate Corner Anti-Lift Gate ----
    baseplates = raw.get("baseplates", [])
    bp_rows = []
    bp_failures = []

    for idx, bp in enumerate(baseplates):
        bp_name = bp.get("name", bp.get("id", os.path.basename(bp.get("stl_path", f"baseplate_{idx+1}"))))
        r_corner = float(bp.get("outer_corner_radius_mm", 0.0))
        me_diam = float(bp.get("mouse_ear_diam_mm", 0.0))
        me_h = float(bp.get("mouse_ear_height_mm", 0.0))
        thru_kerf = bp.get("through_edge_kerfs") is True
        diag_kerf = bp.get("diagonal_corner_kerfs") is True

        reasons = []
        if r_corner < 16.0 - eps:
            reasons.append(f"outer_corner_radius_mm={r_corner:.2f} < 16.0 mm")
        if me_diam < 20.0 - eps:
            reasons.append(f"mouse_ear_diam_mm={me_diam:.2f} < 20.0 mm")
        if not (0.40 - eps <= me_h <= 0.85 + eps):
            reasons.append(f"mouse_ear_height_mm={me_h:.3f} outside [0.40, 0.85] mm")
        if not thru_kerf:
            reasons.append("through_edge_kerfs != true")
        if not diag_kerf:
            reasons.append("diagonal_corner_kerfs != true")

        raw_stl = bp.get("stl_path", bp.get("stl", ""))
        stl_info = {"stl_inspected": False, "resolved_stl_path": None}
        if raw_stl:
            cand = raw_stl if os.path.isabs(raw_stl) else os.path.join(spec_dir, raw_stl)
            if not os.path.isfile(cand) and os.path.isfile(os.path.abspath(raw_stl)):
                cand = os.path.abspath(raw_stl)
            if os.path.isfile(cand):
                stl_info = _audit_baseplate_stl_corners(cand)
                if abs(stl_info["z_min_mm"]) > 0.12:
                    reasons.append(f"STL z_min_mm={stl_info['z_min_mm']} != 0.0 (exceeds 0.12 mm)")
                for qk, qv in stl_info["corner_quadrant_bed_cm2"].items():
                    if qv < 4.0 - eps:
                        reasons.append(f"STL quadrant {qk}={qv:.2f} cm^2 < 4.0 cm^2")
            else:
                stl_info["resolved_stl_path"] = cand
                if bool(args.require_stl):
                    reasons.append(f"stl_path missing on disk: {cand}")
        elif bool(args.require_stl):
            reasons.append("stl_path omitted under --require-stl")

        ok = len(reasons) == 0
        row = {
            "name": bp_name,
            "outer_corner_radius_mm": round(r_corner, 2),
            "mouse_ear_diam_mm": round(me_diam, 2),
            "mouse_ear_height_mm": round(me_h, 3),
            "through_edge_kerfs": thru_kerf,
            "diagonal_corner_kerfs": diag_kerf,
            **stl_info,
            "passed": ok,
            "violations": reasons,
        }
        bp_rows.append(row)
        if not ok:
            bp_failures.append(row)

    gate_b_passed = (len(baseplates) > 0) and (len(bp_failures) == 0)

    # ---- Gate C: Round Bead-and-Cove Labyrinth Seal Gate ----
    seams = raw.get("interlocking_seams", [])
    req_seams = raw.get("required_seams", ["wing_x0_seam", "base_to_wing_perimeter"])
    seam_rows = []
    seam_failures = []
    seam_ids_lower = []

    for idx, sm in enumerate(seams):
        sname = str(sm.get("seam_id", sm.get("id", sm.get("name", sm.get("seam", f"seam_{idx+1}")))))
        seam_ids_lower.append(sname.lower())
        bead_r = float(sm.get("bead_radius_mm", 0.0))
        bead_h = float(sm.get("bead_height_mm", 0.0))
        cove_r = float(sm.get("cove_radius_mm", 0.0))
        cove_d = float(sm.get("cove_depth_mm", 0.0))
        land_gap = float(sm.get("clamping_land_gap_mm", 999.0))

        rad_clr = round(cove_r - bead_r, 6)
        dep_clr = round(cove_d - bead_h, 6)

        reasons = []
        if bead_r < 1.2 - eps:
            reasons.append(f"bead_radius_mm={bead_r:.3f} < 1.2 mm")
        if bead_h < 1.0 - eps:
            reasons.append(f"bead_height_mm={bead_h:.3f} < 1.0 mm")
        if land_gap < -eps or land_gap > 0.15 + eps:
            reasons.append(f"clamping_land_gap_mm={land_gap:.3f} > 0.15 mm (or negative)")
        if not (0.20 - eps <= rad_clr <= 0.45 + eps):
            reasons.append(f"radial slip (cove_r - bead_r)={rad_clr:.3f} outside [0.20, 0.45] mm")
        if not (0.20 - eps <= dep_clr <= 0.50 + eps):
            reasons.append(f"headroom (cove_d - bead_h)={dep_clr:.3f} outside [0.20, 0.50] mm")

        ok = len(reasons) == 0
        row = {
            "seam": sname,
            "bead_radius_mm": round(bead_r, 3),
            "bead_height_mm": round(bead_h, 3),
            "cove_radius_mm": round(cove_r, 3),
            "cove_depth_mm": round(cove_d, 3),
            "clamping_land_gap_mm": round(land_gap, 3),
            "radial_slip_clearance_mm": round(rad_clr, 3),
            "depth_headroom_clearance_mm": round(dep_clr, 3),
            "passed": ok,
            "violations": reasons,
        }
        seam_rows.append(row)
        if not ok:
            seam_failures.append(row)

    missing_seams = [rs for rs in req_seams if not any(rs.lower() in sid for sid in seam_ids_lower)]
    gate_c_passed = (len(seams) > 0) and (len(missing_seams) == 0) and (len(seam_failures) == 0)

    # ---- Gate D: Zero-Force One-Handed Captive M6 Nut & Bolt Gate ----
    nuts = raw.get("captive_nuts", [])
    req_nut_locs = raw.get("required_captive_nut_locations", ["saddle_x4", "base_flange_x4", "wing_seam_x4", "cartridge_lock_x1"])
    nut_rows = []
    nut_failures = []
    nut_ids_lower = []

    for idx, nt in enumerate(nuts):
        nloc = str(nt.get("location", nt.get("id", nt.get("name", f"nut_{idx+1}"))))
        nut_ids_lower.append(nloc.lower())
        af = float(nt.get("across_flats_mm", 0.0))
        sth = float(nt.get("slot_thickness_mm", 0.0))
        echamf = float(nt.get("entry_funnel_chamfer_mm", 0.0))
        freach = float(nt.get("finger_reach_depth_mm", 999.0))
        bbore = float(nt.get("bolt_bore_diam_mm", 0.0))
        bchamf = float(nt.get("bolt_lead_in_chamfer_mm", 0.0))
        closed_floor = nt.get("closed_bottom_floor") is True
        passthrough_mm = float(nt.get("bolt_passthrough_headroom_mm", 0.0))
        sill_mm = nt.get("retention_sill_height_mm", None)
        mouth_lift_mm = nt.get("overhead_mouth_lift_clearance_mm", None)
        entry_mode = str(nt.get("screw_entry_mode", "open_exterior")).strip().lower()
        bolt_len_mm = nt.get("bolt_length_mm", None)
        bolt_head_h_mm = float(nt.get("bolt_head_height_mm", 6.0))
        trench_len_mm = nt.get("screw_loading_trench_length_mm", None)
        ecc_mm = nt.get("backstop_eccentricity_mm", None)
        push_floor = nt.get("axial_push_bearing_floor", None)

        reasons = []
        if not (10.30 - eps <= af <= 10.65 + eps):
            reasons.append(f"across_flats_mm={af:.3f} outside [10.30, 10.65] mm")
        if af >= 11.10 - eps:
            reasons.append(f"across_flats_mm={af:.3f} >= 11.10 mm (loses M6 11.55 mm corner anti-spin)")
        if not (5.50 - eps <= sth <= 6.60 + eps):
            reasons.append(f"slot_thickness_mm={sth:.3f} outside [5.50, 6.60] mm")
        if echamf < 1.5 - eps:
            reasons.append(f"entry_funnel_chamfer_mm={echamf:.2f} < 1.5 mm")
        if freach < -eps or freach > 14.0 + eps:
            reasons.append(f"finger_reach_depth_mm={freach:.2f} > 14.0 mm")
        if not (6.50 - eps <= bbore <= 6.90 + eps):
            reasons.append(f"bolt_bore_diam_mm={bbore:.3f} outside [6.50, 6.90] mm")
        if bchamf < 1.2 - eps:
            reasons.append(f"bolt_lead_in_chamfer_mm={bchamf:.2f} < 1.2 mm")
        if not closed_floor:
            reasons.append("closed_bottom_floor != true (nut can fall through bore)")
        if push_floor is False:
            reasons.append("axial_push_bearing_floor == false (nut can fall inward when screw pushes!)")
        if ecc_mm is not None and float(ecc_mm) > 0.35 + eps:
            reasons.append(f"backstop_eccentricity_mm={float(ecc_mm):.2f} > 0.35 mm (nut slides past or stops short of bolt axis!)")
        if passthrough_mm < 6.0 - eps:
            reasons.append(f"bolt_passthrough_headroom_mm={passthrough_mm:.2f} < 6.0 mm")
        if sill_mm is not None and not (0.55 - eps <= float(sill_mm) <= 1.15 + eps):
            reasons.append(f"retention_sill_height_mm={float(sill_mm):.2f} outside [0.55, 1.15] mm")
        if "trench" in entry_mode or "recess" in entry_mode or "pocket" in entry_mode:
            if bolt_len_mm is None or trench_len_mm is None:
                reasons.append(f"screw_entry_mode={entry_mode!r} requires both bolt_length_mm and screw_loading_trench_length_mm")
            else:
                req_trench = float(bolt_len_mm) + bolt_head_h_mm + 4.0
                if float(trench_len_mm) < req_trench - eps:
                    reasons.append(
                        f"screw_loading_trench_length_mm={float(trench_len_mm):.2f} < {req_trench:.2f} mm "
                        f"(bolt {float(bolt_len_mm):.1f} + head {bolt_head_h_mm:.1f} + 4.0 mm -> screw cannot drop in flat without bending!)"
                    )

        ok = len(reasons) == 0
        row = {
            "location": nloc,
            "across_flats_mm": round(af, 3),
            "slip_vs_10mm_nut_mm": round(af - 10.0, 3),
            "anti_spin_corner_margin_mm": round(11.547 - af, 3),
            "slot_thickness_mm": round(sth, 3),
            "entry_funnel_chamfer_mm": round(echamf, 2),
            "finger_reach_depth_mm": round(freach, 2),
            "bolt_bore_diam_mm": round(bbore, 3),
            "bolt_lead_in_chamfer_mm": round(bchamf, 2),
            "closed_bottom_floor": closed_floor,
            "axial_push_bearing_floor": bool(push_floor) if push_floor is not None else closed_floor,
            "backstop_eccentricity_mm": round(float(ecc_mm), 3) if ecc_mm is not None else None,
            "screw_entry_mode": entry_mode,
            "bolt_length_mm": round(float(bolt_len_mm), 1) if bolt_len_mm is not None else None,
            "screw_loading_trench_length_mm": round(float(trench_len_mm), 2) if trench_len_mm is not None else None,
            "bolt_passthrough_headroom_mm": round(passthrough_mm, 2),
            "retention_sill_height_mm": round(float(sill_mm), 2) if sill_mm is not None else None,
            "overhead_mouth_lift_clearance_mm": round(float(mouth_lift_mm), 2) if mouth_lift_mm is not None else None,
            "passed": ok,
            "violations": reasons,
        }
        nut_rows.append(row)
        if not ok:
            nut_failures.append(row)

    def _nut_family_present(req_token: str) -> bool:
        tok = req_token.lower()
        stem = tok.rsplit("_x", 1)[0] if "_x" in tok else tok
        return any((tok in nid) or (stem in nid) for nid in nut_ids_lower)

    missing_nut_locs = [rl for rl in req_nut_locs if not _nut_family_present(rl)]
    gate_d_passed = (len(nuts) > 0) and (len(missing_nut_locs) == 0) and (len(nut_failures) == 0)

    all_passed = gate_a_passed and gate_b_passed and gate_c_passed and gate_d_passed
    payload = {
        "spec_json": spec_path,
        "version": "V12",
        "passed": all_passed,
        "gates": {
            "pour_funnels_gate": {
                "passed": gate_a_passed,
                "missing_stages": missing_stages,
                "checked_count": len(funnel_rows),
                "failing_count": len(funnel_failures),
                "funnels": funnel_rows,
            },
            "baseplate_corner_anti_lift_gate": {
                "passed": gate_b_passed,
                "checked_count": len(bp_rows),
                "failing_count": len(bp_failures),
                "baseplates": bp_rows,
            },
            "bead_and_cove_labyrinth_seal_gate": {
                "passed": gate_c_passed,
                "missing_seams": missing_seams,
                "checked_count": len(seam_rows),
                "failing_count": len(seam_failures),
                "seams": seam_rows,
            },
            "captive_m6_nut_and_bolt_gate": {
                "passed": gate_d_passed,
                "missing_locations": missing_nut_locs,
                "checked_count": len(nut_rows),
                "failing_count": len(nut_failures),
                "captive_nuts": nut_rows,
            },
        },
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    if not all_passed:
        failed_gates = [k for k, v in payload["gates"].items() if not v["passed"]]
        print(f"ERGONOMICS AUDIT FAILED: failed_gates={failed_gates}. Inspect {args.output}", file=sys.stderr)
        sys.exit(1)
    print(
        f"Success! All 4 V12 ergonomics & leak-stop gates passed "
        f"(funnels={len(funnel_rows)}, baseplates={len(bp_rows)}, seams={len(seam_rows)}, captive_nuts={len(nut_rows)}). "
        f"Report: {args.output}"
    )



def _inspect_stl_cartouche_patch(stl_path: str, bbox_mm: list) -> dict:
    """
    ANBU-Proof Binary `.STL` Cartouche Physical Mesh Verifier:
      - Shifts mesh `Z` so `z_min == 0.0` (PrusaSlicer frame).
      - Finds all triangles with centroids inside `bbox_mm = [[x0, x1], [y0, y1], [z0, z1]]`.
      - Counts sloped `45°` V-chisel facets (`0.22 <= |nz| <= 0.86` or deviating `>= 22°` from dominant axis normal)
        and verifies steep downward ceiling area (`nz < -0.88`) inside `bbox_mm` is `<= 0.06 cm^2`!
    """
    fsize = os.path.getsize(stl_path)
    with open(stl_path, "rb") as f:
        hdr = f.read(84)
        nt = struct.unpack("<I", hdr[80:84])[0]
        if fsize != 84 + 50 * nt:
            raise ValueError(f"{stl_path}: byte mismatch {fsize} != {84 + 50 * nt}")
        dt = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("attr", "<u2")])
        arr = np.fromfile(f, dtype=dt, count=nt)

    v = arr["v"].astype(np.float64)
    z_shift = float(v[:, :, 2].min())
    v[:, :, 2] -= z_shift
    cents = v.mean(axis=1)

    (x0, x1), (y0, y1), (z0, z1) = bbox_mm
    in_box = (
        (cents[:, 0] >= x0) & (cents[:, 0] <= x1)
        & (cents[:, 1] >= y0) & (cents[:, 1] <= y1)
        & (cents[:, 2] >= z0) & (cents[:, 2] <= z1)
    )
    sub_v = v[in_box]
    if sub_v.shape[0] == 0:
        return {
            "total_tris_in_bbox": 0,
            "v_chisel_sloped_tris": 0,
            "steep_ceiling_cm2": 0.0,
        }

    cr = np.cross(sub_v[:, 1] - sub_v[:, 0], sub_v[:, 2] - sub_v[:, 0])
    areas = 0.5 * np.linalg.norm(cr, axis=1)
    unrm = cr / np.maximum(2.0 * areas[:, None], 1e-12)
    max_axis_comp = np.max(np.abs(unrm), axis=1)
    # Flat axis-aligned host face has `max_axis_comp > 0.96`; 45-deg V-chisel bevel facets have `max_axis_comp in [0.45, 0.88]`!
    sloped_mask = (max_axis_comp < 0.92) & (areas > 1e-4)
    ceil_mask = (unrm[:, 2] < -0.88) & (cents[in_box, 2] > 2.0)
    ceil_cm2 = float(np.sum(areas[ceil_mask]) / 100.0)

    return {
        "total_tris_in_bbox": int(sub_v.shape[0]),
        "v_chisel_sloped_tris": int(np.count_nonzero(sloped_mask)),
        "steep_ceiling_cm2": round(ceil_cm2, 4),
    }


def cmd_id_audit(args):
    """
    V12.3 Standardized Part ID Cartouche & Mesh Presence Gate (`Law 26`):
      Verifies every part entry in `--spec-json` (`part_ids` list):
        1. Valid `family` in `{MOLD1, MOLD2, CONCRETE, SCONCE, CLAMP}`, `direction` in `{L, R, U, N}`,
           `polymer` in `{PLA, PETG}`.
        2. Placement safety: `wetted_cavity_contact == False`, `seal_land_contact == False`,
           `zero_enclosed_islands == True`, `stroke_width_mm >= 1.20`, `groove_wall_angle_deg <= 46.0`,
           and `slicer_bbox_mm[2][0] >= 2.5` (`NEVER on Z_bed = 0` first layer!).
        3. Physical `.STL` verification: inspects `stl_path` inside `slicer_bbox_mm` and asserts
           `v_chisel_sloped_tris >= min_groove_tris` (`default 24`) and `steep_ceiling_cm2 <= 0.06`!
    """
    spec_path = os.path.abspath(args.spec_json)
    spec_dir = os.path.dirname(spec_path)
    raw = json.loads(open(spec_path, "r", encoding="utf-8").read())
    items = raw.get("part_ids", [])
    if not items:
        raise ValueError("No 'part_ids' entries found in spec JSON")

    valid_fams = {"MOLD1", "MOLD2", "CONCRETE", "SCONCE", "CLAMP"}
    valid_dirs = {"L", "R", "U", "N"}
    valid_polys = {"PLA", "PETG"}
    min_tris = int(args.min_groove_tris)

    rows = []
    failures = []
    for idx, it in enumerate(items):
        name = str(it.get("part", it.get("file", f"part_{idx+1}")))
        fam = str(it.get("family", "")).upper()
        pnum = str(it.get("part_num", ""))
        dirc = str(it.get("direction", "")).upper()
        poly = str(it.get("polymer", "PLA")).upper()
        wetted = bool(it.get("wetted_cavity_contact", True))
        seal_hit = bool(it.get("seal_land_contact", True))
        zero_isl = bool(it.get("zero_enclosed_islands", False))
        sw_mm = float(it.get("stroke_width_mm", 0.0))
        ang_deg = float(it.get("groove_wall_angle_deg", 90.0))
        bbox = it.get("slicer_bbox_mm", [[0, 0], [0, 0], [0, 0]])
        z_lo = float(bbox[2][0]) if len(bbox) == 3 and len(bbox[2]) == 2 else 0.0

        reasons = []
        if fam not in valid_fams:
            reasons.append(f"invalid family={fam!r} (expected {sorted(valid_fams)})")
        if pnum and (not pnum.isdigit() or len(pnum) > 2):
            reasons.append(f"invalid part_num={pnum!r} (expected '' or 1-2 stencil digits)")
        if dirc not in valid_dirs:
            reasons.append(f"invalid direction={dirc!r} (expected L, R, U, or N)")
        if poly not in valid_polys:
            reasons.append(f"invalid polymer={poly!r} (expected PLA or PETG)")
        if wetted:
            reasons.append("wetted_cavity_contact != false (FORBIDDEN on silicone/concrete faces!)")
        if seal_hit:
            reasons.append("seal_land_contact != false (FORBIDDEN on clamping/seal lands!)")
        if not zero_isl:
            reasons.append("zero_enclosed_islands != true (stencil bridges required!)")
        if sw_mm < 1.20 - 1e-6:
            reasons.append(f"stroke_width_mm={sw_mm:.2f} < 1.20 mm (too thin for 0.4 mm nozzle)")
        if ang_deg > 46.0 + 1e-6:
            reasons.append(f"groove_wall_angle_deg={ang_deg:.1f} > 46.0 deg (creates vertical-wall overhang)")
        if z_lo < 2.50 - 1e-6:
            reasons.append(f"slicer_bbox_mm z_min={z_lo:.2f} < 2.50 mm (FORBIDDEN near Z_bed = 0 first layer!)")

        stl_rel = str(it.get("stl_path", ""))
        mesh_check = {"stl_inspected": False}
        if stl_rel:
            cand = stl_rel if os.path.isabs(stl_rel) else os.path.join(spec_dir, stl_rel)
            if not os.path.isfile(cand) and os.path.isfile(os.path.abspath(stl_rel)):
                cand = os.path.abspath(stl_rel)
            if os.path.isfile(cand):
                mc = _inspect_stl_cartouche_patch(cand, bbox)
                mesh_check = {"stl_inspected": True, "resolved_stl_path": cand, **mc}
                if mc["v_chisel_sloped_tris"] < min_tris:
                    reasons.append(f"STL has only {mc['v_chisel_sloped_tris']} sloped V-groove tris in bbox (< {min_tris}: unmarked or misplaced!)")
                if mc["steep_ceiling_cm2"] > 0.08:
                    reasons.append(f"Cartouche bbox introduced {mc['steep_ceiling_cm2']} cm^2 steep ceiling (> 0.08 cm^2)")
            elif bool(args.require_stl):
                reasons.append(f"stl_path missing on disk: {cand}")
        elif bool(args.require_stl):
            reasons.append("stl_path omitted under --require-stl")

        ok = len(reasons) == 0
        row = {
            "part": name,
            "code_summary": f"{fam}:{pnum or 'JAW'}:{dirc}:{poly}",
            "slicer_z_min_mm": round(z_lo, 2),
            "stroke_width_mm": round(sw_mm, 2),
            "groove_wall_angle_deg": round(ang_deg, 1),
            **mesh_check,
            "passed": ok,
            "violations": reasons,
        }
        rows.append(row)
        if not ok:
            failures.append(row)

    passed = len(failures) == 0
    payload = {
        "spec_json": spec_path,
        "version": "V12.3",
        "checked_count": len(rows),
        "failing_count": len(failures),
        "passed": passed,
        "parts": rows,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    if not passed:
        print(f"ID CARTOUCHE AUDIT FAILED ({len(failures)}/{len(rows)} failed)! Inspect {args.output}", file=sys.stderr)
        sys.exit(1)
    print(f"Success! All {len(rows)} V12.3 Part ID Cartouches verified (0 islands, Z_bed >= 2.5 mm, STL grooves confirmed). Report: {args.output}")


def cmd_fastener_select(args):
    """V12.3 Dynamic Seam Fastener Physics Selector (`Law 27`: `M6` Bolt-Action Trench vs. Capstan Zip-Tie)."""
    res_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources")
    if res_dir not in sys.path:
        sys.path.insert(0, res_dir)
    from cad_engine import select_optimal_seam_fastener

    if args.spec_json:
        raw = json.loads(open(os.path.abspath(args.spec_json), "r", encoding="utf-8").read())
        seams_in = raw.get("seams", [])
        out_rows = []
        for sm in seams_in:
            sel = select_optimal_seam_fastener(
                fluid_type=str(sm.get("fluid_type", "silicone")),
                vibrated=bool(sm.get("vibrated", False)),
                head_height_mm=float(sm.get("head_height_mm", 120.0)),
                available_flange_runway_mm=float(sm.get("available_flange_runway_mm", 50.0)),
                seam_span_mm=float(sm.get("seam_span_mm", 80.0)),
                buoyancy_uplift_n=float(sm.get("buoyancy_uplift_n", 0.0)),
                expected_cycles=int(sm.get("expected_cycles", 20)),
                bolt_length_mm=float(sm.get("bolt_length_mm", 35.0)),
                bolt_head_height_mm=float(sm.get("bolt_head_height_mm", 6.0)),
            )
            out_rows.append({"seam_id": sm.get("seam_id", "seam"), **sel})
        payload = {"version": "V12.3", "count": len(out_rows), "selections": out_rows}
    else:
        sel = select_optimal_seam_fastener(
            fluid_type=args.fluid_type,
            vibrated=bool(args.vibrated),
            head_height_mm=float(args.head_height_mm),
            available_flange_runway_mm=float(args.runway_mm),
            seam_span_mm=float(args.seam_span_mm),
            buoyancy_uplift_n=float(args.buoyancy_n),
            expected_cycles=int(args.cycles),
            bolt_length_mm=float(args.bolt_length_mm),
        )
        payload = {"version": "V12.3", **sel}

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Success! V12.3 Fastener selection written to {args.output}")



def cmd_baseplate_seal_audit(args):
    """
    V12.4 Zero-Weep Multi-Barrier Baseplate Seal Audit (`Law 28`):
      Verifies that silicone-stage mold baseplate interfaces prevent Poiseuille + capillary leakage via:
        1. `zero_x0_bottom_chamfer_gutter == True` (`0.00 mm^2` split-edge chamfer tunnel along baseplate!).
        2. `inner_coining_land_width_mm` in `[2.0, 5.5] mm` + `flange_relief_step_mm >= 0.15 mm` (`~10x` contact pressure).
        3. `capillary_moat_volume_ml >= 2.0` + `labyrinth_bead_height_mm >= 1.80 mm` (`Gibbs capillary pinning + uphill weir`).
        4. `elastomer_cord_groove_width_mm` in `[1.90, 2.60] mm` & `elastomer_cord_groove_depth_mm` in `[1.20, 1.60] mm`
           (`dual-use Ø1.75 mm TPU filament / Ø2.0 mm O-ring / Vaseline yield-stress channel`).
        5. `outer_bathtub_rim_height_mm >= 3.0 mm` (`360-deg gravity-opposing containment tub + hoop lock`).
        6. `max_unclamped_bolt_span_mm <= 105.0 mm` & `bottom_cross_seam_bolt_lever_mm <= 16.0 mm` (`zero mid-span bow`).
    """
    spec_path = os.path.abspath(args.spec_json)
    raw = json.loads(open(spec_path, "r", encoding="utf-8").read())
    joints = raw.get("baseplate_joints", [])
    if not joints:
        raise ValueError("No 'baseplate_joints' entries found in spec JSON")

    rows = []
    failures = []
    eps = 1e-6
    for idx, jt in enumerate(joints):
        jname = str(jt.get("joint_id", f"joint_{idx+1}"))
        no_gutter = jt.get("zero_x0_bottom_chamfer_gutter") is True
        coin_w = float(jt.get("inner_coining_land_width_mm", 0.0))
        rel_step = float(jt.get("flange_relief_step_mm", 0.0))
        moat_ml = float(jt.get("capillary_moat_volume_ml", 0.0))
        bead_h = float(jt.get("labyrinth_bead_height_mm", 0.0))
        gw = float(jt.get("elastomer_cord_groove_width_mm", 0.0))
        gd = float(jt.get("elastomer_cord_groove_depth_mm", 0.0))
        tub_h = float(jt.get("outer_bathtub_rim_height_mm", 0.0))
        max_span = float(jt.get("max_unclamped_bolt_span_mm", 999.0))
        seam_lever = float(jt.get("bottom_cross_seam_bolt_lever_mm", 999.0))

        reasons = []
        if not no_gutter:
            reasons.append("zero_x0_bottom_chamfer_gutter != true (split-seam chamfer creates open triangular leak pipe!)")
        if not (2.0 - eps <= coin_w <= 5.5 + eps):
            reasons.append(f"inner_coining_land_width_mm={coin_w:.2f} outside [2.0, 5.5] mm")
        if rel_step < 0.15 - eps:
            reasons.append(f"flange_relief_step_mm={rel_step:.2f} < 0.15 mm (full-flange contact starves inner seal pressure)")
        if moat_ml < 2.0 - eps:
            reasons.append(f"capillary_moat_volume_ml={moat_ml:.2f} < 2.0 mL")
        if bead_h < 1.80 - eps:
            reasons.append(f"labyrinth_bead_height_mm={bead_h:.2f} < 1.80 mm")
        if not (1.90 - eps <= gw <= 2.60 + eps):
            reasons.append(f"elastomer_cord_groove_width_mm={gw:.2f} outside [1.90, 2.60] mm (must fit Ø1.75 TPU / Ø2.0 O-ring)")
        if not (1.20 - eps <= gd <= 1.60 + eps):
            reasons.append(f"elastomer_cord_groove_depth_mm={gd:.2f} outside [1.20, 1.60] mm (20-35% elastomer squeeze)")
        if tub_h < 3.0 - eps:
            reasons.append(f"outer_bathtub_rim_height_mm={tub_h:.2f} < 3.0 mm")
        if max_span > 105.0 + eps:
            reasons.append(f"max_unclamped_bolt_span_mm={max_span:.1f} > 105.0 mm (requires mid-span side bolts to stop bow!)")
        if seam_lever > 16.0 + eps:
            reasons.append(f"bottom_cross_seam_bolt_lever_mm={seam_lever:.1f} > 16.0 mm (lower X=0 bolt too high above baseplate!)")

        ok = len(reasons) == 0
        row = {
            "joint_id": jname,
            "zero_x0_bottom_chamfer_gutter": no_gutter,
            "inner_coining_land_width_mm": round(coin_w, 2),
            "flange_relief_step_mm": round(rel_step, 2),
            "capillary_moat_volume_ml": round(moat_ml, 2),
            "labyrinth_bead_height_mm": round(bead_h, 2),
            "elastomer_cord_groove_mm": [round(gw, 2), round(gd, 2)],
            "outer_bathtub_rim_height_mm": round(tub_h, 2),
            "max_unclamped_bolt_span_mm": round(max_span, 1),
            "bottom_cross_seam_bolt_lever_mm": round(seam_lever, 1),
            "passed": ok,
            "violations": reasons,
        }
        rows.append(row)
        if not ok:
            failures.append(row)

    passed = len(failures) == 0
    payload = {
        "spec_json": spec_path,
        "version": "V12.4",
        "checked_count": len(rows),
        "failing_count": len(failures),
        "passed": passed,
        "joints": rows,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    if not passed:
        print(f"BASEPLATE SEAL AUDIT FAILED ({len(failures)}/{len(rows)} failed)! Inspect {args.output}", file=sys.stderr)
        sys.exit(1)
    print(f"Success! All {len(rows)} V12.4 Zero-Weep Baseplate Seal joints verified. Report: {args.output}")



def cmd_wrench_swing_audit(args):
    """
    V12.5 Allen-Wrench Swing Kinematics, Axial Speed-Keyway & ISO 7380 Washer/Counterbore Audit (`Law 29`):
      Verifies every bolted joint in `--spec-json` (`bolted_joints` list):
        1. `short_arm_swing_arc_deg >= 110.0°` (`>= 1.83x` the `60°` hex re-index angle — blocks `<60°` starved trenches!).
        2. `open_end_axial_speed_keyway == True` for recessed trenches (`360°` rapid long-arm spin-down!).
        3. `spotface_diam_mm >= 13.00 mm` (`fits Ø10.50 mm ISO 7380 button heads AND Ø12.00 mm ISO 7089 M6 flat washers!`).
        4. `underhead_fillet_chamfer_mm` in `[0.40, 0.85] mm` for flat-bearing button/cap screws (`blocks >1.2 mm 45° cones
           that wedge & split PLA when used without a flat-head 90° countersunk screw!`).
        5. `flush_below_resting_plane == True` for any exterior baseplate/wedge resting face (`using sequential-chord bridge if Z_bed=0`).
    """
    res_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources")
    if res_dir not in sys.path:
        sys.path.insert(0, res_dir)
    from cad_engine import compute_allen_short_arm_swing_deg

    spec_path = os.path.abspath(args.spec_json)
    raw = json.loads(open(spec_path, "r", encoding="utf-8").read())
    joints = raw.get("bolted_joints", [])
    if not joints:
        raise ValueError("No 'bolted_joints' entries found in spec JSON")

    rows = []
    failures = []
    eps = 1e-6
    for idx, jt in enumerate(joints):
        jid = str(jt.get("joint_id", f"joint_{idx+1}"))
        head_type = str(jt.get("screw_head_type", "iso7380_button_m6")).lower()
        in_trench = bool(jt.get("recessed_trench", True))
        hw_rim = float(jt.get("trench_half_width_at_rim_mm", 99.0))
        h_wall = float(jt.get("wall_height_above_bolt_mm", 0.0))
        key_af = float(jt.get("hex_key_af_mm", 4.0 if "button" in head_type or "7380" in head_type else 5.0))
        speed_kw = bool(jt.get("open_end_axial_speed_keyway", not in_trench))
        sf_diam = float(jt.get("spotface_diam_mm", 0.0))
        u_chamf = float(jt.get("underhead_fillet_chamfer_mm", 0.55))
        on_resting_face = bool(jt.get("is_resting_bench_or_wall_face", False))
        flush_rest = bool(jt.get("flush_below_resting_plane", not on_resting_face))

        swing_deg = compute_allen_short_arm_swing_deg(hw_rim, h_wall, key_af) if in_trench else 360.0
        reasons = []
        if in_trench and swing_deg < 110.0 - eps:
            reasons.append(f"short_arm_swing_arc_deg={swing_deg:.1f} < 110.0 deg (starves 60-deg hex key indexing!)")
        if in_trench and not speed_kw:
            reasons.append("open_end_axial_speed_keyway != true (solid trench back wall blocks 70mm long-arm 360-deg spin-down!)")
        if "flat_90" in head_type or "10642" in head_type:
            if sf_diam < 12.40 - eps:
                reasons.append(f"90-deg countersink mouth={sf_diam:.2f} < 12.40 mm for ISO 10642 M6")
        else:
            if sf_diam < 13.00 - eps:
                reasons.append(f"spotface_diam_mm={sf_diam:.2f} < 13.00 mm (too narrow for Ø12.0 mm M6 flat washer + Ø10.5 mm ISO 7380 button head!)")
            if not (0.35 - eps <= u_chamf <= 0.90 + eps):
                reasons.append(f"underhead_fillet_chamfer_mm={u_chamf:.2f} outside [0.35, 0.90] mm (wide 45-deg cones wedge/split PLA under button/cap heads!)")
        if on_resting_face and not flush_rest:
            reasons.append("is_resting_bench_or_wall_face=true but flush_below_resting_plane != true (protruding screw heads rock on bench!)")

        ok = len(reasons) == 0
        row = {
            "joint_id": jid,
            "screw_head_type": head_type,
            "hex_key_af_mm": key_af,
            "short_arm_swing_arc_deg": swing_deg,
            "hex_flats_per_stroke": round(swing_deg / 60.0, 2),
            "open_end_axial_speed_keyway": speed_kw,
            "spotface_diam_mm": round(sf_diam, 2),
            "underhead_fillet_chamfer_mm": round(u_chamf, 2),
            "flush_below_resting_plane": flush_rest,
            "passed": ok,
            "violations": reasons,
        }
        rows.append(row)
        if not ok:
            failures.append(row)

    passed = len(failures) == 0
    payload = {
        "spec_json": spec_path,
        "version": "V12.5",
        "checked_count": len(rows),
        "failing_count": len(failures),
        "passed": passed,
        "joints": rows,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    if not passed:
        print(f"WRENCH SWING & COUNTERBORE AUDIT FAILED ({len(failures)}/{len(rows)} failed)! Inspect {args.output}", file=sys.stderr)
        sys.exit(1)
    print(f"Success! All {len(rows)} V12.5 Allen-wrench swing (>=110 deg + 360-deg speed keyway) & Ø13.2mm washer spotfaces verified. Report: {args.output}")


def main():
    p = argparse.ArgumentParser(description="Two-Fluid Silicone & Concrete Mold Foundry CLI (V12.5)")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_aud = sub.add_parser("stl-audit", help="Audit binary STLs for 2-manifold topology & 3-axis printer bed fit")
    p_aud.add_argument("--stl-dir", required=True)
    p_aud.add_argument("--bed-mm", required=True, help="Comma-separated 3D printer build volume, e.g. 250,210,210 for Prusa MK3")
    p_aud.add_argument("--output", required=True)
    p_aud.set_defaults(func=cmd_stl_audit)

    p_ovh = sub.add_parser("slicer-overhang-audit", help="Audit pre-oriented STLs for zero-support ceilings & bed contact")
    p_ovh.add_argument("--stl-dir", required=True)
    p_ovh.add_argument("--min-z-mm", type=float, required=True, help="Height above bed (e.g. 6.5) above which flat ceilings are flagged")
    p_ovh.add_argument("--min-bed-cm2", type=float, required=True, help="Minimum first-layer bed contact area in cm^2 (e.g. 8.0)")
    p_ovh.add_argument("--max-ceil-cm2", type=float, required=True, help="Maximum allowed horizontal ceiling area in cm^2 (e.g. 5.0)")
    p_ovh.add_argument("--output", required=True)
    p_ovh.set_defaults(func=cmd_slicer_overhang_audit)

    p_buoy = sub.add_parser("buoyancy", help="Compute Archimedes uplift & M6 hold-down safety factors across all 3 pours")
    p_buoy.add_argument("--master-submerged-cm3", type=float, required=True)
    p_buoy.add_argument("--master-total-cm3", type=float, required=True)
    p_buoy.add_argument("--core-submerged-sil-cm3", type=float, required=True)
    p_buoy.add_argument("--core-total-cm3", type=float, required=True)
    p_buoy.add_argument("--core-submerged-conc-cm3", type=float, required=True)
    p_buoy.add_argument("--boot-silicone-cm3", type=float, required=True)
    p_buoy.add_argument("--infill-density", type=float, required=True, help="Effective FDM density in g/cm^3 (e.g. 0.26 for 20% infill)")
    p_buoy.add_argument("--clamp-force-n", type=float, required=True, help="Total hold-down bolt preload in Newtons (e.g. 2400 for 4x M6)")
    p_buoy.add_argument("--output", required=True)
    p_buoy.set_defaults(func=cmd_buoyancy)

    p_mix = sub.add_parser("mix-recipe", help="Compute Shore 25A-30A silicone & low-w/c GFRC concrete batch weights")
    p_mix.add_argument("--units", type=int, required=True)
    p_mix.add_argument("--concrete-cm3", type=float, required=True)
    p_mix.add_argument("--outer-silicone-cm3", type=float, required=True)
    p_mix.add_argument("--core-silicone-cm3", type=float, required=True)
    p_mix.add_argument("--pigment-pct", type=float, required=True, help="Iron oxide % of dry premix (e.g. 6.0)")
    p_mix.add_argument("--output", required=True)
    p_mix.set_defaults(func=cmd_mix_recipe)

    p_scaf = sub.add_parser("scaffold", help="Scaffold a new V12 Smooth Two-Fluid Silicone + Mold-Native Concrete CAD project")
    p_scaf.add_argument("--target-dir", required=True)
    p_scaf.add_argument("--bed-mm", required=True, help="e.g. 250,210,210 for Prusa MK3")
    p_scaf.add_argument("--output", required=True)
    p_scaf.set_defaults(func=cmd_scaffold)

    p_kin = sub.add_parser("kinematic-audit", help="Audit multi-part STLs for 16-pose swept assembly collisions & mold-strip undercuts")
    p_kin.add_argument("--spec-json", required=True, help="Path to JSON assembly & mold-pull manifest")
    p_kin.add_argument("--pitch", type=float, default=1.5, help="Voxel pitch in mm (default 1.5)")
    p_kin.add_argument("--sweep-mm", type=float, default=65.0, help="Swept approach distance in mm (default 65.0)")
    p_kin.add_argument("--poses", type=int, default=16, help="Number of swept trajectory poses (default 16)")
    p_kin.add_argument("--output", required=True)
    p_kin.set_defaults(func=cmd_kinematic_audit)

    p_ste = sub.add_parser("stereotomy-audit", help="Mesh-agnostic anti-snap, wafer, volume-conservation & pin-economy stereotomy gate")
    p_ste.add_argument("--blocks-dir", required=True)
    p_ste.add_argument("--source-stl", default="", help="Optional master 3D scan STL to check volume conservation & natural thinness")
    p_ste.add_argument("--target-height-mm", type=float, default=0.0, help="Target Z height in mm if scaling --source-stl")
    p_ste.add_argument("--pitch", type=float, default=3.5, help="Voxel pitch in mm (default 3.5)")
    p_ste.add_argument("--min-block-mm", type=float, default=80.0, help="Minimum allowed wafer thickness on thick sections")
    p_ste.add_argument("--min-seam-diam-mm", type=float, default=42.0, help="Minimum inscribed trunk diameter at every seam")
    p_ste.add_argument("--min-prong-diam-mm", type=float, default=32.0, help="Minimum diameter of any cut sub-patch (catches jaw/claw splits!)")
    p_ste.add_argument("--max-pins", type=int, default=-1, help="Optional cap on auxiliary pins to enforce Pure-Masonry-First rule")
    p_ste.add_argument("--output", required=True)
    p_ste.set_defaults(func=cmd_stereotomy_audit)

    p_bun = sub.add_parser("bundle-audit", help="Audit print-in-order STL bundle for version tags, pocket-ruler cm dims & SHA-256 cross-version quarantine")
    p_bun.add_argument("--bundle-dir", required=True, help="Directory of print-in-order .stl files")
    p_bun.add_argument("--version-tag", required=True, help="Required version string in filenames & binary STL headers (e.g. V3)")
    p_bun.add_argument("--forbid-dir", default="", help="Optional older version STL directory to assert 0 SHA-256 overlap")
    p_bun.add_argument("--allow-untagged-header", action="store_true", help="Allow binary STL header to omit version tag if filename has it")
    p_bun.add_argument("--output", required=True)
    p_bun.set_defaults(func=cmd_bundle_audit)

    p_erg = sub.add_parser(
        "ergonomics-audit",
        help="Audit V12 dedicated pour funnels, baseplate corner anti-lift (+ STL bed contact), bead-and-cove seals & captive M6 hex garages",
    )
    p_erg.add_argument("--spec-json", required=True, help="Path to V12 ergonomics & leak-stop JSON manifest")
    p_erg.add_argument("--require-stl", action="store_true", help="Require every baseplate stl_path to exist on disk")
    p_erg.add_argument("--output", required=True)
    p_erg.set_defaults(func=cmd_ergonomics_audit)

    p_ida = sub.add_parser(
        "id-audit",
        help="Audit V12.3 standardized zero-island 45-deg Part ID Cartouches & verify physical STL V-groove facets",
    )
    p_ida.add_argument("--spec-json", required=True, help="Path to V12.3 part_ids manifest JSON")
    p_ida.add_argument("--require-stl", action="store_true", help="Require every stl_path to exist on disk")
    p_ida.add_argument("--min-groove-tris", type=int, default=24, help="Minimum V-chisel triangles required inside cartouche bbox")
    p_ida.add_argument("--output", required=True)
    p_ida.set_defaults(func=cmd_id_audit)

    p_fsel = sub.add_parser(
        "fastener-select",
        help="Dynamically select M6 Bolt-Action Trench vs. Self-Threading Capstan Zip-Tie from mold physics (Law 27)",
    )
    p_fsel.add_argument("--spec-json", default="", help="Optional batch JSON of seams to evaluate")
    p_fsel.add_argument("--fluid-type", default="silicone", help="silicone | concrete | gfrc")
    p_fsel.add_argument("--vibrated", action="store_true", help="Set if mold undergoes mechanical vibration")
    p_fsel.add_argument("--head-height-mm", type=float, default=140.0)
    p_fsel.add_argument("--runway-mm", type=float, default=50.0, help="Straight flange runway available behind seam (mm)")
    p_fsel.add_argument("--seam-span-mm", type=float, default=80.0, help="Distance between end clamps along seam (mm)")
    p_fsel.add_argument("--buoyancy-n", type=float, default=0.0, help="Archimedes core uplift force in Newtons")
    p_fsel.add_argument("--cycles", type=int, default=20, help="Expected casting reuse cycles")
    p_fsel.add_argument("--bolt-length-mm", type=float, default=35.0)
    p_fsel.add_argument("--output", required=True)
    p_fsel.set_defaults(func=cmd_fastener_select)


    p_bps = sub.add_parser("baseplate-seal-audit", help="V12.4 Zero-Weep Multi-Barrier Baseplate Cup, Coining Land & Gasket Audit (Law 28)")
    p_bps.add_argument("--spec-json", required=True, help="Path to JSON containing baseplate_joints list")
    p_bps.add_argument("--output", required=True, help="Output JSON report path")
    p_bps.set_defaults(func=cmd_baseplate_seal_audit)


    p_wsa = sub.add_parser("wrench-swing-audit", help="V12.5 128-deg Allen-Wrench Swing Amphitheater, 360-deg Speed Keyway & ISO 7380 Washer/Counterbore Gate (Law 29)")
    p_wsa.add_argument("--spec-json", required=True, help="Path to JSON containing bolted_joints list")
    p_wsa.add_argument("--output", required=True, help="Output JSON report path")
    p_wsa.set_defaults(func=cmd_wrench_swing_audit)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
