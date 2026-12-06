"""
Material database and calibrated benchmark baselines for AI Shuttle Designer.

All polymer mechanical properties reflect real consumer FDM-printed filaments
including anisotropic Z-layer knockdown factors, viscoelastic recovery,
cyclic flexural fatigue parameters, and realistic retail filament costs.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MaterialSpec:
    id: str
    name: str
    density_g_cm3: float          # Solid density (g/cm^3)
    youngs_modulus_mpa: float     # Flexural / tensile modulus at 25C (MPa)
    modulus_cold_factor: float    # Stiffness multiplier at 10C
    yield_strength_mpa: float     # Practical elastic/yield stress limit (MPa)
    elongation_at_break: float    # Engineering strain to break (fraction, e.g. 4.5 = 450%)
    yield_strain: float           # Reversible elastic strain limit before permanent set
    z_layer_strength_factor: float  # FDM Z-axis vs XY-axis strength retention (0..1)
    fatigue_exponent_b: float     # Basquin slope magnitude (smaller = flatter S-N, better fatigue)
    fatigue_ref_cycles: float     # Reference cycles at 0.5 * yield_strength
    viscoelastic_damping: float   # Loss factor tan(delta) (affects rebound & recovery speed)
    restitution_cork_equiv: float # Coefficient of restitution on badminton strings (0..1)
    cost_usd_per_kg: float        # Realistic consumer filament price ($/kg)
    min_nozzle_mm: float          # Minimum recommended nozzle size
    print_temp_c: int
    bed_temp_c: int
    print_speed_mm_s: float       # Typical clean quality speed for thin features
    max_overhang_deg: float       # Max clean unsupported overhang from vertical (deg)
    bed_adhesion_difficulty: float  # 0.0 (easy) to 1.0 (hard warping like PP)
    notes: str


MATERIALS: dict[str, MaterialSpec] = {
    "tpu_95a": MaterialSpec(
        id="tpu_95a",
        name="TPU 95A (Standard Flexible Filament)",
        density_g_cm3=1.21,
        youngs_modulus_mpa=45.0,
        modulus_cold_factor=1.30,
        yield_strength_mpa=14.0,
        elongation_at_break=4.80,
        yield_strain=0.22,
        z_layer_strength_factor=0.88,  # TPU has exceptional interlayer fusion
        fatigue_exponent_b=0.075,
        fatigue_ref_cycles=25000.0,
        viscoelastic_damping=0.14,
        restitution_cork_equiv=0.58,
        cost_usd_per_kg=22.0,
        min_nozzle_mm=0.4,
        print_temp_c=225,
        bed_temp_c=45,
        print_speed_mm_s=48.0,
        max_overhang_deg=42.0,
        bed_adhesion_difficulty=0.15,
        notes="Ultra-high tear resistance and layer bonding; moderate stiffness requires rib geometry.",
    ),
    "tpu_98a": MaterialSpec(
        id="tpu_98a",
        name="TPU 98A / 55D (High-Stiffness Elastomer)",
        density_g_cm3=1.22,
        youngs_modulus_mpa=115.0,
        modulus_cold_factor=1.28,
        yield_strength_mpa=22.0,
        elongation_at_break=3.50,
        yield_strain=0.16,
        z_layer_strength_factor=0.86,
        fatigue_exponent_b=0.078,
        fatigue_ref_cycles=22000.0,
        viscoelastic_damping=0.11,
        restitution_cork_equiv=0.62,
        cost_usd_per_kg=25.0,
        min_nozzle_mm=0.4,
        print_temp_c=230,
        bed_temp_c=50,
        print_speed_mm_s=58.0,
        max_overhang_deg=45.0,
        bed_adhesion_difficulty=0.15,
        notes="Crisper rebound and 2.5x higher flexural rigidity than 95A; prints faster on direct-drive.",
    ),
    "peba_90a": MaterialSpec(
        id="peba_90a",
        name="PEBA 90A/95A (High-Rebound Elastomer)",
        density_g_cm3=1.02,
        youngs_modulus_mpa=85.0,
        modulus_cold_factor=1.12,  # PEBA excels in cold weather
        yield_strength_mpa=20.0,
        elongation_at_break=3.80,
        yield_strain=0.20,
        z_layer_strength_factor=0.85,
        fatigue_exponent_b=0.065,
        fatigue_ref_cycles=45000.0,
        viscoelastic_damping=0.06,  # Super-foam snap-back
        restitution_cork_equiv=0.66,
        cost_usd_per_kg=55.0,
        min_nozzle_mm=0.4,
        print_temp_c=235,
        bed_temp_c=55,
        print_speed_mm_s=55.0,
        max_overhang_deg=43.0,
        bed_adhesion_difficulty=0.20,
        notes="Low density (1.02 g/cm3), exceptional cold performance and snap-back; pricier spool.",
    ),
    "lw_tpu": MaterialSpec(
        id="lw_tpu",
        name="LW-TPU (Active Foaming TPU @ 230C)",
        density_g_cm3=0.72,  # Tuned moderate foaming for crisp thin walls
        youngs_modulus_mpa=32.0,
        modulus_cold_factor=1.25,
        yield_strength_mpa=9.5,
        elongation_at_break=3.20,
        yield_strain=0.18,
        z_layer_strength_factor=0.82,
        fatigue_exponent_b=0.082,
        fatigue_ref_cycles=14000.0,
        viscoelastic_damping=0.16,
        restitution_cork_equiv=0.56,
        cost_usd_per_kg=48.0,
        min_nozzle_mm=0.4,
        print_temp_c=230,
        bed_temp_c=45,
        print_speed_mm_s=42.0,
        max_overhang_deg=40.0,
        bed_adhesion_difficulty=0.20,
        notes="Ultra-low density via active foaming; enables thicker stiffer rib sections at 5g weight.",
    ),
    "pp": MaterialSpec(
        id="pp",
        name="Polypropylene (PP Living-Hinge Filament)",
        density_g_cm3=0.90,
        youngs_modulus_mpa=1150.0,
        modulus_cold_factor=1.22,
        yield_strength_mpa=28.0,
        elongation_at_break=2.20,
        yield_strain=0.065,
        z_layer_strength_factor=0.72,
        fatigue_exponent_b=0.055,  # Legendary living-hinge fatigue endurance
        fatigue_ref_cycles=80000.0,
        viscoelastic_damping=0.07,
        restitution_cork_equiv=0.61,
        cost_usd_per_kg=28.0,
        min_nozzle_mm=0.4,
        print_temp_c=235,
        bed_temp_c=85,
        print_speed_mm_s=68.0,
        max_overhang_deg=44.0,
        bed_adhesion_difficulty=0.55,  # Needs PP packing tape on build plate
        notes="Lightest common filament (0.90 g/cm3), feather-like stiffness + living-hinge fatigue life.",
    ),
    "petg": MaterialSpec(
        id="petg",
        name="PETG (Standard Copolyester)",
        density_g_cm3=1.25,
        youngs_modulus_mpa=1850.0,
        modulus_cold_factor=1.10,
        yield_strength_mpa=46.0,
        elongation_at_break=0.35,
        yield_strain=0.032,
        z_layer_strength_factor=0.68,
        fatigue_exponent_b=0.105,
        fatigue_ref_cycles=2200.0,
        viscoelastic_damping=0.05,
        restitution_cork_equiv=0.64,
        cost_usd_per_kg=16.0,
        min_nozzle_mm=0.4,
        print_temp_c=240,
        bed_temp_c=75,
        print_speed_mm_s=85.0,
        max_overhang_deg=48.0,
        bed_adhesion_difficulty=0.10,
        notes="Cheapest and very stiff, but lower impact strain limit risks brittle crack on hard mishits.",
    ),
    "pa12": MaterialSpec(
        id="pa12",
        name="PA12 (Unfilled Nylon 12)",
        density_g_cm3=1.01,
        youngs_modulus_mpa=1350.0,
        modulus_cold_factor=1.18,
        yield_strength_mpa=44.0,
        elongation_at_break=1.10,
        yield_strain=0.055,
        z_layer_strength_factor=0.75,
        fatigue_exponent_b=0.080,
        fatigue_ref_cycles=12000.0,
        viscoelastic_damping=0.06,
        restitution_cork_equiv=0.62,
        cost_usd_per_kg=55.0,
        min_nozzle_mm=0.4,
        print_temp_c=260,
        bed_temp_c=90,
        print_speed_mm_s=68.0,
        max_overhang_deg=45.0,
        bed_adhesion_difficulty=0.45,
        notes="Similar polymer family to Mavis 350 with lower moisture uptake; needs dry box.",
    ),
    # Reference baseline materials (injection molded / natural)
    "ref_mavis_nylon": MaterialSpec(
        id="ref_mavis_nylon",
        name="Injection-Molded PA66 Nylon (Mavis 350 Reference)",
        density_g_cm3=1.14,
        youngs_modulus_mpa=950.0,  # Conditioned PA66
        modulus_cold_factor=1.45,  # Nylon gets notoriously brittle in cold gyms
        yield_strength_mpa=42.0,
        elongation_at_break=0.60,
        yield_strain=0.042,
        z_layer_strength_factor=1.0,  # Injection molded (isotropic)
        fatigue_exponent_b=0.100,
        fatigue_ref_cycles=3200.0,
        viscoelastic_damping=0.08,
        restitution_cork_equiv=0.60,
        cost_usd_per_kg=25.0,
        min_nozzle_mm=0.0,
        print_temp_c=0,
        bed_temp_c=0,
        print_speed_mm_s=0.0,
        max_overhang_deg=90.0,
        bed_adhesion_difficulty=0.0,
        notes="Reference benchmark material for Yonex Mavis 350 nylon skirt.",
    ),
    "ref_natural_cork": MaterialSpec(
        id="ref_natural_cork",
        name="Natural Portuguese Cork + PU Leather Cap",
        density_g_cm3=0.31,
        youngs_modulus_mpa=28.0,
        modulus_cold_factor=1.08,
        yield_strength_mpa=4.5,
        elongation_at_break=0.25,
        yield_strain=0.12,
        z_layer_strength_factor=1.0,
        fatigue_exponent_b=0.06,
        fatigue_ref_cycles=20000.0,
        viscoelastic_damping=0.10,
        restitution_cork_equiv=0.60,
        cost_usd_per_kg=80.0,
        min_nozzle_mm=0.0,
        print_temp_c=0,
        bed_temp_c=0,
        print_speed_mm_s=0.0,
        max_overhang_deg=90.0,
        bed_adhesion_difficulty=0.0,
        notes="Reference natural cork base.",
    ),
    "ref_goose_feather": MaterialSpec(
        id="ref_goose_feather",
        name="Natural Goose Feather Keratin + Thread (AS-50 Reference)",
        density_g_cm3=0.82,
        youngs_modulus_mpa=3200.0,  # Stiff rachis shaft
        modulus_cold_factor=1.05,
        yield_strength_mpa=65.0,
        elongation_at_break=0.04,  # Brittle upon direct mishit
        yield_strain=0.020,
        z_layer_strength_factor=1.0,
        fatigue_exponent_b=0.135,
        fatigue_ref_cycles=120.0,
        viscoelastic_damping=0.04,
        restitution_cork_equiv=0.62,
        cost_usd_per_kg=500.0,
        min_nozzle_mm=0.0,
        print_temp_c=0,
        bed_temp_c=0,
        print_speed_mm_s=0.0,
        max_overhang_deg=90.0,
        bed_adhesion_difficulty=0.0,
        notes="Reference Aerosensa 50 natural feather skirt.",
    ),
}


# Published & empirically anchored benchmark references:
# Sources: BWF Laws of Badminton, Cohen et al. (New J. Phys 2015),
# Alam et al. (RMIT wind tunnel), Hasegawa et al. (spin & buckling),
# Lin et al. (turnover dynamics), retail pricing survey.
BENCHMARKS = {
    "aerosensa_50": {
        "name": "Yonex Aerosensa 50 (Tournament Feather Gold Standard)",
        "mass_g": 5.00,
        "skirt_diameter_mm": 65.0,
        "base_diameter_mm": 26.5,
        "total_length_mm": 85.0,
        "cd_nominal": 0.625,
        "cd_variation_pct": 3.5,          # Very stable C_D across 5-65 m/s
        "buckling_speed_ms": 88.0,        # Stiff feather shafts resist buckling
        "radial_shrinkage_60ms_pct": 2.4, # Minimal high-speed compression
        "turnover_time_ms": 16.5,         # Fast flip (Cohen et al.)
        "pitch_damping_ratio": 0.25,      # High damping
        "spin_slope_rad_per_m": 2.55,     # ~365 RPM at 15 m/s
        "terminal_velocity_ms": 6.68,     # Classic ~6.7 m/s
        "clear_drop_angle_deg": 77.8,     # Steep "aerodynamic wall" drop
        "smashes_to_failure": 85,         # Fragile on club mishits
        "recovery_time_ms": 15.0,         # Yonex spec: 0.015s
        "unit_cost_usd": 3.60,
    },
    "mavis_350": {
        "name": "Yonex Mavis 350 (Nylon Benchmark to Beat)",
        "mass_g": 5.05,
        "skirt_diameter_mm": 65.5,
        "base_diameter_mm": 26.5,
        "total_length_mm": 84.0,
        "cd_nominal": 0.575,              # Slightly lower low/mid speed C_D
        "cd_variation_pct": 14.5,         # Significant Re/deformation drift
        "buckling_speed_ms": 54.0,        # Wind-tunnel buckling onset ~50-58 m/s
        "radial_shrinkage_60ms_pct": 13.5,# Flexible nylon compresses under smash
        "turnover_time_ms": 21.5,         # Slower flip than feather
        "pitch_damping_ratio": 0.16,      # Noticeable oscillation/wobble
        "spin_slope_rad_per_m": 1.65,     # Lower low-speed spin stabilization
        "terminal_velocity_ms": 6.95,     # Slightly faster/flatter drop
        "clear_drop_angle_deg": 72.5,     # Flatter trajectory than feather
        "smashes_to_failure": 320,        # ~3-5 club games before cracking/flaring
        "recovery_time_ms": 20.0,         # Yonex published spec: 0.020s
        "unit_cost_usd": 2.20,            # Conservative global retail ($2.20-$3.30 US / Rs 170-240 IN)
    },
}
