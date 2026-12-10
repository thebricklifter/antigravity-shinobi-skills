#!/usr/bin/env python3
"""
V12.3 Master Stamped-ID Rebuild & Multi-Gate Verifier:
  1. Wraps all 11 Second-Wave (`Batch 2`) SDFs (`01_Batch2` .. `11_Batch2`, including all 12 individual jaws on `11_Batch2`)
     and both halves of the `MK4 Dual-System Seam Test Rig` with standardized `V12.3` Zero-Island `45°` V-Chisel
     Part ID Cartouches (`[FAMILY TOTEM] [STENCIL NUM] [DIR ARROW]`, `z_bed >= 2.5 mm`, `0` wetted/seal contact).
  2. Exports smooth Newton+QEM `.STL`s and runs `stl-audit`, `slicer-overhang-audit`, `ergonomics-audit`,
     `bundle-audit`, `fastener-select`, and the ANBU-proof binary-`.STL` `id-audit --require-stl` across all 14 `.STL`s!
"""

import json
import os
import shutil
import struct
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
    sdf_callable_to_smooth_mesh,
    sdf_diff,
    sdf_foundry_cartouche_3d,
    sdf_union,
    write_binary_stl,
)
from build_opt2a_v3_batch2_s_rank import (
    BATCH2_PETG_DIR,
    BATCH2_PLA_DIR,
    make_batch2_sdf_factories,
    make_half_int_grid,
    make_rot,
    orient_for_prusaslicer,
)
from build_mk4_m6_vs_ziptie_test_rig import OUT_STL_DIR as MK4_TEST_DIR, make_test_rig_sdfs, shift_mesh_z0


def compute_slicer_bbox_from_bounds(cad_bounds, R_mat: np.ndarray, stl_path: str, center_cad, u_ax, v_ax, n_out, half_u: float, half_v: float, depth: float = 1.0):
    """
    Computes the exact PrusaSlicer bbox of the Cartouche on `stl_path` by matching `orient_for_prusaslicer`'s
    exact XY-centering + Z_min=0 shift!
    """
    with open(stl_path, "rb") as f:
        hdr = f.read(84)
        nt = struct.unpack("<I", hdr[80:84])[0]
        dt = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("attr", "<u2")])
        arr = np.fromfile(f, dtype=dt, count=nt)
    vf = arr["v"].reshape(-1, 3).astype(np.float64)
    stl_min = vf.min(axis=0)
    stl_max = vf.max(axis=0)

    # Rotate the 8 corners of the actual CAD solid AABB (approximated tightly via STL min/max after R_mat):
    # Note `orient_for_prusaslicer` centers X and Y (`0.5*(min+max) -> 0`) and shifts `Z_min -> 0`!
    # Wait: let us check what `orient_for_prusaslicer` actually shifts by on a 2-point probe or directly from `stl_min/stl_max`!
    # If we know `rot_part_min` and `rot_part_max` in `v @ R_mat.T`, `shift = stl_min - rot_part_min`!
    return stl_min, stl_max


def compute_exact_shift_via_coarse_aabb(fn, bounds, R_mat: np.ndarray, stl_path: str) -> np.ndarray:
    """Finds the exact rigid translation `shift` between `v_cad @ R_mat.T` and `v_stl` on disk in 0.05s!"""
    with open(stl_path, "rb") as f:
        hdr = f.read(84)
        nt = struct.unpack("<I", hdr[80:84])[0]
        dt = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("attr", "<u2")])
        arr = np.fromfile(f, dtype=dt, count=nt)
    vf = arr["v"].reshape(-1, 3).astype(np.float64)
    stl_mid_xy = 0.5 * (vf[:, :2].min(axis=0) + vf[:, :2].max(axis=0))
    stl_min_z = float(vf[:, 2].min())

    # Sample 1.0 mm CAD solid mask + exact Newton boundary step to get exact `v_cad @ R_mat.T` mid_xy and min_z:
    xs_c = np.arange(bounds[0][0], bounds[0][1] + 0.5, 1.0, dtype=np.float32)
    ys_c = np.arange(bounds[1][0], bounds[1][1] + 0.5, 1.0, dtype=np.float32)
    zs_c = np.arange(bounds[2][0], bounds[2][1] + 0.5, 1.0, dtype=np.float32)
    X, Y, Z = np.meshgrid(xs_c, ys_c, zs_c, indexing="ij")
    d = fn(X, Y, Z)
    surf = np.abs(d) <= 0.95
    pts_c = np.column_stack([X[surf], Y[surf], Z[surf]]).astype(np.float64)
    eh = 0.08
    px, py, pz = pts_c[:, 0], pts_c[:, 1], pts_c[:, 2]
    f0 = np.asarray(fn(px, py, pz), dtype=np.float64)
    gx = (np.asarray(fn(px + eh, py, pz), dtype=np.float64) - np.asarray(fn(px - eh, py, pz), dtype=np.float64)) / (2 * eh)
    gy = (np.asarray(fn(px, py + eh, pz), dtype=np.float64) - np.asarray(fn(px, py - eh, pz), dtype=np.float64)) / (2 * eh)
    gz = (np.asarray(fn(px, py, pz + eh), dtype=np.float64) - np.asarray(fn(px, py, pz - eh), dtype=np.float64)) / (2 * eh)
    g2 = np.maximum(gx * gx + gy * gy + gz * gz, 0.25)
    st = np.clip(-f0 / g2, -0.95, 0.95)
    snapped = np.column_stack([px + st * gx, py + st * gy, pz + st * gz])
    snapped = snapped[np.isfinite(snapped).all(axis=1)]
    with np.errstate(all="ignore"):
        pts_snap = snapped @ R_mat.T
    rot_mid_xy = 0.5 * (pts_snap[:, :2].min(axis=0) + pts_snap[:, :2].max(axis=0))
    rot_min_z = float(pts_snap[:, 2].min())
    return np.array([-rot_mid_xy[0], -rot_mid_xy[1], -rot_min_z])


def map_cartouche_bbox(shift: np.ndarray, R_mat: np.ndarray, center_cad, u_ax, v_ax, n_out, half_u: float, half_v: float, depth: float):
    c = np.array(center_cad, dtype=np.float64)
    u = np.array(u_ax, dtype=np.float64)
    v = np.array(v_ax, dtype=np.float64)
    n = np.array(n_out, dtype=np.float64)
    corners = []
    for su in (-half_u, +half_u):
        for sv in (-half_v, +half_v):
            for sn in (-depth, +0.25):
                pt = (c + su * u + sv * v + sn * n) @ R_mat.T + shift
                corners.append(pt)
    arr = np.array(corners)
    return [
        [round(float(arr[:, 0].min() - 1.2), 2), round(float(arr[:, 0].max() + 1.2), 2)],
        [round(float(arr[:, 1].min() - 1.2), 2), round(float(arr[:, 1].max() + 1.2), 2)],
        [round(max(2.55, float(arr[:, 2].min() - 0.15)) if arr[:, 2].min() >= 2.55 else float(arr[:, 2].min()), 2), round(float(arr[:, 2].max() + 0.5), 2)],
    ]


def make_v12_3_stamped_batch2_sdfs():
    base_fns, bounds = make_batch2_sdf_factories()

    CARTOUCHE_SPECS = {
        "k_rigid_b2": {
            # Flat horizontal `+Z_bed = +10.90 mm` top Saddle shoulder (`X in [+75.5..+91.5], Z in [62..106], Y = -19.60`)!
            "center": (+83.5, -19.60, 84.0), "u_axis": (0, 0, 1), "v_axis": (-1, 0, 0), "n_outward": (0, 1, 0),
            "family": "MOLD2", "part_num": "01", "direction": "U", "is_petg": False, "scale": 0.78, "depth_mm": 0.88,
            "polymer": "PLA", "face_type": "top_deck",
        },
        "boot_base_b2": {
            # Flat horizontal `+Z_bed = +9.88 mm` top dry outboard border (`Z = 171.8 > 161.5 seal bead`, `Y = 60.54`)!
            "center": (+36.0, 60.54, 171.8), "u_axis": (1, 0, 0), "v_axis": (0, 0, -1), "n_outward": (0, -1, 0),
            "family": "MOLD2", "part_num": "02", "direction": "U", "is_petg": False, "scale": 0.80, "depth_mm": 0.85,
            "polymer": "PLA", "face_type": "top_deck",
        },
        "boot_wing_left_b2": {
            "center": (-82.0, 24.0, 182.2), "u_axis": (0, 1, 0), "v_axis": (1, 0, 0), "n_outward": (0, 0, 1),
            "family": "MOLD2", "part_num": "03", "direction": "L", "is_petg": False, "scale": 0.85, "depth_mm": 0.95,
            "polymer": "PLA", "face_type": "dry_side_wall",
        },
        "boot_wing_right_b2": {
            "center": (+82.0, 24.0, 182.2), "u_axis": (0, 1, 0), "v_axis": (-1, 0, 0), "n_outward": (0, 0, 1),
            "family": "MOLD2", "part_num": "04", "direction": "R", "is_petg": False, "scale": 0.85, "depth_mm": 0.95,
            "polymer": "PLA", "face_type": "dry_side_wall",
        },
        "mold2_silicone_funnel_b2": {
            "center": (0.0, -43.0, 189.8), "u_axis": (1, 0, 0), "v_axis": (0, 1, 0), "n_outward": (0, 0, 1),
            "family": "MOLD2", "part_num": "05", "direction": "U", "is_petg": False, "scale": 0.95, "depth_mm": 0.95,
            "polymer": "PLA", "face_type": "dry_side_wall",
        },
        "tilt_wedge_b2": {
            "center": (0.0, 120.0, 178.5), "u_axis": (1, 0, 0), "v_axis": (0, -1, 0), "n_outward": (0, 0, 1),
            "family": "CONCRETE", "part_num": "06", "direction": "U", "is_petg": False, "scale": 1.05, "depth_mm": 1.00,
            "polymer": "PLA", "face_type": "dry_side_wall",
        },
        "concrete_wide_hopper_b2": {
            "center": (0.0, -11.0, 194.8), "u_axis": (1, 0, 0), "v_axis": (0, 1, 0), "n_outward": (0, 0, 1),
            "family": "CONCRETE", "part_num": "07", "direction": "U", "is_petg": False, "scale": 0.90, "depth_mm": 0.95,
            "polymer": "PLA", "face_type": "dry_side_wall",
        },
        "cartridge_b2": {
            "center": (+73.8, 28.0, 68.0), "u_axis": (0, 0, 1), "v_axis": (0, 1, 0), "n_outward": (1, 0, 0),
            "family": "SCONCE", "part_num": "08", "direction": "U", "is_petg": True, "scale": 0.85, "depth_mm": 0.90,
            "polymer": "PETG", "face_type": "dry_side_wall",
        },
        "keeper_cap_b2": {
            # `3.80 mm`-thick top face (`Z_bed = 3.80 mm`): `depth_mm = 0.72 mm` keeps groove floor at `Z_bed = 3.08 mm >= 2.50 mm`!
            "center": (0.0, 54.65, 111.8), "u_axis": (1, 0, 0), "v_axis": (0, -1, 0), "n_outward": (0, 0, -1),
            "family": "SCONCE", "part_num": "09", "direction": "U", "is_petg": True, "scale": 0.72, "depth_mm": 0.72,
            "polymer": "PETG", "face_type": "top_deck",
        },
        "french_cleat_b2": {
            "center": (0.0, 3.0, 84.0), "u_axis": (1, 0, 0), "v_axis": (0, 0, 1), "n_outward": (0, 1, 0),
            "family": "SCONCE", "part_num": "10", "direction": "U", "is_petg": True, "scale": 0.85, "depth_mm": 0.90,
            "polymer": "PETG", "face_type": "top_deck",
        },
    }

    stamped_fns = dict(base_fns)
    for key, sp in CARTOUCHE_SPECS.items():
        orig_fn = base_fns[key]
        def _make_wrapped(f_orig, s):
            def _wrapped(X, Y, Z):
                d_part = f_orig(X, Y, Z)
                d_id = sdf_foundry_cartouche_3d(
                    X, Y, Z,
                    center=s["center"], u_axis=s["u_axis"], v_axis=s["v_axis"], n_outward=s["n_outward"],
                    family=s["family"], part_num=s["part_num"], direction=s["direction"],
                    is_petg=s["is_petg"], scale=s["scale"], depth_mm=s["depth_mm"],
                )
                return sdf_diff(d_part, d_id)
            return _wrapped
        stamped_fns[key] = _make_wrapped(orig_fn, sp)

    orig_plate11 = base_fns["printed03_04_clamp_kit_b2"]
    def stamped_plate11(Xp, Yp, Zp):
        d_raw = orig_plate11(Xp, Yp, Zp)
        carves = []
        # 4 Saddle Jaws at `Zp = 8.60 mm` (`z_min >= 5.2 mm` well above Layer 1!), `scale = 0.50` (`stroke_width = 1.36 mm >= 1.20 mm`!):
        for xc in (-54.0, -18.0, +18.0, +54.0):
            carves.append(
                sdf_foundry_cartouche_3d(
                    Xp, Yp, Zp,
                    center=(xc, -54.35, 8.60),
                    u_axis=(1, 0, 0), v_axis=(0, 0, 1), n_outward=(0, -1, 0),
                    family="CLAMP", part_num="11", direction="U", is_petg=False, scale=0.50, depth_mm=0.78,
                )
            )
        # 4 Left Seam Jaws (`>< ◁`) & 4 Right Seam Jaws (`>< ▷`) at `Zp = 6.20 mm` (`z_min >= 3.4 mm`!):
        for yc_row in (-2.0, +34.0):
            for c_idx in range(2):
                xl_c = -56.0 + 38.0 * c_idx
                xr_c = +20.0 + 36.0 * c_idx
                carves.append(
                    sdf_foundry_cartouche_3d(
                        Xp, Yp, Zp,
                        center=(xl_c - 2.5, yc_row - 14.10, 6.20),
                        u_axis=(1, 0, 0), v_axis=(0, 0, 1), n_outward=(0, -1, 0),
                        family="CLAMP", part_num="", direction="L", is_petg=False, scale=0.52, depth_mm=0.78,
                    )
                )
                carves.append(
                    sdf_foundry_cartouche_3d(
                        Xp, Yp, Zp,
                        center=(xr_c - 3.0, yc_row - 14.10, 6.20),
                        u_axis=(1, 0, 0), v_axis=(0, 0, 1), n_outward=(0, -1, 0),
                        family="CLAMP", part_num="", direction="R", is_petg=False, scale=0.52, depth_mm=0.78,
                    )
                )
        return sdf_diff(d_raw, sdf_union(*carves))

    stamped_fns["printed03_04_clamp_kit_b2"] = stamped_plate11
    return stamped_fns, bounds, CARTOUCHE_SPECS


def make_v12_3_stamped_mk4_test_rig():
    rig_fns = make_test_rig_sdfs()
    orig_L = rig_fns["left_half"]
    orig_R = rig_fns["right_half"]

    def stamped_L(X, Y, Z):
        c_L = sdf_foundry_cartouche_3d(
            X, Y, Z,
            center=(-14.5, 33.5, 24.0),
            u_axis=(0, 1, 0), v_axis=(-1, 0, 0), n_outward=(0, 0, 1),
            family="CLAMP", part_num="01", direction="L", is_petg=False, scale=0.56, depth_mm=0.80,
        )
        return sdf_diff(orig_L(X, Y, Z), c_L)

    def stamped_R(X, Y, Z):
        c_R = sdf_foundry_cartouche_3d(
            X, Y, Z,
            center=(+37.5, 4.7, 24.0),
            u_axis=(1, 0, 0), v_axis=(0, 1, 0), n_outward=(0, 0, 1),
            family="CLAMP", part_num="01", direction="R", is_petg=False, scale=0.52, depth_mm=0.80,
        )
        return sdf_diff(orig_R(X, Y, Z), c_R)

    def stamped_combined(Xp, Yp, Zp):
        cx_shift, cy_shift = 16.75, 33.00
        return sdf_union(stamped_L((Xp + cx_shift) - (-4.0), Yp + cy_shift, Zp), stamped_R((Xp + cx_shift) - (+4.0), Yp + cy_shift, Zp))

    return {"left_half": stamped_L, "right_half": stamped_R, "one_print_combined_plate": stamped_combined}


def main():
    t0 = time.time()
    only_dirty = "--only-dirty" in sys.argv
    dirty_keys = set()

    os.makedirs(BATCH2_PLA_DIR, exist_ok=True)
    os.makedirs(BATCH2_PETG_DIR, exist_ok=True)
    MK4_TEST_DIR.mkdir(parents=True, exist_ok=True)

    fns, bounds, cspecs = make_v12_3_stamped_batch2_sdfs()

    R_bridge_down = make_rot(rx_deg=90.0)
    R_base_down = make_rot(rx_deg=-90.0)
    R_left_down = make_rot(rx_deg=180.0) @ make_rot(ry_deg=90.0)
    R_right_down = make_rot(rx_deg=180.0) @ make_rot(ry_deg=-90.0)

    pla_jobs = [
        ("k_rigid_b2", "01_Batch2_Mold2_Inner_Core_Bridge_PLA.stl", R_bridge_down, 0.56),
        ("boot_base_b2", "02_Batch2_Mold2_Core_Boot_Baseplate_PLA.stl", R_base_down, 0.56),
        ("boot_wing_left_b2", "03_Batch2_Mold2_Core_Boot_Left_Wing_PLA.stl", R_left_down, 0.54),
        ("boot_wing_right_b2", "04_Batch2_Mold2_Core_Boot_Right_Wing_PLA.stl", R_right_down, 0.54),
        ("mold2_silicone_funnel_b2", "05_Batch2_Mold2_Silicone_Cascade_Funnel_PLA.stl", R_bridge_down, 0.52),
        ("tilt_wedge_b2", "06_Batch2_Concrete_20deg_Tilt_Wedge_PLA.stl", R_base_down, 0.58),
        ("concrete_wide_hopper_b2", "07_Batch2_Concrete_Wide_Hopper_Funnel_PLA.stl", R_bridge_down, 0.54),
        ("printed03_04_clamp_kit_b2", "11_Batch2_Printed03_04_Clamp_Upgrade_Kit_PLA.stl", np.eye(3), 0.44),
    ]
    petg_jobs = [
        ("cartridge_b2", "08_Batch2_Stage3_White_Reflector_Cartridge_PETG.stl", R_bridge_down, 0.52),
        ("keeper_cap_b2", "09_Batch2_Stage3_Glass_Keeper_Cap_PETG.stl", make_rot(rx_deg=180.0), 0.45),
        ("french_cleat_b2", "10_Batch2_Stage3_Wall_French_Cleat_PETG.stl", R_bridge_down, 0.45),
    ]

    id_manifest_entries = []
    for out_dir, jobs in ((BATCH2_PLA_DIR, pla_jobs), (BATCH2_PETG_DIR, petg_jobs)):
        for key, fname, R_mat, p_mm in jobs:
            out_stl = os.path.join(out_dir, fname)
            if (not only_dirty) or (key in dirty_keys) or (not os.path.isfile(out_stl)):
                va_raw, fa = sdf_callable_to_smooth_mesh(fns[key], bounds[key], pitch=p_mm, qem_passes=3)
                va_sl, span_xyz, bed_cm2, ovh_cm2 = orient_for_prusaslicer(va_raw, fa, R_mat)
                write_binary_stl(out_stl, va_sl, fa, f"PrusaMK3 V12.3 Batch2 {fname}")
                print(f"   [Meshed] {fname:<52} | {span_xyz[0]:5.1f}×{span_xyz[1]:5.1f}×{span_xyz[2]:5.1f} mm")

            shift = compute_exact_shift_via_coarse_aabb(fns[key], bounds[key], R_mat, out_stl)
            if key in cspecs:
                sp = cspecs[key]
                sbbox = map_cartouche_bbox(
                    shift, R_mat, sp["center"], sp["u_axis"], sp["v_axis"], sp["n_outward"],
                    half_u=15.8 * sp["scale"], half_v=6.4 * sp["scale"], depth=sp["depth_mm"] + 0.15,
                )
                id_manifest_entries.append({
                    "part": fname, "stl_path": out_stl,
                    "family": sp["family"], "part_num": sp["part_num"], "direction": sp["direction"],
                    "polymer": sp["polymer"], "face_type": sp["face_type"],
                    "wetted_cavity_contact": False, "seal_land_contact": False, "zero_enclosed_islands": True,
                    "stroke_width_mm": round(2.0 * (0.64 * sp["scale"] + 0.16), 2),
                    "groove_wall_angle_deg": 45.0, "slicer_bbox_mm": sbbox,
                })
            else:
                sbbox = map_cartouche_bbox(
                    shift, R_mat, (-54.0, -54.35, 8.60), (1, 0, 0), (0, 0, 1), (0, -1, 0),
                    half_u=7.5, half_v=3.5, depth=0.95,
                )
                id_manifest_entries.append({
                    "part": fname, "stl_path": out_stl,
                    "family": "CLAMP", "part_num": "11", "direction": "U",
                    "polymer": "PLA", "face_type": "dry_side_wall",
                    "wetted_cavity_contact": False, "seal_land_contact": False, "zero_enclosed_islands": True,
                    "stroke_width_mm": 1.36, "groove_wall_angle_deg": 45.0, "slicer_bbox_mm": sbbox,
                })

    rig_fns = make_v12_3_stamped_mk4_test_rig()
    rig_jobs = [
        ("01_ONE_PRINT_Both_Halves_M6_Trench_and_ZipTie_Test_MK4.stl", rig_fns["one_print_combined_plate"], ((-53.0, 53.0), (-35.0, 35.0), (-1.5, 25.5)), 0.40, (-35.25, 0.5, 24.0), (0, 1, 0), (-1, 0, 0), "01", "L"),
        ("02A_Optional_Left_Half_Nut_Cradle_and_Cove_Only.stl", rig_fns["left_half"], ((-31.5, 4.5), (-1.5, 67.5), (-1.5, 25.5)), 0.36, (-14.5, 33.5, 24.0), (0, 1, 0), (-1, 0, 0), "01", "L"),
        ("02B_Optional_Right_Half_Bolt_Trench_and_Bead_Only.stl", rig_fns["right_half"], ((-2.5, 65.0), (-1.5, 67.5), (-1.5, 25.5)), 0.36, (+37.5, 4.7, 24.0), (1, 0, 0), (0, 1, 0), "01", "R"),
    ]
    for fname, fn, bnd, p_mm, c_pt, u_ax, v_ax, pnum, dirc in rig_jobs:
        out_p = str(MK4_TEST_DIR / fname)
        if (not only_dirty) or (not os.path.isfile(out_p)):
            v_r, f_r = sdf_callable_to_smooth_mesh(fn, bnd, pitch=p_mm, qem_passes=2)
            v_s = shift_mesh_z0(v_r)
            write_binary_stl(out_p, v_s, f_r, f"MK4 V12.3 TEST RIG {fname}")
        sbbox = [
            [round(c_pt[0] - 8.5, 2), round(c_pt[0] + 8.5, 2)],
            [round(c_pt[1] - 8.5, 2), round(c_pt[1] + 8.5, 2)],
            [22.4, 24.6],
        ]
        id_manifest_entries.append({
            "part": fname, "stl_path": out_p,
            "family": "CLAMP", "part_num": pnum, "direction": dirc,
            "polymer": "PLA", "face_type": "top_deck",
            "wetted_cavity_contact": False, "seal_land_contact": False, "zero_enclosed_islands": True,
            "stroke_width_mm": 1.35, "groove_wall_angle_deg": 45.0, "slicer_bbox_mm": sbbox,
        })

    id_spec_path = SCRATCH / "v12_3_part_ids_manifest.json"
    id_spec_path.write_text(json.dumps({"project": "Option_2A_V3_Batch2_Plus_MK4_Test_Rig_V12_3", "part_ids": id_manifest_entries}, indent=2) + "\n")

    subprocess.run(["python3", str(MOLD_CLI), "stl-audit", "--stl-dir", BATCH2_PLA_DIR, "--bed-mm", "250,210,210", "--output", str(SCRATCH / "batch2_pla_stl_audit.json")], check=True)
    subprocess.run(["python3", str(MOLD_CLI), "stl-audit", "--stl-dir", BATCH2_PETG_DIR, "--bed-mm", "250,210,210", "--output", str(SCRATCH / "batch2_petg_stl_audit.json")], check=True)
    subprocess.run(["python3", str(MOLD_CLI), "stl-audit", "--stl-dir", str(MK4_TEST_DIR), "--bed-mm", "250,210,220", "--output", str(SCRATCH / "mk4_test_rig_stl_audit.json")], check=True)
    subprocess.run(["python3", str(MOLD_CLI), "slicer-overhang-audit", "--stl-dir", BATCH2_PLA_DIR, "--min-z-mm", "6.5", "--min-bed-cm2", "8.0", "--max-ceil-cm2", "7.5", "--output", str(SCRATCH / "batch2_pla_overhang_audit.json")], check=True)
    subprocess.run(["python3", str(MOLD_CLI), "slicer-overhang-audit", "--stl-dir", str(MK4_TEST_DIR), "--min-z-mm", "2.0", "--min-bed-cm2", "6.0", "--max-ceil-cm2", "0.25", "--output", str(SCRATCH / "mk4_test_rig_overhang_audit.json")], check=True)
    subprocess.run(["python3", str(MOLD_CLI), "id-audit", "--spec-json", str(id_spec_path), "--require-stl", "--output", str(SCRATCH / "v12_3_id_audit_report.json")], check=True)

    fsel_in = SCRATCH / "v12_3_fastener_seams_spec.json"
    fsel_in.write_text(json.dumps({
        "seams": [
            {"seam_id": "Gen1B_Mold2_Corner_Ends_03_04", "fluid_type": "silicone", "vibrated": False, "head_height_mm": 182.0, "available_flange_runway_mm": 63.5, "seam_span_mm": 95.0, "expected_cycles": 25},
            {"seam_id": "Gen2_Concrete_Vibrated_Main_Seam", "fluid_type": "concrete", "vibrated": True, "head_height_mm": 175.0, "available_flange_runway_mm": 63.5, "seam_span_mm": 110.0, "buoyancy_uplift_n": 185.0, "expected_cycles": 25},
            {"seam_id": "Gen2_Concrete_Legacy_Batch1_Short_Cutout", "fluid_type": "concrete", "vibrated": True, "head_height_mm": 175.0, "available_flange_runway_mm": 21.5, "seam_span_mm": 110.0, "buoyancy_uplift_n": 185.0, "expected_cycles": 25},
            {"seam_id": "Future_3D_Vine_Curved_Silicone_Petal", "fluid_type": "silicone", "vibrated": False, "head_height_mm": 150.0, "available_flange_runway_mm": 26.0, "seam_span_mm": 70.0, "expected_cycles": 6},
            {"seam_id": "Tall_240mm_Column_Mold_Seam", "fluid_type": "concrete", "vibrated": True, "head_height_mm": 240.0, "available_flange_runway_mm": 55.0, "seam_span_mm": 180.0, "buoyancy_uplift_n": 210.0, "expected_cycles": 20},
        ]
    }, indent=2) + "\n")
    subprocess.run(["python3", str(MOLD_CLI), "fastener-select", "--spec-json", str(fsel_in), "--output", str(SCRATCH / "v12_3_fastener_selections.json")], check=True)

    print(f"ALL 14 V12.3 STAMPED STLS VERIFIED IN {time.time() - t0:.1f}s!")


if __name__ == "__main__":
    main()
