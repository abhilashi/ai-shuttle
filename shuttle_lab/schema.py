"""
Parametric design specification for 3D-printable badminton shuttlecocks.

Supports multiple distinct manufacturing & structural architectures so the AI
research agents can explore radically different design families rather than
being trapped in a single local topology:

1. 'monolithic_conical': Single-piece print-in-place shuttle (e.g. TPU 98A / PEBA)
   printed nose-up or skirt-up with variable infill modifier (dense gyroid nose,
   ultra-light lattice/vane skirt). Zero assembly, zero glue.
2. 'two_piece_conical_snap': Two-piece snap-lock (no glue): tuned gyroid elastomer
   nose printed collar-down + stiff ribbed aerodynamic skirt printed collar-down
   (same or different filament, e.g. TPU 95A nose + PP or TPU 98A skirt).
3. 'flat_origami_living_hinge': Two-piece design where the skirt is printed FLAT
   in the XY plane (100% continuous XY filament strands along every feather rib
   -> zero Z-layer delamination & 0.20mm ultra-thin vanes!) and rolled/locked
   into a snap-groove elastomeric gyroid nose.
4. 'helical_geodesic_truss': Counter-rotating dual-helix geodesic truss skirt
   with triangulated diamond shear webs + canted drag louvers for extreme
   buckling resistance and feather-matched C_D(U).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


VALID_ARCHITECTURES = (
    "monolithic_conical",
    "two_piece_conical_snap",
    "flat_origami_living_hinge",
    "helical_geodesic_truss",
)


@dataclass
class ShuttleSpec:
    # Identity & metadata
    design_id: str = "baseline_v0"
    name: str = "Baseline Parametric Shuttle"
    architecture: str = "two_piece_conical_snap"
    hypothesis: str = ""
    parent_id: str | None = None
    generation: int = 0

    # Materials (IDs from materials.MATERIALS)
    nose_material: str = "tpu_95a"
    skirt_material: str = "pp"

    # Global BWF envelope dimensions (mm)
    base_diameter_mm: float = 26.5      # BWF: 25.0 - 28.0 mm
    nose_length_mm: float = 24.0        # Hemisphere + cylindrical collar
    skirt_length_mm: float = 62.0       # BWF feather length: 62.0 - 70.0 mm
    skirt_tip_diameter_mm: float = 65.0 # BWF tip circle: 58.0 - 68.0 mm
    skirt_flare_exponent: float = 1.05  # 1.0 = linear cone, >1 = trumpet bell, <1 = tulip

    # Nose / Cork Engineering (FDM tuned infill & shock mechanics)
    nose_wall_thickness_mm: float = 1.6  # Outer TPU impact shell thickness (4 perimeters)
    nose_infill_fraction: float = 0.42   # Gyroid infill (0.15 - 0.90) tunes exact nose mass & bounce
    collar_snap_depth_mm: float = 2.8    # Mechanical snap-lock engagement depth (0 if monolithic)
    collar_fillet_radius_mm: float = 1.8 # Stress-relief fillet at skirt-collar root (mm)

    # Skirt Structural Rib Architecture
    num_ribs: int = 16                   # BWF classic = 16 (range 12 - 24)
    rib_width_mm: float = 0.85           # Circumferential width (min 0.42mm for 0.4mm nozzle)
    rib_radial_depth_mm: float = 0.90    # Radial stiffening depth (crucial for I_bend ~ d^3!)
    rib_taper_ratio: float = 0.55        # Tip thickness / root thickness (0.45 - 1.0)
    rib_helix_twist_deg: float = 10.0    # Helical twist from collar to tip (deg)
    has_counter_helix: bool = False      # Triangulated geodesic diagonal bracing
    counter_helix_width_mm: float = 0.45 # Width of geodesic diagonal struts

    # Stabilizing Hoop Rings (anti-buckling & Mavis Wing-Rib analogue)
    num_hoop_rings: int = 3              # Circumferential stiffening rings (1 - 5)
    hoop_ring_height_mm: float = 1.0     # Axial height of hoop rings (mm)
    hoop_ring_depth_mm: float = 0.70     # Radial thickness of hoop rings (mm)
    hoop_positions_frac: list[float] = field(default_factory=lambda: [0.30, 0.65, 0.96])

    # Aerodynamic Drag Vanes & Porosity Architecture
    vane_start_frac: float = 0.42        # Where feather vanes begin along skirt (0.25 - 0.65)
    vane_chord_coverage: float = 0.76    # Fraction of circumferential gap filled by vanes (0.40 - 0.95)
    vane_thickness_mm: float = 0.42      # Single extrusion (0.42mm conical) or 0.24mm (flat-printed!)
    vane_cant_angle_deg: float = 13.5    # Pitch/overlap cant angle driving autorotation (deg)
    vane_bleed_porosity: float = 0.14    # Micro-slot / venturi bleed open fraction inside vane zone
    tip_trip_lip_mm: float = 0.55        # Trailing-edge vortex-stabilizing micro-lip (0 - 1.2mm)

    # Manufacturing / FDM Slicer Parameters
    nozzle_mm: float = 0.40
    layer_height_mm: float = 0.16
    batch_size_on_plate: int = 4         # Shuttles printed per build plate

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ShuttleSpec":
        valid_fields = {f.name for f in cls.__dataclass_fields__.values()}
        filtered = {k: v for k, v in data.items() if k in valid_fields}
        return cls(**filtered)

    @property
    def total_length_mm(self) -> float:
        return self.nose_length_mm + self.skirt_length_mm

    @property
    def skirt_root_diameter_mm(self) -> float:
        # Skirt starts right at the nose collar OD
        return self.base_diameter_mm

    @property
    def is_flat_printed_skirt(self) -> bool:
        return self.architecture == "flat_origami_living_hinge"

    def clamp_physical_bounds(self) -> "ShuttleSpec":
        """Enforce hard physical sanity limits (does NOT clamp BWF rules so verifier can test them)."""
        d = self.to_dict()
        if d["architecture"] not in VALID_ARCHITECTURES:
            d["architecture"] = "two_piece_conical_snap"
        d["base_diameter_mm"] = float(min(max(d["base_diameter_mm"], 22.0), 30.0))
        d["nose_length_mm"] = float(min(max(d["nose_length_mm"], 18.0), 30.0))
        d["skirt_length_mm"] = float(min(max(d["skirt_length_mm"], 55.0), 74.0))
        d["skirt_tip_diameter_mm"] = float(min(max(d["skirt_tip_diameter_mm"], 54.0), 72.0))
        d["skirt_flare_exponent"] = float(min(max(d["skirt_flare_exponent"], 0.75), 1.45))
        d["nose_wall_thickness_mm"] = float(min(max(d["nose_wall_thickness_mm"], 0.80), 3.0))
        d["nose_infill_fraction"] = float(min(max(d["nose_infill_fraction"], 0.08), 0.95))
        d["collar_snap_depth_mm"] = float(min(max(d["collar_snap_depth_mm"], 0.0), 5.5))
        d["collar_fillet_radius_mm"] = float(min(max(d["collar_fillet_radius_mm"], 0.4), 4.0))
        d["num_ribs"] = int(min(max(round(d["num_ribs"]), 10), 24))
        d["rib_width_mm"] = float(min(max(d["rib_width_mm"], 0.42), 2.5))
        d["rib_radial_depth_mm"] = float(min(max(d["rib_radial_depth_mm"], 0.42), 2.4))
        d["rib_taper_ratio"] = float(min(max(d["rib_taper_ratio"], 0.40), 1.0))
        d["rib_helix_twist_deg"] = float(min(max(d["rib_helix_twist_deg"], 0.0), 35.0))
        d["counter_helix_width_mm"] = float(min(max(d["counter_helix_width_mm"], 0.42), 1.4))
        d["num_hoop_rings"] = int(min(max(round(d["num_hoop_rings"]), 1), 5))
        d["hoop_ring_height_mm"] = float(min(max(d["hoop_ring_height_mm"], 0.45), 2.5))
        d["hoop_ring_depth_mm"] = float(min(max(d["hoop_ring_depth_mm"], 0.42), 1.8))
        pos = sorted(float(min(max(p, 0.12), 0.99)) for p in d["hoop_positions_frac"])
        if len(pos) != d["num_hoop_rings"]:
            # Distribute evenly if count changed
            n = d["num_hoop_rings"]
            pos = [round(0.25 + 0.72 * i / max(1, n - 1), 3) for i in range(n)] if n > 1 else [0.95]
        d["hoop_positions_frac"] = pos
        d["vane_start_frac"] = float(min(max(d["vane_start_frac"], 0.22), 0.68))
        d["vane_chord_coverage"] = float(min(max(d["vane_chord_coverage"], 0.35), 0.96))
        # Real 0.40mm nozzle with Arachne cleanly prints 0.34mm single-wall vanes (85% nozzle dia)
        min_vane = 0.20 if d["architecture"] == "flat_origami_living_hinge" else max(0.24, d["nozzle_mm"] * 0.85)
        d["vane_thickness_mm"] = float(min(max(d["vane_thickness_mm"], min_vane), 1.2))
        d["vane_cant_angle_deg"] = float(min(max(d["vane_cant_angle_deg"], 4.0), 28.0))
        d["vane_bleed_porosity"] = float(min(max(d["vane_bleed_porosity"], 0.0), 0.45))
        d["tip_trip_lip_mm"] = float(min(max(d["tip_trip_lip_mm"], 0.0), 1.4))
        d["nozzle_mm"] = float(min(max(d["nozzle_mm"], 0.25), 0.60))
        d["layer_height_mm"] = float(min(max(d["layer_height_mm"], 0.12), 0.22))
        d["batch_size_on_plate"] = int(min(max(round(d["batch_size_on_plate"]), 1), 16))
        return ShuttleSpec.from_dict(d)


def mavis_350_reference_spec() -> ShuttleSpec:
    """Calibrated parametric twin of the Yonex Mavis 350 nylon shuttlecock."""
    return ShuttleSpec(
        design_id="ref_mavis_350",
        name="Yonex Mavis 350 (Reference Twin)",
        architecture="two_piece_conical_snap",
        hypothesis="Calibrated physical twin of injection-molded Mavis 350.",
        nose_material="ref_natural_cork",
        skirt_material="ref_mavis_nylon",
        base_diameter_mm=26.5,
        nose_length_mm=22.5,
        skirt_length_mm=61.5,
        skirt_tip_diameter_mm=65.5,
        skirt_flare_exponent=1.02,
        nose_wall_thickness_mm=1.2,
        nose_infill_fraction=0.95,
        collar_snap_depth_mm=2.5,
        collar_fillet_radius_mm=0.65,
        num_ribs=16,
        rib_width_mm=0.72,
        rib_radial_depth_mm=0.68,
        rib_taper_ratio=0.52,
        rib_helix_twist_deg=2.0,
        has_counter_helix=False,
        num_hoop_rings=2,
        hoop_ring_height_mm=0.85,
        hoop_ring_depth_mm=0.55,
        hoop_positions_frac=[0.42, 0.72],
        vane_start_frac=0.46,
        vane_chord_coverage=0.74,
        vane_thickness_mm=0.35,
        vane_cant_angle_deg=9.0,
        vane_bleed_porosity=0.18,
        tip_trip_lip_mm=0.0,
    )


def aerosensa_50_reference_spec() -> ShuttleSpec:
    """Calibrated parametric twin of the Yonex Aerosensa 50 tournament feather shuttlecock."""
    return ShuttleSpec(
        design_id="ref_aerosensa_50",
        name="Yonex Aerosensa 50 (Feather Gold Standard Twin)",
        architecture="two_piece_conical_snap",
        hypothesis="Calibrated physical twin of natural goose feather Aerosensa 50.",
        nose_material="ref_natural_cork",
        skirt_material="ref_goose_feather",
        base_diameter_mm=26.5,
        nose_length_mm=23.0,
        skirt_length_mm=62.0,
        skirt_tip_diameter_mm=65.0,
        skirt_flare_exponent=1.00,
        nose_wall_thickness_mm=1.2,
        nose_infill_fraction=0.95,
        collar_snap_depth_mm=3.5,
        collar_fillet_radius_mm=0.40,
        num_ribs=16,
        rib_width_mm=0.95,
        rib_radial_depth_mm=1.05,
        rib_taper_ratio=0.55,
        rib_helix_twist_deg=0.0,
        has_counter_helix=False,
        num_hoop_rings=2,
        hoop_ring_height_mm=0.95,
        hoop_ring_depth_mm=0.60,
        hoop_positions_frac=[0.24, 0.44],
        vane_start_frac=0.40,
        vane_chord_coverage=0.88,
        vane_thickness_mm=0.25,
        vane_cant_angle_deg=15.0,
        vane_bleed_porosity=0.11,
        tip_trip_lip_mm=0.35,
    )
