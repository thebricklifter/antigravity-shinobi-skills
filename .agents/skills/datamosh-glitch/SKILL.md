---
name: datamosh-glitch
description: >-
  Applies genuine bitstream-level video-codec datamoshing (MPEG-4 / H.264 / HEVC dropped-keyframe
  splicing and P-frame packet bloom via PyAV/libavcodec) and HEVC 64->8 quadtree + intra-prediction
  waterfall + YCbCr 4:2:0 Acid-Grid/Cyan or Neon-Magenta glitch aesthetics to images, proof plates,
  and videos. Trigger whenever the user asks to "datamosh", apply the "acid grid / cyan glitch",
  "magenta melt glitch", "dropped keyframe effect", or invokes "/datamosh".
---

# Bitstream Datamosh & Codec Glitch Studio (`datamosh-glitch`)

Produces **authentic video-codec bitstream glitches** (`YCbCr 4:2:0` chroma drift, dropped `I-frame` scene collisions, `16×16` / `32×32` / `64×64` macroblock/CTU tearing, vertical/horizontal intra-prediction waterfalls, and haunted static UI headers) on any image, proof plate, or video clip—without superficial RGB color overlays.

## Dependencies

- Python 3.9+ with `av` (`PyAV` / `libavcodec` C encoders & decoders), `numpy`, and `Pillow` (`PIL`).
- Scripts live inside `<SKILL_DIR>/scripts/` (`~/.gemini/config/skills/datamosh-glitch/scripts/` globally, or `.agents/skills/datamosh-glitch/scripts/` in workspace).
- Companion skills:
  - `generative_ui`: When embedding the generated `--out-player-html` interactive `<video>` scrubber inline via `<agent-embed>`.
  - `desktop-export`: When exporting finished `.mp4` / `.gif` / `.png` glitch deliverables to `~/Desktop/`.

## Quick Start

### 1. Progressive Clean → Datamoshed Animation (`.mp4` + `.gif` + Filmstrip + Inline Player)

Runs real `PyAV / libavcodec` (`mpeg4` C encoder/decoder) P-frame packet compounding: holds the clean anchor image for `--hold-frames`, then feeds repeated small-delta Inter `P-frame` packets directly into `libavcodec`'s C decoder so motion vectors and `YCbCr 4:2:0` residuals organically compound from `0% → 100%` while `SKIP` blocks keep top titles & grid borders frozen in place:

```bash
python3 .agents/skills/datamosh-glitch/scripts/datamosh_cli.py progressive-anim \
  --input /path/to/source_plate.png \
  --preset acid-cyan \
  --codec mpeg4 \
  --fps 24 \
  --hold-frames 18 \
  --mosh-frames 72 \
  --out-mp4 /path/to/output_datamosh.mp4 \
  --out-gif /path/to/output_datamosh.gif \
  --out-filmstrip /path/to/output_filmstrip_6stage.png \
  --out-player-html /path/to/inline_player.html \
  --output /tmp/datamosh_report.json
```

- **Presets (`--preset`):**
  - `acid-cyan`: Radioactive emerald green, electric cyan, and bottom-center chartreuse-gold `YCbCr` `-Cr` bloom with haunted top headers.
  - `magenta-melt`: Electric magenta, plum, violet, and cobalt-blue `+Cb / +Cr` overflow with blown pastel highlights.
- **Scene-Collision Mode (`--donor`):** Pass `--donor /path/to/second_image.png` to perform a two-clip dropped-`I-frame` splice (encoding Clip B's motion & chroma onto Clip A's reference buffer).

### 2. High-Resolution HEVC `64→8` Quadtree + Intra-Waterfall Still (`.png`)

For crisp print/report stills combining `16×16` P-frame motion displacement, recursive `64×64 → 32×32 → 16×16 → 8×8` HEVC Coding Tree Unit (CTU) partitioning, vertical/horizontal intra-prediction barcode waterfalls, and `8×8` libjpeg DCT quantization harmonics:

```bash
python3 .agents/skills/datamosh-glitch/scripts/quadtree_still_cli.py \
  --input /path/to/source_plate.png \
  --preset acid-cyan \
  --out-png /path/to/output_quadtree_still.png
```

## Validation & Visual QA Protocol

1. **Verify Real Bitstream Frame Count:** Check `--output <report.json>` to confirm `total_output_frames == clean_intro_frames + compounded_p_packets + 15` (NOTE: always use `--codec mpeg4` for identical-packet P-frame repeat bloom; `hevc` rejects duplicate Picture Order Counts unless encoding sequential frames).
2. **Inspect the 6-Stage Filmstrip via `read_file`:** Always render `--out-filmstrip` and inspect it visually with `read_file` to verify:
   - Stage 1 (`t = 0.0s`) is 100% crisp and uncorrupted,
   - Top header bars / grid dividers remain frozen as haunted `SKIP` blocks, and
   - Stages 2–6 progress smoothly from subtle cyan/magenta fringe to full macroblock waterfall melt.
3. **Inline Chat Playback (`generative_ui`):** Register `--out-player-html` inside `<appDataDir>/brain/<conversation-id>/` via `write_file` / `edit_file` WITH `ArtifactMetadata: {UserFacing: true, RequestFeedback: false}`, verify syntax, and embed with `<agent-embed src="file:///..."></agent-embed>`.

## Forensic & Layman Reference

See [CODEC_GLITCH_MECHANICS.md](./references/CODEC_GLITCH_MECHANICS.md) when explaining how video-codec datamoshing works in plain English or proving why an artifact came from a block-transform video codec (`H.264 / HEVC / MPEG-4`) rather than reverse-diffusion VAE divergence.
