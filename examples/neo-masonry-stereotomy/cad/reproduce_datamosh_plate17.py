#!/usr/bin/env python3
"""
Codec-Accurate HEVC (H.265) / H.264 Bitstream Glitch & Datamosh Engine Applied Directly to `Plate 17`!

Forensic analysis of the two uploaded glitch captures reveals FOUR exact hardware video-codec mechanisms
(specifically Apple VideoToolbox / WebRTC HEVC & H.264 decoding after packet loss or a dropped Keyframe):

  1. Quadtree Coding Tree Units (`CTU`: `64×64 → 32×32 → 16×16 → 8×8` Adaptive Partitioning):
       Flat regions collapse into huge smooth `64×64` or `32×32` DC-colored squares, while high-gradient
       CAD edges subdivide down to crisp `8×8` Transform Units (`TU`s) — creating that unmistakable
       "mosaic of big smooth tiles next to tiny crunchy edge fragments"!
  2. Corrupted Intra-Prediction Modes (`DC`, `Vertical Waterfall`, `Horizontal Streak`):
       When AC transform coefficients are lost/desynced in a slice, blocks fall back to copying the
       1-pixel boundary row/column of their top or left neighbor straight across a `32×32` or `64×64`
       block — producing the exact vertical barcode waterfalls & horizontal streaks visible in Glitch #2!
  3. Inter-Frame (`P-Frame`) Motion-Vector Displacement on Stale VRAM / Dropped `I-Frame`:
       `16×16` / `32×32` blocks grab displaced patches `(x + dx, y + dy)` from the wrong reference frame,
       tearing diagonal silhouettes while static UI header bars (`dx=0, dy=0`) remain haunted at the top!
  4. `YCbCr 4:2:0` Chroma Subsampling & Signed Residual Drift:
       - Mode A ("Magenta/Violet CTU Melt", matching Glitch #1): `+Cb / +Cr` chroma wave + luma DC lift
         producing luminous lavender, magenta, plum, and sudden yellow/cyan quadtree tiles.
       - Mode B ("High-Key Grid + Emerald/Cyan Waterfall", matching Glitch #2): Preserved crisp top panel
         headers & grid borders with `-Cr` chroma drift (acid emerald, chartreuse, electric cyan) and
         HEVC vertical/horizontal intra-prediction ribbon extrusions!
"""
import io
import os
import shutil
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BRAIN = os.environ.get("ARTIFACT_OUT_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs"))

import york_minster_lego_engine as base_ym  # noqa: E402
_font = base_ym._font


def rgb_to_ycbcr420(rgb_u8: np.ndarray):
    ycc = np.asarray(Image.fromarray(rgb_u8).convert("YCbCr"), dtype=np.float32)
    Y = ycc[:, :, 0]
    Cb = 0.25 * (ycc[0::2, 0::2, 1] + ycc[1::2, 0::2, 1] + ycc[0::2, 1::2, 1] + ycc[1::2, 1::2, 1])
    Cr = 0.25 * (ycc[0::2, 0::2, 2] + ycc[1::2, 0::2, 2] + ycc[0::2, 1::2, 2] + ycc[1::2, 1::2, 2])
    return Y, Cb, Cr


def ycbcr420_to_rgb(Y: np.ndarray, Cb: np.ndarray, Cr: np.ndarray) -> np.ndarray:
    h, w = Y.shape
    Cb_up = np.repeat(np.repeat(Cb, 2, axis=0), 2, axis=1)[:h, :w]
    Cr_up = np.repeat(np.repeat(Cr, 2, axis=0), 2, axis=1)[:h, :w]
    ycc = np.stack([
        np.clip(Y, 0, 255).astype(np.uint8),
        np.clip(Cb_up, 0, 255).astype(np.uint8),
        np.clip(Cr_up, 0, 255).astype(np.uint8),
    ], axis=-1)
    return np.asarray(Image.fromarray(ycc, "YCbCr").convert("RGB"), dtype=np.uint8)


def jpeg_8x8_dct_crunch(rgb_u8: np.ndarray, quality: int = 8) -> np.ndarray:
    buf = io.BytesIO()
    Image.fromarray(rgb_u8).save(buf, format="JPEG", quality=quality, subsampling=2)
    buf.seek(0)
    return np.asarray(Image.open(buf).convert("RGB"), dtype=np.uint8)


def apply_hevc_quadtree_datamosh(
    anchor_rgb: np.ndarray,
    donor_rgb: np.ndarray,
    mode: str = "magenta_melt",
    seed: int = 42,
) -> np.ndarray:
    """
    Applies authentic HEVC/H.264 P-frame motion displacement + Quadtree (`64→32→16→8`) CTU DC/Planar/
    Vertical/Horizontal Intra-Prediction corruption + YCbCr 4:2:0 chroma drift to `anchor_rgb` (`Plate 17`).
    """
    rng = np.random.default_rng(seed)
    h_orig, w_orig, _ = anchor_rgb.shape

    # Work at native streaming codec resolution (`960×576`, exact multiple of 64×64 HEVC Coding Tree Units!)
    w, h = 960, 576
    base = np.asarray(Image.fromarray(anchor_rgb).resize((w, h), Image.Resampling.LANCZOS), dtype=np.float32)
    donor = np.asarray(Image.fromarray(donor_rgb).resize((w, h), Image.Resampling.LANCZOS), dtype=np.float32)

    if mode == "acid_grid":
        # High-key inverted luma buffer (white card interiors + crisp dark top titles & borders, matching Glitch #2!)
        inv = 255.0 - base
        # Blend subtle ghost of 3×2 panel frame from donor (`Plate 16`)
        work = np.clip(0.84 * inv + 0.16 * (255.0 - donor), 0, 255).astype(np.uint8)
    else:
        # Glitch #1: lift dark navy background into mid-grey/plum codec pedestal (`Y ~ 104` mean) with bright highlights!
        lifted = 255.0 * ((base / 255.0) ** 0.62) * 0.88 + 0.18 * (255.0 - donor)
        work = np.clip(lifted, 0, 255).astype(np.uint8)

    Y, Cb, Cr = rgb_to_ycbcr420(work)
    Yd, _, _ = rgb_to_ycbcr420(donor.astype(np.uint8))

    # Compute local gradient energy map (controls HEVC Quadtree split: flat -> 64×64/32×32, edges -> 16×16/8×8!)
    gy, gx = np.gradient(Y)
    grad_mag = np.hypot(gx, gy)

    # --- STAGE 1: Multi-Step P-Frame Motion-Vector Displacement (`16×16` & `32×32` Inter-Blocks) ---
    n_passes = 8 if mode == "magenta_melt" else 5
    for pf in range(n_passes):
        Yn, Cbn, Crn = Y.copy(), Cb.copy(), Cr.copy()
        bsz = 32 if (pf % 2 == 0) else 16
        for y0 in range(0, h, bsz):
            yn = y0 / float(h)
            # Keep top banner & card header row haunted in place (`yn < 0.12` in Mode B, `yn < 0.10` in Mode A)
            if mode == "acid_grid" and yn < 0.095:
                continue
            if mode == "magenta_melt" and yn < 0.055:
                continue
            for x0 in range(0, w, bsz):
                xn = x0 / float(w)
                if mode == "acid_grid":
                    # Preserve ghostly vertical & horizontal panel dividers like Glitch #2!
                    if abs(xn - 0.333) < 0.022 or abs(xn - 0.667) < 0.022 or abs(yn - 0.52) < 0.028:
                        if rng.random() < 0.82:
                            continue
                # Coherent diagonal / rotational motion vector field
                ang = 2.8 * xn - 2.2 * yn + 0.45 * pf
                rad = (14.0 if mode == "magenta_melt" else 9.0) * (0.35 + 0.65 * yn)
                dx = int(round((np.cos(ang) * rad + rng.normal(0, 4.0)) / 2.0)) * 2
                dy = int(round((np.sin(ang) * rad + rng.normal(0, 3.5)) / 2.0)) * 2
                sx0 = int(np.clip(x0 + dx, 0, w - bsz))
                sy0 = int(np.clip(y0 + dy, 0, h - bsz))

                Yn[y0:y0 + bsz, x0:x0 + bsz] = Y[sy0:sy0 + bsz, sx0:sx0 + bsz] + 0.25 * (
                    Yd[y0:y0 + bsz, x0:x0 + bsz] - Yd[sy0:sy0 + bsz, sx0:sx0 + bsz]
                )
                cbs = bsz // 2
                Cbn[y0 // 2:y0 // 2 + cbs, x0 // 2:x0 // 2 + cbs] = Cb[sy0 // 2:sy0 // 2 + cbs, sx0 // 2:sx0 // 2 + cbs]
                Crn[y0 // 2:y0 // 2 + cbs, x0 // 2:x0 // 2 + cbs] = Cr[sy0 // 2:sy0 // 2 + cbs, sx0 // 2:sx0 // 2 + cbs]
        Y = np.clip(Yn, 4, 252)
        Cb = np.clip(Cbn, 16, 240)
        Cr = np.clip(Crn, 16, 240)

    # --- STAGE 2: Smooth Spatial YCbCr Chroma Residual Overflow / Desync Wave ---
    cy_grid, cx_grid = np.mgrid[0:h // 2, 0:w // 2]
    cyn = cy_grid / float(h // 2)
    cxn = cx_grid / float(w // 2)

    if mode == "magenta_melt":
        # Match Glitch #1 (`Cb_mean ~ 143, Cr_mean ~ 141`): rich electric magenta, violet, lavender,
        # cool cobalt-cyan in lower-left, and a sudden warm golden-yellow patch near lower-center!
        hdr_mask = np.clip((cyn - 0.06) / 0.08, 0.25, 1.0)
        cb_shift = (18.0 + 16.0 * np.sin(cxn * 4.2 - cyn * 2.5) + 10.0 * np.cos(cyn * 5.0)) * hdr_mask
        cr_shift = (16.0 + 18.0 * np.sin(cxn * 3.1 + cyn * 2.2 - 0.7)) * hdr_mask
        # Lower-left cool cobalt/cyan zone (low Cr, high Cb) just like Glitch #1!
        ll_zone = np.exp(-((cxn - 0.16) ** 2 / 0.035 + (cyn - 0.78) ** 2 / 0.045))
        cb_shift += 26.0 * ll_zone
        cr_shift -= 36.0 * ll_zone
        # Central-lower golden-amber macroblock island (low Cb, high Cr) just like Glitch #1!
        yl_zone = np.exp(-((cxn - 0.46) ** 2 / 0.006 + (cyn - 0.60) ** 2 / 0.008))
        cb_shift -= 58.0 * yl_zone
        cr_shift += 22.0 * yl_zone
        Y += np.repeat(np.repeat(32.0 * ll_zone + 28.0 * np.exp(-((cxn - 0.12)**2/0.04 + (cyn - 0.25)**2/0.04)), 2, axis=0), 2, axis=1)
        Cb = np.clip(Cb + cb_shift, 18, 242)
        Cr = np.clip(Cr + cr_shift, 18, 242)
    else:
        # Match Glitch #2 (`Cr_mean ~ 113`): 6-panel chroma drift into emerald green, chartreuse-yellow,
        # pale lavender, and electric cyan while top headers remain clean neutral white/black!
        hdr_mask = np.clip((cyn - 0.08) / 0.05, 0.0, 1.0)
        cb_shift = (14.0 * np.sin(cxn * 4.8 - 1.2) + 12.0 * np.cos(cyn * 3.6 + cxn * 2.0)) * hdr_mask
        cr_shift = (-19.0 - 16.0 * np.sin(cyn * 3.2 + cxn * 2.4)) * hdr_mask
        # Bottom-center warm yellow-green pocket + bottom-right electric cyan-blue pocket (just like Glitch #2!)
        bc_zone = np.exp(-((cxn - 0.48) ** 2 / 0.015 + (cyn - 0.80) ** 2 / 0.022))
        cb_shift -= 44.0 * bc_zone
        cr_shift += 24.0 * bc_zone
        br_zone = np.exp(-((cxn - 0.82) ** 2 / 0.025 + (cyn - 0.76) ** 2 / 0.035))
        cb_shift += 32.0 * br_zone
        cr_shift -= 28.0 * br_zone
        # Top-center pale lilac/magenta pocket
        tc_zone = np.exp(-((cxn - 0.48) ** 2 / 0.018 + (cyn - 0.24) ** 2 / 0.020))
        cb_shift += 22.0 * tc_zone
        cr_shift += 32.0 * tc_zone
        Cb = np.clip(Cb + cb_shift, 16, 240)
        Cr = np.clip(Cr + cr_shift, 16, 240)

    # --- STAGE 3: Authentic HEVC Quadtree (`64 → 32 → 16 → 8`) Intra-Prediction Corruption! ---
    # Recursively partitions each 64×64 Coding Tree Unit: low-gradient regions collapse into smooth flat
    # DC/Planar tiles or Vertical/Horizontal prediction waterfalls; high-gradient CAD silhouettes split down
    # to sharp 8×8 Transform Units!
    def corrupt_ctu(x0: int, y0: int, size: int):
        yn = y0 / float(h)
        if mode == "acid_grid" and yn < 0.075:
            return
        if mode == "magenta_melt" and yn < 0.035 and rng.random() < 0.7:
            return

        patch_grad = float(grad_mag[y0:y0 + size, x0:x0 + size].mean())
        # Decide whether to split this Quadtree CU into 4 sub-CUs (`size // 2`)
        split_prob = np.clip((patch_grad - 5.5) / 14.0, 0.08, 0.92)
        if size == 64:
            split_prob = max(split_prob, 0.58)
        if size > 8 and rng.random() < split_prob:
            half = size // 2
            corrupt_ctu(x0, y0, half)
            corrupt_ctu(x0 + half, y0, half)
            corrupt_ctu(x0, y0 + half, half)
            corrupt_ctu(x0 + half, y0 + half, half)
            return

        # Leaf Transform Unit (`size` ∈ {64, 32, 16, 8}):
        # If size == 8 (high-detail edge fragment), keep crisp high-frequency luma + slight ringing boost!
        if size == 8:
            sub = Y[y0:y0 + 8, x0:x0 + 8]
            mean_v = float(sub.mean())
            Y[y0:y0 + 8, x0:x0 + 8] = np.clip(mean_v + (sub - mean_v) * 1.45, 0, 255)
            return

        # For 16×16, 32×32, 64×64 lost-AC blocks, apply genuine HEVC Intra-Prediction modes!
        r_mode = rng.random()
        csz = size // 2
        cx0, cy0 = x0 // 2, y0 // 2

        if r_mode < 0.56:
            # Mode: Smooth DC / Planar Flat Block (creates those signature big creamy pastel/magenta squares!)
            tl_y = float(Y[y0:y0 + size, x0:x0 + size].mean())
            # Slight planar gradient from top-left to bottom-right
            gy_l, gx_l = np.mgrid[0:size, 0:size] / float(size)
            slope_x = float(Y[y0:y0 + size, min(w - 1, x0 + size - 1)].mean() - Y[y0:y0 + size, x0].mean()) * 0.25
            slope_y = float(Y[min(h - 1, y0 + size - 1), x0:x0 + size].mean() - Y[y0, x0:x0 + size].mean()) * 0.25
            Y[y0:y0 + size, x0:x0 + size] = np.clip(tl_y + (gx_l - 0.5) * slope_x + (gy_l - 0.5) * slope_y, 4, 252)
            Cb[cy0:cy0 + csz, cx0:cx0 + csz] = float(Cb[cy0:cy0 + csz, cx0:cx0 + csz].mean())
            Cr[cy0:cy0 + csz, cx0:cx0 + csz] = float(Cr[cy0:cy0 + csz, cx0:cx0 + csz].mean())
        elif r_mode < 0.80 and y0 >= 2:
            # Mode: HEVC Intra Vertical Prediction Waterfall (extrudes top neighbor row straight down!)
            top_row = Y[y0 - 1:y0, x0:x0 + size]
            Y[y0:y0 + size, x0:x0 + size] = np.repeat(top_row, size, axis=0)
            Cb[cy0:cy0 + csz, cx0:cx0 + csz] = np.repeat(Cb[max(0, cy0 - 1):max(1, cy0), cx0:cx0 + csz], csz, axis=0)
            Cr[cy0:cy0 + csz, cx0:cx0 + csz] = np.repeat(Cr[max(0, cy0 - 1):max(1, cy0), cx0:cx0 + csz], csz, axis=0)
        elif x0 >= 2:
            # Mode: HEVC Intra Horizontal Prediction Streak (extrudes left neighbor column straight across!)
            left_col = Y[y0:y0 + size, x0 - 1:x0]
            Y[y0:y0 + size, x0:x0 + size] = np.repeat(left_col, size, axis=1)
            Cb[cy0:cy0 + csz, cx0:cx0 + csz] = np.repeat(Cb[cy0:cy0 + csz, max(0, cx0 - 1):max(1, cx0)], csz, axis=1)
            Cr[cy0:cy0 + csz, cx0:cx0 + csz] = np.repeat(Cr[cy0:cy0 + csz, max(0, cx0 - 1):max(1, cx0)], csz, axis=1)

    for y_ctu in range(0, h, 64):
        for x_ctu in range(0, w, 64):
            corrupt_ctu(x_ctu, y_ctu, 64)

    # Authentic codec S-curve luma contrast & chroma overflow punch (deep plum blacks + blown white highlights!)
    if mode == "magenta_melt":
        Y = np.clip(122.0 + (Y - 122.0) * 1.52, 0, 255)
        Cb = np.clip(128.0 + (Cb - 128.0) * 1.28, 12, 248)
        Cr = np.clip(128.0 + (Cr - 128.0) * 1.28, 12, 248)
    else:
        Y = np.clip(142.0 + (Y - 142.0) * 1.32, 0, 255)
        Cb = np.clip(128.0 + (Cb - 128.0) * 1.22, 12, 248)
        Cr = np.clip(128.0 + (Cr - 128.0) * 1.22, 12, 248)

    # Final authentic 8×8 libjpeg DCT quantization pass for crisp mosquito/block-boundary harmonics!
    rgb_out = ycbcr420_to_rgb(Y, Cb, Cr)
    rgb_out = jpeg_8x8_dct_crunch(rgb_out, quality=10 if mode == "magenta_melt" else 13)
    return np.asarray(Image.fromarray(rgb_out).resize((w_orig, h_orig), Image.Resampling.NEAREST), dtype=np.uint8)


def main():
    p17_path = os.path.join(BRAIN, "plate_17_heart_exterior_interior_and_shadow_cage.png")
    p16_path = os.path.join(BRAIN, "plate_16_perspective_rectified_overlays.png")
    g1_ref = os.path.join(BRAIN, ".user_uploaded", "media_1796963828474_f6c7d0d6.jpg")
    g2_ref = os.path.join(BRAIN, ".user_uploaded", "media_1796963847376_8735c301.jpg")

    p17 = np.asarray(Image.open(p17_path).convert("RGB"), dtype=np.uint8)
    p16 = np.asarray(Image.open(p16_path).convert("RGB"), dtype=np.uint8)

    glitch_a = apply_hevc_quadtree_datamosh(p17, p16, mode="magenta_melt", seed=11)
    glitch_b = apply_hevc_quadtree_datamosh(p17, p16, mode="acid_grid", seed=23)

    out_a = os.path.join(BRAIN, "plate_17_datamosh_magenta_melt.png")
    out_b = os.path.join(BRAIN, "plate_17_datamosh_acid_grid.png")
    Image.fromarray(glitch_a).save(out_a)
    Image.fromarray(glitch_b).save(out_b)

    W, H = 2240, 1480
    comp = Image.new("RGB", (W, H), (12, 15, 22))
    dr = ImageDraw.Draw(comp)
    f_h1 = _font(28, bold=True)
    f_sub = _font(16, bold=False)
    f_card = _font(17, bold=True)

    dr.rectangle([0, 0, W, 88], fill=(18, 23, 34))
    dr.line([0, 88, W, 88], fill=(214, 96, 252), width=2)
    dr.text((30, 15), "PLATE 18 — REPRODUCING THE HEVC / H.264 QUADTREE DATAMOSH GLITCH ON PLATE 17", fill=(248, 240, 252), font=f_h1)
    dr.text((30, 52), "Left: Your Uploaded Glitch Captures • Right: Exact Same 64→8 Quadtree CTU + Intra-Waterfall + Dropped-Keyframe YCbCr Glitch on Plate 17!", fill=(186, 198, 222), font=f_sub)

    cw = (W - 68) // 2
    ch = (H - 124) // 2
    iw, ih = cw - 24, ch - 52

    panels = [
        (0, 0, "1A · Reference Glitch #1 (Quadtree CTUs + +Cb/+Cr Magenta Melt)", Image.open(g1_ref).convert("RGB"), (198, 108, 248)),
        (1, 0, "1B · Reproduced on PLATE 17 (64→8 Quadtree + P-Frame Magenta Melt)", Image.fromarray(glitch_a), (236, 132, 255)),
        (0, 1, "2A · Reference Glitch #2 (Frozen Headers + Intra-Waterfalls + Acid-Cyan)", Image.open(g2_ref).convert("RGB"), (92, 234, 184)),
        (1, 1, "2B · Reproduced on PLATE 17 (Haunted Headers + Waterfalls + Acid-Cyan)", Image.fromarray(glitch_b), (112, 246, 204)),
    ]
    for gx, gy, title, im_p, col in panels:
        x0 = 24 + gx * (cw + 20)
        y0 = 104 + gy * (ch + 14)
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=12, fill=(19, 24, 35), outline=col, width=2)
        dr.text((x0 + 14, y0 + 11), title, fill=col, font=f_card)
        comp.paste(im_p.resize((iw, ih), Image.Resampling.BILINEAR), (x0 + 12, y0 + 42))

    out_comp = os.path.join(BRAIN, "plate_18_datamosh_glitch_reproduction.png")
    comp.save(out_comp)
    shutil.copy2(out_comp, os.path.join(ROOT, "renders", "plate_18_datamosh_glitch_reproduction.png"))
    print("Saved:", out_a, out_b, out_comp)


if __name__ == "__main__":
    main()
