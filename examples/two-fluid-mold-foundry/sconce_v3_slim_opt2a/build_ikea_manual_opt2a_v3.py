#!/usr/bin/env python3
"""
Builds the 6-Page IKEA / LEGO-Style Visual Instruction Manual for OPTION 2A — V3 SLIM
(`186 × 78 × 168 mm` · Uniform `17.2–18.7 mm` Vault · `100%` Single-Kit `M6` Hardware):
  - Saves into `~/.gemini/antigravity/brain/.../scratch/ikea_manual_v3/`
    (`00_IKEA_Style_Assembly_Manual_Option2A_V3.pdf`, `00B_Interactive_IKEA_Manual_Option2A_V3.html`, `v3_ikea_page_01..06.png`)
    without touching the preserved V2 manual!
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)
BRAIN_DIR = os.path.join(REPO_ROOT, 'docs') if os.path.isdir(os.path.join(REPO_ROOT, 'docs')) else REPO_ROOT
SCRATCH_DIR = HERE
sys.path.insert(0, SCRATCH_DIR)
for _cand in (
    os.path.join(REPO_ROOT, "skill", "two-fluid-mold-foundry", "resources"),
    os.path.join(REPO_ROOT, "..", "..", ".agents", "skills", "two-fluid-mold-foundry", "resources"),
    os.path.expanduser("~/.gemini/config/skills/two-fluid-mold-foundry/resources"),
    os.path.join(REPO_ROOT, "sconce_v10_opt2a"),
    os.path.join(REPO_ROOT, "sconce_v3_slim_opt2a"),
):
    if os.path.isdir(_cand) and _cand not in sys.path:
        sys.path.insert(0, _cand)


def make_v3_manual_source() -> str:
    src = open(os.path.join(SCRATCH_DIR, "build_ikea_manual_opt2a.py"), "r", encoding="utf-8").read()

    replacements = [
        (
            'MAN_DIR = os.path.join(SCRATCH_DIR, "ikea_manual")',
            'MAN_DIR = os.path.join(SCRATCH_DIR, "ikea_manual_v3")',
        ),
        (
            'from build_v10_opt2a_s_rank import make_opt2a_sdf_factories, make_rot',
            'from build_opt2a_v3_slim import make_opt2a_v3_sdf_factories as make_opt2a_sdf_factories\nfrom build_v10_opt2a_s_rank import make_rot, sdf_cone_pin_y',
        ),
        (
            'from render_exploded_turntable_and_indexing import make_hardware_sdfs',
            '''def make_hardware_sdfs():
    hw, depth, height = 93.0, 78.0, 168.0
    bolt_x = hw + 7.6
    cone_x = hw + 2.0
    jb_x = hw - 24.0
    def m6_y(X, Y, Z, cx, cz, y_head, y_tip):
        y0, y1 = min(y_head, y_tip), max(y_head, y_tip)
        shank = sdf_cyl_y(X, Y, Z, cx, cz, 3.0, y0, y1)
        head = sdf_cyl_y(X, Y, Z, cx, cz, 5.6, y_head - 4.5, y_head) if y_head < y_tip else sdf_cyl_y(X, Y, Z, cx, cz, 5.6, y_head, y_head + 4.5)
        return sdf_union(shank, head)
    def m6_x(X, Y, Z, cy, cz, x0, x1):
        return sdf_union(sdf_cyl_x(X, Y, Z, cy, cz, 3.0, x0, x1), sdf_cyl_x(X, Y, Z, cy, cz, 5.6, x0 - 4.5, x0), sdf_cyl_x(X, Y, Z, cy, cz, 5.4, x1, x1 + 4.5))
    return {
        "saddle_nibs": (lambda X, Y, Z: sdf_union(sdf_cone_pin_y(X, Y, Z, -bolt_x, 68.0, -16.6, -19.8, 2.0, 4.2), sdf_cone_pin_y(X, Y, Z, -bolt_x, 100.0, -16.6, -19.8, 2.0, 4.2), sdf_cone_pin_y(X, Y, Z, +bolt_x, 68.0, -16.6, -19.8, 2.0, 4.2), sdf_cone_pin_y(X, Y, Z, +bolt_x, 100.0, -16.6, -19.8, 2.0, 4.2)), ((-110, 110), (-23, -15), (48, 120))),
        "base_cones_1a": (lambda X, Y, Z: sdf_union(sdf_cone_pin_y(X, Y, Z, -cone_x, -12.0, depth + 6.4, depth + 10.6, 2.4, 4.2), sdf_cone_pin_y(X, Y, Z, -cone_x, height + 12.0, depth + 6.4, depth + 10.6, 2.4, 4.2), sdf_cone_pin_y(X, Y, Z, +cone_x, -12.0, depth + 6.4, depth + 10.6, 2.4, 4.2), sdf_cone_pin_y(X, Y, Z, +cone_x, height + 12.0, depth + 6.4, depth + 10.6, 2.4, 4.2)), ((-104, 104), (83, 91), (-18, 186))),
        "bolts_saddle": (lambda X, Y, Z: sdf_union(m6_y(X, Y, Z, -bolt_x, 53.0, -30.5, -9.0), m6_y(X, Y, Z, -bolt_x, 115.0, -30.5, -9.0), m6_y(X, Y, Z, +bolt_x, 53.0, -30.5, -9.0), m6_y(X, Y, Z, +bolt_x, 115.0, -30.5, -9.0)), ((-110, 110), (-38, 0), (48, 120))),
        "bolts_seam_1a": (lambda X, Y, Z: sdf_union(m6_x(X, Y, Z, 12.0, -13.5, -17.0, 17.0), m6_x(X, Y, Z, 50.0, -13.5, -17.0, 17.0), m6_x(X, Y, Z, 12.0, height + 13.5, -17.0, 17.0), m6_x(X, Y, Z, 50.0, height + 13.5, -17.0, 17.0)), ((-24, 24), (4, 60), (-20, 188))),
        "bolts_base_1a": (lambda X, Y, Z: sdf_union(m6_y(X, Y, Z, -jb_x, -13.5, depth + 19.5, depth - 8.0), m6_y(X, Y, Z, -jb_x, height + 13.5, depth + 19.5, depth - 8.0), m6_y(X, Y, Z, +jb_x, -13.5, depth + 19.5, depth - 8.0), m6_y(X, Y, Z, +jb_x, height + 13.5, depth + 19.5, depth - 8.0)), ((-78, 78), (66, 106), (-20, 188))),
    }''',
        ),
        (
            'tw = np.array([dx, dz - 84.0, dy + 98.0], dtype=np.float32)',
            'tw = np.array([dx, dz - 84.0, dy + 78.0], dtype=np.float32)',
        ),
        (
            'rp = np.hypot(X - 58.0, Y - 28.0) - 6.8\n        rw = np.hypot(X - 58.0, Y - 28.0) - 2.4',
            'rp = np.hypot(X - 48.0, Y - 27.0) - 6.8\n        rw = np.hypot(X - 48.0, Y - 27.0) - 2.4',
        ),
        (
            '"bmin": np.array([48, 18, -54], dtype=np.float32), "bmax": np.array([68, 38, 8], dtype=np.float32)',
            '"bmin": np.array([38, 17, -54], dtype=np.float32), "bmax": np.array([58, 37, 8], dtype=np.float32)',
        ),
        (
            '"VÄLVA 2A"',
            '"VÄLVA 2A·V3"',
        ),
        (
            'RIGHT SIDE = M5 Lock Screw',
            'RIGHT SIDE = M6×16 Lock!',
        ),
        (
            '        ("BOLTS & SCREWS", [\n'
            '            "• 8×   M6 × 25 mm Bolts (4 top saddle)",\n'
            '            "• 16×  M6 × 35 mm Bolts (8 base + seam)",\n'
            '            "• 24×  M6 Hex Nuts + 24× M6 Washers",\n'
            '            "• 2×   M6 × 50 mm Long Bolts (jack-out)",\n'
            '            "• 1×   M5 × 16 mm Stainless + Washer",\n'
            '            "• 2×   #8 × 1-1/2\\" Wall Screws + 10mm Wrench",\n'
            '        ]),',
            '        ("100% YOUR 238-PC M6 KIT (+2 WALL)", [\n'
            '            "• 4×  M6 × 25 mm Bolts (Top Saddle)",\n'
            '            "• 4×  M6 × 30 mm Bolts (Baseplate)",\n'
            '            "• 4×  M6 × 35 mm Bolts (Wing Seam)",\n'
            '            "• 1×  M6 × 16 mm + M6 Nut (Sconce Lock!)",\n'
            '            "• 13× M6 Nuts + Flat Washers (NO Split!)",\n'
            '            "• 2×  Wall Screws + 4mm Hex & 10mm Wrench",\n'
            '        ]),',
        ),
        (
            '            "• 2.0 kg Shore 25A–30A Platinum Silicone",\n'
            '            "  (1,240 g Blue Outer + 730 g Green Core)",',
            '            "• 2.0 kg Shore 25A–30A Platinum Silicone",\n'
            '            "  (955 g Blue Outer + 550 g Green Core!)",',
        ),
        (
            '            "• 2,575 g White GFRC Premix + Superplasticizer",\n'
            '            "• 155 g Black Iron Oxide + 48 g AR Glass Fiber",',
            '            "• 1,860 g White GFRC Premix + Superplasticizer",\n'
            '            "• 112 g Black Iron Oxide + 35 g AR Glass Fiber",',
        ),
        (
            '            "• 3× Glass Panes (2.00\\"×3.54\\") + COB LED",',
            '            "• 3× Glass Panes (1.73\\"×3.54\\") + COB LED",',
        ),
        (
            '("M6×35 ×8", PART_COLORS["bolt"])',
            '("4×30 + 4×35", PART_COLORS["bolt"])',
        ),
        (
            '03 & 04 onto the 4 gold corner cones and tighten 8× M6×35 bolts + nuts.',
            '03 & 04 onto the 4 gold cones: 4× M6×30 on Base + 4× M6×35 on Seam!',
        ),
        (
            'Pour 1,240 g Silicone Down Corner',
            'Pour 955 g Silicone Down Corner',
        ),
        (
            'Pour Blue Outer Silicone (1,240 g Total)',
            'Pour Blue Outer Silicone (955 g Total)',
        ),
        (
            '("620g A + 620g B", PART_COLORS["s_outer"])',
            '("478g A + 478g B", PART_COLORS["s_outer"])',
        ),
        (
            'Wearing NITRILE gloves, mix 620 g Part A + 620 g Part B silicone. Pour a',
            'Wearing NITRILE gloves, mix 478 g Part A + 478 g Part B silicone. Pour a',
        ),
        (
            'Baseplate 08\'s 4 corner cones and tighten 8× M6×35 bolts + nuts.',
            'Baseplate 08\'s 4 cones: tighten 4× M6×30 on Base + 4× M6×35 on Seam.',
        ),
        (
            'Pour 730 g Green Silicone Into Open Bay',
            'Pour 550 g Green Silicone Into Open Bay',
        ),
        (
            'Pour Green Core Boot (730 g) & Strip Box',
            'Pour Green Core Boot (550 g) & Strip Box',
        ),
        (
            '("365g A + 365g B", PART_COLORS["s_core"])',
            '("275g A + 275g B", PART_COLORS["s_core"])',
        ),
        (
            'Mix 365 g Part A + 365 g Part B silicone and pour into the open side bay',
            'Mix 275 g Part A + 275 g Part B silicone and pour into the open side bay',
        ),
        (
            'bolt Orange Wings 03 & 04 snugly around it using 8× M6×35 bolts + nuts.',
            'bolt Orange Wings 03 & 04 snugly around it (4× M6×30 Base + 4× M6×35 Seam).',
        ),
        (
            '("3.2 kg Black GFRC", PART_COLORS["concrete"])',
            '("2.3 kg Black GFRC", PART_COLORS["concrete"])',
        ),
        (
            'Mix 2,575g GFRC + 155g black pigment + 465g water + plasticizer (fold in',
            'Mix 1,860g GFRC + 112g black pigment + 335g water + plasticizer (fold in',
        ),
        (
            '48g glass fiber last 45s!). Pour lower slot in 3 lifts; vibrate walls 60s each.',
            '35g glass fiber last 45s!). Pour lower slot in 3 lifts; vibrate walls 60s each.',
        ),
        (
            'Drop of Soapy Water in Center Hole + Turn 2× M6×50 Jack Bolts!',
            'Drop of Soapy Water in Center Hole + Turn 2× M6×25/35 Bolts!',
        ),
        (
            '("M6×50 Long ×2", PART_COLORS["bolt"])',
            '("Reuse 2× M6×25/35", PART_COLORS["bolt"])',
        ),
        (
            'water, and turn 2× long M6×50 bolts into the center side holes — 07 glides up!',
            'water, and thread 2× of your M6×25 or 35 bolts into center holes — 07 pops up!',
        ),
        (
            '("3× Glass (2\\"×3.5\\")", (186, 230, 253))',
            '("3× Glass (44×90mm)", (186, 230, 253))',
        ),
        (
            'VIEWER-LEFT Hole = Solar Cord  ·  VIEWER-RIGHT Hole = M5 Screw!',
            'LEFT Hole = Solar Cord  ·  RIGHT Hole = M6×16 + Captured M6 Nut!',
        ),
        (
            '("M5×16 Screw ×1", PART_COLORS["bolt"])',
            '("M6×16 + Nut ×1", PART_COLORS["bolt"])',
        ),
        (
            'Push solar barrel plug up the LEFT bottom hole (facing front arches!), wrap',
            'Slip 1× M6 nut into Cartridge 12 side slot! Feed cord up LEFT hole, slide',
        ),
        (
            'joint in XFasten tape, slide Cartridge 12 in flat, & screw M5×16 in RIGHT hole.',
            '12 inside, and thread 1× M6×16 + washer up RIGHT hole (dab clear caulk on head).',
        ),
        (
            'Bottom M5 stainless screw is snug on the RIGHT side (prevents storm wind lift).',
            'Bottom-Right M6×16 lock screw + captured M6 nut is snug (zero M5 needed!).',
        ),
        (
            '00_IKEA_Style_Assembly_Manual_Option2A.pdf',
            '00_IKEA_Style_Assembly_Manual_Option2A_V3.pdf',
        ),
        (
            '00B_Interactive_IKEA_Manual_Option2A.html',
            '00B_Interactive_IKEA_Manual_Option2A_V3.html',
        ),
    ]
    for old, new in replacements:
        assert old in src, f"Missing replacement target: {old[:70]!r}"
        src = src.replace(old, new)
    return src


if __name__ == "__main__":
    os.makedirs(os.path.join(SCRATCH_DIR, "ikea_manual_v3"), exist_ok=True)
    code = make_v3_manual_source()
    gen_path = os.path.join(SCRATCH_DIR, "_run_ikea_manual_v3_generated.py")
    with open(gen_path, "w", encoding="utf-8") as f:
        f.write(code)
    exec(compile(code, gen_path, "exec"), {"__name__": "__main__"})
