#!/usr/bin/env python3
"""
Renders a crystal-clear 6-panel `.STL` + Cross-Section Comparison Proof Plate:
  - Non-Spin-Off `08` (Photo-calibrated `+3.24 mm` wider passive C-spring fit)
  - Spin-Off `08B` + `08C`/`08D` (`V17.4` Guided Twin-Rail Telescoping Wings + Top-Drop Captive Steel M6 Nuts + Outward M6×20 Bolts)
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
ART_DIR = Path("/Users/hayden/.gemini/antigravity/brain/c6424677-7656-4525-9f50-742af711b4ad")

sys.path.insert(0, str(REPO_LC / ".agents" / "skills" / "two-fluid-mold-foundry" / "scripts"))
sys.path.insert(0, str(REPO_LC / ".agents" / "skills" / "two-fluid-mold-foundry" / "resources"))
sys.path.insert(0, str(REPO_LC / "examples" / "two-fluid-mold-foundry" / "sconce_v10_opt2a"))
sys.path.insert(0, str(HERE))

import mold_foundry_cli as cli
from stage3_v17_0_internals_and_jig import make_stage3_v17_0_sdfs
from stage3_v17_2_spinoff_08b_wedge_wings import make_spinoff_v17_4_sdfs

STL_08  = HERE / "slicer_ready_opt2a_v3_stage3_v17" / "08_Batch2_Stage3_White_Reflector_Cartridge_PETG.stl"
STL_09  = HERE / "slicer_ready_opt2a_v3_stage3_v17" / "09_Batch2_Stage3_Glass_Keeper_Cap_PETG.stl"
STL_08B = HERE / "slicer_ready_opt2a_v3_stage3_v17_2_spinoff" / "08B_SpinOff_Outward_Bolt_Wing_Cartridge_PETG.stl"
STL_08C = HERE / "slicer_ready_opt2a_v3_stage3_v17_2_spinoff" / "08C_SpinOff_Left_Guided_Rail_Wing_PETG.stl"
STL_08D = HERE / "slicer_ready_opt2a_v3_stage3_v17_2_spinoff" / "08D_SpinOff_Right_Guided_Rail_Wing_PETG.stl"


def load_stl_with_normals(p: Path, offset_xyz=(0.0, 0.0, 0.0)):
    tris = cli._load_stl_tris(str(p)).astype(np.float64) + np.asarray(offset_xyz, dtype=np.float64)
    v1 = tris[:, 1] - tris[:, 0]
    v2 = tris[:, 2] - tris[:, 0]
    cr = np.cross(v1, v2)
    nrm = np.maximum(np.linalg.norm(cr, axis=1, keepdims=True), 1e-12)
    return tris, cr / nrm


def render_multi_stl_view(ax, mesh_list, cam_dir, show_bed=True, title=""):
    cd = np.asarray(cam_dir, dtype=np.float64)
    cd = cd / np.linalg.norm(cd)
    up_ref = np.array([0.0, 0.0, 1.0]) if abs(cd[2]) < 0.92 else np.array([0.0, 1.0, 0.0])
    right = np.cross(up_ref, cd)
    right /= np.linalg.norm(right)
    up = np.cross(cd, right)
    up /= np.linalg.norm(up)

    ld1 = np.array([0.38, -0.58, 0.72])
    ld1 /= np.linalg.norm(ld1)
    ld2 = np.array([-0.55, 0.45, 0.70])
    ld2 /= np.linalg.norm(ld2)

    all_t, all_n, all_rgb = [], [], []
    for tris, normals, rgb in mesh_list:
        vis = np.isfinite(normals).all(axis=1) & (np.einsum("ij,j->i", normals, cd) > 0.0)
        if np.sum(vis) > 0:
            tv = tris[vis]
            nv = normals[vis]
            if len(tv) > 220000:
                step = max(1, len(tv) // 220000)
                tv = tv[::step]
                nv = nv[::step]
            all_t.append(tv)
            all_n.append(nv)
            all_rgb.append(np.tile(np.asarray(rgb, dtype=np.float64), (len(tv), 1)))

    tris_v = np.concatenate(all_t, axis=0)
    nrm_v = np.concatenate(all_n, axis=0)
    rgb_v = np.concatenate(all_rgb, axis=0)

    ctr = tris_v.mean(axis=1)
    order_d = np.argsort(np.einsum("ij,j->i", ctr, cd))
    tris_v = tris_v[order_d]
    nrm_v = nrm_v[order_d]
    rgb_v = rgb_v[order_d]

    proj_u = np.einsum("ijk,k->ij", tris_v, right)
    proj_v = np.einsum("ijk,k->ij", tris_v, up)

    d1 = np.clip(np.einsum("ij,j->i", nrm_v, ld1), 0.0, 1.0)
    d2 = np.clip(np.einsum("ij,j->i", nrm_v, ld2), 0.0, 1.0)
    shade = (0.30 + 0.50 * d1 + 0.24 * d2)[:, None]
    cols = np.clip(rgb_v * shade, 0.0, 1.0)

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
    ax.set_ylim(proj_v.min() - pad, proj_v.max() + pad + 15.0)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    if title:
        ax.set_title(title, color="#f8fafc", fontsize=10.0, fontweight="bold", pad=6)


def main():
    tris_08, nrm_08 = load_stl_with_normals(STL_08)
    tris_08b, nrm_08b = load_stl_with_normals(STL_08B)
    # Place `08C` (seated +2.2mm on Left) and `08D` (exploded +22mm on Right so its twin V-rail plunger arms are crystal-clear!):
    # Note: `orient_for_prusaslicer` centers XY at (0,0) and puts Z_min at 0; align to 08B slicer frame (`Z_bed0 = 20.85`, `Z_wing_min = 113.65 -> dz = 92.80`)!
    raw_c = cli._load_stl_tris(str(STL_08C)).astype(np.float64)
    raw_d = cli._load_stl_tris(str(STL_08D)).astype(np.float64)
    raw_b = cli._load_stl_tris(str(STL_08B)).astype(np.float64)
    yb_min = raw_b.reshape(-1, 3)[:, 1].min()
    # In assembly, `08B` Y_min = -0.50 (plumb pads), Wing Y_min = 2.50 -> delta Y_min = +3.00 mm; Z_wing_min = 114.85 -> dz = 94.00!
    yc_shift = (yb_min + 3.00) - raw_c.reshape(-1, 3)[:, 1].min()
    yd_shift = (yb_min + 3.00) - raw_d.reshape(-1, 3)[:, 1].min()
    # Left wing seated (+2.2 mm outward lock: outer X = -83.35); Right wing exploded (+22.0 mm outward so twin plunger arms show!)
    xc_seated_shift = -83.35 - raw_c.reshape(-1, 3)[:, 0].min()
    xd_expl_shift   = +78.50 - raw_d.reshape(-1, 3)[:, 0].min()
    xd_seat_shift   = +64.00 - raw_d.reshape(-1, 3)[:, 0].min()

    tris_c_seat, nrm_c_seat = load_stl_with_normals(STL_08C, (xc_seated_shift, yc_shift, 94.00))
    tris_d_expl, nrm_d_expl = load_stl_with_normals(STL_08D, (xd_expl_shift, yd_shift, 94.00))
    tris_d_seat, nrm_d_seat = load_stl_with_normals(STL_08D, (xd_seat_shift, yd_shift, 94.00))

    # Also load shared `09` Glass Keeper Cap (flipped right-side-up & lifted `+20 mm` over `08B` in Panel 1B so the 2 rear screw through-holes show clearly!):
    raw_09 = cli._load_stl_tris(str(STL_09)).astype(np.float64) @ np.array([[1.0, 0.0, 0.0], [0.0, -1.0, 0.0], [0.0, 0.0, -1.0]])
    v9 = raw_09.reshape(-1, 3)
    dy9_b = raw_b.reshape(-1, 3)[:, 1].max() - v9[:, 1].max()
    dz9_b = (125.00 - 20.85) - v9[:, 2].max() + 20.0
    tris_09_b = raw_09 + np.array([0.0, dy9_b, dz9_b])
    c9 = np.cross(tris_09_b[:, 1] - tris_09_b[:, 0], tris_09_b[:, 2] - tris_09_b[:, 0])
    nrm_09_b = c9 / np.maximum(np.linalg.norm(c9, axis=1, keepdims=True), 1e-12)

    fns_08 = make_stage3_v17_0_sdfs()
    fn_08 = fns_08["cartridge_08"]
    s_v174 = make_spinoff_v17_4_sdfs()
    fn_08b = s_v174["cartridge_08b"]
    fn_08d = s_v174["wing_right_08d"]

    fig = plt.figure(figsize=(18.8, 14.4), dpi=165, facecolor="#0b1017")
    fig.suptitle(
        "V17.9 Non-Spin-Off `08` (Passive C-Spring) vs. Spin-Off `08B` + `08C`/`08D` (`28 mm` Boat-Tailed Twin-Rail Wings)\n"
        "Full `~19 cm²` Top Concrete Saddle on BOTH, `100%` Empty Reflecting Chamber (`Y = 18.2 mm` Back-Wall Screws), `Supports: NONE`",
        color="#f8fafc", fontsize=12.6, fontweight="bold", y=0.980,
    )
    gs = fig.add_gridspec(3, 2, left=0.045, right=0.975, bottom=0.045, top=0.925, wspace=0.13, hspace=0.22, height_ratios=[1.12, 1.08, 0.96])

    # ==================== ROW 1: 3D REAR-3/4 BINARY STL VIEWS ====================
    ax_08_iso = fig.add_subplot(gs[0, 0])
    render_multi_stl_view(
        ax_08_iso, [(tris_08, nrm_08, (0.88, 0.93, 0.99))],
        cam_dir=(-0.48, -0.74, 0.47), show_bed=True,
        title="1A. Non-Spin-Off `08` — 3D Rear-3/4 `.STL` (`28 mm` Boat-Tailed Wings + Back-Wall Screws)",
    )
    ax_08_iso.text(
        0.025, 0.85,
        "• `28.0 mm` Boat-Tailed Trapezoid Wings (`Y = 2.5..30.5`, `6.35 mm` clear of COB ports!)\n"
        "• Back-wall `M6` cap screws (`X = ±24, Y = 18.2`) -> `100%` empty white chamber!\n"
        "• Full `19.3 cm²` unbroken upper concrete vault saddle",
        transform=ax_08_iso.transAxes, color="#e2e8f0", fontsize=8.0,
        bbox=dict(boxstyle="round,pad=0.32", fc="#0f172a", ec="#38bdf8", lw=1.1, alpha=0.92),
    )

    ax_08b_iso = fig.add_subplot(gs[0, 1])
    render_multi_stl_view(
        ax_08b_iso,
        [
            (tris_08b, nrm_08b, (0.84, 0.94, 0.92)),
            (tris_09_b, nrm_09_b, (0.99, 0.94, 0.80)),
            (tris_c_seat, nrm_c_seat, (0.22, 0.90, 0.64)),
            (tris_d_expl, nrm_d_expl, (0.22, 0.90, 0.64)),
        ],
        cam_dir=(+0.48, -0.72, 0.50), show_bed=True,
        title="1B. Spin-Off `08B` + `09` Cap (`Lifted +20 mm` Showing Rear Screw Holes!) + `08C`/`08D` Wings",
    )
    ax_08b_iso.text(
        0.025, 0.82,
        "• Twin `45°` V-Rail Plunger Arms (`13.8 mm` Aft + `8.0 mm` Fore) ride inside `08B`!\n"
        "• Park-detent bead keeps wings captive & non-floating before bolts touch them!\n"
        "• Top-Drop Steel `M6` Nuts + Outward `M6×20` Bolts drive wings `0 → +4.2 mm` parallel!\n"
        "• Asymmetric Poka-Yoke arm widths (`4.52` vs `5.16 mm`) prevent wrong-side assembly",
        transform=ax_08b_iso.transAxes, color="#d1fae5", fontsize=7.8,
        bbox=dict(boxstyle="round,pad=0.32", fc="#0f172a", ec="#10b981", lw=1.1, alpha=0.92),
    )

    # ==================== ROW 2: STRAIGHT REAR WALL-SIDE `.STL` ELEVATIONS ====================
    ax_08_rear = fig.add_subplot(gs[1, 0])
    render_multi_stl_view(
        ax_08_rear, [(tris_08, nrm_08, (0.88, 0.93, 0.99))],
        cam_dir=(0.0, -1.0, 0.04), show_bed=False,
        title="2A. Non-Spin-Off `08` — Rear Wall-Side `.STL` Elevation (`Stamped ✦•• 08 ^`)",
    )
    ax_08_rear.annotate(
        "`28 mm` Boat-Tailed C-Spring Wing\n(`Y = 2.5..30.5`, `6.35 mm` Clear of COB!)",
        xy=(-81.5, 100.0), xytext=(-89.5, 137.5), color="#7dd3fc", fontsize=7.4, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.24", fc="#0f172a", ec="#38bdf8", lw=1.1),
        arrowprops=dict(arrowstyle="->", color="#38bdf8", lw=1.2),
    )
    ax_08_rear.annotate(
        "100% Open-Back COB + Barrel-Jack\nWraparound (`0` Closed Holes!)",
        xy=(56.0, 62.0), xytext=(+89.5, 137.5), ha="right", color="#fed7aa", fontsize=7.4, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.24", fc="#1e293b", ec="#f97316", lw=1.1),
        arrowprops=dict(arrowstyle="->", color="#f97316", lw=1.2),
    )

    ax_08b_rear = fig.add_subplot(gs[1, 1])
    render_multi_stl_view(
        ax_08b_rear,
        [
            (tris_08b, nrm_08b, (0.84, 0.94, 0.92)),
            (tris_c_seat, nrm_c_seat, (0.22, 0.90, 0.64)),
            (tris_d_seat, nrm_d_seat, (0.22, 0.90, 0.64)),
        ],
        cam_dir=(0.0, -1.0, 0.04), show_bed=False,
        title="2B. Spin-Off `08B` + Seated `08C`/`08D` Rail Wings — Rear `.STL` Elevation (`+2.2 mm` Lock)",
    )
    ax_08b_rear.annotate(
        "Tucked `25 mm` Rear Allen Bays\n(`Z <= 136.5` — Vestigial Hole Gone!)",
        xy=(-50.0, 99.0), xytext=(-89.5, 137.5), color="#6ee7b7", fontsize=7.4, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.24", fc="#0f172a", ec="#10b981", lw=1.1),
        arrowprops=dict(arrowstyle="->", color="#10b981", lw=1.3),
    )
    ax_08b_rear.annotate(
        "Full `21.8 cm²` Top Concrete Saddle\nRestored + Fingertip `M6` Nut Seats!",
        xy=(0.0, 128.0), xytext=(+89.5, 137.5), ha="right", color="#fde047", fontsize=7.4, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.24", fc="#1e293b", ec="#fbbf24", lw=1.1),
        arrowprops=dict(arrowstyle="->", color="#fbbf24", lw=1.2),
    )

    # ==================== ROW 3: ZOOMED HORIZONTAL CROSS-SECTIONS ====================
    xs = np.linspace(32.0, 92.5, 440, dtype=np.float32)
    ys = np.linspace(-2.0, 40.0, 320, dtype=np.float32)
    XX, YY = np.meshgrid(xs, ys, indexing="ij")

    x_slot_cast = 83.25 - 0.020 * np.clip(YY, 0.0, 40.0)
    in_concrete = (YY >= 0.0) & (XX <= 92.2) & (
        ((YY > 38.5) & (XX >= 76.2))
        | ((YY <= 38.5) & (XX >= x_slot_cast))
    )

    # --- Panel 3A: Non-Spin-Off `08` @ Z = 119.2 mm ---
    ax_sec_08 = fig.add_subplot(gs[2, 0])
    occ_08 = fn_08(XX, YY, np.full_like(XX, 119.20)) <= 0.0
    img_a = np.zeros((len(ys), len(xs), 3), dtype=np.float32)
    img_a[:, :] = [0.07, 0.10, 0.14]
    img_a[in_concrete.T] = [0.34, 0.37, 0.42]
    img_a[occ_08.T] = [0.89, 0.94, 0.99]
    ax_sec_08.imshow(img_a, extent=[xs[0], xs[-1], ys[0], ys[-1]], origin="lower", aspect="equal")
    ax_sec_08.plot([80.70, 80.70], [1.2, 37.5], "--", color="#f43f5e", lw=1.8)
    ax_sec_08.annotate(
        "`+1.62 mm` Wider Per Side vs. V16!\n(`80.70 → 82.32 mm`, Red Dashed = Old V16)",
        xy=(82.1, 14.0), xytext=(34.0, 29.0), color="#7dd3fc", fontsize=7.8, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.25", fc="#0f172a", ec="#38bdf8", lw=1.1),
        arrowprops=dict(arrowstyle="->", color="#38bdf8", lw=1.3),
    )
    ax_sec_08.annotate(
        "`25 mm` Compliant C-Spring Slot\n(Hugs Smoothly Without Jamming!)",
        xy=(76.35, 18.0), xytext=(34.0, 4.5), color="#fde047", fontsize=7.8, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.25", fc="#1e293b", ec="#fbbf24", lw=1.1),
        arrowprops=dict(arrowstyle="->", color="#fbbf24", lw=1.2),
    )
    ax_sec_08.set_title("3A. Top-Down Slice @ `Z = 119.2 mm` — Non-Spin-Off `08` Wider Passive C-Spring Wing", color="#f8fafc", fontsize=9.9, fontweight="bold")
    ax_sec_08.set_xlabel("X (mm) — Center -> Cast Rockite C-Slot Wall (83.2 mm)", color="#cbd5e1", fontsize=8.3)
    ax_sec_08.set_ylabel("Y (mm) — Open Back (0) -> Front", color="#cbd5e1", fontsize=8.3)
    ax_sec_08.tick_params(colors="#94a3b8", labelsize=8)

    # --- Panel 3B: Spin-Off `08B` + `08D` Wing @ Z = 117.40 mm (Slices BOTH Twin Rail Arms + Steel M6 Nut + Bolt!) ---
    ax_sec_08b = fig.add_subplot(gs[2, 1])
    ZZ_b = np.full_like(XX, 117.40)
    stroke_lock = 2.15
    occ_08b = fn_08b(XX, YY, ZZ_b) <= 0.0
    occ_08d = fn_08d(XX - stroke_lock, YY, ZZ_b) <= 0.0

    img_b = np.zeros((len(ys), len(xs), 3), dtype=np.float32)
    img_b[:, :] = [0.07, 0.10, 0.14]
    img_b[in_concrete.T] = [0.34, 0.37, 0.42]
    img_b[occ_08b.T] = [0.84, 0.94, 0.92]
    img_b[occ_08d.T] = [0.16, 0.88, 0.60]  # Emerald green `08D` Twin-Rail Wing!
    ax_sec_08b.imshow(img_b, extent=[xs[0], xs[-1], ys[0], ys[-1]], origin="lower", aspect="equal")

    # Overlay Captive Steel M6 Hex Nut (`X = 66.0..71.05, Y = 11.45..21.45`) & Outward M6×20 Bolt (`X = 59.1..79.1`) + L-Key!
    ax_sec_08b.add_patch(FancyBboxPatch((66.00, 11.45), 5.05, 10.00, boxstyle="square,pad=0", fc="#fbbf24", ec="white", lw=1.1))
    ax_sec_08b.add_patch(FancyBboxPatch((59.10, 13.45), 19.95, 6.00, boxstyle="square,pad=0", fc="#38bdf8", ec="white", lw=1.0))
    ax_sec_08b.add_patch(FancyBboxPatch((55.10, 11.45), 4.00, 10.00, boxstyle="round,pad=0.15", fc="#0ea5e9", ec="white", lw=1.1))
    lkey = Polygon([[43.0, -1.8], [46.8, -1.8], [46.8, 14.5], [55.1, 14.5], [55.1, 18.4], [43.0, 18.4]], closed=True, fc="#cbd5e1", ec="white", lw=1.0, alpha=0.92)
    ax_sec_08b.add_patch(lkey)

    ax_sec_08b.annotate(
        "Fore V-Rail Plunger Arm (`5.16 mm`)\nExtends Deep Into `08B` Socket!",
        xy=(72.5, 27.25), xytext=(33.5, 31.0), color="#6ee7b7", fontsize=7.6, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.23", fc="#0f172a", ec="#10b981", lw=1.1),
        arrowprops=dict(arrowstyle="->", color="#34d399", lw=1.3),
    )
    ax_sec_08b.annotate(
        "Aft V-Rail Arm (`13.8 mm` Deep!)\n+ Park-Detent = Zero Floating!",
        xy=(65.5, 5.95), xytext=(51.5, -1.2), color="#6ee7b7", fontsize=7.6, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.23", fc="#0f172a", ec="#10b981", lw=1.1),
        arrowprops=dict(arrowstyle="->", color="#34d399", lw=1.3),
    )
    ax_sec_08b.annotate(
        "Steel `M6` Nut + `M6×20`\nDrives Wing Parallel!",
        xy=(68.5, 19.5), xytext=(33.5, 19.5), color="#fde047", fontsize=7.5, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.22", fc="#1e293b", ec="#fbbf24", lw=1.0),
        arrowprops=dict(arrowstyle="->", color="#fbbf24", lw=1.1),
    )
    ax_sec_08b.set_title("3B. Top-Down Slice @ `Z = 116.8 mm` — `08B` + `08D` Twin-Rail Arms (`Green`) + Steel `M6` Nut (`Gold`)", color="#f8fafc", fontsize=9.8, fontweight="bold")
    ax_sec_08b.set_xlabel("X (mm) — Allen Bay (33.5..62.5) | Twin Rail Sockets + Steel Nut | Guided Wing Shoe", color="#cbd5e1", fontsize=8.3)
    ax_sec_08b.set_ylabel("Y (mm) — Open Back (0) -> Front", color="#cbd5e1", fontsize=8.3)
    ax_sec_08b.tick_params(colors="#94a3b8", labelsize=8)

    out_png = ART_DIR / "08_vs_08b_non_spinoff_and_spinoff_comparison.png"
    fig.savefig(str(out_png), dpi=165)
    plt.close(fig)
    print(f"Saved {out_png}")


if __name__ == "__main__":
    main()
