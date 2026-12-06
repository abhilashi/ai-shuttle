"""
CLI entrypoint for the AI Shuttle Designer Harness.

Used both by autonomous researcher agents inside `run_workflow` AND by humans
to evaluate specs, refine parameters, inspect the experiment ledger, run
tolerance audits, and export ready-to-slice 3D print deliverables.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from shuttle_lab.cfd_openfoam import run_openfoam_cfd
from shuttle_lab.evaluator import evaluate_shuttle, save_report_json
from shuttle_lab.fea_3d import run_3d_fea_audit
from shuttle_lab.materials import MATERIALS
from shuttle_lab.schema import ShuttleSpec
from shuttle_lab.slicer_verify import verify_with_real_slicer

from .ledger import ExperimentLedger
from .optimizer import refine_spec_locally, run_manufacturing_robustness_audit


def build_slicer_profile(spec: ShuttleSpec, report_dict: dict) -> dict:
    """Generate actionable Bambu Studio / OrcaSlicer / PrusaSlicer settings for this exact design."""
    nose_mat = MATERIALS[spec.nose_material]
    skirt_mat = MATERIALS[spec.skirt_material]
    return {
        "design_id": spec.design_id,
        "architecture": spec.architecture,
        "recommended_slicers": ["OrcaSlicer 2.x", "Bambu Studio", "PrusaSlicer 2.8+"],
        "nozzle_diameter_mm": spec.nozzle_mm,
        "layer_height_mm": spec.layer_height_mm,
        "wall_generator": "Arachne (IMPORTANT: enables crisp variable-width thin feather ribs & vanes!)",
        "detect_thin_walls": True,
        "supports": "NONE (100% self-supporting <= 42 deg overhangs)",
        "nose_part_settings": {
            "material": nose_mat.name,
            "orientation": "Collar-down (flat collar face on build plate, dome rising upward)",
            "nozzle_temp_c": nose_mat.print_temp_c,
            "bed_temp_c": nose_mat.bed_temp_c,
            "wall_loops": max(2, round(spec.nose_wall_thickness_mm / spec.nozzle_mm)),
            "top_shell_layers": 4,
            "bottom_shell_layers": 3,
            "sparse_infill_pattern": "Gyroid",
            "sparse_infill_density_pct": round(spec.nose_infill_fraction * 100.0, 1),
            "target_part_weight_g": round(report_dict["mass"]["nose_mass_g"], 2),
            "outer_brim_mm": 0.0 if spec.architecture != "monolithic_conical" else 6.0,
        },
        "skirt_part_settings": {
            "material": skirt_mat.name,
            "orientation": (
                "FLAT ON BED (0 deg overhang, continuous XY fibers along every rib!)"
                if spec.is_flat_printed_skirt
                else "Collar-down (narrow collar ring on build plate, flaring upward at ~19 deg)"
            ),
            "nozzle_temp_c": skirt_mat.print_temp_c,
            "bed_temp_c": skirt_mat.bed_temp_c,
            "wall_loops": 2,
            "sparse_infill_density_pct": 100,
            "infill_angle_note": "Use concentric/aligned perimeters so fibers run continuously along ribs",
            "cooling_fan_pct": 100 if spec.skirt_material in ("pp", "petg") else 70,
            "outer_brim_mm": 3.0 if not spec.is_flat_printed_skirt else 0.0,
            "bed_adhesion_tip": (
                "Apply clear polypropylene (PP) packing tape to clean PEI/glass bed for rock-solid PP adhesion!"
                if spec.skirt_material == "pp"
                else "Clean textured PEI sheet (use light glue stick as release agent for TPU)."
            ),
            "target_part_weight_g": round(report_dict["mass"]["skirt_mass_g"], 2),
        },
        "build_plate_warning": (
            "Single-material print: slice print_plate.3mf directly."
            if spec.nose_material == spec.skirt_material
            else "TWO DIFFERENT MATERIALS: Slice nose_print_plate.3mf (or nose_print_batch4_plate.3mf) and skirt_conical_print_plate.3mf (or skirt_conical_print_batch4_plate.3mf) on SEPARATE plates with their respective bed temperatures!"
        ),
        "assembly_instructions": (
            [
                "1. Print nose and skirt parts (no supports needed; weigh both on a 0.01g scale to verify ~5.0g total).",
                "2. Gently peel the flat-printed skirt from the bed and roll it smoothly into a cone along its natural arc.",
                "3. Click the interlocking dovetail seam latch along the trailing edge to close the cone.",
                "4. Align the skirt collar tabs over the chamfered nose collar and press firmly until the 360-deg snap-barb clicks into the undercut groove. Zero glue required!",
            ]
            if spec.is_flat_printed_skirt
            else (
                ["1. Print monolithic shuttle upright with 6mm brim; trim brim cleanly and play immediately!"]
                if spec.architecture == "monolithic_conical"
                else [
                    "1. Print nose (collar-down) and conical skirt (collar-down) — zero supports needed.",
                    "2. Remove the 3mm skirt brim cleanly with flush cutters or deburring tool.",
                    "3. Press the skirt female snap-collar firmly over the chamfered nose collar until the 360-deg undercut locks flush. Zero glue needed!",
                    "4. Verify total weight on a 0.01g kitchen/jeweler scale (target 4.85-5.35g; fine-tune nose infill +/-2% if needed for your spool).",
                ]
            )
        ),
    }


def cmd_eval(args: argparse.Namespace) -> None:
    if args.spec_file:
        data = json.loads(Path(args.spec_file).read_text())
    else:
        data = json.loads(args.spec_json)

    spec = ShuttleSpec.from_dict(data).clamp_physical_bounds()
    exp_dir = Path(args.experiments_dir)
    export_dir = (exp_dir / "cad" / spec.design_id) if args.export else None
    render_dir = (exp_dir / "renders") if args.render else None

    rep = evaluate_shuttle(spec, run_cad=True, export_dir=export_dir, render_dir=render_dir)
    ledger = ExperimentLedger(exp_dir)
    ledger.record(rep, agent_role=args.agent_role, round_idx=args.round)

    out = {
        "design_id": rep.design_id,
        "architecture": rep.architecture,
        "passed_all_gates": rep.passed_all_gates,
        "gates_passed": f"{rep.gates_passed_count}/{rep.gates_total_count}",
        "composite_score": rep.composite_score,
        "subscores": {
            "aero": rep.aero_score,
            "durability": rep.durability_score,
            "cost": rep.cost_score,
            "printability": rep.printability_score,
        },
        "mass": rep.mass,
        "aero_kpis": {
            k: rep.aero[k]
            for k in (
                "cd_nominal_15ms", "cd_variation_pct", "buckling_speed_ms",
                "radial_shrinkage_60ms_pct", "turnover_time_ms", "pitch_damping_ratio",
                "spin_slope_rad_per_m", "bwf_clear_distance_m", "bwf_clear_drop_angle_deg",
                "feather_trajectory_rmse_m",
            )
        },
        "durability_kpis": rep.durability,
        "economics": rep.economics,
        "cad": rep.cad,
        "failed_gates": [g for g in rep.gates if not g["passed"]],
        "diagnostic_summary": rep.diagnostic_summary,
        "render_paths": rep.render_paths,
    }
    print(json.dumps(out, indent=2))


def cmd_refine(args: argparse.Namespace) -> None:
    exp_dir = Path(args.experiments_dir)
    ledger = ExperimentLedger(exp_dir)
    parent_rep = ledger.load_report(args.design_id)
    if parent_rep is None:
        print(f"ERROR: design_id '{args.design_id}' not found in {exp_dir}/reports", file=sys.stderr)
        sys.exit(1)

    parent_spec = ShuttleSpec.from_dict(parent_rep["spec"])
    new_id = args.new_id or f"{args.design_id}_opt"
    opt_spec, opt_rep = refine_spec_locally(parent_spec, new_design_id=new_id, max_evals=args.budget, seed=args.seed)

    # Re-run with export & renders if requested
    if args.export or args.render:
        opt_rep = evaluate_shuttle(
            opt_spec,
            run_cad=True,
            export_dir=(exp_dir / "cad" / new_id) if args.export else None,
            render_dir=(exp_dir / "renders") if args.render else None,
        )

    ledger.record(opt_rep, agent_role=args.agent_role, round_idx=args.round)
    print(json.dumps({
        "design_id": opt_rep.design_id,
        "parent_id": args.design_id,
        "passed_all_gates": opt_rep.passed_all_gates,
        "gates_passed": f"{opt_rep.gates_passed_count}/{opt_rep.gates_total_count}",
        "composite_score": opt_rep.composite_score,
        "diagnostic_summary": opt_rep.diagnostic_summary,
        "failed_gates": opt_rep.failed_gates,
        "spec": opt_rep.spec,
        "render_paths": opt_rep.render_paths,
    }, indent=2))


def cmd_status(args: argparse.Namespace) -> None:
    ledger = ExperimentLedger(args.experiments_dir)
    print(ledger.summarize_for_agents(top_k=args.top_k))


def cmd_audit(args: argparse.Namespace) -> None:
    ledger = ExperimentLedger(args.experiments_dir)
    rep = ledger.load_report(args.design_id) if args.design_id else ledger.get_best_report()
    if rep is None:
        print("ERROR: No report found to audit.", file=sys.stderr)
        sys.exit(1)
    spec = ShuttleSpec.from_dict(rep["spec"])
    audit = run_manufacturing_robustness_audit(spec)
    print(json.dumps({"design_id": spec.design_id, **audit}, indent=2))


def cmd_export_winner(args: argparse.Namespace) -> None:
    exp_dir = Path(args.experiments_dir)
    ledger = ExperimentLedger(exp_dir)
    rep_dict = ledger.load_report(args.design_id) if args.design_id else ledger.get_best_report()
    if rep_dict is None:
        print("ERROR: No design found to export.", file=sys.stderr)
        sys.exit(1)

    spec = ShuttleSpec.from_dict(rep_dict["spec"])
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    final_rep = evaluate_shuttle(spec, run_cad=True, export_dir=out_dir / "cad", render_dir=out_dir / "renders")
    save_report_json(final_rep, out_dir / "final_verification_report.json")
    (out_dir / "winner_spec.json").write_text(json.dumps(spec.to_dict(), indent=2))

    slicer_prof = build_slicer_profile(spec, final_rep.__dict__)
    (out_dir / "slicer_print_profile.json").write_text(json.dumps(slicer_prof, indent=2))

    audit = run_manufacturing_robustness_audit(spec)
    (out_dir / "robustness_audit.json").write_text(json.dumps(audit, indent=2))

    print(json.dumps({
        "exported_design_id": spec.design_id,
        "passed_all_gates": final_rep.passed_all_gates,
        "composite_score": final_rep.composite_score,
        "robustness_passed": audit["robustness_passed"],
        "out_dir": str(out_dir.resolve()),
        "cad_files": final_rep.cad["exported_files"] if final_rep.cad else {},
        "render_files": final_rep.render_paths,
        "diagnostic_summary": final_rep.diagnostic_summary,
    }, indent=2))


def cmd_verify_v3(args: argparse.Namespace) -> None:
    """Run FULL V3 Triple-Physics Verification: 21-gate CAD + Real PrusaSlicer G-Code + 3D Solid FEA + optional OpenFOAM CFD!"""
    from dataclasses import asdict
    exp_dir = Path(args.experiments_dir)
    ledger = ExperimentLedger(exp_dir)
    rep_dict = ledger.load_report(args.design_id)
    if rep_dict is None:
        print(f"ERROR: design_id '{args.design_id}' not found.", file=sys.stderr)
        sys.exit(1)

    spec = ShuttleSpec.from_dict(rep_dict["spec"]).clamp_physical_bounds()
    v3_cad_dir = exp_dir / "v3_verify" / spec.design_id
    rep = evaluate_shuttle(spec, run_cad=True, export_dir=v3_cad_dir)
    aud = run_manufacturing_robustness_audit(spec)

    # Identify exported nose & skirt STLs
    ef = rep.cad["exported_files"]
    nose_stl = Path(ef.get("nose_print_stl", ""))
    skirt_stl = Path(ef.get("skirt_conical_print_stl", ef.get("skirt_flat_print_stl", "")))
    asm_stl = Path(ef["assembled_preview_stl"])

    slicer_rep = verify_with_real_slicer(spec, nose_stl, skirt_stl) if (nose_stl.exists() and skirt_stl.exists()) else None
    fea_rep = run_3d_fea_audit(spec, nose_stl, skirt_stl) if (nose_stl.exists() and skirt_stl.exists()) else None
    cfd_rep = None
    if args.cfd:
        cfd_rep = run_openfoam_cfd(asm_stl, spec.design_id, spec.skirt_tip_diameter_mm, airspeed_ms=15.0, n_iters=180, n_procs=6)

    v3_all_pass = (
        rep.passed_all_gates
        and aud["robustness_passed"]
        and (slicer_rep is not None and slicer_rep.slicer_pass)
        and (fea_rep is not None and fea_rep.fea_pass)
        and (cfd_rep is None or (cfd_rep.cfd_ok and cfd_rep.converged and cfd_rep.cd_total >= 0.50 and abs(cfd_rep.spin_torque_nm) >= 0.0020))
    )

    out = {
        "design_id": spec.design_id,
        "v3_all_pass": v3_all_pass,
        "gates_passed": f"{rep.gates_passed_count}/{rep.gates_total_count}",
        "composite_score": rep.composite_score,
        "failed_gates": rep.failed_gates,
        "robustness_passed": aud["robustness_passed"],
        "slicer_report": asdict(slicer_rep) if slicer_rep else None,
        "fea_3d_report": asdict(fea_rep) if fea_rep else None,
        "cfd_openfoam_report": asdict(cfd_rep) if cfd_rep else None,
    }
    (v3_cad_dir / "v3_full_certification.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="AI Shuttle Designer Research Harness CLI")
    parser.add_argument("--experiments-dir", default="experiments", help="Path to experiments directory")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_eval = sub.add_parser("eval", help="Evaluate a ShuttleSpec JSON and log to ledger")
    grp = p_eval.add_mutually_exclusive_group(required=True)
    grp.add_argument("--spec-json", help="Inline JSON string of ShuttleSpec")
    grp.add_argument("--spec-file", help="Path to JSON file of ShuttleSpec")
    p_eval.add_argument("--agent-role", default="researcher")
    p_eval.add_argument("--round", type=int, default=0)
    p_eval.add_argument("--export", action="store_true")
    p_eval.add_argument("--render", action="store_true")
    p_eval.set_defaults(func=cmd_eval)

    p_ref = sub.add_parser("refine", help="Locally refine continuous parameters of a logged design")
    p_ref.add_argument("--design-id", required=True)
    p_ref.add_argument("--new-id", default=None)
    p_ref.add_argument("--budget", type=int, default=110)
    p_ref.add_argument("--seed", type=int, default=42)
    p_ref.add_argument("--agent-role", default="optimizer")
    p_ref.add_argument("--round", type=int, default=0)
    p_ref.add_argument("--export", action="store_true")
    p_ref.add_argument("--render", action="store_true")
    p_ref.set_defaults(func=cmd_refine)

    p_stat = sub.add_parser("status", help="Show experiment leaderboard & MAP-Elites status")
    p_stat.add_argument("--top-k", type=int, default=10)
    p_stat.set_defaults(func=cmd_status)

    p_aud = sub.add_parser("audit", help="Run +/-5% FDM manufacturing tolerance robustness audit")
    p_aud.add_argument("--design-id", default=None)
    p_aud.set_defaults(func=cmd_audit)

    p_exp = sub.add_parser("export-winner", help="Export final verified STL, 3MF, renders & slicer profile")
    p_exp.add_argument("--design-id", default=None)
    p_exp.add_argument("--out-dir", default="deliverables")
    p_exp.set_defaults(func=cmd_export_winner)

    p_v3 = sub.add_parser("verify-v3", help="Run full V3 verification: 21 gates + PrusaSlicer G-Code + 3D FEA + optional OpenFOAM CFD")
    p_v3.add_argument("--design-id", required=True)
    p_v3.add_argument("--cfd", action="store_true", help="Also run 6-core ARM64 OpenFOAM 3D RANS CFD (~60s)")
    p_v3.set_defaults(func=cmd_verify_v3)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
