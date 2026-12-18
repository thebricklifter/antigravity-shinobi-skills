#!/usr/bin/env python3
"""
quadtree_still_cli.py — Standalone CLI for High-Resolution HEVC 64->8 Quadtree + Intra-Waterfall Stills.

Produces crisp print/report stills combining:
  1. 16x16 / 32x32 Inter P-frame motion-vector displacement,
  2. Recursive 64x64 -> 32x32 -> 16x16 -> 8x8 HEVC Coding Tree Unit (CTU) partitioning,
  3. Authentic HEVC Intra-Prediction corruption (DC/Planar squares, Vertical barcode waterfalls,
     Horizontal edge streaks),
  4. YCbCr 4:2:0 signed chroma overflow (Acid-Grid/Cyan or Magenta-Melt) + 8x8 libjpeg DCT harmonics.
"""
import argparse
import io
import os
import numpy as np
from PIL import Image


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


def jpeg_8x8_dct_crunch(rgb_u8: np.ndarray, quality: int = 10) -> np.ndarray:
    buf = io.BytesIO()
    Image.fromarray(rgb_u8).save(buf, format="JPEG", quality=quality, subsampling=2)
    buf.seek(0)
    return np.asarray(Image.open(buf).convert("RGB"), dtype=np.uint8)


def apply_hevc_quadtree_datamosh(
    anchor_rgb: np.ndarray,
    donor_rgb: np.ndarray,
    mode: str = "acid_grid",
    seed: int = 23,
) -> np.ndarray:
    rng = np.random.default_rng(seed)
    h_orig, w_orig, _ = anchor_rgb.shape

    w, h = 960, 576
    base = np.asarray(Image.fromarray(anchor_rgb).resize((w, h), Image.Resampling.LANCZOS), dtype=np.float32)
    donor = np.asarray(Image.fromarray(donor_rgb).resize((w, h), Image.Resampling.LANCZOS), dtype=np.float32)

    if mode == "acid_grid":
        inv = 255.0 - base
        work = np.clip(0.84 * inv + 0.16 * (255.0 - donor), 0, 255).astype(np.uint8)
    else:
        lifted = 255.0 * ((base / 255.0) ** 0.62) * 0.88 + 0.18 * (255.0 - donor)
        work = np.clip(lifted, 0, 255).astype(np.uint8)

    Y, Cb, Cr = rgb_to_ycbcr420(work)
    Yd, _, _ = rgb_to_ycbcr420(donor.astype(np.uint8))

    gy, gx = np.gradient(Y)
    grad_mag = np.hypot(gx, gy)

    n_passes = 8 if mode == "magenta_melt" else 5
    for pf in range(n_passes):
        Yn, Cbn, Crn = Y.copy(), Cb.copy(), Cr.copy()
        bsz = 32 if (pf % 2 == 0) else 16
        for y0 in range(0, h, bsz):
            yn = y0 / float(h)
            if mode == "acid_grid" and yn < 0.095:
                continue
            if mode == "magenta_melt" and yn < 0.055:
                continue
            for x0 in range(0, w, bsz):
                xn = x0 / float(w)
                if mode == "acid_grid":
                    if abs(xn - 0.333) < 0.022 or abs(xn - 0.667) < 0.022 or abs(yn - 0.52) < 0.028:
                        if rng.random() < 0.82:
                            continue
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

    cy_grid, cx_grid = np.mgrid[0:h // 2, 0:w // 2]
    cyn = cy_grid / float(h // 2)
    cxn = cx_grid / float(w // 2)

    if mode == "magenta_melt":
        hdr_mask = np.clip((cyn - 0.06) / 0.08, 0.25, 1.0)
        cb_shift = (18.0 + 16.0 * np.sin(cxn * 4.2 - cyn * 2.5) + 10.0 * np.cos(cyn * 5.0)) * hdr_mask
        cr_shift = (16.0 + 18.0 * np.sin(cxn * 3.1 + cyn * 2.2 - 0.7)) * hdr_mask
        ll_zone = np.exp(-((cxn - 0.16) ** 2 / 0.035 + (cyn - 0.78) ** 2 / 0.045))
        cb_shift += 26.0 * ll_zone
        cr_shift -= 36.0 * ll_zone
        yl_zone = np.exp(-((cxn - 0.46) ** 2 / 0.006 + (cyn - 0.60) ** 2 / 0.008))
        cb_shift -= 58.0 * yl_zone
        cr_shift += 22.0 * yl_zone
        Y += np.repeat(
            np.repeat(32.0 * ll_zone + 28.0 * np.exp(-((cxn - 0.12) ** 2 / 0.04 + (cyn - 0.25) ** 2 / 0.04)), 2, axis=0),
            2,
            axis=1,
        )
        Cb = np.clip(Cb + cb_shift, 18, 242)
        Cr = np.clip(Cr + cr_shift, 18, 242)
    else:
        hdr_mask = np.clip((cyn - 0.08) / 0.05, 0.0, 1.0)
        cb_shift = (14.0 * np.sin(cxn * 4.8 - 1.2) + 12.0 * np.cos(cyn * 3.6 + cxn * 2.0)) * hdr_mask
        cr_shift = (-19.0 - 16.0 * np.sin(cyn * 3.2 + cxn * 2.4)) * hdr_mask
        bc_zone = np.exp(-((cxn - 0.48) ** 2 / 0.015 + (cyn - 0.80) ** 2 / 0.022))
        cb_shift -= 44.0 * bc_zone
        cr_shift += 24.0 * bc_zone
        br_zone = np.exp(-((cxn - 0.82) ** 2 / 0.025 + (cyn - 0.76) ** 2 / 0.035))
        cb_shift += 32.0 * br_zone
        cr_shift -= 28.0 * br_zone
        tc_zone = np.exp(-((cxn - 0.48) ** 2 / 0.018 + (cyn - 0.24) ** 2 / 0.020))
        cb_shift += 22.0 * tc_zone
        cr_shift += 32.0 * tc_zone
        Cb = np.clip(Cb + cb_shift, 16, 240)
        Cr = np.clip(Cr + cr_shift, 16, 240)

    def corrupt_ctu(x0: int, y0: int, size: int):
        yn = y0 / float(h)
        if mode == "acid_grid" and yn < 0.075:
            return
        if mode == "magenta_melt" and yn < 0.035 and rng.random() < 0.7:
            return

        patch_grad = float(grad_mag[y0:y0 + size, x0:x0 + size].mean())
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

        if size == 8:
            sub = Y[y0:y0 + 8, x0:x0 + 8]
            mean_v = float(sub.mean())
            Y[y0:y0 + 8, x0:x0 + 8] = np.clip(mean_v + (sub - mean_v) * 1.45, 0, 255)
            return

        r_mode = rng.random()
        csz = size // 2
        cx0, cy0 = x0 // 2, y0 // 2

        if r_mode < 0.56:
            tl_y = float(Y[y0:y0 + size, x0:x0 + size].mean())
            gy_l, gx_l = np.mgrid[0:size, 0:size] / float(size)
            slope_x = float(Y[y0:y0 + size, min(w - 1, x0 + size - 1)].mean() - Y[y0:y0 + size, x0].mean()) * 0.25
            slope_y = float(Y[min(h - 1, y0 + size - 1), x0:x0 + size].mean() - Y[y0, x0:x0 + size].mean()) * 0.25
            Y[y0:y0 + size, x0:x0 + size] = np.clip(tl_y + (gx_l - 0.5) * slope_x + (gy_l - 0.5) * slope_y, 4, 252)
            Cb[cy0:cy0 + csz, cx0:cx0 + csz] = float(Cb[cy0:cy0 + csz, cx0:cx0 + csz].mean())
            Cr[cy0:cy0 + csz, cx0:cx0 + csz] = float(Cr[cy0:cy0 + csz, cx0:cx0 + csz].mean())
        elif r_mode < 0.80 and y0 >= 2:
            top_row = Y[y0 - 1:y0, x0:x0 + size]
            Y[y0:y0 + size, x0:x0 + size] = np.repeat(top_row, size, axis=0)
            Cb[cy0:cy0 + csz, cx0:cx0 + csz] = np.repeat(Cb[max(0, cy0 - 1):max(1, cy0), cx0:cx0 + csz], csz, axis=0)
            Cr[cy0:cy0 + csz, cx0:cx0 + csz] = np.repeat(Cr[max(0, cy0 - 1):max(1, cy0), cx0:cx0 + csz], csz, axis=0)
        elif x0 >= 2:
            left_col = Y[y0:y0 + size, x0 - 1:x0]
            Y[y0:y0 + size, x0:x0 + size] = np.repeat(left_col, size, axis=1)
            Cb[cy0:cy0 + csz, cx0:cx0 + csz] = np.repeat(Cb[cy0:cy0 + csz, max(0, cx0 - 1):max(1, cx0)], csz, axis=1)
            Cr[cy0:cy0 + csz, cx0:cx0 + csz] = np.repeat(Cr[cy0:cy0 + csz, max(0, cx0 - 1):max(1, cx0)], csz, axis=1)

    for y_ctu in range(0, h, 64):
        for x_ctu in range(0, w, 64):
            corrupt_ctu(x_ctu, y_ctu, 64)

    if mode == "magenta_melt":
        Y = np.clip(122.0 + (Y - 122.0) * 1.52, 0, 255)
        Cb = np.clip(128.0 + (Cb - 128.0) * 1.28, 12, 248)
        Cr = np.clip(128.0 + (Cr - 128.0) * 1.28, 12, 248)
    else:
        Y = np.clip(142.0 + (Y - 142.0) * 1.32, 0, 255)
        Cb = np.clip(128.0 + (Cb - 128.0) * 1.22, 12, 248)
        Cr = np.clip(128.0 + (Cr - 128.0) * 1.22, 12, 248)

    rgb_out = ycbcr420_to_rgb(Y, Cb, Cr)
    rgb_out = jpeg_8x8_dct_crunch(rgb_out, quality=10 if mode == "magenta_melt" else 13)
    return np.asarray(Image.fromarray(rgb_out).resize((w_orig, h_orig), Image.Resampling.NEAREST), dtype=np.uint8)


def main():
    ap = argparse.ArgumentParser(description="Standalone High-Resolution HEVC 64->8 Quadtree & Intra-Waterfall Still CLI")
    ap.add_argument("--input", required=True, help="Source PNG/JPG path")
    ap.add_argument("--donor", default=None, help="Optional secondary donor PNG/JPG path")
    ap.add_argument("--preset", choices=["acid-cyan", "magenta-melt"], default="acid-cyan")
    ap.add_argument("--seed", type=int, default=23)
    ap.add_argument("--out-png", required=True, help="Output PNG path")
    args = ap.parse_args()

    src = np.asarray(Image.open(args.input).convert("RGB"), dtype=np.uint8)
    if args.donor and os.path.exists(args.donor):
        don = np.asarray(Image.open(args.donor).convert("RGB"), dtype=np.uint8)
    else:
        don = np.roll(src[:, ::-1, :], src.shape[0] // 3, axis=0)

    mode = "acid_grid" if args.preset == "acid-cyan" else "magenta_melt"
    glitched = apply_hevc_quadtree_datamosh(src, don, mode=mode, seed=args.seed)
    os.makedirs(os.path.dirname(os.path.abspath(args.out_png)), exist_ok=True)
    Image.fromarray(glitched).save(args.out_png)
    print(f"Saved {args.preset} quadtree still -> {args.out_png}")


if __name__ == "__main__":
    main()
