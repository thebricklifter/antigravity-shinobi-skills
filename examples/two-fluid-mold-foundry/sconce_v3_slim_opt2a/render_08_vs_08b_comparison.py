#!/usr/bin/env python3
"""
Renders a crystal-clear 6-panel side-by-side comparison proof plate directly from the ACTUAL exported binary `.STL`
files and exact cross-sections for:
  - LEFT:  Non-Spin-Off `08_Batch2_Stage3_White_Reflector_Cartridge_PETG.stl` (Photo-Calibrated Passive C-Spring Wings)
  - RIGHT: Spin-Off `08B_SpinOff_Outward_Bolt_Wing_Cartridge_PETG.stl` (Outward M6×20 Bolts + Captive Steel Nuts + Gothic Leaf-Spring)
"""

import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import FancyBboxPatch, Polygon

REPO_LC = Path("/Users/hayden/Documents/antigravity/lively-chandrasekhar")
HERE = REPO_LC / "examples" / "two-fluid-mold-foundry" / "sconce_v3_slim_opt2a"
STL_08 = HERE / "slicer_ready_opt2a_v3_stage3_v17" / "08_Batch2_Stage3_White_Reflector_Cartridge_PETG.stl"
STL_08B = HERE / "slicer_ready_opt2a_v3_stage3_v17_2_spinoff" / "08B_SpinOff_Outward_Bolt_Wing_Cartridge_PETG.stl"
ART_DIR = Path("/Users/hayden/.gemini/antigravity/brain/c6424677-7656-4525-9f50-742af711b4ad")

sys.path.insert(0, str(REPO_LC / ".agents" / "skills" / "two-fluid-mold-foundry" / "resources"))
sys.path.insert(0, str(REPO_LC / ".agents" / "skills" / "two-fluid-mold-foundry" / "scripts"))
sys.path.insert(0, str(REPO_LC / "examples" / "two-fluid-mold-foundry" / "sconce_v10_opt2a"))
sys.path.insert(0, str(HERE))

import mold_foundry_cli as cli
from stage3_v17_0_internals_and_jig import make_stage3_v17_0_sdfs
from stage3_v17_2_spinoff_08b_wedge_wings import make_spinoff_08b_sdf


def render_stl_view(ax, tris, normals, cam_dir, part_rgb=(0.88, 0.92, 0.98), show_bed=False, title=""):
    fwd = np.asarray(cam_dir, dtype=np.float64)
    fwd /= np.linalg.norm(fwd)
    up_ref = np.array([0.0, 0.0, 1.0])
    right = np.cross(up_ref, fwd)
    if np.linalg.norm(right) < 1e-6:
        right = np.array([1.0, 0.0, 0.0])
    else:
        right /= np.linalg.norm(right)
    up = np.cross(fwd, right)

    vis = np.isfinite(normals).all(axis=1) & ((normals @ fwd) > 0.0)
    tris_v = tris[vis]
    nrm_v = normals[vis]

    ctr = tris_v.mean(axis=1)
    order_d = np.argsort(ctr @ fwd)
    tris_v = tris_v[order_d]
    nrm_v = nrm_v[order_d]

    ld1 = np.array([0.38, -0.62, 0.68])
    ld1 /= np.linalg.norm(ld1)
    ld2 = np.array([-0.58, -0.35, 0.45])
    ld2 /= np.linalg.norm(ld2)
    d1 = np.clip(nrm_v @ ld1, 0.0, 1.0)
    d2 = np.clip(nrm_v @ ld2, 0.0, 1.0)
    shade = np.clip(0.24 + 0.54 * d1 + 0.19 * d2, 0.16, 0.96)
    cols = np.column_stack([shade * part_rgb[0], shade * part_rgb[1], shade * part_rgb[2]])

    proj_u = tris_v @ right
    proj_v = tris_v @ up

    if show_bed:
        bx, by = 125.0, 105.0
        bed_c = np.array([[-bx, -by, 0], [bx, -by, 0], [bx, by, 0], [-bx, by, 0], [-bx, -by, 0]], dtype=np.float64)
        ax.plot(bed_c @ right, bed_c @ up, color="#f59e0b", lw=1.2, alpha=0.82)

    verts_2d = np.stack([proj_u, proj_v], axis=-1)
    pc = PolyCollection(verts_2d, facecolors=cols, edgecolors="none", antialiased=False)
    ax.add_collection(pc)
    ax.set_facecolor("#0b1017")
    pad = 10.0
    ax.set_xlim(proj_u.min() - pad, proj_u.max() + pad)
    ax.set_ylim(proj_v.min() - pad, proj_v.max() + pad + 14.0)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    if title:
        ax.set_title(title, color="#f8fafc", fontsize=10.3, fontweight="bold", pad=6)


def load_stl_with_normals(p: Path):
    tris = cli._load_stl_tris(str(p)).astype(np.float64)
    v1 = tris[:, 1] - tris[:, 0]
    v2 = tris[:, 2] - tris[:, 0]
    cr = np.cross(v1, v2)
    nrm = np.maximum(np.linalg.norm(cr, axis=1, keepdims=True), 1e-12)
    return tris, cr / nrm


def main():
    tris_08, nrm_08 = load_stl_with_normals(STL_08)
    tris_08b, nrm_08b = load_stl_with_normals(STL_08B)
    fns = make_stage3_v17_0_sdfs()
    fn_08 = fns["cartridge_08"]
    fn_08b = make_spinoff_08b_sdf()

    fig = plt.figure(figsize=(18.6, 14.2), dpi=165, facecolor="#0b1017")
    fig.suptitle(
        "Side-by-Side Comparison: Non-Spin-Off `08` (Passive C-Spring Fit) vs. Spin-Off `08B` (Outward M6 Bolts + Captive Steel Nuts)\n"
        "Rendered Directly From Actual Binary `.STL` Meshes (`Supports: NONE` on Prusa MK4) + Zoomed Concrete C-Channel Cross-Sections",
        color="#f8fafc", fontsize=13.2, fontweight="bold", y=0.980,
    )
    gs = fig.add_gridspec(3, 2, left=0.045, right=0.975, bottom=0.045, top=0.925, wspace=0.13, hspace=0.22, height_ratios=[1.12, 1.08, 0.95])

    # ==================== ROW 1: 3D REAR-3/4 BINARY STL VIEWS ====================
    ax_08_iso = fig.add_subplot(gs[0, 0])
    render_stl_view(
        ax_08_iso, tris_08, nrm_08, cam_dir=(-0.48, -0.74, 0.47), part_rgb=(0.88, 0.93, 0.99), show_bed=True,
        title="1A. Non-Spin-Off `08` — 3D Rear-3/4 `.STL` (`164.6 × 59.4 × 130.0 mm`, `704k` Tris)",
    )
    ax_08_iso.text(
        0.025, 0.86,
        "• Photo-calibrated `+3.24 mm` wider span (`|X| = 82.32 mm`)\n"
        "• `25 mm` open-top C-spring flex slots (zero extra hardware!)\n"
        "• Solid unperforated upper vault saddle",
        transform=ax_08_iso.transAxes, color="#e2e8f0", fontsize=8.1,
        bbox=dict(boxstyle="round,pad=0.32", fc="#0f172a", ec="#38bdf8", lw=1.1, alpha=0.92),
    )

    ax_08b_iso = fig.add_subplot(gs[0, 1])
    render_stl_view(
        ax_08b_iso, tris_08b, nrm_08b, cam_dir=(-0.48, -0.74, 0.47), part_rgb=(0.82, 0.95, 0.92), show_bed=True,
        title="1B. Spin-Off `08B` — 3D Rear-3/4 `.STL` (`164.1 × 59.4 × 129.1 mm`, `752k` Tris)",
    )
    ax_08b_iso.text(
        0.025, 0.84,
        "• `2×` wide-open Rear Allen Bays (`24.5 mm` clear X width)\n"
        "• Zero-fall rear-loaded Captive Steel `M6` Hex-Nut slots\n"
        "• Outward `M6×20` bolts push PETG wings `0 → +3.5 mm` directly!\n"
        "• Central `45°` Gothic Vault Leaf-Spring (`±1.5 mm` stone tolerance)",
        transform=ax_08b_iso.transAxes, color="#d1fae5", fontsize=8.0,
        bbox=dict(boxstyle="round,pad=0.32", fc="#0f172a", ec="#10b981", lw=1.1, alpha=0.92),
    )

    # ==================== ROW 2: STRAIGHT REAR WALL-SIDE `.STL` ELEVATIONS ====================
    ax_08_rear = fig.add_subplot(gs[1, 0])
    render_stl_view(
        ax_08_rear, tris_08, nrm_08, cam_dir=(0.0, -1.0, 0.04), part_rgb=(0.88, 0.93, 0.99), show_bed=False,
        title="2A. Non-Spin-Off `08` — Rear Wall-Side `.STL` Elevation (`Stamped ✦•• 08 ^`)",
    )
    ax_08_rear.annotate(
        "Wider & Taller Passive C-Spring Wing\n(`|X| = 82.32 mm`, `+1.62 mm`/side vs V16)",
        xy=(-81.5, 100.0), xytext=(-89.5, 134.0), color="#7dd3fc", fontsize=7.6, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.25", fc="#0f172a", ec="#38bdf8", lw=1.1),
        arrowprops=dict(arrowstyle="->", color="#38bdf8", lw=1.2),
    )
    ax_08_rear.annotate(
        "100% Open-Back COB + Barrel-Jack\nWraparound (`0` Closed Holes!)",
        xy=(56.0, 62.0), xytext=(15.0, 128.0), color="#fed7aa", fontsize=7.6, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.25", fc="#1e293b", ec="#f97316", lw=1.1),
        arrowprops=dict(arrowstyle="->", color="#f97316", lw=1.2),
    )

    ax_08b_rear = fig.add_subplot(gs[1, 1])
    render_stl_view(
        ax_08b_rear, tris_08b, nrm_08b, cam_dir=(0.0, -1.0, 0.04), part_rgb=(0.82, 0.95, 0.92), show_bed=False,
        title="2B. Spin-Off `08B` — Rear Wall-Side `.STL` Elevation (`Stamped ✦•• 82 ^`)",
    )
    ax_08b_rear.annotate(
        "2× Rear Allen-Key Access Bays\n+ Captive Steel `M6` Nut Slots!",
        xy=(-55.0, 99.0), xytext=(-89.5, 134.0), color="#6ee7b7", fontsize=7.6, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.25", fc="#0f172a", ec="#10b981", lw=1.1),
        arrowprops=dict(arrowstyle="->", color="#10b981", lw=1.3),
    )
    ax_08b_rear.annotate(
        "`45°` Gothic Vault Leaf-Spring\n(`5.75 mm` Compliant Top Crown!)",
        xy=(0.0, 118.0), xytext=(15.0, 133.0), color="#fde047", fontsize=7.6, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.25", fc="#1e293b", ec="#fbbf24", lw=1.1),
        arrowprops=dict(arrowstyle="->", color="#fbbf24", lw=1.2),
    )

    # ==================== ROW 3: ZOOMED RIGHT-WING HORIZONTAL CROSS-SECTION @ Z = 119.2 mm ====================
    xs = np.linspace(36.0, 92.5, 420, dtype=np.float32)
    ys = np.linspace(-2.0, 42.0, 320, dtype=np.float32)
    XX, YY = np.meshgrid(xs, ys, indexing="ij")
    ZZ = np.full_like(XX, 119.20)

    # Real photo-calibrated cast Rockite concrete C-channel wall (`|X| = 83.2 mm` at Y=0 tapering to `82.1 mm` at Y=38, outer hull 92.5 mm)
    x_slot_cast = 83.15 - 0.024 * np.clip(YY, 0.0, 42.0)
    in_concrete = (YY >= 0.0) & (XX <= 92.2) & (
        ((YY > 42.0) & (XX >= 76.2))
        | ((YY <= 42.0) & (XX >= x_slot_cast))
    )

    # --- Panel 3A: Non-Spin-Off `08` Horizontal Wing Slice @ Z = 119.2 mm ---
    ax_sec_08 = fig.add_subplot(gs[2, 0])
    occ_08 = fn_08(XX, YY, ZZ) <= 0.0
    img_a = np.zeros((len(ys), len(xs), 3), dtype=np.float32)
    img_a[:, :] = [0.07, 0.10, 0.14]
    img_a[in_concrete.T] = [0.34, 0.37, 0.42]
    img_a[occ_08.T] = [0.89, 0.94, 0.99]
    ax_sec_08.imshow(img_a, extent=[xs[0], xs[-1], ys[0], ys[-1]], origin="lower", aspect="equal")
    # Dashed line showing old V16 outer edge (`X = 80.70 mm` from Hayden's photo!)
    ax_sec_08.plot([80.70, 80.70], [1.2, 38.0], "--", color="#f43f5e", lw=1.8, label="Old V16 Wing Edge (80.7 mm in Photo)")
    ax_sec_08.annotate(
        "`+1.62 mm` Wider Per Side vs. V16!\n(`80.70 → 82.32 mm`, Red Dashed = Old V16)",
        xy=(82.1, 14.0), xytext=(40.0, 29.0), color="#7dd3fc", fontsize=8.0, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.26", fc="#0f172a", ec="#38bdf8", lw=1.1),
        arrowprops=dict(arrowstyle="->", color="#38bdf8", lw=1.3),
    )
    ax_sec_08.annotate(
        "`25 mm` Compliant C-Spring Slot\n(Hugs Smoothly Without Jamming!)",
        xy=(76.35, 18.0), xytext=(39.0, 5.0), color="#fde047", fontsize=8.0, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.26", fc="#1e293b", ec="#fbbf24", lw=1.1),
        arrowprops=dict(arrowstyle="->", color="#fbbf24", lw=1.2),
    )
    ax_sec_08.set_title("3A. Top-Down Slice @ `Z = 119.2 mm` — Non-Spin-Off `08` Wider Passive C-Spring Wing", color="#f8fafc", fontsize=10.1, fontweight="bold")
    ax_sec_08.set_xlabel("X (mm) — Center -> Cast Rockite C-Slot Wall (83.1 mm)", color="#cbd5e1", fontsize=8.4)
    ax_sec_08.set_ylabel("Y (mm) — Open Back (0) -> Front", color="#cbd5e1", fontsize=8.4)
    ax_sec_08.tick_params(colors="#94a3b8", labelsize=8)

    # --- Panel 3B: Spin-Off `08B` Horizontal Wing Slice @ Z = 119.2 mm (Showing Outward M6×20 Bolt + Captive Steel Nut + Allen Key!) ---
    ax_sec_08b = fig.add_subplot(gs[2, 1])
    occ_08b = fn_08b(XX, YY, ZZ) <= 0.0
    img_b = np.zeros((len(ys), len(xs), 3), dtype=np.float32)
    img_b[:, :] = [0.07, 0.10, 0.14]
    img_b[in_concrete.T] = [0.34, 0.37, 0.42]
    img_b[occ_08b.T] = [0.83, 0.95, 0.92]
    ax_sec_08b.imshow(img_b, extent=[xs[0], xs[-1], ys[0], ys[-1]], origin="lower", aspect="equal")

    # Overlay Captive Steel M6 Hex Nut (`X = 66.3..71.5, Y = 7.8..17.8`), Outward M6×20 Bolt (`X = 57.8..77.8`), and L-Key entering from Y=0!
    ax_sec_08b.add_patch(FancyBboxPatch((66.35, 7.80), 5.10, 10.00, boxstyle="square,pad=0", fc="#fbbf24", ec="white", lw=1.1))
    ax_sec_08b.add_patch(FancyBboxPatch((58.50, 9.80), 19.30, 6.00, boxstyle="square,pad=0", fc="#38bdf8", ec="white", lw=1.0))
    ax_sec_08b.add_patch(FancyBboxPatch((54.70, 7.80), 3.80, 10.00, boxstyle="round,pad=0.15", fc="#0ea5e9", ec="white", lw=1.1))
    # Short-arm L-key entering straight from open back (Y < 0 -> Y = 12.8 -> X = 55.5)
    lkey = Polygon([[43.5, -1.8], [47.5, -1.8], [47.5, 10.8], [55.5, 10.8], [55.5, 14.8], [43.5, 14.8]], closed=True, fc="#cbd5e1", ec="white", lw=1.0, alpha=0.92)
    ax_sec_08b.add_patch(lkey)
    # Outward green force arrow on hinged PETG wing
    ax_sec_08b.annotate("", xy=(83.1, 12.8), xytext=(78.2, 12.8), arrowprops=dict(arrowstyle="-|>,head_width=0.45,head_length=0.6", color="#4ade80", lw=2.5))

    ax_sec_08b.annotate(
        "Captive Steel `M6` Nut (`Gold`)\n+ Outward `M6×20` Bolt (`Cyan`)\nPushes PETG Wing Directly Out!",
        xy=(69.0, 17.8), xytext=(37.5, 29.0), color="#fde047", fontsize=7.9, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.25", fc="#1e293b", ec="#fbbf24", lw=1.1),
        arrowprops=dict(arrowstyle="->", color="#fbbf24", lw=1.2),
    )
    ax_sec_08b.annotate(
        "Allen Key Reaches Straight In\nFrom Open Back (`Y = 0`)!",
        xy=(46.0, 4.0), xytext=(52.0, -0.5), color="#e2e8f0", fontsize=7.9, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.24", fc="#0f172a", ec="#94a3b8", lw=1.0),
        arrowprops=dict(arrowstyle="->", color="#cbd5e1", lw=1.1),
    )
    ax_sec_08b.set_title("3B. Top-Down Slice @ `Z = 119.2 mm` — Spin-Off `08B` Outward Bolt + Captive Steel Nut Pusher", color="#f8fafc", fontsize=10.1, fontweight="bold")
    ax_sec_08b.set_xlabel("X (mm) — Allen Bay (38..62.5) | Steel Nut (68.9) | Hinged PETG Wing -> Concrete Slot", color="#cbd5e1", fontsize=8.4)
    ax_sec_08b.set_ylabel("Y (mm) — Open Back (0) -> Front", color="#cbd5e1", fontsize=8.4)
    ax_sec_08b.tick_params(colors="#94a3b8", labelsize=8)

    out_png = ART_DIR / "08_vs_08b_non_spinoff_and_spinoff_comparison.png"
    fig.savefig(str(out_png), dpi=165)
    plt.close(fig)
    print(f"Saved {out_png}")


if __name__ == "__main__":
    main()
