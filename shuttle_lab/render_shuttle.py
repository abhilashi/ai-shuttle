"""
High-resolution 3D CAD Visual Renderer & Multi-Physics Engineering Dashboard Generator.

Renders crisp orthographic/isometric shaded 3D projections of the actual generated
STL/trimesh geometries (both assembled shuttlecock and print-bed layout!) PLUS
aerodynamic/FSI/trajectory/durability/cost comparison charts against Yonex Mavis 350
and Yonex Aerosensa 50 so both AI critic agents and humans can inspect every design!
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import trimesh

from .materials import BENCHMARKS
from .physics_aero import AeroResults
from .physics_durability import DurabilityResults
from .economics import EconomicsResults
from .schema import ShuttleSpec


def _plot_trimesh_3d(
    ax: Any,
    mesh: trimesh.Trimesh,
    color: tuple[float, float, float] = (0.18, 0.62, 0.85),
    elev: float = 22.0,
    azim: float = 35.0,
    max_faces: int = 25000,
    title: str = "",
) -> None:
    """Fast flat-shaded 3D mesh render in matplotlib with clean lighting."""
    verts = mesh.vertices
    faces = mesh.faces
    normals = mesh.face_normals

    if len(faces) > max_faces:
        step = max(1, len(faces) // max_faces)
        faces = faces[::step]
        normals = normals[::step]

    # Directional lighting (key + fill light)
    light1 = np.array([0.55, 0.45, 0.70])
    light1 /= np.linalg.norm(light1)
    light2 = np.array([-0.6, -0.2, 0.4])
    light2 /= np.linalg.norm(light2)

    nd1 = np.clip(normals @ light1, 0.0, 1.0)
    nd2 = np.clip(normals @ light2, 0.0, 1.0)
    intensity = 0.28 + 0.56 * nd1 + 0.16 * nd2

    base = np.array(color, dtype=np.float64)
    face_colors = np.clip(intensity[:, None] * base[None, :], 0.0, 1.0)
    rgba = np.column_stack([face_colors, np.ones(len(face_colors))])

    polys = verts[faces]
    coll = Poly3DCollection(polys, facecolors=rgba, edgecolors="none", linewidths=0.0)
    ax.add_collection3d(coll)

    # Equal aspect ratio bounding box
    mins, maxs = mesh.bounds
    center = 0.5 * (mins + maxs)
    half_span = 0.52 * float(np.max(maxs - mins))
    ax.set_xlim(center[0] - half_span, center[0] + half_span)
    ax.set_ylim(center[1] - half_span, center[1] + half_span)
    ax.set_zlim(center[2] - half_span, center[2] + half_span)
    ax.view_init(elev=elev, azim=azim)
    ax.set_xlabel("X (mm)", fontsize=7)
    ax.set_ylabel("Y (mm)", fontsize=7)
    ax.set_zlabel("Z (mm)", fontsize=7)
    ax.tick_params(labelsize=6)
    ax.set_title(title, fontsize=9, fontweight="bold")


def render_cad_views(
    spec: ShuttleSpec,
    meshes: dict[str, trimesh.Trimesh],
    out_path: Path,
) -> Path:
    """Render a 4-panel visual inspection sheet of the 3D CAD geometry and print layout."""
    fig = plt.figure(figsize=(13, 10), dpi=160)
    fig.patch.set_facecolor("#F8FAFC")

    # 1. Isometric Assembled View (nose + skirt color-coded)
    ax1 = fig.add_subplot(221, projection="3d")
    nose_m = meshes["nose"]
    skirt_m = meshes["skirt_assembled"]
    # Render both on same axes
    for m, col in [(nose_m, (0.90, 0.42, 0.18)), (skirt_m, (0.14, 0.56, 0.84))]:
        _plot_trimesh_3d(ax1, m, color=col, elev=22, azim=38, max_faces=25000)
    asm = meshes["assembled"]
    mins, maxs = asm.bounds
    c = 0.5 * (mins + maxs)
    hs = 0.54 * float(np.max(maxs - mins))
    ax1.set_xlim(c[0] - hs, c[0] + hs)
    ax1.set_ylim(c[1] - hs, c[1] + hs)
    ax1.set_zlim(c[2] - hs, c[2] + hs)
    ax1.set_title(f"Isometric Assembly: {spec.design_id}\n({spec.architecture})", fontsize=10, fontweight="bold")

    # 2. Side Elevation (shows flare curve, collar fillet, vane cant & hoop spacing)
    ax2 = fig.add_subplot(222, projection="3d")
    for m, col in [(nose_m, (0.90, 0.42, 0.18)), (skirt_m, (0.14, 0.56, 0.84))]:
        _plot_trimesh_3d(ax2, m, color=col, elev=2, azim=0, max_faces=25000)
    ax2.set_xlim(c[0] - hs, c[0] + hs)
    ax2.set_ylim(c[1] - hs, c[1] + hs)
    ax2.set_zlim(c[2] - hs, c[2] + hs)
    ax2.set_title(f"Side Profile (L={spec.total_length_mm:.1f}mm, D_tip={spec.skirt_tip_diameter_mm:.1f}mm)", fontsize=10, fontweight="bold")

    # 3. Rear Axial View (looking into the open skirt crown -> spin vanes, porosity, hoop symmetry)
    ax3 = fig.add_subplot(223, projection="3d")
    _plot_trimesh_3d(ax3, skirt_m, color=(0.14, 0.56, 0.84), elev=86, azim=0, max_faces=25000,
                     title=f"Rear Crown View ({spec.num_ribs} ribs, cant={spec.vane_cant_angle_deg:.1f} deg)")

    # 4. Build-Plate Print Layout View
    ax4 = fig.add_subplot(224, projection="3d")
    print_keys = [k for k in meshes if k.endswith("_print")]
    if len(print_keys) == 1:
        _plot_trimesh_3d(ax4, meshes[print_keys[0]], color=(0.20, 0.68, 0.45), elev=26, azim=42,
                         max_faces=25000, title="FDM Build-Plate Orientation (Monolithic)")
    else:
        x_off = 0.0
        all_mins, all_maxs = [], []
        palette = [(0.90, 0.42, 0.18), (0.20, 0.68, 0.45)]
        for idx, pk in enumerate(print_keys):
            pm = meshes[pk].copy()
            bb = pm.bounds
            pm.apply_translation([x_off - bb[0][0], -0.5 * (bb[0][1] + bb[1][1]), -bb[0][2]])
            x_off += float(pm.extents[0]) + 10.0
            _plot_trimesh_3d(ax4, pm, color=palette[idx % len(palette)], elev=28, azim=42, max_faces=25000)
            all_mins.append(pm.bounds[0])
            all_maxs.append(pm.bounds[1])
        gmin = np.min(all_mins, axis=0)
        gmax = np.max(all_maxs, axis=0)
        gc = 0.5 * (gmin + gmax)
        ghs = 0.54 * float(np.max(gmax - gmin))
        ax4.set_xlim(gc[0] - ghs, gc[0] + ghs)
        ax4.set_ylim(gc[1] - ghs, gc[1] + ghs)
        ax4.set_zlim(0.0, max(20.0, 2.0 * ghs))
        ax4.set_title("FDM Build-Plate Layout (Zero Supports)", fontsize=10, fontweight="bold")

    short_title = spec.design_id
    fig.suptitle(
        f"AI Shuttle Designer CAD Inspection — {short_title} ({spec.architecture}) | Nose: {spec.nose_material} | Skirt: {spec.skirt_material}",
        fontsize=11, fontweight="bold", y=0.98,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(str(out_path), dpi=160)
    plt.close(fig)
    return out_path


def render_physics_dashboard(
    spec: ShuttleSpec,
    cand_aero: AeroResults,
    cand_dur: DurabilityResults,
    cand_econ: EconomicsResults,
    mavis_aero: AeroResults,
    mavis_dur: DurabilityResults,
    as50_aero: AeroResults,
    as50_dur: DurabilityResults,
    out_path: Path,
) -> Path:
    """Render a 4-panel physics & benchmark dashboard comparing Candidate vs Mavis 350 vs AS-50."""
    fig, axes = plt.subplots(2, 2, figsize=(13, 9.5), dpi=150)
    fig.patch.set_facecolor("#F8FAFC")

    # 1. C_D(U) Stability Curve across velocity envelope
    ax = axes[0, 0]
    ax.plot(as50_aero.velocities_ms, as50_aero.cd_curve, "--", color="#16A34A", lw=2.0, label="Yonex AS-50 (Feather Gold)")
    ax.plot(mavis_aero.velocities_ms, mavis_aero.cd_curve, ":", color="#DC2626", lw=2.2, label="Yonex Mavis 350 (Nylon)")
    ax.plot(cand_aero.velocities_ms, cand_aero.cd_curve, "-", color="#2563EB", lw=2.6, label=f"AI Candidate ({spec.design_id})")
    ax.axvline(mavis_aero.buckling_speed_ms, color="#DC2626", alpha=0.35, ls="-.", lw=1.2)
    ax.text(mavis_aero.buckling_speed_ms - 1.5, min(cand_aero.cd_curve) + 0.01, "Mavis Buckle",
            color="#DC2626", fontsize=7, rotation=90, ha="right")
    ax.set_xlabel("Airspeed U (m/s)")
    ax.set_ylabel("Effective Drag Coeff C_D(U)")
    ax.set_title("Aerodynamic Drag Stability vs Airspeed", fontweight="bold")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)

    # 2. Aero-Elastic Skirt Radial Shrinkage % vs Airspeed
    ax = axes[0, 1]
    ax.plot(as50_aero.velocities_ms, as50_aero.radial_shrinkage_pct_curve, "--", color="#16A34A", lw=2.0, label="AS-50 Feather")
    ax.plot(mavis_aero.velocities_ms, mavis_aero.radial_shrinkage_pct_curve, ":", color="#DC2626", lw=2.2, label="Mavis 350 Nylon")
    ax.plot(cand_aero.velocities_ms, cand_aero.radial_shrinkage_pct_curve, "-", color="#2563EB", lw=2.6, label="AI Candidate")
    ax.axhline(5.0, color="#0F172A", alpha=0.4, ls="--", lw=1.0, label="Target Gate (< 5% @ 60 m/s)")
    ax.set_xlabel("Airspeed U (m/s)")
    ax.set_ylabel("Radial Skirt Contraction (%)")
    ax.set_title("Fluid-Structure Interaction: Skirt Compression & Buckling", fontweight="bold")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)

    # 3. BWF Speed-Test Clear & Jump Smash Trajectories
    ax = axes[1, 0]
    for name, style, col, aero in [
        ("AS-50 Feather", "--", "#16A34A", as50_aero),
        ("Mavis 350", ":", "#DC2626", mavis_aero),
        ("AI Candidate", "-", "#2563EB", cand_aero),
    ]:
        tc = aero.trajectories["bwf_clear"]
        ts = aero.trajectories["jump_smash"]
        ax.plot(tc["x"], tc["y"], style, color=col, lw=2.2, label=f"{name} Clear ({tc['x'][-1]:.2f}m)")
        ax.plot(ts["x"], ts["y"], style, color=col, lw=1.4, alpha=0.75)
    # Draw court net (x=6.7m, h=1.55m) and BWF legal speed-test landing zone (12.41 - 12.87m)
    ax.plot([6.7, 6.7], [0.0, 1.55], color="#334155", lw=2.5)
    ax.axvspan(12.41, 12.87, color="#22C55E", alpha=0.18, label="BWF Legal Zone (12.41-12.87m)")
    ax.axvline(13.40, color="#0F172A", lw=1.5, ls="-", label="Back Boundary (13.40m)")
    ax.set_xlabel("Court Distance X (m)")
    ax.set_ylabel("Height Y (m)")
    ax.set_ylim(0, 7.2)
    ax.set_xlim(0, 14.2)
    ax.set_title("BWF Clear & Jump Smash Trajectories", fontweight="bold")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=7.5, loc="upper right")

    # 4. Normalized Head-to-Head Scorecard Bar Chart vs Mavis 350 (= 1.0x baseline)
    ax = axes[1, 1]
    metrics = [
        ("Buckling\nSpeed", cand_aero.buckling_speed_ms / max(1.0, mavis_aero.buckling_speed_ms)),
        ("CD Stability\n(inv drift)", mavis_aero.cd_variation_pct / max(0.5, cand_aero.cd_variation_pct)),
        ("Flip Speed\n(inv time)", mavis_aero.turnover_time_ms / max(1.0, cand_aero.turnover_time_ms)),
        ("Pitch\nDamping", cand_aero.pitch_damping_ratio / max(0.01, mavis_aero.pitch_damping_ratio)),
        ("Smash\nFatigue Life", min(8.0, cand_dur.smashes_to_failure_min / max(1.0, mavis_dur.smashes_to_failure_min))),
        ("Cost Savings\n(Mavis/Ours)", min(18.0, cand_econ.cost_ratio_vs_mavis350)),
    ]
    labels = [m[0] for m in metrics]
    vals = [m[1] for m in metrics]
    bars = ax.barh(labels, vals, color=["#2563EB" if v >= 1.0 else "#DC2626" for v in vals], alpha=0.88)
    ax.axvline(1.0, color="#DC2626", ls="--", lw=1.5, label="Yonex Mavis 350 Baseline (1.0x)")
    for bar, v in zip(bars, vals):
        ax.text(v + 0.15, bar.get_y() + bar.get_height() / 2.0, f"{v:.2f}x", va="center", fontsize=8.5, fontweight="bold")
    ax.set_xlim(0, max(vals) * 1.18 + 1.0)
    ax.set_xlabel("Improvement Multiplier over Yonex Mavis 350 (Higher = Better)")
    ax.set_title("Head-to-Head Performance vs Yonex Mavis 350", fontweight="bold")
    ax.grid(True, axis="x", alpha=0.3)
    ax.legend(fontsize=8, loc="lower right")

    fig.suptitle(
        f"Physics Verification: {spec.design_id} | Cost: ${cand_econ.total_unit_cost_usd:.3f} ({cand_econ.cost_ratio_vs_mavis350:.1f}x cheaper) | Cold-Gym Fatigue: {cand_dur.smashes_to_failure_min} smashes",
        fontsize=11, fontweight="bold", y=0.98,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(str(out_path), dpi=150)
    plt.close(fig)
    return out_path
