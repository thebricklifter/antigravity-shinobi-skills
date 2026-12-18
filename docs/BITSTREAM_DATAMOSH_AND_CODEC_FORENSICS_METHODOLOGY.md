# Bitstream Video-Codec Datamoshing & Pixel Forensics Methodology

> **Quantitative Forensics Distinguishing `H.264 / HEVC / MPEG-4` Bitstream Corruption from Reverse-Diffusion VAE Divergence, Plain-English Mental Model, and Genuine `PyAV / libavcodec` Compressed `P-Frame` Packet Compounding**
>
> **Associated Antigravity Skill & Codebase:**
> - [`.agents/skills/datamosh-glitch/`](../.agents/skills/datamosh-glitch/SKILL.md) — Reusable `datamosh_cli.py` (`PyAV / libavcodec` C encoder/decoder progressive `.mp4` / `.gif` / filmstrip / inline HTML5 player) & `quadtree_still_cli.py` (`HEVC 64→8` Quadtree CTU + Intra-Waterfall stills).
> - [`examples/neo-masonry-stereotomy/cad/reproduce_datamosh_plate17.py`](../examples/neo-masonry-stereotomy/cad/reproduce_datamosh_plate17.py) & [`examples/neo-masonry-stereotomy/studio/plate_17_datamosh_simulator.html`](../examples/neo-masonry-stereotomy/studio/plate_17_datamosh_simulator.html).

---

## 1. Forensic Question: Video-Codec Bitstream Error vs. Reverse-Diffusion Divergence

When an image or video render suddenly explodes into neon-magenta/acid-cyan tiles, vertical barcode drips, and ghosted headers, a natural question arises: **did a neural diffusion / VAE image generator diverge, or did a compressed video codec (`H.264 / HEVC / MPEG-4`) suffer a dropped keyframe or corrupted slice?**

Quantitative pixel-grid derivative profiling and 2D spatial FFT analysis across our captured glitch specimens ([`plate_20_forensic_macro_proof.png`](../examples/neo-masonry-stereotomy/docs/plate_20_forensic_macro_proof.png)) establish five hard mathematical discriminants:

| Forensic Discriminant | Measured Value in Captured Glitches | Block-Transform Video Codec (`H.264 / HEVC / MPEG-4`) | Reverse-Diffusion / Neural VAE Decoder |
| :--- | :--- | :--- | :--- |
| **1. `0 mod 16` & `0 mod 32` Hard Cliff Energy** | **`1.944×`** Y-jump & **`1.852×`** X-jump strictly on `16 px` / `32 px` boundaries (`0 px` transition width) | Native `16×16` macroblocks & `64→32→16→8` HEVC Coding Tree Units (`CTU`s) | **Impossible:** 4 stacked `3×3` Conv2D upsamplers blur any latent jump across an `8–24 px` receptive field |
| **2. Pixel-Exact Surviving Glyphs + Double UI Ghosting** | Crisp PIL bitmap glyphs (`① MOLD #2 EXPLODED`) intact at top while a second 3-column grid ghosts underneath | Static `SKIP (dx=0, dy=0)` macroblocks stay frozen in the reference frame when a subsequent `I-frame` drops | **Impossible:** Diverging diffusion latents corrupt high-frequency text globally into ”AI gibberish” |
| **3. `1-Pixel` Vertical Barcode Waterfalls** | Exact `0.0` vertical derivative across `32×32` / `64×64` blocks extruded straight down from dark strokes | `HEVC Mode 26 / H.264 Mode 0` **Vertical Intra-Prediction** (`Y[y, x] = Y[y0-1, x]`) when AC residuals drop | **Impossible:** Isotropic Gaussian noise + 2D convolutions cannot copy a 1-pixel row downward for 64 rows |
| **4. Orthogonal `4×4` & `8×8` Checkerboards** | Spatial FFT spikes at `4.0 px` & `2.0 px` ($\cos(7\pi x/8)\cos(7\pi y/8)$) | Single corrupted high-frequency `DCT / DST` transform coefficient | **Impossible:** Continuous neural activations lack discrete orthogonal cosine basis tiles |
| **5. Decoupled Luma (`Y`) vs. Chroma (`Cb, Cr`)** | Crisp black/white strokes paired with `Cr = 113.2` (acid-cyan) or `Cb = 142.4, Cr = 140.6` (neon-magenta) | `YCbCr 4:2:0` stores full-res brightness (`Y`) separately from half-res signed `Cb/Cr` color-difference planes | VAEs decode coupled 3-channel `RGB` tensors simultaneously |

![300% Nearest-Neighbor Forensic Macro Proof](../examples/neo-masonry-stereotomy/docs/plate_20_forensic_macro_proof.png)

> [!NOTE]
> **Nuance on AI Video Pipelines:** Even when a clip originates from an AI video tool (e.g., first-frame-to-video animation of a CAD proof plate), the streamed or saved `.mp4` is encoded via `H.264 / HEVC`. The artifact occurs inside that **compressed video-codec bitstream layer** when an `IDR` keyframe or slice desynchronizes—explaining why the pre-existing `PIL` header text survives pixel-for-pixel!

---

## 2. Plain-English Layman's Explanation ("Painting on Transparency Sheets")

1. **Keyframes (`I-Frames`) Paint a Fresh Canvas:** Every few seconds, a video stream sends one complete photograph (`Keyframe`).
2. **Delta Frames (`P-Frames`) Only Send `16×16` Cut-and-Slide Notes:** For the next ~100 frames, the codec saves 95% of bandwidth by sending tiny instructions per square: *"Leave the top title bar frozen (`SKIP`), grab that `16×16` square in the middle, slide it `5 px` down-left, and add `-4` to Red-Difference (`Cr`)."*
3. **Black-and-White Shapes Are Stored Separately from Color Tint (`YCbCr 4:2:0`):** Brightness (`Y`) is full resolution; Blue-tint (`Cb`) and Red-tint (`Cr`) are stored separately at quarter area.
4. **What Goes Wrong in a Datamosh:** When a fresh **Keyframe is dropped** (or a single `P-frame`'s motion/color note is duplicated dozens of times in a row), the video player blindly applies those *"cut, slide, and add cyan"* instructions onto the wrong picture over and over. Unmoving top headers stay frozen like ghosts, moving regions shear into blocky staircases and vertical paint waterfalls, and the signed color math overflows into **electric cyan (`-Cr`)** or **radioactive magenta (`+Cb / +Cr`)**.

---

## 3. Genuine Bitstream Packet Surgery (`PyAV / libavcodec`)

To reproduce the **exact class of codec error** rather than faking it with superficial RGB overlays, [`datamosh_cli.py`](../.agents/skills/datamosh-glitch/scripts/datamosh_cli.py) operates directly on compressed binary `av.Packet` byte buffers in `FFmpeg / libavcodec`:

![Plate 19 — 6-Stage Real libavcodec Progressive Acid-Cyan Bitstream Filmstrip on Plate 17](../examples/neo-masonry-stereotomy/docs/plate_19_progressive_acid_cyan_filmstrip.png)

### 3.1 Three Critical Bitstream Engineering Laws Discovered During Calibration
1. **`MPEG-4 Part 2` (`mpeg4`) vs. `HEVC` Picture Order Count (`POC`) Rejection:**
   - In `HEVC (libx265)`, every slice header embeds a `Picture Order Count (POC)`. Feeding `72` copies of the identical compressed `POC=1` packet into `libavcodec`'s `hevc` decoder causes the decoder to discard `70` duplicates as redundant re-transmissions. `MPEG-4 Part 2` (`mpeg4`, the classic hardware datamosh codec) has no duplicate-POC rejection and compounds **all `72/72` repeated Inter `P-frame` packets** smoothly (`105` total frames in [`plate_17_acid_cyan_datamosh.mp4`](../examples/neo-masonry-stereotomy/docs/plate_17_acid_cyan_datamosh.mp4)).
2. **Pure Inter `P-Frame` Encoding (`0%` Intra Macroblock Refresh):**
   - If the delta between Frame `0` and Frame `1` is too large, the encoder marks changed tiles as **Intra (`I-macroblocks`)**, which overwrite the canvas instead of melting it. Encoding `3` small-delta (`~3–5 px` rotational/shear + subtle `-Cr` or `+Cb/+Cr` residual) frames with `gop_size=600, max_b_frames=0` forces `100%` Inter-predicted motion vectors + quantized DCT residuals while emitting `SKIP (0,0)` blocks on static top headers.
3. **Why Random `I-Frame` CABAC Byte-Flips Produce Solid `(0, 135, 0)` Green:**
   - Flipping random entropy-coded bytes inside Frame `0`'s `I-frame` causes `libavcodec` error concealment to abort the remaining slice onto a zeroed `Y=0, Cb=0, Cr=0` buffer—which converts in `YCbCr -> RGB` to solid `(0, 135, 0)` dark green. Preserving Frame `0`'s `I-frame` intact and surgically duplicating/splicing **Inter `P-frame` packets** (`pkt_bytes`) produces full-frame organic macroblock bloom with zero green-screen abort.

![Plate 18 — Reference Captures vs. High-Res HEVC 64->8 Quadtree + Intra-Waterfall Reproductions on Plate 17](../examples/neo-masonry-stereotomy/docs/plate_18_datamosh_glitch_reproduction.png)

---

## 4. Reproducible CLI Commands (`datamosh-glitch`)

```bash
# 1. Render a 105-frame (24 fps) progressive clean -> Acid-Cyan bitstream-datamoshed MP4, GIF & 6-stage filmstrip
python3 .agents/skills/datamosh-glitch/scripts/datamosh_cli.py progressive-anim \
  --input examples/neo-masonry-stereotomy/docs/plate_17_heart_exterior_interior_and_shadow_cage.png \
  --preset acid-cyan \
  --codec mpeg4 \
  --fps 24 \
  --hold-frames 18 \
  --mosh-frames 72 \
  --out-mp4 /tmp/plate_17_acid_cyan_datamosh.mp4 \
  --out-gif /tmp/plate_17_acid_cyan_datamosh.gif \
  --out-filmstrip /tmp/plate_19_filmstrip.png \
  --output /tmp/datamosh_report.json

# 2. Render high-resolution HEVC 64->8 Quadtree CTU + Intra-Prediction Waterfall print stills
python3 .agents/skills/datamosh-glitch/scripts/quadtree_still_cli.py \
  --input examples/neo-masonry-stereotomy/docs/plate_17_heart_exterior_interior_and_shadow_cage.png \
  --preset acid-cyan \
  --out-png /tmp/plate_17_acid_grid_still.png
```
