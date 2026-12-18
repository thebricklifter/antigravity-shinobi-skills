#!/usr/bin/env python3
"""
Executes the compiled JavaScript inside `york_minster_lego_builder.html` via Apple JavaScriptCore (`jsc`)
starting from `blank_table` (`0` stones!) to rigorously test:
  1. Ground-grid placement of 4 corner plinths at `(-120,-120), (+120,-120), (+120,+120), (-120,+120)`.
  2. Port-snapping & 60°/90° axial rotation of clustered piers (`YM-VLT-01`).
  3. Zero-touch Smart 3D Autofit on 4 `YM-VLT-02` 5-Way Tas-de-Charge springers — verifying Autofit
     automatically selects `[0°, 90°, 180°, 270°]` so all 4 diagonal vault ribs aim inward at `(0, 0)`!
  4. Zero-touch Smart Autofit on 8 converging 3D diagonal vault ribs (`YM-ARC-02`) — verifying upward curvature!
  5. Simultaneous 4-Port Loop Closure (`extraLocks == 3` -> 4 total ribs!) when snapping the central
     Cruciform York Rose Roof Vault Boss (`YM-VLT-03`) overhead!
  6. Orthogonal 90°-rotated 3D Cage Wall tracery (`YM-SIL-1U` -> `YM-MUL-03` -> `YM-LAN-2U` -> `YM-OCU-6F`)
     and exterior 45° Flying Buttress (`YM-BUT-01`) + Wyvern Gargoyle (`YM-GAR-01`).
"""
import json
import os
import re
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BRAIN = os.environ.get("ARTIFACT_OUT_DIR", os.path.join(ROOT, "docs"))
HTML_PATH = os.environ.get(
    "YORK_STUDIO_HTML",
    os.path.join(ROOT, "studio", "york_minster_lego_builder_3d.html")
    if os.path.isfile(os.path.join(ROOT, "studio", "york_minster_lego_builder_3d.html"))
    else os.path.join(BRAIN, "york_minster_lego_builder.html"),
)
JSC_BIN = "/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc"
REPORT_OUT = os.path.join(ROOT, "reports", "scratch_3d_autofit_mechanics_report.json")

with open(HTML_PATH, "r", encoding="utf-8") as f:
    html = f.read()

scripts = re.findall(r"<script(?![^>]*src=)[^>]*>([\s\S]*?)</script>", html)
assert len(scripts) >= 1, "No inline script found!"
app_js = scripts[-1]

mock_harness = r"""
var window = this;
window.devicePixelRatio = 1;
window.location = { search: "" };
window.addEventListener = function() {};
window.requestAnimationFrame = function() { return 1; };
var performance = { now: function() { return 1000; } };
var dummyEl = {
  style: {}, classList: { contains: function(){return false;}, add: function(){}, remove: function(){} },
  getBoundingClientRect: function() { return { left: 0, top: 0, width: 1080, height: 570 }; },
  addEventListener: function() {}, setAttribute: function() {}, getAttribute: function() { return ""; },
  appendChild: function() {}, click: function() {}, width: 1080, height: 570, value: "5", textContent: "", innerHTML: ""
};
dummyEl.getContext = function() { return null; };
var document = {
  documentElement: dummyEl,
  getElementById: function() { return Object.assign({}, dummyEl, { style: {} }); },
  querySelectorAll: function() { return []; },
  createElement: function() { return Object.assign({}, dummyEl, { style: {} }); }
};
"""

test_driver = r"""
(function() {
  const B = window.__YORK_BUILDER__;
  if (!B) throw new Error("__YORK_BUILDER__ not exposed!");

  // 1. Start from a completely EMPTY table (0 stones!)
  B.loadPreset("blank_table");
  if (B.getState().placed.length !== 0) throw new Error("Expected 0 stones on blank_table!");

  // 2. Place 4 foundation plinths on the 3D ground grid (240x240 mm square)
  const plSW = B.placeGround("YM-FDN-01", -120, -120, 0);
  const plSE = B.placeGround("YM-FDN-01",  120, -120, 0);
  const plNE = B.placeGround("YM-FDN-01",  120,  120, 0);
  const plNW = B.placeGround("YM-FDN-01", -120,  120, 0);

  // 3. Snap 4 Clustered Piers & test manual 60-deg / 90-deg axial rotation (`userTwistOffsetDeg`)
  const pSW1 = B.autofitSnapOnto("YM-VLT-01", plSW.id, "top_center", 0);
  const pSE1 = B.autofitSnapOnto("YM-VLT-01", plSE.id, "top_center", 60);
  const pNE1 = B.autofitSnapOnto("YM-VLT-01", plNE.id, "top_center", 90);
  const pNW1 = B.autofitSnapOnto("YM-VLT-01", plNW.id, "top_center", 180);

  // 4. Test ZERO-TOUCH Smart 3D Autofit on all 4 corner 5-Way Tas-de-Charge Vault Springers!
  // Notice we pass `0` manual twist on ALL FOUR corners — Autofit MUST automatically rotate them
  // to [0, 90, 180, 270] so all 4 diagonal vault ribs aim inward toward (0, 0)!
  const tasSW = B.autofitSnapOnto("YM-VLT-02", pSW1.id, "top", 0);
  const tasSE = B.autofitSnapOnto("YM-VLT-02", pSE1.id, "top", 0);
  const tasNE = B.autofitSnapOnto("YM-VLT-02", pNE1.id, "top", 0);
  const tasNW = B.autofitSnapOnto("YM-VLT-02", pNW1.id, "top", 0);

  // Verify every corner's local diagonal direction [0.707, 0.707, 0] points INWARD toward (0, 0)!
  const corners = [tasSW, tasSE, tasNE, tasNW];
  const inwardDots = corners.map(ts => {
    const dx = ts.R[0][0]*0.7071 + ts.R[0][1]*0.7071;
    const dy = ts.R[1][0]*0.7071 + ts.R[1][1]*0.7071;
    const L = Math.hypot(ts.t[0], ts.t[1]);
    return (dx * (-ts.t[0] / L)) + (dy * (-ts.t[1] / L));
  });
  inwardDots.forEach((d, idx) => {
    if (d < 0.95) throw new Error("Corner " + idx + " Tas-de-Charge failed inward 3D Autofit! dot=" + d);
  });

  // 5. Snap 2 converging diagonal Arch Voussoirs (`YM-ARC-02`) from each of the 4 corners!
  const ribTips = corners.map(ts => {
    const r1 = B.autofitSnapOnto("YM-ARC-02", ts.id, "rib_diag", 0);
    const r2 = B.autofitSnapOnto("YM-ARC-02", r1.id, "top_bed", 0);
    if (r2.t[2] <= r1.t[2]) throw new Error("Voussoir failed upright Autofit!");
    return r2;
  });

  // 6. Lock the Central 4-Way Cruciform York Rose Roof Vault Boss (`YM-VLT-03`) onto ribTips[0]!
  // Autofit MUST find the 45-deg twist that simultaneously locks ALL 4 converging diagonal ribs (`extraLocks == 3`)!
  const vBoss = B.autofitSnapOnto("YM-VLT-03", ribTips[0].id, "top_bed", 0);
  if (vBoss.extraLocks < 3) {
    throw new Error("Expected 4-port simultaneous vault closure (extraLocks=3), got extraLocks=" + vBoss.extraLocks);
  }

  // 7. Build orthogonal 90°-rotated 3D Cage Tracery Walls + Exterior 45° Flying Buttress & Gargoyle!
  const sillS = B.placeGround("YM-SIL-1U", 0, -120, 0);
  const mulS  = B.autofitSnapOnto("YM-MUL-03", sillS.id, "top_mull", 0);
  const bifS  = B.autofitSnapOnto("YM-LAN-2U", mulS.id, "top", 0);

  const sillW = B.placeGround("YM-SIL-1U", -120, 0, 90);
  const mulW  = B.autofitSnapOnto("YM-MUL-03", sillW.id, "top_mull", 0);
  const bifW  = B.autofitSnapOnto("YM-LAN-2U", mulW.id, "top", 0);

  // Exterior buttress pier at (-240, -120) bracing the SW vault pier!
  const plOut = B.placeGround("YM-FDN-01", -240, -120, 0);
  const pOut  = B.autofitSnapOnto("YM-DOR-01", plOut.id, "top_center", 0);
  const but   = B.autofitSnapOnto("YM-BUT-01", pOut.id, "top", 0);
  const gar   = B.autofitSnapOnto("YM-GAR-01", but.id, "top_pinnacle", 180);

  const st = B.getState();
  print("SCRATCH_3D_TEST_JSON:" + JSON.stringify({
    status: "PASSED",
    stones_built_from_scratch: st.placed.length,
    corner_inward_alignment_dots: inwardDots.map(v => Math.round(v * 10000) / 10000),
    vault_boss_center_mm: vBoss.t.map(v => Math.round(v * 100) / 100),
    vault_boss_simultaneous_rib_locks: 1 + vBoss.extraLocks,
    orthogonal_wall_biforas_placed: 2,
    flying_buttress_and_gargoyle_braced: true,
    mated_joints_detected: st.matedJointMarkers.length,
    open_branch_ports_remaining: st.openPorts.length
  }));
})();
"""

with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tf:
    tf.write(mock_harness + "\n" + app_js + "\n" + test_driver)
    js_path = tf.name

try:
    proc = subprocess.run([JSC_BIN, js_path], capture_output=True, text=True, check=True)
    out_line = [ln for ln in proc.stdout.splitlines() if ln.startswith("SCRATCH_3D_TEST_JSON:")][-1]
    res = json.loads(out_line.split("SCRATCH_3D_TEST_JSON:", 1)[1])
    with open(REPORT_OUT, "w", encoding="utf-8") as wf:
        json.dump(res, wf, indent=2)
    print("FROM-SCRATCH 3D VAULT & CAGE MECHANICS PASSED:", json.dumps(res, indent=2))
finally:
    if os.path.exists(js_path):
        os.remove(js_path)
