# Video-Codec Datamosh Mechanics & Forensic Identification Guide

## 1. Plain-English Explanation ("The Flipbook Shortcut Gone Wrong")

Video streams stay compact by sending **one full photograph ("Keyframe" / `I-Frame`)** every couple of seconds, followed by dozens of tiny **"move-and-tint recipes" ("Predicted Frames" / `P-Frames`)** that instruct the player: *"take that `16×16` square already on screen, slide it 8 pixels sideways, and nudge its tint."*

When a **Keyframe gets dropped** (or when `P-frame` packets are duplicated in transit), the video player keeps an **old picture stuck on screen** and applies the new motion-and-color recipes onto the wrong pixels:

1. **Frozen "Haunted" Headers (`SKIP` Macroblocks):** Static UI headers and panel borders have `(0, 0)` motion, so the codec skips updating them—leaving crisp titles frozen at the top while moving 3D objects underneath tear the old image apart.
2. **Giant Smooth Tiles Next to Crunchy `8×8` Edges (Quadtrees):** Modern codecs (`HEVC / H.265`) partition each `64×64` Coding Tree Unit (`CTU`) recursively (`64 → 32 → 16 → 8`). Flat regions collapse into big smooth pastel squares, while high-contrast silhouettes split down to tiny `8×8` DCT transform blocks.
3. **Vertical "Barcode Waterfalls" (Intra-Prediction):** When AC detail bits are lost in a block, the decoder conceals the gap by taking the `1-pixel` bottom row of the neighbor block above and extruding it straight downward across `32` or `64` rows.
4. **Why It Always Turns Neon Magenta or Acid Emerald (`YCbCr 4:2:0`):** Video codecs store **Brightness (`Y`)** separately from **Blue-Yellow (`Cb`)** and **Red-Cyan (`Cr`)** color-difference channels (`128` = neutral grey):
   - **`+Cb / +Cr` overflow (`> 140`):** Floods blocks with **electric magenta & violet**.
   - **`-Cr` underflow (`< 115`):** Subtracts red, flooding blocks with **radioactive emerald green, chartreuse, and electric cyan**.

---

## 2. Forensic Proof: Video Codec Glitch vs. Reverse-Diffusion AI Divergence

How to prove mathematically whether a glitched image came from a **block-transform video codec (`H.264 / HEVC / MPEG-4`)** vs. **reverse diffusion (`Stable Diffusion / Imagen / Flux / DiT`) going awry**:

| Forensic Signal | Block-Transform Video Codec (`H.264 / HEVC`) | Reverse-Diffusion / VAE Failure |
| :--- | :--- | :--- |
| **Pixel Step Periodicity (`0 mod 16`, `0 mod 32`)** | **`1.8×–2.0×` sharp `0-pixel` cliff jumps** strictly on `x, y ∈ {15, 31, 47, 63...}` (non-overlapping block transforms when slice/deblocking breaks). | **Smoothly blurred (`1.00×–1.05×`):** Stacked `3×3` Conv2D upsampling layers in the VAE decoder smear every latent boundary across `8–24` pixels. |
| **Typography & Straight Borders** | Preserves **pixel-exact crisp bitmap/UI glyphs** in untouched `SKIP` rows (`dx=0, dy=0`) right above melted macroblocks, or ghosts two distinct UI frames on top of each other. | Hallucinates warped, melted, non-ASCII strokes everywhere; never preserves pixel-exact monospace strings next to rectilinear step cliffs. |
| **`1-Pixel` Directional Extrusions** | Exact axis-aligned `0°` horizontal & `90°` vertical `1-px`-wide ribbon waterfalls (`HEVC Intra Mode 10 & Mode 26`). | Never occurs; convolutional kernels are continuous and multi-directional. |
| **`4×4` / `8×8` Checkerboard Basis** | Exact orthogonal `cos((2x+1)uπ/16)` DCT checkerboard harmonics inside corrupted Transform Units. | Organic sponge, houndstooth, or isotropic high-CFG color-burn blobs. |
