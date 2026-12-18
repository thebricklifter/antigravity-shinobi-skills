#!/usr/bin/env python3
"""
Builds the Universal 30-Block York Minster V7 Virtual Medieval LEGO Builder (V8 Window Grammar Edition):
  1. Visual 30-Piece Library with auto-rendered 3D isometric stone portraits + port rings.
  2. All 6 Photo-Matched York Minster Window Reconstructions (Photos 1–7) + Vault & Buttress presets,
     each built 100% out of individually clickable, rotatable, deletable V7 LEGO blocks.
  3. Live Parametric Window Synthesizer (`Lights: 2..9`, `Tiers: 1..4`, `Transoms: 0..2`,
     `Grammar: Lancets | Geometrical Wheels | Heart Curvilinear | Perpendicular Grid | Spoked Rose`)
     that compiles custom Gothic windows directly into editable LEGO bricks on the table!
  4. Backlit Medieval Stained-Glass Toggle (`🎨 Glass` / `G` key) + X-Ray Joinery (`🔬 X-Ray` / `X` key)
     + Exact 3D Möller-Trumbore Raycast Eraser (`🗑 Eraser` / `D` / `Right-Click`).
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CATALOG_JSON = os.path.join(HERE, "york_minster_lego_catalog.json")
LOCAL_STUDIO_HTML = os.path.join(ROOT, "studio", "york_minster_lego_builder_3d.html")
BRAIN_DIR = os.environ.get("ARTIFACT_OUT_DIR", "")
SCRATCH_STANDALONE = os.path.join(BRAIN_DIR, "scratch", "york_minster_lego_builder_staged.html")
SCRATCH_INLINE = os.path.join(BRAIN_DIR, "scratch", "york_lego_inline_staged.html")

STANDALONE_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>York Minster V7 Universal Window &amp; Cathedral LEGO Builder (30-Block Kit)</title>
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
</head>
<body class="bg-[var(--background)] text-[var(--foreground)] antialiased m-0 p-3 select-none">
  <div class="max-w-[1680px] mx-auto space-y-2.5">
    <!-- Top Command Header -->
    <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl px-3.5 py-2.5 flex flex-wrap items-center justify-between gap-2">
      <div class="flex items-center gap-3 min-w-0">
        <span class="px-2 py-0.5 rounded-md text-xs font-semibold bg-amber-500/20 text-amber-500 border border-amber-500/30">30-STONE V7 GRAMMAR</span>
        <div class="min-w-0">
          <div class="text-sm font-semibold truncate">York Minster Universal Window &amp; Cathedral LEGO Builder</div>
          <div class="text-xs text-[var(--muted-foreground)] truncate">Load any of the 7 York Minster Windows or synthesize custom ones • <kbd class="px-1 rounded border border-[var(--border)]">D</kbd> / <kbd class="px-1 rounded border border-[var(--border)]">Right-Click</kbd> Delete • <kbd class="px-1 rounded border border-[var(--border)]">R</kbd> Rotate • <kbd class="px-1 rounded border border-[var(--border)]">G</kbd> Stained Glass • <kbd class="px-1 rounded border border-[var(--border)]">X</kbd> X-Ray</div>
        </div>
      </div>
      <div class="flex flex-wrap items-center gap-1.5 text-xs">
        <select id="presetSelect" class="bg-[var(--background)] text-[var(--foreground)] border border-[var(--border)] rounded-lg px-2.5 py-1.5 text-xs font-medium">
          <option value="window_1_7_heart_of_yorkshire">Photos 1 &amp; 7 · Great West Window ('Heart of Yorkshire', 8-Light)</option>
          <option value="window_2_three_light_geometrical">Photo 2 · 3-Light Geometrical-Heraldic Nave Window</option>
          <option value="window_3_chapter_house_5light">Photo 3 · Chapter House 5-Light Trio-of-Wheels</option>
          <option value="window_4_great_east_perpendicular">Photo 4 · Great East Window (9-Light Perpendicular Grid)</option>
          <option value="window_5_five_sisters_lancets">Photo 5 · The Five Sisters (5 Towering Lancets + Clerestory)</option>
          <option value="window_6_south_transept_rose">Photo 6 · South Transept 12-Spoke Rose Window + Lancets</option>
          <option value="gothic_3d_cage_pavilion">3D Cage · 4-Wall Glazed Ribbed-Vault Pavilion &amp; Lantern</option>
          <option value="chapter_house_vault">3D Vault · Chapter House 5-Way Ribbed Vault Bay</option>
          <option value="flying_buttress_gargoyle">3D Buttress · Nave Arcade, 45° Flying Buttress &amp; Gargoyle</option>
          <option value="blank_table">Blank Mason's Table — Build From Scratch (0 Stones)</option>
          <option value="empty_plinth">Starter Table (1 Center Plinth)</option>
        </select>
        <button id="btnAutofit" class="px-2.5 py-1.5 rounded-lg border border-emerald-500/40 bg-emerald-500/15 text-emerald-400 font-semibold transition">✨ Autofit: On (A)</button>
        <button id="btnDeleteMode" class="px-3 py-1.5 rounded-lg border border-[var(--border)] hover:bg-[var(--secondary)] font-semibold transition">🗑 Eraser: Off (D)</button>
        <button id="btnGlass" class="px-2.5 py-1.5 rounded-lg border border-sky-500/40 bg-sky-500/15 text-sky-400 font-medium">🎨 Glass: On (G)</button>
        <button id="btnLightMode" class="px-2.5 py-1.5 rounded-lg border border-amber-500/40 bg-amber-500/15 text-amber-400 font-medium" title="Cycle Lighting Atmosphere (L)">🕯 Light: Cathedral (L)</button>
        <button id="btnXray" class="px-2.5 py-1.5 rounded-lg border border-[var(--border)] hover:bg-[var(--secondary)] font-medium">🔬 X-Ray: Off</button>
        <button id="btnUndo" class="px-2.5 py-1.5 rounded-lg border border-[var(--border)] hover:bg-[var(--secondary)] font-medium">↶ Undo</button>
        <button id="btnRedo" class="px-2.5 py-1.5 rounded-lg border border-[var(--border)] hover:bg-[var(--secondary)] font-medium">↷ Redo</button>
        <button id="btnExport" class="px-2.5 py-1.5 rounded-lg border border-[var(--border)] hover:bg-[var(--secondary)] font-medium">⬇ Export JSON</button>
      </div>
    </div>

    <!-- Parametric Custom Window Synthesizer Strip -->
    <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl px-3.5 py-2 flex flex-wrap items-center justify-between gap-2 text-xs">
      <div class="flex flex-wrap items-center gap-2.5">
        <span class="font-bold text-amber-500">⚡ Custom Gothic Window Compiler:</span>
        <label class="flex items-center gap-1.5">
          <span class="text-[var(--muted-foreground)]">Grammar</span>
          <select id="genStyle" class="bg-[var(--background)] border border-[var(--border)] rounded px-2 py-1 font-medium">
            <option value="curvilinear">Curvilinear ('Heart' &amp; Mouchettes)</option>
            <option value="geometrical">Geometrical (6-Foil &amp; Lozenge Oculi)</option>
            <option value="perpendicular">Perpendicular (Transoms &amp; Panel Grid)</option>
            <option value="lancet">Early English Stepped Lancets</option>
            <option value="rose">Radial Spoked Wheel Rose + Lancets</option>
          </select>
        </label>
        <label class="flex items-center gap-1.5">
          <span class="text-[var(--muted-foreground)]">Lights</span>
          <input id="genLights" type="range" min="2" max="9" value="5" class="w-20 accent-amber-500" />
          <span id="genLightsVal" class="font-mono font-bold w-4">5</span>
        </label>
        <label class="flex items-center gap-1.5">
          <span class="text-[var(--muted-foreground)]">Height Tiers</span>
          <input id="genTiers" type="range" min="1" max="4" value="2" class="w-16 accent-amber-500" />
          <span id="genTiersVal" class="font-mono font-bold w-3">2</span>
        </label>
        <label class="flex items-center gap-1.5">
          <span class="text-[var(--muted-foreground)]">Transoms</span>
          <select id="genTransoms" class="bg-[var(--background)] border border-[var(--border)] rounded px-1.5 py-1 font-mono">
            <option value="0">0</option>
            <option value="1">1</option>
            <option value="2">2</option>
          </select>
        </label>
      </div>
      <button id="btnGenerateWindow" class="px-3 py-1.5 rounded-lg bg-amber-500 hover:bg-amber-400 text-black font-semibold">⚡ Generate Editable LEGO Window</button>
    </div>

    <!-- Main 12-Column Builder Workspace -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-3">
      <!-- Left Visual Piece Library: All 30 Converted York Minster System Blocks -->
      <div class="lg:col-span-4 xl:col-span-4 bg-[var(--card)] border border-[var(--border)] rounded-xl p-2.5 flex flex-col gap-2">
        <div class="flex items-center justify-between">
          <span class="text-xs font-bold uppercase tracking-wider text-amber-500">🧱 Piece Library (30 York Minster Stones)</span>
          <span class="text-xs text-[var(--muted-foreground)] font-mono">Click to select</span>
        </div>
        <div class="flex items-center gap-1 overflow-x-auto whitespace-nowrap pb-1.5 border-b border-[var(--card-border)] text-xs" id="familyTabs">
          <button data-fam="all" class="fam-tab px-2 py-1 rounded-md font-semibold bg-amber-500/20 text-amber-500">All (30)</button>
          <button data-fam="window_tracery" class="fam-tab px-2 py-1 rounded-md text-[var(--muted-foreground)] hover:text-[var(--foreground)]">Windows (15)</button>
          <button data-fam="pointed_arches" class="fam-tab px-2 py-1 rounded-md text-[var(--muted-foreground)] hover:text-[var(--foreground)]">Arches &amp; Rose (6)</button>
          <button data-fam="piers_vaults" class="fam-tab px-2 py-1 rounded-md text-[var(--muted-foreground)] hover:text-[var(--foreground)]">Vaults (3)</button>
          <button data-fam="foundations_doors" class="fam-tab px-2 py-1 rounded-md text-[var(--muted-foreground)] hover:text-[var(--foreground)]">Wall/Door (4)</button>
          <button data-fam="buttress_gargoyle" class="fam-tab px-2 py-1 rounded-md text-[var(--muted-foreground)] hover:text-[var(--foreground)]">Buttress (2)</button>
        </div>

        <div id="brickGrid" class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-2 xl:grid-cols-3 gap-1.5 max-h-[410px] overflow-y-auto pr-0.5"></div>

        <!-- Active Selected Piece Inspector -->
        <div class="border-t border-[var(--card-border)] pt-2 space-y-1.5 text-xs">
          <div class="flex items-center gap-2.5">
            <img id="selThumbImg" alt="" class="w-14 h-11 rounded-lg border border-[var(--border)] bg-black/30 object-contain shrink-0" />
            <div class="min-w-0 flex-1">
              <div class="flex items-center justify-between gap-1">
                <span id="selCode" class="font-mono font-bold text-amber-500">YM-HRT-MOU</span>
                <span id="selRegime" class="px-1.5 py-0.5 rounded bg-sky-500/15 text-sky-400 font-mono text-xs">Ø1/4" V-Joggle</span>
              </div>
              <div id="selName" class="font-semibold text-[var(--foreground)] truncate">'Heart of Yorkshire' Mouchette Pair</div>
              <div id="selProv" class="text-[var(--muted-foreground)] truncate">Great West Window (1338)</div>
            </div>
          </div>

          <div class="grid grid-cols-2 gap-1.5 pt-0.5">
            <button id="btnRot60" class="px-2 py-1.5 rounded-lg border border-[var(--border)] hover:bg-[var(--secondary)] font-mono font-medium">↻ +60° (R)</button>
            <button id="btnRot90" class="px-2 py-1.5 rounded-lg border border-[var(--border)] hover:bg-[var(--secondary)] font-mono font-medium">↻ +90° (Shift+R)</button>
            <button id="btnFlip180" class="px-2 py-1.5 rounded-lg border border-[var(--border)] hover:bg-[var(--secondary)] font-mono font-medium">⇄ Flip 180°</button>
            <button id="btnCyclePort" class="px-2 py-1.5 rounded-lg border border-[var(--border)] hover:bg-[var(--secondary)] font-mono font-medium">⊙ Port: 1/4 (F)</button>
          </div>
          <div class="flex items-center justify-between text-[var(--muted-foreground)] pt-0.5 font-mono">
            <span id="twistReadout">Twist: 0°</span>
            <span id="srcPortReadout">Via: bot</span>
          </div>
        </div>
      </div>

      <!-- Right 3D WebGL2 Construction Viewport -->
      <div class="lg:col-span-8 xl:col-span-8 flex flex-col gap-2">
        <div class="relative bg-[var(--card)] border border-[var(--border)] rounded-xl overflow-hidden">
          <canvas id="glCanvas" width="1080" height="570" style="width:100%;height:550px;display:block;cursor:crosshair;"></canvas>

          <div class="absolute top-3 left-3 pointer-events-none flex flex-col gap-1.5">
            <div id="snapBadge" class="px-2.5 py-1 rounded-lg text-xs font-mono backdrop-blur-md bg-black/70 text-emerald-300 border border-emerald-500/40">
              Hover an open port ring or ground grid to snap • Right-click any stone to delete
            </div>
          </div>

          <div class="absolute top-3 right-3 flex items-center gap-1 text-xs">
            <button data-cam="front" class="cam-btn px-2 py-1 rounded-md bg-black/60 text-white border border-white/20 hover:bg-black/80">Front Window</button>
            <button data-cam="iso" class="cam-btn px-2 py-1 rounded-md bg-black/60 text-white border border-white/20 hover:bg-black/80">3/4 Perspective</button>
            <button data-cam="top" class="cam-btn px-2 py-1 rounded-md bg-black/60 text-white border border-white/20 hover:bg-black/80">Plan View</button>
            <button id="btnNextBranch" class="px-2 py-1 rounded-md bg-amber-500/85 text-black font-semibold hover:bg-amber-400">⇥ Next Port</button>
          </div>
        </div>

        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl px-3.5 py-2 grid grid-cols-2 sm:grid-cols-5 gap-2 text-xs">
          <div>
            <div class="text-[var(--muted-foreground)]">Placed Stones</div>
            <div id="statBlocks" class="font-mono font-bold text-sm">54 blocks</div>
          </div>
          <div>
            <div class="text-[var(--muted-foreground)]">Cast AR-GFRC Mass</div>
            <div id="statMass" class="font-mono font-bold text-sm">24.8 kg</div>
          </div>
          <div>
            <div class="text-[var(--muted-foreground)]">Solid Torx Locks (0-Pin)</div>
            <div id="statTorx" class="font-mono font-bold text-sm text-amber-500">18 joints</div>
          </div>
          <div>
            <div class="text-[var(--muted-foreground)]">Slender Ø1/4" Tracery Pins</div>
            <div id="statPins" class="font-mono font-bold text-sm text-sky-400">26 pins</div>
          </div>
          <div>
            <div class="text-[var(--muted-foreground)]">Open Branch Ports</div>
            <div id="statOpenPorts" class="font-mono font-bold text-sm text-emerald-400">42 open</div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <script>
  const CATALOG = __CATALOG_JSON__;
  __BUILDER_ENGINE_JS__
  </script>
</body>
</html>
"""

INLINE_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>York Minster V7 Inline 7-Window LEGO Builder</title>
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
</head>
<body class="bg-transparent text-[var(--foreground)] antialiased p-0 m-0 select-none">
  <div class="py-1.5 space-y-1.5 min-w-0">
    <!-- Single Compact Control Row (<= 415px total widget height) -->
    <div class="flex flex-wrap items-center justify-between gap-1 pb-1.5 border-b border-[var(--card-border)] text-xs">
      <div class="flex items-center gap-1 min-w-0">
        <button id="btnToggleDrawer" class="px-2 py-1 rounded-md border border-amber-500/50 bg-amber-500/15 text-amber-500 font-semibold flex items-center gap-1">
          <span>🧱 Pieces (30):</span>
          <span id="inlineActiveLabel" class="font-mono">Heart Mouchettes</span>
          <span>▾</span>
        </button>
        <select id="presetSelect" class="bg-[var(--card)] text-[var(--foreground)] border border-[var(--card-border)] rounded-md px-1.5 py-1 text-xs font-medium max-w-[195px]">
          <option value="window_1_7_heart_of_yorkshire">1&amp;7 · Heart of Yorkshire (8L)</option>
          <option value="window_2_three_light_geometrical">2 · 3-Light Geometrical</option>
          <option value="window_3_chapter_house_5light">3 · Chapter House (5L)</option>
          <option value="window_4_great_east_perpendicular">4 · Great East (9L Perp)</option>
          <option value="window_5_five_sisters_lancets">5 · Five Sisters (5L)</option>
          <option value="window_6_south_transept_rose">6 · South Rose (12-Spoke)</option>
          <option value="gothic_3d_cage_pavilion">🏰 3D Vaulted Cage</option>
          <option value="chapter_house_vault">🏛 5-Way Rib Vault</option>
          <option value="blank_table">🧹 Blank Table (0 pcs)</option>
          <option value="empty_plinth">Starter Plinth (1 pc)</option>
        </select>
      </div>
      <div class="flex items-center gap-1">
        <button id="btnAutofit" class="px-1.5 py-1 rounded-md border border-emerald-500/40 bg-emerald-500/15 text-emerald-400 font-semibold" title="Toggle Smart 3D Autofit (A)">✨ Auto</button>
        <button id="btnDeleteMode" class="px-2 py-1 rounded-md border border-[var(--card-border)] bg-[var(--card)] font-medium">🗑 Eraser</button>
        <button id="btnGlass" class="px-2 py-1 rounded-md border border-sky-500/40 bg-sky-500/15 text-sky-400 font-medium">🎨 Glass</button>
        <button id="btnLightMode" class="px-1.5 py-1 rounded-md border border-amber-500/40 bg-amber-500/15 text-amber-400 font-medium" title="Cycle Lighting (L)">🕯 Light</button>
        <button id="btnRot60" class="px-1.5 py-1 rounded-md border border-[var(--card-border)] bg-[var(--card)] font-mono">+60°</button>
        <button id="btnFlip180" class="px-1.5 py-1 rounded-md border border-[var(--card-border)] bg-[var(--card)] font-mono">Flip</button>
        <button id="btnXray" class="px-1.5 py-1 rounded-md border border-[var(--card-border)] bg-[var(--card)]">X-Ray</button>
        <button id="btnUndo" class="px-1.5 py-1 rounded-md border border-[var(--card-border)] bg-[var(--card)]">↶</button>
      </div>
    </div>

    <!-- 358px 3D Viewport + Pop-Over Visual 30-Piece & Custom Generator Drawer -->
    <div class="relative rounded-lg overflow-hidden border border-[var(--card-border)]">
      <canvas id="glCanvas" width="920" height="358" style="width:100%;height:358px;display:block;cursor:crosshair;"></canvas>

      <div id="inlineLibraryDrawer" style="display:none;" class="absolute inset-0 bg-black/88 backdrop-blur-md p-2.5 flex flex-col gap-2 z-20">
        <div class="flex flex-wrap items-center justify-between gap-1.5 border-b border-white/15 pb-1.5 text-xs text-white">
          <div class="flex items-center gap-1 overflow-x-auto whitespace-nowrap">
            <button data-fam="all" class="fam-tab px-2 py-0.5 rounded font-semibold bg-amber-500 text-black">All (30)</button>
            <button data-fam="window_tracery" class="fam-tab px-2 py-0.5 rounded text-white/75 hover:text-white">Windows (15)</button>
            <button data-fam="pointed_arches" class="fam-tab px-2 py-0.5 rounded text-white/75 hover:text-white">Arches/Rose (6)</button>
            <button data-fam="piers_vaults" class="fam-tab px-2 py-0.5 rounded text-white/75 hover:text-white">Vaults (3)</button>
            <button data-fam="foundations_doors" class="fam-tab px-2 py-0.5 rounded text-white/75 hover:text-white">Wall/Door (4)</button>
          </div>
          <div class="flex items-center gap-1">
            <select id="genStyle" class="bg-white/10 border border-white/20 rounded px-1.5 py-0.5 text-white text-xs">
              <option value="curvilinear">Custom: Heart</option>
              <option value="geometrical">Custom: Wheels</option>
              <option value="perpendicular">Custom: Perp</option>
              <option value="lancet">Custom: Lancets</option>
              <option value="rose">Custom: Rose</option>
            </select>
            <input id="genLights" type="number" min="2" max="9" value="5" class="w-11 bg-white/10 border border-white/20 rounded px-1 py-0.5 text-white font-mono text-xs" title="Number of lights (2-9)" />
            <button id="btnGenerateWindow" class="px-2 py-0.5 rounded bg-amber-500 text-black font-semibold">⚡ Gen</button>
            <button id="btnCloseDrawer" class="px-2 py-0.5 rounded bg-white/15 hover:bg-white/25 text-white font-mono">✕</button>
          </div>
        </div>
        <div id="inlineBrickGrid" class="grid grid-cols-3 sm:grid-cols-6 gap-1.5 overflow-y-auto pr-1" style="max-height:295px;"></div>
      </div>

      <div id="snapBadge" class="pointer-events-none absolute bottom-2 left-2 px-2 py-0.5 rounded text-xs font-mono bg-black/70 text-emerald-300">
        Switch all 6 York Minster Windows above • `🧱 Pieces` for 30-stone library &amp; custom generator • `🗑 Eraser` or Right-click to delete
      </div>
      <div id="statBlocks" class="pointer-events-none absolute bottom-2 right-2 px-2 py-0.5 rounded text-xs font-mono bg-black/65 text-amber-300">
        54 pcs
      </div>
    </div>
  </div>
  <script>
  const CATALOG = __CATALOG_JSON__;
  __BUILDER_ENGINE_JS__
  </script>
</body>
</html>
"""

BUILDER_ENGINE_JS = r"""
(function() {
  "use strict";

  const B64_LUT = new Int16Array(128).fill(-1);
  "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/".split("").forEach((ch, idx) => { B64_LUT[ch.charCodeAt(0)] = idx; });

  function b64ToBytes(b64) {
    if (typeof atob === "function") {
      const bin = atob(b64);
      const len = bin.length;
      const out = new Uint8Array(len);
      for (let i = 0; i < len; i++) out[i] = bin.charCodeAt(i);
      return out;
    }
    let clean = b64.replace(/=+$/, "");
    const outLen = (clean.length * 3) >> 2;
    const out = new Uint8Array(outLen);
    let j = 0;
    for (let i = 0; i < clean.length; i += 4) {
      const a = B64_LUT[clean.charCodeAt(i)];
      const b = B64_LUT[clean.charCodeAt(i+1)];
      const c = i+2 < clean.length ? B64_LUT[clean.charCodeAt(i+2)] : 0;
      const d = i+3 < clean.length ? B64_LUT[clean.charCodeAt(i+3)] : 0;
      const trip = (a << 18) | (b << 12) | (c << 6) | d;
      if (j < outLen) out[j++] = (trip >> 16) & 0xff;
      if (j < outLen) out[j++] = (trip >> 8) & 0xff;
      if (j < outLen) out[j++] = trip & 0xff;
    }
    return out;
  }

  function decodeFloat16Array(bytes) {
    const u16 = new Uint16Array(bytes.buffer, bytes.byteOffset, bytes.byteLength >> 1);
    const out = new Float32Array(u16.length);
    for (let i = 0; i < u16.length; i++) {
      const h = u16[i];
      const s = (h & 0x8000) ? -1 : 1;
      const e = (h >> 10) & 0x1f;
      const f = h & 0x03ff;
      if (e === 0) out[i] = s * Math.pow(2, -14) * (f / 1024);
      else if (e === 31) out[i] = f ? NaN : s * Infinity;
      else out[i] = s * Math.pow(2, e - 15) * (1 + f / 1024);
    }
    return out;
  }

  function vAdd(a, b) { return [a[0]+b[0], a[1]+b[1], a[2]+b[2]]; }
  function vSub(a, b) { return [a[0]-b[0], a[1]-b[1], a[2]-b[2]]; }
  function vScale(a, s) { return [a[0]*s, a[1]*s, a[2]*s]; }
  function vDot(a, b) { return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]; }
  function vCross(a, b) { return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]; }
  function vLen(a) { return Math.hypot(a[0], a[1], a[2]); }
  function vNorm(a) { const L = Math.max(vLen(a), 1e-12); return [a[0]/L, a[1]/L, a[2]/L]; }

  function orthoBasis(normal, tangent) {
    const n = vNorm(normal);
    let u = vSub(tangent, vScale(n, vDot(tangent, n)));
    if (vLen(u) < 1e-6) {
      const fb = Math.abs(n[0]) < 0.85 ? [1, 0, 0] : [0, 1, 0];
      u = vSub(fb, vScale(n, vDot(fb, n)));
    }
    u = vNorm(u);
    const v = vNorm(vCross(n, u));
    return [n, u, v];
  }

  function mat3MulVec(R, p) {
    return [
      R[0][0]*p[0] + R[0][1]*p[1] + R[0][2]*p[2],
      R[1][0]*p[0] + R[1][1]*p[1] + R[1][2]*p[2],
      R[2][0]*p[0] + R[2][1]*p[1] + R[2][2]*p[2]
    ];
  }

  function mat3TransposeMulVec(R, p) {
    return [
      R[0][0]*p[0] + R[1][0]*p[1] + R[2][0]*p[2],
      R[0][1]*p[0] + R[1][1]*p[1] + R[2][1]*p[2],
      R[0][2]*p[0] + R[1][2]*p[1] + R[2][2]*p[2]
    ];
  }

  function se3AlignPortToTarget(srcPos, srcNrm, srcTan, tgtPos, tgtNrm, tgtTan, twistDeg) {
    const [ns, us, vs] = orthoBasis(srcNrm, srcTan);
    const [nt, ut, vt] = orthoBasis(tgtNrm, tgtTan);
    const th = twistDeg * Math.PI / 180.0;
    const cs = Math.cos(th), sn = Math.sin(th);
    const ug = [cs*ut[0] + sn*vt[0], cs*ut[1] + sn*vt[1], cs*ut[2] + sn*vt[2]];
    const ng = [-nt[0], -nt[1], -nt[2]];
    const vg = vNorm(vCross(ng, ug));
    const R = [
      [ug[0]*us[0] + vg[0]*vs[0] + ng[0]*ns[0], ug[0]*us[1] + vg[0]*vs[1] + ng[0]*ns[1], ug[0]*us[2] + vg[0]*vs[2] + ng[0]*ns[2]],
      [ug[1]*us[0] + vg[1]*vs[0] + ng[1]*ns[0], ug[1]*us[1] + vg[1]*vs[1] + ng[1]*ns[1], ug[1]*us[2] + vg[1]*vs[2] + ng[1]*ns[2]],
      [ug[2]*us[0] + vg[2]*vs[0] + ng[2]*ns[0], ug[2]*us[1] + vg[2]*vs[1] + ng[2]*ns[1], ug[2]*us[2] + vg[2]*vs[2] + ng[2]*ns[2]]
    ];
    const Rp = mat3MulVec(R, srcPos);
    const t = [tgtPos[0] - Rp[0], tgtPos[1] - Rp[1], tgtPos[2] - Rp[2]];
    return { R, t };
  }

  function makePitchedR(pitchDeg, flipX) {
    const th = pitchDeg * Math.PI / 180.0;
    const cs = Math.cos(th), sn = Math.sin(th);
    if (!flipX) return [[cs, 0, sn], [0, 1, 0], [-sn, 0, cs]];
    return [[-cs, 0, -sn], [0, -1, 0], [-sn, 0, cs]];
  }

  function rtToMat4(R, t, offsetVec) {
    const ox = offsetVec ? offsetVec[0] : 0, oy = offsetVec ? offsetVec[1] : 0, oz = offsetVec ? offsetVec[2] : 0;
    return new Float32Array([
      R[0][0], R[1][0], R[2][0], 0,
      R[0][1], R[1][1], R[2][1], 0,
      R[0][2], R[1][2], R[2][2], 0,
      t[0]+ox, t[1]+oy, t[2]+oz, 1
    ]);
  }

  function mat4Perspective(fovRad, aspect, near, far) {
    const f = 1.0 / Math.tan(fovRad * 0.5);
    const nf = 1.0 / (near - far);
    return new Float32Array([
      f / aspect, 0, 0, 0,
      0, f, 0, 0,
      0, 0, (far + near) * nf, -1,
      0, 0, (2 * far * near) * nf, 0
    ]);
  }

  function mat4Ortho(l, r, b, t, n, f) {
    return new Float32Array([
      2 / (r - l), 0, 0, 0,
      0, 2 / (t - b), 0, 0,
      0, 0, -2 / (f - n), 0,
      -(r + l) / (r - l), -(t + b) / (t - b), -(f + n) / (f - n), 1
    ]);
  }

  function mat4LookAt(eye, target, upHint) {
    const zAxis = vNorm(vSub(eye, target));
    const xAxis = vNorm(vCross(upHint, zAxis));
    const yAxis = vCross(zAxis, xAxis);
    return new Float32Array([
      xAxis[0], yAxis[0], zAxis[0], 0,
      xAxis[1], yAxis[1], zAxis[1], 0,
      xAxis[2], yAxis[2], zAxis[2], 0,
      -vDot(xAxis, eye), -vDot(yAxis, eye), -vDot(zAxis, eye), 1
    ]);
  }

  function mat4Mul(a, b) {
    const out = new Float32Array(16);
    for (let c = 0; c < 4; c++) {
      for (let r = 0; r < 4; r++) {
        out[c*4 + r] =
          a[0*4 + r]*b[c*4 + 0] +
          a[1*4 + r]*b[c*4 + 1] +
          a[2*4 + r]*b[c*4 + 2] +
          a[3*4 + r]*b[c*4 + 3];
      }
    }
    return out;
  }

  function hexToRgb01(hex) {
    const h = hex.replace('#', '');
    return [
      parseInt(h.substring(0, 2), 16) / 255.0,
      parseInt(h.substring(2, 4), 16) / 255.0,
      parseInt(h.substring(4, 6), 16) / 255.0
    ];
  }

  function qsa(sel) {
    return typeof document.querySelectorAll === "function" ? Array.from(document.querySelectorAll(sel)) : [];
  }

  const BLOCKS_BY_CODE = {};
  const THUMB_URLS = {};
  CATALOG.blocks.forEach(b => {
    b._rgb = hexToRgb01(b.color_hex);
    BLOCKS_BY_CODE[b.code] = b;
  });

  const state = {
    selectedCode: BLOCKS_BY_CODE["YM-HRT-MOU"] ? "YM-HRT-MOU" : CATALOG.blocks[0].code,
    selectedPortIdx: 0,
    twistDeg: 0,
    familyFilter: "all",
    xrayMode: false,
    glassMode: true,
    lightMode: 0, // 0 = Backlit Cathedral Chiaroscuro, 1 = Sunbeam Flare (Great East), 2 = Exterior Raking Daylight
    fovDeg: 38.0,
    autofitMode: true,
    manualPortLock: false,
    deleteMode: false,
    drawerOpen: false,
    activePresetId: "window_1_7_heart_of_yorkshire",
    placed: [],
    glassPanes: [], // [{ x0, x1, z0, z1, rgb, isCircle, cx, cz, rad }]
    undoStack: [],
    redoStack: [],
    openPorts: [],
    matedJointMarkers: [],
    hoveredSnap: null,
    hoveredBlockIdx: -1,
    branchCycleIdx: -1,
    nextId: 500,
    camAzim: -0.22,
    camElev: 0.14,
    camDist: 1080.0,
    camTarget: [0, 0, 360],
    pointerX: -1,
    pointerY: -1,
    isDragging: false,
    dragMoved: false,
    dragButton: 0,
    lastMouse: [0, 0]
  };

  function portsCompatible(srcPort, tgtPort) {
    if (srcPort.polarity === tgtPort.polarity) return { ok: false, native: false };
    if (srcPort.family === tgtPort.family) return { ok: true, native: true };
    return { ok: true, native: false }; // Universal masonry adapter seat across all York Minster blocks!
  }

  // Compute translucent stained-glass panes dynamically from placed window mullions/oculi/rose sectors!
  const GLASS_PALETTE = [
    [0.14, 0.42, 0.88], // York Cobalt Sapphire
    [0.84, 0.18, 0.24], // Ruby Crimson
    [0.92, 0.68, 0.16], // Golden Amber
    [0.16, 0.68, 0.46], // Emerald Viridian
    [0.62, 0.28, 0.78]  // Royal Amethyst
  ];

  let glassCurtainMesh = null;

  function rebuildStainedGlassPanes() {
    if (glassCurtainMesh && gl) {
      if (glassCurtainMesh.vb) gl.deleteBuffer(glassCurtainMesh.vb);
      if (glassCurtainMesh.nb) gl.deleteBuffer(glassCurtainMesh.nb);
      if (glassCurtainMesh.ib) gl.deleteBuffer(glassCurtainMesh.ib);
      glassCurtainMesh = null;
    }
    if (!gl || state.placed.length === 0) return;

    const verts = [], nrms = [], idxs = [];
    const addTri = (x0, z0, x1, z1, x2, z2) => {
      const b = verts.length / 3;
      verts.push(x0, 0.0, z0, x1, 0.0, z1, x2, 0.0, z2);
      nrms.push(0, -1, 0, 0, -1, 0, 0, -1, 0);
      idxs.push(b, b + 1, b + 2);
    };
    const addQuad = (x0, z0, x1, z1) => {
      addTri(x0, z0, x1, z0, x1, z1);
      addTri(x0, z0, x1, z1, x0, z1);
    };

    // Detect sills, arch springers, keystones, lancets, biforas, and Rose hubs
    const sills = state.placed.filter(p => p.code === "YM-SIL-1U" || p.code === "YM-WIN-01");
    const keystones = state.placed.filter(p => p.code === "YM-ARC-03");
    const skewbacks = state.placed.filter(p => p.code === "YM-ARC-01");
    const lancets = state.placed.filter(p => p.code === "YM-LAN-1U");
    const biforas = state.placed.filter(p => p.code === "YM-LAN-2U");
    const roseHubs = state.placed.filter(p => p.code === "YM-ROS-HUB");

    const hasCorniceWall = state.placed.some(p => p.code === "YM-WAL-01" && p.t[2] >= 480.0);
    if (sills.length >= 2 && keystones.length >= 1 && roseHubs.length === 0 && !hasCorniceWall) {
      // Full-window continuous glazing curtain on Y=0 clipped to exact pointed-arch intrados!
      let xMin = 1e9, xMax = -1e9, zSill = 48.0;
      sills.forEach(s => {
        const hw = s.code === "YM-WIN-01" ? 90.0 : 0.0;
        xMin = Math.min(xMin, s.t[0] - hw);
        xMax = Math.max(xMax, s.t[0] + hw);
        zSill = Math.min(zSill, s.t[2] + 48.0);
      });
      const xc = 0.5 * (xMin + xMax);
      const W = Math.max(0.5 * (xMax - xMin) - 6.0, 40.0);
      let zSpring = 420.0;
      if (skewbacks.length >= 2) zSpring = skewbacks[0].t[2] + 18.0;
      else if (lancets.length > 0) zSpring = lancets[0].t[2] + 12.0;
      const zApex = keystones[0].t[2] - 12.0;
      const H = Math.max(zApex - zSpring, 80.0);

      // Rectangular lower mullioned glazing sheet (zSill -> zSpring)
      addQuad(xc - W, zSill, xc + W, zSpring);

      // Pointed-arch intrados fan (zSpring -> zApex) matching the two-centered Gothic arch!
      const nSteps = 22;
      const e = (H * H - W * W) / (2.0 * W);
      const R = Math.abs(W + e);
      const thMax = Math.asin(Math.min(H / R, 0.999));
      for (let k = 0; k < nSteps; k++) {
        const th0 = (k / nSteps) * thMax;
        const th1 = ((k + 1) / nSteps) * thMax;
        const xl0 = xc + e - R * Math.cos(th0), zl0 = zSpring + R * Math.sin(th0);
        const xl1 = xc + e - R * Math.cos(th1), zl1 = zSpring + R * Math.sin(th1);
        const xr0 = xc - e + R * Math.cos(th0), zr0 = zl0;
        const xr1 = xc - e + R * Math.cos(th1), zr1 = zl1;
        addTri(xc, zSpring, xl0, zl0, xl1, zl1);
        addTri(xc, zSpring, xr1, zr1, xr0, zr0);
      }
    } else {
      // Undivided Early English lancet / clerestory / lower rose-screen glazing (Photos 5 & 6!)
      lancets.forEach(lan => {
        const lx = lan.t[0], lz = lan.t[2];
        // Find nearest cornice or sill below this lancet
        let zBot = 48.0;
        state.placed.forEach(b => {
          if ((b.code === "YM-WAL-01" || b.code === "YM-SIL-1U") && b.t[2] < lz - 20 && Math.abs(b.t[0] - lx) <= 95) {
            zBot = Math.max(zBot, b.t[2] + 54.0);
          }
        });
        addQuad(lx - 26.0, zBot, lx + 26.0, lz + 8.0);
        for (let k = 0; k < 8; k++) {
          const u0 = k / 8, u1 = (k + 1) / 8;
          const z0 = lz + 8.0 + u0 * 48.0, z1 = lz + 8.0 + u1 * 48.0;
          const w0 = 26.0 * (1.0 - u0 * u0 * 0.92), w1 = 26.0 * (1.0 - u1 * u1 * 0.92);
          addQuad(lx - w1, z0, lx + w1, z1);
          if (w0 > w1) {
            addTri(lx - w0, z0, lx - w1, z0, lx - w1, z1);
            addTri(lx + w1, z0, lx + w0, z0, lx + w1, z1);
          }
        }
      });
      biforas.forEach(bf => {
        const bx = bf.t[0], bz = bf.t[2];
        addQuad(bx - 56.0, 48.0, bx + 56.0, bz + 12.0);
        for (let k = 0; k < 10; k++) {
          const u0 = k / 10, u1 = (k + 1) / 10;
          const z0 = bz + 12.0 + u0 * 86.0, z1 = bz + 12.0 + u1 * 86.0;
          const w0 = 56.0 * (1.0 - u0 * 0.92), w1 = 56.0 * (1.0 - u1 * 0.92);
          addQuad(bx - w1, z0, bx + w1, z1);
        }
      });
    }

    // Circular 360-deg glazing disc behind every 12-Spoke Rose Window Hub!
    roseHubs.forEach(rh => {
      const rx = rh.t[0], rz = rh.t[2] + 48.0, Rrose = 150.0;
      const segs = 48;
      for (let k = 0; k < segs; k++) {
        const a0 = (k / segs) * Math.PI * 2.0, a1 = ((k + 1) / segs) * Math.PI * 2.0;
        addTri(rx, rz, rx + Rrose * Math.cos(a0), rz + Rrose * Math.sin(a0), rx + Rrose * Math.cos(a1), rz + Rrose * Math.sin(a1));
      }
    });

    // Also glaze 3D Cage / Multi-Wall Biforas & Oculi on ANY arbitrary 3D wall plane (X=±120 YZ walls, Y=±120 XZ walls)!
    if (state.placed.some(b => Math.abs(b.t[1]) > 30.0)) {
      const addWorldTri = (p0, p1, p2) => {
        const b = verts.length / 3;
        verts.push(p0[0], p0[1], p0[2], p1[0], p1[1], p1[2], p2[0], p2[1], p2[2]);
        nrms.push(0, -1, 0, 0, -1, 0, 0, -1, 0);
        idxs.push(b, b + 1, b + 2);
      };
      const xform = (inst, lx, ly, lz) => vAdd(mat3MulVec(inst.R, [lx, ly, lz]), inst.t);
      biforas.forEach(bf => {
        if (Math.abs(bf.t[1]) < 5.0 && keystones.length >= 1) return;
        const pBL = xform(bf, -56, 0, -120), pBR = xform(bf, 56, 0, -120);
        const pTL = xform(bf, -56, 0, 24),   pTR = xform(bf, 56, 0, 24);
        const pAp = xform(bf, 0, 0, 98);
        addWorldTri(pBL, pBR, pTR); addWorldTri(pBL, pTR, pTL);
        addWorldTri(pTL, pTR, pAp);
      });
      state.placed.filter(b => (b.code === "YM-OCU-6F" || b.code === "YM-OCU-LOZ") && Math.abs(b.t[1]) > 5.0).forEach(oc => {
        const rad = oc.code === "YM-OCU-6F" ? 42.0 : 31.0;
        const zc = oc.code === "YM-OCU-6F" ? 48.0 : 42.0;
        const c0 = xform(oc, 0, 0, zc);
        for (let k = 0; k < 20; k++) {
          const a0 = (k / 20) * Math.PI * 2, a1 = ((k + 1) / 20) * Math.PI * 2;
          addWorldTri(c0, xform(oc, rad*Math.cos(a0), 0, zc+rad*Math.sin(a0)), xform(oc, rad*Math.cos(a1), 0, zc+rad*Math.sin(a1)));
        }
      });
    }

    if (idxs.length > 0 && verts.length / 3 < 65000) {
      glassCurtainMesh = createGpuMesh(new Float32Array(verts), new Float32Array(nrms), new Uint16Array(idxs));
    }
  }

  function recomputeGraphAndStats() {
    const allWorldPorts = [];
    state.placed.forEach((inst, bIdx) => {
      const spec = BLOCKS_BY_CODE[inst.code];
      if (!spec) return;
      spec.ports.forEach((p, pIdx) => {
        const wPos = vAdd(mat3MulVec(inst.R, p.pos), inst.t);
        const wNrm = mat3MulVec(inst.R, p.normal);
        const wTan = mat3MulVec(inst.R, p.tangent);
        allWorldPorts.push({
          bIdx, pIdx, instId: inst.id, blockCode: inst.code,
          port: p, wPos, wNrm, wTan, occupied: false
        });
      });
    });

    let torxJoints = 0;
    let pinJoints = 0;
    const matedJointMarkers = [];

    for (let i = 0; i < allWorldPorts.length; i++) {
      if (allWorldPorts[i].occupied) continue;
      for (let j = i + 1; j < allWorldPorts.length; j++) {
        if (allWorldPorts[j].occupied) continue;
        if (allWorldPorts[i].bIdx === allWorldPorts[j].bIdx) continue;
        const dist = vLen(vSub(allWorldPorts[i].wPos, allWorldPorts[j].wPos));
        const ndot = vDot(allWorldPorts[i].wNrm, allWorldPorts[j].wNrm);
        if (dist < 14.0 && ndot < -0.75) {
          allWorldPorts[i].occupied = true;
          allWorldPorts[j].occupied = true;
          const usesPin = allWorldPorts[i].port.requires_pin || allWorldPorts[j].port.requires_pin;
          if (usesPin) pinJoints++;
          else torxJoints++;
          matedJointMarkers.push({
            pos: vScale(vAdd(allWorldPorts[i].wPos, allWorldPorts[j].wPos), 0.5),
            nrm: allWorldPorts[i].wNrm,
            usesPin
          });
          break;
        }
      }
    }

    state.openPorts = allWorldPorts.filter(wp => !wp.occupied);
    state.matedJointMarkers = matedJointMarkers;
    rebuildStainedGlassPanes();

    let totalMass = 0;
    state.placed.forEach(inst => {
      const s = BLOCKS_BY_CODE[inst.code];
      if (s) totalMass += s.mass_kg;
    });

    const elBlocks = document.getElementById("statBlocks");
    if (elBlocks) elBlocks.textContent = state.placed.length + (document.getElementById("inlineLibraryDrawer") ? " pcs" : " blocks");
    const elMass = document.getElementById("statMass");
    if (elMass) elMass.textContent = totalMass.toFixed(1) + " kg";
    const elTorx = document.getElementById("statTorx");
    if (elTorx) elTorx.textContent = torxJoints + " joints";
    const elPins = document.getElementById("statPins");
    if (elPins) elPins.textContent = pinJoints + " pins ($" + (pinJoints * 0.06).toFixed(2) + ")";
    const elOpen = document.getElementById("statOpenPorts");
    if (elOpen) elOpen.textContent = state.openPorts.length + " open";
  }

  // ---------------- Live Parametric Custom Gothic Window Synthesizer ----------------
  function synthesizeCustomWindow(style, nLights, nTiers, nTransoms) {
    const blocks = [];
    let idc = 1;
    const addB = (code, x, y, z, pitch, flip) => {
      blocks.push({
        id: "gen_" + (idc++),
        code,
        R: makePitchedR(pitch || 0, !!flip),
        t: [x, y, z],
        animBornMs: performance.now() + idc * 8,
        animDir: [0, 0, 1]
      });
    };

    const nPosts = nLights + 1;
    const halfSpan = (nLights * 60.0) * 0.5;
    const postXs = [];
    for (let i = 0; i < nPosts; i++) postXs.push(-halfSpan + i * 60.0);

    // 1. Combinable 1-Light Modular Sills across ANY odd/even light count!
    postXs.forEach(x => addB("YM-SIL-1U", x, 0, 0, 0, false));

    // 2. Vertical Jambs, Mullions & Optional Horizontal Transoms
    let zCur = 60.0;
    const effTiers = Math.max(nTiers, 3);
    for (let t = 0; t < effTiers; t++) {
      postXs.forEach((x, i) => {
        if (i === 0 || i === nPosts - 1) {
          addB("YM-WIN-03", x, 0, zCur, 0, i === nPosts - 1);
        } else {
          const isSuper = (nLights >= 6 && (i === Math.floor(nPosts / 2) || i % 3 === 0));
          const mCode = (style === "lancet" || isSuper) ? "YM-MUL-03" : "YM-WIN-02";
          addB(mCode, x, 0, zCur, 0, false);
        }
      });
      zCur += 120.0;
      if (t < nTransoms) {
        postXs.forEach((x, i) => {
          if (i === 0 || i === nPosts - 1) addB("YM-WAL-01", x, 0, zCur, 0, false);
          else addB("YM-TRN-01", x, 0, zCur, 0, false);
        });
        zCur += 60.0;
      }
    }

    // 3. Trefoil-Cusped Lancet Heads across all N lights
    for (let k = 0; k < nLights; k++) {
      const xc = -halfSpan + 30.0 + k * 60.0;
      const stepBoost = (style === "lancet") ? (Math.min(k, nLights - 1 - k) * 18.0) : 0.0;
      addB("YM-LAN-1U", xc, 0, zCur + stepBoost, 0, false);
    }

    // 4. Upper Tracery Head by Selected York Minster Grammar!
    const rise = Math.max(halfSpan * 1.28, 175.0);
    if (style === "rose") {
      // Cornice + True Circular 12-Spoke / 24-Petal Rose Window overhead!
      for (let x = -halfSpan + 30; x <= halfSpan - 30; x += 120) addB("YM-WAL-01", x, 0, zCur + 62, 0, false);
      const zcHub = zCur + 122 + 158.0;
      addB("YM-ROS-HUB", 0, 0, zcHub - 48.0, 0, false);
      for (let k = 0; k < 12; k++) {
        const ang = k * 30.0;
        const rad = ang * Math.PI / 180.0;
        addB("YM-ROS-SEC", 46 * Math.sin(rad), 0, zcHub + 46 * Math.cos(rad), ang, false);
      }
    } else {
      if (style === "geometrical") {
        for (let k = 0; k + 1 < nLights; k += 2) {
          const xc = -halfSpan + 60.0 + k * 60.0;
          addB("YM-LAN-2U", xc, 0, zCur + 44, 0, false);
        }
        if (nLights >= 4) {
          addB("YM-OCU-6F", -halfSpan * 0.44, 0, zCur + 124, 0, false);
          addB("YM-OCU-6F", halfSpan * 0.44, 0, zCur + 124, 0, false);
          addB("YM-OCU-6F", 0, 0, zCur + 212, 0, false);
        } else {
          addB("YM-OCU-LOZ", -38, 0, zCur + 64, 0, false);
          addB("YM-OCU-LOZ", 38, 0, zCur + 64, 0, false);
          addB("YM-OCU-LOZ", 0, 0, zCur + 136, 0, false);
        }
      } else if (style === "curvilinear") {
        addB("YM-WIN-04", 0, 0, zCur + 52, 0, false);
        addB("YM-WIN-05", -28, 0, zCur + 108, 8, true);
        addB("YM-WIN-05", 28, 0, zCur + 108, 8, false);
        addB("YM-WIN-05", -74, 0, zCur + 164, 22, false);
        addB("YM-WIN-05", 74, 0, zCur + 164, 22, true);
        addB("YM-HRT-MOU", 0, 0, zCur + 110, 0, false);
        if (nLights >= 5) {
          addB("YM-HRT-MOU", 0, 0, zCur + 174, 0, false);
          addB("YM-OCU-6F", -halfSpan * 0.56, 0, zCur + 82, 0, false);
          addB("YM-OCU-6F", halfSpan * 0.56, 0, zCur + 82, 0, false);
        }
        addB("YM-OCU-LOZ", 0, 0, zCur + (nLights >= 5 ? 236 : 196), 0, false);
      } else if (style === "perpendicular") {
        let rowCols = Math.max(nLights - 2, 1);
        let zRow = zCur + 56;
        while (rowCols >= 1) {
          const rHalf = ((rowCols - 1) * 60.0) * 0.5;
          for (let c = 0; c < rowCols; c++) addB("YM-PER-PNL", -rHalf + c * 60.0, 0, zRow, 0, false);
          rowCols -= 2;
          zRow += 72.0;
        }
      }

      // Contiguous Zero-Gap Pointed Hood Arch + Crocketed Gable
      const W = Math.max(halfSpan, 60.0);
      const H = Math.max(rise + 56.0, W * 1.15 + 52.0);
      const zApex = zCur + H;
      addB("YM-ARC-01", -W, 0, zCur, 0, false);
      addB("YM-ARC-01", W, 0, zCur, 0, true);
      const x0 = -W + 22.0, z0 = zCur + 42.0;
      const x1 = -35.125, z1 = zApex - 15.158;
      const dx = x1 - x0, dz = z1 - z0;
      const chord = Math.hypot(dx, dz);
      if (chord > 24.0) {
        const mx = 0.5 * (x0 + x1), mz = 0.5 * (z0 + z1);
        const nxOut = -dz / chord, nzOut = dx / chord;
        const sag = 0.13 * chord;
        const Rarc = (chord * chord) / (8.0 * sag) + 0.5 * sag;
        const cx = mx - nxOut * (Rarc - sag), cz = mz - nzOut * (Rarc - sag);
        const a0 = Math.atan2(z0 - cz, x0 - cx), a1 = Math.atan2(z1 - cz, x1 - cx);
        let da = a1 - a0;
        while (da > Math.PI) da -= 2.0 * Math.PI;
        while (da < -Math.PI) da += 2.0 * Math.PI;
        const nVous = Math.max(2, Math.round((Math.abs(da) * Rarc) / 50.0));
        for (let k = 0; k < nVous; k++) {
          const ak0 = a0 + (k / nVous) * da;
          const ak1 = a0 + ((k + 1) / nVous) * da;
          const px0 = cx + Rarc * Math.cos(ak0), pz0 = cz + Rarc * Math.sin(ak0);
          const px1 = cx + Rarc * Math.cos(ak1), pz1 = cz + Rarc * Math.sin(ak1);
          const pDeg = (Math.atan2(px1 - px0, pz1 - pz0) * 180.0 / Math.PI) - 7.50;
          addB("YM-ARC-02", px0, 0, pz0, pDeg, false);
          addB("YM-ARC-02", -px0, 0, pz0, pDeg, true);
        }
      }
      addB("YM-ARC-03", 0, 0, zApex, 0, false);
      if (style === "curvilinear") addB("YM-GAB-01", 0, 0, zApex + 30.0, 0, false);
    }

    pushUndo();
    state.activePresetId = "custom_" + style;
    state.placed = blocks;
    recomputeGraphAndStats();
    autoFrameCamera();
  }

  function autoFrameCamera() {
    if (state.placed.length === 0) return;
    let minX = 1e9, maxX = -1e9, minZ = 1e9, maxZ = -1e9, minY = 1e9, maxY = -1e9;
    state.placed.forEach(inst => {
      const spec = BLOCKS_BY_CODE[inst.code];
      if (spec && spec.aabb_min && spec.aabb_max) {
        for (let ix = 0; ix < 2; ix++) for (let iy = 0; iy < 2; iy++) for (let iz = 0; iz < 2; iz++) {
          const c = [
            ix ? spec.aabb_max[0] : spec.aabb_min[0],
            iy ? spec.aabb_max[1] : spec.aabb_min[1],
            iz ? spec.aabb_max[2] : spec.aabb_min[2]
          ];
          const w = vAdd(mat3MulVec(inst.R, c), inst.t);
          if (w[0] < minX) minX = w[0]; if (w[0] > maxX) maxX = w[0];
          if (w[1] < minY) minY = w[1]; if (w[1] > maxY) maxY = w[1];
          if (w[2] < minZ) minZ = w[2]; if (w[2] > maxZ) maxZ = w[2];
        }
      } else {
        minX = Math.min(minX, inst.t[0] - 50); maxX = Math.max(maxX, inst.t[0] + 50);
        minY = Math.min(minY, inst.t[1] - 40); maxY = Math.max(maxY, inst.t[1] + 40);
        minZ = Math.min(minZ, inst.t[2]);      maxZ = Math.max(maxZ, inst.t[2] + 140);
      }
    });
    state.camTarget = [0.5*(minX+maxX), 0.5*(minY+maxY), 0.5*(minZ+maxZ) + 12.0];
    const span = Math.max(maxZ - minZ, (maxX - minX) * 0.82, (maxY - minY) * 0.90, 280);
    state.camDist = span * 1.62;
  }

  // ---------------- Exact 3D Ray-Triangle Stone Picker ----------------
  function rayIntersectsAabb(ro, rd, bmin, bmax) {
    let tmin = 0.0, tmax = 1e9;
    for (let a = 0; a < 3; a++) {
      const padMin = bmin[a] - 2.0, padMax = bmax[a] + 2.0;
      if (Math.abs(rd[a]) < 1e-8) {
        if (ro[a] < padMin || ro[a] > padMax) return false;
      } else {
        let t1 = (padMin - ro[a]) / rd[a];
        let t2 = (padMax - ro[a]) / rd[a];
        if (t1 > t2) { const tmp = t1; t1 = t2; t2 = tmp; }
        tmin = Math.max(tmin, t1);
        tmax = Math.min(tmax, t2);
        if (tmin > tmax) return false;
      }
    }
    return true;
  }

  function pickPlacedStoneAtScreen(mx, my, cam) {
    const ray = screenRay(mx, my, cam.eye, cam.w, cam.h);
    let bestIdx = -1, bestT = 1e9;
    for (let bi = 0; bi < state.placed.length; bi++) {
      const inst = state.placed[bi];
      const spec = BLOCKS_BY_CODE[inst.code];
      if (!spec || !spec._vf32 || !spec._fu16) continue;
      const roL = mat3TransposeMulVec(inst.R, vSub(ray.origin, inst.t));
      const rdL = mat3TransposeMulVec(inst.R, ray.dir);
      if (!rayIntersectsAabb(roL, rdL, spec.aabb_min, spec.aabb_max)) continue;
      const V = spec._vf32, F = spec._fu16;
      for (let ti = 0; ti < F.length; ti += 3) {
        const i0 = F[ti]*3, i1 = F[ti+1]*3, i2 = F[ti+2]*3;
        const e1x = V[i1]-V[i0], e1y = V[i1+1]-V[i0+1], e1z = V[i1+2]-V[i0+2];
        const e2x = V[i2]-V[i0], e2y = V[i2+1]-V[i0+1], e2z = V[i2+2]-V[i0+2];
        const px = rdL[1]*e2z - rdL[2]*e2y, py = rdL[2]*e2x - rdL[0]*e2z, pz = rdL[0]*e2y - rdL[1]*e2x;
        const det = e1x*px + e1y*py + e1z*pz;
        if (Math.abs(det) < 1e-7) continue;
        const invDet = 1.0 / det;
        const tx = roL[0]-V[i0], ty = roL[1]-V[i0+1], tz = roL[2]-V[i0+2];
        const u = (tx*px + ty*py + tz*pz) * invDet;
        if (u < 0.0 || u > 1.0) continue;
        const qx = ty*e1z - tz*e1y, qy = tz*e1x - tx*e1z, qz = tx*e1y - ty*e1x;
        const v = (rdL[0]*qx + rdL[1]*qy + rdL[2]*qz) * invDet;
        if (v < 0.0 || u + v > 1.0) continue;
        const tHit = (e2x*qx + e2y*qy + e2z*qz) * invDet;
        if (tHit > 1.0 && tHit < bestT) { bestT = tHit; bestIdx = bi; }
      }
    }
    return bestIdx;
  }

  // ---------------- WebGL2 Shaders & Meshes ----------------
  const canvas = document.getElementById("glCanvas");
  const gl = canvas.getContext("webgl2", { antialias: true, alpha: false, preserveDrawingBuffer: true });

  const SHADOW_VS_SRC = `#version 300 es
  precision highp float;
  layout(location = 0) in vec3 a_pos;
  uniform mat4 u_lightVP;
  uniform mat4 u_model;
  void main() {
    gl_Position = u_lightVP * (u_model * vec4(a_pos, 1.0));
  }`;

  const SHADOW_FS_SRC = `#version 300 es
  precision highp float;
  void main() {}`;

  const VS_SRC = `#version 300 es
  precision highp float;
  layout(location = 0) in vec3 a_pos;
  layout(location = 1) in vec3 a_nrm;
  uniform mat4 u_mvp;
  uniform mat4 u_model;
  uniform mat4 u_lightVP;
  out vec3 v_worldPos;
  out vec3 v_worldNrm;
  out vec4 v_shadowCoord;
  void main() {
    vec4 wp = u_model * vec4(a_pos, 1.0);
    v_worldPos = wp.xyz;
    v_worldNrm = mat3(u_model) * a_nrm;
    v_shadowCoord = u_lightVP * wp;
    gl_Position = u_mvp * wp;
  }`;

  const FS_SRC = `#version 300 es
  precision highp float;
  in vec3 v_worldPos;
  in vec3 v_worldNrm;
  in vec4 v_shadowCoord;
  uniform vec4 u_color;
  uniform float u_alpha;
  uniform vec4 u_eye;
  uniform vec4 u_lightDir;
  uniform int u_unlit;
  uniform int u_lightMode;
  uniform int u_hasShadow;
  uniform sampler2D u_shadowMap;
  out vec4 outColor;

  float hash21(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
  }

  float sampleShadowPCF(vec4 sc, float bias) {
    if (u_hasShadow == 0) return 1.0;
    vec3 proj = sc.xyz / max(sc.w, 1e-5);
    vec3 uvz = proj * 0.5 + 0.5;
    if (uvz.x < 0.01 || uvz.x > 0.99 || uvz.y < 0.01 || uvz.y > 0.99 || uvz.z > 0.995) return 1.0;
    float lit = 0.0;
    float texel = 1.0 / 2048.0;
    for (int dx = -1; dx <= 1; dx++) {
      for (int dy = -1; dy <= 1; dy++) {
        float d = texture(u_shadowMap, uvz.xy + vec2(float(dx), float(dy)) * texel * 1.35).r;
        lit += (uvz.z - bias <= d) ? 1.0 : 0.0;
      }
    }
    return lit / 9.0;
  }

  vec3 medievalGlassTapestry(float x, float z, bool isGrisaille) {
    // Lead diamond quarry & micro-tessera cames + 60mm horizontal iron saddle-bars
    float d1 = abs(fract((x + z) * 0.042) - 0.5);
    float d2 = abs(fract((x - z) * 0.042) - 0.5);
    float saddle = smoothstep(0.018, 0.048, abs(fract(z / 60.0) - 0.5));
    float mullVignette = 0.76 + 0.24 * smoothstep(0.04, 0.28, abs(fract((x + 30.0) / 60.0) - 0.5));
    float came = smoothstep(0.032, 0.082, min(d1, d2)) * (0.35 + 0.65 * saddle);

    if (isGrisaille) {
      // Photo 5 'Five Sisters' Silvery-Celadon Geometric Grisaille Filigree + Ruby/Sapphire Bosses!
      vec2 cell = vec2(fract(x / 60.0) - 0.5, fract(z / 96.0) - 0.5);
      float med = length(cell);
      float vine = 0.80 + 0.20 * sin(x * 0.34 + sin(z * 0.19)) * cos(z * 0.31 - cos(x * 0.17));
      vec3 gris = vec3(0.76, 0.84, 0.80) * vine;
      vec3 boss = (mod(floor(z / 96.0) + floor(x / 60.0), 2.0) < 0.5) ? vec3(0.86, 0.18, 0.22) : vec3(0.16, 0.42, 0.90);
      vec3 colG = mix(boss * 1.15, gris, smoothstep(0.09, 0.15, med));
      float skyGrad = 0.82 + 0.34 * clamp(z / 1050.0, 0.0, 1.0);
      return colG * skyGrad * mullVignette * (0.28 + 0.82 * came);
    }

    // Authentic 14th/15th-Century York Minster Figural + Silver-Stain Tabernacle Canopy Micro-Mosaic!
    float bay = floor((x + 600.0) / 60.0);
    float reg = floor(z / 120.0);
    vec2 subShard = floor(vec2(x * 0.21 + sin(z * 0.08) * 1.4, z * 0.21 + cos(x * 0.08) * 1.4));
    float hs = hash21(subShard + vec2(bay * 7.3, reg * 13.1));
    float hb = hash21(vec2(bay, reg));

    vec3 cSapphire = vec3(0.10, 0.35, 0.92);
    vec3 cRuby     = vec3(0.88, 0.13, 0.18);
    vec3 cAmber    = vec3(0.96, 0.72, 0.18);
    vec3 cEmerald  = vec3(0.13, 0.62, 0.38);
    vec3 cPearl    = vec3(0.93, 0.90, 0.80);

    // Primary saint robe/ground jewel per register, stippled with micro-mosaic jewel shards!
    vec3 baseJewel = (hb < 0.34) ? cSapphire : (hb < 0.64 ? cRuby : (hb < 0.84 ? cAmber : cEmerald));
    vec3 shardJewel = (hs < 0.30) ? cSapphire : (hs < 0.56 ? cRuby : (hs < 0.78 ? cAmber : (hs < 0.90 ? cPearl : cEmerald)));
    vec3 mosaic = mix(baseJewel, shardJewel, 0.58);

    // Pearlescent white & gold silver-stain architectural Gothic canopy at top 36% of each 120mm story (Photos 1, 2, 3, 4, 6!)
    float localZ = fract(z / 120.0);
    float localX = abs(fract((x + 30.0) / 60.0) - 0.5) * 2.0;
    float gableCurve = 0.58 + 0.26 * (1.0 - localX);
    float isCanopy = smoothstep(gableCurve - 0.08, gableCurve + 0.06, localZ);
    vec3 canopyCol = mix(cPearl, cAmber, 0.38 + 0.35 * sin(x * 0.45 + z * 0.25));
    mosaic = mix(mosaic, canopyCol, isCanopy * 0.74);

    float mottle = 0.82 + 0.30 * hash21(subShard * 1.7);
    float skyLift = 0.88 + 0.28 * clamp(z / 980.0, 0.0, 1.0);
    return mosaic * mottle * skyLift * mullVignette * (0.20 + 0.92 * came);
  }

  void main() {
    // Mode 3: Cathedral Quarry-Tile Stone Floor Receiving Real Stone Shadows + Colored Stained-Glass Light Shafts!
    if (u_unlit == 3) {
      float sh = sampleShadowPCF(v_shadowCoord, 0.0022);
      vec2 tile = abs(fract(v_worldPos.xy / 60.0) - 0.5);
      float grout = smoothstep(0.46, 0.49, max(tile.x, tile.y));
      vec3 baseFloor = (u_lightMode == 2)
        ? mix(vec3(0.18, 0.20, 0.24), vec3(0.12, 0.14, 0.17), grout)
        : mix(vec3(0.085, 0.074, 0.068), vec3(0.052, 0.046, 0.043), grout);

      if (u_lightMode == 2) {
        // Exterior daylight shadow on masonry terrace
        vec3 col = baseFloor * (0.45 + 0.75 * sh);
        float radialFade = 1.0 - smoothstep(260.0, 520.0, length(v_worldPos.xy));
        outColor = vec4(col, radialFade * 0.92);
        return;
      }

      // Interior Cathedral: project colored stained-glass rays onto floor (-Y side) where light passes between stone mullions!
      vec3 rayCol = vec3(0.0);
      if (v_worldPos.y < 10.0 && v_worldPos.y > -460.0) {
        float projX = v_worldPos.x - v_worldPos.y * (u_lightDir.x / min(u_lightDir.y, -0.25));
        float projZ = -v_worldPos.y * (-u_lightDir.z / min(u_lightDir.y, -0.25));
        if (abs(projX) < 275.0 && projZ > 30.0 && projZ < 950.0) {
          bool isGris = (u_color.r > 0.70 && u_color.g > 0.78);
          vec3 gTap = medievalGlassTapestry(projX, projZ, isGris);
          float poolFade = smoothstep(460.0, 40.0, -v_worldPos.y) * smoothstep(285.0, 210.0, abs(projX));
          float sunBoost = (u_lightMode == 1) ? 1.55 : 0.85;
          rayCol = gTap * sh * poolFade * sunBoost * 0.52;
        }
      }
      float radialFade = 1.0 - smoothstep(260.0, 520.0, length(v_worldPos.xy));
      outColor = vec4(baseFloor * (0.68 + 0.32 * sh) + rayCol, radialFade * 0.94);
      return;
    }

    if (u_unlit == 2) {
      float x = v_worldPos.x + v_worldPos.y;
      float z = v_worldPos.z;
      bool isGris = (u_color.r > 0.70 && u_color.g > 0.78);

      if (u_lightMode == 2) {
        // Photo 7 Exterior Leaded Slate-Indigo Glass Receiving Crisp Raking Stone Cusp Shadows!
        float d1 = abs(fract((x + z) * 0.045) - 0.5);
        float d2 = abs(fract((x - z) * 0.045) - 0.5);
        float saddle = step(0.032, abs(fract(z / 60.0) - 0.5));
        float came = smoothstep(0.03, 0.075, min(d1, d2)) * saddle;
        float sh = sampleShadowPCF(v_shadowCoord, 0.0020);
        vec3 slate = vec3(0.22, 0.27, 0.36) * (0.88 + 0.14 * sin(x * 0.15 + z * 0.11));
        vec3 extGlass = slate * (0.28 + 0.72 * came) * (0.42 + 0.68 * sh);
        outColor = vec4(extGlass, 0.94);
        return;
      }

      vec3 glass = medievalGlassTapestry(x, z, isGris);
      // Photo 4 Dramatic Afternoon Sunbeam Corona & Halation Bloom!
      if (u_lightMode == 1) {
        float dSun = length(vec2((x + 175.0) * 0.85, (z - 490.0) * 0.75));
        float flare = exp(-dSun * 0.0075);
        glass = glass * (1.08 + 0.85 * flare) + vec3(1.0, 0.90, 0.66) * pow(flare, 1.7) * 0.88;
      } else {
        // Warm cathedral backlit radiance boost
        glass *= 1.16;
      }
      outColor = vec4(clamp(glass, 0.0, 1.0), u_alpha);
      return;
    }

    if (u_unlit == 1) {
      outColor = vec4(u_color.rgb, u_alpha);
      return;
    }

    // Mode 0: Carved Tadcaster Magnesian Limestone with Real PCF Shadow Mapping & Cathedral Chiaroscuro!
    vec3 nSmooth = normalize(v_worldNrm);
    vec3 dxp = dFdx(v_worldPos);
    vec3 dyp = dFdy(v_worldPos);
    vec3 nFace = length(cross(dxp, dyp)) > 1e-7 ? normalize(cross(dxp, dyp)) : nSmooth;
    if (dot(nFace, nSmooth) < 0.0) nFace = -nFace;
    vec3 N = normalize(mix(nSmooth, nFace, 0.54));
    if (!gl_FrontFacing) N = -N;

    vec3 V = normalize(u_eye.xyz - v_worldPos);
    float sh = sampleShadowPCF(v_shadowCoord, 0.0024);
    float ashlarGrain = 0.97 + 0.03 * sin(v_worldPos.z * 0.28 + v_worldPos.x * 0.09);

    if (u_lightMode == 2) {
      // Photo 7 Exterior Raking Sunlight: Bright Warm Ivory Limestone + Deep Multi-Order Cavetto & Shadow Contrast!
      vec3 Lsun = normalize(-u_lightDir.xyz);
      vec3 Lsky = normalize(vec3(0.25, -0.45, 0.86));
      float ndl = max(dot(N, Lsun), 0.0);
      float sky = 0.5 + 0.5 * N.z;
      float orderAO = clamp(0.68 + 0.014 * abs(v_worldPos.y), 0.68, 1.08);
      float cavettoShade = 0.82 + 0.18 * abs(N.y);
      vec3 H = normalize(Lsun + V);
      float spec = pow(max(dot(N, H), 0.0), 28.0) * 0.14 * sh;
      vec3 stone = u_color.rgb * vec3(1.03, 1.00, 0.95) * orderAO * cavettoShade * ashlarGrain;
      vec3 lit = stone * (0.20 + 0.18 * sky + 0.72 * ndl * sh + 0.10 * max(dot(N, Lsky), 0.0)) + vec3(spec);
      outColor = vec4(lit, u_alpha);
      return;
    }

    // Photos 1–6 Interior Backlit Cathedral Chiaroscuro:
    // Front (-Y) fillets stand in moody warm-umber silhouette, while 45° cavetto bevels & jamb splays
    // glow with warm transmitted rim-light streaming from the adjacent luminous stained-glass panes!
    vec3 Lback = normalize(-u_lightDir.xyz);
    vec3 Lnave = normalize(vec3(-0.32, -0.82, 0.46));
    float sideGrazing = pow(clamp(1.0 - abs(N.y), 0.0, 1.0), 1.35);
    float rimGlow = sideGrazing * (0.42 + 0.58 * sh);
    float frontSilhouette = max(-N.y, 0.0);
    float naveFill = max(dot(N, Lnave), 0.0);
    float backDirect = max(dot(N, Lback), 0.0) * sh;
    float orderDepth = clamp(0.76 + 0.011 * abs(v_worldPos.y), 0.74, 1.06);

    vec3 warmUmber = u_color.rgb * vec3(0.62, 0.55, 0.48) * orderDepth * ashlarGrain;
    vec3 glassBounceTint = (u_lightMode == 1)
      ? vec3(1.00, 0.80, 0.48)
      : mix(vec3(0.96, 0.78, 0.54), vec3(0.62, 0.76, 0.98), clamp(v_worldPos.z / 950.0, 0.0, 1.0));

    float sunFlareRim = 0.0;
    if (u_lightMode == 1) {
      float dSun = length(vec2(v_worldPos.x + 175.0, v_worldPos.z - 490.0));
      sunFlareRim = exp(-dSun * 0.0065) * (0.35 + 0.65 * sideGrazing);
    }

    vec3 lit = warmUmber * (0.24 + 0.24 * naveFill + 0.32 * backDirect - 0.08 * frontSilhouette)
             + u_color.rgb * glassBounceTint * (0.38 * rimGlow + 0.55 * sunFlareRim);
    outColor = vec4(lit, u_alpha);
  }`;

  let prog = null, shadowProg = null, uLoc = {}, uShadowLoc = {};
  let shadowFbo = null, shadowTex = null, hasShadowFbo = false;
  const gpuMeshes = {};
  let ringMesh = null, cylMesh = null, discMesh = null, floorSlabMesh = null, gridVao = null, gridVertCount = 0;

  function compileShader(type, src) {
    const s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
    return s;
  }

  function createGpuMesh(vertsF32, nrmsF32, idxU16) {
    const hasVao = typeof gl.createVertexArray === "function";
    const vao = hasVao ? gl.createVertexArray() : null;
    if (hasVao) gl.bindVertexArray(vao);
    const vb = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, vb);
    gl.bufferData(gl.ARRAY_BUFFER, vertsF32, gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
    const nb = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, nb);
    gl.bufferData(gl.ARRAY_BUFFER, nrmsF32, gl.STATIC_DRAW);
    gl.enableVertexAttribArray(1);
    gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 0, 0);
    const ib = gl.createBuffer();
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, idxU16, gl.STATIC_DRAW);
    if (hasVao) gl.bindVertexArray(null);
    return { vao, vb, nb, ib, hasVao, count: idxU16.length };
  }

  function buildProceduralBeaconMeshes() {
    const nu = 18, nv = 8, R = 9.5, r = 2.0;
    const v = [], n = [], idx = [];
    for (let i = 0; i <= nu; i++) {
      const u = (i / nu) * Math.PI * 2, cu = Math.cos(u), su = Math.sin(u);
      for (let j = 0; j <= nv; j++) {
        const w = (j / nv) * Math.PI * 2, cw = Math.cos(w), sw = Math.sin(w);
        const rad = R + r * cw;
        v.push(rad * cu, rad * su, r * sw);
        n.push(cw * cu, cw * su, sw);
      }
    }
    for (let i = 0; i < nu; i++) {
      for (let j = 0; j < nv; j++) {
        const a = i * (nv + 1) + j, b = a + nv + 1;
        idx.push(a, b, a + 1, b, b + 1, a + 1);
      }
    }
    ringMesh = createGpuMesh(new Float32Array(v), new Float32Array(n), new Uint16Array(idx));

    const segs = 18, cv = [], cn = [], cidx = [];
    for (let i = 0; i <= segs; i++) {
      const th = (i / segs) * Math.PI * 2;
      const lobe = 1.0 + 0.14 * Math.cos(6.0 * th);
      const cx = lobe * Math.cos(th), cy = lobe * Math.sin(th);
      cv.push(cx, cy, -1.0, cx, cy, 1.0);
      cn.push(Math.cos(th), Math.sin(th), 0, Math.cos(th), Math.sin(th), 0);
    }
    for (let i = 0; i < segs; i++) {
      const a = i * 2;
      cidx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3);
    }
    cylMesh = createGpuMesh(new Float32Array(cv), new Float32Array(cn), new Uint16Array(cidx));

    // Rounded-arch / oval stained-glass pane quad/disc in XZ plane (`[-1..1]` in X, Z)
    const dv = [0, 0, 0], dn = [0, -1, 0], didx = [];
    const dSegs = 20;
    for (let i = 0; i <= dSegs; i++) {
      const a = (i / dSegs) * Math.PI * 2;
      dv.push(Math.cos(a), 0, Math.sin(a));
      dn.push(0, -1, 0);
    }
    for (let i = 1; i <= dSegs; i++) didx.push(0, i, i + 1);
    discMesh = createGpuMesh(new Float32Array(dv), new Float32Array(dn), new Uint16Array(didx));

    // Cathedral Quarry-Tile Floor Receiver Slab at Z = -0.8mm (receives 2048x2048 stone shadows & stained-glass rays!)
    const fs = 520.0;
    floorSlabMesh = createGpuMesh(
      new Float32Array([-fs, -fs, -0.8,  fs, -fs, -0.8,  fs, fs, -0.8,  -fs, fs, -0.8]),
      new Float32Array([0, 0, 1,  0, 0, 1,  0, 0, 1,  0, 0, 1]),
      new Uint16Array([0, 1, 2,  0, 2, 3])
    );

    const gv = [], gn = [];
    const halfSpan = 420;
    for (let g = -halfSpan; g <= halfSpan; g += 30) {
      gv.push(g, -halfSpan, -0.2, g, halfSpan, -0.2);
      gv.push(-halfSpan, g, -0.2, halfSpan, g, -0.2);
      gn.push(0,0,1, 0,0,1, 0,0,1, 0,0,1);
    }
    gridVertCount = gv.length / 3;
    const hasVao = typeof gl.createVertexArray === "function";
    const gvao = hasVao ? gl.createVertexArray() : null;
    if (hasVao) gl.bindVertexArray(gvao);
    const gvb = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, gvb);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(gv), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
    const gnb = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, gnb);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(gn), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(1);
    gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 0, 0);
    if (hasVao) gl.bindVertexArray(null);
    gridVao = { vao: gvao, vb: gvb, nb: gnb, hasVao };
  }

  function drawMesh(mesh, modelMat, rgb, alpha, unlit) {
    gl.uniformMatrix4fv(uLoc.model, false, modelMat);
    gl.uniform4fv(uLoc.color, new Float32Array([rgb[0], rgb[1], rgb[2], 1.0]));
    gl.uniform1f(uLoc.alpha, alpha);
    gl.uniform1i(uLoc.unlit, typeof unlit === "number" ? unlit : (unlit ? 1 : 0));
    if (mesh.hasVao) {
      gl.bindVertexArray(mesh.vao);
    } else {
      gl.bindBuffer(gl.ARRAY_BUFFER, mesh.vb);
      gl.enableVertexAttribArray(0);
      gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
      gl.bindBuffer(gl.ARRAY_BUFFER, mesh.nb);
      gl.enableVertexAttribArray(1);
      gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 0, 0);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, mesh.ib);
    }
    gl.drawElements(gl.TRIANGLES, mesh.count, gl.UNSIGNED_SHORT || 5123, 0);
  }

  function buildPortFrameMat4(pos, nrm, scaleXY, scaleZ) {
    const [n, u, v] = orthoBasis(nrm, [0, 1, 0]);
    return new Float32Array([
      u[0]*scaleXY, u[1]*scaleXY, u[2]*scaleXY, 0,
      v[0]*scaleXY, v[1]*scaleXY, v[2]*scaleXY, 0,
      n[0]*scaleZ,  n[1]*scaleZ,  n[2]*scaleZ,  0,
      pos[0], pos[1], pos[2], 1
    ]);
  }

  function generateAll3DPieceThumbnails() {
    if (!gl || typeof canvas.toDataURL !== "function") return;
    const savedW = canvas.width, savedH = canvas.height;
    const tw = 160, th = 114;
    canvas.width = tw;
    canvas.height = th;
    gl.viewport(0, 0, tw, th);
    gl.enable(gl.DEPTH_TEST);
    gl.disable(gl.BLEND);
    gl.depthMask(true);
    gl.useProgram(prog);
    const idMat = new Float32Array([1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]);

    CATALOG.blocks.forEach(b => {
      const ctr = [
        0.5 * (b.aabb_min[0] + b.aabb_max[0]),
        0.5 * (b.aabb_min[1] + b.aabb_max[1]),
        0.5 * (b.aabb_max[2] + b.aabb_min[2])
      ];
      const span = Math.max(b.aabb_max[0]-b.aabb_min[0], b.aabb_max[1]-b.aabb_min[1], b.aabb_max[2]-b.aabb_min[2], 62.0);
      const dist = span * 1.82;
      const eye = [ctr[0] - dist * 0.55, ctr[1] - dist * 0.80, ctr[2] + dist * 0.50];

      gl.clearColor(0.08, 0.105, 0.155, 1.0);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      const vp = mat4Mul(mat4Perspective(36 * Math.PI / 180, tw / th, 5.0, 2000.0), mat4LookAt(eye, ctr, [0, 0, 1]));
      gl.uniformMatrix4fv(uLoc.mvp, false, vp);
      gl.uniformMatrix4fv(uLoc.lightVP, false, idMat);
      gl.uniform4fv(uLoc.eye, new Float32Array([eye[0], eye[1], eye[2], 1.0]));
      gl.uniform4fv(uLoc.lightDir, new Float32Array([0.45, 0.62, -0.64, 0.0]));
      gl.uniform1i(uLoc.lightMode, 2);
      gl.uniform1i(uLoc.hasShadow, 0);
      drawMesh(gpuMeshes[b.code], idMat, b._rgb, 1.0, false);

      b.ports.forEach(p => {
        let col = [0.95, 0.72, 0.24];
        if (p.family === "ARCH_RADIAL") col = [0.95, 0.52, 0.20];
        else if (p.family === "TRACERY_44MM") col = [0.22, 0.76, 0.98];
        drawMesh(ringMesh, buildPortFrameMat4(vAdd(p.pos, vScale(p.normal, 1.2)), p.normal, 0.52, 0.52), col, 1.0, true);
      });
      try { THUMB_URLS[b.code] = canvas.toDataURL("image/png"); } catch (_) {}
    });
    canvas.width = savedW;
    canvas.height = savedH;
  }

  if (gl) {
    prog = gl.createProgram();
    gl.attachShader(prog, compileShader(gl.VERTEX_SHADER, VS_SRC));
    gl.attachShader(prog, compileShader(gl.FRAGMENT_SHADER, FS_SRC));
    gl.linkProgram(prog);
    uLoc = {
      mvp: gl.getUniformLocation(prog, "u_mvp"),
      model: gl.getUniformLocation(prog, "u_model"),
      lightVP: gl.getUniformLocation(prog, "u_lightVP"),
      color: gl.getUniformLocation(prog, "u_color"),
      alpha: gl.getUniformLocation(prog, "u_alpha"),
      eye: gl.getUniformLocation(prog, "u_eye"),
      lightDir: gl.getUniformLocation(prog, "u_lightDir"),
      unlit: gl.getUniformLocation(prog, "u_unlit"),
      lightMode: gl.getUniformLocation(prog, "u_lightMode"),
      hasShadow: gl.getUniformLocation(prog, "u_hasShadow"),
      shadowMap: gl.getUniformLocation(prog, "u_shadowMap")
    };

    shadowProg = gl.createProgram();
    gl.attachShader(shadowProg, compileShader(gl.VERTEX_SHADER, SHADOW_VS_SRC));
    gl.attachShader(shadowProg, compileShader(gl.FRAGMENT_SHADER, SHADOW_FS_SRC));
    gl.linkProgram(shadowProg);
    uShadowLoc = {
      lightVP: gl.getUniformLocation(shadowProg, "u_lightVP"),
      model: gl.getUniformLocation(shadowProg, "u_model")
    };

    if (typeof gl.createFramebuffer === "function" && typeof gl.createTexture === "function" && typeof gl.framebufferTexture2D === "function" && gl.DEPTH_COMPONENT24) {
      try {
        shadowTex = gl.createTexture();
        gl.bindTexture(gl.TEXTURE_2D, shadowTex);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, 2048, 2048, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        shadowFbo = gl.createFramebuffer();
        gl.bindFramebuffer(gl.FRAMEBUFFER, shadowFbo);
        gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, shadowTex, 0);
        if (typeof gl.drawBuffers === "function") gl.drawBuffers([gl.NONE]);
        if (typeof gl.readBuffer === "function") gl.readBuffer(gl.NONE);
        hasShadowFbo = (gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE);
        gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      } catch (_) {
        hasShadowFbo = false;
        gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      }
    }

    CATALOG.blocks.forEach(b => {
      const vf32 = decodeFloat16Array(b64ToBytes(b.mesh_b64.v_f16));
      const ni8 = new Int8Array(b64ToBytes(b.mesh_b64.n_i8).buffer);
      const nf32 = new Float32Array(ni8.length);
      for (let i = 0; i < ni8.length; i++) nf32[i] = ni8[i] / 127.0;
      const fBytes = b64ToBytes(b.mesh_b64.f_u16);
      const fu16 = new Uint16Array(fBytes.buffer, fBytes.byteOffset, fBytes.byteLength >> 1);
      b._vf32 = vf32;
      b._fu16 = fu16;
      gpuMeshes[b.code] = createGpuMesh(vf32, nf32, fu16);
    });
    buildProceduralBeaconMeshes();
    generateAll3DPieceThumbnails();
  }

  function getCameraState() {
    const rect = canvas.getBoundingClientRect();
    const w = Math.max(rect.width, 320), h = Math.max(rect.height, 240);
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    }
    const ce = Math.cos(state.camElev), se = Math.sin(state.camElev);
    const eye = [
      state.camTarget[0] + state.camDist * ce * Math.sin(state.camAzim),
      state.camTarget[1] - state.camDist * ce * Math.cos(state.camAzim),
      state.camTarget[2] + state.camDist * se
    ];
    const fov = (state.fovDeg || 38.0) * Math.PI / 180;
    const proj = mat4Perspective(fov, canvas.width / canvas.height, 8.0, 9000.0);
    const view = mat4LookAt(eye, state.camTarget, [0, 0, 1]);
    return { eye, proj, view, vp: mat4Mul(proj, view), w, h };
  }

  function projectWorldToCss(wp, vp, w, h) {
    const cx = vp[0]*wp[0] + vp[4]*wp[1] + vp[8]*wp[2] + vp[12];
    const cy = vp[1]*wp[0] + vp[5]*wp[1] + vp[9]*wp[2] + vp[13];
    const cz = vp[2]*wp[0] + vp[6]*wp[1] + vp[10]*wp[2] + vp[14];
    const cw = vp[3]*wp[0] + vp[7]*wp[1] + vp[11]*wp[2] + vp[15];
    if (cw <= 0.1) return null;
    return { x: (cx / cw * 0.5 + 0.5) * w, y: (0.5 - cy / cw * 0.5) * h, depth: cz / cw };
  }

  function screenRay(mx, my, eye, w, h) {
    const fov = 38 * Math.PI / 180, aspect = w / h, tanHalf = Math.tan(fov * 0.5);
    const ndcX = (mx / w) * 2.0 - 1.0, ndcY = 1.0 - (my / h) * 2.0;
    const fwd = vNorm(vSub(state.camTarget, eye));
    const right = vNorm(vCross(fwd, [0, 0, 1]));
    const up = vCross(right, fwd);
    return { origin: eye, dir: vNorm(vAdd(fwd, vAdd(vScale(right, ndcX * aspect * tanHalf), vScale(up, ndcY * tanHalf)))) };
  }

  function updateHoverSnap() {
    if (state.pointerX < 0 || state.isDragging || state.drawerOpen) return;
    const cam = getCameraState();
    const spec = BLOCKS_BY_CODE[state.selectedCode];
    if (!spec) return;

    if (state.deleteMode) {
      const hitIdx = pickPlacedStoneAtScreen(state.pointerX, state.pointerY, cam);
      state.hoveredBlockIdx = hitIdx;
      state.hoveredSnap = null;
      const sb = document.getElementById("snapBadge");
      if (sb) {
        if (hitIdx >= 0) {
          const hitInst = state.placed[hitIdx];
          const hitSpec = BLOCKS_BY_CODE[hitInst.code];
          sb.textContent = "🗑 Click to DELETE " + hitInst.code + " (" + (hitSpec ? hitSpec.short_name : "") + ")";
        } else {
          sb.textContent = "🗑 Eraser Active: Hover directly over any stone piece and Left-Click to delete it (press D to exit)";
        }
      }
      return;
    }

    state.hoveredBlockIdx = -1;

    // --- Core-Sphere Collision & Simultaneous Multi-Port Loop-Closure Evaluators ---
    function checkCoreCollision(candSpec, R, t, ignoreInstIdx) {
      const cPts = candSpec.core_sample_pts || [];
      if (cPts.length === 0 || state.placed.length === 0) return false;
      const wPts = cPts.map(p => vAdd(mat3MulVec(R, p), t));
      for (let bi = 0; bi < state.placed.length; bi++) {
        if (bi === ignoreInstIdx) continue;
        const other = state.placed[bi];
        const oSpec = BLOCKS_BY_CODE[other.code];
        if (!oSpec || !oSpec.core_sample_pts) continue;
        // Quick center distance reject (> 230 mm)
        if (vLen(vSub(t, other.t)) > 235.0) continue;
        const oPts = oSpec.core_sample_pts;
        for (let i = 0; i < wPts.length; i += 2) {
          const wp = wPts[i];
          for (let j = 0; j < oPts.length; j += 2) {
            const op = vAdd(mat3MulVec(other.R, oPts[j]), other.t);
            if (Math.hypot(wp[0] - op[0], wp[1] - op[1], wp[2] - op[2]) < 5.2) return true;
          }
        }
      }
      return false;
    }

    function solveBestSnapForTarget(candSpec, wp) {
      // Centroid of existing placed structure (guides corner vault springers inward toward 3D cage center!)
      let cx = 0, cy = 0;
      if (state.placed.length > 0) {
        state.placed.forEach(inst => { cx += inst.t[0]; cy += inst.t[1]; });
        cx /= state.placed.length; cy /= state.placed.length;
      }

      const candidatePortIndices = [];
      const prefIdx = state.selectedPortIdx % candSpec.ports.length;
      if (portsCompatible(candSpec.ports[prefIdx], wp.port).ok) candidatePortIndices.push(prefIdx);
      if (state.autofitMode && !state.manualPortLock) {
        for (let pi = 0; pi < candSpec.ports.length; pi++) {
          if (pi !== prefIdx && portsCompatible(candSpec.ports[pi], wp.port).ok) candidatePortIndices.push(pi);
        }
      }
      if (candidatePortIndices.length === 0) return null;

      const baseAngles = state.autofitMode ? [0,15,30,45,60,75,90,105,120,135,150,165,180,195,210,225,240,255,270,285,300,315,330,345] : [0];
      let best = null, bestScore = -1e9;

      for (let ci = 0; ci < candidatePortIndices.length; ci++) {
        const pIdx = candidatePortIndices[ci];
        const sPort = candSpec.ports[pIdx];
        const compat = portsCompatible(sPort, wp.port);

        for (let ai = 0; ai < baseAngles.length; ai++) {
          const baseTw = baseAngles[ai];
          const al = se3AlignPortToTarget(sPort.pos, sPort.normal, sPort.tangent, wp.wPos, wp.wNrm, wp.wTan, baseTw);
          const collides = checkCoreCollision(candSpec, al.R, al.t, -1);

          // Count simultaneous multi-port loop closures (e.g. 4-Way Vault Boss, Bifora Arch, Keystone)!
          const extraLocks = [];
          for (let opi = 0; opi < candSpec.ports.length; opi++) {
            if (opi === pIdx) continue;
            const op = candSpec.ports[opi];
            const owPos = vAdd(mat3MulVec(al.R, op.pos), al.t);
            const owNrm = mat3MulVec(al.R, op.normal);
            for (let k = 0; k < state.openPorts.length; k++) {
              const twp = state.openPorts[k];
              if (twp.bIdx === wp.bIdx && twp.pIdx === wp.pIdx) continue;
              if (twp.port.polarity === op.polarity) continue;
              if (vLen(vSub(owPos, twp.wPos)) < 22.0 && vDot(owNrm, twp.wNrm) < -0.62) {
                extraLocks.push(twp.wPos);
                break;
              }
            }
          }

          let score = (compat.native ? 40.0 : 0.0) + (pIdx === prefIdx ? 12.0 : 0.0);
          score += extraLocks.length * 1800.0;
          if (collides) score -= 5000.0;
          if (baseTw === 0) score += 8.0; // deterministic tie-break

          // Upright gravity preference (`local +Z` pointing upward rather than upside-down)
          const localZinWorld = mat3MulVec(al.R, [0, 0, 1]);
          score += localZinWorld[2] * 95.0;
          // For arch voussoirs (`YM-ARC-02`), curve inward/upward (`local +X` has inward curvature):
          if (candSpec.code === "YM-ARC-02") {
            const topBedW = vAdd(mat3MulVec(al.R, [7.05, 0, 53.54]), al.t);
            if (topBedW[2] > wp.wPos[2] + 15.0) score += 85.0;
            const dCentBefore = Math.hypot(wp.wPos[0] - cx, wp.wPos[1] - cy);
            const dCentAfter  = Math.hypot(topBedW[0] - cx, topBedW[1] - cy);
            if (dCentBefore > 20.0 && dCentAfter < dCentBefore) score += 65.0;
          }
          // For 5-Way Tas-de-Charge (`YM-VLT-02`) & Skewbacks (`YM-ARC-01`), aim ribs inward toward 3D cage center!
          if (candSpec.code === "YM-VLT-02" && state.placed.length >= 2) {
            const diagDir = mat3MulVec(al.R, [0.707, 0.707, 0]);
            const toCenter = vNorm([cx - al.t[0], cy - al.t[1], 0]);
            if (Math.hypot(cx - al.t[0], cy - al.t[1]) > 25.0) {
              score += vDot(diagDir, toCenter) * 260.0;
            }
          }

          if (score > bestScore) {
            bestScore = score;
            best = { pIdx, sPort, baseTw, compat, extraLocks };
          }
        }
      }
      if (!best) return null;

      // Apply user's live rotation offset (`state.twistDeg` via R / +60° / +90° / Flip) on top of Autofit!
      const finalTw = (best.baseTw + state.twistDeg) % 360;
      const finalAl = se3AlignPortToTarget(best.sPort.pos, best.sPort.normal, best.sPort.tangent, wp.wPos, wp.wNrm, wp.wTan, finalTw);
      const finalCollides = checkCoreCollision(candSpec, finalAl.R, finalAl.t, -1);

      // Recompute extra simultaneous multi-port locks at `finalTw`
      const finalExtraLocks = [];
      for (let opi = 0; opi < candSpec.ports.length; opi++) {
        if (opi === best.pIdx) continue;
        const op = candSpec.ports[opi];
        const owPos = vAdd(mat3MulVec(finalAl.R, op.pos), finalAl.t);
        const owNrm = mat3MulVec(finalAl.R, op.normal);
        for (let k = 0; k < state.openPorts.length; k++) {
          const twp = state.openPorts[k];
          if (twp.bIdx === wp.bIdx && twp.pIdx === wp.pIdx) continue;
          if (twp.port.polarity === op.polarity) continue;
          if (vLen(vSub(owPos, twp.wPos)) < 22.0 && vDot(owNrm, twp.wNrm) < -0.62) {
            finalExtraLocks.push(twp.wPos);
            break;
          }
        }
      }

      return {
        pIdx: best.pIdx,
        sPort: best.sPort,
        finalTw,
        R: finalAl.R,
        t: finalAl.t,
        valid: !finalCollides,
        usesPin: best.sPort.requires_pin || wp.port.requires_pin,
        extraLocks: finalExtraLocks
      };
    }

    // Find closest open port on screen that has ANY compatible port on `spec`
    let bestTargetWp = null, bestPxScore = 40.0;
    for (let i = 0; i < state.openPorts.length; i++) {
      const wp = state.openPorts[i];
      const anyCompat = spec.ports.some(sp => portsCompatible(sp, wp.port).ok);
      if (!anyCompat) continue;
      const scr = projectWorldToCss(wp.wPos, cam.vp, cam.w, cam.h);
      if (!scr) continue;
      const dPx = Math.hypot(scr.x - state.pointerX, scr.y - state.pointerY);
      if (dPx < 40.0 && dPx < bestPxScore) { bestPxScore = dPx; bestTargetWp = wp; }
    }

    if (bestTargetWp) {
      const sol = solveBestSnapForTarget(spec, bestTargetWp);
      if (sol) {
        const lockTotal = 1 + sol.extraLocks.length;
        const prefix = !sol.valid
          ? "⚠ Collision Blocked (Press R to Rotate): "
          : (lockTotal > 1
              ? ("✨ Autofit Multi-Lock (" + lockTotal + " Ports!): ")
              : (sol.usesPin ? "✓ Snap Ø1/4\" Blade-Joggle: " : "✓ Snap Solid 6-Lobe Torx (0-Pin): "));
        state.hoveredSnap = {
          mode: "port", R: sol.R, t: sol.t, targetNormal: bestTargetWp.wNrm,
          valid: sol.valid, usesPin: sol.usesPin, extraLocks: sol.extraLocks,
          srcPortId: sol.sPort.port_id, finalTwist: sol.finalTw,
          label: prefix + bestTargetWp.blockCode + "." + bestTargetWp.port.port_id + " ← " + spec.code + "." + sol.sPort.port_id + " (" + sol.finalTw + "°)"
        };
        const sb = document.getElementById("snapBadge");
        if (sb) sb.textContent = state.hoveredSnap.label;
        return;
      }
    }

    // Ground Grid Placement (`Z = 0` Modular 30mm / 60mm Cathedral Table!)
    const ray = screenRay(state.pointerX, state.pointerY, cam.eye, cam.w, cam.h);
    if (Math.abs(ray.dir[2]) > 1e-4) {
      const tHit = -ray.origin[2] / ray.dir[2];
      if (tHit > 0 && tHit < 5200) {
        const hx = ray.origin[0] + tHit * ray.dir[0], hy = ray.origin[1] + tHit * ray.dir[1];
        if (Math.abs(hx) <= 420 && Math.abs(hy) <= 420) {
          const gx = Math.round(hx / 30.0) * 30.0, gy = Math.round(hy / 30.0) * 30.0;
          const th = state.twistDeg * Math.PI / 180.0;
          const R = [[Math.cos(th), -Math.sin(th), 0], [Math.sin(th), Math.cos(th), 0], [0, 0, 1]];
          const botPort = spec.ports.find(p => p.normal[2] < -0.9);
          const tz = botPort ? Math.max(0.0, -botPort.pos[2]) : Math.round(Math.max(0.0, -spec.aabb_min[2] - 2.0));
          const t = [gx, gy, tz];
          const collides = checkCoreCollision(spec, R, t, -1);
          state.hoveredSnap = {
            mode: "ground", R, t, targetNormal: [0, 0, 1], valid: !collides, usesPin: false, extraLocks: [],
            label: (collides ? "⚠ Ground Overlap Blocked at [" : "✓ Ground Grid [") + gx + ", " + gy + " mm, " + state.twistDeg + "°] • Place " + spec.code + " (" + spec.short_name + ")"
          };
          const sb = document.getElementById("snapBadge");
          if (sb) sb.textContent = state.hoveredSnap.label;
          return;
        }
      }
    }
    state.hoveredSnap = null;
  }

  function pushUndo() {
    state.undoStack.push(JSON.stringify(state.placed));
    if (state.undoStack.length > 50) state.undoStack.shift();
    state.redoStack = [];
  }

  function deleteAtIndex(idx) {
    if (idx < 0 || idx >= state.placed.length) return;
    pushUndo();
    state.placed.splice(idx, 1);
    state.hoveredBlockIdx = -1;
    recomputeGraphAndStats();
    updateHoverSnap();
  }

  function placeHoveredBlock() {
    if (state.deleteMode) {
      if (state.hoveredBlockIdx >= 0) deleteAtIndex(state.hoveredBlockIdx);
      return;
    }
    if (!state.hoveredSnap || !state.hoveredSnap.valid) return;
    pushUndo();
    state.placed.push({
      id: "blk_" + (++state.nextId),
      code: state.selectedCode,
      R: state.hoveredSnap.R,
      t: state.hoveredSnap.t,
      animBornMs: performance.now(),
      animDir: state.hoveredSnap.targetNormal
    });
    recomputeGraphAndStats();
    updateHoverSnap();
  }

  function syncLightModeUI() {
    const el = document.getElementById("btnLightMode");
    if (!el) return;
    const inl = !!document.getElementById("inlineLibraryDrawer");
    const namesFull = ["🕯 Light: Cathedral (L)", "☀️ Light: Sunbeam (L)", "🏛 Light: Exterior (L)"];
    const namesShort = ["🕯 Cathedral", "☀️ Sunbeam", "🏛 Exterior"];
    el.textContent = inl ? namesShort[state.lightMode] : namesFull[state.lightMode];
  }

  function loadPreset(presetId) {
    state.activePresetId = presetId;
    if (presetId === "window_4_great_east_perpendicular") state.lightMode = 1;
    else if (presetId === "chapter_house_vault" || presetId === "gothic_3d_cage_pavilion" || presetId === "flying_buttress_gargoyle" || presetId === "blank_table" || presetId === "empty_plinth") state.lightMode = 2;
    else state.lightMode = 0;
    syncLightModeUI();
    if (presetId === "blank_table") {
      state.placed = [];
      state.camTarget = [0, 0, 110];
      state.camDist = 640;
      state.camAzim = -0.62;
      state.camElev = 0.36;
    } else if (presetId === "empty_plinth") {
      state.placed = [{
        id: "seed_plinth", code: "YM-FDN-01",
        R: [[1,0,0],[0,1,0],[0,0,1]], t: [0, 0, 0],
        animBornMs: performance.now(), animDir: [0, 0, 1]
      }];
      state.camTarget = [0, 0, 90];
      state.camDist = 520;
      state.camAzim = -0.45;
      state.camElev = 0.30;
    } else {
      const pr = CATALOG.presets.find(p => p.preset_id === presetId) || CATALOG.presets[0];
      const now = performance.now();
      state.placed = pr.blocks.map((b, idx) => ({
        id: b.id, code: b.code,
        R: b.R.map(r => r.slice()), t: b.t.slice(),
        animBornMs: now + idx * 5, animDir: [0, 0, 1]
      }));
      if (presetId === "chapter_house_vault" || presetId === "gothic_3d_cage_pavilion" || presetId === "flying_buttress_gargoyle") {
        state.camAzim = -0.68; state.camElev = 0.34;
      } else {
        state.camAzim = -0.14; state.camElev = 0.08;
      }
      autoFrameCamera();
    }
    state.undoStack = [];
    state.redoStack = [];
    recomputeGraphAndStats();
  }

  function syncDeleteButtonUI() {
    const el = document.getElementById("btnDeleteMode");
    if (!el) return;
    const isInline = !!document.getElementById("inlineLibraryDrawer");
    if (state.deleteMode) {
      el.textContent = isInline ? "🗑 Eraser ON" : "🗑 Eraser: ON (Click Stone)";
      el.className = isInline
        ? "px-2 py-1 rounded-md border border-red-500 bg-red-500/25 text-red-400 font-semibold"
        : "px-3 py-1.5 rounded-lg border-2 border-red-500 bg-red-500/20 text-red-400 font-semibold transition";
      canvas.style.cursor = "pointer";
    } else {
      el.textContent = isInline ? "🗑 Eraser" : "🗑 Eraser: Off (D)";
      el.className = isInline
        ? "px-2 py-1 rounded-md border border-[var(--card-border)] bg-[var(--card)] font-medium"
        : "px-3 py-1.5 rounded-lg border border-[var(--border)] hover:bg-[var(--secondary)] font-semibold transition";
      canvas.style.cursor = "crosshair";
    }
  }

  function setDrawerOpen(open) {
    state.drawerOpen = open;
    const dr = document.getElementById("inlineLibraryDrawer");
    if (dr && dr.style) dr.style.display = open ? "flex" : "none";
  }

  function syncSelectedBlockUI() {
    const spec = BLOCKS_BY_CODE[state.selectedCode] || CATALOG.blocks[0];
    if (!spec) return;
    state.selectedPortIdx = state.selectedPortIdx % spec.ports.length;
    const p = spec.ports[state.selectedPortIdx];
    const hasPin = spec.ports.some(pt => pt.requires_pin);

    const elCode = document.getElementById("selCode");
    if (elCode) elCode.textContent = spec.code + " · " + spec.ports.length + "p";
    const elThumb = document.getElementById("selThumbImg");
    if (elThumb && THUMB_URLS[spec.code]) elThumb.src = THUMB_URLS[spec.code];
    const elInlLbl = document.getElementById("inlineActiveLabel");
    if (elInlLbl) elInlLbl.textContent = spec.short_name;

    const elReg = document.getElementById("selRegime");
    if (elReg) {
      elReg.textContent = hasPin ? "Ø1/4\" V-Joggle" : "0-Pin Torx";
      elReg.className = hasPin
        ? "px-1.5 py-0.5 rounded bg-sky-500/15 text-sky-400 font-mono text-xs"
        : "px-1.5 py-0.5 rounded bg-amber-500/15 text-amber-500 font-mono text-xs";
    }
    const elName = document.getElementById("selName");
    if (elName) elName.textContent = spec.name;
    const elProv = document.getElementById("selProv");
    if (elProv) elProv.textContent = spec.york_provenance;
    const elCyc = document.getElementById("btnCyclePort");
    if (elCyc) {
      elCyc.textContent = document.getElementById("inlineLibraryDrawer")
        ? ("Port " + (state.selectedPortIdx + 1) + "/" + spec.ports.length)
        : ("⊙ Port: " + (state.selectedPortIdx + 1) + "/" + spec.ports.length + " (F)");
    }
    const elTw = document.getElementById("twistReadout");
    if (elTw) elTw.textContent = "Twist: " + state.twistDeg + "°";
    const elSp = document.getElementById("srcPortReadout");
    if (elSp) elSp.textContent = "Via: " + p.port_id + " (" + p.polarity[0] + ")";

    qsa(".brick-card").forEach(btn => {
      const active = btn.getAttribute("data-code") === state.selectedCode;
      const isDarkDrawer = btn.getAttribute("data-drawer") === "1";
      if (isDarkDrawer) {
        btn.className = active
          ? "brick-card text-left p-1.5 rounded-lg border-2 border-amber-400 bg-amber-500/20 text-white transition"
          : "brick-card text-left p-1.5 rounded-lg border border-white/15 hover:border-amber-400/60 bg-white/5 text-white transition";
      } else {
        btn.className = active
          ? "brick-card text-left p-1.5 rounded-lg border-2 border-amber-500 bg-amber-500/10 transition"
          : "brick-card text-left p-1.5 rounded-lg border border-[var(--border)] hover:border-amber-500/50 bg-[var(--background)] transition";
      }
    });
  }

  function populateGridContainer(container, isDarkDrawer) {
    if (!container || typeof container.appendChild !== "function") return;
    container.innerHTML = "";
    CATALOG.blocks
      .filter(b => state.familyFilter === "all" || b.family_id === state.familyFilter)
      .forEach(b => {
        const hasPin = b.ports.some(p => p.requires_pin);
        const btn = document.createElement("button");
        btn.setAttribute("data-code", b.code);
        btn.setAttribute("data-drawer", isDarkDrawer ? "1" : "0");
        const thumbSrc = THUMB_URLS[b.code] || "";
        const imgTag = thumbSrc
          ? '<img src="' + thumbSrc + '" alt="" class="w-full h-14 object-contain rounded bg-black/35 mb-1" />'
          : '';
        btn.innerHTML =
          imgTag +
          '<div class="flex items-center justify-between gap-1">' +
            '<span class="font-mono font-bold text-xs text-amber-400">' + b.code.replace("YM-", "") + '</span>' +
            '<span class="text-xs font-mono opacity-70">' + b.ports.length + 'p</span>' +
          '</div>' +
          '<div class="text-xs font-semibold truncate">' + b.short_name + '</div>' +
          '<div class="text-xs font-mono truncate ' + (hasPin ? 'text-sky-400' : 'text-emerald-400') + '">' +
            (hasPin ? 'Ø1/4" V-Jog' : '0-Pin Torx') +
          '</div>';
        btn.addEventListener("click", () => {
          state.selectedCode = b.code;
          state.selectedPortIdx = 0;
          state.deleteMode = false;
          syncDeleteButtonUI();
          setDrawerOpen(false);
          syncSelectedBlockUI();
          updateHoverSnap();
        });
        container.appendChild(btn);
      });
  }

  function renderBrickPalette() {
    if (typeof document.createElement !== "function") {
      syncSelectedBlockUI();
      return;
    }
    populateGridContainer(document.getElementById("brickGrid"), false);
    populateGridContainer(document.getElementById("inlineBrickGrid"), true);
    syncSelectedBlockUI();
  }

  qsa(".fam-tab").forEach(btn => {
    btn.addEventListener("click", () => {
      state.familyFilter = btn.getAttribute("data-fam");
      const inInline = !!document.getElementById("inlineLibraryDrawer");
      qsa(".fam-tab").forEach(t => {
        const on = t.getAttribute("data-fam") === state.familyFilter;
        t.className = inInline
          ? (on ? "fam-tab px-2 py-0.5 rounded font-semibold bg-amber-500 text-black" : "fam-tab px-2 py-0.5 rounded text-white/75 hover:text-white")
          : (on ? "fam-tab px-2 py-1 rounded-md font-semibold bg-amber-500/20 text-amber-500" : "fam-tab px-2 py-1 rounded-md text-[var(--muted-foreground)] hover:text-[var(--foreground)]");
      });
      renderBrickPalette();
    });
  });

  function bindBtn(id, fn) {
    const el = document.getElementById(id);
    if (el) el.addEventListener("click", fn);
  }

  bindBtn("btnAutofit", () => {
    state.autofitMode = !state.autofitMode;
    state.manualPortLock = false;
    const el = document.getElementById("btnAutofit");
    if (el) {
      const inl = !!document.getElementById("inlineLibraryDrawer");
      el.textContent = inl ? (state.autofitMode ? "✨ Auto" : "Manual") : (state.autofitMode ? "✨ Autofit: On (A)" : "✨ Autofit: Off (A)");
      el.className = state.autofitMode
        ? (inl ? "px-1.5 py-1 rounded-md border border-emerald-500/40 bg-emerald-500/15 text-emerald-400 font-semibold" : "px-2.5 py-1.5 rounded-lg border border-emerald-500/40 bg-emerald-500/15 text-emerald-400 font-semibold transition")
        : (inl ? "px-1.5 py-1 rounded-md border border-[var(--card-border)] bg-[var(--card)] opacity-75" : "px-2.5 py-1.5 rounded-lg border border-[var(--border)] opacity-75 transition");
    }
    updateHoverSnap();
  });
  bindBtn("btnToggleDrawer", () => setDrawerOpen(!state.drawerOpen));
  bindBtn("btnCloseDrawer", () => setDrawerOpen(false));
  bindBtn("btnRot60", () => { state.twistDeg = (state.twistDeg + 60) % 360; syncSelectedBlockUI(); updateHoverSnap(); });
  bindBtn("btnRot90", () => { state.twistDeg = (state.twistDeg + 90) % 360; syncSelectedBlockUI(); updateHoverSnap(); });
  bindBtn("btnFlip180", () => { state.twistDeg = (state.twistDeg + 180) % 360; syncSelectedBlockUI(); updateHoverSnap(); });
  bindBtn("btnCyclePort", () => {
    const spec = BLOCKS_BY_CODE[state.selectedCode];
    state.selectedPortIdx = (state.selectedPortIdx + 1) % spec.ports.length;
    state.manualPortLock = true;
    syncSelectedBlockUI();
    updateHoverSnap();
  });
  bindBtn("btnGlass", () => {
    state.glassMode = !state.glassMode;
    const el = document.getElementById("btnGlass");
    if (el) {
      const inl = !!document.getElementById("inlineLibraryDrawer");
      el.textContent = inl ? (state.glassMode ? "🎨 Glass" : "🎨 Off") : (state.glassMode ? "🎨 Glass: On (G)" : "🎨 Glass: Off (G)");
    }
  });
  bindBtn("btnLightMode", () => {
    state.lightMode = (state.lightMode + 1) % 3;
    syncLightModeUI();
  });
  bindBtn("btnXray", () => {
    state.xrayMode = !state.xrayMode;
    const el = document.getElementById("btnXray");
    if (el) el.textContent = el.textContent.includes("X-Ray:") ? (state.xrayMode ? "🔬 X-Ray: On" : "🔬 X-Ray: Off") : (state.xrayMode ? "X-Ray ✓" : "X-Ray");
  });
  bindBtn("btnDeleteMode", () => {
    state.deleteMode = !state.deleteMode;
    setDrawerOpen(false);
    syncDeleteButtonUI();
    updateHoverSnap();
  });
  bindBtn("btnUndo", () => {
    if (state.undoStack.length === 0) return;
    state.redoStack.push(JSON.stringify(state.placed));
    state.placed = JSON.parse(state.undoStack.pop());
    recomputeGraphAndStats();
    updateHoverSnap();
  });
  bindBtn("btnRedo", () => {
    if (state.redoStack.length === 0) return;
    state.undoStack.push(JSON.stringify(state.placed));
    state.placed = JSON.parse(state.redoStack.pop());
    recomputeGraphAndStats();
    updateHoverSnap();
  });
  bindBtn("btnExport", () => {
    const blob = new Blob([JSON.stringify({ system: CATALOG.system_version, placed_blocks: state.placed }, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "york_minster_window_build.json";
    a.click();
  });
  bindBtn("btnNextBranch", () => {
    const spec = BLOCKS_BY_CODE[state.selectedCode];
    const srcPort = spec.ports[state.selectedPortIdx % spec.ports.length];
    const compatOpen = state.openPorts.filter(wp => portsCompatible(srcPort, wp.port).ok);
    if (compatOpen.length === 0) return;
    state.branchCycleIdx = (state.branchCycleIdx + 1) % compatOpen.length;
    const wp = compatOpen[state.branchCycleIdx];
    const aligned = se3AlignPortToTarget(srcPort.pos, srcPort.normal, srcPort.tangent, wp.wPos, wp.wNrm, wp.wTan, state.twistDeg);
    state.hoveredSnap = {
      mode: "port", R: aligned.R, t: aligned.t, targetNormal: wp.wNrm, valid: true,
      usesPin: srcPort.requires_pin || wp.port.requires_pin,
      label: "⇥ Port #" + (state.branchCycleIdx + 1) + "/" + compatOpen.length + ": " + wp.blockCode + "." + wp.port.port_id + " (Click or Enter to Snap!)"
    };
    const sb = document.getElementById("snapBadge");
    if (sb) sb.textContent = state.hoveredSnap.label;
  });

  // Wire Parametric Window Synthesizer controls
  const genL = document.getElementById("genLights");
  const genLV = document.getElementById("genLightsVal");
  if (genL && genLV) genL.addEventListener("input", () => { genLV.textContent = genL.value; });
  const genT = document.getElementById("genTiers");
  const genTV = document.getElementById("genTiersVal");
  if (genT && genTV) genT.addEventListener("input", () => { genTV.textContent = genT.value; });

  bindBtn("btnGenerateWindow", () => {
    const styleEl = document.getElementById("genStyle");
    const lEl = document.getElementById("genLights");
    const tEl = document.getElementById("genTiers");
    const trEl = document.getElementById("genTransoms");
    const st = styleEl ? styleEl.value : "curvilinear";
    const nl = Math.max(2, Math.min(9, parseInt(lEl ? lEl.value : "5", 10) || 5));
    const nt = Math.max(1, Math.min(4, parseInt(tEl ? tEl.value : "2", 10) || 2));
    const ntr = parseInt(trEl ? trEl.value : (st === "perpendicular" ? "1" : "0"), 10) || 0;
    setDrawerOpen(false);
    synthesizeCustomWindow(st, nl, nt, ntr);
  });

  qsa(".cam-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      const mode = btn.getAttribute("data-cam");
      if (mode === "front") { state.camAzim = 0.0; state.camElev = 0.04; }
      else if (mode === "top") { state.camAzim = 0.0; state.camElev = 1.38; }
      else { state.camAzim = -0.52; state.camElev = 0.28; }
    });
  });

  const prSel = document.getElementById("presetSelect");
  if (prSel) prSel.addEventListener("change", () => loadPreset(prSel.value));

  canvas.addEventListener("contextmenu", e => e.preventDefault());
  canvas.addEventListener("pointerdown", e => {
    const rect = canvas.getBoundingClientRect();
    state.pointerX = e.clientX - rect.left;
    state.pointerY = e.clientY - rect.top;
    state.isDragging = true;
    state.dragMoved = false;
    state.dragButton = e.button;
    state.lastMouse = [e.clientX, e.clientY];
    canvas.setPointerCapture(e.pointerId);
  });

  canvas.addEventListener("pointermove", e => {
    const rect = canvas.getBoundingClientRect();
    state.pointerX = e.clientX - rect.left;
    state.pointerY = e.clientY - rect.top;
    if (state.isDragging) {
      const dx = e.clientX - state.lastMouse[0], dy = e.clientY - state.lastMouse[1];
      if (Math.hypot(dx, dy) > 3) state.dragMoved = true;
      state.lastMouse = [e.clientX, e.clientY];
      if (state.dragButton === 2 || e.shiftKey) {
        const panScale = state.camDist * 0.0012;
        const ca = Math.cos(state.camAzim), sa = Math.sin(state.camAzim);
        state.camTarget[0] -= dx * ca * panScale;
        state.camTarget[1] -= dx * sa * panScale;
        state.camTarget[2] += dy * panScale;
      } else {
        state.camAzim += dx * 0.0075;
        state.camElev = Math.max(-0.25, Math.min(1.48, state.camElev + dy * 0.0075));
      }
      return;
    }
    updateHoverSnap();
  });

  canvas.addEventListener("pointerup", e => {
    const wasMoved = state.dragMoved, btn = state.dragButton;
    state.isDragging = false;
    if (!wasMoved) {
      if (e.altKey || btn === 2) {
        const cam = getCameraState();
        const hitIdx = pickPlacedStoneAtScreen(state.pointerX, state.pointerY, cam);
        if (hitIdx >= 0) deleteAtIndex(hitIdx);
      } else if (btn === 0) {
        updateHoverSnap();
        placeHoveredBlock();
      }
    }
  });

  canvas.addEventListener("wheel", e => {
    e.preventDefault();
    state.camDist = Math.max(180, Math.min(2800, state.camDist * (1 + e.deltaY * 0.001)));
    updateHoverSnap();
  }, { passive: false });

  window.addEventListener("keydown", e => {
    if (e.target && (e.target.tagName === "INPUT" || e.target.tagName === "SELECT")) return;
    if (e.key === "d" || e.key === "D" || e.key === "e" || e.key === "E") {
      state.deleteMode = !state.deleteMode;
      syncDeleteButtonUI();
      updateHoverSnap();
    } else if (e.key === "a" || e.key === "A") {
      const ba = document.getElementById("btnAutofit");
      if (ba) ba.click();
    } else if (e.key === "g" || e.key === "G") {
      const bg = document.getElementById("btnGlass");
      if (bg) bg.click();
    } else if (e.key === "l" || e.key === "L") {
      const bl = document.getElementById("btnLightMode");
      if (bl) bl.click();
    } else if (e.key === "Escape") {
      if (state.drawerOpen) setDrawerOpen(false);
      else if (state.deleteMode) { state.deleteMode = false; syncDeleteButtonUI(); updateHoverSnap(); }
    } else if (e.key === "Backspace" || e.key === "Delete") {
      if (state.deleteMode && state.hoveredBlockIdx >= 0) deleteAtIndex(state.hoveredBlockIdx);
      else if (state.placed.length > 0) deleteAtIndex(state.placed.length - 1);
    } else if (e.key === "r" || e.key === "R") {
      state.twistDeg = (state.twistDeg + (e.shiftKey ? 90 : 60)) % 360;
      syncSelectedBlockUI();
      updateHoverSnap();
    } else if (e.key === "f" || e.key === "F") {
      const spec = BLOCKS_BY_CODE[state.selectedCode];
      state.selectedPortIdx = (state.selectedPortIdx + 1) % spec.ports.length;
      state.manualPortLock = true;
      syncSelectedBlockUI();
      updateHoverSnap();
    } else if (e.key === "x" || e.key === "X") {
      const bx = document.getElementById("btnXray");
      if (bx) bx.click();
    } else if (e.key === "Tab") {
      const nb = document.getElementById("btnNextBranch");
      if (nb) { e.preventDefault(); nb.click(); }
    } else if (e.key === "Enter" && state.hoveredSnap && state.hoveredSnap.valid) {
      placeHoveredBlock();
    } else if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "z") {
      e.preventDefault();
      const bu = document.getElementById(e.shiftKey ? "btnRedo" : "btnUndo");
      if (bu) bu.click();
    }
  });

  function computeSunLightState() {
    // Mode 0: Backlit Cathedral (sun behind window +Y -> -Y)
    // Mode 1: Great East Afternoon Sunbeam Flare (low diagonal behind-left +Y -> -Y)
    // Mode 2: Exterior Raking Daylight (sun on front -Y -> +Y casting crisp cusp & vault shadows!)
    let lightPos, target = [0, 0, 420];
    if (state.lightMode === 2) {
      lightPos = [-520, -820, 980];
      target = [0, 0, 320];
    } else if (state.lightMode === 1) {
      lightPos = [-380, 860, 840];
      target = [40, -60, 360];
    } else {
      lightPos = [190, 880, 940];
      target = [0, -40, 360];
    }
    const dir = vNorm(vSub(target, lightPos));
    const lView = mat4LookAt(lightPos, target, [0, 0, 1]);
    const lProj = mat4Ortho(-680, 680, -680, 820, 120, 2600);
    return { dir, vp: mat4Mul(lProj, lView) };
  }

  function renderFrame(nowMs) {
    if (!gl) return;
    const cam = getCameraState();
    const sun = computeSunLightState();
    const idMat = new Float32Array([1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]);

    // Pass 1: Real-time 2048x2048 Orthographic Depth Shadow Map across all placed stones!
    if (hasShadowFbo && !state.xrayMode && state.placed.length > 0) {
      gl.bindFramebuffer(gl.FRAMEBUFFER, shadowFbo);
      gl.viewport(0, 0, 2048, 2048);
      gl.enable(gl.DEPTH_TEST);
      gl.depthMask(true);
      gl.disable(gl.BLEND);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      gl.useProgram(shadowProg);
      gl.uniformMatrix4fv(uShadowLoc.lightVP, false, sun.vp);
      for (let i = 0; i < state.placed.length; i++) {
        const inst = state.placed[i];
        const mesh = gpuMeshes[inst.code];
        if (!mesh) continue;
        gl.uniformMatrix4fv(uShadowLoc.model, false, rtToMat4(inst.R, inst.t, null));
        if (mesh.hasVao) {
          gl.bindVertexArray(mesh.vao);
          gl.drawElements(gl.TRIANGLES, mesh.count, gl.UNSIGNED_SHORT || 5123, 0);
          gl.bindVertexArray(null);
        } else {
          gl.bindBuffer(gl.ARRAY_BUFFER, mesh.vb);
          gl.enableVertexAttribArray(0);
          gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
          gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, mesh.ib);
          gl.drawElements(gl.TRIANGLES, mesh.count, gl.UNSIGNED_SHORT || 5123, 0);
        }
      }
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    }

    const isLight = document.documentElement.classList.contains("light");
    gl.viewport(0, 0, canvas.width, canvas.height);
    if (isLight) {
      gl.clearColor(0.93, 0.94, 0.96, 1.0);
    } else if (state.lightMode === 2) {
      gl.clearColor(0.10, 0.125, 0.165, 1.0); // Crisp Yorkshire exterior slate sky
    } else {
      gl.clearColor(0.048, 0.041, 0.038, 1.0); // Warm dark vaulted cathedral shadow (Photos 1–6!)
    }
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);

    gl.enable(gl.DEPTH_TEST);
    gl.useProgram(prog);
    gl.uniformMatrix4fv(uLoc.mvp, false, cam.vp);
    gl.uniformMatrix4fv(uLoc.lightVP, false, sun.vp);
    gl.uniform4fv(uLoc.eye, new Float32Array([cam.eye[0], cam.eye[1], cam.eye[2], 1.0]));
    gl.uniform4fv(uLoc.lightDir, new Float32Array([sun.dir[0], sun.dir[1], sun.dir[2], 0.0]));
    gl.uniform1i(uLoc.lightMode, state.lightMode);
    gl.uniform1i(uLoc.hasShadow, (hasShadowFbo && !state.xrayMode) ? 1 : 0);
    if (hasShadowFbo && typeof gl.activeTexture === "function") {
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, shadowTex);
      gl.uniform1i(uLoc.shadowMap, 0);
    }

    // Render Cathedral Quarry-Tile Floor Slab receiving stone shadows & colored stained-glass rays!
    if (floorSlabMesh && !state.xrayMode && !isLight) {
      const isGrisF = state.activePresetId === "window_5_five_sisters_lancets";
      const fTint = isGrisF ? [0.78, 0.85, 0.82] : [0.20, 0.42, 0.85];
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      gl.depthMask(false);
      drawMesh(floorSlabMesh, idMat, state.glassMode ? fTint : [0.1, 0.1, 0.1], 1.0, 3);
      gl.depthMask(true);
      gl.disable(gl.BLEND);
    }

    gl.depthMask(true);
    gl.disable(gl.BLEND);
    gl.uniformMatrix4fv(uLoc.model, false, idMat);
    const gc = isLight ? [0.76, 0.79, 0.84] : (state.lightMode === 2 ? [0.18, 0.23, 0.30] : [0.14, 0.12, 0.11]);
    gl.uniform4fv(uLoc.color, new Float32Array([gc[0], gc[1], gc[2], 1.0]));
    gl.uniform1f(uLoc.alpha, 1.0);
    gl.uniform1i(uLoc.unlit, 1);
    if (gridVao.hasVao) gl.bindVertexArray(gridVao.vao);
    else {
      gl.bindBuffer(gl.ARRAY_BUFFER, gridVao.vb);
      gl.enableVertexAttribArray(0);
      gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
      gl.bindBuffer(gl.ARRAY_BUFFER, gridVao.nb);
      gl.enableVertexAttribArray(1);
      gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 0, 0);
    }
    if (typeof gl.drawArrays === "function") gl.drawArrays(gl.LINES, 0, gridVertCount);

    if (state.xrayMode && state.matedJointMarkers) {
      state.matedJointMarkers.forEach(jm => {
        if (jm.usesPin) drawMesh(cylMesh, buildPortFrameMat4(jm.pos, jm.nrm, 3.4, 9.5), [0.18, 0.80, 0.98], 1.0, false);
        else drawMesh(cylMesh, buildPortFrameMat4(jm.pos, jm.nrm, 13.5, 9.5), [0.96, 0.73, 0.22], 1.0, false);
      });
    }

    if (state.xrayMode) {
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      gl.depthMask(false);
    } else {
      gl.disable(gl.BLEND);
      gl.depthMask(true);
    }

    for (let i = 0; i < state.placed.length; i++) {
      const inst = state.placed[i];
      const spec = BLOCKS_BY_CODE[inst.code];
      const mesh = gpuMeshes[inst.code];
      if (!spec || !mesh) continue;
      let off = [0, 0, 0];
      if (inst.animBornMs !== undefined) {
        const age = (nowMs - inst.animBornMs) / 210.0;
        if (age < 0) continue;
        if (age < 1.0) off = vScale(inst.animDir || [0,0,1], Math.pow(1.0 - age, 2.2) * 34.0);
      }
      const isDelHover = state.deleteMode && state.hoveredBlockIdx === i;
      const col = isDelHover ? [0.96, 0.25, 0.28] : spec._rgb;
      drawMesh(mesh, rtToMat4(inst.R, inst.t, off), col, state.xrayMode ? 0.28 : 1.0, false);
    }

    // Continuous Silhouette-Fitted Medieval Leaded Stained Glass on Y=0 Glazing Plane!
    if (state.glassMode && !state.xrayMode && glassCurtainMesh) {
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      gl.depthMask(false);
      const isGris = state.activePresetId === "window_5_five_sisters_lancets";
      const gTint = isGris ? [0.78, 0.85, 0.82] : [0.20, 0.42, 0.85];
      drawMesh(glassCurtainMesh, idMat, gTint, 0.78, 2);
      gl.depthMask(true);
      gl.disable(gl.BLEND);
    }

    gl.depthMask(true);
    gl.disable(gl.BLEND);
    const specSel = BLOCKS_BY_CODE[state.selectedCode];
    const srcPort = specSel ? specSel.ports[state.selectedPortIdx % specSel.ports.length] : null;
    const pulse = 1.0 + 0.10 * Math.sin(nowMs * 0.006);

    // Only show subtle snap-port beacons when cursor is hovering near the model so fine stone filigree stays uncluttered!
    if (!state.deleteMode && state.pointerX >= 0) {
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      for (let i = 0; i < state.openPorts.length; i++) {
        const wp = state.openPorts[i];
        const scr = projectWorldToCss(wp.wPos, cam.vp, cam.w, cam.h);
        if (!scr) continue;
        const dCursor = Math.hypot(scr.x - state.pointerX, scr.y - state.pointerY);
        if (dCursor > 110.0) continue;
        let col = [0.95, 0.72, 0.24];
        if (wp.port.family === "ARCH_RADIAL") col = [0.95, 0.52, 0.20];
        else if (wp.port.family === "TRACERY_44MM") col = [0.22, 0.76, 0.98];
        const nativeMatch = srcPort && srcPort.family === wp.port.family && srcPort.polarity !== wp.port.polarity;
        const sc = (nativeMatch ? 0.34 * pulse : 0.22);
        const fade = Math.max(0.15, 1.0 - dCursor / 110.0);
        drawMesh(ringMesh, buildPortFrameMat4(wp.wPos, wp.wNrm, sc, sc), col, fade * 0.85, 1);
      }
      gl.disable(gl.BLEND);
    }

    if (!state.deleteMode && state.hoveredSnap && specSel && gpuMeshes[specSel.code]) {
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      gl.depthMask(false);
      const gCol = !state.hoveredSnap.valid
        ? [0.96, 0.26, 0.24]
        : (state.hoveredSnap.usesPin ? [0.25, 0.85, 0.98] : [0.25, 0.92, 0.58]);
      drawMesh(gpuMeshes[specSel.code], rtToMat4(state.hoveredSnap.R, state.hoveredSnap.t, null), gCol, 0.56, false);
      // Highlight all simultaneous multi-port locks in bright gold!
      if (state.hoveredSnap.extraLocks && state.hoveredSnap.extraLocks.length > 0) {
        state.hoveredSnap.extraLocks.forEach(lp => {
          drawMesh(ringMesh, buildPortFrameMat4(lp, [0, 0, 1], 0.65 * pulse, 0.65 * pulse), [1.0, 0.84, 0.18], 0.95, 1);
        });
      }
      gl.depthMask(true);
      gl.disable(gl.BLEND);
    }

    requestAnimationFrame(renderFrame);
  }

  // URL Query Parameter Controller + Programmatic From-Scratch 3D Test API
  window.__YORK_BUILDER__ = {
    getState: () => state,
    loadPreset,
    selectBlock: (code) => { state.selectedCode = code; state.selectedPortIdx = 0; state.manualPortLock = false; state.twistDeg = 0; syncSelectedBlockUI(); },
    setTwist: (deg) => { state.twistDeg = ((deg % 360) + 360) % 360; syncSelectedBlockUI(); },
    placeGround: (code, gx, gy, rotDeg) => {
      const sp = BLOCKS_BY_CODE[code];
      const th = (rotDeg || 0) * Math.PI / 180.0;
      const R = [[Math.cos(th), -Math.sin(th), 0], [Math.sin(th), Math.cos(th), 0], [0, 0, 1]];
      const bp = sp.ports.find(p => p.normal[2] < -0.9);
      const tz = bp ? Math.max(0.0, -bp.pos[2]) : 0.0;
      const inst = { id: "scr_" + (++state.nextId), code, R, t: [gx, gy, tz] };
      state.placed.push(inst);
      recomputeGraphAndStats();
      return inst;
    },
    autofitSnapOnto: (code, targetInstId, targetPortId, userTwistOffsetDeg) => {
      state.selectedCode = code;
      state.manualPortLock = false;
      state.twistDeg = userTwistOffsetDeg || 0;
      const wp = state.openPorts.find(p => p.instId === targetInstId && p.port.port_id === targetPortId);
      if (!wp) throw new Error("Open port not found: " + targetInstId + "." + targetPortId);
      const cam = getCameraState();
      const scr = projectWorldToCss(wp.wPos, cam.vp, cam.w, cam.h);
      state.pointerX = scr ? scr.x : 540;
      state.pointerY = scr ? scr.y : 285;
      // Directly invoke exact port autofit solver on `wp`!
      const candSpec = BLOCKS_BY_CODE[code];
      let cx = 0, cy = 0;
      state.placed.forEach(i => { cx += i.t[0]; cy += i.t[1]; });
      if (state.placed.length > 0) { cx /= state.placed.length; cy /= state.placed.length; }
      const angles = [0,15,30,45,60,75,90,105,120,135,150,165,180,195,210,225,240,255,270,285,300,315,330,345];
      let best = null, bestSc = -1e9;
      candSpec.ports.forEach((sPort, pIdx) => {
        const compat = portsCompatible(sPort, wp.port);
        if (!compat.ok) return;
        angles.forEach(baseTw => {
          const al = se3AlignPortToTarget(sPort.pos, sPort.normal, sPort.tangent, wp.wPos, wp.wNrm, wp.wTan, baseTw);
          let extra = 0;
          candSpec.ports.forEach((op, opi) => {
            if (opi === pIdx) return;
            const owPos = vAdd(mat3MulVec(al.R, op.pos), al.t);
            const owNrm = mat3MulVec(al.R, op.normal);
            if (state.openPorts.some(twp => (twp.bIdx !== wp.bIdx || twp.pIdx !== wp.pIdx) && twp.port.polarity !== op.polarity && vLen(vSub(owPos, twp.wPos)) < 22.0 && vDot(owNrm, twp.wNrm) < -0.62)) extra++;
          });
          let sc = (compat.native ? 40 : 0) + extra * 1800 + mat3MulVec(al.R, [0,0,1])[2] * 95 + (baseTw === 0 ? 8 : 0);
          if (code === "YM-VLT-02" && Math.hypot(cx - al.t[0], cy - al.t[1]) > 25) {
            sc += vDot(mat3MulVec(al.R, [0.707, 0.707, 0]), vNorm([cx - al.t[0], cy - al.t[1], 0])) * 260;
          }
          if (code === "YM-ARC-02") {
            const topW = vAdd(mat3MulVec(al.R, [7.05, 0, 53.54]), al.t);
            if (topW[2] > wp.wPos[2] + 15) sc += 85;
          }
          if (sc > bestSc) { bestSc = sc; best = { sPort, baseTw, extra }; }
        });
      });
      const finalTw = (best.baseTw + (userTwistOffsetDeg || 0)) % 360;
      const al = se3AlignPortToTarget(best.sPort.pos, best.sPort.normal, best.sPort.tangent, wp.wPos, wp.wNrm, wp.wTan, finalTw);
      const inst = { id: "scr_" + (++state.nextId), code, R: al.R, t: al.t, autofitBaseTw: best.baseTw, finalTw, extraLocks: best.extra };
      state.placed.push(inst);
      recomputeGraphAndStats();
      return inst;
    }
  };

  window.addEventListener("themechange", () => {});
  renderBrickPalette();

  // Check URL search params for automated preset/camera screenshot capture!
  let initPreset = "window_1_7_heart_of_yorkshire";
  let urlParams = null;
  try {
    if (typeof window.location === "object" && window.location.search) {
      urlParams = new URLSearchParams(window.location.search);
      if (urlParams.get("preset")) initPreset = urlParams.get("preset");
      if (urlParams.get("glass") === "0") state.glassMode = false;
      if (urlParams.get("xray") === "1") state.xrayMode = true;
    }
  } catch (_) {}

  loadPreset(initPreset);
  const psEl = document.getElementById("presetSelect");
  if (psEl) psEl.value = initPreset;

  if (urlParams && urlParams.get("light")) {
    const lm = urlParams.get("light");
    if (lm === "cathedral") state.lightMode = 0;
    else if (lm === "sunbeam") state.lightMode = 1;
    else if (lm === "exterior") state.lightMode = 2;
    syncLightModeUI();
  }

  if (urlParams && urlParams.get("cam")) {
    const cm = urlParams.get("cam");
    if (cm === "front") { state.camAzim = 0.0; state.camElev = 0.02; state.camDist *= 0.92; }
    else if (cm === "front_ortho") {
      // Telephoto 10-deg FOV front elevation (virtually zero perspective foreshortening for 1:1 homography overlay!)
      state.fovDeg = 10.0;
      state.camAzim = 0.0;
      state.camElev = 0.0;
      state.camDist *= (Math.tan(19.0 * Math.PI / 180.0) / Math.tan(5.0 * Math.PI / 180.0)) * 0.93;
    }
    else if (cm === "cathedral_tilt") {
      // Evocative upward gaze from York Minster nave floor matching source photo perspective & floor rays!
      state.fovDeg = 42.0;
      state.camAzim = -0.05;
      state.camElev = -0.22;
      state.camDist *= 0.86;
      state.camTarget[2] *= 0.94;
    }
    else if (cm === "heart_zoom") { state.camAzim = -0.04; state.camElev = -0.04; state.camTarget = [0, 0, 880]; state.camDist = 660; }
    else if (cm === "cage_iso") { state.camAzim = -0.68; state.camElev = 0.34; state.camTarget = [0, 0, 235]; state.camDist = 1040; }
  }
  // Instantly finish spawn animation when screenshotting via URL param
  if (urlParams && urlParams.get("instant") === "1") {
    state.placed.forEach(p => { delete p.animBornMs; });
  }

  renderFrame(5000);
  requestAnimationFrame(renderFrame);
})();
"""


def main():
    if os.path.isfile(CATALOG_JSON):
        with open(CATALOG_JSON, "r", encoding="utf-8") as f:
            cat_raw = f.read()
    else:
        import json as _json
        import york_minster_lego_engine as _ym
        cat_raw = _json.dumps(_ym.load_or_extract_catalog_dict(studio_html_path=LOCAL_STUDIO_HTML), separators=(",", ":"))

    standalone_html = (
        STANDALONE_TEMPLATE
        .replace("__CATALOG_JSON__", cat_raw)
        .replace("__BUILDER_ENGINE_JS__", BUILDER_ENGINE_JS)
    )
    inline_html = (
        INLINE_TEMPLATE
        .replace("__CATALOG_JSON__", cat_raw)
        .replace("__BUILDER_ENGINE_JS__", BUILDER_ENGINE_JS)
    )

    os.makedirs(os.path.dirname(LOCAL_STUDIO_HTML), exist_ok=True)
    with open(LOCAL_STUDIO_HTML, "w", encoding="utf-8") as f:
        f.write(standalone_html)
    if BRAIN_DIR:
        os.makedirs(os.path.join(BRAIN_DIR, "scratch"), exist_ok=True)
        with open(SCRATCH_STANDALONE, "w", encoding="utf-8") as f:
            f.write(standalone_html)
        with open(SCRATCH_INLINE, "w", encoding="utf-8") as f:
            f.write(inline_html)
        shutil.copyfile(SCRATCH_STANDALONE, os.path.join(BRAIN_DIR, "york_minster_lego_builder.html"))
        shutil.copyfile(SCRATCH_INLINE, os.path.join(BRAIN_DIR, "york_lego_inline_preview.html"))

    print(f"Built V11 30-block york_minster_lego_builder_3d.html ({len(standalone_html)/1024:.1f} KB) & inline widget ({len(inline_html)/1024:.1f} KB)")


if __name__ == "__main__":
    main()
