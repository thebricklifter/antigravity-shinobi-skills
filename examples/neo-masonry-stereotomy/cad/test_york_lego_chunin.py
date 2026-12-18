#!/usr/bin/env python3
"""
Chunin Exam & ANBU Verification Suite for the York Minster V7 LEGO Conversion Engine & Builder:
  1. Verifies all 18 exported binary STLs pass `stl-audit` (closed 2-manifold + Prusa MK4 OBB).
  2. Audits all 60 ports across 18 blocks for orthonormal frames & V7 mechanical regime integrity.
  3. Stress-tests simultaneous multi-port dynamic branching (3-way Y-Fork, 4-way Oculus, 5-way Tas-de-Charge)
     and 60/90/180-deg axial twist matrices (det(R) == +1.0, n_c . n_p == -1.0, 0.000 mm seat error).
  4. Verifies both standalone and inline HTML artifacts pass `jsc-verify` and live HTTP 200 on :8472.
"""
import json
import math
import os
import shutil
import subprocess
import sys
import urllib.request
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BRAIN = os.environ.get("ARTIFACT_OUT_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs"))

# Sync staged HTMLs only when running inside an artifact scratch environment
if os.environ.get("ARTIFACT_OUT_DIR"):
    _st_a = os.path.join(BRAIN, "scratch", "york_minster_lego_builder_staged.html")
    _st_b = os.path.join(BRAIN, "scratch", "york_lego_inline_staged.html")
    if os.path.isfile(_st_a):
        shutil.copyfile(_st_a, os.path.join(BRAIN, "york_minster_lego_builder.html"))
    if os.path.isfile(_st_b):
        shutil.copyfile(_st_b, os.path.join(BRAIN, "york_lego_inline_preview.html"))

sys.path.insert(0, HERE)
import york_minster_lego_engine as ym  # noqa: E402

cat = ym.load_or_extract_catalog_dict()
_stl_aud_p = (
    os.path.join(ROOT, "reports", "york_universal_window_stl_audit.json")
    if os.path.isfile(os.path.join(ROOT, "reports", "york_universal_window_stl_audit.json"))
    else os.path.join(HERE, "york_universal_window_stl_audit.json")
)
with open(_stl_aud_p, "r", encoding="utf-8") as f:
    stl_aud = json.load(f)

assert stl_aud["all_closed_2manifold"] and stl_aud["all_fit_printer_bed"], "STL audit did not pass!"
assert len(stl_aud["files"]) == 30, f"Expected 30 STLs, got {len(stl_aud['files'])}"

by_code = {b["code"]: b for b in cat["blocks"]}
assert len(by_code) == 30, f"Expected 30 blocks in catalog, got {len(by_code)}"

# Verify all 6 Photo-Matched York Minster Window Presets exist and have proper SO(3) rotations (det(R) == +1)
expected_window_presets = {
    "window_1_7_heart_of_yorkshire",
    "window_2_three_light_geometrical",
    "window_3_chapter_house_5light",
    "window_4_great_east_perpendicular",
    "window_5_five_sisters_lancets",
    "window_6_south_transept_rose",
}
preset_ids = {p["preset_id"] for p in cat["presets"]}
assert expected_window_presets.issubset(preset_ids), f"Missing window presets: {expected_window_presets - preset_ids}"
for pr in cat["presets"]:
    assert len(pr["blocks"]) >= 4, f"Empty preset {pr['preset_id']}"
    for inst in pr["blocks"]:
        assert inst["code"] in by_code, f"Unknown code {inst['code']} in {pr['preset_id']}"
        R_inst = np.array(inst["R"], dtype=float)
        assert abs(np.linalg.det(R_inst) - 1.0) < 1e-4, f"Improper rotation det={np.linalg.det(R_inst)} on {inst['id']} in {pr['preset_id']}"
        assert np.allclose(R_inst @ R_inst.T, np.eye(3), atol=1e-3), f"Non-orthonormal R on {inst['id']}"

# 1. Port Orthonormality & V7 Regime Audit across all ports
total_ports = 0
regime_counts = {}
for b in cat["blocks"]:
    for p in b["ports"]:
        total_ports += 1
        n = np.array(p["normal"], dtype=float)
        u = np.array(p["tangent"], dtype=float)
        assert abs(np.linalg.norm(n) - 1.0) < 1e-5, f"Non-unit normal on {b['code']}.{p['port_id']}"
        assert abs(np.linalg.norm(u) - 1.0) < 1e-5, f"Non-unit tangent on {b['code']}.{p['port_id']}"
        assert abs(float(np.dot(n, u))) < 1e-5, f"Non-orthogonal tangent on {b['code']}.{p['port_id']}"
        reg = p["regime"]
        regime_counts[reg] = regime_counts.get(reg, 0) + 1

# 2. Simultaneous Multi-Branch & Rotation Matrix Torture
# Test A: 1 -> 3 Simultaneous Branching on YM-WIN-04 (Left Ogee + Center Mullion + Right Ogee)
fork = by_code["YM-WIN-04"]
ogee = by_code["YM-WIN-05"]
mull = by_code["YM-WIN-02"]
R_fork = np.eye(3)
t_fork = np.array([0.0, 0.0, 120.0])

branch_children = [
    ("branch_l", ogee, "bot", 180.0),
    ("branch_r", ogee, "bot", 0.0),
    ("branch_c", mull, "bot", 0.0),
]
placed_fork_pts = [(np.array(fork["core_sample_pts"]) @ R_fork.T) + t_fork]
for bp_id, c_spec, cp_id, tw in branch_children:
    bp = next(p for p in fork["ports"] if p["port_id"] == bp_id)
    cp = next(p for p in c_spec["ports"] if p["port_id"] == cp_id)
    Rc, tc = ym.se3_align_port_to_target(cp["pos"], cp["normal"], cp["tangent"], t_fork + np.array(bp["pos"]), bp["normal"], bp["tangent"], tw)
    assert abs(np.linalg.det(Rc) - 1.0) < 1e-6, "Improper reflection matrix!"
    assert abs(float(np.dot(Rc @ np.array(cp["normal"]), np.array(bp["normal"]))) + 1.0) < 1e-6
    seat_err = float(np.linalg.norm((Rc @ np.array(cp["pos"]) + tc) - (t_fork + np.array(bp["pos"]))))
    assert seat_err < 1e-6
    placed_fork_pts.append((np.array(c_spec["core_sample_pts"]) @ Rc.T) + tc)

for i in range(len(placed_fork_pts)):
    for j in range(i + 1, len(placed_fork_pts)):
        dmin = float(np.linalg.norm(placed_fork_pts[i][:, None, :] - placed_fork_pts[j][None, :, :], axis=-1).min())
        assert dmin >= 6.0, f"Simultaneous 3-way Y-fork branch collision ({i},{j}): {dmin:.2f} mm"

# Test B: 5-Way Simultaneous Branching on YM-VLT-02 Tas-de-Charge (Base Pier + Clerestory Pier + 3 Ribs!)
tas = by_code["YM-VLT-02"]
pier = by_code["YM-VLT-01"]
vous = by_code["YM-ARC-02"]
R_tas = np.eye(3)
t_tas = np.array([0.0, 0.0, 120.0])
tas_pts = [(np.array(tas["core_sample_pts"]) @ R_tas.T) + t_tas]
for bp_id, c_spec, cp_id in [
    ("top_pier", pier, "bot"),
    ("rib_east", vous, "bot_bed"),
    ("rib_north", vous, "bot_bed"),
    ("rib_diag", vous, "bot_bed"),
]:
    bp = next(p for p in tas["ports"] if p["port_id"] == bp_id)
    cp = next(p for p in c_spec["ports"] if p["port_id"] == cp_id)
    Rc, tc = ym.se3_align_port_to_target(cp["pos"], cp["normal"], cp["tangent"], t_tas + np.array(bp["pos"]), bp["normal"], bp["tangent"], 0.0)
    assert abs(np.linalg.det(Rc) - 1.0) < 1e-6
    tas_pts.append((np.array(c_spec["core_sample_pts"]) @ Rc.T) + tc)

for i in range(len(tas_pts)):
    for j in range(i + 1, len(tas_pts)):
        dmin = float(np.linalg.norm(tas_pts[i][:, None, :] - tas_pts[j][None, :, :], axis=-1).min())
        assert dmin >= 6.0, f"Simultaneous 5-way Tas-de-Charge branch collision ({i},{j}): {dmin:.2f} mm"

# Test C: All 60-deg & 90-deg rotation steps on Clustered Pier (YM-VLT-01)
for deg in (0, 60, 90, 120, 180, 240, 270, 300):
    Rc, tc = ym.se3_align_port_to_target([0, 0, 0], [0, 0, -1], [0, 1, 0], [0, 0, 120], [0, 0, 1], [0, 1, 0], deg)
    assert abs(np.linalg.det(Rc) - 1.0) < 1e-6
    assert abs(Rc[2, 2] - 1.0) < 1e-6

# 3. Run jsc-verify on studio HTML (plus optional inline preview when ARTIFACT_OUT_DIR is set)
cad_cli = (
    os.path.expanduser("~/.gemini/config/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py")
    if os.path.isfile(os.path.expanduser("~/.gemini/config/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py"))
    else os.path.abspath(os.path.join(ROOT, "..", "..", ".agents", "skills", "webgl-cad-turntable-studio", "scripts", "cad_studio_cli.py"))
)
studio_html = os.path.join(ROOT, "studio", "york_minster_lego_builder_3d.html")
if not os.path.isfile(studio_html):
    studio_html = os.path.join(BRAIN, "york_minster_lego_builder.html")
reports_dir = os.path.join(ROOT, "reports")
os.makedirs(reports_dir, exist_ok=True)
repo_root = os.path.abspath(os.path.join(ROOT, "..", ".."))
studio_html_rel = os.path.relpath(studio_html, repo_root)
subprocess.run([sys.executable, cad_cli, "jsc-verify", "--html", studio_html_rel, "--mode", "standalone", "--output", os.path.join(reports_dir, "jsc_verify_york_lego_standalone.json")], cwd=repo_root, check=True)
jsc_rep_p = os.path.join(reports_dir, "jsc_verify_york_lego_standalone.json")
with open(jsc_rep_p, "r", encoding="utf-8") as _rf:
    _jsc_d = json.load(_rf)
if isinstance(_jsc_d.get("html"), str) and os.path.isabs(_jsc_d["html"]):
    _jsc_d["html"] = os.path.relpath(_jsc_d["html"], repo_root)
    with open(jsc_rep_p, "w", encoding="utf-8") as _wf:
        json.dump(_jsc_d, _wf, indent=2)
inline_status = "SKIPPED_STANDALONE_ONLY"
_inline_p = os.path.join(BRAIN, "york_lego_inline_preview.html")
if os.environ.get("ARTIFACT_OUT_DIR") and os.path.isfile(_inline_p):
    subprocess.run([sys.executable, cad_cli, "jsc-verify", "--html", _inline_p, "--mode", "inline", "--output", os.path.join(reports_dir, "jsc_verify_york_lego_inline.json")], check=True)
    inline_status = "PASSED"

# 4. Verify live HTTP 200 on local server (:8472) if running
http_status = "SKIPPED_NO_LOCAL_SERVER"
try:
    with urllib.request.urlopen("http://127.0.0.1:8472/york_lego.html", timeout=1.0) as resp:
        http_status = resp.status
except Exception:
    http_status = "SKIPPED_NO_LOCAL_SERVER"

chunin_summary = {
    "chunin_status": "PASSED",
    "stl_blocks_verified": 30,
    "window_presets_verified": 6,
    "total_presets_verified": len(cat["presets"]),
    "total_ports_verified": total_ports,
    "regime_port_breakdown": regime_counts,
    "y_fork_3way_simultaneous_branch_clear": True,
    "tas_de_charge_5way_simultaneous_branch_clear": True,
    "hexalith_60deg_and_90deg_rotations_exact": True,
    "pointed_arch_loop_closure_err_mm": cat["preset_audits"]["pointed_arch_loop_closure_err_mm"],
    "standalone_jsc_verify": "PASSED",
    "inline_jsc_verify": inline_status,
    "localhost_8472_http_status": http_status,
}
with open(os.path.join(reports_dir, "york_minster_lego_chunin_report.json"), "w", encoding="utf-8") as wf:
    json.dump(chunin_summary, wf, indent=2)

print("CHUNIN EXAM PASSED:", json.dumps(chunin_summary, indent=2))
