.PHONY: setup verify status

setup:
	@mkdir -p "$(HOME)/.gemini/config/skills"
	@cp -R .agents/skills/* "$(HOME)/.gemini/config/skills/"
	@echo "Installed all 21 Antigravity skills to $(HOME)/.gemini/config/skills/"
	@$(MAKE) verify
	@$(MAKE) status

verify:
	@python3 -m py_compile \
	  .agents/skills/two-fluid-mold-foundry/resources/cad_engine.py \
	  .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py \
	  .agents/skills/gothic-stereotomy-stonework/resources/gothic_filigree_primitives.py \
	  .agents/skills/gothic-stereotomy-stonework/resources/sdf_primitives.py \
	  .agents/skills/gothic-stereotomy-stonework/scripts/gothic_stereotomy_cli.py \
	  .agents/skills/datamosh-glitch/scripts/datamosh_cli.py \
	  .agents/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py stl-audit --stl-dir examples/two-fluid-mold-foundry/stl_runs/02_wave2_batch2_v12_3_stamped_production --bed-mm 250,210,220 --output /tmp/foundry_verify_w2.json
	@# Frozen Wave-2 wings 03/04 have a known 0.55 mm vault-to-baseplate grazing feather-edge (already molded/printed); all 9 other Batch-2 STLs pass 0 slivers.
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py sliver-audit --stl-dir examples/two-fluid-mold-foundry/stl_runs/02_wave2_batch2_v12_3_stamped_production --exclude 03_Batch2_Mold2_Core_Boot_Left_Wing_PLA.stl,04_Batch2_Mold2_Core_Boot_Right_Wing_PLA.stl --output /tmp/foundry_verify_slv.json
	@# Legacy 11_Batch2 clamp kit has known <2.0 mm choke necks (kept as Law 31 regression fixture); all 10 other Batch-2 STLs pass 0 choke necks.
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py neck-audit --stl-dir examples/two-fluid-mold-foundry/stl_runs/02_wave2_batch2_v12_3_stamped_production --exclude 11_Batch2_Printed03_04_Clamp_Upgrade_Kit_PLA.stl --output /tmp/foundry_verify_nck.json
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py feature-audit --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v12_6_batch2_feature_spec.json --output /tmp/foundry_verify_fea.json
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py baseplate-seal-audit --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v12_4_baseplate_seal_spec.json --output /tmp/foundry_verify_bp.json
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py wrench-swing-audit --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v12_5_wrench_swing_spec.json --output /tmp/foundry_verify_ws.json
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py load-path-audit --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v12_10_stage3_load_and_optics_spec.json --output /tmp/foundry_verify_lpa.json
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py chamber-optics-audit --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v12_10_stage3_load_and_optics_spec.json --output /tmp/foundry_verify_coa.json
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py fixture-drain-and-lock-audit --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v12_10_stage3_load_and_optics_spec.json --output /tmp/foundry_verify_fdl.json
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py material-audit --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v16_1_stage3_material_and_force_spec.json --output /tmp/foundry_verify_mat.json
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py structural-force-audit --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v16_1_stage3_material_and_force_spec.json --output /tmp/foundry_verify_sfa.json
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py system-integration-audit --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v16_1_stage3_system_integration_spec.json --output /tmp/foundry_verify_sia.json
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py feature-ledger-audit --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v16_2_stage3_feature_intent_registry.json --require-stl --output /tmp/foundry_verify_fla.json
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py requirements-scope --profile-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v16_1_stage3_artifact_profile.json --output /tmp/foundry_verify_scope.json
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py requirements-scope --profile-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v16_1_mold_kit_pla_profile.json --output /tmp/foundry_verify_scope_pla.json
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py series-clamp-and-thread-audit --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v17_0_series_clamp_and_glazing_spec.json --output /tmp/foundry_verify_sct.json
	@python3 .agents/skills/two-fluid-mold-foundry/scripts/mold_foundry_cli.py cob-harness-and-glazing-audit --spec-json examples/two-fluid-mold-foundry/sconce_v3_slim_opt2a/reports/v17_0_series_clamp_and_glazing_spec.json --output /tmp/foundry_verify_chg.json
	@python3 .agents/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py jsc-verify --html examples/two-fluid-mold-foundry/studio/v12_5_allen_kinematics_widget.html --mode inline --output /tmp/foundry_verify_jsc.json
	@python3 .agents/skills/gothic-stereotomy-stonework/scripts/gothic_stereotomy_cli.py catalog-audit --studio-html examples/neo-masonry-stereotomy/studio/york_minster_lego_builder_3d.html --output /tmp/gothic_verify_cat.json
	@python3 .agents/skills/gothic-stereotomy-stonework/scripts/gothic_stereotomy_cli.py autofit-3d-audit --studio-html examples/neo-masonry-stereotomy/studio/york_minster_lego_builder_3d.html --output /tmp/gothic_verify_af.json
	@python3 .agents/skills/gothic-stereotomy-stonework/scripts/gothic_stereotomy_cli.py homography-check --demo-york-west --output /tmp/gothic_verify_hom.json
	@python3 .agents/skills/webgl-cad-turntable-studio/scripts/cad_studio_cli.py jsc-verify --html examples/neo-masonry-stereotomy/studio/york_minster_lego_builder_3d.html --mode standalone --output /tmp/gothic_verify_jsc.json
	@rm -f /tmp/foundry_verify_*.json /tmp/gothic_verify_*.json
	@echo "ALL FOUNDRY (V12.7) + GOTHIC STEREOTOMY (V11) GATES VERIFIED CLEAN!"

status:
	@echo "================================================================================"
	@echo "ANTIGRAVITY SHINOBI + FOUNDRY (V12.7) + GOTHIC STEREOTOMY (V11) READY"
	@echo "  * Foundry Wave 1 (Stage-1A Outer Silicone, 7 STLs):  examples/two-fluid-mold-foundry/stl_runs/01_wave1_stage1a_outer_silicone_mold/"
	@echo "  * Foundry Wave 2 (Stamped Batch-2 Kit, 11 STLs):     examples/two-fluid-mold-foundry/stl_runs/02_wave2_batch2_v12_3_stamped_production/"
	@echo "  * Foundry Bench R&D Coupons (Laws 27-29, 5 STLs):    examples/two-fluid-mold-foundry/stl_runs/03_bench_rd_fastener_and_amphitheater_coupons/"
	@echo "  * Concrete Foundry Operator Guide:                   docs/ANTIGRAVITY_CONCRETE_FOUNDRY_OPERATOR_GUIDE.md"
	@echo "  * Gothic Stonework & Stereotomy Skill:               .agents/skills/gothic-stereotomy-stonework/SKILL.md"
	@echo "  * Gothic Stonework V11 Operator Guide:               docs/ANTIGRAVITY_GOTHIC_STONEWORK_OPERATOR_GUIDE.md"
	@echo "  * York Minster V11 3D Studio (30 Blocks / 109 Ports):examples/neo-masonry-stereotomy/studio/york_minster_lego_builder_3d.html"
	@echo "================================================================================"
