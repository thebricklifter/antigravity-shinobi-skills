#!/usr/bin/env python3
"""
Builds the Updated 6-Page IKEA / LEGO-Style Visual Instruction Manual for OPTION 2A — V3R2 SLIM
(`186 × 78 × 168 mm` · Printed `01–06` + Snap-On Funnel `06B` + Upgraded `07–14` `V3R2`):
  - Renders directly from `make_opt2a_v3_r2_sdf_factories()` so `07–10` show the Integrated Split Pour Funnel,
    Round Bead-and-Cove Leak-Stop Seals, Zero-Lift Mouse-Ear Baseplate `08`, and One-Handed Gravity-Cradled
    Captive `M6` Hex Drawers (`zero forcing, zero second wrench on 07–14!`).
  - Saves `00_IKEA_Style_Assembly_Manual_Option2A_V3.pdf` and `00B_Interactive_IKEA_Manual_Option2A_V3.html`
    into both `scratch/ikea_manual_v3/` and `BRAIN_DIR`.
"""

import os
import shutil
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


def make_v3_r2_manual_source() -> str:
    src = open(os.path.join(SCRATCH_DIR, "build_ikea_manual_opt2a_v3.py"), "r", encoding="utf-8").read()
    # Extract the V3 base manual code via `make_v3_manual_source()` and layer V3R2 SDFs + shop instructions!
    import build_ikea_manual_opt2a_v3 as v3m

    code = v3m.make_v3_manual_source()

    r2_replacements = [
        (
            "from build_opt2a_v3_slim import make_opt2a_v3_sdf_factories as make_opt2a_sdf_factories",
            '''from build_opt2a_v3_slim import make_opt2a_v3_sdf_factories as _make_v3_base
from build_opt2a_v3_r2_s_rank import make_opt2a_v3_r2_sdf_factories as _make_v3_r2

def make_opt2a_sdf_factories():
    base_fns, base_tb = _make_v3_base()
    r2_fns, r2_tb = _make_v3_r2()
    # Keep already-printed 01-06 exact + swap 07-14 to upgraded V3R2!
    base_fns["k_rigid"] = r2_fns["k_rigid_r2"]
    base_fns["s_core"] = r2_fns["s_core_r2"]
    base_fns["boot_base"] = r2_fns["boot_base_r2"]
    base_fns["boot_cup_left"] = r2_fns["boot_cup_left_r2"]
    base_fns["boot_cup_right"] = r2_fns["boot_cup_right_r2"]
    base_fns["cartridge"] = r2_fns["cartridge_r2"]
    base_tb["k_rigid"] = r2_tb["k_rigid_r2"]
    base_tb["boot_base"] = r2_tb["boot_base_r2"]
    base_tb["boot_cup_left"] = r2_tb["boot_cup_left_r2"]
    base_tb["boot_cup_right"] = r2_tb["boot_cup_right_r2"]
    base_tb["cartridge"] = r2_tb["cartridge_r2"]
    return base_fns, base_tb''',
        ),
        (
            '"VÄLVA 2A·V3"',
            '"VÄLVA 2A·V3R2"',
        ),
        (
            "Pour 955 g Silicone Down Corner",
            "Clip Funnel 06B On 01+03 -> Pour 955 g!",
        ),
        (
            "Wearing NITRILE gloves, mix 478 g Part A + 478 g Part B silicone. Pour a",
            "Clip Snap-On Funnel 06B onto 01+03! Mix 478g A + 478g B (NITRILE gloves) & pour",
        ),
        (
            "Baseplate 08's 4 cones: tighten 4× M6×30 on Base + 4× M6×35 on Seam.",
            "08's Round Seal Bead + drop M6 nuts in Anti-Spin Hex Slots (1 Allen key!).",
        ),
        (
            "Pour 550 g Green Silicone Into Open Bay",
            "Pour 550 g Into Built-In 09+10 Funnel Bowl!",
        ),
        (
            "Mix 275 g Part A + 275 g Part B silicone and pour into the open side bay",
            "Mix 275g A + 275g B & pour down 09+10's wide Funnel Bowl until rising in +Z Cup",
        ),
        (
            "4× M6×30 Base + 4× M6×35 Seam",
            "Pour Lower Chute -> Bubbles Exit Upper Weir",
        ),
        (
            "Slip 1× M6 nut into Cartridge 12 side slot! Feed cord up LEFT hole, slide",
            "Drop 1× M6 nut into 12's front Gravity Hex Cradle (0 force, won't fall/spin!). Feed",
        ),
        (
            "12 inside, and thread 1× M6×16 + washer up RIGHT hole (dab clear caulk on head).",
            "cord up LEFT hole, slide 12 in, & screw M6×16 (or 20) + washer freely up RIGHT hole.",
        ),
    ]
    for old, new in r2_replacements:
        assert old in code, f"Missing manual target: {old!r}"
        code = code.replace(old, new)
    return code


if __name__ == "__main__":
    man_dir = os.path.join(SCRATCH_DIR, "ikea_manual_v3")
    os.makedirs(man_dir, exist_ok=True)
    code = make_v3_r2_manual_source()
    gen_path = os.path.join(SCRATCH_DIR, "_run_ikea_manual_v3_r2_generated.py")
    with open(gen_path, "w", encoding="utf-8") as f:
        f.write(code)
    exec(compile(code, gen_path, "exec"), {"__name__": "__main__"})
    for fn in ("00_IKEA_Style_Assembly_Manual_Option2A_V3.pdf", "00B_Interactive_IKEA_Manual_Option2A_V3.html"):
        src_f = os.path.join(man_dir, fn)
        if os.path.exists(src_f):
            shutil.copy2(src_f, os.path.join(BRAIN_DIR, fn))
    print("V3R2_IKEA_MANUAL_COMPLETE")
