"""
Round 7 V2-Hardened Certification Workflow (`run_workflow`).

Runs on the V2 hardened codebase (zero-90-deg tip-lip bevel, 4 gothic-arch collar
relief slots, zero-sliver stripping, 3D boolean nose-skirt clash check, separate
single-material 3MF plates, and unmasked all-7-parameter +/-5% robustness audit).

Polishes BOTH V2 champions in parallel:
  1. Flagship PP Geodesic Fortress (`v2_pp_geod_16r_champion`)
  2. Easy-PEI PETG Consumer Fortress (`v2_petg_conical_16r_champion`)
Then submits BOTH to the Adversarial Red-Team Critic for forensic STL/3MF/render
inspection and final sign-off!
"""

import json
import subprocess
from pathlib import Path

WORKSPACE = Path(WORKSPACES[0]) if WORKSPACES else Path.cwd()
PYTHON = str(WORKSPACE / ".venv" / "bin" / "python")
EXP_DIR = WORKSPACE / "experiments"

POLISH_SCHEMA = {
    "type": "object",
    "properties": {
        "design_id": {"type": "string"},
        "passed_all_gates": {"type": "boolean"},
        "robustness_passed": {"type": "boolean"},
        "composite_score": {"type": "number"},
        "summary": {"type": "string"},
    },
    "required": ["design_id", "passed_all_gates", "robustness_passed", "composite_score", "summary"],
}

FINAL_CRITIC_SCHEMA = {
    "type": "object",
    "properties": {
        "approved": {"type": "boolean"},
        "flagship_pp_approved": {"type": "boolean"},
        "easy_petg_approved": {"type": "boolean"},
        "recommended_primary_id": {"type": "string"},
        "summary": {"type": "string"},
        "blocking_issues": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["approved", "flagship_pp_approved", "easy_petg_approved", "recommended_primary_id", "summary", "blocking_issues"],
}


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


phase("Round 7: Parallel V2-Hardened Polish of Flagship PP & Easy-PEI PETG Champions")

polish_tasks = [
    (
        "R7 V2 Flagship PP Geodesic Polisher",
        "r6_dur_geod_pp_16r_fortress",
        "v2_pp_geod_16r_champion",
        "Start from `experiments/reports/r6_dur_geod_pp_16r_fortress.json` (TPU 98A nose + PP 16-rib helical_geodesic_truss skirt). Our V2 CAD upgraded `tip_trip_lip_mm` to a true <=37-deg zero-shelf bevel and added 4 gothic-arch collar relief slots, adding ~0.08g at the rim and nudging mass to 5.198g and pitch_damping to 0.219. Trim slightly (e.g. reduce `tip_trip_lip_mm` to ~0.42-0.50mm, trim `rib_width_mm` or `vane_chord_coverage` slightly, keep `mass` centered near 5.06-5.10g, `bwf_clear_distance_m` near 12.64m, `pitch_damping` >= 0.228 so unmasked +5% stays >= 0.220, `overhang` <= 42 deg, `clash` == 0.0 mm3, `slivers` == 0, `cost` <= $0.20). Evaluate candidates with `harness.cli eval --export --render` AND verify `harness.cli audit` returns `robustness_passed: true` on ALL 7 unmasked parameters! Name your winning design `v2_pp_geod_16r_champion`.",
    ),
    (
        "R7 V2 Easy-PEI PETG Polisher",
        "r6_dfm_conical_petg_16r_fortress",
        "v2_petg_conical_16r_champion",
        "Start from `experiments/reports/r6_dfm_conical_petg_16r_fortress.json` (TPU 98A nose + Easy-PEI PETG 16-rib two_piece_conical_snap skirt). On our V2 CAD it ALREADY passes 21/21 gates (91.12, 0 slivers, 0.0 clash, $0.159 / 13.8x cheaper), missing unmasked +5% audit by just 0.001 on pitch_damping (0.214 vs 0.215) and slightly warm mass (5.132g -> 5.474g at +5%). Center mass near 5.06-5.09g, lift nominal `pitch_damping` to >= 0.226 (so +5% stays >= 0.220!), keep `bwf_clear_distance_m` near 12.64m, `drop_angle` >= 80.0 deg, `SmashSF` >= 3.0, `Fatigue` >= 10,000, `SnapSF` >= 4.2, `clash` == 0.0 mm3, `cost` <= $0.165 (>= 13.3x cheaper!). Evaluate with `harness.cli eval --export --render` AND verify `harness.cli audit` returns `robustness_passed: true`! Name your winning design `v2_petg_conical_16r_champion`.",
    ),
]

p7_results = await parallel(
    polish_tasks,
    lambda t: agent(
        f"""You are the `{t[0]}` working in `{WORKSPACE}` with CLI `{PYTHON} -m harness.cli`.
DO NOT modify `shuttle_lab/` or `harness/`!

MISSION:
{t[3]}

Target final design_id: `{t[2]}` (parent: `{t[1]}`).
Iterate rapidly (3-6 targeted evaluations via `{PYTHON} -m harness.cli eval --spec-json '...' --agent-role '{t[0]}' --round 7 --export --render`) and confirm with `{PYTHON} -m harness.cli audit --design-id {t[2]}` that:
- `passed_all_gates == true` (21/21 gates)
- `robustness_passed == true` (unmasked all-7-parameter +/-5% audit!)
- `composite_score >= 91.5`
- `nose_skirt_clash_mm3 <= 0.05` and `reload_watertight == true`
- `floating_sliver_count == 0` (preferred) or clean main solid

Call `finish` once `{t[2]}` is evaluated, audited, and certified!
""",
        schema=POLISH_SCHEMA,
        role=t[0],
    ),
)

for r in p7_results:
    log(f"R7 Polish Result: {r['design_id']} | gates={r['passed_all_gates']} | robust={r['robustness_passed']} | score={r['composite_score']} | {r['summary']}")

# Export BOTH V2-hardened champions to deliverables/
phase("Round 7: Export & Final Adversarial Red-Team Forensic Audit")
pp_id = p7_results[0]["design_id"]
petg_id = p7_results[1]["design_id"]

run_cli(["export-winner", "--design-id", pp_id, "--out-dir", str(WORKSPACE / "deliverables" / "flagship_pp_geodesic")])
run_cli(["export-winner", "--design-id", petg_id, "--out-dir", str(WORKSPACE / "deliverables" / "easy_print_petg")])

critic = await agent(
    f"""You are the FINAL ADVERSARIAL RED-TEAM CRITIC performing forensic print-readiness certification on BOTH V2-Hardened Shuttlecock Deliverables in `{WORKSPACE}/deliverables/`:

1. Flagship PP Geodesic Edition (`{pp_id}`): `{WORKSPACE}/deliverables/flagship_pp_geodesic/`
2. Easy-PEI PETG Consumer Edition (`{petg_id}`): `{WORKSPACE}/deliverables/easy_print_petg/`

FORENSIC VERIFICATION CHECKLIST (RUN REAL CHECKS IN PYTHON + VISUALLY INSPECT PNGs WITH `read_file`):
1. Read `final_verification_report.json`, `robustness_audit.json`, and `slicer_print_profile.json` in BOTH deliverable directories.
2. Run a Python trimesh check on the exported `.stl` and `.3mf` files in BOTH directories to confirm:
   - Reload watertightness (`is_watertight == True`, `is_volume == True`) on ALL exported STLs
   - Zero-overhang-shelf check on the V2 `tip_trip_lip_mm` (verify 90-deg bottom shelf is GONE!)
   - Presence of the 4 gothic-arch collar relief slots and zero nose-skirt solid clash (`clash <= 0.05 mm3`)
   - Separate single-material `.3mf` plates (`nose_print_plate.3mf`, `skirt_conical_print_plate.3mf`, and `batch4` plates) each strictly <= 175.0 mm in X, Y, and Z!
   - True unmasked all-7-parameter +/-5% robustness_passed == True!
3. Visually inspect ALL 4 render PNGs using `read_file` (`*_cad.png` and `*_physics.png` for both editions) to confirm clean, realistic, symmetric 3D badminton shuttlecocks!

Set `approved: true` ONLY if ALL engineering, CAD, printability, tolerance, and visual checks genuinely pass! Recommend which edition should be the primary default for most 3D-printer owners vs competitive/pro-durability builders. Call `finish` with your verdict.
""",
    schema=FINAL_CRITIC_SCHEMA,
    role="R7 Final Red-Team Certifier",
)

log(f"FINAL RED-TEAM VERDICT: {json.dumps(critic, indent=2)}")
critic
