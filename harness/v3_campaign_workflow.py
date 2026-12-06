"""
V3 Full-Stack Digital Twin Multi-Agent Research Campaign (`run_workflow`).

Closes ALL 6 digital blindspots uncovered in the V2 audit:
  1. Real 3D OpenFOAM k-omega SST CFD (~400k cells on 6 ARM64 cores) — kills the sparse-vane exploit!
  2. Real PrusaSlicer 2.9.7 Arachne G-code verification — verifies exact extruded mass, >=2.2 fused
     hoop layers, 16/16 sector & rim continuity, Random Z-seam balance, and realistic print time!
  3. Real 3D Solid FEA (scikit-fem, ~50k tets) — verifies 3D smash von Mises stress, 16-finger
     compliant cantilever hand snap-assembly (<= 85 N, zero cracking!), 60 m/s 3D deflection,
     mid-span rib stability, and TPU nose dome oil-canning resistance!
  4. Explores 4 genuinely distinct V3 dense-crown candidate tracks (0.40mm PP Flagship, 0.40mm
     Easy-PEI PETG, Single-Spool 2-Piece TPU 98A, and 0.25mm Precision Ultra-Feather PP)!
  5. Generates Green (Slow/Hot), Blue (Medium/20C), and Red (Fast/Cold or 920m Altitude) speed codes!
"""

import json
import subprocess
from pathlib import Path

WORKSPACE = Path(WORKSPACES[0]) if WORKSPACES else Path.cwd()
PYTHON = str(WORKSPACE / ".venv" / "bin" / "python")
EXP_DIR = WORKSPACE / "experiments"

TRACK_SCHEMA = {
    "type": "object",
    "properties": {
        "best_design_id": {"type": "string"},
        "passed_21_gates": {"type": "boolean"},
        "slicer_pass": {"type": "boolean"},
        "fea_pass": {"type": "boolean"},
        "cfd_cd": {"type": "number"},
        "cfd_mz_nm": {"type": "number"},
        "sliced_mass_g": {"type": "number"},
        "unit_cost_usd": {"type": "number"},
        "summary": {"type": "string"},
    },
    "required": [
        "best_design_id", "passed_21_gates", "slicer_pass", "fea_pass",
        "cfd_cd", "cfd_mz_nm", "sliced_mass_g", "unit_cost_usd", "summary",
    ],
}

V3_CRITIC_SCHEMA = {
    "type": "object",
    "properties": {
        "approved": {"type": "boolean"},
        "primary_04mm_winner_id": {"type": "string"},
        "secondary_winner_id": {"type": "string"},
        "recommended_editions": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string"},
        "blocking_issues": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "approved", "primary_04mm_winner_id", "secondary_winner_id",
        "recommended_editions", "summary", "blocking_issues",
    ],
}

V3_PRIMER = f"""
You are a senior sports-aerospace & additive-manufacturing engineer in `{WORKSPACE}` running the V3 Full-Stack Digital Twin campaign.
DO NOT modify `shuttle_lab/` or `harness/`!

TOOLS AVAILABLE:
1. Fast 21-gate CAD + OpenFOAM-calibrated physics eval:
   `{PYTHON} -m harness.cli eval --spec-json '<JSON>' --agent-role '<role>' --round <N> --export`
2. Local continuous sizing refiner:
   `{PYTHON} -m harness.cli refine --design-id '<id>' --new-id '<new_id>' --budget 100 --agent-role '<role>' --round <N>`
3. Full V3 Verification (21 gates + Unmasked +/-5% Audit + REAL PrusaSlicer 2.9.7 Arachne G-Code + REAL 50k-tet 3D FEA):
   `{PYTHON} -m harness.cli verify-v3 --design-id '<id>'`
4. Full V3 Verification WITH REAL 6-CORE ARM64 OPENFOAM 3D RANS CFD (~60s):
   `{PYTHON} -m harness.cli verify-v3 --design-id '<id>' --cfd`
   *(ONLY pass `--cfd` on your top 1-2 finalists after `verify-v3` without `--cfd` already passes 21 gates + Slicer + FEA!)*

CRITICAL V3 ENGINEERING RULES (NO SPARSE-VANE SHORTCUTS!):
- **Dense Feather Crown REQUIRED for Real OpenFOAM 3D CFD (`C_D >= 0.50` and `|M_z| >= 0.0020 N*m`):**
  - OpenFOAM proved sparse 40%-covered crowns starting at 0.68 collapse to `C_D = 0.25-0.33`!
  - You MUST use `vane_start_frac` in `0.38 - 0.50` AND `vane_chord_coverage` in `0.76 - 0.94` AND `vane_bleed_porosity <= 0.08` AND `vane_cant_angle_deg` in `12 - 19 deg`!
  - With Arachne on a `0.40 mm` nozzle, single-wall vanes print cleanly down to **`vane_thickness_mm = 0.34 - 0.38 mm`** (85% of nozzle diameter — verified directly by PrusaSlicer 2.9.7!).
- **Fused Multi-Layer Hoops REQUIRED for Real PrusaSlicer G-Code:**
  - `layer_height_mm` MUST be `<= 0.22 mm` (ideal `0.18 - 0.20 mm`) AND `hoop_ring_height_mm / layer_height_mm >= 2.3` (e.g., `hoop_ring_height_mm >= 0.50 mm` at `0.20 mm` layers -> 2.5+ fused layers!).
  - Include a **mid-span hoop** (e.g., 3 hoops at `[0.16, 0.54, 0.95]`) so slender ribs never have a 50mm unbraced span!
- **Real PrusaSlicer Extruded Mass Gate (`4.74 - 5.50 g`):**
  - Real PrusaSlicer TPU gyroid noses print ~0.35-0.55 g heavier than simple shell estimates, while Arachne thin-wall skirts print ~0.2-0.3 g lighter!
  - ALWAYS check `slicer_report.sliced_total_mass_g` in `verify-v3` and tune `nose_infill_fraction` (typically `8-16%`), `nose_length_mm` (`18.5-21.5 mm`), and `skirt_tip_diameter_mm` (`60-66 mm`) until BOTH CAD mass AND **real PrusaSlicer sliced mass** land cleanly inside `4.85 - 5.35 g`!
- **Real 3D FEA Gate (`fea_pass == true`):**
  - Our V3 CAD now builds 16 low-camber cantilever snap fingers (`collar_snap_depth_mm ~ 1.35-1.65 mm`). Verify `smash_3d_sf >= 1.8`, `snap_assembly_safe == true`, `aero_60ms_radial_shrink_pct <= 5.0%`, and `nose_oilcan_safe == true`!
- **10x Cheaper Cost Gate (`<= $0.22 USD` all-in, even with realistic retraction-calibrated print times <= 60 min!).**
"""


def run_cli(cmd_args):
    proc = subprocess.run(
        [PYTHON, "-m", "harness.cli", "--experiments-dir", str(EXP_DIR)] + cmd_args,
        cwd=str(WORKSPACE),
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"CLI failed ({cmd_args}): {proc.stderr}\n{proc.stdout}")
    return proc.stdout.strip()


# ==============================================================================
# PHASE 1: 4 COMPETING V3 DENSE-CROWN TRACKS (PARALLEL)
# ==============================================================================
phase("V3 Phase 1: Parallel Exploration of 4 Dense-Crown Tracks (Slicer + 3D FEA Verified)")

tracks = [
    (
        "V3 Track A: 0.40mm Dense-Crown PP Flagship",
        "v3_pp04_",
        "Build a 100% 3D-printed `0.40 mm` nozzle flagship shuttle: `tpu_98a` gyroid nose + `pp` (rho=0.90 g/cm3) dense feather-crown `two_piece_conical_snap` or `helical_geodesic_truss` skirt (`vane_start_frac` 0.40-0.48, `vane_chord_coverage` 0.80-0.92, `vane_thickness_mm` 0.34-0.38, `vane_bleed_porosity` 0.02-0.07, 3 hoops including mid-span hoop `hoop_ring_height_mm >= 0.52`, `layer_height_mm` 0.18-0.20). Keep total cost <= $0.22 (10x cheaper than Mavis 350!) and pass 21/21 gates + unmasked +/-5% audit + REAL PrusaSlicer G-code + REAL 3D FEA! NOTE: Do NOT run `--cfd` in parallel during Phase 1 (Phase 2 runs OpenFOAM CFD sequentially on all winners so Docker doesn't contend for CPU!). Set cfd_cd=0.0, cfd_mz_nm=0.0 in Phase 1 finish.",
    ),
    (
        "V3 Track B: 0.40mm Dense-Crown Easy-PEI PETG",
        "v3_petg04_",
        "Build a 100% 3D-printed `0.40 mm` nozzle Easy-PEI shuttle: `tpu_98a` (or `lw_tpu`) low-infill gyroid nose + `petg` ($16/kg, zero PP tape!) dense feather-crown `two_piece_conical_snap` skirt (`vane_start_frac` 0.44-0.50, `vane_chord_coverage` 0.78-0.90, `vane_thickness_mm` 0.34-0.37, compact `skirt_tip_diameter_mm` 60-64 mm so dense PETG skirt stays ~2.3-2.6 g + light 2.5-2.8 g nose = 5.0-5.3 g total!, 3 hoops `hoop_ring_height_mm >= 0.50`, `layer_height_mm` 0.18-0.20). Must pass 21/21 gates + unmasked +/-5% audit + REAL PrusaSlicer G-code + REAL 3D FEA! Do NOT run `--cfd` in Phase 1 (set cfd_cd=0.0, cfd_mz_nm=0.0).",
    ),
    (
        "V3 Track C: Single-Spool 2-Piece TPU 98A",
        "v3_tpu98_",
        "Explore Blindspot #5: a **SINGLE-SPOOL** 2-piece shuttle where BOTH nose AND dense-crown skirt are printed from ONE spool of `tpu_98a` ($25/kg, zero second spool, virtually indestructible on racket mishits!). Use `two_piece_conical_snap` or `helical_geodesic_truss` (`nozzle_mm=0.40`, `vane_start_frac` 0.44-0.52, `vane_chord_coverage` 0.76-0.88, `vane_thickness_mm` 0.34-0.38, deep ribs + 3 hoops + geodesic bracing to overcome TPU 98A's 115 MPa modulus and hit buckling >= 75 m/s!). Test with `verify-v3` (without `--cfd`) and push as close to (or past!) 21/21 gates + Slicer + FEA as physics permits! Set cfd_cd=0.0, cfd_mz_nm=0.0.",
    ),
    (
        "V3 Track D: 0.25mm Precision Ultra-Feather PP",
        "v3_pp025_",
        "Explore the ultimate feather-equivalent aerodynamic ceiling using a standard $10 `0.25 mm` nozzle (`nozzle_mm=0.25`, `vane_thickness_mm` 0.24-0.28 mm, `layer_height_mm` 0.15-0.18 mm, `pp` dense 86-92% feather crown starting at `0.38-0.44`, 16 ribs, 3 hoops, paired with heavy `3.0-3.3 g` cork-feel `tpu_98a` nose!). Notice ultra-thin 0.25mm PP vanes drop skirt weight to ~1.7-2.0 g so CG sits way forward like an Aerosensa 50! Verify with `verify-v3` (without `--cfd`, checking realistic print time & <= $0.22 cost!). Set cfd_cd=0.0, cfd_mz_nm=0.0.",
    ),
]

p1_res = await parallel(
    tracks,
    lambda t: agent(
        f"""{V3_PRIMER}

YOUR TRACK: {t[0]}
DESIGN ID PREFIX: `{t[1]}`
MISSION:
{t[2]}

Execution steps:
1. Evaluate 3-6 targeted dense-crown designs via `{PYTHON} -m harness.cli eval --spec-json '...' --agent-role '{t[0]}' --round 8 --export`.
2. When you have a strong passing (or near-passing) candidate, run `{PYTHON} -m harness.cli verify-v3 --design-id <id>` (NO `--cfd` yet!) to inspect REAL PrusaSlicer extruded mass, hoop fused layers, 16-sector continuity, AND REAL 3D FEA smash SF / snap force / dome indentation!
3. Iterate 2-4 more times to fix ANY Slicer or 3D FEA failures (e.g., trim nose infill to center real PrusaSlicer sliced mass at 5.0-5.2 g, raise `hoop_ring_height_mm` so `hoop_fused_layers >= 2.4`, tune rib/collar dimensions for FEA).
4. Call `finish` with your best verified design_id and real Slicer/FEA metrics.
""",
        schema=TRACK_SCHEMA,
        role=t[0],
    ),
)

for r in p1_res:
    log(f"V3 Phase 1 [{r['best_design_id']}]: gates={r['passed_21_gates']}, slicer={r['slicer_pass']}, fea={r['fea_pass']}, mass_sl={r['sliced_mass_g']}g, ${r['unit_cost_usd']} | {r['summary']}")

# ==============================================================================
# PHASE 2: REAL 6-CORE ARM64 OPENFOAM 3D CFD WIND-TUNNEL TOURNAMENT (SEQUENTIAL)
# ==============================================================================
phase("V3 Phase 2: Real 6-Core ARM64 OpenFOAM 3D RANS CFD Wind-Tunnel Certification")

cfd_summaries = []
for r in p1_res:
    cid = r["best_design_id"]
    log(f"Running 6-core ARM64 OpenFOAM k-omega SST CFD + Slicer + 3D FEA on {cid}...")
    try:
        out_str = run_cli(["verify-v3", "--design-id", cid, "--cfd"])
        v3_data = json.loads(out_str)
        cfd = v3_data.get("cfd_openfoam_report") or {}
        sl = v3_data.get("slicer_report") or {}
        fea = v3_data.get("fea_3d_report") or {}
        summary_line = (
            f"{cid}: v3_all_pass={v3_data['v3_all_pass']} | gates={v3_data['gates_passed']} (score={v3_data['composite_score']}) | "
            f"robust={v3_data['robustness_passed']} | slicer={sl.get('slicer_pass')} (mass={sl.get('sliced_total_mass_g')}g, time={sl.get('sliced_total_time_min')}m, hoopL={sl.get('hoop_fused_layers')}) | "
            f"FEA={fea.get('fea_pass')} (smashSF={fea.get('smash_3d_sf')}, snapF={fea.get('snap_insertion_force_n')}N, eps={fea.get('snap_assembly_peak_strain')}, dome={fea.get('nose_dome_compress_mm')}mm) | "
            f"OPENFOAM_CFD: ok={cfd.get('cfd_ok')}, CD={cfd.get('cd_total')}, Mz={cfd.get('spin_torque_nm')} N*m, cells={cfd.get('mesh_cells')}"
        )
        log(summary_line)
        cfd_summaries.append({"design_id": cid, "v3_all_pass": v3_data["v3_all_pass"], "summary": summary_line, "data": v3_data})
    except Exception as exc:
        log(f"ERROR verifying {cid}: {exc}")

# ==============================================================================
# PHASE 3: V3 CLOSED-LOOP CFD-GUIDED POLISH (FIX ANY REMAINING CFD/SLICER/FEA GAP!)
# ==============================================================================
phase("V3 Phase 3: Closed-Loop CFD + FEA + Slicer Guided Polish")

cfd_brief = "\n".join(x["summary"] for x in cfd_summaries)
log("Launching 2 parallel V3 CFD-guided polish specialists for our primary 0.40mm PP & 0.40mm PETG (or best runner-up) tracks...")

polish_specs = [
    (
        "V3 Polish 1: 0.40mm Primary Dense-Crown PP Champion",
        p1_res[0]["best_design_id"],
        "v3_pp04_champion",
        "Polish our `0.40 mm` nozzle Dense-Crown PP shuttle (`v3_pp04_champion`) using the ACTUAL Phase 2 OpenFOAM CFD `C_D` and `M_z`, ACTUAL PrusaSlicer sliced mass/time/hoop layers, and ACTUAL 3D FEA results! If OpenFOAM `C_D < 0.53`, increase `vane_chord_coverage` (up to 0.90-0.94) or lower `vane_start_frac` (down to 0.38-0.44) while trimming rib/collar weight so BOTH CAD mass AND PrusaSlicer sliced mass sit near 5.05-5.20 g! If `cost > $0.22`, reduce retraction overhead (e.g., pure 16-rib conical without counter-helix if geodesic adds too many retractions, or `layer_height_mm=0.20` with `hoop_ring_height_mm=0.52`). Verify with `verify-v3` (NO `--cfd`, Phase 4 runs final `--cfd` sequentially!).",
    ),
    (
        "V3 Polish 2: 0.40mm Easy-PEI PETG / Single-Spool Champion",
        p1_res[1]["best_design_id"],
        "v3_petg04_champion",
        "Polish our `0.40 mm` nozzle Easy-PEI PETG dense-crown shuttle (`v3_petg04_champion`) — OR if Track C (Single-Spool TPU 98A) outperformed PETG, polish the stronger everyday consumer-bed design! Use the ACTUAL Phase 2 OpenFOAM CFD `C_D` and `M_z`, ACTUAL PrusaSlicer sliced mass/hoop layers, and ACTUAL 3D FEA snap-insertion force (`<= 85 N`) & smash SF (`>= 1.8`) to ensure `v3_petg04_champion` clears ALL 21 gates + unmasked +/-5% audit + PrusaSlicer + 3D FEA + OpenFOAM `C_D >= 0.52` + `<= $0.22`! Verify with `verify-v3` (NO `--cfd` yet!).",
    ),
]

p3_res = await parallel(
    polish_specs,
    lambda p: agent(
        f"""{V3_PRIMER}

PHASE 2 ACTUAL OPENFOAM CFD + PRUSASLICER + 3D FEA RESULTS:
{cfd_brief}

YOUR ROLE: {p[0]}
START FROM: `{p[1]}` (read `{EXP_DIR}/reports/{p[1]}.json` and `{EXP_DIR}/v3_verify/{p[1]}/v3_full_certification.json`)
TARGET FINAL ID: `{p[2]}`

MISSION:
{p[3]}

Iterate via `harness.cli eval --export` and `harness.cli verify-v3 --design-id <id>` (without `--cfd`) until `{p[2]}` passes ALL 21 gates, `robustness_passed=true`, `slicer_pass=true`, and `fea_pass=true` with strong margin for OpenFOAM CFD `C_D >= 0.52` and `|M_z| >= 0.0022 N*m`! Call `finish` when ready.
""",
        schema=TRACK_SCHEMA,
        role=p[0],
    ),
)

# ==============================================================================
# PHASE 4: FINAL SEQUENTIAL OPENFOAM CFD + EXPORT + V3 RED-TEAM CERTIFICATION
# ==============================================================================
phase("V3 Phase 4: Final OpenFOAM CFD Certification, Deliverables Export & Red-Team Sign-Off")

final_ids = [p3_res[0]["best_design_id"], p3_res[1]["best_design_id"]]
# Also include Track D (0.25mm ultra-feather) or Track C (single-spool TPU) if it passed in Phase 2!
for x in cfd_summaries[2:]:
    if x["design_id"] not in final_ids:
        final_ids.append(x["design_id"])

final_certs = {}
for cid in final_ids:
    log(f"Running FINAL V3 Triple-Physics Certification (21 gates + PrusaSlicer + 3D FEA + 6-core OpenFOAM CFD) on {cid}...")
    out_str = run_cli(["verify-v3", "--design-id", cid, "--cfd"])
    v3_data = json.loads(out_str)
    final_certs[cid] = v3_data
    cfd = v3_data.get("cfd_openfoam_report") or {}
    sl = v3_data.get("slicer_report") or {}
    fea = v3_data.get("fea_3d_report") or {}
    log(
        f"FINAL CERT [{cid}]: v3_all_pass={v3_data['v3_all_pass']} | gates={v3_data['gates_passed']} ({v3_data['composite_score']}) | "
        f"slicer={sl.get('slicer_pass')} (mass={sl.get('sliced_total_mass_g')}g, {sl.get('sliced_total_time_min')}m) | "
        f"FEA={fea.get('fea_pass')} (SF={fea.get('smash_3d_sf')}, snapF={fea.get('snap_insertion_force_n')}N, dome={fea.get('nose_dome_compress_mm')}mm) | "
        f"CFD: CD={cfd.get('cd_total')}, Mz={cfd.get('spin_torque_nm')} N*m"
    )

# Export our two primary V3 0.40mm champions cleanly into deliverables_v3/
run_cli(["export-winner", "--design-id", final_ids[0], "--out-dir", str(WORKSPACE / "deliverables_v3" / "pp_04mm_champion")])
run_cli(["export-winner", "--design-id", final_ids[1], "--out-dir", str(WORKSPACE / "deliverables_v3" / "petg_04mm_champion")])
for extra_id in final_ids[2:]:
    run_cli(["export-winner", "--design-id", extra_id, "--out-dir", str(WORKSPACE / "deliverables_v3" / extra_id)])

# Final V3 Red-Team Critic Sign-Off!
cert_summary_json = json.dumps(
    {
        cid: {
            "v3_all_pass": d["v3_all_pass"],
            "gates": d["gates_passed"],
            "score": d["composite_score"],
            "failed_gates": d["failed_gates"],
            "robust": d["robustness_passed"],
            "slicer": d["slicer_report"],
            "fea": d["fea_3d_report"],
            "cfd": d["cfd_openfoam_report"],
        }
        for cid, d in final_certs.items()
    },
    indent=2,
)

critic = await agent(
    f"""You are the V3 CHIEF ENGINEER & ADVERSARIAL RED-TEAM CRITIC auditing the V3 Full-Stack Digital Twin Certification in `{WORKSPACE}`.

ALL CANDIDATES WERE TESTED THROUGH FOUR INDEPENDENT REAL PHYSICS ENGINES:
1. 21-Gate Analytical + `manifold3d` V3 CAD + Unmasked All-7-Param +/-5% Audit
2. Real PrusaSlicer 2.9.7 Arachne G-Code (exact extruded mass, >=2.2 fused hoop layers, 16/16 sector & rim continuity, Random seam balance)
3. Real 50k-tet 3D Solid FEA (`scikit-fem`: smash 3D von Mises SF, 16-finger cantilever snap-assembly force & strain, 60 m/s deflection, TPU dome oil-canning)
4. Real 400k-cell 6-core ARM64 OpenFOAM `kOmegaSST` 3D Navier-Stokes CFD (reference Aerosensa 50 twin measured `C_D = 0.580, M_z = 0.00422 N*m`!)

FINAL V3 CERTIFICATION DATA:
{cert_summary_json}

Visually inspect the rendered CAD & physics PNGs in `{WORKSPACE}/deliverables_v3/` using `read_file` for the top candidates.
Verify honestly:
- Which `0.40 mm` nozzle candidate(s) genuinely pass ALL FOUR engines (`v3_all_pass == true`, OpenFOAM `C_D >= 0.50`, real PrusaSlicer mass in `4.74-5.50 g`, real 3D FEA snap-assembly safe)?
- How did Track C (single-spool TPU 98A) and Track D (0.25mm precision nozzle) perform in comparison?
- Are there any remaining non-blocking caveats or blockers?

Call `finish` with your brutally honest V3 verdict.
""",
    schema=V3_CRITIC_SCHEMA,
    role="V3 Chief Red-Team Certifier",
)

log(f"V3 RED-TEAM VERDICT:\n{json.dumps(critic, indent=2)}")
critic
