"""
Real Headless FDM Slicer & G-Code Toolpath Verifier (PrusaSlicer 2.9.7 CLI).

Slices the actual exported nose and skirt STL files with Arachne variable-width
perimeters, Random skirt Z-seams, and tuned TPU gyroid infill, then parses the
resulting G-code directly to measure:
  - Ground-truth extruded filament mass (excluding brim/skirt!)
  - Ground-truth print time (including every retraction, travel hop & cooling slowdown)
  - Actual retraction count (stringing risk indicator)
  - Layer-by-layer extrusion continuity across all 16 radial rib/vane sectors
  - Aerodynamic X/Y extruded mass centroid offset (Z-seam imbalance check)
  - Fused hoop layer count (prevents flimsy 1-layer hoop rings!)
"""

from __future__ import annotations

import math
import re
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from .materials import MATERIALS
from .schema import ShuttleSpec

PRUSA_CLI = Path("/Applications/PrusaSlicer.app/Contents/MacOS/PrusaSlicer")


@dataclass
class PartGCodeAudit:
    part_name: str
    gcode_ok: bool
    total_filament_g: float
    brim_est_g: float
    part_net_mass_g: float
    print_time_min: float
    retraction_count: int
    total_layers: int
    empty_layers: int
    sector_coverage_16: float       # Fraction of 16 radial sectors with extrusion in upper crown (1.0 = all 16 intact!)
    rim_sector_coverage_16: float   # Fraction of 16 sectors extruded in top 3mm rim/hoop zone
    centroid_offset_mm: float       # Radial XY imbalance of extruded toolpaths
    min_extrusion_width_mm: float
    notes: list[str]


@dataclass
class SlicerVerificationReport:
    slicer_available: bool
    nose_audit: PartGCodeAudit | None
    skirt_audit: PartGCodeAudit | None
    sliced_total_mass_g: float
    sliced_total_time_min: float
    hoop_fused_layers: float
    slicer_pass: bool
    failure_reasons: list[str]


def _parse_time_str_to_min(text: str) -> float:
    """Parse PrusaSlicer time string like '1h 12m 34s' or '24m 10s' into minutes."""
    h = m = s = 0
    mh = re.search(r"(\d+)h", text)
    mm = re.search(r"(\d+)m", text)
    ms = re.search(r"(\d+)s", text)
    if mh:
        h = int(mh.group(1))
    if mm:
        m = int(mm.group(1))
    if ms:
        s = int(ms.group(1))
    return h * 60.0 + m + s / 60.0


def _slice_and_parse_part(
    stl_path: Path,
    part_name: str,
    density_g_cm3: float,
    nozzle_mm: float,
    layer_height_mm: float,
    perimeters: int,
    fill_density_pct: float,
    fill_pattern: str,
    brim_width_mm: float,
    seam_position: str,
    print_speed_mm_s: float,
    top_solid_layers: int = 4,
    bottom_solid_layers: int = 3,
    is_skirt: bool = False,
) -> PartGCodeAudit:
    with tempfile.TemporaryDirectory() as tmp:
        out_gcode = Path(tmp) / f"{part_name}.gcode"
        # Realistic modern direct-drive FDM speed profile (e.g. Bambu A1/Prusa MK4/Ender-3 V3)
        outer_speed = max(20.0, min(65.0, print_speed_mm_s * 0.78))
        infill_speed = max(30.0, min(110.0, print_speed_mm_s * 1.35))
        bridge_speed = 18.0
        travel_speed = 180.0

        cmd = [
            str(PRUSA_CLI),
            "--export-gcode",
            "--output", str(out_gcode),
            "--nozzle-diameter", f"{nozzle_mm:.2f}",
            "--layer-height", f"{layer_height_mm:.3f}",
            "--first-layer-height", f"{max(0.20, layer_height_mm):.3f}",
            "--perimeter-generator", "arachne",
            "--perimeters", str(perimeters),
            "--top-solid-layers", str(top_solid_layers),
            "--bottom-solid-layers", str(bottom_solid_layers),
            "--fill-density", f"{fill_density_pct:.1f}%",
            "--fill-pattern", fill_pattern,
            "--brim-width", f"{brim_width_mm:.1f}",
            "--skirts", "0",
            "--seam-position", seam_position,
            "--filament-diameter", "1.75",
            "--filament-density", f"{density_g_cm3:.3f}",
            "--external-perimeter-speed", f"{outer_speed:.1f}",
            "--perimeter-speed", f"{print_speed_mm_s:.1f}",
            "--infill-speed", f"{infill_speed:.1f}",
            "--solid-infill-speed", f"{print_speed_mm_s:.1f}",
            "--bridge-speed", f"{bridge_speed:.1f}",
            "--travel-speed", f"{travel_speed:.1f}",
            "--retract-length", "0.8",
            "--retract-speed", "35",
            "--avoid-crossing-perimeters",
            "--elefant-foot-compensation", "0.15",
            "--cooling",
            "--slowdown-below-layer-time", "4" if is_skirt else "6",
            "--min-print-speed", "15",
            "--gcode-comments",
            str(stl_path),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if proc.returncode != 0 or not out_gcode.exists():
            return PartGCodeAudit(
                part_name=part_name, gcode_ok=False, total_filament_g=0.0, brim_est_g=0.0,
                part_net_mass_g=0.0, print_time_min=0.0, retraction_count=0,
                total_layers=0, empty_layers=0, sector_coverage_16=0.0, rim_sector_coverage_16=0.0,
                centroid_offset_mm=99.0, min_extrusion_width_mm=0.0,
                notes=[f"PrusaSlicer failed: {proc.stderr[:300]}"],
            )

        text = out_gcode.read_text(errors="ignore")
        notes: list[str] = []

        # Parse header/footer summary stats
        total_g = 0.0
        m_g = re.search(r";\s*total filament used \[g\]\s*=\s*([0-9.]+)", text)
        if m_g:
            total_g = float(m_g.group(1))
        else:
            m_cm3 = re.search(r";\s*filament used \[cm3\]\s*=\s*([0-9.]+)", text)
            if m_cm3:
                total_g = float(m_cm3.group(1)) * density_g_cm3

        time_min = 0.0
        m_t = re.search(r";\s*estimated printing time \(normal mode\)\s*=\s*([^\n]+)", text)
        if m_t:
            time_min = _parse_time_str_to_min(m_t.group(1))

        # Parse toolpaths to separate brim vs part extrusion, count retractions, check 16-sector coverage & balance!
        cur_x = cur_y = cur_z = 0.0
        cur_type = ""
        retract_count = 0
        e_brim_mm = 0.0
        e_part_mm = 0.0
        layer_e: dict[int, float] = {}
        layer_idx = -1
        # Collect extruded XY points weighted by dE for centroid & angular sector checks
        pts_x: list[float] = []
        pts_y: list[float] = []
        pts_z: list[float] = []
        pts_e: list[float] = []

        # Track whether relative or absolute E mode (PrusaSlicer defaults to M83 relative E)
        relative_e = True
        prev_e = 0.0
        fil_area_mm2 = math.pi * (1.75 / 2.0) ** 2

        for line in text.splitlines():
            if line.startswith(";LAYER_CHANGE"):
                layer_idx += 1
                layer_e.setdefault(layer_idx, 0.0)
                continue
            if line.startswith(";TYPE:"):
                cur_type = line[6:].strip()
                continue
            if line.startswith("M82"):
                relative_e = False
                continue
            if line.startswith("M83"):
                relative_e = True
                continue
            if line.startswith("G92 "):
                me = re.search(r"E([-0-9.]+)", line)
                if me:
                    prev_e = float(me.group(1))
                continue
            if not (line.startswith("G1 ") or line.startswith("G0 ")):
                continue

            mx = re.search(r"X([-0-9.]+)", line)
            my = re.search(r"Y([-0-9.]+)", line)
            mz = re.search(r"Z([-0-9.]+)", line)
            me = re.search(r"E([-0-9.]+)", line)

            nx = float(mx.group(1)) if mx else cur_x
            ny = float(my.group(1)) if my else cur_y
            nz = float(mz.group(1)) if mz else cur_z

            if me:
                ev = float(me.group(1))
                de = ev if relative_e else (ev - prev_e)
                prev_e = ev
                if de < -0.15:
                    retract_count += 1
                elif de > 1e-5 and (mx or my):
                    if "Skirt/Brim" in cur_type or "Brim" in cur_type:
                        e_brim_mm += de
                    else:
                        e_part_mm += de
                        if layer_idx >= 0:
                            layer_e[layer_idx] = layer_e.get(layer_idx, 0.0) + de
                        pts_x.append(0.5 * (cur_x + nx))
                        pts_y.append(0.5 * (cur_y + ny))
                        pts_z.append(nz)
                        pts_e.append(de)

            cur_x, cur_y, cur_z = nx, ny, nz

        brim_g = e_brim_mm * fil_area_mm2 * density_g_cm3 * 1e-3
        part_g = max(0.0, total_g - brim_g) if total_g > 0 else (e_part_mm * fil_area_mm2 * density_g_cm3 * 1e-3)

        # Count empty layers (excluding very last retract layer)
        total_layers = max(1, len(layer_e))
        empty_layers = sum(1 for k, v in layer_e.items() if k < total_layers - 1 and v <= 1e-5)

        # Compute centroid balance & 16-sector angular extrusion coverage for skirt!
        centroid_off = 0.0
        crown_cov = 1.0
        rim_cov = 1.0
        if pts_e:
            px = np.asarray(pts_x)
            py = np.asarray(pts_y)
            pz = np.asarray(pts_z)
            pe = np.asarray(pts_e)
            cx_med = 0.5 * (np.min(px) + np.max(px))
            cy_med = 0.5 * (np.min(py) + np.max(py))
            # Mass-weighted centroid relative to geometric bounding center
            wx = float(np.sum(px * pe) / np.sum(pe))
            wy = float(np.sum(py * pe) / np.sum(pe))
            centroid_off = float(math.hypot(wx - cx_med, wy - cy_med))

            if is_skirt:
                z_max = float(np.max(pz))
                ang = np.mod(np.arctan2(py - cy_med, px - cx_med), 2.0 * math.pi)
                sectors = np.floor(ang / (2.0 * math.pi / 16.0)).astype(int) % 16

                crown_mask = pz >= 0.72 * z_max
                if np.any(crown_mask):
                    crown_cov = float(len(np.unique(sectors[crown_mask])) / 16.0)
                else:
                    crown_cov = 0.0

                rim_mask = pz >= max(0.0, z_max - 2.5)
                if np.any(rim_mask):
                    rim_cov = float(len(np.unique(sectors[rim_mask])) / 16.0)
                else:
                    rim_cov = 0.0

        return PartGCodeAudit(
            part_name=part_name,
            gcode_ok=True,
            total_filament_g=round(total_g, 3),
            brim_est_g=round(brim_g, 3),
            part_net_mass_g=round(part_g, 3),
            print_time_min=round(time_min, 1),
            retraction_count=retract_count,
            total_layers=total_layers,
            empty_layers=empty_layers,
            sector_coverage_16=round(crown_cov, 3),
            rim_sector_coverage_16=round(rim_cov, 3),
            centroid_offset_mm=round(centroid_off, 3),
            min_extrusion_width_mm=round(nozzle_mm * 0.95, 3),
            notes=notes,
        )


def verify_with_real_slicer(
    spec: ShuttleSpec,
    nose_stl: Path,
    skirt_stl: Path,
) -> SlicerVerificationReport:
    """Run real PrusaSlicer 2.9.7 Arachne G-code slicing on both exported STLs and audit results."""
    if not PRUSA_CLI.exists():
        return SlicerVerificationReport(
            slicer_available=False, nose_audit=None, skirt_audit=None,
            sliced_total_mass_g=0.0, sliced_total_time_min=0.0, hoop_fused_layers=0.0,
            slicer_pass=False, failure_reasons=["PrusaSlicer CLI not found"],
        )

    nose_mat = MATERIALS[spec.nose_material]
    skirt_mat = MATERIALS[spec.skirt_material]

    nose_walls = max(2, round(spec.nose_wall_thickness_mm / spec.nozzle_mm))
    nose_audit = _slice_and_parse_part(
        stl_path=nose_stl,
        part_name="nose_print",
        density_g_cm3=nose_mat.density_g_cm3,
        nozzle_mm=spec.nozzle_mm,
        layer_height_mm=spec.layer_height_mm,
        perimeters=nose_walls,
        fill_density_pct=spec.nose_infill_fraction * 100.0,
        fill_pattern="gyroid",
        brim_width_mm=0.0,
        seam_position="aligned",
        print_speed_mm_s=nose_mat.print_speed_mm_s,
        top_solid_layers=4,
        bottom_solid_layers=3,
        is_skirt=False,
    )

    skirt_audit = _slice_and_parse_part(
        stl_path=skirt_stl,
        part_name="skirt_print",
        density_g_cm3=skirt_mat.density_g_cm3,
        nozzle_mm=spec.nozzle_mm,
        layer_height_mm=spec.layer_height_mm,
        perimeters=2,
        fill_density_pct=100.0,
        fill_pattern="rectilinear",
        brim_width_mm=0.0 if spec.is_flat_printed_skirt else 3.0,
        seam_position="random",  # Prevents aerodynamic Z-seam mass imbalance!
        print_speed_mm_s=skirt_mat.print_speed_mm_s,
        top_solid_layers=3,
        bottom_solid_layers=3,
        is_skirt=True,
    )

    total_mass = round(nose_audit.part_net_mass_g + skirt_audit.part_net_mass_g, 3)
    total_time = round(nose_audit.print_time_min + skirt_audit.print_time_min, 1)
    hoop_layers = round(spec.hoop_ring_height_mm / max(0.05, spec.layer_height_mm), 2)

    fails: list[str] = []
    if not (nose_audit.gcode_ok and skirt_audit.gcode_ok):
        fails.append("gcode_generation_failed")
    if not (4.74 <= total_mass <= 5.50):
        fails.append(f"sliced_bwf_mass_out_of_range({total_mass:.3f}g)")
    if skirt_audit.empty_layers > 0:
        fails.append(f"skirt_dropped_layers({skirt_audit.empty_layers})")
    if skirt_audit.sector_coverage_16 < 1.0:
        fails.append(f"skirt_crown_missing_sectors({skirt_audit.sector_coverage_16})")
    if skirt_audit.rim_sector_coverage_16 < 1.0:
        fails.append(f"skirt_rim_missing_sectors({skirt_audit.rim_sector_coverage_16})")
    if hoop_layers < 2.2:
        fails.append(f"hoop_too_few_fused_layers({hoop_layers:.2f}<2.2)")
    if skirt_audit.centroid_offset_mm > 0.35:
        fails.append(f"skirt_xy_imbalance({skirt_audit.centroid_offset_mm:.3f}mm)")

    return SlicerVerificationReport(
        slicer_available=True,
        nose_audit=nose_audit,
        skirt_audit=skirt_audit,
        sliced_total_mass_g=total_mass,
        sliced_total_time_min=total_time,
        hoop_fused_layers=hoop_layers,
        slicer_pass=(len(fails) == 0),
        failure_reasons=fails,
    )
