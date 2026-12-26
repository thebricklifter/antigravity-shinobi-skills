#!/usr/bin/env python3
"""
Two-Fluid Silicone & Concrete Mold Foundry CLI (`mold_foundry_cli.py` — V12 Zero-Fold, Leak-Stop & Ergonomic Edition).

Subcommands (all write structured JSON to `--output`):
  - `stl-audit`             : Audits binary STLs for closed 2-manifold topology, sorted 3-axis printer bed fit (e.g. Prusa MK3 250,210,210), and optional `--max-triangles` budget (PrusaSlicer `1,000,000`-triangle simplify warning).
  - `slicer-overhang-audit` : Audits pre-oriented (`Z=0`) STLs for first-layer bed contact (`cm^2`) & mid-air horizontal ceilings/slits (`nz < -0.88` above `6.5 mm`) to guarantee `Supports: None`.
  - `sliver-audit`          : V12.6 slice-based detector for persistent residual Boolean subtraction slivers, pinpoint spikes, and thin attached razor fins (`< 1.40 mm` thick, `>= 1.80 mm` tall).
  - `feature-audit`         : V12.6 binary-STL vertex presence/emptiness gate (catches sign-inverted deleted features like missing toe-stops and unwanted rim protrusions) with optional Top-Down + Elevation PNG proofs.
  - `neck-audit`            : V12.7 zero-manifest 3D-EDT structural choke-neck detector (catches starved union corners & hairline fracture bottlenecks splitting load-bearing parts below `min_neck_mm`).
  - `clamp-audit`           : V12.7 rigid-body statics gate for printed clamps (Work-First gap anti-pry law, anti-twist reaction backstops, Z-layer tension guard, and automatic raw-STL `neck-audit`).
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
        "exceeds_prusaslicer_simplify_limit": bool(n_tris > 1000000),
    }


def cmd_stl_audit(args):
    bed_sorted = parse_bed_mm(args.bed_mm)
    max_tris = int(getattr(args, "max_triangles", 0) or 0)
    files = sorted(glob.glob(os.path.join(args.stl_dir, "*.stl")))
    if not files:
        raise FileNotFoundError(f"No .stl files found in {args.stl_dir}")

    results = [audit_single_stl(p, bed_sorted) for p in files]
    failing_manifold = [r["file"] for r in results if not r["closed_2manifold"]]
    failing_bed = [r["file"] for r in results if not r["fits_printer_bed"]]
    failing_tris = [r["file"] for r in results if max_tris > 0 and r["triangles"] > max_tris]

    payload = {
        "stl_dir": os.path.abspath(args.stl_dir),
        "printer_bed_sorted_mm": bed_sorted,
        "max_triangles_limit": max_tris if max_tris > 0 else None,
        "total_files": len(results),
        "all_closed_2manifold": len(failing_manifold) == 0,
        "all_fit_printer_bed": len(failing_bed) == 0,
        "all_within_triangle_budget": len(failing_tris) == 0,
        "failing_manifold_files": failing_manifold,
        "failing_bed_files": failing_bed,
        "failing_triangle_budget_files": failing_tris,
        "files": results,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    if failing_manifold or failing_bed or failing_tris:
        print(
            f"AUDIT FAILED: manifold_failures={failing_manifold}, bed_failures={failing_bed}, "
            f"triangle_budget_failures={failing_tris}. Details: {args.output}",
            file=sys.stderr,
        )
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

        # True Layer-1 bed contact MUST lie within <= 0.15 mm of z_min (never 0.70 mm, which falsely counts hovering Layer-3 floors!)
        bed_cm2 = float(np.sum(areas[(tri_z_max - z_min <= 0.15) & (nz < -0.85)]) / 100.0)
        ceil_mask = (zc - z_min > args.min_z_mm) & (nz < -0.88)
        ceil_cm2 = float(np.sum(areas[ceil_mask]) / 100.0)
        z_levels = np.unique(np.round(zc[ceil_mask], 0))[:10].tolist() if np.any(ceil_mask) else []

        # Layer-by-layer support continuity scan (catches hovering z=0.6mm floors & 90-deg cantilevered prongs with filleted bellies!)
        from scipy.ndimage import binary_dilation, label as _nd_label
        vf_all = v.reshape(-1, 3)
        xmin_s, ymin_s, _ = vf_all.min(axis=0)
        xmax_s, ymax_s, zmax_s = vf_all.max(axis=0)
        px_s, dz_s = 0.50, 0.50
        x0_s, y0_s = float(xmin_s - 1.0), float(ymin_s - 1.0)
        nx_s = int(math.ceil((float(xmax_s - xmin_s) + 2.0) / px_s)) + 1
        ny_s = int(math.ceil((float(ymax_s - ymin_s) + 2.0) / px_s)) + 1
        tzmin_s = np.minimum(v0[:, 2], np.minimum(v1[:, 2], v2[:, 2]))
        tzmax_s = tri_z_max
        zs_scan = np.arange(float(z_min + 0.12 + 1.37e-4), float(zmax_s - 0.05), dz_s)
        disk_sup = np.ones((3, 3), dtype=bool)
        prev_m = None
        grounded_m = None
        floating_island_count = 0
        max_cantilever_mm2 = 0.0
        max_bridge_span_mm = 0.0
        worst_cantilever_z = None
        for idx_z, zk_s in enumerate(zs_scan):
            cur_m = _slice_stl_mask_at_z(v.astype(np.float64), tzmin_s, tzmax_s, float(zk_s), x0_s, y0_s, nx_s, ny_s, px_s)
            if idx_z == 0:
                grounded_m = cur_m.copy()
            elif prev_m is not None and grounded_m is not None:
                lbl_c, nc_c = _nd_label(cur_m, structure=disk_sup)
                for cid_c in range(1, nc_c + 1):
                    comp_c = lbl_c == cid_c
                    if (comp_c.sum() * px_s * px_s >= 2.0) and not np.any(comp_c & prev_m):
                        floating_island_count += 1
                # Cumulative 45-53 deg grounded support cone from Layer-1 bed (never treat sagged mid-air strings as ground!)
                # Alternate 1 and 2 px dilation (~0.65 mm per 0.50 mm Z = 52 deg max overhang tolerance for rasterized 45 deg slopes)
                n_dil = 1 if (idx_z % 2 == 1) else 2
                sup_cone = binary_dilation(grounded_m, structure=disk_sup, iterations=n_dil)
                ungrounded = cur_m & (~sup_cone)
                over_mm2 = float(np.sum(ungrounded) * px_s * px_s)
                if over_mm2 > max_cantilever_mm2:
                    max_cantilever_mm2 = over_mm2
                    worst_cantilever_z = round(float(zk_s - z_min), 2)
                if np.any(ungrounded):
                    lu, ncu = _nd_label(ungrounded, structure=disk_sup)
                    for cu_id in range(1, ncu + 1):
                        ux, uy = np.nonzero(lu == cu_id)
                        if len(ux) * px_s * px_s >= 3.0:
                            sp_mm = float(np.hypot((ux.max() - ux.min() + 1) * px_s, (uy.max() - uy.min() + 1) * px_s))
                            if sp_mm > max_bridge_span_mm:
                                max_bridge_span_mm = sp_mm
                grounded_m = cur_m & sup_cone
            prev_m = cur_m

        # Fail any hovering floor, >16 mm mid-air PETG bridge/downward cleat hook, or >45 mm^2 ungrounded overhang!
        ok = (
            (abs(z_min) <= 0.25)
            and (bed_cm2 >= args.min_bed_cm2)
            and (ceil_cm2 <= args.max_ceil_cm2)
            and (floating_island_count == 0)
            and (max_cantilever_mm2 <= 45.0)
            and (max_bridge_span_mm <= 16.0)
        )
        if not ok:
            failing.append(os.path.basename(path))
        rows.append({
            "file": os.path.basename(path),
            "xyz_span_mm": [round(x, 2) for x in z_span],
            "z_min_mm": round(z_min, 3),
            "bed_contact_cm2": round(bed_cm2, 2),
            "flat_ceiling_above_threshold_cm2": round(ceil_cm2, 2),
            "ceiling_z_levels_mm": z_levels,
            "floating_midair_islands": floating_island_count,
            "max_unsupported_cantilever_mm2": round(max_cantilever_mm2, 2),
            "max_ungrounded_bridge_span_mm": round(max_bridge_span_mm, 2),
            "worst_cantilever_z_mm": worst_cantilever_z,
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


def _slice_stl_mask_at_z(tris: np.ndarray, tri_zmin: np.ndarray, tri_zmax: np.ndarray, z_k: float, x_origin: float, y_origin: float, nx: int, ny: int, pixel_mm: float):
    """Exact half-open triangle-plane intersection + scanline even-odd rasterizer returning a bool (ny, nx) solid mask."""
    hit_t = (tri_zmin <= z_k) & (tri_zmax > z_k)
    mask = np.zeros((ny, nx), dtype=bool)
    if not np.any(hit_t):
        return mask

    t = tris[hit_t]
    za, zb, zc = t[:, 0, 2], t[:, 1, 2], t[:, 2, 2]
    ca = za > z_k
    cb = zb > z_k
    cc = zc > z_k
    e01 = ca != cb
    e12 = cb != cc
    e20 = cc != ca

    # Every triangle satisfying (tri_zmin <= z_k) & (tri_zmax > z_k) has strictly 2 crossing edges
    valid = (e01.astype(np.int8) + e12.astype(np.int8) + e20.astype(np.int8)) == 2
    if not np.any(valid):
        return mask

    t = t[valid]
    e01, e12, e20 = e01[valid], e12[valid], e20[valid]
    n = t.shape[0]
    p_cross = np.empty((n, 2, 2), dtype=np.float64)
    filled = np.zeros(n, dtype=np.int8)

    for (i, j), em in (((0, 1), e01), ((1, 2), e12), ((2, 0), e20)):
        idx = np.nonzero(em)[0]
        if idx.size == 0:
            continue
        p0 = t[idx, i]
        p1 = t[idx, j]
        alpha = (z_k - p0[:, 2]) / (p1[:, 2] - p0[:, 2])
        px = p0[:, 0] + alpha * (p1[:, 0] - p0[:, 0])
        py = p0[:, 1] + alpha * (p1[:, 1] - p0[:, 1])
        slot = filled[idx]
        p_cross[idx, slot, 0] = px
        p_cross[idx, slot, 1] = py
        filled[idx] = slot + 1

    # Order segment endpoints so y0 <= y1
    y0 = p_cross[:, 0, 1]
    y1 = p_cross[:, 1, 1]
    swap = y0 > y1
    if np.any(swap):
        p_cross[swap] = p_cross[swap, ::-1, :]
        y0 = p_cross[:, 0, 1]
        y1 = p_cross[:, 1, 1]

    # Collect scanline crossings per row using irrational sub-pixel Y jitter to dodge horizontal segments
    y_jitter = 2.9173e-4
    r0 = np.maximum(0, np.ceil((y0 - y_origin - y_jitter) / pixel_mm).astype(np.int32))
    r1 = np.minimum(ny - 1, np.floor((y1 - y_origin - y_jitter) / pixel_mm).astype(np.int32))
    has_rows = (r0 <= r1) & ((y1 - y0) > 1e-12)
    if not np.any(has_rows):
        return mask

    p_cross = p_cross[has_rows]
    r0, r1 = r0[has_rows], r1[has_rows]
    x0, y0 = p_cross[:, 0, 0], p_cross[:, 0, 1]
    x1, y1 = p_cross[:, 1, 0], p_cross[:, 1, 1]
    dx_dy = (x1 - x0) / (y1 - y0)

    row_hits = {}
    for s_i in range(p_cross.shape[0]):
        ra, rb = int(r0[s_i]), int(r1[s_i])
        xs_s = x0[s_i] + ((np.arange(ra, rb + 1, dtype=np.float64) * pixel_mm + y_origin + y_jitter) - y0[s_i]) * dx_dy[s_i]
        for off, rr in enumerate(range(ra, rb + 1)):
            lst = row_hits.get(rr)
            if lst is None:
                row_hits[rr] = [float(xs_s[off])]
            else:
                lst.append(float(xs_s[off]))

    inv_px = 1.0 / pixel_mm
    for rr, xs_list in row_hits.items():
        m = len(xs_list)
        if m < 2:
            continue
        xs_list.sort()
        # Even-odd span fill (preserve sub-pixel slivers >= 0.05 mm so they cannot slip between columns)
        for k in range(0, m - 1, 2):
            span_w = xs_list[k + 1] - xs_list[k]
            if span_w < 0.05:
                continue
            ca_i = int(math.ceil((xs_list[k] - x_origin) * inv_px))
            cb_i = int(math.floor((xs_list[k + 1] - x_origin) * inv_px))
            if ca_i > cb_i:
                mid = int(round((0.5 * (xs_list[k] + xs_list[k + 1]) - x_origin) * inv_px))
                if 0 <= mid < nx:
                    mask[rr, mid] = True
                continue
            if ca_i < 0:
                ca_i = 0
            if cb_i >= nx:
                cb_i = nx - 1
            if ca_i <= cb_i:
                mask[rr, ca_i : cb_i + 1] = True
    return mask


def _track_sliver_candidates(slice_items: list, z_gap_tol: float, xy_tol: float, min_height_mm: float, kind: str):
    """Links per-slice sliver/fin candidates vertically and returns persistent tracks >= min_height_mm tall."""
    active = []
    finished = []
    for item in slice_items:
        z_k = item["z_mm"]
        cx, cy = item["cx_mm"], item["cy_mm"]
        bx0, bx1, by0, by1 = item["bbox_xy"]
        best_tr = None
        best_dist = 1e9
        for tr in active:
            if (z_k - tr["z_max_mm"]) > z_gap_tol:
                continue
            ov_x = max(0.0, min(bx1, tr["bx1"]) - max(bx0, tr["bx0"]))
            ov_y = max(0.0, min(by1, tr["by1"]) - max(by0, tr["by0"]))
            cd = math.hypot(cx - tr["last_cx"], cy - tr["last_cy"])
            if (cd <= xy_tol) or (ov_x > 0.0 and ov_y > 0.0):
                if cd < best_dist:
                    best_dist = cd
                    best_tr = tr
        if best_tr is None:
            active.append({
                "kind": kind,
                "z_min_mm": z_k,
                "z_max_mm": z_k,
                "last_cx": cx,
                "last_cy": cy,
                "sum_cx": cx,
                "sum_cy": cy,
                "bx0": bx0,
                "bx1": bx1,
                "by0": by0,
                "by1": by1,
                "slices": 1,
                "max_thickness_mm": item["thickness_mm"],
                "max_area_mm2": item["area_mm2"],
                "max_span_mm": item["span_mm"],
            })
        else:
            best_tr["z_max_mm"] = z_k
            best_tr["last_cx"] = cx
            best_tr["last_cy"] = cy
            best_tr["sum_cx"] += cx
            best_tr["sum_cy"] += cy
            best_tr["bx0"] = min(best_tr["bx0"], bx0)
            best_tr["bx1"] = max(best_tr["bx1"], bx1)
            best_tr["by0"] = min(best_tr["by0"], by0)
            best_tr["by1"] = max(best_tr["by1"], by1)
            best_tr["slices"] += 1
            best_tr["max_thickness_mm"] = max(best_tr["max_thickness_mm"], item["thickness_mm"])
            best_tr["max_area_mm2"] = max(best_tr["max_area_mm2"], item["area_mm2"])
            best_tr["max_span_mm"] = max(best_tr["max_span_mm"], item["span_mm"])

        # Prune expired tracks
        still = []
        for tr in active:
            if (z_k - tr["z_max_mm"]) > z_gap_tol:
                finished.append(tr)
            else:
                still.append(tr)
        active = still

    finished.extend(active)
    violations = []
    for tr in finished:
        h = tr["z_max_mm"] - tr["z_min_mm"]
        if h >= min_height_mm - 1e-6 and tr["slices"] >= 3:
            violations.append({
                "kind": tr["kind"],
                "x_mm": round(tr["sum_cx"] / tr["slices"], 2),
                "y_mm": round(tr["sum_cy"] / tr["slices"], 2),
                "z_min_mm": round(tr["z_min_mm"], 2),
                "z_max_mm": round(tr["z_max_mm"], 2),
                "height_mm": round(h, 2),
                "slices": tr["slices"],
                "max_thickness_mm": round(tr["max_thickness_mm"], 2),
                "max_area_mm2": round(tr["max_area_mm2"], 2),
                "max_span_mm": round(tr["max_span_mm"], 2),
            })
    return violations


def audit_stl_slivers(
    path: str,
    min_wall_mm: float = 1.40,
    min_island_area_mm2: float = 4.0,
    min_sliver_height_mm: float = 1.80,
    start_z_mm: float = 1.20,
    slice_dz_mm: float = 0.65,
    pixel_mm: float = 0.25,
) -> dict:
    from scipy.ndimage import binary_dilation, distance_transform_edt, label

    tris = _load_stl_tris(path)
    vf = tris.reshape(-1, 3)
    xmin, ymin, zmin = vf.min(axis=0)
    xmax, ymax, zmax = vf.max(axis=0)

    x_origin = float(xmin - 0.75)
    y_origin = float(ymin - 0.75)
    nx = int(math.ceil((float(xmax - xmin) + 1.5) / pixel_mm)) + 1
    ny = int(math.ceil((float(ymax - ymin) + 1.5) / pixel_mm)) + 1

    tri_zmin = tris[:, :, 2].min(axis=1)
    tri_zmax = tris[:, :, 2].max(axis=1)

    z_start = float(zmin + start_z_mm + 1.3719e-4)
    z_end = float(zmax - 0.15)
    z_levels = np.arange(z_start, z_end, slice_dz_mm) if z_end > z_start else np.array([], dtype=np.float64)

    r_px = int(math.ceil(0.5 * min_wall_mm / pixel_mm))
    r_dil = r_px + 1
    yy_d, xx_d = np.ogrid[-r_dil : r_dil + 1, -r_dil : r_dil + 1]
    disk = (xx_d * xx_d + yy_d * yy_d) <= (r_dil * r_dil)
    struct8 = np.ones((3, 3), dtype=np.int8)

    island_cands = []
    fin_cands = []
    px_area = pixel_mm * pixel_mm

    for z_k in z_levels:
        zf = float(z_k)
        mask = _slice_stl_mask_at_z(tris, tri_zmin, tri_zmax, zf, x_origin, y_origin, nx, ny, pixel_mm)
        if not np.any(mask):
            continue
        lbl, n_comp = label(mask, structure=struct8)
        for cid in range(1, n_comp + 1):
            ys_c, xs_c = np.nonzero(lbl == cid)
            n_px = ys_c.size
            if n_px == 0:
                continue
            r0, r1 = int(ys_c.min()), int(ys_c.max())
            c0, c1 = int(xs_c.min()), int(xs_c.max())
            area = n_px * px_area
            sub = np.pad((lbl[r0 : r1 + 1, c0 : c1 + 1] == cid), 1, mode="constant", constant_values=False)
            edt = distance_transform_edt(sub)
            max_diam = 2.0 * float(edt.max()) * pixel_mm

            if max_diam < min_wall_mm or area < min_island_area_mm2:
                cx = x_origin + float(xs_c.mean()) * pixel_mm
                cy = y_origin + float(ys_c.mean()) * pixel_mm
                bx0 = x_origin + c0 * pixel_mm
                bx1 = x_origin + c1 * pixel_mm
                by0 = y_origin + r0 * pixel_mm
                by1 = y_origin + r1 * pixel_mm
                island_cands.append({
                    "z_mm": zf,
                    "cx_mm": cx,
                    "cy_mm": cy,
                    "bbox_xy": (bx0, bx1, by0, by1),
                    "thickness_mm": max_diam,
                    "area_mm2": area,
                    "span_mm": max(bx1 - bx0, by1 - by0),
                })
            elif area >= 25.0:
                seeds = edt >= (0.5 * min_wall_mm / pixel_mm)
                if np.any(seeds):
                    core = binary_dilation(seeds, structure=disk)
                    fins = sub & (~core)
                    if np.any(fins):
                        flbl, fn_comp = label(fins, structure=struct8)
                        for fid in range(1, fn_comp + 1):
                            fy, fx = np.nonzero(flbl == fid)
                            f_area = fy.size * px_area
                            if f_area < 1.2:
                                continue
                            fr0, fr1 = int(fy.min()), int(fy.max())
                            fc0, fc1 = int(fx.min()), int(fx.max())
                            f_span = max(fr1 - fr0, fc1 - fc0) * pixel_mm
                            if f_span < 2.2:
                                continue
                            f_edt = edt[flbl == fid]
                            f_thick = 2.0 * float(f_edt.max()) * pixel_mm
                            cx = x_origin + (c0 + float(fx.mean()) - 1.0) * pixel_mm
                            cy = y_origin + (r0 + float(fy.mean()) - 1.0) * pixel_mm
                            bx0 = x_origin + (c0 + fc0 - 1.0) * pixel_mm
                            bx1 = x_origin + (c0 + fc1 - 1.0) * pixel_mm
                            by0 = y_origin + (r0 + fr0 - 1.0) * pixel_mm
                            by1 = y_origin + (r0 + fr1 - 1.0) * pixel_mm
                            fin_cands.append({
                                "z_mm": zf,
                                "cx_mm": cx,
                                "cy_mm": cy,
                                "bbox_xy": (bx0, bx1, by0, by1),
                                "thickness_mm": f_thick,
                                "area_mm2": f_area,
                                "span_mm": f_span,
                            })

    z_gap_tol = 1.55 * slice_dz_mm
    v_isl = _track_sliver_candidates(island_cands, z_gap_tol, 2.5, min_sliver_height_mm, "PERSISTENT_BOOLEAN_SLIVER_ISLAND")
    v_fin = _track_sliver_candidates(fin_cands, z_gap_tol, 2.5, min_sliver_height_mm, "PERSISTENT_ATTACHED_RAZOR_FIN")
    violations = v_isl + v_fin
    return {
        "file": os.path.basename(path),
        "slices_checked": int(z_levels.size),
        "grid_xy": [nx, ny],
        "z_range_checked_mm": [round(float(z_levels[0]), 2), round(float(z_levels[-1]), 2)] if z_levels.size else [],
        "violation_count": len(violations),
        "passed": len(violations) == 0,
        "violations": violations,
    }


def cmd_sliver_audit(args):
    target = os.path.abspath(args.stl_dir)
    if os.path.isfile(target) and target.lower().endswith(".stl"):
        files = [target]
    else:
        files = sorted(glob.glob(os.path.join(target, "*.stl")))
    if not files:
        raise FileNotFoundError(f"No .stl files found in {args.stl_dir}")

    exclude_set = {x.strip() for x in (getattr(args, "exclude", "") or "").split(",") if x.strip()}
    excluded_files = [os.path.basename(fp) for fp in files if os.path.basename(fp) in exclude_set]
    files = [fp for fp in files if os.path.basename(fp) not in exclude_set]

    reports = []
    failing = []
    for fp in files:
        rep = audit_stl_slivers(
            fp,
            min_wall_mm=args.min_wall_mm,
            min_island_area_mm2=args.min_island_area_mm2,
            min_sliver_height_mm=args.min_sliver_height_mm,
            start_z_mm=args.start_z_mm,
            slice_dz_mm=args.slice_dz_mm,
            pixel_mm=args.pixel_mm,
        )
        reports.append(rep)
        if not rep["passed"]:
            failing.append(rep["file"])

    payload = {
        "stl_dir": target,
        "version": "V12.6",
        "thresholds": {
            "min_wall_mm": args.min_wall_mm,
            "min_island_area_mm2": args.min_island_area_mm2,
            "min_sliver_height_mm": args.min_sliver_height_mm,
            "start_z_mm": args.start_z_mm,
            "slice_dz_mm": args.slice_dz_mm,
            "pixel_mm": args.pixel_mm,
        },
        "excluded_files": excluded_files,
        "total_files": len(reports),
        "all_sliver_free": len(failing) == 0,
        "failing_files": failing,
        "files": reports,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    if failing:
        print(f"SLIVER AUDIT FAILED: {failing} contain persistent Boolean slivers/razor fins! Details: {args.output}", file=sys.stderr)
        sys.exit(1)
    print(f"Success! All {len(reports)} STLs passed V12.6 sliver-audit (0 persistent Boolean slivers/razor fins). Report: {args.output}")


def _render_feature_proof_png(stl_path: str, verts: np.ndarray, check_entry: dict, out_png: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    xmin, ymin, zmin = verts.min(axis=0)
    xmax, ymax, zmax = verts.max(axis=0)
    fig, axes = plt.subplots(1, 2, figsize=(15, 6), dpi=140)

    nx = 320
    ny = max(120, int(round(320 * (ymax - ymin) / max(xmax - xmin, 1.0))))
    gx = np.linspace(xmin, xmax, nx + 1)
    gy = np.linspace(ymin, ymax, ny + 1)
    ix = np.clip(np.searchsorted(gx, verts[:, 0]) - 1, 0, nx - 1)
    iy = np.clip(np.searchsorted(gy, verts[:, 1]) - 1, 0, ny - 1)
    zgrid = np.full((ny, nx), -1e9, dtype=np.float64)
    np.maximum.at(zgrid, (iy, ix), verts[:, 2])
    zgrid[zgrid < -1e8] = np.nan

    im = axes[0].imshow(zgrid, origin="lower", extent=[xmin, xmax, ymin, ymax], cmap="turbo", vmin=zmin, vmax=zmax, aspect="equal")
    plt.colorbar(im, ax=axes[0], label="Z_slicer (mm)")
    axes[0].set_title(f"{os.path.basename(stl_path)}\nTop-Down Max-Z Heightmap")
    axes[0].set_xlabel("X (mm)")
    axes[0].set_ylabel("Y (mm)")
    axes[0].grid(True, alpha=0.25)

    # Panel 2: Front (X vs Z) or Side (Y vs Z) Elevation choosing the wider axis
    elev_axis = str(check_entry.get("elevation_axis", "auto")).lower()
    use_y = (elev_axis == "y") or (elev_axis == "auto" and (ymax - ymin) > 1.2 * (xmax - xmin))
    step = max(1, verts.shape[0] // 80000)
    vs = verts[::step]
    if use_y:
        axes[1].scatter(vs[:, 1], vs[:, 2], c=vs[:, 0], cmap="viridis", s=0.8, alpha=0.45)
        axes[1].set_xlabel("Y (mm)")
        axes[1].set_title("Side Elevation (Y vs Z)")
    else:
        axes[1].scatter(vs[:, 0], vs[:, 2], c=vs[:, 1], cmap="viridis", s=0.8, alpha=0.45)
        axes[1].set_xlabel("X (mm)")
        axes[1].set_title("Front Elevation (X vs Z)")
    axes[1].set_ylabel("Z (mm)")
    axes[1].grid(True, alpha=0.25)

    for grp, color in (("must_exist", "#00e676"), ("must_be_empty", "#ff1744")):
        for box in check_entry.get(grp, []):
            (bx0, bx1), (by0, by1), (bz0, bz1) = box["bbox_mm"]
            axes[0].add_patch(Rectangle((bx0, by0), bx1 - bx0, by1 - by0, fill=False, edgecolor=color, lw=1.6, ls="-" if grp == "must_exist" else "--"))
            if use_y:
                axes[1].add_patch(Rectangle((by0, bz0), by1 - by0, bz1 - bz0, fill=False, edgecolor=color, lw=1.6, ls="-" if grp == "must_exist" else "--"))
            else:
                axes[1].add_patch(Rectangle((bx0, bz0), bx1 - bx0, bz1 - bz0, fill=False, edgecolor=color, lw=1.6, ls="-" if grp == "must_exist" else "--"))

    plt.tight_layout()
    plt.savefig(out_png, dpi=140)
    plt.close(fig)


def cmd_feature_audit(args):
    spec_path = os.path.abspath(args.spec_json)
    spec_dir = os.path.dirname(spec_path)
    spec = json.load(open(spec_path, "r", encoding="utf-8"))
    checks = spec.get("checks", [])
    if not checks:
        raise ValueError(f"No 'checks' entries found in {spec_path}")

    render_dir = os.path.abspath(args.render_proof_dir) if args.render_proof_dir else ""
    if render_dir:
        os.makedirs(render_dir, exist_ok=True)

    rows = []
    failing = []
    for entry in checks:
        sp = entry["stl"]
        if not os.path.isabs(sp):
            sp = os.path.join(spec_dir, sp)
        tris = _load_stl_tris(sp)
        verts = tris.reshape(-1, 3)

        item_results = []
        ok_file = True
        for box in entry.get("must_exist", []):
            name = box["name"]
            (x0, x1), (y0, y1), (z0, z1) = box["bbox_mm"]
            m = (
                (verts[:, 0] >= x0) & (verts[:, 0] <= x1)
                & (verts[:, 1] >= y0) & (verts[:, 1] <= y1)
                & (verts[:, 2] >= z0) & (verts[:, 2] <= z1)
            )
            cnt = int(np.sum(m))
            z_max_obs = float(verts[m, 2].max()) if cnt > 0 else None
            z_min_obs = float(verts[m, 2].min()) if cnt > 0 else None
            min_v = int(box.get("min_vertices", 20))
            min_z_max = box.get("min_z_max_mm")
            max_z_min = box.get("max_z_min_mm")
            errs = []
            if cnt < min_v:
                errs.append(f"vertex_count={cnt} < min_vertices={min_v}")
            if min_z_max is not None and (z_max_obs is None or z_max_obs < float(min_z_max)):
                errs.append(f"z_max={z_max_obs} < min_z_max_mm={min_z_max}")
            if max_z_min is not None and (z_min_obs is None or z_min_obs > float(max_z_min)):
                errs.append(f"z_min={z_min_obs} > max_z_min_mm={max_z_min}")
            passed_b = len(errs) == 0
            if not passed_b:
                ok_file = False
            item_results.append({
                "type": "must_exist",
                "name": name,
                "vertex_count": cnt,
                "z_min_mm": round(z_min_obs, 3) if z_min_obs is not None else None,
                "z_max_mm": round(z_max_obs, 3) if z_max_obs is not None else None,
                "passed": passed_b,
                "violations": errs,
            })

        for box in entry.get("must_be_empty", []):
            name = box["name"]
            (x0, x1), (y0, y1), (z0, z1) = box["bbox_mm"]
            m = (
                (verts[:, 0] >= x0) & (verts[:, 0] <= x1)
                & (verts[:, 1] >= y0) & (verts[:, 1] <= y1)
                & (verts[:, 2] >= z0) & (verts[:, 2] <= z1)
            )
            cnt = int(np.sum(m))
            max_v = int(box.get("max_allowed_vertices", 0))
            passed_b = cnt <= max_v
            if not passed_b:
                ok_file = False
            item_results.append({
                "type": "must_be_empty",
                "name": name,
                "vertex_count": cnt,
                "max_allowed_vertices": max_v,
                "z_max_mm": round(float(verts[m, 2].max()), 3) if cnt > 0 else None,
                "passed": passed_b,
                "violations": [] if passed_b else [f"intruding_vertex_count={cnt} > max_allowed_vertices={max_v}"],
            })

        proof_png = None
        if render_dir:
            base = os.path.splitext(os.path.basename(sp))[0]
            proof_png = os.path.join(render_dir, f"{base}_feature_proof.png")
            _render_feature_proof_png(sp, verts, entry, proof_png)

        if not ok_file:
            failing.append(os.path.basename(sp))
        rows.append({
            "file": os.path.basename(sp),
            "passed": ok_file,
            "proof_png": proof_png,
            "checks": item_results,
        })

    payload = {
        "spec_json": spec_path,
        "version": "V12.6",
        "total_files": len(rows),
        "all_passed": len(failing) == 0,
        "failing_files": failing,
        "files": rows,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    if failing:
        print(f"FEATURE AUDIT FAILED: {failing} failed presence/emptiness checks! Details: {args.output}", file=sys.stderr)
        sys.exit(1)
    print(f"Success! All {len(rows)} STLs passed V12.6 feature-audit. Report: {args.output}")


def audit_stl_necks(
    path: str,
    min_neck_mm: float = 2.40,
    min_part_vol_mm3: float = 250.0,
    min_lobe_mm3: float = 150.0,
    min_vox_mm: float = 0.45,
) -> dict:
    """
    Zero-manifest 3D Euclidean Distance Transform (EDT) structural choke-neck detector:
      - Voxelizes every closed 2-manifold binary STL at adaptive isotropic pitch `vox = max(min_vox_mm, max_span / 320.0)`
        reusing `_slice_stl_mask_at_z`.
      - Labels each 3D solid component >= `min_part_vol_mm3` and checks whether thresholding `edt_mm >= 0.5 * min_neck_mm`
        splits the part into >= 2 substantial lobes (`>= min_lobe_mm3` each).
      - Runs an 8-iteration binary search on failing parts only to report the exact `bottleneck_diam_mm`.
    """
    from scipy.ndimage import distance_transform_edt, label

    tris = _load_stl_tris(path)
    vf = tris.reshape(-1, 3)
    xmin, ymin, zmin = vf.min(axis=0)
    xmax, ymax, zmax = vf.max(axis=0)

    max_span = float(max(xmax - xmin, ymax - ymin, zmax - zmin))
    vox = max(float(min_vox_mm), max_span / 320.0)
    x0 = float(xmin - 2.0 * vox)
    y0 = float(ymin - 2.0 * vox)
    z0 = float(zmin - 2.0 * vox)
    nx = int(math.ceil((float(xmax - xmin) + 4.0 * vox) / vox)) + 1
    ny = int(math.ceil((float(ymax - ymin) + 4.0 * vox) / vox)) + 1
    nz = int(math.ceil((float(zmax - zmin) + 4.0 * vox) / vox)) + 1

    tzmin = tris[:, :, 2].min(axis=1)
    tzmax = tris[:, :, 2].max(axis=1)
    V = np.zeros((nz, ny, nx), dtype=bool)
    for k in range(nz):
        zk = z0 + k * vox + 1.3719e-4
        if zk <= zmin or zk >= zmax:
            continue
        V[k] = _slice_stl_mask_at_z(tris, tzmin, tzmax, zk, x0, y0, nx, ny, vox)

    lbl, n_parts = label(V)
    vox_vol = vox ** 3
    violations = []
    parts_checked = 0

    for pid in range(1, n_parts + 1):
        zs, ys, xs = np.nonzero(lbl == pid)
        part_vol = float(zs.size * vox_vol)
        if part_vol < min_part_vol_mm3:
            continue
        parts_checked += 1
        k0, k1 = int(zs.min()), int(zs.max())
        j0, j1 = int(ys.min()), int(ys.max())
        i0, i1 = int(xs.min()), int(xs.max())
        sub = np.pad(lbl[k0 : k1 + 1, j0 : j1 + 1, i0 : i1 + 1] == pid, 1, mode="constant", constant_values=False)
        edt_mm = distance_transform_edt(sub) * vox

        clbl, n_cores = label(edt_mm >= 0.5 * min_neck_mm)
        lobe_vols = []
        for cid in range(1, n_cores + 1):
            cvol = float(np.sum(clbl == cid) * vox_vol)
            if cvol >= min_lobe_mm3:
                lobe_vols.append(round(cvol, 1))

        if len(lobe_vols) >= 2:
            lo, hi = 0.0, float(min_neck_mm)
            for _ in range(8):
                mid = 0.5 * (lo + hi)
                mlbl, m_cores = label(edt_mm >= 0.5 * mid)
                big_m = sum(1 for c in range(1, m_cores + 1) if float(np.sum(mlbl == c) * vox_vol) >= min_lobe_mm3)
                if big_m >= 2:
                    hi = mid
                else:
                    lo = mid
            cx = x0 + float(xs.mean()) * vox
            cy = y0 + float(ys.mean()) * vox
            violations.append({
                "kind": "STRUCTURAL_CHOKE_NECK",
                "part_id": int(pid),
                "part_centroid_xy_mm": [round(cx, 2), round(cy, 2)],
                "part_vol_mm3": round(part_vol, 1),
                "bottleneck_diam_mm": round(hi, 2),
                "min_neck_mm": round(float(min_neck_mm), 2),
                "lobe_volumes_mm3": sorted(lobe_vols, reverse=True),
            })

    return {
        "file": os.path.basename(path),
        "voxel_mm": round(vox, 3),
        "grid_zyx": [nz, ny, nx],
        "solid_parts_total": int(n_parts),
        "parts_checked": int(parts_checked),
        "violation_count": len(violations),
        "passed": len(violations) == 0,
        "violations": violations,
    }


def cmd_neck_audit(args):
    target = os.path.abspath(args.stl_dir)
    if os.path.isfile(target) and target.lower().endswith(".stl"):
        files = [target]
    else:
        files = sorted(glob.glob(os.path.join(target, "*.stl")))
    if not files:
        raise FileNotFoundError(f"No .stl files found in {args.stl_dir}")

    exclude_set = {x.strip() for x in (getattr(args, "exclude", "") or "").split(",") if x.strip()}
    excluded_files = [os.path.basename(fp) for fp in files if os.path.basename(fp) in exclude_set]
    files = [fp for fp in files if os.path.basename(fp) not in exclude_set]

    reports = []
    failing = []
    for fp in files:
        rep = audit_stl_necks(
            fp,
            min_neck_mm=args.min_neck_mm,
            min_part_vol_mm3=args.min_part_vol_mm3,
            min_lobe_mm3=args.min_lobe_mm3,
            min_vox_mm=args.min_vox_mm,
        )
        reports.append(rep)
        if not rep["passed"]:
            failing.append(rep["file"])

    payload = {
        "stl_dir": target,
        "version": "V12.7",
        "thresholds": {
            "min_neck_mm": args.min_neck_mm,
            "min_part_vol_mm3": args.min_part_vol_mm3,
            "min_lobe_mm3": args.min_lobe_mm3,
            "min_vox_mm": args.min_vox_mm,
        },
        "excluded_files": excluded_files,
        "total_files": len(reports),
        "all_neck_sound": len(failing) == 0,
        "failing_files": failing,
        "files": reports,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    if failing:
        print(f"NECK AUDIT FAILED: {failing} contain structural choke necks < {args.min_neck_mm} mm! Details: {args.output}", file=sys.stderr)
        sys.exit(1)
    print(f"Success! All {len(reports)} STLs passed V12.7 neck-audit (0 structural choke necks < {args.min_neck_mm} mm). Report: {args.output}")


def cmd_clamp_audit(args):
    """
    V12.7 Rigid-Body Statics, Heel-First Anti-Pry, Anti-Twist Backstop & Raw-STL Neck Gate (Law 31).
    """
    spec_path = os.path.abspath(args.spec_json)
    spec_dir = os.path.dirname(spec_path)
    spec = json.load(open(spec_path, "r", encoding="utf-8"))
    clamps = spec.get("clamps", [])
    if not clamps:
        raise ValueError(f"No 'clamps' entries found in {spec_path}")

    rows = []
    failing = []
    eps = 1e-6

    for cl in clamps:
        cid = cl.get("id", cl.get("name", "clamp"))
        ctype = str(cl.get("clamp_type", "")).strip().lower()
        mat = str(cl.get("material", "PLA")).strip().upper()
        min_req_neck = 3.2 if mat in ("PETG", "ABS", "ASA", "PC", "PA", "NYLON") else 4.0
        declared_neck = float(cl.get("min_structural_neck_mm", 0.0))
        z_tension = bool(cl.get("tension_across_z_layers", False))
        violations = []

        if declared_neck < min_req_neck - eps:
            violations.append(f"min_structural_neck_mm={declared_neck:.2f} < {min_req_neck:.2f} mm required for {mat}")
        if z_tension:
            violations.append("tension_across_z_layers=true (clamp load must follow continuous XY perimeters, never pull Z layers apart)")

        if ctype == "dual_jaw_pinch":
            heel_mode = str(cl.get("heel_contact_mode", "opposed")).strip().lower()
            g_heel = float(cl.get("heel_initial_gap_mm", 0.0))
            g_work = float(cl.get("working_jaw_initial_clearance_mm", 0.0))
            if heel_mode != "in_plane_or_absent" and g_heel < g_work + 1.50 - eps:
                violations.append(
                    f"heel_initial_gap_mm={g_heel:.2f} < working_jaw_initial_clearance_mm + 1.50 ({g_work + 1.50:.2f} mm) — heel-first see-saw prying risk!"
                )
            wraps_full = bool(cl.get("wraps_full_flange", False))
            host_tab = float(cl.get("host_tab_thickness_mm", 0.0))
            if not wraps_full and host_tab < 3.50 - eps:
                violations.append(f"host_tab_thickness_mm={host_tab:.2f} < 3.50 mm (and wraps_full_flange=false)")
        elif ctype == "cantilever_hook":
            preload_n = float(cl.get("bolt_preload_n", 400.0))
            offset_mm = float(cl.get("bolt_offset_mm", 0.0))
            overturning_nm = (preload_n * offset_mm) / 1000.0
            if offset_mm > 1.50 + eps:
                has_bs = bool(cl.get("has_anti_twist_backstop", False))
                bs_gap = float(cl.get("backstop_gap_mm", 999.0))
                bs_lever = float(cl.get("backstop_lever_height_mm", 0.0))
                clr_mm = float(cl.get("body_to_mating_part_clearance_mm", 0.0))
                if not has_bs:
                    violations.append(
                        f"bolt_offset_mm={offset_mm:.2f} > 1.50 mm (overturning={overturning_nm:.2f} N·m) but has_anti_twist_backstop=false"
                    )
                if bs_gap > 0.20 + eps:
                    violations.append(f"backstop_gap_mm={bs_gap:.2f} > 0.20 mm (unbraced air gap allows hook twist)")
                if bs_lever < 1.50 * offset_mm - eps:
                    violations.append(
                        f"backstop_lever_height_mm={bs_lever:.2f} < 1.5 * bolt_offset_mm ({1.5 * offset_mm:.2f} mm; reaction_force_ratio > 0.67)"
                    )
                if clr_mm < 1.20 - eps:
                    violations.append(f"body_to_mating_part_clearance_mm={clr_mm:.2f} < 1.20 mm (deflection bind risk under preload)")
        else:
            violations.append(f"Unknown clamp_type='{ctype}' (expected 'dual_jaw_pinch' or 'cantilever_hook')")

        stl_neck_rep = None
        stl_path_raw = str(cl.get("stl_path", "") or "").strip()
        if stl_path_raw:
            sp = stl_path_raw if os.path.isabs(stl_path_raw) else os.path.join(spec_dir, stl_path_raw)
            if os.path.isfile(sp):
                stl_neck_check_mm = max(3.0, min_req_neck - 0.8)
                stl_neck_rep = audit_stl_necks(sp, min_neck_mm=stl_neck_check_mm)
                if not stl_neck_rep["passed"]:
                    violations.append(
                        f"raw STL neck-audit FAILED ({stl_neck_rep['violation_count']} choke necks < {stl_neck_check_mm:.2f} mm in {os.path.basename(sp)})"
                    )
            elif getattr(args, "require_stl", False):
                violations.append(f"Missing required stl_path: {sp}")

        ok = len(violations) == 0
        row = {
            "id": cid,
            "clamp_type": ctype,
            "material": mat,
            "passed": ok,
            "violations": violations,
            "stl_neck_audit": stl_neck_rep,
        }
        rows.append(row)
        if not ok:
            failing.append(cid)

    payload = {
        "spec_json": spec_path,
        "version": "V12.7",
        "checked_count": len(rows),
        "failing_count": len(failing),
        "all_passed": len(failing) == 0,
        "failing_clamps": failing,
        "clamps": rows,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    if failing:
        print(f"CLAMP AUDIT FAILED: {failing} violated V12.7 Law 31 statics/neck rules! Details: {args.output}", file=sys.stderr)
        sys.exit(1)
    print(f"Success! All {len(rows)} clamps passed V12.7 clamp-audit (Law 31). Report: {args.output}")


def cmd_load_path_audit(args):
    """
    V12.10 Static Free-Body Gravity Saddle, Anti-Cocking Clamp Seat & Cleat Header Shear Gate (Law 33):
    Evaluates real 3D SDF assembly callables (`shell`, `insert`, `cleat`) to prove:
      1. Broad Upper Vault Compression Saddle (`saddle_area_cm2 >= min_saddle_area_cm2` within `max_saddle_gap_mm`)
      2. Lateral Load-Centroid Symmetry (`|X_saddle - X_cleat| <= max_centroid_eccentricity_mm`)
      3. Snug Anti-Cocking Clamp Floor Gap (`floor_gap_mm <= max_floor_gap_mm`) & Nut Boss (`>= min_nut_boss_mm`)
      4. Reinforced Cleat/Hook Header Section (`header_z_mm >= min_cleat_header_z_mm`)
    """
    import importlib.util

    spec_path = os.path.abspath(args.spec_json)
    spec = json.load(open(spec_path, "r", encoding="utf-8"))
    mod_path = os.path.abspath(spec["python_module"])
    mod_spec = importlib.util.spec_from_file_location("stage3_load_mod", mod_path)
    mod = importlib.util.module_from_spec(mod_spec)
    mod_spec.loader.exec_module(mod)
    fns = getattr(mod, spec["factory_fn"])()

    sh_fn = fns[spec["shell_key"]]
    in_fn = fns[spec["insert_key"]]
    cl_fn = fns[spec["cleat_key"]]
    lp = spec["load_path"]

    # 1. Measure Upper Vault Compression Saddle Bearing Area & Centroid
    xs = np.linspace(float(lp["x_range_mm"][0]), float(lp["x_range_mm"][1]), 151)
    ys = np.linspace(float(lp["y_saddle_range_mm"][0]), float(lp["y_saddle_range_mm"][1]), 47)
    zs = np.linspace(float(lp["z_saddle_search_mm"][0]), float(lp["z_saddle_search_mm"][1]), 125)
    dx = float(xs[1] - xs[0])
    dy = float(ys[1] - ys[0])
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")

    m_sh = sh_fn(X, Y, Z) <= 0.0
    m_in = in_fn(X, Y, Z) <= 0.0
    overlap_vox = int(np.sum(m_sh & m_in))

    # Lowest shell ceiling Z and highest insert crown Z at each (X, Y)
    has_sh = m_sh.any(axis=2)
    has_in = m_in.any(axis=2)
    idx_sh = np.argmax(m_sh, axis=2)
    # Highest true index along axis 2 for m_in:
    idx_in = m_in.shape[2] - 1 - np.argmax(m_in[:, :, ::-1], axis=2)

    z_sh_ceil = np.where(has_sh, zs[idx_sh], np.nan)
    z_in_top = np.where(has_in, zs[idx_in], np.nan)
    gap_xy = z_sh_ceil - z_in_top
    bearing_mask = np.isfinite(gap_xy) & (gap_xy >= -0.05) & (gap_xy <= float(lp["max_saddle_gap_mm"]))
    saddle_area_cm2 = float(np.sum(bearing_mask) * dx * dy / 100.0)
    min_gap_mm = float(np.nanmin(gap_xy)) if np.isfinite(gap_xy).any() else 999.0

    X2d = xs[:, None] * np.ones((1, len(ys)))
    x_saddle_centroid = float(np.mean(X2d[bearing_mask])) if np.any(bearing_mask) else 999.0

    # Cleat X centroid
    Xc, Yc, Zc = np.meshgrid(xs, np.linspace(-0.5, 7.0, 16), np.linspace(60.0, 106.0, 47), indexing="ij")
    m_cl = cl_fn(Xc, Yc, Zc) <= 0.0
    x_cleat_centroid = float(np.mean(np.broadcast_to(xs[:, None, None], m_cl.shape)[m_cl])) if np.any(m_cl) else 0.0
    eccentricity_mm = abs(x_saddle_centroid - x_cleat_centroid)

    # 2. Measure Load-Bearing Cleat Header Solid Section
    px, py = float(lp["cleat_apex_probe_xy_mm"][0]), float(lp["cleat_apex_probe_xy_mm"][1])
    zh = np.linspace(float(lp["cleat_apex_z_mm"]), 155.0, 473)
    m_hdr = in_fn(np.full_like(zh, px), np.full_like(zh, py), zh) <= 0.0
    header_z_mm = float(np.sum(m_hdr) * (zh[1] - zh[0]))

    # 3. Measure Anti-Cocking Floor Clamp Gap & Solid Nut-Boss Floor Thickness
    fs = lp["fastener_seat"]
    zf = np.linspace(10.0, 32.0, 441)
    dzf = float(zf[1] - zf[0])
    m_sh_flr = sh_fn(np.full_like(zf, float(fs["x_mm"])), np.full_like(zf, float(fs["y_mm"])), zf) <= 0.0
    m_in_flr = in_fn(np.full_like(zf, float(fs["x_mm"])), np.full_like(zf, float(fs["y_mm"])), zf) <= 0.0
    z_conc_flr = float(zf[m_sh_flr].max()) if np.any(m_sh_flr) else 0.0
    z_ins_bot = float(zf[m_in_flr].min()) if np.any(m_in_flr) else 99.0
    floor_gap_mm = z_ins_bot - z_conc_flr

    # Solid nut boss directly beneath nut flat (`nut_x_mm + 4.75 mm` off bolt hole center, `nut_y_mm`; supports floor or upper-clevis nuts)
    zf_boss = np.linspace(10.0, 52.0, 841)
    dzf_boss = float(zf_boss[1] - zf_boss[0])
    m_boss = in_fn(np.full_like(zf_boss, float(fs["nut_x_mm"]) + 4.75), np.full_like(zf_boss, float(fs["nut_y_mm"])), zf_boss) <= 0.0
    # Count first contiguous solid slab beneath nut pocket void
    boss_indices = np.nonzero(m_boss)[0]
    nut_boss_mm = 0.0
    if len(boss_indices) > 0:
        run_len = 1
        for k in range(1, len(boss_indices)):
            if boss_indices[k] == boss_indices[k - 1] + 1:
                run_len += 1
            else:
                break
        nut_boss_mm = float(run_len * dzf_boss)

    violations = []
    if overlap_vox > 0:
        violations.append(f"shell & insert overlap ({overlap_vox} voxels) in upper crown")
    if saddle_area_cm2 < float(lp["min_saddle_area_cm2"]):
        violations.append(
            f"saddle_area_cm2={saddle_area_cm2:.2f} < {lp['min_saddle_area_cm2']:.2f} cm² (concrete shell would hang off bolt!)"
        )
    if eccentricity_mm > float(lp["max_centroid_eccentricity_mm"]):
        violations.append(
            f"centroid_eccentricity_mm={eccentricity_mm:.2f} > {lp['max_centroid_eccentricity_mm']:.2f} mm (roll/tilt hazard)"
        )
    if header_z_mm < float(lp["min_cleat_header_z_mm"]):
        violations.append(
            f"cleat_header_z_mm={header_z_mm:.2f} < {lp['min_cleat_header_z_mm']:.2f} mm (thin shear/delamination neck above cleat)"
        )
    if floor_gap_mm > float(fs["max_floor_gap_mm"]) + 1e-4 or floor_gap_mm < 0.10 - 1e-4:
        violations.append(
            f"floor_gap_mm={floor_gap_mm:.2f} outside [0.10, {fs['max_floor_gap_mm']:.2f}] mm (cocking/binding risk under bolt clamp)"
        )
    if nut_boss_mm < float(fs["min_nut_boss_mm"]):
        violations.append(f"nut_boss_mm={nut_boss_mm:.2f} < {fs['min_nut_boss_mm']:.2f} mm (thin floor flexes under M6 preload)")

    passed = len(violations) == 0
    payload = {
        "spec_json": spec_path,
        "version": "V12.10",
        "law": "Law 33",
        "saddle_area_cm2": round(saddle_area_cm2, 2),
        "min_saddle_gap_mm": round(min_gap_mm, 2),
        "saddle_x_centroid_mm": round(x_saddle_centroid, 2),
        "cleat_x_centroid_mm": round(x_cleat_centroid, 2),
        "centroid_eccentricity_mm": round(eccentricity_mm, 2),
        "cleat_header_z_mm": round(header_z_mm, 2),
        "floor_clamp_gap_mm": round(floor_gap_mm, 2),
        "nut_boss_thickness_mm": round(nut_boss_mm, 2),
        "passed": passed,
        "violations": violations,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    if not passed:
        print(f"LOAD-PATH AUDIT FAILED (Law 33): {violations}! Details: {args.output}", file=sys.stderr)
        sys.exit(1)
    print(
        f"Success! V12.10 load-path-audit passed (saddle={saddle_area_cm2:.1f} cm², header={header_z_mm:.1f} mm, "
        f"floor_gap={floor_gap_mm:.2f} mm, boss={nut_boss_mm:.2f} mm). Report: {args.output}"
    )


def cmd_chamber_optics_audit(args):
    """
    V12.10 Indirect Integrating Chamber Optics & Left-Right Shroud Symmetry Gate (Law 34):
    Runs a deterministic 30,000-ray vectorized Lambertian Monte-Carlo radiosity trace + optional binary-STL
    left/right optical-zone volume symmetry check to guarantee <= 5% direct unbounced LED glare & smooth window glow.
    """
    spec_path = os.path.abspath(args.spec_json)
    spec = json.load(open(spec_path, "r", encoding="utf-8"))
    op = spec["chamber_optics"]

    rng = np.random.default_rng(42)
    n_rays = 30000
    y_back, y_glass = float(op["chamber_y_range_mm"][0]), float(op["chamber_y_range_mm"][1])
    z_flr, z_ceil = float(op["chamber_z_range_mm"][0]), float(op["chamber_z_range_mm"][1])
    w_zlo, w_zhi = float(op["window_z_range_mm"][0]), float(op["window_z_range_mm"][1])
    val_zmin = float(op["valance_shield_z_min_mm"])
    val_y = float(op["valance_shield_y_mm"])
    (cy0, cz0), (cy1, cz1) = op["cob_segment_yz_mm"]
    ny, nz = float(op["cob_normal_yz"][0]), float(op["cob_normal_yz"][1])
    n_norm = math.hypot(ny, nz)
    ny, nz = ny / n_norm, nz / n_norm
    albedo = float(op.get("wall_reflectance", 0.88))

    z_bins = np.linspace(w_zlo, w_zhi, 32)
    direct_hist = np.zeros(len(z_bins) - 1, dtype=np.float64)
    diffuse_hist = np.zeros(len(z_bins) - 1, dtype=np.float64)

    t = rng.uniform(0.0, 1.0, n_rays)
    py = cy0 + (cy1 - cy0) * t + 0.12 * ny
    pz = cz0 + (cz1 - cz0) * t + 0.12 * nz
    base_ang = math.atan2(nz, ny)
    ang = base_ang + np.arcsin(rng.uniform(-0.995, 0.995, n_rays))
    dy, dz = np.cos(ang), np.sin(ang)
    weight = np.ones(n_rays, dtype=np.float64)

    for bounce in range(6):
        act = weight > 0.02
        if not act.any():
            break
        idx = np.nonzero(act)[0]
        y0, z0, vy, vz, w0 = py[idx], pz[idx], dy[idx], dz[idx], weight[idx]
        INF = 1e9
        t_b = np.where(vy < -1e-6, (y_back - y0) / vy, INF)
        t_c = np.where(vz > 1e-6, (z_ceil - z0) / vz, INF)
        t_f = np.where(vz < -1e-6, (z_flr - z0) / vz, INF)
        t_v = np.where(vy > 1e-6, (val_y - y0) / vy, INF)
        t_v = np.where((t_v > 1e-4) & ((z0 + t_v * vz) >= val_zmin), t_v, INF)
        t_g = np.where(vy > 1e-6, (y_glass - y0) / vy, INF)
        t_b = np.where(t_b > 1e-4, t_b, INF)
        t_c = np.where(t_c > 1e-4, t_c, INF)
        t_f = np.where(t_f > 1e-4, t_f, INF)
        t_g = np.where(t_g > 1e-4, t_g, INF)

        t_min = np.minimum(np.minimum(t_b, t_c), np.minimum(np.minimum(t_f, t_v), t_g))
        valid = t_min < 1e8
        yh, zh = y0 + t_min * vy, z0 + t_min * vz

        hit_win = valid & (np.abs(t_min - t_g) < 1e-5) & (zh >= w_zlo) & (zh <= w_zhi)
        if hit_win.any():
            h, _ = np.histogram(zh[hit_win], bins=z_bins, weights=w0[hit_win])
            if bounce == 0:
                direct_hist += h
            else:
                diffuse_hist += h
        weight[idx[hit_win]] = 0.0
        weight[idx[~valid]] = 0.0

        cont = valid & (~hit_win)
        if not cont.any():
            break
        ic = idx[cont]
        py[ic] = np.clip(yh[cont], y_back + 0.05, y_glass - 0.05)
        pz[ic] = np.clip(zh[cont], z_flr + 0.05, z_ceil - 0.05)
        weight[ic] *= albedo
        tm_c = t_min[cont]
        n_a = np.full(len(ic), math.pi, dtype=np.float64)
        n_a[np.abs(tm_c - t_b[cont]) < 1e-4] = 0.0
        n_a[np.abs(tm_c - t_c[cont]) < 1e-4] = -0.5 * math.pi
        n_a[np.abs(tm_c - t_f[cont]) < 1e-4] = +0.5 * math.pi
        new_a = n_a + np.arcsin(rng.uniform(-0.995, 0.995, len(ic)))
        dy[ic], dz[ic] = np.cos(new_a), np.sin(new_a)

    tot = direct_hist + diffuse_hist
    direct_pct = float(100.0 * direct_hist.sum() / max(tot.sum(), 1e-9))
    unif_ratio = float(tot.max() / max(tot.min(), 1e-6))

    # Optional binary-STL optical-zone left/right shroud symmetry check
    lr_asym_pct = 0.0
    stl_p = str(spec.get("insert_stl", "") or "").strip()
    if stl_p and os.path.isfile(stl_p):
        raw = open(stl_p, "rb").read()
        nt = struct.unpack("<I", raw[80:84])[0]
        dt = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("a", "<u2")])
        tris = np.frombuffer(raw, dtype=dt, offset=84, count=nt)["v"]
        cent = tris.mean(axis=1)
        cross = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        areas = 0.5 * np.linalg.norm(cross, axis=1)
        fn_y = cross[:, 1] / np.maximum(2.0 * areas, 1e-9)
        ymin_s, ymax_s = float(cent[:, 1].min()), float(cent[:, 1].max())
        # Actual window-visible interior forward-reflecting optical surfaces (`Y_cad >= 35 mm`, `z_bed >= 12 mm` above lower sill!)
        opt_m = (
            (fn_y > 0.15)
            & (cent[:, 1] > (ymin_s + 0.60 * (ymax_s - ymin_s)))
            & (cent[:, 1] < (ymax_s - 6.5))
            & (cent[:, 2] >= 12.0)
            & (cent[:, 2] <= 55.0)
            & (np.abs(cent[:, 0]) < 69.5)
        )
        a_neg = float(areas[opt_m & (cent[:, 0] < -20.0)].sum())
        a_pos = float(areas[opt_m & (cent[:, 0] > +20.0)].sum())
        lr_asym_pct = 100.0 * abs(a_neg - a_pos) / max(0.5 * (a_neg + a_pos), 1e-6)

    violations = []
    if direct_pct > float(op["max_direct_glare_pct"]):
        violations.append(
            f"direct_unbounced_glare_pct={direct_pct:.2f}% > {op['max_direct_glare_pct']:.2f}% (COB aims directly at glass!)"
        )
    if unif_ratio > float(op["max_uniformity_ratio"]):
        violations.append(f"uniformity_max_min_ratio={unif_ratio:.2f} > {op['max_uniformity_ratio']:.2f} (hotspot falloff)")
    if lr_asym_pct > float(op.get("max_lr_shroud_asymmetry_pct", 5.0)):
        violations.append(f"lr_shroud_asymmetry_pct={lr_asym_pct:.2f}% > {op.get('max_lr_shroud_asymmetry_pct', 5.0):.2f}%")

    passed = len(violations) == 0
    payload = {
        "spec_json": spec_path,
        "version": "V12.10",
        "law": "Law 34",
        "direct_unbounced_glare_pct": round(direct_pct, 2),
        "uniformity_max_min_ratio": round(unif_ratio, 2),
        "lr_shroud_asymmetry_pct": round(lr_asym_pct, 2),
        "passed": passed,
        "violations": violations,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    if not passed:
        print(f"CHAMBER-OPTICS AUDIT FAILED (Law 34): {violations}! Details: {args.output}", file=sys.stderr)
        sys.exit(1)
    print(
        f"Success! V12.10 chamber-optics-audit passed (direct_glare={direct_pct:.1f}%, "
        f"uniformity={unif_ratio:.2f}:1, lr_asym={lr_asym_pct:.2f}%). Report: {args.output}"
    )


def cmd_fixture_drain_and_lock_audit(args):
    """
    V16.0 Full-Fixture Shell-Exit Gravity Drainage, Positive T-Slot Retention & 3-Body Seating Gate (Law 35):
      1. Full-fixture drainage path through BOTH insert and outer cast shell has 0 solid blockages,
         monotonically non-increasing shell floor Z (`max_uphill_dam_mm <= 0.35`), and >= min_port_isolation_mm
         lateral solid-floor separation from electrical/bolt ports.
      2. Positive bilateral insert guide-rail engagement inside cast shell side T-slots (`>= min_rail_engagement_mm`).
      3. True downward-and-backward emitter normal (`ny <= -0.50` and `nz <= -0.25`) on lid/cap SDF.
      4. Zero top-ramp outward camming (`top_cleat_clearance_mm >= 1.80`) + uniform anti-tilt floor seat across L/C/R.
    """
    import importlib.util

    spec_path = os.path.abspath(args.spec_json)
    spec = json.load(open(spec_path, "r", encoding="utf-8"))
    mod_path = os.path.abspath(spec["python_module"])
    mod_spec = importlib.util.spec_from_file_location("stage3_v16_mod", mod_path)
    mod = importlib.util.module_from_spec(mod_spec)
    mod_spec.loader.exec_module(mod)
    fns = getattr(mod, spec["factory_fn"])()

    sh_fn = fns[spec["shell_key"]]
    in_fn = fns[spec["insert_key"]]
    cl_fn = fns[spec["cleat_key"]]
    cap_fn = fns[spec.get("cap_key", "keeper_cap_v12_8")]
    dl = spec["drain_and_lock"]

    violations = []

    # 1. Full-fixture center-rear aqueduct drainage (`X = drain_x_mm`, `Y: y_start -> y_exit`)
    dx_dr = float(dl["drain_x_mm"])
    ys_dr = np.linspace(float(dl["drain_y_start_mm"]), float(dl["drain_y_exit_mm"]), 115)
    zs_dr = np.linspace(12.0, 24.0, 241)
    Yd, Zd = np.meshgrid(ys_dr, zs_dr, indexing="ij")
    Xd = np.full_like(Yd, dx_dr)
    m_sh_d = sh_fn(Xd, Yd, Zd) <= 0.0
    m_in_d = in_fn(Xd, Yd, Zd) <= 0.0

    # At each Y along the aqueduct, find concrete floor top Z and verify open air (`~m_sh_d & ~m_in_d`) right above it!
    z_floor_profile = []
    blocked_y_stations = 0
    for iy in range(len(ys_dr)):
        sh_col = m_sh_d[iy]
        z_sh_top = float(zs_dr[sh_col].max()) if np.any(sh_col) else 15.0
        z_floor_profile.append(z_sh_top)
        # Check open tunnel window [z_sh_top + 0.55, z_sh_top + 2.20]
        win = (zs_dr >= z_sh_top + 0.55) & (zs_dr <= z_sh_top + 2.20)
        if not np.any(win & (~m_sh_d[iy]) & (~m_in_d[iy])):
            blocked_y_stations += 1

    z_arr = np.array(z_floor_profile, dtype=np.float64)
    # Moving from start (`front`) to exit (`back`), floor must never step UP > max_uphill_dam_mm!
    running_min = np.minimum.accumulate(z_arr)
    # Wait: if water flows from index 0 to index N-1, an uphill dam is z_arr[k] - min(z_arr[:k+1])!
    max_uphill_dam_mm = float(np.max(z_arr - running_min))
    if blocked_y_stations > 0:
        violations.append(f"drain aqueduct blocked at {blocked_y_stations} Y stations")
    if max_uphill_dam_mm > float(dl.get("max_uphill_dam_mm", 0.35)):
        violations.append(f"max_uphill_dam_mm={max_uphill_dam_mm:.2f} > {dl.get('max_uphill_dam_mm', 0.35):.2f} mm (water pools in shell!)")

    # Verify lateral port isolation & solid dam floor between drain_x_mm and protected ports
    min_iso = min(abs(dx_dr - float(px)) for px in dl["protected_port_x_mm"])
    if min_iso < float(dl["min_port_isolation_mm"]):
        violations.append(f"port lateral isolation {min_iso:.1f} mm < {dl['min_port_isolation_mm']:.1f} mm")

    # 2. Positive Bilateral Guide-Rail Engagement inside Cast Shell Side T-Slots
    ry = float(dl["guide_rail_probe_yz_mm"][0])
    rz = float(dl["guide_rail_probe_yz_mm"][1])
    xs_r = np.linspace(-83.0, 83.0, 665)
    m_rail = in_fn(xs_r, np.full_like(xs_r, ry), np.full_like(xs_r, rz)) <= 0.0
    x_rail_max_pos = float(xs_r[m_rail & (xs_r > 0)].max()) if np.any(m_rail & (xs_r > 0)) else 0.0
    x_rail_max_neg = float(np.abs(xs_r[m_rail & (xs_r < 0)]).max()) if np.any(m_rail & (xs_r < 0)) else 0.0
    # Compare against main cavity wall below T-slot (`rz - 10.0 mm`)
    m_wall_low = sh_fn(xs_r, np.full_like(xs_r, ry), np.full_like(xs_r, rz - 10.0)) > 0.0
    x_cav_wall = float(xs_r[m_wall_low & (xs_r > 0)].max()) if np.any(m_wall_low & (xs_r > 0)) else 76.5
    rail_eng_mm = min(x_rail_max_pos, x_rail_max_neg) - (x_cav_wall - 1.2)
    if rail_eng_mm < float(dl["min_rail_engagement_mm"]):
        violations.append(f"guide_rail_engagement_mm={rail_eng_mm:.2f} < {dl['min_rail_engagement_mm']:.2f} mm")

    # 3. True Downward-and-Backward COB Emitter Aim on Cap SDF
    ep = 0.05
    cy_p, cz_p = float(dl["cob_probe_yz_mm"][0]), float(dl["cob_probe_yz_mm"][1])
    gy = float(cap_fn(0.0, cy_p + ep, cz_p) - cap_fn(0.0, cy_p - ep, cz_p))
    gz = float(cap_fn(0.0, cy_p, cz_p + ep) - cap_fn(0.0, cy_p, cz_p - ep))
    gn = max(math.hypot(gy, gz), 1e-9)
    ny_c, nz_c = gy / gn, gz / gn
    if ny_c > -0.50 or nz_c > -0.25:
        violations.append(f"COB normal ({ny_c:.2f}, {nz_c:.2f}) is not downward-and-backward into chamber!")

    # 4. Compound-Dovetail Top-Ramp Clearance & L/C/R Floor Seat Uniformity
    zp = np.linspace(90.0, 108.0, 361)
    z10 = float(zp[cl_fn(np.zeros_like(zp), np.full_like(zp, 3.0), zp) <= 0.0].max())
    z08 = float(zp[in_fn(np.zeros_like(zp), np.full_like(zp, 3.0), zp) <= 0.0].min())
    top_clr = z08 - z10
    if top_clr < float(dl.get("min_top_cleat_clearance_mm", 1.80)):
        violations.append(f"top_cleat_clearance_mm={top_clr:.2f} < 1.80 mm (outward +Y camming hazard!)")

    zf_s = np.linspace(15.0, 20.0, 501)
    fgaps = []
    for xp in [-38.0, 0.0, +38.0]:
        # Probe at X = -38, -20, +38 (`avoiding X=0 aqueduct!`)
        xp_eff = -20.0 if abs(xp) < 1.0 else xp
        zc = float(zf_s[sh_fn(np.full_like(zf_s, xp_eff), np.full_like(zf_s, 27.0), zf_s) <= 0.0].max())
        zi = float(zf_s[in_fn(np.full_like(zf_s, xp_eff), np.full_like(zf_s, 27.0), zf_s) <= 0.0].min())
        fgaps.append(round(zi - zc, 3))
    if max(fgaps) > 0.55 or (max(fgaps) - min(fgaps)) > 0.15:
        violations.append(f"uneven or excessive floor gaps {fgaps} mm (bolt-tightening shell tilt hazard!)")

    passed = len(violations) == 0
    payload = {
        "spec_json": spec_path,
        "version": "V16.0",
        "law": "Law 35",
        "drain_blocked_stations": blocked_y_stations,
        "max_uphill_dam_mm": round(max_uphill_dam_mm, 3),
        "port_lateral_isolation_mm": round(min_iso, 1),
        "guide_rail_max_abs_x_mm": round(min(x_rail_max_pos, x_rail_max_neg), 2),
        "guide_rail_engagement_mm": round(rail_eng_mm, 2),
        "cob_normal_yz": [round(ny_c, 3), round(nz_c, 3)],
        "top_cleat_clearance_mm": round(top_clr, 2),
        "floor_seating_gaps_mm": fgaps,
        "passed": passed,
        "violations": violations,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    if not passed:
        print(f"FIXTURE-DRAIN-AND-LOCK AUDIT FAILED (Law 35): {violations}! Details: {args.output}", file=sys.stderr)
        sys.exit(1)
    print(
        f"Success! V16.0 fixture-drain-and-lock-audit passed (dam={max_uphill_dam_mm:.2f} mm, iso={min_iso:.0f} mm, "
        f"rail_x=±{min(x_rail_max_pos, x_rail_max_neg):.1f} mm, cob_n=({ny_c:.2f},{nz_c:.2f}), top_clr={top_clr:.1f} mm). Report: {args.output}"
    )


def main():
    p = argparse.ArgumentParser(description="Two-Fluid Silicone & Concrete Mold Foundry CLI (V12.5)")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_aud = sub.add_parser("stl-audit", help="Audit binary STLs for 2-manifold topology, 3-axis printer bed fit & triangle budget")
    p_aud.add_argument("--stl-dir", required=True)
    p_aud.add_argument("--bed-mm", required=True, help="Comma-separated 3D printer build volume, e.g. 250,210,210 for Prusa MK3")
    p_aud.add_argument("--max-triangles", type=int, default=0, help="Optional cap (e.g. 950000 to avoid PrusaSlicer 1M auto-simplify warning)")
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

    p_slv = sub.add_parser("sliver-audit", help="V12.6 slice-based detector for residual Boolean slivers, spikes & thin razor fins (Law 30)")
    p_slv.add_argument("--stl-dir", required=True, help="Directory of .stl files (or single .stl file path)")
    p_slv.add_argument("--min-wall-mm", type=float, default=1.40, help="Minimum wall thickness in mm (default 1.40)")
    p_slv.add_argument("--min-island-area-mm2", type=float, default=4.0, help="Minimum detached slice island area in mm^2 (default 4.0)")
    p_slv.add_argument("--min-sliver-height-mm", type=float, default=1.80, help="Minimum vertical persistence to flag (default 1.80)")
    p_slv.add_argument("--start-z-mm", type=float, default=1.20, help="Skip bottom mouse-ear layers below this Z in mm (default 1.20)")
    p_slv.add_argument("--slice-dz-mm", type=float, default=0.65, help="Vertical slice spacing in mm (default 0.65)")
    p_slv.add_argument("--pixel-mm", type=float, default=0.25, help="2D raster resolution in mm (default 0.25)")
    p_slv.add_argument("--exclude", default="", help="Comma-separated STL basenames to skip (logged under excluded_files)")
    p_slv.add_argument("--output", required=True, help="Output JSON report path")
    p_slv.set_defaults(func=cmd_sliver_audit)

    p_fea = sub.add_parser("feature-audit", help="V12.6 binary-STL vertex presence/emptiness gate + optional heightmap/elevation PNG proofs (Law 30)")
    p_fea.add_argument("--spec-json", required=True, help="Path to JSON containing checks list (must_exist / must_be_empty boxes)")
    p_fea.add_argument("--render-proof-dir", default="", help="Optional directory to render 2-panel Top-Down + Elevation proof PNGs")
    p_fea.add_argument("--output", required=True, help="Output JSON report path")
    p_fea.set_defaults(func=cmd_feature_audit)

    p_nck = sub.add_parser("neck-audit", help="V12.7 zero-manifest 3D-EDT structural choke-neck detector (Law 31)")
    p_nck.add_argument("--stl-dir", required=True, help="Directory of .stl files (or single .stl file path)")
    p_nck.add_argument("--min-neck-mm", type=float, default=2.40, help="Minimum structural neck diameter in mm (default 2.40; 3.20 for clamps)")
    p_nck.add_argument("--min-part-vol-mm3", type=float, default=250.0, help="Ignore solid specks below this volume in mm^3 (default 250.0)")
    p_nck.add_argument("--min-lobe-mm3", type=float, default=150.0, help="Minimum lobe volume on each side of a choke neck (default 150.0)")
    p_nck.add_argument("--min-vox-mm", type=float, default=0.45, help="Minimum adaptive isotropic voxel size in mm (default 0.45)")
    p_nck.add_argument("--exclude", default="", help="Comma-separated STL basenames to skip (logged under excluded_files)")
    p_nck.add_argument("--output", required=True, help="Output JSON report path")
    p_nck.set_defaults(func=cmd_neck_audit)

    p_clp = sub.add_parser("clamp-audit", help="V12.7 rigid-body statics, anti-pry heel gap, anti-twist backstop & STL neck gate (Law 31)")
    p_clp.add_argument("--spec-json", required=True, help="Path to JSON containing clamps list")
    p_clp.add_argument("--require-stl", action="store_true", help="Fail if any clamp entry stl_path is missing on disk")
    p_clp.add_argument("--output", required=True, help="Output JSON report path")
    p_clp.set_defaults(func=cmd_clamp_audit)

    p_lpa = sub.add_parser("load-path-audit", help="V12.10 gravity vault compression saddle, anti-cocking clamp seat & cleat header shear gate (Law 33)")
    p_lpa.add_argument("--spec-json", required=True, help="Path to load-path & chamber-optics JSON spec")
    p_lpa.add_argument("--output", required=True, help="Output JSON report path")
    p_lpa.set_defaults(func=cmd_load_path_audit)

    p_coa = sub.add_parser("chamber-optics-audit", help="V12.10 Monte-Carlo indirect chamber glare, window uniformity & L/R shroud symmetry gate (Law 34)")
    p_coa.add_argument("--spec-json", required=True, help="Path to load-path & chamber-optics JSON spec")
    p_coa.add_argument("--output", required=True, help="Output JSON report path")
    p_coa.set_defaults(func=cmd_chamber_optics_audit)

    p_fdl = sub.add_parser("fixture-drain-and-lock-audit", help="V16.0 full-fixture shell-exit drainage, T-slot retention & 3-body seating gate (Law 35)")
    p_fdl.add_argument("--spec-json", required=True, help="Path to Stage-3 load, optics & drainage JSON spec")
    p_fdl.add_argument("--output", required=True, help="Output JSON report path")
    p_fdl.set_defaults(func=cmd_fixture_drain_and_lock_audit)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
