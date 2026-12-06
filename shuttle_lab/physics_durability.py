"""
Nonlinear Smash-Impact Structural Mechanics, Cyclic Fatigue Life (S-N / Strain-Life),
Snap-Joint Retention, Shape Recovery Speed, Cold-Weather Brittleness, and String-Feel Solver.

Models real badminton failure modes:
1. 306 km/h (85 m/s) peak smash impact: F_peak = 240 N over 3.5 ms -> ~4,800 G peak acceleration!
2. Collar-root & rib bending stresses with exact fillet stress concentration factor K_t.
3. Off-center racket frame mishit (direct transverse skirt strike!).
4. FDM layer-orientation anisotropy (Z-layer delamination vs XY continuous-fiber flat print).
5. Mechanical snap-lock pull-out safety factor vs inertial pull-out load (no glue!).
6. Cold-gym (10C) polymer embrittlement penalty (a classic Mavis 350 weakness).
7. Basquin/Coffin-Manson cyclic fatigue life (smashes to failure).
8. Permanent plastic flare/creep after 500 smashes & post-impact recovery time (ms).
9. String-bed Coefficient of Restitution & cork-equivalent impact feel.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .materials import MATERIALS
from .physics_mass import MassProperties, compute_mass_properties
from .schema import ShuttleSpec


@dataclass
class DurabilityResults:
    peak_root_stress_mpa: float
    peak_root_strain: float
    effective_allowable_stress_mpa: float
    effective_allowable_strain: float
    smash_safety_factor: float          # Min of stress SF and strain SF at 240 N smash
    mishit_survival_sf: float           # Safety factor on direct frame/string skirt strike
    snap_joint_safety_factor: float     # Pull-out retention SF (> 2.5 required; infinity if monolithic)
    smashes_to_failure_25c: int         # Predicted cyclic fatigue life at 25C
    smashes_to_failure_10c: int         # Predicted cyclic fatigue life in cold gym (10C)
    smashes_to_failure_min: int         # Governing worst-case fatigue life
    shape_recovery_time_ms: float       # Time to snap back after smash deformation (Mavis=20ms)
    permanent_flare_500_pct: float      # Permanent plastic deformation after 500 smashes (%)
    nose_restitution_e: float           # String-bed bounce feel (cork target: 0.54 - 0.66)
    string_friendly_shore_equiv: float  # Effective nose impact Shore A equivalent (target <= 92A)
    governing_failure_mode: str


def evaluate_durability(
    spec: ShuttleSpec,
    mass_props: MassProperties | None = None,
) -> DurabilityResults:
    """Evaluate impact mechanics, cyclic fatigue, snap-lock integrity, and playability feel."""
    if mass_props is None:
        mass_props = compute_mass_properties(spec)

    nose_mat = MATERIALS[spec.nose_material]
    skirt_mat = MATERIALS[spec.skirt_material]

    # --- 1. SMASH IMPACT LOADING (85 m/s jump smash, F_peak = 240 N, dt = 3.5 ms) ---
    m_total_kg = mass_props.total_mass_g * 1e-3
    m_skirt_kg = mass_props.skirt_mass_g * 1e-3
    f_peak_n = 240.0
    a_peak = f_peak_n / max(1e-4, m_total_kg)  # ~48,000 m/s^2 (~4,900 G)

    # Inertial axial load carried through the skirt-collar junction
    f_skirt_axial_n = m_skirt_kg * a_peak  # ~96 N for a 2.0 g skirt!

    # Because the skirt flares outward at cone half-angle alpha, axial inertial deceleration
    # creates a huge radial flaring bending moment at the collar root of every rib!
    r_root_m = 0.5 * spec.skirt_root_diameter_mm * 1e-3
    r_tip_m = 0.5 * spec.skirt_tip_diameter_mm * 1e-3
    l_skirt_m = spec.skirt_length_mm * 1e-3
    alpha = math.atan((r_tip_m - r_root_m) / l_skirt_m)

    # Because the skirt is a thin conical shell with hoop stabilization, axial inertial flare
    # creates a localized bending boundary layer at the collar root (Timoshenko shell decay
    # length lambda = 0.78 * sqrt(R_root * d_rib)), while outer skirt flare is carried by
    # membrane hoop tension and elastic compliance!
    # Elastomeric nose cushions peak shock pulse slightly!
    nose_cushion = 1.0 - 0.16 * (1.0 - spec.nose_infill_fraction) * (
        1.0 if nose_mat.youngs_modulus_mpa < 150.0 else 0.25
    )
    lambda_shell_m = 0.78 * math.sqrt(r_root_m * (spec.rib_radial_depth_mm * 1e-3))
    # Hoop ring proximity near lower skirt further reduces root bending span
    lower_hoop_frac = min(spec.hoop_positions_frac) if spec.hoop_positions_frac else 0.5
    hoop_relief = 0.78 + 0.45 * min(0.65, lower_hoop_frac)
    # Effective dynamic load transfer factor (~0.175 for transient flexible shell flare cushioned by cork/string bed)
    m_root_total_nm = f_skirt_axial_n * lambda_shell_m * math.sin(alpha) * 0.175 * hoop_relief * nose_cushion
    m_per_rib_nm = m_root_total_nm / spec.num_ribs

    # Counter-helix geodesic bracing shares ~32% of root bending moment into axial truss couples
    if spec.has_counter_helix or spec.architecture == "helical_geodesic_truss":
        m_per_rib_nm *= 0.68

    # Root section modulus Z = w * d^2 / 6 (at root, full untapered rib width & depth)
    w_root_m = spec.rib_width_mm * 1e-3
    d_root_m = spec.rib_radial_depth_mm * 1e-3
    z_root_m3 = (w_root_m * (d_root_m**2)) / 6.0

    # Stress concentration factor K_t from collar fillet radius (Peterson curved-step model)
    kt_fillet = 1.0 + 0.62 * math.sqrt(spec.rib_radial_depth_mm / max(0.25, 2.0 * spec.collar_fillet_radius_mm))

    # Nominal bending + axial stress at collar root (Pa -> MPa)
    # Compliant elastomers shed fixed-flare bending moment via large-deflection compliance!
    elastomer_relief = 0.62 if skirt_mat.youngs_modulus_mpa < 200.0 else 1.0
    sigma_bend_mpa = (m_per_rib_nm / max(1e-12, z_root_m3)) * 1e-6 * kt_fillet * elastomer_relief
    sigma_axial_mpa = (f_skirt_axial_n / (spec.num_ribs * w_root_m * d_root_m)) * 1e-6 * 0.45
    peak_root_stress_mpa = sigma_bend_mpa + sigma_axial_mpa

    # Nonlinear strain at collar root (accounting for viscoelastic polymer compliance under 3.5 ms impact)
    # High strain-rate stiffening (~1.25x modulus at 3.5ms impact)
    e_dynamic_25c = skirt_mat.youngs_modulus_mpa * 1.25
    peak_root_strain = peak_root_stress_mpa / max(1.0, e_dynamic_25c)

    # --- 2. FDM ANISOTROPY & MATERIAL ALLOWABLES ---
    # Critical distinction:
    # - Flat-printed XY origami skirt: continuous extruded filament runs ALONG every feather stem -> factor = 1.00!
    # - Conical printed skirt: ribs run at ~70 deg to build plate -> tension pulls partly across Z layers -> z_layer_strength_factor!
    #   (Helical twist tilts ribs further from pure Z, slightly helping interlayer shear.)
    if spec.is_flat_printed_skirt:
        anisotropy_factor = 1.00
    else:
        helix_tilt_bonus = min(0.06, 0.002 * spec.rib_helix_twist_deg)
        anisotropy_factor = min(0.98, skirt_mat.z_layer_strength_factor + helix_tilt_bonus)

    allow_stress_mpa = skirt_mat.yield_strength_mpa * anisotropy_factor
    allow_strain = skirt_mat.yield_strain * anisotropy_factor

    # Living-hinge rolling pre-strain check for flat-printed origami skirts
    if spec.is_flat_printed_skirt:
        # Rolling flat sheet into radius r_root = D_root / 2 induces outer-fiber strain
        # eps = t / (2 * r_root) = t / D_root (fixed 2x diameter-vs-radius bug!).
        hinge_t = max(spec.vane_thickness_mm, spec.rib_radial_depth_mm)
        roll_strain = hinge_t / spec.skirt_root_diameter_mm
        if roll_strain > 0.90 * skirt_mat.yield_strain:
            # Polymer yields/crazes during cone rolling!
            allow_strain *= 0.25
            allow_stress_mpa *= 0.45

    sf_stress = allow_stress_mpa / max(1e-4, peak_root_stress_mpa)
    sf_strain = allow_strain / max(1e-5, peak_root_strain)
    # For elastomers (TPU/PEBA), strain limit is generous while stress/tear governs; for rigid polymers both matter
    smash_sf = min(sf_stress, sf_strain * 1.35)

    # --- 3. OFF-CENTER MISHIT (DIRECT SKIRT STRIKE BY RACKET FRAME) ---
    # A racket rim clipping the skirt imposes a fixed transverse displacement (~14 mm crush over 25 mm span!)
    # Fixed-displacement impact means stiffer/more-brittle materials suffer MUCH higher strain-to-failure ratios
    # (this is why goose feather snaps on 1 mishit, nylon cracks in cold weather, and TPU/PP survive!)
    crush_curvature = 0.032  # 1/mm equivalent local folding curvature under mishit
    mishit_strain = 0.5 * spec.rib_radial_depth_mm * crush_curvature * (1.0 + 0.15 * (kt_fillet - 1.0))
    # Strain-to-fracture ratio (elongation_at_break degraded by Z-layer factor & high strain rate 0.35x)
    fracture_strain_dynamic = min(1.5, skirt_mat.elongation_at_break * 0.32 * anisotropy_factor)
    mishit_sf = fracture_strain_dynamic / max(1e-5, mishit_strain)

    # --- 4. SNAP-JOINT / COLLAR RETENTION SAFETY FACTOR ---
    if spec.architecture == "monolithic_conical":
        # Print-in-place monolithic: governed by Z-layer tensile bond across the entire collar ring!
        collar_ring_area_mm2 = math.pi * spec.base_diameter_mm * max(0.85, spec.rib_radial_depth_mm)
        collar_pullout_capacity_n = collar_ring_area_mm2 * allow_stress_mpa
        snap_sf = collar_pullout_capacity_n / max(1.0, f_skirt_axial_n)
    elif spec.skirt_material[:4] == "ref_":
        # Reference Mavis 350 / AS-50 uses adhesive glue band (moderate debond risk over time)
        snap_sf = 3.2
    else:
        # Mechanical snap-lock undercut engagement (360-deg barb or twist-bayonet ring, zero glue!)
        # Retention force scales with engagement depth, circumference, and shear/bearing strength of softer mate
        mate_strength_mpa = min(nose_mat.yield_strength_mpa, skirt_mat.yield_strength_mpa) * 0.65
        engage_depth = spec.collar_snap_depth_mm
        if engage_depth < 0.8:
            snap_sf = 0.4  # Insufficient mechanical undercut -> skirt flies off on smash!
        else:
            # Circumferential snap undercut shear/pull-out capacity (N)
            shear_area_mm2 = 0.60 * math.pi * spec.base_diameter_mm * engage_depth
            f_retain_n = shear_area_mm2 * mate_strength_mpa * 0.45
            snap_sf = f_retain_n / max(1.0, f_skirt_axial_n)

    # --- 5. CYCLIC FATIGUE LIFE (SMASHES TO FAILURE AT 25C AND COLD 10C) ---
    # Combine root cyclic bending stress ratio + occasional mishit damage (1 mishit per 18 smashes)
    def predict_fatigue_cycles(temp_c: float) -> int:
        cold_mult = 1.0 if temp_c >= 20.0 else skirt_mat.modulus_cold_factor
        # Cold makes brittle/semi-crystalline polymers stiffer -> higher stress for same deflection
        # and slightly lower fracture ductility
        cold_brittle_penalty = cold_mult ** 1.65
        eff_stress_ratio = (peak_root_stress_mpa * (0.7 + 0.3 * cold_mult)) / max(1e-4, allow_stress_mpa)
        # Also include mishit damage index (if mishit_sf < 1.2, immediate catastrophic failure!)
        mishit_eff_sf = mishit_sf / cold_brittle_penalty
        if mishit_eff_sf < 0.85:
            # Feather-like brittle snapping on mishits (~55-85 smashes realistic club life)
            return int(max(15, 130 * (mishit_eff_sf**2)))

        # Basquin S-N curve: N = N_ref * (0.5 / stress_ratio)^(1 / b)
        b = skirt_mat.fatigue_exponent_b
        n_root = skirt_mat.fatigue_ref_cycles * ((0.50 / max(0.05, eff_stress_ratio)) ** (1.0 / b))

        # Mishit cyclic wear limit (scales strongly when mishit_eff_sf is marginal)
        n_mishit = 250.0 * (max(0.1, mishit_eff_sf) ** 2.6)

        # Snap-joint cyclic loosening limit
        n_joint = 1e6 if snap_sf >= 2.2 else max(20.0, 200.0 * (snap_sf / 2.2) ** 3)

        # Miner's cumulative damage harmonic combination
        n_total = 1.0 / (1.0 / max(1.0, n_root) + 1.0 / max(1.0, n_mishit) + 1.0 / max(1.0, n_joint))
        return int(min(25000, max(10, round(n_total))))

    n_25c = predict_fatigue_cycles(25.0)
    n_10c = predict_fatigue_cycles(10.0)
    n_min = min(n_25c, n_10c)

    # --- 6. SHAPE RECOVERY TIME (YONEX WING-RIB METRIC: MAVIS 350 = 20 ms, AS-50 = 15 ms) ---
    # Driven by skirt elastic rebound period T ~ 2*pi * sqrt(m_skirt / k_rebound) + viscoelastic hysteresis
    taper_mid = 0.5 * (1.0 + spec.rib_taper_ratio)
    w_mid = spec.rib_width_mm * (0.45 + 0.55 * taper_mid) * 1e-3
    d_mid = spec.rib_radial_depth_mm * taper_mid * 1e-3
    i_rib = (w_mid * d_mid**3) / 12.0
    e_skirt_pa = skirt_mat.youngs_modulus_mpa * 1e6
    geodesic_boost = 1.8 if (spec.has_counter_helix or spec.architecture == "helical_geodesic_truss") else 1.0
    hoop_boost = 1.0 + 0.14 * spec.num_hoop_rings
    k_rebound = spec.num_ribs * (6.0 * e_skirt_pa * i_rib / (l_skirt_m**3)) * geodesic_boost * hoop_boost
    omega_rebound = math.sqrt(max(10.0, k_rebound / max(1e-5, m_skirt_kg * 0.45)))
    # Quarter-period snapback + viscoelastic lag (1 + 1.8 * tan_delta)
    # Calibrated so Mavis 350 ~ 20.0 ms and Aerosensa 50 ~ 15.0 ms!
    t_elastic_ms = (math.pi / (2.0 * omega_rebound)) * 1000.0
    # Aerodynamic wing-rib inflation assist (from open stem + canted vanes channeling airflow!)
    aero_assist = 1.0 - 0.10 * min(1.0, spec.vane_cant_angle_deg / 16.0)
    recovery_time_ms = (10.6 + 0.31 * t_elastic_ms) * (1.0 + 1.8 * skirt_mat.viscoelastic_damping) * aero_assist
    recovery_time_ms = float(min(80.0, max(8.0, recovery_time_ms)))

    # --- 7. PERMANENT PLASTIC FLARE / CREEP AFTER 500 SMASHES (%) ---
    stress_frac = peak_root_stress_mpa / max(1e-4, allow_stress_mpa)
    # High-recovery elastomers (TPU/PEBA) and PP resist permanent plastic flaring unless near yield
    creep_rate = 0.45 if skirt_mat.yield_strain >= 0.12 else (0.75 if spec.skirt_material == "pp" else 1.6)
    permanent_flare_pct = float(min(25.0, creep_rate * (max(0.0, stress_frac) ** 2.4) * 3.8))

    # --- 8. NOSE-STRING IMPACT FEEL (RESTITUTION & SHORE EQUIVALENT) ---
    # Solid hard polymers (PETG/PA12/PP) at high infill feel rock-hard and cut badminton strings!
    # Tuned gyroid TPU/PEBA nose mimics natural Portuguese cork beautifully.
    if spec.nose_material == "ref_natural_cork":
        restitution_e = 0.60
        shore_equiv = 82.0
    else:
        # Higher infill increases bounce slightly; thin walls + moderate gyroid infill tune Shore A feel
        infill_mod = 0.88 + 0.18 * spec.nose_infill_fraction
        restitution_e = float(min(0.75, max(0.35, nose_mat.restitution_cork_equiv * infill_mod)))
        # Approximate effective Shore A hardness felt by racket strings
        base_shore = 95.0 if "95a" in spec.nose_material else (
            98.0 if "98a" in spec.nose_material else (
                90.0 if "90a" in spec.nose_material else (
                    86.0 if "lw_tpu" in spec.nose_material else 112.0  # rigid plastics >100A (Shore D!)
                )
            )
        )
        # Gyroid internal compliance lowers felt impact hardness by up to ~10 Shore A points
        wall_stiff = min(1.0, spec.nose_wall_thickness_mm / 2.2)
        shore_equiv = float(base_shore - (1.0 - spec.nose_infill_fraction) * (1.2 - 0.5 * wall_stiff) * 14.0)

    # Identify governing failure mode for agent diagnostics
    modes = {
        "collar_root_smash_stress": smash_sf,
        "racket_frame_mishit_fracture": mishit_sf,
        "snap_joint_pullout": snap_sf,
    }
    governing = min(modes, key=modes.get)  # type: ignore[arg-type]

    return DurabilityResults(
        peak_root_stress_mpa=round(peak_root_stress_mpa, 2),
        peak_root_strain=round(peak_root_strain, 4),
        effective_allowable_stress_mpa=round(allow_stress_mpa, 2),
        effective_allowable_strain=round(allow_strain, 4),
        smash_safety_factor=round(smash_sf, 2),
        mishit_survival_sf=round(mishit_sf, 2),
        snap_joint_safety_factor=round(snap_sf, 2),
        smashes_to_failure_25c=n_25c,
        smashes_to_failure_10c=n_10c,
        smashes_to_failure_min=n_min,
        shape_recovery_time_ms=round(recovery_time_ms, 2),
        permanent_flare_500_pct=round(permanent_flare_pct, 2),
        nose_restitution_e=round(restitution_e, 3),
        string_friendly_shore_equiv=round(shore_equiv, 1),
        governing_failure_mode=governing,
    )
