#!/usr/bin/env python3
"""
Architectural Cast & Solar Exterior Lighting CLI (`solar_lighting_cli.py`).

Subcommands (all write structured JSON to `--output`):
  - `solar-budget` : Computes 14h winter dusk-to-dawn Wh draw, PWM dimmer duty, solar harvest & cloudy-day autonomy.
  - `glass-cut`    : Validates zero-waste half-sheet stained-glass cutting & 4-side concrete edge obscuration margins.
  - `water-audit`  : Audits all 5 exterior rainwater & condensation defense layers against architectural thresholds.
"""

import argparse
import json
import math
import os
import sys


def parse_bool(v: str) -> bool:
    if v.lower() in ("true", "1", "yes", "y"):
        return True
    if v.lower() in ("false", "0", "no", "n"):
        return False
    raise ValueError(f"Expected boolean true/false, got: {v}")


def cmd_solar_budget(args):
    if args.strip_length_mm <= 0 or args.battery_wh <= 0 or args.night_hours <= 0 or not (1.0 <= args.target_dimmer_pct <= 100.0):
        print("Error: strip length, battery Wh, night hours must be > 0 and target-dimmer-pct in [1, 100].", file=sys.stderr)
        sys.exit(1)

    full_watts = args.strip_watts_per_m * (args.strip_length_mm / 1000.0)
    dim_watts = full_watts * (args.target_dimmer_pct / 100.0)
    ctrl_idle_watts = 0.035  # Photocell / dimmer quiescent draw
    total_night_wh = (dim_watts + ctrl_idle_watts) * args.night_hours

    # Realistic MPPT/charge + glass/angle derating = 0.72
    winter_harvest_wh = args.panel_watts * args.winter_sun_hours * 0.72
    net_daily_surplus_wh = winter_harvest_wh - total_night_wh
    autonomy_nights = args.battery_wh / max(total_night_wh, 1e-6)
    max_sustainable_pct = min(
        100.0,
        max(5.0, ((min(winter_harvest_wh, args.battery_wh * 0.8) / args.night_hours) - ctrl_idle_watts) / max(full_watts, 1e-6) * 100.0),
    )

    sustainable = (total_night_wh <= winter_harvest_wh) and (autonomy_nights >= 1.8)
    payload = {
        "inputs": {k: v for k, v in vars(args).items() if k != "func"},
        "power_analysis": {
            "full_power_watts": round(full_watts, 3),
            "dimmed_power_watts": round(dim_watts, 3),
            "night_energy_wh": round(total_night_wh, 2),
            "winter_daily_harvest_wh": round(winter_harvest_wh, 2),
            "net_winter_daily_balance_wh": round(net_daily_surplus_wh, 2),
            "battery_autonomy_nights": round(autonomy_nights, 2),
            "max_winter_sustainable_dimmer_pct": round(max_sustainable_pct, 1),
        },
        "dusk_to_dawn_winter_sustainable": sustainable,
        "wiring_notes": [
            "Measure physical printed cut-marks on the COB LED strip before cutting; never cut between solder pads.",
            "Verify external photocell voltage rating matches solar battery DC bus (3.7V/5V/12V DC vs 120V AC).",
            "Mount COB LED inside top ceiling baffle above arch peak grazing a curved Matte-White reflector (25-38 mm air gap).",
        ],
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Success! Solar dusk-to-dawn power budget written to: {args.output} (sustainable={sustainable})")


def cmd_glass_cut(args):
    if args.units < 1 or args.panes_per_unit < 1:
        print("Error: --units and --panes-per-unit must be >= 1.", file=sys.stderr)
        sys.exit(1)

    margin_x = 0.5 * (args.pane_w_mm - args.aperture_w_mm)
    margin_z = 0.5 * (args.pane_h_mm - args.aperture_h_mm)
    cols = int(math.floor((args.sheet_w_mm + 0.6) / args.pane_w_mm))
    rows = int(math.floor((args.sheet_h_mm + 0.6) / args.pane_h_mm))
    panes_per_sheet = max(0, cols * rows)
    if panes_per_sheet == 0:
        print("Error: pane dimensions exceed stock stained-glass sheet!", file=sys.stderr)
        sys.exit(1)

    offcut_w = args.sheet_w_mm - cols * args.pane_w_mm
    offcut_h = args.sheet_h_mm - rows * args.pane_h_mm
    fragile_sliver_risk = (0.8 < offcut_w < 14.0) or (0.8 < offcut_h < 14.0)
    edges_hidden_ok = (margin_x >= 5.0) and (margin_z >= 5.0)
    total_panes = args.panes_per_unit * args.units
    sheets_needed = int(math.ceil(total_panes / float(panes_per_sheet)))

    payload = {
        "stock_sheet_mm": [args.sheet_w_mm, args.sheet_h_mm],
        "cut_pane_mm": [args.pane_w_mm, args.pane_h_mm],
        "concrete_aperture_mm": [args.aperture_w_mm, args.aperture_h_mm],
        "edge_obscuration_margins_mm": {
            "left_right_each_mm": round(margin_x, 2),
            "top_bottom_each_mm": round(margin_z, 2),
            "all_4_edges_hidden_gte_5mm": edges_hidden_ok,
        },
        "sheet_yield": {
            "grid_cols_x_rows": [cols, rows],
            "panes_per_sheet": panes_per_sheet,
            "waste_offcut_w_mm": round(offcut_w, 2),
            "waste_offcut_h_mm": round(offcut_h, 2),
            "fragile_narrow_sliver_risk": fragile_sliver_risk,
            "total_panes_needed": total_panes,
            "minimum_sheets_needed": sheets_needed,
        },
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    if not edges_hidden_ok or fragile_sliver_risk:
        print(f"GLASS AUDIT WARNING/FAIL: edges_hidden={edges_hidden_ok}, sliver_risk={fragile_sliver_risk}. See {args.output}", file=sys.stderr)
        sys.exit(1)
    print(f"Success! Glass cut plan verified ({panes_per_sheet} panes/sheet, +{margin_x:.2f}/+{margin_z:.2f} mm hidden edges). Report: {args.output}")


def cmd_water_audit(args):
    sealer = parse_bool(args.breathable_masonry_sealer)
    checks = {
        "layer1_steep_rain_sill_gte_15deg": args.sill_slope_deg >= 15.0,
        "layer2_capillary_drip_kerf_gte_2_5mm": (args.drip_kerf_width_mm >= 2.5 and args.drip_kerf_depth_mm >= 2.5),
        "layer3_internal_drainage_gutter_sloped": args.gutter_slope_deg >= 1.0,
        "layer4_breathable_rear_weeps_gte_2": args.rear_weep_count >= 2,
        "layer5_recessed_cord_bay_and_breathable_sealer": (args.cord_recess_depth_mm >= 6.0 and sealer),
    }
    failed = [k for k, v in checks.items() if not v]
    payload = {
        "inputs": {
            "sill_slope_deg": args.sill_slope_deg,
            "drip_kerf_mm": [args.drip_kerf_width_mm, args.drip_kerf_depth_mm],
            "gutter_slope_deg": args.gutter_slope_deg,
            "rear_weep_count": args.rear_weep_count,
            "cord_recess_depth_mm": args.cord_recess_depth_mm,
            "breathable_masonry_sealer": sealer,
        },
        "layer_checks": checks,
        "all_5_water_layers_verified": len(failed) == 0,
        "failed_layers": failed,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    if failed:
        print(f"WATER AUDIT FAILED on layers: {failed}. Report: {args.output}", file=sys.stderr)
        sys.exit(1)
    print(f"Success! All 5 exterior rainwater & condensation defense layers verified. Report: {args.output}")


def main():
    p = argparse.ArgumentParser(description="Architectural Cast & Solar Exterior Lighting CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    ps = sub.add_parser("solar-budget", help="Compute 14h winter dusk-to-dawn solar/battery Wh & PWM dimmer budget")
    ps.add_argument("--strip-watts-per-m", type=float, required=True)
    ps.add_argument("--strip-length-mm", type=float, required=True)
    ps.add_argument("--battery-wh", type=float, required=True)
    ps.add_argument("--panel-watts", type=float, required=True)
    ps.add_argument("--winter-sun-hours", type=float, required=True)
    ps.add_argument("--night-hours", type=float, required=True)
    ps.add_argument("--target-dimmer-pct", type=float, required=True)
    ps.add_argument("--output", required=True)
    ps.set_defaults(func=cmd_solar_budget)

    pg = sub.add_parser("glass-cut", help="Validate zero-waste stained-glass sheet yield & 4-side edge obscuration")
    pg.add_argument("--sheet-w-mm", type=float, required=True)
    pg.add_argument("--sheet-h-mm", type=float, required=True)
    pg.add_argument("--pane-w-mm", type=float, required=True)
    pg.add_argument("--pane-h-mm", type=float, required=True)
    pg.add_argument("--aperture-w-mm", type=float, required=True)
    pg.add_argument("--aperture-h-mm", type=float, required=True)
    pg.add_argument("--panes-per-unit", type=int, required=True)
    pg.add_argument("--units", type=int, required=True)
    pg.add_argument("--output", required=True)
    pg.set_defaults(func=cmd_glass_cut)

    pw = sub.add_parser("water-audit", help="Audit all 5 exterior rainwater & condensation defense layers")
    pw.add_argument("--sill-slope-deg", type=float, required=True)
    pw.add_argument("--drip-kerf-width-mm", type=float, required=True)
    pw.add_argument("--drip-kerf-depth-mm", type=float, required=True)
    pw.add_argument("--gutter-slope-deg", type=float, required=True)
    pw.add_argument("--rear-weep-count", type=int, required=True)
    pw.add_argument("--cord-recess-depth-mm", type=float, required=True)
    pw.add_argument("--breathable-masonry-sealer", required=True, help="true or false")
    pw.add_argument("--output", required=True)
    pw.set_defaults(func=cmd_water_audit)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
