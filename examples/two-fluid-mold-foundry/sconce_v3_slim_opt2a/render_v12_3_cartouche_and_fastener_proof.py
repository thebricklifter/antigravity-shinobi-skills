#!/usr/bin/env python3
"""
Renders the V12.3 4-Panel Part ID Cartouche Grammar, Batch-2 Atlas, Actual Binary `.STL` Macro
Inspections & Dynamic Fastener Decision Matrix (`v12_3_part_id_cartouche_and_fastener_proof.png`).
"""

import json
import math
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
BRAIN = REPO_ROOT / "docs" if (REPO_ROOT / "docs").is_dir() else REPO_ROOT
BRAIN_DIR = str(BRAIN)
SCRATCH = HERE
SCRATCH_DIR = str(HERE)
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
    sdf_dir_arrow_2d,
    sdf_family_totem_2d,
    sdf_foundry_cartouche_3d,
    sdf_stencil_digits_2d,
)
from build_ikea_manual_opt2a import font
from render_batch2_seals_and_nuts_macro_proof import load_stl_tris


def raster_stl_macro_oriented(
    tris: np.ndarray,
    nrms: np.ndarray,
    w: int,
    h: int,
    eye: tuple,
    target: tuple,
    up_hint: tuple,
    ortho_half_h: float,
    base_rgb: tuple,
    bg_rgb: tuple = (248, 250, 252),
) -> Image.Image:
    """2x-SSAA orthographic binary-STL macro rasterizer with explicit `up_hint` so stamps read upright L->R."""
    W2, H2 = w * 2, h * 2
    ey = np.array(eye, dtype=np.float32)
    tg = np.array(target, dtype=np.float32)
    fwd = tg - ey
    fwd /= np.linalg.norm(fwd)
    up0 = np.array(up_hint, dtype=np.float32)
    up0 /= np.linalg.norm(up0)
    rt = np.cross(fwd, up0)
    rt /= np.linalg.norm(rt)
    up = np.cross(rt, fwd)

    asp = W2 / H2
    hh = float(ortho_half_h)
    hw = hh * asp

    rel = tris - tg[None, None, :]
    px = (np.einsum("tfj,j->tf", rel, rt) / hw * 0.5 + 0.5) * W2
    py = (0.5 - np.einsum("tfj,j->tf", rel, up) / hh * 0.5) * H2
    pz = np.einsum("tfj,j->tf", tris - ey[None, None, :], fwd)

    keep = (
        (px.max(axis=1) >= 0) & (px.min(axis=1) < W2) &
        (py.max(axis=1) >= 0) & (py.min(axis=1) < H2)
    )
    px, py, pz = px[keep], py[keep], pz[keep]
    sub_n = np.nan_to_num(nrms[keep], nan=0.0, posinf=0.0, neginf=0.0)

    zbuf = np.full((H2, W2), 1e9, dtype=np.float32)
    cbuf = np.tile(np.array(bg_rgb, dtype=np.uint8)[None, None, :], (H2, W2, 1))

    # Grazing key + rim lights relative to camera (`rt, up, -fwd`) to make 45° V-grooves pop unmistakably!
    L1 = -0.38 * rt + 0.52 * up - 0.76 * fwd
    L1 /= np.linalg.norm(L1)
    L2 = 0.55 * rt - 0.35 * up - 0.75 * fwd
    L2 /= np.linalg.norm(L2)
    bcol = np.array(base_rgb, dtype=np.float32)

    with np.errstate(all="ignore"):
        shade = 0.28 + 0.56 * np.maximum(sub_n @ L1, 0.0) + 0.26 * np.maximum(sub_n @ L2, 0.0)
    tcols = np.clip(bcol[None, :] * shade[:, None], 0, 255).astype(np.uint8)

    for idx in range(px.shape[0]):
        x0, x1, x2 = float(px[idx, 0]), float(px[idx, 1]), float(px[idx, 2])
        y0, y1, y2 = float(py[idx, 0]), float(py[idx, 1]), float(py[idx, 2])
        ix0 = max(0, int(math.floor(min(x0, x1, x2))))
        ix1 = min(W2 - 1, int(math.ceil(max(x0, x1, x2))))
        iy0 = max(0, int(math.floor(min(y0, y1, y2))))
        iy1 = min(H2 - 1, int(math.ceil(max(y0, y1, y2))))
        if ix0 > ix1 or iy0 > iy1:
            continue
        denom = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(denom) < 1e-6:
            continue
        z0, z1, z2 = float(pz[idx, 0]), float(pz[idx, 1]), float(pz[idx, 2])
        xs = np.arange(ix0, ix1 + 1, dtype=np.float32) + 0.5
        ys = np.arange(iy0, iy1 + 1, dtype=np.float32) + 0.5
        GX, GY = np.meshgrid(xs, ys)
        w0 = ((y1 - y2) * (GX - x2) + (x2 - x1) * (GY - y2)) / denom
        w1 = ((y2 - y0) * (GX - x2) + (x0 - x2) * (GY - y2)) / denom
        w2 = 1.0 - w0 - w1
        inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not inside.any():
            continue
        gz = w0 * z0 + w1 * z1 + w2 * z2
        cur = zbuf[iy0:iy1 + 1, ix0:ix1 + 1]
        hit = inside & (gz < cur)
        if hit.any():
            cur[hit] = gz[hit]
            sub_c = cbuf[iy0:iy1 + 1, ix0:ix1 + 1]
            sub_c[hit] = tcols[idx]

    return Image.fromarray(cbuf).resize((w, h), Image.Resampling.LANCZOS)


def render_cartouche_chip(family: str, pnum: str, dirc: str, is_petg: bool, w_px: int, h_px: int, bg_rgb=(226, 232, 240), groove_rgb=(15, 23, 42)) -> Image.Image:
    us = np.linspace(-17.4, 17.4, w_px, dtype=np.float32)
    vs = np.linspace(6.4, -6.4, h_px, dtype=np.float32)
    U, V = np.meshgrid(us, vs)
    d0 = sdf_foundry_cartouche_3d(U, V, np.full_like(U, -0.08), (0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), family, pnum, dirc, is_petg, scale=1.0, depth_mm=0.90)
    d_deep = sdf_foundry_cartouche_3d(U, V, np.full_like(U, -0.52), (0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), family, pnum, dirc, is_petg, scale=1.0, depth_mm=0.90)

    rgb = np.full((h_px, w_px, 3), bg_rgb, dtype=np.uint8)
    rgb[d0 <= 0.0] = tuple(max(0, c - 72) for c in bg_rgb)
    rgb[d_deep <= 0.0] = groove_rgb
    img = Image.fromarray(rgb)
    dr = ImageDraw.Draw(img)
    dr.rounded_rectangle([0, 0, w_px - 1, h_px - 1], radius=6, outline=(148, 163, 184), width=2)
    return img


def render_arrow_badge(d_code: str, bg=(219, 234, 254)) -> Image.Image:
    us = np.linspace(-3.6, 3.6, 36, dtype=np.float32)
    vs = np.linspace(3.0, -3.0, 26, dtype=np.float32)
    U, V = np.meshgrid(us, vs)
    da = sdf_dir_arrow_2d(U, V, d_code, size=5.2, stroke_r=0.58)
    arr = np.full((26, 36, 3), bg, dtype=np.uint8)
    arr[da <= 0.0] = (15, 23, 42)
    im = Image.fromarray(arr)
    ImageDraw.Draw(im).rounded_rectangle([0, 0, 35, 25], radius=4, outline=(59, 130, 246), width=1)
    return im


def main():
    W, H = 1840, 1160
    canvas = Image.new("RGB", (W, H), (241, 245, 249))
    draw = ImageDraw.Draw(canvas)

    draw.rectangle([0, 0, W, 76], fill=(15, 23, 42))
    draw.text(
        (28, 14),
        "FOUNDRY V12.3 — ZERO-ISLAND 45° PART ID CARTOUCHES (LAW 26) & DYNAMIC FASTENER ENGINE (LAW 27)",
        font=font(23, bold=True),
        fill=(255, 255, 255),
    )
    draw.text(
        (28, 46),
        "Every Printed STL Automatically Stamped Above Z_bed >= 2.5 mm · Zero Floating Islands · 0.00 cm² Overhang Anywhere · Mesh-Verified by id-audit",
        font=font(15, bold=False),
        fill=(148, 163, 184),
    )

    PW, PH = 876, 464

    # ------------------------------------------------------------------
    # PANEL A: 3-Slot Zero-Island 45° V-Chisel Cartouche Grammar & Stencil Digits
    # ------------------------------------------------------------------
    pA = Image.new("RGB", (PW, PH), (248, 250, 252))
    dA = ImageDraw.Draw(pA)
    dA.text((16, 10), "1. ASSEMBLY FAMILY TOTEMS (Matching Symbols Always Assemble Together!):", font=font(14, bold=True), fill=(15, 23, 42))

    totems = [
        ("MOLD1", False, "MOLD 1 (<>)", "Outer Silicone", (219, 234, 254)),
        ("MOLD2", False, "MOLD 2 (<.>)", "Inner Core Boot", (224, 231, 255)),
        ("CONCRETE", False, "CONCRETE (^)", "Wedge & Hopper", (254, 243, 199)),
        ("SCONCE", True, "SCONCE (*..)", "Outdoor PETG!", (209, 250, 229)),
        ("CLAMP", False, "CLAMP (><)", "Jaws & Test Rig", (241, 245, 249)),
    ]
    for idx, (fam, petg, lbl1, lbl2, bgc) in enumerate(totems):
        bx = 16 + idx * 170
        by = 36
        us = np.linspace(-6.5, 6.5, 154, dtype=np.float32)
        vs = np.linspace(6.2, -7.2, 112, dtype=np.float32)
        U, V = np.meshgrid(us, vs)
        dt = sdf_family_totem_2d(U, V, fam, size=8.2, stroke_r=0.68, is_petg=petg)
        arr = np.full((112, 154, 3), bgc, dtype=np.uint8)
        arr[dt <= 0.18] = (100, 116, 139)
        arr[dt <= -0.18] = (15, 23, 42)
        pA.paste(Image.fromarray(arr), (bx, by))
        dA.rounded_rectangle([bx, by, bx + 154, by + 112], radius=8, outline=(100, 116, 139), width=2)
        dA.text((bx + 8, by + 116), lbl1, font=font(13, bold=True), fill=(15, 23, 42))
        dA.text((bx + 8, by + 133), lbl2, font=font(12, bold=False), fill=(71, 85, 105))

    dA.text((16, 196), "2. ZERO-ISLAND STENCIL DIGITS 0–9 (Open Bridges >= 1.6 mm -> 0 Peel / 0 Stringing):", font=font(14, bold=True), fill=(15, 23, 42))
    us_d = np.linspace(-28.0, 28.0, 840, dtype=np.float32)
    vs_d = np.linspace(5.8, -5.8, 128, dtype=np.float32)
    UD, VD = np.meshgrid(us_d, vs_d)
    arr_d = np.full((128, 840, 3), (255, 255, 255), dtype=np.uint8)
    for idx, ch in enumerate("0123456789"):
        uc = -24.75 + idx * 5.50
        dd = sdf_stencil_digits_2d(UD - uc, VD, ch, char_h=7.8, stroke_r=0.52)
        arr_d[dd <= 0.14] = (148, 163, 184)
        arr_d[dd <= -0.12] = (15, 23, 42)
    pA.paste(Image.fromarray(arr_d), (18, 222))
    dA.rounded_rectangle([18, 222, 858, 350], radius=8, outline=(148, 163, 184), width=2)

    dA.rounded_rectangle([18, 362, 858, 454], radius=8, fill=(239, 246, 255), outline=(37, 99, 235), width=2)
    dA.text((30, 369), "3. DIRECTIONAL ARROWS & RIGHT-HANDED 45° V-CHISEL INVARIANTS (id-audit Enforced):", font=font(14, bold=True), fill=(30, 64, 175))
    pA.paste(render_arrow_badge("L"), (30, 394))
    dA.text((74, 398), "= Left (-X)", font=font(13, bold=True), fill=(15, 23, 42))
    pA.paste(render_arrow_badge("R"), (196, 394))
    dA.text((240, 398), "= Right (+X)", font=font(13, bold=True), fill=(15, 23, 42))
    pA.paste(render_arrow_badge("U"), (374, 394))
    dA.text((418, 398), "= This Way Up / +Z Pour / Wall-Up Orientation", font=font(13, bold=True), fill=(15, 23, 42))
    dA.text((30, 427), "•  NEVER on Z_bed = 0 (z >= 2.5 mm) · NEVER on Wetted Silicone/Concrete · 45° Bevel = 0.00 cm² Overhang!", font=font(13, bold=False), fill=(51, 65, 85))

    # ------------------------------------------------------------------
    # PANEL B: Complete Batch-2 (`01`..`11`) + MK4 Test Rig Stamped Cartouche Atlas
    # ------------------------------------------------------------------
    pB = Image.new("RGB", (PW, PH), (248, 250, 252))
    dB = ImageDraw.Draw(pB)
    atlas = [
        ("MOLD2", "01", "U", False, "01 Core Bridge (PLA)", (224, 231, 255)),
        ("MOLD2", "02", "U", False, "02 Core Baseplate (PLA)", (224, 231, 255)),
        ("MOLD2", "03", "L", False, "03 Left Wing (-X PLA)", (224, 231, 255)),
        ("MOLD2", "04", "R", False, "04 Right Wing (+X PLA)", (224, 231, 255)),
        ("MOLD2", "05", "U", False, "05 Silicone Funnel (PLA)", (224, 231, 255)),
        ("CONCRETE", "06", "U", False, "06 20° Tilt Wedge (PLA)", (254, 243, 199)),
        ("CONCRETE", "07", "U", False, "07 Concrete Hopper (PLA)", (254, 243, 199)),
        ("SCONCE", "08", "U", True, "08 Reflector (PETG ••)", (209, 250, 229)),
        ("SCONCE", "09", "U", True, "09 Keeper Cap (PETG ••)", (209, 250, 229)),
        ("SCONCE", "10", "U", True, "10 Wall Cleat (PETG ••)", (209, 250, 229)),
        ("CLAMP", "11", "U", False, "11 Clamp Kit Jaws (PLA)", (226, 232, 240)),
        ("CLAMP", "01", "L", False, "MK4 Test Rig L/R (PLA)", (226, 232, 240)),
    ]
    for idx, (fam, pnum, dirc, petg, title, bgc) in enumerate(atlas):
        col = idx % 3
        row = idx // 3
        bx = 16 + col * 286
        by = 12 + row * 112
        chip = render_cartouche_chip(fam, pnum, dirc, petg, 272, 74, bg_rgb=bgc)
        pB.paste(chip, (bx, by))
        dB.text((bx + 6, by + 78), title, font=font(13, bold=True), fill=(15, 23, 42))

    # ------------------------------------------------------------------
    # PANEL C: Actual `2x-SSAA` Binary `.STL` Macro Zooms (Upright Left->Right Camera!)
    # ------------------------------------------------------------------
    pC = Image.new("RGB", (PW, PH), (248, 250, 252))
    dC = ImageDraw.Draw(pC)

    id_rep = json.loads((SCRATCH / "v12_3_part_ids_manifest.json").read_text())
    by_name = {e["part"]: e["slicer_bbox_mm"] for e in id_rep["part_ids"]}

    def bbox_center(bb):
        return (0.5 * (bb[0][0] + bb[0][1]), 0.5 * (bb[1][0] + bb[1][1]), 0.5 * (bb[2][0] + bb[2][1]))

    # Sub-zoom 1: `03_Batch2` Mold #2 Left Wing (`<.> 03 <` on vertical `+X_slicer` outer wall, `+Z_slicer` up!)
    stl_03 = Path(SCRATCH / "slicer_ready_batch2_pla" / "03_Batch2_Mold2_Core_Boot_Left_Wing_PLA.stl")
    v03, n03 = load_stl_tris(stl_03)
    c03 = bbox_center(by_name["03_Batch2_Mold2_Core_Boot_Left_Wing_PLA.stl"])
    z1_img = raster_stl_macro_oriented(
        v03, n03, 274, 384,
        eye=(c03[0] + 48.0, c03[1] - 6.0, c03[2] + 6.0),
        target=c03,
        up_hint=(0.0, 0.0, 1.0),
        ortho_half_h=20.0,
        base_rgb=(98, 148, 198),
    )

    # Sub-zoom 2: `10_Batch2` PETG Wall French Cleat (`*.. 10 ^` on flat `+Z_bed` top face; under `Rx(90)` `v_axis=(0,0,1)->(0,-1,0)`!)
    stl_10 = Path(SCRATCH / "slicer_ready_batch2_petg" / "10_Batch2_Stage3_Wall_French_Cleat_PETG.stl")
    v10, n10 = load_stl_tris(stl_10)
    c10 = bbox_center(by_name["10_Batch2_Stage3_Wall_French_Cleat_PETG.stl"])
    z2_img = raster_stl_macro_oriented(
        v10, n10, 274, 384,
        eye=(c10[0] + 5.0, c10[1] + 8.0, c10[2] + 52.0),
        target=c10,
        up_hint=(0.0, -1.0, 0.0),
        ortho_half_h=20.0,
        base_rgb=(72, 168, 138),
    )

    # Sub-zoom 3: `01_ONE_PRINT` MK4 Dual-System Test Rig (`>< 01 <` on flat `+Z_bed` top deck; `v_axis=(-1,0,0)`!)
    stl_mk4 = Path(SCRATCH / "slicer_ready_mk4_seam_test_rig" / "01_ONE_PRINT_Both_Halves_M6_Trench_and_ZipTie_Test_MK4.stl")
    vmk, nmk = load_stl_tris(stl_mk4)
    cmk = bbox_center(by_name["01_ONE_PRINT_Both_Halves_M6_Trench_and_ZipTie_Test_MK4.stl"])
    z3_img = raster_stl_macro_oriented(
        vmk, nmk, 274, 384,
        eye=(cmk[0] + 6.0, cmk[1] - 5.0, cmk[2] + 48.0),
        target=cmk,
        up_hint=(-1.0, 0.0, 0.0),
        ortho_half_h=15.0,
        base_rgb=(112, 134, 178),
    )

    for idx, (zim, cap1, cap2) in enumerate([
        (z1_img, "03_Batch2 Left Wing (.STL)", "Vertical Wall: <.> 03 < (0.00 cm² Ovh)"),
        (z2_img, "10_Batch2 French Cleat (.STL)", "Top Deck PETG: *.. 10 ^ (Wall-Up)"),
        (z3_img, "MK4 Test Rig Left (.STL)", "Top Deck PLA: >< 01 < (Left Half)"),
    ]):
        bx = 16 + idx * 286
        pC.paste(zim, (bx, 12))
        dC.rounded_rectangle([bx, 12, bx + 274, 396], radius=8, outline=(100, 116, 139), width=2)
        dC.text((bx + 6, 404), cap1, font=font(13, bold=True), fill=(15, 23, 42))
        dC.text((bx + 6, 424), cap2, font=font(12, bold=False), fill=(51, 65, 85))

    # ------------------------------------------------------------------
    # PANEL D: Law 27 Dynamic Fastener Physics Decision Matrix (`fastener-select`)
    # ------------------------------------------------------------------
    pD = Image.new("RGB", (PW, PH), (248, 250, 252))
    dD = ImageDraw.Draw(pD)
    cards = [
        (
            "1 · M6_BOLT_TRENCH_V_CRADLE (Primary Concrete / High-Cycle Standard)",
            "Trigger: Concrete/GFRC OR Vibrated OR Buoyancy > 120 N OR Cycles > 8 (with Flange Runway >= L_bolt + H_head + 4 mm)",
            "Physics: 1,800–2,600 N preload · 175,000 N/mm steel stiffness · 0.00 mm thread pull-up · 0° flat screw slide + 120° solid-floor nut",
            (219, 234, 254), (29, 78, 216),
        ),
        (
            "2 · CAPSTAN_ZIP_TIE_SADDLE (Compact Curved Petals & Fast Silicone Closures)",
            "Trigger: Unvibrated Silicone (Head <= 220 mm) AND (Flange Runway < 45 mm OR Cycles <= 8)",
            "Physics: 1.50x T_pull (225–480 N) around R>=5.8 mm capstans · 25.5 mm compact footprint · Auto-return U-chute + Bead/Cove shear lock",
            (254, 243, 199), (180, 83, 9),
        ),
        (
            "3 · OUTBOARD_PARALLEL_PINCH_CLAMP (High Load on Narrow / Legacy Flanges)",
            "Trigger: Concrete/Vibrated Load WHERE Flange Runway < 45 mm (e.g. rescuing already-printed Batch-1 Slim 03 & 04)",
            "Physics: External open-air M6 bolt + front pinch jaw + rear heel fulcrum pad (Sum M = 0 -> 100% parallel seam squeeze, 0° bend)",
            (224, 231, 255), (67, 56, 202),
        ),
        (
            "4 · HYBRID_M6_ENDS_PLUS_ZIP_STITCH (Tall Mold Spans > 145 mm)",
            "Trigger: Long Seam Span > 145 mm Between End M6 Trenches",
            "Physics: Rigid M6 Bolt-Action Trenches lock top/bottom corners while a 25.5 mm mid-span Capstan Zip-Tie prevents mid-wall bow",
            (209, 250, 229), (4, 120, 87),
        ),
    ]
    for idx, (h_txt, trig, phys_txt, bgc, bcol) in enumerate(cards):
        by = 14 + idx * 111
        dD.rounded_rectangle([16, by, PW - 16, by + 101], radius=8, fill=bgc, outline=bcol, width=2)
        dD.text((28, by + 8), h_txt, font=font(14, bold=True), fill=bcol)
        dD.text((28, by + 33), trig, font=font(12, bold=True), fill=(15, 23, 42))
        dD.text((28, by + 56), phys_txt, font=font(12, bold=False), fill=(51, 65, 85))

    for x0, y0, pim, title in [
        (24, 92, pA, "A · LAW 26 ZERO-ISLAND 45° V-CHISEL CARTOUCHE GRAMMAR ([FAMILY TOTEM] + [STENCIL NUM] + [ARROW])"),
        (940, 92, pB, "B · COMPLETE SECOND-WAVE (BATCH 2: 01–11) + MK4 TEST RIG STAMPED PART ID ATLAS"),
        (24, 624, pC, "C · ACTUAL 2×-SSAA BINARY .STL MACRO ZOOMS (RIGHT-HANDED 45° V-GROOVES VERIFIED BY id-audit)"),
        (940, 624, pD, "D · LAW 27 AUTOMATIC SEAM FASTENER SELECTOR (mold_foundry_cli.py fastener-select)"),
    ]:
        draw.rounded_rectangle([x0 - 4, y0 - 4, x0 + PW + 4, y0 + PH + 42], radius=10, fill=(255, 255, 255), outline=(203, 213, 225), width=2)
        draw.rectangle([x0 - 4, y0 - 4, x0 + PW + 4, y0 + 30], fill=(30, 41, 59))
        draw.text((x0 + 10, y0 + 3), title, font=font(14, bold=True), fill=(248, 250, 252))
        canvas.paste(pim, (x0, y0 + 34))

    out_png = BRAIN / "v12_3_part_id_cartouche_and_fastener_proof.png"
    canvas.save(out_png, format="PNG", optimize=True)
    print("WROTE_V12_3_PROOF:", out_png, out_png.stat().st_size)


if __name__ == "__main__":
    main()
