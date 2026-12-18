#!/usr/bin/env python3
"""
V9 Fine-Filigree Multi-Order Gothic Stereotomy Primitive Library
================================================================
Provides vectorized 2D curve-distance evaluators in the `(X, Z)` window plane paired with
authentic 3- and 4-order carved Tadcaster limestone cross-section profiles `(u, |Y|)`:

  - Order 1 (Primary Molded Arch / Hood-Mold):  half_w = 11.5 mm, half_d = 27.0 mm, nose fillet = 5.4 mm
  - Order 2 (Sub-Arch / King Mullion / Heart):  half_w =  7.6 mm, half_d = 23.0 mm, nose fillet = 4.2 mm
  - Order 3 (Slender Bar Mullion / Wheel Rim):  half_w =  5.8 mm, half_d = 19.5 mm, nose fillet = 3.4 mm
  - Order 4 (Recessed Gothic Cusps / Foils):    half_w =  3.6 mm, half_d = 13.5 mm, nose fillet = 1.8 mm

Why this eliminates chunkiness while keeping full structural strength:
  Real Gothic tracery achieves wind-bending stiffness from its *depth* (`2 * half_d = 39..54 mm`
  perpendicular to the glass, since `I_xx ~ w * d^3`), while deep concave *cavetto* hollow chamfers
  taper both `+Y` and `-Y` faces down to a razor-crisp `3.4..5.4 mm` frontal fillet nose, leaving
  `80%–85%` of every window bay open to luminous stained glass.
"""
import math
from typing import Sequence, Tuple
import numpy as np


ORDER_PARAMS = {
    # order: (half_w_web, half_d_y, half_fillet_nose, bead_amp)
    1: (11.5, 27.0, 2.7, 1.35),
    2: (7.6,  23.0, 2.1, 0.95),
    3: (5.8,  19.5, 1.7, 0.70),
    4: (3.6,  13.5, 0.9, 0.00),
}


def gothic_order_section_sdf(u_dist_2d: np.ndarray, Y: np.ndarray, order: int = 3, glaze_groove: bool = True) -> np.ndarray:
    """
    Converts an exact 2D centerline distance `u_dist_2d >= 0` in the `(X, Z)` window plane
    into a 3D multi-order Gothic cavetto-chamfer + roll-bead + flat-fillet stone molding SDF!
    """
    hw, hd, hf, bead = ORDER_PARAMS[order]
    ay = np.abs(Y)
    # Normalized depth progression along chamfered flanks (0 at glazing web |Y|<=0.24*hd, 1 at proud nose |Y|=hd)
    tau = np.clip((ay - 0.24 * hd) / (0.76 * hd), 0.0, 1.0)
    # Concave Gothic cavetto chamfer curving inward to flat fillet `hf`, accented by a mid-chamfer roll bead
    half_w_prof = hf + (hw - hf) * ((1.0 - tau) ** 1.85)
    if bead > 0.0:
        half_w_prof = half_w_prof + bead * np.exp(-(((tau - 0.48) / 0.14) ** 2))

    du = u_dist_2d - half_w_prof
    dy = ay - hd
    d_bar = np.hypot(np.maximum(du, 0.0), np.maximum(dy, 0.0)) + np.minimum(np.maximum(du, dy), 0.0)

    if glaze_groove and order in (2, 3):
        # Crisp 2.4 mm leaded stained-glass rebate along Y=0 on outer flanks of the web
        g_cut = np.maximum(np.abs(u_dist_2d - (hw + 0.3)) - 1.5, ay - 1.6)
        d_bar = np.maximum(d_bar, -g_cut)
    return d_bar


# ------------------------------------------------------------------------------
# Exact 2D Curve Centerline Distance Primitives in (X, Z)
# ------------------------------------------------------------------------------
def dist2d_segment(X: np.ndarray, Z: np.ndarray, x0: float, z0: float, x1: float, z1: float) -> np.ndarray:
    dx, dz = x1 - x0, z1 - z0
    l2 = max(dx * dx + dz * dz, 1e-9)
    t = np.clip(((X - x0) * dx + (Z - z0) * dz) / l2, 0.0, 1.0)
    return np.hypot(X - (x0 + t * dx), Z - (z0 + t * dz))


def dist2d_circle(X: np.ndarray, Z: np.ndarray, cx: float, cz: float, r: float) -> np.ndarray:
    return np.abs(np.hypot(X - cx, Z - cz) - r)


def dist2d_arc(
    X: np.ndarray, Z: np.ndarray,
    cx: float, cz: float, r: float,
    ang0_rad: float, ang1_rad: float,
) -> np.ndarray:
    """Exact 2D Euclidean distance to circular arc centered at `(cx, cz)` from `ang0_rad` to `ang1_rad` (CCW)."""
    # Normalize sweep angle in [0, 2*pi] around midpoint angle
    da = (ang1_rad - ang0_rad) % (2.0 * math.pi)
    a_mid = ang0_rad + 0.5 * da
    half_span = 0.5 * da

    px, pz = X - cx, Z - cz
    ang = np.arctan2(pz, px)
    diff = ((ang - a_mid + math.pi) % (2.0 * math.pi)) - math.pi

    in_sector = np.abs(diff) <= half_span
    d_rad = np.abs(np.hypot(px, pz) - r)

    x0, z0 = cx + r * math.cos(ang0_rad), cz + r * math.sin(ang0_rad)
    x1, z1 = cx + r * math.cos(ang0_rad + da), cz + r * math.sin(ang0_rad + da)
    d_ends = np.minimum(np.hypot(X - x0, Z - z0), np.hypot(X - x1, Z - z1))
    return np.where(in_sector, d_rad, d_ends)


def dist2d_cubic_bezier(
    X: np.ndarray, Z: np.ndarray,
    p0: Tuple[float, float], p1: Tuple[float, float],
    p2: Tuple[float, float], p3: Tuple[float, float],
    n_segs: int = 16,
) -> np.ndarray:
    """Fast vectorized polyline-exact distance to a smooth cubic Bézier (e.g. flowing Ogee & Mouchette ribs)."""
    ts = np.linspace(0.0, 1.0, n_segs + 1)
    omt = 1.0 - ts
    bx = (omt ** 3) * p0[0] + 3 * (omt ** 2) * ts * p1[0] + 3 * omt * (ts ** 2) * p2[0] + (ts ** 3) * p3[0]
    bz = (omt ** 3) * p0[1] + 3 * (omt ** 2) * ts * p1[1] + 3 * omt * (ts ** 2) * p2[1] + (ts ** 3) * p3[1]
    d_min = np.full_like(X, 1e6, dtype=np.float64)
    for k in range(n_segs):
        d_min = np.minimum(d_min, dist2d_segment(X, Z, float(bx[k]), float(bz[k]), float(bx[k + 1]), float(bz[k + 1])))
    return d_min


def dist2d_pointed_arch(
    X: np.ndarray, Z: np.ndarray,
    xc: float, z_spring: float, half_span: float, rise: float,
) -> np.ndarray:
    """
    Exact two-centered Gothic pointed arch centerline from `(xc - half_span, z_spring)`
    and `(xc + half_span, z_spring)` meeting at a crisp Gothic apex `(xc, z_spring + rise)`.
    """
    W = float(half_span)
    H = max(float(rise), W * 0.85)
    # Left arc passes through (-W, 0) and (0, H) with horizontal center offset +e >= 0:
    # (-W - e)^2 + 0^2 = (0 - e)^2 + H^2  =>  W^2 + 2*W*e = H^2  =>  e = (H^2 - W^2) / (2*W)
    e = (H * H - W * W) / (2.0 * W)
    R = abs(W + e)
    # Left cheek: center at (xc + e, z_spring), from angle pi down to pi - asin(H/R)
    th_top = math.asin(min(H / R, 0.999))
    d_left = dist2d_arc(X, Z, xc + e, z_spring, R, math.pi - th_top, math.pi)
    # Right cheek: center at (xc - e, z_spring), from angle 0 up to th_top
    d_right = dist2d_arc(X, Z, xc - e, z_spring, R, 0.0, th_top)
    return np.minimum(d_left, d_right)


def dist2d_multifoil_cusps(
    X: np.ndarray, Z: np.ndarray,
    cx: float, cz: float, R_outer_inner_edge: float, n_foils: int,
    rot_deg: float = 0.0,
) -> np.ndarray:
    """
    True medieval compass-drawn `n_foils` inward Gothic cusp ring!
    Places `n_foils` tangent inner circular arcs inside a circle of radius `R_outer_inner_edge`.
    Adjacent arcs meet at razor-sharp inward-pointing Gothic cusp tips!
    """
    s = math.sin(math.pi / n_foils)
    # Tangent foil circles of radius r_f at center radius R_c such that R_c + r_f = R_outer_inner_edge + 1.5
    # and r_f = R_c * sin(pi / n_foils)  =>  R_c * (1 + s) = R_ring  =>  R_c = R_ring / (1 + s)
    R_ring = R_outer_inner_edge + 1.5
    R_c = R_ring / (1.0 + s)
    r_f = R_c * s

    d_all = np.full_like(X, 1e6, dtype=np.float64)
    rot_r = math.radians(rot_deg)
    for k in range(n_foils):
        phi = rot_r + k * (2.0 * math.pi / n_foils)
        fx = cx + R_c * math.cos(phi)
        fz = cz + R_c * math.sin(phi)
        # Keep the OUTWARD-ROOTED foil arch from phi - (pi/2 + pi/n) through phi to phi + (pi/2 + pi/n):
        # rooted directly into the outer stone ring at theta=phi and meeting adjacent foils at sharp inward cusps!
        half_ang = 0.5 * math.pi + (math.pi / n_foils)
        a0 = phi - half_ang
        a1 = phi + half_ang
        d_all = np.minimum(d_all, dist2d_arc(X, Z, fx, fz, r_f, a0, a1))
    return d_all


def dist2d_trefoil_lancet_cusps(
    X: np.ndarray, Z: np.ndarray,
    xc: float, z_spring: float, half_span: float, rise: float,
) -> np.ndarray:
    """
    Carves 2 sharp inward Gothic cusps + 1 pointed trefoil head lobe inside a pointed lancet arch!
    """
    # Left & right lower cusp arcs + upper trefoil lobe meeting at crisp cusp points at (±0.46*W, z_spring + 0.42*H)
    W, H = half_span, rise
    r_top = 0.42 * W
    cz_top = z_spring + 0.58 * H
    # Top lobe from -35 deg to +215 deg
    d_top = dist2d_arc(X, Z, xc, cz_top, r_top, math.radians(-32.0), math.radians(212.0))
    # Left & right cheek cusp sweeps from springline up into the cusp points
    d_cl = dist2d_cubic_bezier(
        X, Z,
        (xc - W + 2.5, z_spring + 2.0),
        (xc - 0.86 * W, z_spring + 0.28 * H),
        (xc - 0.68 * W, z_spring + 0.46 * H),
        (xc - r_top * math.cos(math.radians(32.0)), cz_top - r_top * math.sin(math.radians(32.0))),
        n_segs=10,
    )
    d_cr = dist2d_cubic_bezier(
        X, Z,
        (xc + W - 2.5, z_spring + 2.0),
        (xc + 0.86 * W, z_spring + 0.28 * H),
        (xc + 0.68 * W, z_spring + 0.46 * H),
        (xc + r_top * math.cos(math.radians(32.0)), cz_top - r_top * math.sin(math.radians(32.0))),
        n_segs=10,
    )
    return np.minimum(d_top, np.minimum(d_cl, d_cr))
