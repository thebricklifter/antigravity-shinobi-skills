#!/usr/bin/env python3
"""
Vectorized Analytical-SDF Stereotomy Primitives, Gothic Arch & Molding Builders,
and Watertight STL / Multi-Object OBJ+MTL Exporters.

Imports core 256-case manifold meshing & primitives directly from:
  .agents/skills/two-fluid-mold-foundry/resources/cad_engine.py
"""

import os
import sys
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Tuple
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLE_ROOT = os.path.dirname(HERE)
REPO_ROOT = os.path.abspath(os.path.join(EXAMPLE_ROOT, "..", ".."))
for _cand in (
    os.path.join(REPO_ROOT, ".agents", "skills", "two-fluid-mold-foundry", "resources"),
    os.path.expanduser("~/.gemini/config/skills/two-fluid-mold-foundry/resources"),
):
    if os.path.isdir(_cand) and _cand not in sys.path:
        sys.path.insert(0, _cand)
        break

def _find_skill_cli(skill_name: str, script_name: str) -> str:
    for _p in (
        os.path.join(REPO_ROOT, ".agents", "skills", skill_name, "scripts", script_name),
        os.path.expanduser(f"~/.gemini/config/skills/{skill_name}/scripts/{script_name}"),
    ):
        if os.path.isfile(_p):
            return _p
    return script_name


from cad_engine import (  # noqa: E402
    sdf_callable_to_smooth_mesh,
    write_binary_stl,
    sdf_box,
    sdf_cyl_x,
    sdf_cyl_y,
    sdf_cyl_z,
    sdf_arch_x,
    sdf_arch_y,
    sdf_union,
    sdf_intersect,
    sdf_diff,
)

# Canonical Complementary Zero-Gap Twin-Cut clearance (0.35 mm per side = 0.70 mm mortar/fit gap)
CLEARANCE = 0.35


# ================= MATERIAL PALETTE =================
MATERIALS: Dict[str, dict] = {
    "limestone_dressed": {
        "hex": "#e4d6be",
        "rgb": (0.894, 0.839, 0.745),
        "ka": (0.22, 0.21, 0.19),
        "ks": (0.12, 0.11, 0.10),
        "ns": 18.0,
        "roughness": 0.78,
        "metallic": 0.0,
        "kind": "stone",
        "hatch_deg": 45.0,
    },
    "limestone_ashlar_alt": {
        "hex": "#d6c3a3",
        "rgb": (0.839, 0.765, 0.639),
        "ka": (0.21, 0.19, 0.16),
        "ks": (0.12, 0.11, 0.10),
        "ns": 18.0,
        "roughness": 0.80,
        "metallic": 0.0,
        "kind": "stone",
        "hatch_deg": -45.0,
    },
    "limestone_warm_dark": {
        "hex": "#c8b391",
        "rgb": (0.784, 0.702, 0.569),
        "ka": (0.19, 0.17, 0.14),
        "ks": (0.11, 0.10, 0.09),
        "ns": 16.0,
        "roughness": 0.82,
        "metallic": 0.0,
        "kind": "stone",
        "hatch_deg": 30.0,
    },
    "limestone_rubble": {
        "hex": "#bdb09a",
        "rgb": (0.741, 0.690, 0.604),
        "ka": (0.18, 0.17, 0.15),
        "ks": (0.08, 0.08, 0.07),
        "ns": 10.0,
        "roughness": 0.90,
        "metallic": 0.0,
        "kind": "rubble",
        "hatch_deg": -30.0,
    },
    "slate_joggle": {
        "hex": "#4b5762",
        "rgb": (0.294, 0.341, 0.384),
        "ka": (0.09, 0.10, 0.12),
        "ks": (0.22, 0.24, 0.26),
        "ns": 36.0,
        "roughness": 0.52,
        "metallic": 0.05,
        "kind": "slate",
        "hatch_deg": 60.0,
    },
    "forged_iron": {
        "hex": "#356888",
        "rgb": (0.208, 0.408, 0.533),
        "ka": (0.08, 0.13, 0.17),
        "ks": (0.52, 0.62, 0.70),
        "ns": 68.0,
        "roughness": 0.34,
        "metallic": 0.82,
        "kind": "iron",
        "hatch_deg": -60.0,
    },
    "molten_lead": {
        "hex": "#7d8c99",
        "rgb": (0.490, 0.549, 0.600),
        "ka": (0.14, 0.16, 0.18),
        "ks": (0.42, 0.45, 0.48),
        "ns": 48.0,
        "roughness": 0.42,
        "metallic": 0.68,
        "kind": "lead",
        "hatch_deg": 18.0,
    },
    "cast_bronze": {
        "hex": "#c8963e",
        "rgb": (0.784, 0.588, 0.243),
        "ka": (0.20, 0.15, 0.06),
        "ks": (0.68, 0.55, 0.30),
        "ns": 82.0,
        "roughness": 0.26,
        "metallic": 0.88,
        "kind": "bronze",
        "hatch_deg": -18.0,
    },
}


@dataclass
class PartSpec:
    part_id: str
    name: str
    material: str
    sdf_fn: Callable
    bounds: Tuple[Tuple[float, float], Tuple[float, float], Tuple[float, float]]
    explode_vec: Tuple[float, float, float]
    pitch: float = 0.65
    qem_passes: int = 2


@dataclass
class AssemblySpec:
    assembly_id: str
    number: int
    title: str
    short_title: str
    category: str
    historical_note: str
    parts: List[PartSpec] = field(default_factory=list)
    camera_azim_deg: float = -42.0
    camera_elev_deg: float = 27.0


# ================= SMOOTH & CHAMFERED BOOLEANS =================
def smin(a, b, k: float = 2.0):
    if k <= 1e-6:
        return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1.0 - h) + a * h - k * h * (1.0 - h)


def smax(a, b, k: float = 2.0):
    return -smin(-a, -b, k)


def chamfer_intersect(a, b, ch: float = 1.0):
    return np.maximum(np.maximum(a, b), (a + b + ch) * 0.70710678)


def chamfer_union(a, b, ch: float = 1.0):
    return np.minimum(np.minimum(a, b), (a + b - ch) * 0.70710678)


def chamfer_diff(a, b, ch: float = 1.0):
    return chamfer_intersect(a, -b, ch)


def twin_cut_pos(base_sdf, joint_sdf, c: float = CLEARANCE):
    """Part on J <= 0 side: max(base, J + c)."""
    return np.maximum(base_sdf, joint_sdf + c)


def twin_cut_neg(base_sdf, joint_sdf, c: float = CLEARANCE):
    """Part on J >= 0 side: max(base, -J + c)."""
    return np.maximum(base_sdf, -joint_sdf + c)


# ================= ANALYTICAL GEOMETRIC PRIMITIVES =================
def sdf_plane(X, Y, Z, nx: float, ny: float, nz: float, d: float):
    """Signed distance n . p - d with normalized normal."""
    inv = 1.0 / max(float(np.sqrt(nx * nx + ny * ny + nz * nz)), 1e-12)
    return (nx * X + ny * Y + nz * Z) * inv - d * inv


def sdf_capsule(X, Y, Z, ax, ay, az, bx, by, bz, r_a, r_b=None):
    """Exact Lipschitz-safe tapered capsule between A and B."""
    if r_b is None:
        r_b = r_a
    vx, vy, vz = float(bx - ax), float(by - ay), float(bz - az)
    px, py, pz = X - float(ax), Y - float(ay), Z - float(az)
    v2 = max(vx * vx + vy * vy + vz * vz, 1e-9)
    t = np.clip((px * vx + py * vy + pz * vz) / v2, 0.0, 1.0)
    dx = px - t * vx
    dy = py - t * vy
    dz = pz - t * vz
    r = float(r_a) + t * float(r_b - r_a)
    return np.sqrt(dx * dx + dy * dy + dz * dz) - r


def sdf_ellipsoid(X, Y, Z, cx, cy, cz, rx, ry, rz):
    """Conservative Euclidean lower-bound ellipsoid SDF."""
    dx = (X - cx) / rx
    dy = (Y - cy) / ry
    dz = (Z - cz) / rz
    k0 = np.sqrt(dx * dx + dy * dy + dz * dz)
    k1 = np.sqrt((dx / rx) ** 2 + (dy / ry) ** 2 + (dz / rz) ** 2)
    return np.where(k0 < 1e-6, -min(rx, ry, rz), k0 * (k0 - 1.0) / np.maximum(k1, 1e-6))


def sdf_torus_z(X, Y, Z, cx, cy, cz, R_major, r_minor):
    q = np.hypot(X - cx, Y - cy) - R_major
    return np.hypot(q, Z - cz) - r_minor


def sdf_torus_y(X, Y, Z, cx, cy, cz, R_major, r_minor):
    q = np.hypot(X - cx, Z - cz) - R_major
    return np.hypot(q, Y - cy) - r_minor


def sdf_torus_x(X, Y, Z, cx, cy, cz, R_major, r_minor):
    q = np.hypot(Y - cy, Z - cz) - R_major
    return np.hypot(q, X - cx) - r_minor


def sdf_octagonal_prism_z(X, Y, Z, cx, cy, flat_half_w, z0, z1, r=0.8):
    """Regular octagonal prism along Z with half-width across flats `flat_half_w`."""
    ax = np.abs(X - cx)
    ay = np.abs(Y - cy)
    hw = flat_half_w - r
    d_sq = np.maximum(ax, ay) - hw
    d_diag = (ax + ay) * 0.70710678 - hw
    d_2d = np.maximum(d_sq, d_diag)
    dz = np.abs(Z - 0.5 * (z0 + z1)) - (0.5 * (z1 - z0) - r)
    outside = np.hypot(np.maximum(d_2d, 0.0), np.maximum(dz, 0.0))
    inside = np.minimum(np.maximum(d_2d, dz), 0.0)
    return outside + inside - r


def sdf_diamond_prism_z(X, Y, Z, cx, cy, half_flat, z0, z1, r=0.5):
    """Square prism rotated 45 deg in XY (medieval diamond dowel orientation)."""
    u = (X - cx + Y - cy) * 0.70710678
    v = (X - cx - (Y - cy)) * 0.70710678
    du = np.abs(u) - (half_flat - r)
    dv = np.abs(v) - (half_flat - r)
    dz = np.abs(Z - 0.5 * (z0 + z1)) - (0.5 * (z1 - z0) - r)
    outside = np.sqrt(np.maximum(du, 0.0) ** 2 + np.maximum(dv, 0.0) ** 2 + np.maximum(dz, 0.0) ** 2)
    inside = np.minimum(np.maximum(du, np.maximum(dv, dz)), 0.0)
    return outside + inside - r


def sdf_double_dovetail_z(X, Y, Z, half_len_x, waist_hy, end_hy, z0, z1, r=0.6):
    """
    Butterfly / Double-Dovetail ('Crampon') solid centered at X=0, Y=0, Z in [z0, z1].
    Flared width in Y from `waist_hy` at X=0 to `end_hy` at |X| = half_len_x.
    """
    ax = np.abs(X)
    ay = np.abs(Y)
    slope = (end_hy - waist_hy) / max(float(half_len_x), 1e-6)
    n_norm = float(np.hypot(slope, 1.0))
    # Flared side plane: ay - (waist_hy + slope * ax) <= 0
    d_side = (ay - waist_hy - slope * ax) / n_norm - (-r)
    d_end = ax - (half_len_x - r)
    d_2d = np.maximum(d_side, d_end)
    dz = np.abs(Z - 0.5 * (z0 + z1)) - (0.5 * (z1 - z0) - r)
    outside = np.hypot(np.maximum(d_2d, 0.0), np.maximum(dz, 0.0))
    inside = np.minimum(np.maximum(d_2d, dz), 0.0)
    return outside + inside - r


def sdf_gable_coping_x(X, Y, Z, x0, x1, half_w_y, z_bot, z_eave, z_ridge, r=0.6):
    """Gable-roofed coping prism along X, symmetric in Y."""
    ay = np.abs(Y)
    slope = (z_ridge - z_eave) / max(float(half_w_y), 1e-6)
    inv_n = 1.0 / float(np.hypot(slope, 1.0))
    # Roof plane: Z + slope * |Y| - z_ridge <= 0
    d_roof = (Z + slope * ay - z_ridge) * inv_n + r
    d_side = ay - (half_w_y - r)
    d_bot = (z_bot + r) - Z
    d_x = np.abs(X - 0.5 * (x0 + x1)) - (0.5 * (x1 - x0) - r)
    d_core = np.maximum(np.maximum(d_roof, d_side), np.maximum(d_bot, d_x))
    outside = np.sqrt(
        np.maximum(d_roof, 0.0) ** 2
        + np.maximum(d_side, 0.0) ** 2
        + np.maximum(d_bot, 0.0) ** 2
        + np.maximum(d_x, 0.0) ** 2
    )
    return outside + np.minimum(d_core, 0.0) - r


# ================= TWO-CENTERED GOTHIC POINTED ARCHES =================
def pointed_arch_2d(u, v, half_span: float, v_sill: float, v_spring: float, rise: float):
    """
    Exact C^1 two-centered Gothic pointed arch in 2D (u = horizontal from center, v = vertical).
    For rise > half_span, arc centers lie at u = +/- e with R = half_span + e.
    """
    W = float(half_span)
    H = max(float(rise), W + 0.5)
    e = (H * H - W * W) / (2.0 * W)
    R = W + e
    d_left = np.hypot(u - e, v - v_spring) - R
    d_right = np.hypot(u + e, v - v_spring) - R
    d_head = np.maximum(d_left, d_right)
    d_jamb = np.abs(u) - W
    d_horiz = np.where(v > v_spring, d_head, d_jamb)
    d_bot = v_sill - v
    outside = np.hypot(np.maximum(d_horiz, 0.0), np.maximum(d_bot, 0.0))
    inside = np.minimum(np.maximum(d_horiz, d_bot), 0.0)
    return outside + inside


def sdf_pointed_arch_xz(X, Y, Z, cx, half_span, z_sill, z_spring, rise, y0, y1):
    """Pointed Gothic arch opening in XZ plane extruded along Y in [y0, y1]."""
    d_2d = pointed_arch_2d(X - cx, Z, half_span, z_sill, z_spring, rise)
    d_y = np.abs(Y - 0.5 * (y0 + y1)) - 0.5 * (y1 - y0)
    return np.hypot(np.maximum(d_2d, 0.0), np.maximum(d_y, 0.0)) + np.minimum(np.maximum(d_2d, d_y), 0.0)


def sdf_pointed_arch_yz(X, Y, Z, cy, half_span, z_sill, z_spring, rise, x0, x1):
    """Pointed Gothic arch opening in YZ plane extruded along X in [x0, x1]."""
    d_2d = pointed_arch_2d(Y - cy, Z, half_span, z_sill, z_spring, rise)
    d_x = np.abs(X - 0.5 * (x0 + x1)) - 0.5 * (x1 - x0)
    return np.hypot(np.maximum(d_2d, 0.0), np.maximum(d_x, 0.0)) + np.minimum(np.maximum(d_2d, d_x), 0.0)


def sdf_york_rose_relief_z(X, Y, Z, cx, cy, z_face, R_outer=16.0, depth=4.2, sign_z=-1.0):
    """
    Carved 5-petal Tudor/York double-corolla Rose medallion on a horizontal face (Z = z_face).
    `sign_z = -1.0` projects downward (-Z soffit of vault boss); `+1.0` projects upward (+Z).
    """
    dx = X - cx
    dy = Y - cy
    r = np.hypot(dx, dy)
    theta = np.arctan2(dy, dx)
    # Outer 5 petals + inner 5 rotated petals + central stamen boss
    outer_r = R_outer * (0.76 + 0.24 * np.cos(5.0 * theta))
    inner_r = (0.56 * R_outer) * (0.78 + 0.22 * np.cos(5.0 * theta + np.pi / 5.0))
    d_outer = r - outer_r
    d_inner = r - inner_r
    d_center = r - 0.23 * R_outer

    # Smooth pillowed petal height profile (already vanishes smoothly at petal boundary)
    h_outer = depth * 0.62 * np.clip(1.0 - (r / np.maximum(outer_r, 1.0)) ** 2, 0.0, 1.0)
    h_inner = depth * 0.86 * np.clip(1.0 - (r / np.maximum(inner_r, 1.0)) ** 2, 0.0, 1.0)
    h_cent = depth * 1.05 * np.clip(1.0 - (r / (0.25 * R_outer)) ** 2, 0.0, 1.0)
    h_tot = np.maximum(h_outer, np.maximum(h_inner, h_cent))

    if sign_z < 0.0:
        z_lo = z_face - h_tot
        z_hi = z_face + 2.5
    else:
        z_lo = z_face - 2.5
        z_hi = z_face + h_tot
    dz = np.maximum(z_lo - Z, Z - z_hi)
    dr = r - outer_r
    return np.maximum(dr, dz)


# ================= MULTI-OBJECT OBJ + MTL EXPORTER =================
def compute_vertex_normals(vertices: np.ndarray, faces: np.ndarray) -> np.ndarray:
    v0 = vertices[faces[:, 0]]
    v1 = vertices[faces[:, 1]]
    v2 = vertices[faces[:, 2]]
    fn = np.cross(v1 - v0, v2 - v0)
    vn = np.zeros_like(vertices, dtype=np.float64)
    np.add.at(vn, faces[:, 0], fn)
    np.add.at(vn, faces[:, 1], fn)
    np.add.at(vn, faces[:, 2], fn)
    nlen = np.linalg.norm(vn, axis=1, keepdims=True)
    vn /= np.maximum(nlen, 1e-12)
    return vn.astype(np.float32)


def write_assembly_obj_mtl(
    obj_path: str,
    assembly: AssemblySpec,
    part_meshes: List[Tuple[PartSpec, np.ndarray, np.ndarray]],
    explode_t: float = 0.0,
):
    """
    Exports a multi-object Wavefront .obj + companion .mtl with smooth analytical/area-weighted
    vertex normals and historic York Minster material definitions.
    """
    os.makedirs(os.path.dirname(os.path.abspath(obj_path)), exist_ok=True)
    base_no_ext = os.path.splitext(obj_path)[0]
    mtl_path = base_no_ext + ".mtl"
    mtl_filename = os.path.basename(mtl_path)

    used_mats = sorted({ps.material for ps, _, _ in part_meshes})
    with open(mtl_path, "w", encoding="utf-8") as mf:
        mf.write(f"# Medieval Stone Joinery & York Minster Stereotomy MTL — {assembly.assembly_id}\n")
        for mname in used_mats:
            m = MATERIALS[mname]
            r, g, b = m["rgb"]
            kar, kag, kab = m["ka"]
            ksr, ksg, ksb = m["ks"]
            mf.write(f"\nnewmtl {mname}\n")
            mf.write(f"Ka {kar:.4f} {kag:.4f} {kab:.4f}\n")
            mf.write(f"Kd {r:.4f} {g:.4f} {b:.4f}\n")
            mf.write(f"Ks {ksr:.4f} {ksg:.4f} {ksb:.4f}\n")
            mf.write(f"Ns {m['ns']:.1f}\n")
            mf.write("d 1.0\nillum 2\n")

    state_tag = "exploded" if explode_t > 0.0 else "assembled"
    v_offset = 1
    with open(obj_path, "w", encoding="utf-8") as of:
        of.write(f"# York Minster & Medieval Stone Joinery — {assembly.assembly_id} ({state_tag}, t={explode_t:.2f})\n")
        of.write(f"mtllib {mtl_filename}\n")
        for ps, verts, faces in part_meshes:
            shift = np.array(ps.explode_vec, dtype=np.float32) * float(explode_t)
            vt = verts + shift[None, :]
            vn = compute_vertex_normals(vt, faces)
            of.write(f"\no {ps.part_id}\n")
            of.write(f"g {ps.part_id}\n")
            of.write(f"usemtl {ps.material}\n")

            v_lines = [f"v {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}\n" for p in vt]
            of.writelines(v_lines)
            vn_lines = [f"vn {n[0]:.4f} {n[1]:.4f} {n[2]:.4f}\n" for n in vn]
            of.writelines(vn_lines)

            f1 = faces + v_offset
            f_lines = [
                f"f {tri[0]}//{tri[0]} {tri[1]}//{tri[1]} {tri[2]}//{tri[2]}\n"
                for tri in f1
            ]
            of.writelines(f_lines)
            v_offset += vt.shape[0]
