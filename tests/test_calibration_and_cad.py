"""Calibration & sanity tests verifying Mavis 350, Aerosensa 50, and all 4 CAD architectures."""

from pathlib import Path
import tempfile

from shuttle_lab import (
    ShuttleSpec,
    VALID_ARCHITECTURES,
    aerosensa_50_reference_spec,
    evaluate_shuttle,
    get_reference_baselines,
    mavis_350_reference_spec,
)


def test_benchmark_twins_match_literature():
    baselines = get_reference_baselines()
    m_mass, m_aero, m_dur = baselines["mavis_350"]
    a_mass, a_aero, a_dur = baselines["aerosensa_50"]

    print("\n=== AEROSENSA 50 (FEATHER) SIMULATED TWIN ===")
    print(f"Mass={a_mass.total_mass_g:.2f}g (nose={a_mass.nose_mass_g:.2f}g, skirt={a_mass.skirt_mass_g:.2f}g), CG={a_mass.cg_from_tip_mm:.1f}mm")
    print(f"CD_15={a_aero.cd_nominal_15ms}, CD_var={a_aero.cd_variation_pct}%, Buckle={a_aero.buckling_speed_ms}m/s, Shrink60={a_aero.radial_shrinkage_60ms_pct}%")
    print(f"Flip={a_aero.turnover_time_ms}ms, Damp={a_aero.pitch_damping_ratio}, Spin={a_aero.spin_slope_rad_per_m} rad/m ({a_aero.spin_rpm_at_15ms} RPM @15m/s)")
    print(f"Clear={a_aero.bwf_clear_distance_m}m @ {a_aero.bwf_clear_drop_angle_deg}deg, vT={a_aero.terminal_velocity_ms}m/s")
    print(f"Fatigue={a_dur.smashes_to_failure_min} smashes, Recov={a_dur.shape_recovery_time_ms}ms, MishitSF={a_dur.mishit_survival_sf}")

    print("\n=== MAVIS 350 (NYLON) SIMULATED TWIN ===")
    print(f"Mass={m_mass.total_mass_g:.2f}g (nose={m_mass.nose_mass_g:.2f}g, skirt={m_mass.skirt_mass_g:.2f}g), CG={m_mass.cg_from_tip_mm:.1f}mm")
    print(f"CD_15={m_aero.cd_nominal_15ms}, CD_var={m_aero.cd_variation_pct}%, Buckle={m_aero.buckling_speed_ms}m/s, Shrink60={m_aero.radial_shrinkage_60ms_pct}%")
    print(f"Flip={m_aero.turnover_time_ms}ms, Damp={m_aero.pitch_damping_ratio}, Spin={m_aero.spin_slope_rad_per_m} rad/m ({m_aero.spin_rpm_at_15ms} RPM @15m/s)")
    print(f"Clear={m_aero.bwf_clear_distance_m}m @ {m_aero.bwf_clear_drop_angle_deg}deg, vT={m_aero.terminal_velocity_ms}m/s, RMSE_vs_AS50={m_aero.feather_trajectory_rmse_m}m")
    print(f"Fatigue={m_dur.smashes_to_failure_min} smashes (25C={m_dur.smashes_to_failure_25c}, 10C={m_dur.smashes_to_failure_10c}), Recov={m_dur.shape_recovery_time_ms}ms, MishitSF={m_dur.mishit_survival_sf}")

    # Verify physically realistic relationships!
    assert 4.74 <= a_mass.total_mass_g <= 5.50
    assert 4.74 <= m_mass.total_mass_g <= 5.50
    assert a_aero.bwf_speed_test_pass, f"AS-50 clear={a_aero.bwf_clear_distance_m}m outside BWF zone"
    assert a_aero.buckling_speed_ms > m_aero.buckling_speed_ms + 15.0
    assert a_aero.cd_variation_pct < m_aero.cd_variation_pct
    assert a_aero.radial_shrinkage_60ms_pct < m_aero.radial_shrinkage_60ms_pct
    assert a_aero.turnover_time_ms < m_aero.turnover_time_ms
    assert a_aero.pitch_damping_ratio > m_aero.pitch_damping_ratio
    assert a_aero.bwf_clear_drop_angle_deg > m_aero.bwf_clear_drop_angle_deg
    assert m_dur.smashes_to_failure_min > a_dur.smashes_to_failure_min * 2


def test_all_four_cad_architectures_watertight():
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for arch in VALID_ARCHITECTURES:
            spec = ShuttleSpec(
                design_id=f"test_{arch}",
                name=f"Test {arch}",
                architecture=arch,
                nose_material="tpu_95a",
                skirt_material="tpu_98a" if arch == "monolithic_conical" else "pp",
                has_counter_helix=(arch == "helical_geodesic_truss"),
                collar_snap_depth_mm=0.0 if arch == "monolithic_conical" else 2.8,
            )
            rep = evaluate_shuttle(spec, run_cad=True, export_dir=tmp_path / arch)
            print(f"\nARCH={arch}: WT={rep.cad['is_watertight']}, OH={rep.cad['max_overhang_deg']}deg, "
                  f"Mass={rep.mass['total_mass_g']:.2f}g (disc={rep.cad['mass_model_discrepancy_pct']}%), "
                  f"Gates={rep.gates_passed_count}/{rep.gates_total_count}, Score={rep.composite_score}")
            assert rep.cad is not None
            assert rep.cad["is_watertight"], f"{arch} not watertight!"
            assert rep.cad["is_valid_volume"], f"{arch} invalid volume!"
            assert any(k.endswith("_3mf") for k in rep.cad["exported_files"]), f"{arch} missing 3MF export!"
