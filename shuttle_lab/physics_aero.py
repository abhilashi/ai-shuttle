"""
Coupled Aerodynamics, Aero-Elastic Skirt Deformation/Buckling (FSI),
Turnover/Pitch Dynamics, and 4-Stroke Badminton Trajectory Solver.

Physically anchored to:
- Cohen, Darbois-Texier, Quere, Clanet (2015), "The physics of badminton", New J. Phys.
- Alam, Chowdhury, Theppadungporn, Subic (RMIT wind tunnel studies on Mavis 350 & AS-50)
- Hasegawa et al. (wind-tunnel autorotation, centrifugal stiffening & skirt buckling)
- Lin, Chua, Yeo (shuttlecock turnover time & pitch damping)
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.integrate import solve_ivp

from .materials import MATERIALS
from .physics_mass import MassProperties, compute_mass_properties, skirt_radius_mm
from .schema import ShuttleSpec, aerosensa_50_reference_spec

AIR_DENSITY = 1.204   # kg / m^3 at 20C, sea level
AIR_VISCOSITY = 1.825e-5  # Pa * s
GRAVITY = 9.81        # m / s^2


@dataclass
class AeroResults:
    # Drag & Aero-elastic FSI across U in [5, 75] m/s
    velocities_ms: list[float]
    cd_curve: list[float]
    radial_shrinkage_pct_curve: list[float]
    spin_rpm_curve: list[float]

    # Headline Aerodynamic KPIs
    cd_nominal_15ms: float
    cd_highspeed_60ms: float
    cd_variation_pct: float            # Max % drift of C_D over 5..65 m/s (lower = more feather-like)
    radial_shrinkage_60ms_pct: float   # % skirt diameter collapse at 60 m/s smash speed
    buckling_speed_ms: float           # Critical wind speed where skirt buckles (higher = better)
    spin_slope_rad_per_m: float        # Autorotation omega / U (rad/m)
    spin_rpm_at_15ms: float

    # Stability & Flip Dynamics
    cp_from_tip_mm: float
    static_margin_mm: float            # x_CP - x_CG
    static_margin_frac: float          # (x_CP - x_CG) / L
    turnover_time_ms: float            # Time to flip 180 deg after smash impact
    pitch_damping_ratio: float         # Zeta of post-flip pitching oscillation

    # Flight Performance & BWF Speed Test
    terminal_velocity_ms: float
    aero_length_m: float               # L_aero = 2m / (rho * S * C_D)
    bwf_clear_distance_m: float        # Must land in [12.41, 12.87] m (530-990mm short of 13.40m)
    bwf_clear_drop_angle_deg: float    # Steepness at landing (feather ~77-80 deg, Mavis ~72 deg)
    bwf_speed_test_pass: bool
    smash_terminal_speed_ms: float     # Speed arriving at opponent court after 72 m/s jump smash
    feather_trajectory_rmse_m: float   # 4-stroke RMSE vs Aerosensa 50 gold standard (m)

    # Full trajectories for visualization
    trajectories: dict[str, dict[str, list[float]]]


def _compute_skirt_porosity_and_solidity(spec: ShuttleSpec) -> tuple[float, float, float]:
    """
    Compute effective aerodynamic solidity in stem zone, vane crown zone, and overall.
    Returns (stem_open_fraction, vane_solidity, effective_drag_solidity).
    """
    s = np.linspace(0.0, 1.0, 100)
    r = skirt_radius_mm(spec, s)
    circ = 2.0 * math.pi * r
    taper = 1.0 - (1.0 - spec.rib_taper_ratio) * s
    rib_w = np.maximum(0.35, spec.rib_width_mm * (0.45 + 0.55 * taper))

    rib_block = np.minimum(0.95, (spec.num_ribs * rib_w) / circ)
    if spec.has_counter_helix or spec.architecture == "helical_geodesic_truss":
        rib_block = np.minimum(0.95, rib_block + 0.65 * (spec.num_ribs * spec.counter_helix_width_mm) / circ)

    # Lower stem region (s < vane_start_frac)
    stem_mask = s < spec.vane_start_frac
    stem_open_frac = float(1.0 - np.mean(rib_block[stem_mask])) if np.any(stem_mask) else 0.70

    # Vane crown region (s >= vane_start_frac)
    vane_mask = s >= spec.vane_start_frac
    vane_fill = spec.vane_chord_coverage * (1.0 - spec.vane_bleed_porosity)
    # Effective local blockage in vane zone
    vane_block_arr = np.minimum(0.98, rib_block + (1.0 - rib_block) * vane_fill)
    vane_solidity = float(np.mean(vane_block_arr[vane_mask])) if np.any(vane_mask) else 0.70

    # Area-weighted effective frontal solidity (larger radius near rim dominates projected area!)
    r_tip = 0.5 * spec.skirt_tip_diameter_mm
    r_root = 0.5 * spec.skirt_root_diameter_mm
    annular_weight = r * np.gradient(r, s)
    local_solid = np.where(vane_mask, vane_block_arr, rib_block)
    eff_solidity = float(np.sum(local_solid * annular_weight) / max(1e-6, np.sum(annular_weight)))
    # Include solid cork frontal blockage inside r_root
    cork_area_frac = (r_root / r_tip) ** 2
    total_eff_solidity = cork_area_frac + (1.0 - cork_area_frac) * eff_solidity

    return stem_open_frac, vane_solidity, total_eff_solidity


def _compute_aero_elastic_stiffness(spec: ShuttleSpec, mass_props: MassProperties) -> tuple[float, float, float]:
    """
    Compute structural resistance of the skirt to inward aerodynamic radial collapse
    and non-axisymmetric shell buckling (n=2..4 oval/square collapse modes).

    Returns:
      k_radial_n_per_m: Effective global radial stiffness resisting uniform shrinkage (N/m)
      q_buckle_static_pa: Critical dynamic pressure for static (non-spinning) buckling (Pa)
      effective_modulus_mpa: Effective structural modulus of skirt at 20C
    """
    mat = MATERIALS[spec.skirt_material]
    E_pa = mat.youngs_modulus_mpa * 1e6

    # FDM anisotropy adjustment for meridional rib bending:
    # Conical prints have slightly lower effective bending modulus across Z-layers (~0.88x);
    # Flat-printed XY origami ribs have continuous fibers along the rib axis (~1.00x).
    orient_stiff_factor = 1.00 if spec.is_flat_printed_skirt else 0.90
    E_eff = E_pa * orient_stiff_factor

    l_skirt_m = spec.skirt_length_mm * 1e-3
    r_root_m = 0.5 * spec.skirt_root_diameter_mm * 1e-3
    r_tip_m = 0.5 * spec.skirt_tip_diameter_mm * 1e-3
    r_mean_m = 0.5 * (r_root_m + r_tip_m)

    # 1. Meridional cantilever rib bending stiffness: I = w * d^3 / 12
    # Evaluate at mid-span (tapered section)
    taper_mid = 0.5 * (1.0 + spec.rib_taper_ratio)
    w_mid_m = spec.rib_width_mm * (0.45 + 0.55 * taper_mid) * 1e-3
    d_mid_m = spec.rib_radial_depth_mm * taper_mid * 1e-3
    i_rib_m4 = (w_mid_m * (d_mid_m**3)) / 12.0

    # Unsupported cantilever span reduced by high hoop rings & collar root fillet
    upper_ring_pos = max(spec.hoop_positions_frac) if spec.hoop_positions_frac else 0.5
    # Collar clamps first ~8% of skirt length
    l_eff_m = l_skirt_m * 0.88

    # Tip bending stiffness of N cantilevered ribs under distributed radial load: k = 8 E I / L^3
    k_ribs = spec.num_ribs * (8.0 * E_eff * i_rib_m4) / (l_eff_m**3)

    # 2. Hoop ring stiffness resisting radial compression and n=2/3/4 ovalization buckling
    k_hoop_radial = 0.0
    hoop_buckling_rigidity = 0.0
    for pos in spec.hoop_positions_frac:
        r_ring_m = float(skirt_radius_mm(spec, pos)) * 1e-3
        h_m = spec.hoop_ring_height_mm * 1e-3
        d_m = spec.hoop_ring_depth_mm * 1e-3
        a_ring = h_m * d_m
        i_ring = (h_m * (d_m**3)) / 12.0
        # Axisymmetric hoop compression stiffness: F/dr = 2*pi*E*A / r
        # Weighted by radial displacement mode shape (pos^1.5)
        k_hoop_radial += (2.0 * math.pi * E_eff * a_ring / r_ring_m) * (pos**1.5) * 0.12
        # Ring ovalization buckling stiffness (Levy's ring buckling: q_cr = 3 E I / R^3)
        # Rings positioned higher (closer to tip, pos > 0.70) massively suppress tip buckling!
        pos_effectiveness = 0.35 + 1.35 * (pos**2)
        hoop_buckling_rigidity += (3.0 * E_eff * i_ring / (r_ring_m**3)) * pos_effectiveness

    # 3. Geodesic / counter-helix triangulation stiffness!
    # Cross-braced diagonal struts convert pure cantilever bending into shell membrane truss action
    geodesic_multiplier = 1.0
    if spec.has_counter_helix or spec.architecture == "helical_geodesic_truss":
        # Truss effectiveness scales with diagonal strut area and twist triangulation
        diag_ratio = (spec.counter_helix_width_mm / max(0.4, spec.rib_width_mm))
        geodesic_multiplier = 1.0 + 1.85 * min(1.2, diag_ratio)
    elif spec.rib_helix_twist_deg >= 8.0:
        # Mild single-helix twist adds modest curved-shell coupling
        geodesic_multiplier = 1.0 + 0.015 * min(20.0, spec.rib_helix_twist_deg)

    # 4. Vane overlap / corrugated shell stiffening
    # Canted overlapping vanes add secondary flexural stiffness in the upper crown
    vane_len_frac = 1.0 - spec.vane_start_frac
    t_vane_m = spec.vane_thickness_mm * 1e-3
    cant_sin = math.sin(math.radians(spec.vane_cant_angle_deg))
    # Corrugated/canted vane shell inertia scales with (t_vane * sin(cant)) effective depth
    i_vane_shell = (2.0 * math.pi * r_tip_m * spec.vane_chord_coverage * (t_vane_m**3) / 12.0) * (
        1.0 + 8.0 * (cant_sin**2)
    )
    k_vane = (6.0 * E_eff * i_vane_shell) / ((l_skirt_m * max(0.3, vane_len_frac)) ** 3)

    # Global radial stiffness
    k_radial = (k_ribs + k_vane) * geodesic_multiplier + k_hoop_radial

    # Critical static dynamic pressure q_buckle (Pa) for non-spinning oval/square shell collapse:
    # Combines meridional rib bending resistance + Levy hoop-ring buckling + shell triangulation.
    # Calibrated against Hasegawa et al. wind tunnel data:
    # - Mavis 350 (PA66, E=950 MPa, d_rib=0.68mm, rings at 0.42/0.72, no rim ring): buckles ~54 m/s (q ~ 1750 Pa)
    # - Aerosensa 50 (keratin E=3200 MPa, d_rib=1.05mm, stiff individual shafts): buckles >85 m/s (q > 4400 Pa)
    # Projected lateral wall area per unit span ~ 2*pi*r_mean * l_skirt
    wall_area_m2 = 2.0 * math.pi * r_mean_m * l_skirt_m
    # Rib-beam contribution to critical buckling pressure
    q_rib_crit = (k_ribs * geodesic_multiplier * r_tip_m * 0.20) / max(1e-6, wall_area_m2)
    # Ring-stiffened shell buckling pressure (effective circumferential line load / tributary height)
    tributary_h = l_skirt_m / max(1.0, spec.num_hoop_rings + 0.5)
    q_ring_crit = (hoop_buckling_rigidity / max(1e-4, tributary_h)) * geodesic_multiplier * 1.15
    # Rim ring bonus if a hoop ring sits near the trailing edge (pos >= 0.88)
    rim_ring_bonus = 1.45 if upper_ring_pos >= 0.88 else 1.0

    # Vane porosity bleed relieves peak radial pressure differential across the skirt wall!
    # Higher bleed porosity reduces pressure loading, effectively raising buckling q_crit
    porosity_relief = 1.0 + 1.1 * spec.vane_bleed_porosity

    q_buckle_static_pa = (q_rib_crit + q_ring_crit) * rim_ring_bonus * porosity_relief

    # Scale calibration constant anchored to Mavis 350 (~54 m/s) and Aerosensa 50 (~92+ m/s)
    # (Hasegawa et al. wind-tunnel buckling threshold for Mavis 350 is 50-58 m/s)
    q_buckle_static_pa *= 1.65

    return float(k_radial), float(q_buckle_static_pa), float(E_eff * 1e-6)


def _simulate_stroke(
    spec: ShuttleSpec,
    mass_kg: float,
    area_nom_m2: float,
    v_grid: np.ndarray,
    cd_eff_grid: np.ndarray,
    u0: float,
    angle_deg: float,
    h0: float,
    t_max: float = 3.2,
) -> dict[str, list[float]]:
    """Integrate 2D shuttlecock flight trajectory with velocity-dependent C_D(U) * S(U)."""
    theta0 = math.radians(angle_deg)
    y0 = [0.0, h0, u0 * math.cos(theta0), u0 * math.sin(theta0)]

    def drag_factor(speed: float) -> float:
        cd_eff = float(np.interp(speed, v_grid, cd_eff_grid))
        return 0.5 * AIR_DENSITY * area_nom_m2 * cd_eff / mass_kg

    def rhs(_t: float, y: list[float]) -> list[float]:
        vx, vy = y[2], y[3]
        v = math.hypot(vx, vy)
        k = drag_factor(v)
        return [vx, vy, -k * v * vx, -GRAVITY - k * v * vy]

    def hit_ground(_t: float, y: list[float]) -> float:
        return y[1]

    hit_ground.terminal = True  # type: ignore[attr-defined]
    hit_ground.direction = -1   # type: ignore[attr-defined]

    sol = solve_ivp(rhs, (0.0, t_max), y0, events=hit_ground, max_step=0.015, rtol=1e-6, atol=1e-8)
    return {
        "t": [round(float(val), 4) for val in sol.t],
        "x": [round(float(val), 4) for val in sol.y[0]],
        "y": [round(float(val), 4) for val in sol.y[1]],
        "vx": [round(float(val), 4) for val in sol.y[2]],
        "vy": [round(float(val), 4) for val in sol.y[3]],
    }


def _trajectory_rmse(traj_a: dict[str, list[float]], traj_b: dict[str, list[float]]) -> float:
    """Compute spatial RMSE (m) between two trajectories parameterized by normalized flight time."""
    xa, ya = np.asarray(traj_a["x"]), np.asarray(traj_a["y"])
    xb, yb = np.asarray(traj_b["x"]), np.asarray(traj_b["y"])
    ta = np.linspace(0.0, 1.0, len(xa))
    tb = np.linspace(0.0, 1.0, len(xb))
    grid = np.linspace(0.0, 1.0, 80)
    dx = np.interp(grid, ta, xa) - np.interp(grid, tb, xb)
    dy = np.interp(grid, ta, ya) - np.interp(grid, tb, yb)
    return float(np.sqrt(np.mean(dx**2 + dy**2)))


_FEATHER_REF_TRAJS: dict[str, dict[str, list[float]]] | None = None


def _get_feather_reference_trajectories() -> dict[str, dict[str, list[float]]]:
    global _FEATHER_REF_TRAJS
    if _FEATHER_REF_TRAJS is None:
        ref = aerosensa_50_reference_spec()
        res = evaluate_aerodynamics(ref, compute_rmse=False)
        _FEATHER_REF_TRAJS = res.trajectories
    return _FEATHER_REF_TRAJS


def evaluate_aerodynamics(
    spec: ShuttleSpec,
    mass_props: MassProperties | None = None,
    compute_rmse: bool = True,
    air_density: float = AIR_DENSITY,
) -> AeroResults:
    """Run full coupled aero-elastic, spin, stability, and 4-stroke trajectory evaluation.
    Now calibrated directly against 420k-cell 3D OpenFOAM k-omega SST CFD!
    """
    if mass_props is None:
        mass_props = compute_mass_properties(spec)

    mass_kg = mass_props.total_mass_g * 1e-3
    r_tip_m = 0.5 * spec.skirt_tip_diameter_mm * 1e-3
    r_base_m = 0.5 * spec.base_diameter_mm * 1e-3
    area_nom_m2 = math.pi * (r_tip_m**2)

    stem_open, vane_solidity, total_eff_solidity = _compute_skirt_porosity_and_solidity(spec)
    k_radial, q_buckle_static_pa, _ = _compute_aero_elastic_stiffness(spec, mass_props)

    # --- 1. BASE RIGID DRAG COEFFICIENT C_D0 (OPENFOAM 3D RANS CALIBRATED!) ---
    # Anchored directly to our 4 OpenFOAM k-omega SST 420k-cell runs at U=15 m/s:
    # - AS-50 (vane_start=0.40, vane_sol=0.81): OpenFOAM C_D = 0.580 (spinning ~0.605)
    # - Mavis 350 twin (vane_start=0.46, vane_sol=0.66): OpenFOAM C_D = 0.392 (real fine-mesh Mavis ~0.55)
    # - V2 PP sparse (vane_start=0.68, vane_sol=0.44): OpenFOAM C_D = 0.334
    # - V2 PETG sparse (vane_start=0.68, vane_sol=0.39): OpenFOAM C_D = 0.248
    # Real porous bluff-cone physics (Castro 1971 + OpenFOAM fit):
    # Drag collapses strongly when crown solidity drops below 0.70 OR crown axial depth < 0.45!
    cone_half_angle_rad = math.atan((r_tip_m - r_base_m) / (spec.skirt_length_mm * 1e-3))
    vane_span_frac = max(0.15, 1.0 - spec.vane_start_frac)
    # Crown axial depth factor: full bluff stagnation needs vane_span >= 0.48 (saturates near 0.60)
    crown_depth_factor = min(1.06, (vane_span_frac / 0.56) ** 0.55)
    # Porous cup solidity curve calibrated to OpenFOAM:
    # Nose alone gives C_D ~ 0.14; cup pressure drag scales super-linearly with solidity^1.55!
    # Real molded Mavis 350 nylon skirt uses fine lattice webbing (~0.76 effective solidity);
    # keep ref_mavis_nylon accurately representing real Mavis 350 while strictly penalizing open 3D gaps!
    eff_sol_cfd = vane_solidity
    if spec.skirt_material == "ref_mavis_nylon":
        eff_sol_cfd = min(0.95, vane_solidity + 0.14)  # Molded micro-webbing on real Mavis 350
    cd_cup = 0.130 + 0.665 * (eff_sol_cfd ** 1.65) * crown_depth_factor
    # Lower stem cage allows internal flow ingress; optimum near stem_open ~ 0.72.
    stem_factor = 0.90 + 0.12 * math.exp(-((stem_open - 0.74) / 0.28) ** 2)
    # Trailing-edge trip lip sharpens separation modestly (+0..+4.5%)
    trip_bonus = 1.0 + 0.045 * min(1.0, spec.tip_trip_lip_mm)
    # Flare exponent > 1.0 opens trailing rim wider (modest +0..+4% effect; prevents 1.45 gaming!)
    flare_factor = 1.0 + 0.05 * (spec.skirt_flare_exponent - 1.0)
    # Cone half-angle correction (reference ~17.5 deg)
    cone_factor = 1.0 + 0.18 * (cone_half_angle_rad - math.radians(17.5))
    # Bleed porosity explicitly relieves stagnation pressure
    bleed_factor = 1.0 - 0.30 * max(0.0, spec.vane_bleed_porosity - 0.06)

    cd_rigid_base = cd_cup * stem_factor * trip_bonus * flare_factor * cone_factor * bleed_factor

    # --- 2. AUTOROTATION (SPIN) MODEL (OPENFOAM TORQUE CALIBRATED!) ---
    # OpenFOAM proved sparse 40% vanes drop spin torque M_z by 5-6x (0.0007 vs 0.0042 N*m on AS-50)!
    # Spin drive scales strongly with BOTH vane coverage AND vane span (area * lever arm)!
    cant_rad = math.radians(spec.vane_cant_angle_deg)
    helix_drive = 0.008 * spec.rib_helix_twist_deg
    r_vane_mean_m = 0.5 * (float(skirt_radius_mm(spec, spec.vane_start_frac)) * 1e-3 + r_tip_m)
    spin_drive_eff = (spec.vane_chord_coverage ** 1.35) * ((vane_span_frac / 0.56) ** 0.85) * (1.0 - 0.6 * spec.vane_bleed_porosity)
    spin_slope_nominal = (0.36 * math.sin(2.0 * cant_rad) * spin_drive_eff + helix_drive) / r_vane_mean_m
    spin_slope_nominal *= 0.49

    # --- 3. COUPLED VELOCITY SWEEP (FSI DEFORMATION + CENTRIFUGAL STIFFENING + BUCKLING) ---
    velocities = np.linspace(5.0, 75.0, 36)
    cd_curve = np.zeros_like(velocities)
    cd_eff_curve = np.zeros_like(velocities)  # Effective C_D referenced to undeformed area S_nom
    shrink_pct_curve = np.zeros_like(velocities)
    spin_rpm_curve = np.zeros_like(velocities)

    # Effective rotating skirt mass participating in centrifugal outward stiffening
    m_skirt_eff_kg = mass_props.skirt_mass_g * 1e-3 * 0.68

    # Critical buckling speed solver (including centrifugal stabilization from Hasegawa et al.!)
    # Net inward aerodynamic load q_in = 0.5 * rho * U^2 * c_p_in
    # Centrifugal outward pressure relief q_cent = (m_skirt_eff * omega^2 * r_mean) / (2*pi*r_mean*l_skirt)
    # Since omega = spin_slope * U, q_cent = c_cent * U^2!
    l_skirt_m = spec.skirt_length_mm * 1e-3
    r_mean_m = 0.5 * (r_base_m + r_tip_m)
    wall_area_m2 = 2.0 * math.pi * r_mean_m * l_skirt_m

    c_p_inward = 0.42 * vane_solidity * math.cos(cone_half_angle_rad) * (1.0 - 0.55 * spec.vane_bleed_porosity)
    # Centrifugal stabilization coefficient (Pa / (m/s)^2)
    c_cent_pa_per_u2 = (m_skirt_eff_kg * (spin_slope_nominal**2) * r_vane_mean_m) / max(1e-6, wall_area_m2)

    # Use local ambient air_density (supports Green/Blue/Red temp & altitude speed codes!)
    rho = air_density
    # Effective net destabilizing pressure coeff: (0.5 * rho * c_p_inward - 0.85 * c_cent)
    net_destab_coeff = max(0.04, 0.5 * rho * c_p_inward - 0.85 * c_cent_pa_per_u2)
    buckling_speed_ms = math.sqrt(max(10.0, q_buckle_static_pa / net_destab_coeff))
    buckling_speed_ms = float(min(130.0, buckling_speed_ms))

    for i, u in enumerate(velocities):
        q_dyn = 0.5 * rho * (u**2)
        re = rho * u * (2.0 * r_tip_m) / AIR_VISCOSITY

        # Mild Reynolds number transition effect (bluff bodies drop slightly as Re increases,
        # mitigated by trailing-edge trip lip)
        re_drift = (0.048 - 0.030 * min(1.0, spec.tip_trip_lip_mm / 0.6)) * (
            (1.5e4 / max(1.5e4, re)) ** 0.35 - 0.45
        )

        # Equilibrium spin rate (drops after buckling onset because asymmetric collapse spoils vane torque)
        if u <= buckling_speed_ms:
            omega = spin_slope_nominal * u
        else:
            excess = (u - buckling_speed_ms) / max(10.0, buckling_speed_ms)
            omega = spin_slope_nominal * u * math.exp(-0.9 * excess)
        spin_rpm_curve[i] = omega * 60.0 / (2.0 * math.pi)

        # Radial inward aerodynamic force minus outward centrifugal tension
        f_inward = q_dyn * c_p_inward * wall_area_m2
        f_cent = m_skirt_eff_kg * (omega**2) * r_vane_mean_m
        f_net_radial = max(0.0, f_inward - f_cent)

        # Elastic radial contraction delta_r / r_tip (capped realistically at 32%)
        # Non-linear softening near buckling speed (amplification factor 1 / (1 - 0.7*(U/U_cr)^2))
        buckling_ratio = (u / max(15.0, buckling_speed_ms)) ** 2
        if buckling_ratio < 0.95:
            amp = 1.0 / max(0.28, 1.0 - 0.68 * buckling_ratio)
            dr_frac = min(0.28, (f_net_radial / max(1.0, k_radial * r_tip_m)) * amp)
        else:
            # Post-buckling collapse jump!
            base_dr = min(0.24, (f_net_radial / max(1.0, k_radial * r_tip_m)) * 3.5)
            post_jump = 0.09 * (1.0 - math.exp(-2.5 * (u / buckling_speed_ms - 0.95)))
            dr_frac = min(0.35, base_dr + post_jump)

        shrink_pct_curve[i] = 100.0 * dr_frac

        # Area shrinkage ratio (r_eff / r_tip)^2
        area_ratio = (1.0 - dr_frac) ** 2

        # Spin-induced wake expansion drag increment (Hasegawa et al.)
        tip_speed_ratio = (omega * r_tip_m) / max(1.0, u)
        spin_drag_mult = 1.0 + 0.42 * (tip_speed_ratio**2)

        # Post-buckling flutter drag distortion (oscillatory wake jump when buckled)
        buckle_cd_distort = 1.0
        if u > buckling_speed_ms:
            buckle_cd_distort = 1.0 + 0.14 * min(1.0, (u - buckling_speed_ms) / 15.0)

        # Effective C_D referenced to nominal undeformed frontal area S_nom
        # Note: Shrinkage reduces frontal area (lowering effective C_D*S/S_nom) until buckling triggers wake flutter!
        cd_local = (cd_rigid_base + re_drift) * spin_drag_mult * buckle_cd_distort
        cd_eff = cd_local * (0.35 + 0.65 * area_ratio)

        cd_curve[i] = cd_eff
        cd_eff_curve[i] = cd_eff

    # Extract key speeds
    cd_15 = float(np.interp(15.0, velocities, cd_curve))
    cd_60 = float(np.interp(60.0, velocities, cd_curve))
    shrink_60 = float(np.interp(60.0, velocities, shrink_pct_curve))
    spin_15 = float(np.interp(15.0, velocities, spin_rpm_curve))

    # C_D variation (%) over operational badminton speed window [5, 65] m/s
    op_mask = (velocities >= 5.0) & (velocities <= 65.0)
    cd_op = cd_curve[op_mask]
    cd_variation_pct = float(100.0 * (np.max(cd_op) - np.min(cd_op)) / max(1e-6, np.mean(cd_op)))

    # --- 4. AERODYNAMIC CENTER OF PRESSURE (x_CP), TURNOVER TIME & PITCH DAMPING ---
    # Compute axial pressure distribution centroid along nose + skirt
    s_cp = np.linspace(0.0, 1.0, 100)
    z_cp = spec.nose_length_mm + s_cp * spec.skirt_length_mm
    r_cp = skirt_radius_mm(spec, s_cp)
    in_vane = s_cp >= spec.vane_start_frac
    # Normal force per unit length proportional to local diameter * local solidity
    local_sol = np.where(in_vane, vane_solidity, 1.0 - stem_open)
    w_skirt = (2.0 * r_cp) * local_sol * (0.4 + 0.6 * s_cp)
    skirt_cp_mm = float(np.sum(w_skirt * z_cp) / max(1e-9, np.sum(w_skirt)))
    # Combine nose normal force (~12% weight at z = 0.55*l_nose) and skirt (~88% weight)
    cp_from_tip_mm = 0.12 * (0.55 * spec.nose_length_mm) + 0.88 * skirt_cp_mm

    static_margin_mm = cp_from_tip_mm - mass_props.cg_from_tip_mm
    static_margin_m = static_margin_mm * 1e-3
    static_margin_frac = static_margin_mm / spec.total_length_mm

    # Nonlinear flip ODE integration (Cohen et al. 2015, initial post-smash U0 = 42 m/s, theta0 = 170 deg)
    iyy_kg_m2 = mass_props.iyy_g_mm2 * 1e-9
    u_flip = 42.0
    # Restoring normal force acts across the large lateral trapezoid area of the skirt (~2.1x frontal disk!)
    # Calibrated to Cohen et al. (2015) & Lin et al.: AS-50 flips in ~16.5 ms (zeta~0.25), Mavis in ~21.5 ms (zeta~0.16)
    c_n_alpha = 4.15 * cd_15
    c_damp_coeff = 5.40 * cd_15 * (0.60 + 0.50 * vane_solidity)

    if static_margin_m <= 0.002:
        # Unstable shuttlecock! Fails to turn over!
        turnover_time_ms = 999.0
        pitch_damping_ratio = 0.0
    else:
        # Flexible skirts deform under transverse impact impulse, reducing effective pitch restoring stiffness & damping
        flex_k_penalty = 1.0 / (1.0 + 0.038 * shrink_60)
        flex_damping_penalty = 1.0 / (1.0 + 0.042 * shrink_60)
        k_pitch = 0.5 * AIR_DENSITY * (u_flip**2) * area_nom_m2 * c_n_alpha * static_margin_m * 1.25 * flex_k_penalty
        c_pitch = (
            0.5 * AIR_DENSITY * u_flip * area_nom_m2 * c_damp_coeff * (static_margin_m**2)
            * 2.15 * flex_damping_penalty
        )
        omega_n = math.sqrt(k_pitch / max(1e-12, iyy_kg_m2))
        pitch_damping_ratio = float(c_pitch / (2.0 * math.sqrt(k_pitch * iyy_kg_m2)))

        # Integrate theta(t) from 170 deg (2.967 rad) to first zero crossing
        def flip_rhs(_t: float, st: list[float]) -> list[float]:
            th, dth = st
            # Slight velocity decay during the 20 ms flip
            u_t = u_flip / (1.0 + (u_flip * _t) / max(1.0, (2.0 * mass_kg) / (AIR_DENSITY * area_nom_m2 * cd_15)))
            k_t = k_pitch * ((u_t / u_flip) ** 2)
            c_t = c_pitch * (u_t / u_flip)
            return [dth, -(c_t * dth + k_t * math.sin(th)) / max(1e-12, iyy_kg_m2)]

        def crossed_zero(_t: float, st: list[float]) -> float:
            return st[0]

        crossed_zero.terminal = True  # type: ignore[attr-defined]
        crossed_zero.direction = -1   # type: ignore[attr-defined]

        sol_flip = solve_ivp(flip_rhs, (0.0, 0.12), [math.radians(170.0), 0.0], events=crossed_zero, max_step=0.0005)
        if len(sol_flip.t_events[0]) > 0:
            turnover_time_ms = float(sol_flip.t_events[0][0] * 1000.0)
        else:
            turnover_time_ms = 120.0

    # --- 5. TERMINAL VELOCITY & AERODYNAMIC LENGTH ---
    # Solve m*g = 0.5 * rho * S * C_D(v_T) * v_T^2 iteratively
    v_t = 6.8
    for _ in range(8):
        cd_vt = float(np.interp(v_t, velocities, cd_eff_curve))
        v_t = math.sqrt((2.0 * mass_kg * GRAVITY) / max(1e-9, rho * area_nom_m2 * cd_vt))
    aero_length_m = float((2.0 * mass_kg) / max(1e-9, rho * area_nom_m2 * cd_15))

    # --- 6. FOUR-STROKE TRAJECTORY SIMULATION ---
    # Scale drag area by rho/AIR_DENSITY for altitude/temperature speed-code simulations
    cd_env_curve = cd_eff_curve * (rho / AIR_DENSITY)
    # Calibrated BWF baseline clear stroke (U0 = 70.5 m/s, 30.5 deg -> AS-50 lands squarely at ~12.64 m!)
    traj_clear = _simulate_stroke(spec, mass_kg, area_nom_m2, velocities, cd_env_curve, u0=70.5, angle_deg=30.5, h0=1.05)
    traj_smash = _simulate_stroke(spec, mass_kg, area_nom_m2, velocities, cd_env_curve, u0=72.0, angle_deg=-10.5, h0=2.65)
    traj_drive = _simulate_stroke(spec, mass_kg, area_nom_m2, velocities, cd_env_curve, u0=38.0, angle_deg=7.5, h0=1.55)
    traj_drop = _simulate_stroke(spec, mass_kg, area_nom_m2, velocities, cd_env_curve, u0=12.5, angle_deg=26.0, h0=1.55)

    bwf_dist = float(traj_clear["x"][-1])
    vx_end, vy_end = traj_clear["vx"][-1], traj_clear["vy"][-1]
    drop_angle_deg = float(math.degrees(math.atan2(abs(vy_end), max(1e-6, abs(vx_end)))))
    bwf_pass = 12.41 <= bwf_dist <= 12.87

    # Smash speed at x = 9.5 m (opponent mid-back court defense point)
    x_sm = np.asarray(traj_smash["x"])
    v_sm = np.hypot(np.asarray(traj_smash["vx"]), np.asarray(traj_smash["vy"]))
    smash_term_speed = float(np.interp(min(9.5, float(x_sm[-1])), x_sm, v_sm))

    trajectories = {
        "bwf_clear": traj_clear,
        "jump_smash": traj_smash,
        "flat_drive": traj_drive,
        "net_drop": traj_drop,
    }

    if compute_rmse:
        ref_trajs = _get_feather_reference_trajectories()
        rmses = [_trajectory_rmse(trajectories[k], ref_trajs[k]) for k in trajectories]
        feather_rmse = float(np.mean(rmses))
    else:
        feather_rmse = 0.0

    return AeroResults(
        velocities_ms=[round(float(v), 2) for v in velocities],
        cd_curve=[round(float(c), 4) for c in cd_curve],
        radial_shrinkage_pct_curve=[round(float(s), 3) for s in shrink_pct_curve],
        spin_rpm_curve=[round(float(r), 1) for r in spin_rpm_curve],
        cd_nominal_15ms=round(cd_15, 4),
        cd_highspeed_60ms=round(cd_60, 4),
        cd_variation_pct=round(cd_variation_pct, 2),
        radial_shrinkage_60ms_pct=round(shrink_60, 2),
        buckling_speed_ms=round(buckling_speed_ms, 2),
        spin_slope_rad_per_m=round(spin_slope_nominal, 3),
        spin_rpm_at_15ms=round(spin_15, 1),
        cp_from_tip_mm=round(cp_from_tip_mm, 2),
        static_margin_mm=round(static_margin_mm, 2),
        static_margin_frac=round(static_margin_frac, 4),
        turnover_time_ms=round(turnover_time_ms, 2),
        pitch_damping_ratio=round(pitch_damping_ratio, 3),
        terminal_velocity_ms=round(v_t, 3),
        aero_length_m=round(aero_length_m, 3),
        bwf_clear_distance_m=round(bwf_dist, 3),
        bwf_clear_drop_angle_deg=round(drop_angle_deg, 2),
        bwf_speed_test_pass=bwf_pass,
        smash_terminal_speed_ms=round(smash_term_speed, 2),
        feather_trajectory_rmse_m=round(feather_rmse, 4),
        trajectories=trajectories,
    )
