"""
Analytical mass, center-of-mass (x_CG), and moment-of-inertia solver for
parametric ShuttleSpec geometries.

Coordinate convention:
- z = 0 at the front tip of the rounded nose dome
- +z points rearward toward the open trailing rim of the skirt
- Total length L = nose_length_mm + skirt_length_mm
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .materials import MATERIALS
from .schema import ShuttleSpec


@dataclass
class MassProperties:
    nose_mass_g: float
    skirt_mass_g: float
    total_mass_g: float
    nose_volume_solid_mm3: float
    skirt_volume_solid_mm3: float
    cg_from_tip_mm: float
    cg_fraction_of_length: float
    ixx_g_mm2: float  # Axial spin moment of inertia
    iyy_g_mm2: float  # Transverse pitching moment of inertia about CG
    nose_mass_fraction: float


def skirt_radius_mm(spec: ShuttleSpec, s: np.ndarray | float) -> np.ndarray | float:
    """Outer centerline radius of the skirt at normalized axial coordinate s in [0, 1]."""
    r0 = 0.5 * spec.skirt_root_diameter_mm
    r1 = 0.5 * spec.skirt_tip_diameter_mm
    return r0 + (r1 - r0) * np.power(s, spec.skirt_flare_exponent)


def compute_mass_properties(spec: ShuttleSpec, n_slices: int = 240) -> MassProperties:
    """Integrate exact axial mass distribution, CG, and inertia tensor."""
    nose_mat = MATERIALS[spec.nose_material]
    skirt_mat = MATERIALS[spec.skirt_material]

    rho_nose = nose_mat.density_g_cm3 * 1e-3    # g / mm^3
    rho_skirt = skirt_mat.density_g_cm3 * 1e-3  # g / mm^3

    r_base = 0.5 * spec.base_diameter_mm
    l_nose = spec.nose_length_mm
    l_skirt = spec.skirt_length_mm

    # --- 1. NOSE MASS INTEGRATION ---
    # z in [0, l_nose]: hemisphere of radius r_base for z <= r_base, cylinder for z > r_base
    z_nose = np.linspace(0.0, l_nose, n_slices)
    dz_nose = z_nose[1] - z_nose[0]

    r_out = np.where(
        z_nose <= r_base,
        np.sqrt(np.maximum(0.0, r_base**2 - (r_base - z_nose) ** 2)),
        r_base,
    )

    t_wall = spec.nose_wall_thickness_mm
    infill = spec.nose_infill_fraction

    # Account for top & bottom solid layers (3-4 layers ~0.64-0.96mm) + perimeter wall + gyroid interior
    cap_t = max(0.64, min(1.2, t_wall * 0.72))
    top_solid_z = l_nose - cap_t
    bot_solid_z = min(r_base * 0.30, cap_t)

    # Inner radius of core cavity
    r_in = np.maximum(0.0, r_out - t_wall)
    is_solid_cap = (z_nose <= bot_solid_z) | (z_nose >= top_solid_z)

    # Subtract recessed snap-lock annular groove at top of nose if 2-piece
    snap_cut_area = np.zeros_like(z_nose)
    if spec.architecture != "monolithic_conical" and spec.collar_snap_depth_mm > 0.1:
        groove_start = l_nose - max(3.0, spec.collar_snap_depth_mm * 1.4)
        groove_end = l_nose - 0.8
        in_groove = (z_nose >= groove_start) & (z_nose <= groove_end)
        r_groove_in = max(2.0, r_base - spec.collar_snap_depth_mm)
        snap_cut_area = np.where(in_groove, math.pi * (r_base**2 - r_groove_in**2) * 0.45, 0.0)

    area_outer = math.pi * r_out**2
    area_inner = math.pi * r_in**2
    area_shell = area_outer - area_inner

    eff_solid_area_nose = np.where(
        is_solid_cap,
        area_outer,
        area_shell + area_inner * infill,
    )
    eff_solid_area_nose = np.maximum(0.0, eff_solid_area_nose - snap_cut_area)

    # Reference natural cork includes thin PU leather cap (~0.18 g at z ~ 0.4*r_base)
    dm_nose = eff_solid_area_nose * dz_nose * rho_nose
    if spec.nose_material == "ref_natural_cork":
        # Natural cork + thin synthetic leather skin (~0.22 g distributed on outer hemisphere)
        dm_nose = dm_nose + (0.22 / n_slices) * (z_nose <= r_base * 1.15) / max(
            1e-6, np.mean(z_nose <= r_base * 1.15)
        )

    nose_vol_mm3 = float(np.sum(eff_solid_area_nose * dz_nose))
    nose_mass_g = float(np.sum(dm_nose))

    # Inertia of nose slices (disk + shell)
    # Approximate radius of gyration squared for annular + core slice
    r_gyr2_nose = np.where(
        is_solid_cap,
        0.5 * r_out**2,
        np.where(
            eff_solid_area_nose > 1e-6,
            (
                area_shell * 0.5 * (r_out**2 + r_in**2)
                + area_inner * infill * 0.5 * r_in**2
            )
            / np.maximum(1e-6, area_shell + area_inner * infill),
            0.0,
        ),
    )

    # --- 2. SKIRT MASS INTEGRATION ---
    s = np.linspace(0.0, 1.0, n_slices)
    ds = s[1] - s[0]
    dz_skirt = ds * l_skirt
    z_skirt = l_nose + s * l_skirt
    r_s = skirt_radius_mm(spec, s)
    dr_dz = np.gradient(r_s, z_skirt)

    # Slant length factor along cone meridian
    slant_factor = np.sqrt(1.0 + dr_dz**2)

    # Helical path length factor for primary ribs
    helix_rad = math.radians(spec.rib_helix_twist_deg)
    dtheta_dz = helix_rad / l_skirt
    rib_path_factor = np.sqrt(1.0 + dr_dz**2 + (r_s * dtheta_dz) ** 2)

    # (a) Base attachment collar ring + fillet root transition (s in [0, 0.085])
    collar_height_mm = max(3.2, spec.collar_snap_depth_mm * 1.15 + 1.2)
    collar_s_end = min(0.14, collar_height_mm / l_skirt)
    collar_thickness_mm = max(0.85, spec.rib_radial_depth_mm * 1.05)
    collar_ring_area = np.where(
        s <= collar_s_end,
        2.0 * math.pi * r_s * collar_thickness_mm * (1.0 - 0.35 * (s / collar_s_end)),
        0.0,
    )
    # Collar fillet transition mass (exponential blend over fillet radius)
    fillet_len_s = min(0.12, (spec.collar_fillet_radius_mm * 1.8) / l_skirt)
    fillet_area = (
        spec.num_ribs
        * spec.rib_width_mm
        * (0.45 * spec.collar_fillet_radius_mm)
        * np.exp(-np.maximum(0.0, s - collar_s_end * 0.5) / max(1e-3, fillet_len_s))
        * (s <= collar_s_end + 2.5 * fillet_len_s)
    )

    # (b) Primary structural ribs (tapered linearly in width and radial depth)
    taper = 1.0 - (1.0 - spec.rib_taper_ratio) * s
    # Keep root width/depth full, taper smoothly toward tip (but never below nozzle line width)
    min_line = spec.nozzle_mm if spec.skirt_material[:4] != "ref_" else 0.25
    rib_w_s = np.maximum(min_line, spec.rib_width_mm * (0.45 + 0.55 * taper))
    rib_d_s = np.maximum(min_line, spec.rib_radial_depth_mm * taper)
    ribs_area = spec.num_ribs * rib_w_s * rib_d_s * rib_path_factor

    # (c) Counter-helix geodesic bracing truss (if enabled or geodesic architecture)
    counter_area = np.zeros_like(s)
    if spec.has_counter_helix or spec.architecture == "helical_geodesic_truss":
        # Counter-helical struts span from collar up to vane transition / upper ring
        brace_twist_rad = math.radians(max(24.0, spec.rib_helix_twist_deg + 18.0))
        brace_path = np.sqrt(1.0 + dr_dz**2 + (r_s * brace_twist_rad / l_skirt) ** 2)
        brace_w = max(min_line, spec.counter_helix_width_mm)
        brace_d = max(min_line, spec.rib_radial_depth_mm * 0.65)
        # Span active structural region s in [0.04, 0.88]
        in_brace = (s >= 0.04) & (s <= 0.88)
        counter_area = np.where(in_brace, spec.num_ribs * brace_w * brace_d * brace_path * 0.70, 0.0)

    # (d) Circumferential stiffening hoop rings (Gaussian/top-hat axial slices)
    hoop_area = np.zeros_like(s)
    for pos in spec.hoop_positions_frac:
        half_h_s = (0.5 * spec.hoop_ring_height_mm) / l_skirt
        in_ring = np.abs(s - pos) <= max(half_h_s, ds * 0.6)
        # Ensure exact integral = circumference * hoop_height * hoop_depth
        if np.any(in_ring):
            ring_vol = 2.0 * math.pi * float(skirt_radius_mm(spec, pos)) * spec.hoop_ring_height_mm * spec.hoop_ring_depth_mm
            # Subtract overlap with ribs (~15%)
            ring_vol *= 0.85
            n_hits = int(np.sum(in_ring))
            hoop_area = np.where(in_ring, hoop_area + ring_vol / (n_hits * dz_skirt), hoop_area)

    # (e) Aerodynamic drag vanes (s >= vane_start_frac)
    in_vane = s >= spec.vane_start_frac
    # Smoothly ramp vane width in over first 8% of skirt length (like real feather barbs!)
    vane_ramp = np.clip((s - spec.vane_start_frac) / 0.08, 0.0, 1.0)
    circumference = 2.0 * math.pi * r_s
    # Available gap between ribs
    net_circum = np.maximum(0.0, circumference - spec.num_ribs * rib_w_s)
    vane_solid_arc = net_circum * spec.vane_chord_coverage * (1.0 - spec.vane_bleed_porosity) * vane_ramp
    # Cant angle slightly increases vane chord length by 1/cos(cant)
    cant_factor = 1.0 / math.cos(math.radians(spec.vane_cant_angle_deg))
    vane_area = np.where(in_vane, vane_solid_arc * spec.vane_thickness_mm * slant_factor * cant_factor, 0.0)

    # (f) Trailing-edge micro trip lip at s ~ 1.0
    lip_area = np.zeros_like(s)
    if spec.tip_trip_lip_mm > 0.05:
        lip_vol = 2.0 * math.pi * float(r_s[-1]) * spec.tip_trip_lip_mm * max(min_line, spec.vane_thickness_mm) * spec.vane_chord_coverage
        lip_area[-1] = lip_vol / dz_skirt

    # Flat-origami overlap seam tab (tiny snap seam joining rolled flat sheet)
    seam_area = np.zeros_like(s)
    if spec.is_flat_printed_skirt:
        seam_area = 2.2 * spec.vane_thickness_mm * slant_factor

    total_skirt_slice_area = (
        collar_ring_area + fillet_area + ribs_area + counter_area + hoop_area + vane_area + lip_area + seam_area
    )

    dm_skirt = total_skirt_slice_area * dz_skirt * rho_skirt
    skirt_vol_mm3 = float(np.sum(total_skirt_slice_area * dz_skirt))
    skirt_mass_g = float(np.sum(dm_skirt))

    # --- 3. COMBINED CG & INERTIA TENSOR ---
    total_mass_g = nose_mass_g + skirt_mass_g
    cg_mm = float((np.sum(dm_nose * z_nose) + np.sum(dm_skirt * z_skirt)) / max(1e-9, total_mass_g))

    # Axial spin inertia I_xx (g * mm^2)
    ixx_nose = float(np.sum(dm_nose * r_gyr2_nose))
    ixx_skirt = float(np.sum(dm_skirt * r_s**2))
    ixx = ixx_nose + ixx_skirt

    # Transverse pitch inertia I_yy about CG (parallel axis theorem)
    iyy_nose = float(np.sum(dm_nose * (0.5 * r_gyr2_nose + (z_nose - cg_mm) ** 2)))
    iyy_skirt = float(np.sum(dm_skirt * (0.5 * r_s**2 + (z_skirt - cg_mm) ** 2)))
    iyy = iyy_nose + iyy_skirt

    return MassProperties(
        nose_mass_g=nose_mass_g,
        skirt_mass_g=skirt_mass_g,
        total_mass_g=total_mass_g,
        nose_volume_solid_mm3=nose_vol_mm3,
        skirt_volume_solid_mm3=skirt_vol_mm3,
        cg_from_tip_mm=cg_mm,
        cg_fraction_of_length=cg_mm / spec.total_length_mm,
        ixx_g_mm2=ixx,
        iyy_g_mm2=iyy,
        nose_mass_fraction=nose_mass_g / max(1e-9, total_mass_g),
    )
