.PHONY: setup verify status

setup:
	@mkdir -p "$(HOME)/.gemini/config/skills"
	@cp -R .agents/skills/* "$(HOME)/.gemini/config/skills/"
	@echo "Installed all 19 Antigravity skills to $(HOME)/.gemini/config/skills/"
	@$(MAKE) verify
	@$(MAKE) status

verify:
	@python3 -m py_compile .agents/skills/two-fluid-mold-foundry/resources/cad_engine.py .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py .agents/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py stl-audit --stl-dir examples/two-fluid-mold-foundry/stl_runs/02_wave2_batch2_v12_3_stamped_production --bed-mm 250,210,220 --output /tmp/foundry_verify_w2.json
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py baseplate-seal-audit --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v12_4_baseplate_seal_spec.json --output /tmp/foundry_verify_bp.json
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py wrench-swing-audit --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v12_5_wrench_swing_spec.json --output /tmp/foundry_verify_ws.json
	@python3 .agents/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py jsc-verify --html examples/two-fluid-mold-foundry/studio/v12_5_allen_kinematics_widget.html --mode inline --output /tmp/foundry_verify_jsc.json
	@rm -f /tmp/foundry_verify_w2.json /tmp/foundry_verify_bp.json /tmp/foundry_verify_ws.json /tmp/foundry_verify_jsc.json
	@echo "ALL FOUNDRY V12.5 GATES VERIFIED CLEAN!"

status:
	@echo "================================================================================"
	@echo "TWO-FLUID MOLD FOUNDRY (V12.5 — 29 LAWS) · WORKSPACE READY FOR ANTIGRAVITY"
	@echo "  * Wave 1 (Stage-1A Outer Silicone, 7 STLs):   examples/two-fluid-mold-foundry/stl_runs/01_wave1_stage1a_outer_silicone_mold/"
	@echo "  * Wave 2 (Stamped Batch-2 Kit, 11 STLs):      examples/two-fluid-mold-foundry/stl_runs/02_wave2_batch2_v12_3_stamped_production/"
	@echo "  * Bench R&D Coupons (Laws 27-29, 5 STLs):     examples/two-fluid-mold-foundry/stl_runs/03_bench_rd_fastener_and_amphitheater_coupons/"
	@echo "  * Operator Quickstart & Prompt Playbook:      docs/ANTIGRAVITY_CONCRETE_FOUNDRY_OPERATOR_GUIDE.md"
	@echo "  * Master 29-Law Engineering Methodology:      docs/TWO_FLUID_MOLD_DESIGN_METHODOLOGY.md"
	@echo "================================================================================"
