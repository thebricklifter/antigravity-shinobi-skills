#!/usr/bin/env python3
"""
Two-Fluid Silicone & Concrete Mold Foundry CLI (`mold_foundry_cli.py` — V10 Smooth Edition).

Subcommands (all write structured JSON to `--output`):
  - `stl-audit`             : Audits binary STLs for closed 2-manifold topology & sorted 3-axis printer bed fit (e.g. Prusa MK3 250,210,210).
  - `slicer-overhang-audit` : Audits pre-oriented (`Z=0`) STLs for first-layer bed contact (`cm^2`) & mid-air horizontal ceilings/slits (`nz < -0.88` above `6.5 mm`) to guarantee `Supports: None`.
  - `buoyancy`              : Computes Archimedes float & dynamic concrete vibration uplift forces vs. M6 hold-down bolt preload.
  - `mix-recipe`            : Computes exact Shore 25A–30A platinum silicone (Part A + B) & low-w/c GFRC concrete + AR fiber + pigment weights.
  - `scaffold`              : Scaffolds a new V10 Smooth Two-Fluid Mold & Anti-Warp PLA CAD project (`sdf_callable_to_smooth_mesh`).
"""

import argparse
import glob
import json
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

    v0, v1, v2 = verts[:, 0], verts[:, 1], verts[:, 2]
    vol_cm3 = float(np.sum(np.einsum("ij,ij->i", v0, np.cross(v1, v2))) / 6000.0)
    dims = sorted((v_flat.max(axis=0) - v_flat.min(axis=0)).tolist())
    fits_bed = all(d <= b for d, b in zip(dims, sorted_bed_mm))

    return {
        "file": os.path.basename(path),
        "bytes": fsize,
        "triangles": int(n_tris),
        "sorted_dims_mm": [round(d, 2) for d in dims],
        "volume_cm3": round(vol_cm3, 2),
        "boundary_edges": boundary_he,
        "nonmanifold_edges": dup_directed,
        "degenerate_tris": deg,
        "closed_2manifold": (deg == 0 and dup_directed == 0 and boundary_he == 0 and vol_cm3 > 0.01),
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
Starter V10 Smooth Two-Fluid Silicone + Concrete Mold Project (Target Bed Sorted Limit: {bed_sorted} mm).
Enforces:
  1. 0 concrete voxels within 4.0 mm of 3D-printed plastic (`binary_dilation`)
  2. 0 overlapping voxels across all closed mold assembly states (`check_pairwise_disjoint`)
  3. 0 swept-volume extraction undercut voxels (`swept_undercut_count`)
  4. Sub-micron Newton+QEM smooth chamfers & circular bores (`sdf_callable_to_smooth_mesh`)
  5. Outer-wall-down zero-support wing orientations + Dual-Pin Ejector Press Stand.
"""
import os
import numpy as np
from scipy.ndimage import binary_dilation
from cad_engine import (
    sdf_box, sdf_cyl_x, sdf_cyl_y, sdf_cyl_z, sdf_bed_chamfered_plate_y, sdf_cone_pin_y,
    sdf_diff, sdf_intersect, sdf_union, sdf_callable_to_smooth_mesh, write_binary_stl,
    swept_undercut_count, check_pairwise_disjoint,
)

BED_SORTED_MM = {bed_sorted}

if __name__ == "__main__":
    print("Ready to define V10 Smooth Two-Fluid CSG solids with BED_SORTED_MM =", BED_SORTED_MM)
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
    print(f"Success! Scaffolded V10 Smooth Two-Fluid Mold project at {tdir} (report: {args.output})")


def main():
    p = argparse.ArgumentParser(description="Two-Fluid Silicone & Concrete Mold Foundry CLI (V10)")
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

    p_scaf = sub.add_parser("scaffold", help="Scaffold a new V10 Smooth Two-Fluid Silicone + Concrete Mold CAD project")
    p_scaf.add_argument("--target-dir", required=True)
    p_scaf.add_argument("--bed-mm", required=True, help="e.g. 250,210,210 for Prusa MK3")
    p_scaf.add_argument("--output", required=True)
    p_scaf.set_defaults(func=cmd_scaffold)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
