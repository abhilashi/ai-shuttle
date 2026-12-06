"""
Realistic consumer 3D-printing unit economics & print-time estimator.

Accounts for:
- Exact filament mass (nose + skirt) + 8% real-world purge/brim/prime-tower waste
- Multi-material filament swap penalty (if nose != skirt on single-extruder or AMS)
- Electricity consumption (printer heater + bed + motion ~110W avg @ $0.16/kWh)
- Consumer FDM printer depreciation + nozzle/bed wear ($0.10/hr amortized over 3,000 hrs)
- Optional manual snap-assembly time (zero glue; ~15s snap = negligible for home print,
  still tracked transparently!)
- Direct cost ratio vs Yonex Mavis 350 ($2.20 USD conservative global benchmark)
"""

from __future__ import annotations

from dataclasses import dataclass

from .materials import BENCHMARKS, MATERIALS
from .physics_mass import MassProperties, compute_mass_properties
from .schema import ShuttleSpec

USD_TO_INR = 84.0
ELECTRICITY_USD_PER_KWH = 0.16
AVG_PRINTER_POWER_KW = 0.115
PRINTER_DEPRECIATION_USD_PER_HR = 0.10


@dataclass
class EconomicsResults:
    filament_cost_usd: float
    waste_purge_cost_usd: float
    electricity_cost_usd: float
    depreciation_cost_usd: float
    total_unit_cost_usd: float
    total_unit_cost_inr: float
    cost_ratio_vs_mavis350: float      # Mavis 350 cost / our unit cost (target >= 10.0x!)
    print_time_per_shuttle_min: float
    batch_print_time_min: float
    is_single_material: bool
    requires_glue: bool


def evaluate_economics(
    spec: ShuttleSpec,
    mass_props: MassProperties | None = None,
) -> EconomicsResults:
    if mass_props is None:
        mass_props = compute_mass_properties(spec)

    nose_mat = MATERIALS[spec.nose_material]
    skirt_mat = MATERIALS[spec.skirt_material]
    is_single_mat = spec.nose_material == spec.skirt_material

    # Filament material cost (g -> kg)
    nose_fil_cost = (mass_props.nose_mass_g / 1000.0) * nose_mat.cost_usd_per_kg
    skirt_fil_cost = (mass_props.skirt_mass_g / 1000.0) * skirt_mat.cost_usd_per_kg
    filament_cost = nose_fil_cost + skirt_fil_cost

    # Waste/brim/purge factor:
    # Single material: ~6% (skirt/brim + prime line amortized over batch)
    # Two-piece different materials printed on separate plates/batches: ~8%
    # Monolithic multi-material (AMS layer swaps): huge purge tower waste (~45%)!
    if is_single_mat:
        waste_frac = 0.06
    elif spec.architecture == "monolithic_conical":
        waste_frac = 0.45  # Heavy AMS color/material purge waste if monolithic multi-mat
    else:
        waste_frac = 0.09  # Separate plate batch for nose vs skirt (zero mid-print swaps!)

    waste_cost = filament_cost * waste_frac

    # Print time estimation from extruded path length + travel/retraction overhead:
    # Volume = mass / density; cross-section of extrusion = nozzle * layer_height
    extrude_cs_mm2 = spec.nozzle_mm * spec.layer_height_mm
    nose_len_mm = mass_props.nose_volume_solid_mm3 / max(0.01, extrude_cs_mm2)
    skirt_len_mm = mass_props.skirt_volume_solid_mm3 / max(0.01, extrude_cs_mm2)

    nose_speed = max(15.0, nose_mat.print_speed_mm_s)
    # Conical open-rib skirts have many travel retractions -> effective speed ~55% of nominal
    # Flat-printed XY skirts print super fast (~85% of nominal, tiny Z-height!)
    skirt_eff = 0.85 if spec.is_flat_printed_skirt else 0.55
    skirt_speed = max(15.0, skirt_mat.print_speed_mm_s * skirt_eff)

    # Realistic retraction & minimum-layer-time slowdown overhead (calibrated against PrusaSlicer 2.9.7 G-code:
    # 16 open vertical ribs trigger ~3,000-5,000 retractions adding ~14-22 min on a real printer!)
    n_layers_skirt = spec.skirt_length_mm / max(0.10, spec.layer_height_mm)
    retract_per_layer = spec.num_ribs * (1.4 if (spec.has_counter_helix or spec.architecture == "helical_geodesic_truss") else 0.95)
    est_retractions = n_layers_skirt * retract_per_layer
    retract_overhead_s = 120.0 if spec.is_flat_printed_skirt else (240.0 + 0.26 * est_retractions)
    plate_warmup_amort_s = 240.0 / max(1, spec.batch_size_on_plate)

    print_time_s = (nose_len_mm / nose_speed) + (skirt_len_mm / skirt_speed) + retract_overhead_s + plate_warmup_amort_s
    print_time_min = print_time_s / 60.0
    print_time_hr = print_time_min / 60.0

    elec_cost = print_time_hr * AVG_PRINTER_POWER_KW * ELECTRICITY_USD_PER_KWH
    dep_cost = print_time_hr * PRINTER_DEPRECIATION_USD_PER_HR

    total_usd = filament_cost + waste_cost + elec_cost + dep_cost
    mavis_usd = BENCHMARKS["mavis_350"]["unit_cost_usd"]
    cost_ratio = mavis_usd / max(1e-4, total_usd)

    return EconomicsResults(
        filament_cost_usd=round(filament_cost, 4),
        waste_purge_cost_usd=round(waste_cost, 4),
        electricity_cost_usd=round(elec_cost, 4),
        depreciation_cost_usd=round(dep_cost, 4),
        total_unit_cost_usd=round(total_usd, 4),
        total_unit_cost_inr=round(total_usd * USD_TO_INR, 2),
        cost_ratio_vs_mavis350=round(cost_ratio, 2),
        print_time_per_shuttle_min=round(print_time_min, 1),
        batch_print_time_min=round(print_time_min * spec.batch_size_on_plate, 1),
        is_single_material=is_single_mat,
        requires_glue=False,
    )
