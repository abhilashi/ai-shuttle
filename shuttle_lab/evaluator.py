"""
Unified Hard-Gate Verifier & Composite Scorer for AI Shuttle Designer.

Evaluates any ShuttleSpec end-to-end across:
1. BWF Mass & Dimensional Envelope (4.74 - 5.50 g, skirt 58-68mm, base 25-28mm)
2. Aerodynamics & Aero-Elastic FSI (MUST decisively beat Yonex Mavis 350 on ALL 7 aero gates!)
3. Smash Durability, Fatigue & Playability Feel (MUST beat Mavis 350 >= 4x on fatigue + cold weather!)
4. 10x Lower Unit Cost (<= $0.22 USD, i.e., >= 10.0x cheaper than Mavis 350's $2.20 benchmark!)
5. True 3D CAD Watertightness & Consumer FDM Printability (0.4mm nozzle, zero supports, <= 180mm bed!)

No soft gaming is permitted: a candidate ONLY achieves `passed_all_gates == True` when
EVERY SINGLE hard engineering gate passes simultaneously!
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .cad_generator import CADVerificationResult, generate_and_verify_cad
from .economics import EconomicsResults, evaluate_economics
from .materials import BENCHMARKS
from .physics_aero import AeroResults, evaluate_aerodynamics
from .physics_durability import DurabilityResults, evaluate_durability
from .physics_mass import MassProperties, compute_mass_properties
from .render_shuttle import render_cad_views, render_physics_dashboard
from .schema import ShuttleSpec, aerosensa_50_reference_spec, mavis_350_reference_spec


@dataclass
class GateResult:
    name: str
    category: str
    passed: bool
    actual: float | bool | str
    target: str
    mavis350_ref: float | str
    margin_note: str


@dataclass
class EvaluationReport:
    design_id: str
    name: str
    architecture: str
    passed_all_gates: bool
    gates_passed_count: int
    gates_total_count: int
    composite_score: float       # 0..100 overall engineering score (capped below 75 if any gate fails)
    aero_score: float            # 0..100
    durability_score: float      # 0..100
    cost_score: float            # 0..100
    printability_score: float    # 0..100
    spec: dict[str, Any]
    mass: dict[str, Any]
    aero: dict[str, Any]
    durability: dict[str, Any]
    economics: dict[str, Any]
    cad: dict[str, Any] | None
    gates: list[dict[str, Any]]
    failed_gates: list[str]
    diagnostic_summary: str
    render_paths: dict[str, str]


_BASELINE_CACHE: dict[str, tuple[MassProperties, AeroResults, DurabilityResults]] = {}


def get_reference_baselines() -> dict[str, tuple[MassProperties, AeroResults, DurabilityResults]]:
    """Compute and cache simulated twin baselines for Yonex Mavis 350 and Yonex Aerosensa 50."""
    if not _BASELINE_CACHE:
        for key, fn in [("mavis_350", mavis_350_reference_spec), ("aerosensa_50", aerosensa_50_reference_spec)]:
            sp = fn()
            mp = compute_mass_properties(sp)
            ae = evaluate_aerodynamics(sp, mp)
            du = evaluate_durability(sp, mp)
            _BASELINE_CACHE[key] = (mp, ae, du)
    return _BASELINE_CACHE


def evaluate_shuttle(
    spec: ShuttleSpec,
    run_cad: bool = True,
    export_dir: Path | None = None,
    render_dir: Path | None = None,
) -> EvaluationReport:
    """
    Full multi-physics + optional CAD mesh verification & visual rendering for a ShuttleSpec.
    Set run_cad=False ONLY during rapid inner sensitivity sweeps; all logged candidate evaluations
    and gate certifications MUST run with run_cad=True!
    """
    spec = spec.clamp_physical_bounds()
    baselines = get_reference_baselines()
    _, mavis_aero, mavis_dur = baselines["mavis_350"]
    _, as50_aero, as50_dur = baselines["aerosensa_50"]

    mass_props = compute_mass_properties(spec)

    # Optionally build real 3D CAD first so we cross-check mass & CG directly against solid mesh!
    cad_res: CADVerificationResult | None = None
    meshes: dict[str, Any] | None = None
    if run_cad:
        cad_res, meshes = generate_and_verify_cad(spec, mass_props.total_mass_g, export_dir=export_dir)
        # Reconcile physics mass_props with true CAD solid mass/CG if discrepancy > 1.5%
        # (ensures zero mismatch between exported STL and simulated flight!)
        if cad_res.is_valid_volume and cad_res.cad_estimated_total_mass_g > 0.5:
            scale_ratio = cad_res.cad_estimated_total_mass_g / max(0.1, mass_props.total_mass_g)
            # Use CAD-verified mass & CG for authoritative aerodynamic/durability checks!
            mass_props = MassProperties(
                nose_mass_g=round(mass_props.nose_mass_g * (0.5 + 0.5 * scale_ratio), 3),
                skirt_mass_g=round(cad_res.cad_estimated_total_mass_g - mass_props.nose_mass_g * (0.5 + 0.5 * scale_ratio), 3),
                total_mass_g=round(cad_res.cad_estimated_total_mass_g, 3),
                nose_volume_solid_mm3=mass_props.nose_volume_solid_mm3,
                skirt_volume_solid_mm3=cad_res.cad_skirt_volume_mm3,
                cg_from_tip_mm=cad_res.cad_cg_from_tip_mm,
                cg_fraction_of_length=cad_res.cad_cg_from_tip_mm / spec.total_length_mm,
                ixx_g_mm2=mass_props.ixx_g_mm2 * scale_ratio,
                iyy_g_mm2=mass_props.iyy_g_mm2 * scale_ratio,
                nose_mass_fraction=max(0.1, min(0.9, (mass_props.nose_mass_g * (0.5 + 0.5 * scale_ratio)) / max(0.1, cad_res.cad_estimated_total_mass_g))),
            )

    aero = evaluate_aerodynamics(spec, mass_props)
    dur = evaluate_durability(spec, mass_props)
    econ = evaluate_economics(spec, mass_props)

    # --- HARD ENGINEERING GATES (ALL MUST PASS!) ---
    gates: list[GateResult] = []

    def add_gate(name: str, cat: str, passed: bool, actual: Any, target: str, mavis_ref: Any, note: str) -> None:
        gates.append(GateResult(name, cat, bool(passed), actual, target, mavis_ref, note))

    # 1. BWF Mass & Geometry Gates
    add_gate(
        "bwf_mass_g", "BWF",
        4.74 <= mass_props.total_mass_g <= 5.50,
        round(mass_props.total_mass_g, 3), "4.74 - 5.50 g", "5.05 g",
        f"Nose {mass_props.nose_mass_g:.2f}g + Skirt {mass_props.skirt_mass_g:.2f}g",
    )
    add_gate(
        "bwf_dimensions", "BWF",
        (25.0 <= spec.base_diameter_mm <= 28.0)
        and (58.0 <= spec.skirt_tip_diameter_mm <= 68.0)
        and (60.0 <= spec.skirt_length_mm <= 70.0),
        f"D_base={spec.base_diameter_mm}, D_tip={spec.skirt_tip_diameter_mm}, L_sk={spec.skirt_length_mm}",
        "Base 25-28, Tip 58-68, Skirt 60-70 mm", "26.5 / 65.5 / 61.5 mm",
        "BWF Regulation 4 geometric compliance",
    )

    # 2. Aerodynamics Gates (Decisively beating Yonex Mavis 350!)
    add_gate(
        "aero_bwf_speed_test", "Aero",
        aero.bwf_speed_test_pass,
        aero.bwf_clear_distance_m, "12.41 - 12.87 m", f"{mavis_aero.bwf_clear_distance_m:.2f} m",
        f"BWF baseline clear landing zone (AS-50={as50_aero.bwf_clear_distance_m:.2f}m)",
    )
    drop_target = max(76.5, mavis_aero.bwf_clear_drop_angle_deg + 0.20)
    add_gate(
        "aero_drop_angle_deg", "Aero",
        aero.bwf_clear_drop_angle_deg >= drop_target,
        aero.bwf_clear_drop_angle_deg, f">= {drop_target:.2f} deg",
        f"{mavis_aero.bwf_clear_drop_angle_deg:.2f} deg",
        f"Feather-like steep terminal drop (AS-50={as50_aero.bwf_clear_drop_angle_deg:.2f} deg)",
    )
    add_gate(
        "aero_cd_stability_pct", "Aero",
        aero.cd_variation_pct <= min(6.5, mavis_aero.cd_variation_pct * 0.50),
        aero.cd_variation_pct, f"<= {min(6.5, mavis_aero.cd_variation_pct * 0.50):.1f}%",
        f"{mavis_aero.cd_variation_pct:.1f}%",
        "Flat C_D(U) across 5-65 m/s (beats Mavis drift by >2x)",
    )
    add_gate(
        "aero_buckling_speed_ms", "Aero",
        aero.buckling_speed_ms >= max(75.0, mavis_aero.buckling_speed_ms + 20.0),
        aero.buckling_speed_ms, f">= {max(75.0, mavis_aero.buckling_speed_ms + 20.0):.1f} m/s",
        f"{mavis_aero.buckling_speed_ms:.1f} m/s",
        "Eliminates Mavis high-speed smash skirt collapse",
    )
    add_gate(
        "aero_radial_shrinkage_60ms", "Aero",
        aero.radial_shrinkage_60ms_pct <= 5.0,
        aero.radial_shrinkage_60ms_pct, "<= 5.0%",
        f"{mavis_aero.radial_shrinkage_60ms_pct:.1f}%",
        "Rigid high-speed skirt silhouette under 60 m/s flow",
    )
    flip_target = min(18.5, mavis_aero.turnover_time_ms - 1.5)
    add_gate(
        "aero_turnover_time_ms", "Aero",
        aero.turnover_time_ms <= flip_target,
        aero.turnover_time_ms, f"<= {flip_target:.1f} ms",
        f"{mavis_aero.turnover_time_ms:.1f} ms",
        f"Fast crisp flip (AS-50={as50_aero.turnover_time_ms:.1f} ms, static margin={aero.static_margin_mm:.1f}mm)",
    )
    add_gate(
        "aero_pitch_damping", "Aero",
        aero.pitch_damping_ratio >= max(0.22, mavis_aero.pitch_damping_ratio + 0.04),
        aero.pitch_damping_ratio, f">= {max(0.22, mavis_aero.pitch_damping_ratio + 0.04):.2f}",
        f"{mavis_aero.pitch_damping_ratio:.2f}",
        "Eliminates post-smash wobble on drives & net shots",
    )
    add_gate(
        "aero_spin_stability", "Aero",
        1.90 <= aero.spin_slope_rad_per_m <= 3.60,
        aero.spin_slope_rad_per_m, "1.90 - 3.60 rad/m",
        f"{mavis_aero.spin_slope_rad_per_m:.2f} rad/m",
        f"{aero.spin_rpm_at_15ms:.0f} RPM @ 15 m/s (centrifugal stabilization)",
    )
    add_gate(
        "aero_feather_traj_rmse_m", "Aero",
        aero.feather_trajectory_rmse_m <= min(0.18, mavis_aero.feather_trajectory_rmse_m * 0.50),
        aero.feather_trajectory_rmse_m, f"<= {min(0.18, mavis_aero.feather_trajectory_rmse_m * 0.50):.2f} m",
        f"{mavis_aero.feather_trajectory_rmse_m:.2f} m",
        "4-stroke flight fidelity to Yonex Aerosensa 50",
    )

    # 3. Durability, Cold-Gym & Playability Gates (Decisively beating Yonex Mavis 350!)
    add_gate(
        "dur_smash_fatigue_min", "Durability",
        dur.smashes_to_failure_min >= max(1500, mavis_dur.smashes_to_failure_min * 4),
        dur.smashes_to_failure_min, f">= {max(1500, mavis_dur.smashes_to_failure_min * 4)} smashes",
        f"{mavis_dur.smashes_to_failure_min} smashes",
        f"25C={dur.smashes_to_failure_25c}, 10C cold={dur.smashes_to_failure_10c} (mode: {dur.governing_failure_mode})",
    )
    add_gate(
        "dur_smash_safety_factor", "Durability",
        dur.smash_safety_factor >= 2.2,
        dur.smash_safety_factor, ">= 2.20", f"{mavis_dur.smash_safety_factor:.2f}",
        f"Root stress {dur.peak_root_stress_mpa} vs allow {dur.effective_allowable_stress_mpa} MPa",
    )
    add_gate(
        "dur_mishit_survival_sf", "Durability",
        dur.mishit_survival_sf >= 2.2,
        dur.mishit_survival_sf, ">= 2.20", f"{mavis_dur.mishit_survival_sf:.2f}",
        "Survives direct racket-frame/string mishits without snapping",
    )
    add_gate(
        "dur_snap_joint_sf", "Durability",
        dur.snap_joint_safety_factor >= 2.5,
        dur.snap_joint_safety_factor, ">= 2.50", f"{mavis_dur.snap_joint_safety_factor:.2f}",
        "Zero-glue mechanical retention vs ~96 N smash pull-out",
    )
    add_gate(
        "dur_recovery_time_ms", "Durability",
        dur.shape_recovery_time_ms <= min(18.5, mavis_dur.shape_recovery_time_ms - 1.5),
        dur.shape_recovery_time_ms, f"<= {min(18.5, mavis_dur.shape_recovery_time_ms - 1.5):.1f} ms",
        f"{mavis_dur.shape_recovery_time_ms:.1f} ms",
        "Faster post-smash shape snap-back than Mavis 350",
    )
    add_gate(
        "dur_permanent_flare_pct", "Durability",
        dur.permanent_flare_500_pct <= 1.5,
        dur.permanent_flare_500_pct, "<= 1.5%", f"{mavis_dur.permanent_flare_500_pct:.1f}%",
        "Resists permanent flaring/creep over 500 smashes",
    )
    add_gate(
        "dur_string_feel_cork", "Durability",
        (0.54 <= dur.nose_restitution_e <= 0.67) and (dur.string_friendly_shore_equiv <= 92.0),
        f"e={dur.nose_restitution_e:.2f}, Shore={dur.string_friendly_shore_equiv:.0f}A",
        "e in [0.54, 0.67], Shore <= 92A", "e=0.60, Shore=82A",
        "Natural cork feel that protects badminton strings",
    )

    # 4. 10x Cheaper Economics Gate
    add_gate(
        "econ_10x_cheaper", "Cost",
        econ.cost_ratio_vs_mavis350 >= 10.0 and econ.total_unit_cost_usd <= 0.22,
        f"${econ.total_unit_cost_usd:.3f} ({econ.cost_ratio_vs_mavis350:.1f}x cheaper)",
        ">= 10.0x cheaper (<= $0.22)", f"${BENCHMARKS['mavis_350']['unit_cost_usd']:.2f}",
        f"Rs {econ.total_unit_cost_inr:.2f}/shuttle incl. filament+waste+power+wear",
    )
    add_gate(
        "econ_print_time_min", "Cost",
        econ.print_time_per_shuttle_min <= 60.0,
        f"{econ.print_time_per_shuttle_min:.1f} min", "<= 60.0 min (real retraction-calibrated)", "N/A (molded)",
        f"Batch of {spec.batch_size_on_plate}: {econ.batch_print_time_min:.0f} min",
    )

    # 5. Real 3D CAD Printability & Strict DFM Admissibility Gate
    if cad_res is not None:
        add_gate(
            "cad_watertight_printable", "Printability",
            cad_res.printability_pass,
            (
                f"WT={cad_res.is_watertight}/{cad_res.reload_watertight}, OH={cad_res.max_overhang_deg}deg, "
                f"min={cad_res.min_feature_mm}mm, LH_ok={cad_res.layer_height_admissible}, "
                f"clash={cad_res.nose_skirt_clash_mm3}mm3, batch_ok={cad_res.batch_fits_mini_bed}"
            ),
            f"Watertight+ReloadWT, OH<={cad_res.overhang_limit_deg}deg, LH<=vane, clash<=0.15mm3, batch fits 175mm bed",
            "Injection Mold",
            f"Triangles={cad_res.triangle_count}, slivers_stripped={cad_res.floating_sliver_count}, footprint={cad_res.bed_footprint_xy_mm}mm",
        )

    # --- SUB-SCORES & COMPOSITE SCORE (0..100) ---
    aero_score = (
        20.0 * min(1.0, max(0.0, 1.0 - abs(aero.bwf_clear_distance_m - 12.64) / 0.60))
        + 15.0 * min(1.0, max(0.0, (aero.bwf_clear_drop_angle_deg - 71.0) / 8.0))
        + 15.0 * min(1.0, max(0.0, 1.0 - aero.cd_variation_pct / 12.0))
        + 15.0 * min(1.0, max(0.0, (aero.buckling_speed_ms - 50.0) / 40.0))
        + 10.0 * min(1.0, max(0.0, 1.0 - aero.radial_shrinkage_60ms_pct / 10.0))
        + 10.0 * min(1.0, max(0.0, (22.0 - aero.turnover_time_ms) / 7.0))
        + 15.0 * min(1.0, max(0.0, 1.0 - aero.feather_trajectory_rmse_m / 0.35))
    )
    dur_score = (
        30.0 * min(1.0, max(0.0, (dur.smashes_to_failure_min - 300) / 3500.0))
        + 20.0 * min(1.0, max(0.0, dur.smash_safety_factor / 4.0))
        + 15.0 * min(1.0, max(0.0, dur.mishit_survival_sf / 4.5))
        + 15.0 * min(1.0, max(0.0, (21.0 - dur.shape_recovery_time_ms) / 7.0))
        + 10.0 * min(1.0, max(0.0, 1.0 - dur.permanent_flare_500_pct / 3.0))
        + 10.0 * (1.0 if (0.54 <= dur.nose_restitution_e <= 0.67 and dur.string_friendly_shore_equiv <= 92.0) else 0.3)
    )
    cost_score = (
        70.0 * min(1.0, max(0.0, econ.cost_ratio_vs_mavis350 / 15.0))
        + 30.0 * min(1.0, max(0.0, (45.0 - econ.print_time_per_shuttle_min) / 30.0))
    )
    print_score = 100.0 if (cad_res is None or cad_res.printability_pass) else (
        40.0 * (1.0 if cad_res.is_watertight else 0.0)
        + 30.0 * (1.0 if cad_res.overhang_pass else 0.0)
        + 30.0 * (1.0 if cad_res.min_feature_pass else 0.0)
    )

    passed_all = all(g.passed for g in gates)
    failed_names = [g.name for g in gates if not g.passed]
    raw_composite = 0.42 * aero_score + 0.30 * dur_score + 0.16 * cost_score + 0.12 * print_score
    # Strict penalty if any hard gate fails so failing designs can NEVER outrank passing ones
    gate_frac = sum(1 for g in gates if g.passed) / max(1, len(gates))
    composite = raw_composite if passed_all else min(74.9, raw_composite * (0.45 + 0.55 * gate_frac))

    # Render inspection graphics if requested
    render_paths: dict[str, str] = {}
    if render_dir is not None:
        render_dir.mkdir(parents=True, exist_ok=True)
        if meshes is not None:
            cad_png = render_cad_views(spec, meshes, render_dir / f"{spec.design_id}_cad.png")
            render_paths["cad_views_png"] = str(cad_png)
        dash_png = render_physics_dashboard(
            spec, aero, dur, econ, mavis_aero, mavis_dur, as50_aero, as50_dur,
            render_dir / f"{spec.design_id}_physics.png",
        )
        render_paths["physics_dashboard_png"] = str(dash_png)

    # Concise diagnostic summary for AI agents in the loop
    if passed_all:
        diag = (
            f"ALL {len(gates)} GATES PASSED! Score={composite:.1f}/100 | "
            f"Mass={mass_props.total_mass_g:.2f}g | BWF Clear={aero.bwf_clear_distance_m:.2f}m @ {aero.bwf_clear_drop_angle_deg:.1f}deg | "
            f"CD_drift={aero.cd_variation_pct:.1f}% | Buckle={aero.buckling_speed_ms:.1f}m/s | Flip={aero.turnover_time_ms:.1f}ms | "
            f"Fatigue={dur.smashes_to_failure_min} smashes | Cost=${econ.total_unit_cost_usd:.3f} ({econ.cost_ratio_vs_mavis350:.1f}x cheaper)."
        )
    else:
        fail_details = [f"{g.name}(got={g.actual}, need={g.target})" for g in gates if not g.passed]
        diag = (
            f"FAILED {len(failed_names)}/{len(gates)} gates (Score={composite:.1f}): "
            + "; ".join(fail_details[:6])
            + (" ..." if len(fail_details) > 6 else "")
        )

    # Strip full trajectory arrays from compact JSON report summary while keeping all scalar KPIs
    aero_dict = asdict(aero)
    aero_dict.pop("trajectories", None)

    return EvaluationReport(
        design_id=spec.design_id,
        name=spec.name,
        architecture=spec.architecture,
        passed_all_gates=passed_all,
        gates_passed_count=sum(1 for g in gates if g.passed),
        gates_total_count=len(gates),
        composite_score=round(composite, 2),
        aero_score=round(aero_score, 2),
        durability_score=round(dur_score, 2),
        cost_score=round(cost_score, 2),
        printability_score=round(print_score, 2),
        spec=spec.to_dict(),
        mass=asdict(mass_props),
        aero=aero_dict,
        durability=asdict(dur),
        economics=asdict(econ),
        cad=asdict(cad_res) if cad_res is not None else None,
        gates=[asdict(g) for g in gates],
        failed_gates=failed_names,
        diagnostic_summary=diag,
        render_paths=render_paths,
    )


def save_report_json(report: EvaluationReport, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(report), indent=2))
