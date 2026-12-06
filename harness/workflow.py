"""
Antigravity Dynamic Multi-Agent Research Loop (`run_workflow` script).

Orchestrates specialized AI researcher, designer, optimizer, and adversarial
red-team critic agents in a persistent closed loop until a 3D-printable
badminton shuttlecock beats the Yonex Mavis 350 across ALL hard gates:
  - Superior aerodynamics (feather-like C_D stability, buckling > 75 m/s, fast flip,
    high pitch damping, BWF legal landing & steep drop, < 0.18m RMSE vs Aerosensa 50)
  - Superior durability (>= 1,500 smashes even in cold 10C gyms, zero glue, snap SF >= 2.5,
    mishit survival, cork-like string feel)
  - >= 10x lower cost (<= $0.22 USD all-in including filament, waste, power & printer wear)
  - 100% watertight, zero-support FDM 3D printability on a 0.40mm nozzle & <= 180mm bed
  - Passes +/- 5% real-world FDM extrusion tolerance robustness audit AND adversarial critic sign-off!
"""

import json
import subprocess
from pathlib import Path

WORKSPACE = Path(WORKSPACES[0]) if WORKSPACES else Path.cwd()
PYTHON = str(WORKSPACE / ".venv" / "bin" / "python")
EXP_DIR = WORKSPACE / "experiments"

MAX_ROUNDS = int(args.get("max_rounds", 5)) if isinstance(args, dict) else 5
TARGET_SCORE = float(args.get("target_score", 88.0)) if isinstance(args, dict) else 88.0

SHARED_DOMAIN_PRIMER = f"""
You are a senior sports-aerospace & additive-manufacturing researcher working inside `{WORKSPACE}`.
You have a deterministic multi-physics, `manifold3d` 3D CAD, and printability verification CLI:
  `{PYTHON} -m harness.cli eval --spec-json '<JSON>' --agent-role '<role>' --round <N>`
  `{PYTHON} -m harness.cli refine --design-id '<id>' --new-id '<new_id>' --budget 120 --agent-role '<role>' --round <N>`
  `{PYTHON} -m harness.cli status`
  `{PYTHON} -m harness.cli audit --design-id '<id>'`

Available `architecture` values:
- `monolithic_conical`: 1-piece print-in-place (single material only to avoid 45% AMS purge waste; note nose-down dome overhang!).
- `two_piece_conical_snap`: 2-piece zero-glue snap-lock (nose collar-down + conical skirt collar-down; <=41 deg overhangs!).
- `flat_origami_living_hinge`: 2-piece zero-glue design where skirt prints FLAT in XY (100% continuous XY rib fibers, 0 deg overhang, 0.24mm ultra-thin vanes!) and snaps into gyroid nose!
- `helical_geodesic_truss`: 2-piece zero-glue triangulated counter-helix geodesic truss skirt + snap-lock gyroid nose (extreme buckling speed & smash load sharing!).

Available 3D-printable `nose_material` and `skirt_material` IDs:
- `tpu_95a`: rho=1.21 g/cm3, E=45 MPa, yield=14 MPa, elong=480%, z_factor=0.88, $22/kg (amazing cork-like nose at low gyroid infill 10-25%!)
- `tpu_98a`: rho=1.22 g/cm3, E=115 MPa, yield=22 MPa, elong=350%, z_factor=0.86, $25/kg (stiffer elastomer, crisp snap-back)
- `peba_90a`: rho=1.02 g/cm3, E=85 MPa, yield=20 MPa, elong=380%, z_factor=0.85, $55/kg (super cold performance & low damping, pricier)
- `lw_tpu`: rho=0.72 g/cm3, E=32 MPa, yield=9.5 MPa, elong=320%, z_factor=0.82, $48/kg (active foaming ultra-lightweight nose or skirt!)
- `pp`: rho=0.90 g/cm3, E=1150 MPa, yield=28 MPa, elong=220%, z_factor=0.72, $28/kg (lightest filament, legendary living-hinge fatigue & stiff anti-buckling skirt!)
- `petg`: rho=1.25 g/cm3, E=1850 MPa, yield=46 MPa, elong=35%, z_factor=0.68, $16/kg (cheap & stiff, watch mishit/cold brittleness)
- `pa12`: rho=1.01 g/cm3, E=1350 MPa, yield=44 MPa, elong=110%, z_factor=0.75, $55/kg (nylon 12, high cost)

CRITICAL PHYSICS INSIGHTS (NEVER FORGET):
1. BWF Mass MUST be 4.74-5.50 g (ideal 4.95-5.20 g): Keep nose ~2.8-3.2 g (use 0.85-1.10mm outer wall + 10-22% gyroid infill, or lw_tpu!) and skirt ~1.8-2.2 g!
2. BWF Speed Test Clear MUST land in 12.41-12.87 m (ideal ~12.64 m) with steep drop >= 79.9 deg and RMSE <= 0.18 m vs Aerosensa 50!
3. Buckling speed >= 75 m/s & Radial Shrinkage @ 60 m/s <= 5.0%: Needs high EI (stiff skirt polymer like `pp`, deep radial ribs `rib_radial_depth_mm`, upper hoop ring near 0.90-0.96, counter-helix geodesic bracing, AND spin cant angle 13-18 deg for centrifugal stiffening!).
4. Turnover <= 18.5 ms & Pitch Damping >= 0.22: Needs forward CG (heavy nose / light skirt), strong static margin, crisp vane solidity, and low radial shrinkage!
5. Durability >= 1,500 smashes EVEN AT 10C COLD GYM + Mishit SF >= 2.2 + Snap Joint SF >= 2.5 + Recovery <= 18.5 ms + String-friendly cork feel (`e` in 0.54-0.67, Shore <= 92A -> use elastomeric nose like `tpu_95a`/`lw_tpu`/`peba_90a`, NEVER rigid nose!).
6. Cost >= 10x cheaper than Mavis 350 (<= $0.22 USD all-in!) and Print Time <= 40 min.
7. DO NOT modify any files in `shuttle_lab/` or `harness/`! Only evaluate specs via `{PYTHON} -m harness.cli`.
"""

PROPOSAL_SCHEMA = {
    "type": "object",
    "properties": {
        "best_design_id": {"type": "string"},
        "passed_all_gates": {"type": "boolean"},
        "composite_score": {"type": "number"},
        "key_findings": {"type": "string"},
        "next_hypothesis": {"type": "string"},
    },
    "required": ["best_design_id", "passed_all_gates", "composite_score", "key_findings", "next_hypothesis"],
}

CRITIC_SCHEMA = {
    "type": "object",
    "properties": {
        "approved": {"type": "boolean"},
        "champion_design_id": {"type": "string"},
        "robustness_passed": {"type": "boolean"},
        "summary": {"type": "string"},
        "blocking_issues": {"type": "array", "items": {"type": "string"}},
        "recommendations": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["approved", "champion_design_id", "robustness_passed", "summary", "blocking_issues", "recommendations"],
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


def get_best_state():
    # Uses ExperimentLedger(exclude_rejected=True) so critic-rejected exploits can NEVER lock the loop!
    from harness.ledger import ExperimentLedger
    return ExperimentLedger(EXP_DIR).get_best_report(exclude_rejected=True)


def get_status_text():
    return run_cli(["status", "--top-k", "10"])


# ==============================================================================
# PHASE 1: PARALLEL ARCHITECTURAL EXPLORATION (4 COMPETING CONCEPTS)
# ==============================================================================
phase("Phase 1: Parallel 4-Architecture Concept Exploration")
log("Launching 4 competing shuttlecock architects in parallel across all architectural families...")

architect_briefs = [
    (
        "Monolithic Elastomer Architect",
        "monolithic_conical",
        "Design a single-material print-in-place `monolithic_conical` shuttle (zero assembly, e.g. `tpu_98a` or `lw_tpu` or `peba_90a`, collar_snap_depth_mm=0.0). Solve the 5g mass paradox and high-speed buckling using deep tapered ribs, hoop rings, and tuned low gyroid nose infill. Evaluate 2-3 manual concepts via `harness.cli eval` with design_ids starting `r1_mono_`, then run `harness.cli refine` on your strongest concept!",
    ),
    (
        "Two-Piece Snap-Lock Architect",
        "two_piece_conical_snap",
        "Design a 2-piece zero-glue `two_piece_conical_snap` shuttle combining a cushioned gyroid elastomeric nose (`tpu_95a` or `lw_tpu`, 10-20% infill, 0.84-1.0mm shell) with a light stiff anti-buckling conical skirt (`pp` or `tpu_98a` or `pa12`). Dial collar_snap_depth_mm >= 2.2mm, collar_fillet_radius_mm >= 2.0mm, and upper hoop ring near 0.92-0.96. Evaluate 2-3 concepts with `r1_snap_` prefix, then run `harness.cli refine`!",
    ),
    (
        "Flat XY-Fiber Origami Architect",
        "flat_origami_living_hinge",
        "Design a breakthrough 2-piece `flat_origami_living_hinge` shuttle where the skirt (`pp` living-hinge polymer!) prints 100% FLAT on the bed (zero overhangs, 0.24-0.32mm ultra-thin vanes, continuous XY filament fibers along EVERY feather stem -> zero Z-layer delamination!) and locks into a cushioned `tpu_95a` gyroid nose! Evaluate 2-3 concepts with `r1_origami_` prefix, then run `harness.cli refine`!",
    ),
    (
        "Geodesic Truss Architect",
        "helical_geodesic_truss",
        "Design an aerospace `helical_geodesic_truss` shuttle (`has_counter_helix=true`) with counter-rotating diagonal triangulation struts, canted feather drag vanes, trailing vortex-trip lip, and cushioned `tpu_95a`/`lw_tpu` snap-lock nose to smash the buckling speed (>95 m/s) and fatigue life (>4000 smashes) records while staying <= 5.2g and >10x cheaper! Evaluate 2-3 concepts with `r1_geodesic_` prefix, then run `harness.cli refine`!",
    ),
]

p1_results = await parallel(
    architect_briefs,
    lambda item: agent(
        f"""{SHARED_DOMAIN_PRIMER}

YOUR ROLE: {item[0]} (Round 1 Architectural Explorer)
TARGET ARCHITECTURE: `{item[1]}`
MISSION: {item[2]}

Steps:
1. Craft 2-3 physically principled ShuttleSpec JSONs for `{item[1]}` and test each with `{PYTHON} -m harness.cli eval --spec-json '...' --agent-role '{item[0]}' --round 1`.
2. Inspect exact gate failures (mass, clear distance, buckling, flip, fatigue, cost, overhang) and iterate.
3. Run `{PYTHON} -m harness.cli refine --design-id <your_best_id> --new-id <your_best_id>_opt --budget 120 --agent-role '{item[0]}' --round 1` to size continuous dimensions accurately with full CAD verification.
4. Call `finish` with your best design ID, pass status, score, key physics findings, and next hypothesis.
""",
        schema=PROPOSAL_SCHEMA,
        role=item[0],
    ),
)

for r in p1_results:
    log(f"Phase 1 result: {r['best_design_id']} | pass={r['passed_all_gates']} | score={r['composite_score']} | {r['key_findings']}")

log("\n" + get_status_text())

# ==============================================================================
# PHASE 2..N: CLOSED-LOOP EVOLUTIONARY RESEARCH + ADVERSARIAL RED-TEAMING
# ==============================================================================
approved = False
for round_idx in range(2, MAX_ROUNDS + 2):
    phase(f"Round {round_idx}: Specialist Evolution + Red-Team Adversarial Audit")
    status_snapshot = get_status_text()
    best_now = get_best_state()
    best_id = best_now["design_id"] if best_now else "none"
    best_score = best_now["composite_score"] if best_now else 0.0
    best_passed = bool(best_now["passed_all_gates"]) if best_now else False

    log(f"Starting Round {round_idx}: Current champion={best_id}, passed_all={best_passed}, score={best_score:.2f}")

    # Launch 3 parallel specialist researchers targeting distinct axes of improvement!
    specialists = [
        (
            f"R{round_idx} Aerodynamics & FSI Specialist",
            f"Push aerodynamic fidelity to Yonex Aerosensa 50 to perfection: target Feather Trajectory RMSE < 0.08 m, BWF clear dead-center ~12.64 m @ >= 80.2 deg drop angle, C_D variation < 3.5%, buckling speed >= 95 m/s, radial shrinkage @ 60 m/s < 2.0%, turnover <= 16.5 ms, pitch damping >= 0.25! Start from the strongest passing/near-passing architectures in the ledger, propose bold aerodynamic innovations (flare exponent, vane start, cant angle, bleed porosity, tip trip lip, hoop placement), evaluate with prefix `r{round_idx}_aero_`, and refine your best candidate!",
        ),
        (
            f"R{round_idx} Durability & Materials Specialist",
            f"Maximize real-world durability & playability feel: push cold-gym (10C) & 25C fatigue life >= 4,000+ smashes, smash SF >= 3.2, mishit survival SF >= 3.5, snap-joint retention SF >= 3.5, recovery time <= 15.5 ms, permanent flare <= 0.6%, and cork-identical string feel (e ~ 0.60, Shore <= 86A)! Check any Red-Team blockers from previous rounds and solve them structurally (fillet radius, geodesic bracing, XY flat fiber vs conical, elastomer nose tuning). Evaluate with prefix `r{round_idx}_dur_` and refine your best!",
        ),
        (
            f"R{round_idx} Cost & Consumer DFM Specialist",
            f"Maximize real-world consumer 3D printability & slash unit cost to >= 13x-16x cheaper than Mavis 350 (<= $0.15-$0.17 USD/shuttle) with print time <= 26 min, easy bed adhesion (consider whether PP vs TPU 98A vs PETG/TPU has practical advantages or trade-offs!), zero supports (OH <= 41 deg), AND strong tolerance margin (+/-5% extrusion flow). Evaluate with prefix `r{round_idx}_dfm_` and refine your best!",
        ),
    ]

    spec_results = await parallel(
        specialists,
        lambda sp: agent(
            f"""{SHARED_DOMAIN_PRIMER}

CURRENT RESEARCH LEDGER STATE:
{status_snapshot}

YOUR ROLE: {sp[0]}
MISSION: {sp[1]}

Instructions:
1. Read the champion's full spec JSON from `{EXP_DIR}/reports/{best_id}.json` (and any competing architecture champion if relevant) so you mutate informed real numbers.
2. Propose and evaluate 2-3 targeted design mutations using `{PYTHON} -m harness.cli eval --spec-json '...' --agent-role '{sp[0]}' --round {round_idx}`.
3. Run `{PYTHON} -m harness.cli refine --design-id <your_best_id> --new-id <your_best_id>_opt --budget 120 --agent-role '{sp[0]}' --round {round_idx}` on your strongest new design.
4. Also test `{PYTHON} -m harness.cli audit --design-id <your_best_id>_opt` to verify +/- 5% FDM extrusion tolerance robustness!
5. Call `finish` with your summary.
""",
            schema=PROPOSAL_SCHEMA,
            role=sp[0],
        ),
    )

    for sr in spec_results:
        log(f"Specialist result: {sr['best_design_id']} | pass={sr['passed_all_gates']} | score={sr['composite_score']} | {sr['key_findings']}")

    # Now run the Adversarial Red-Team Critic Agent on the updated global champion!
    updated_status = get_status_text()
    champ = get_best_state()
    champ_id = champ["design_id"]
    # Generate renders & run robustness audit for the critic!
    run_cli(["export-winner", "--design-id", champ_id, "--out-dir", str(EXP_DIR / f"round_{round_idx}_candidate")])

    critic_result = await agent(
        f"""You are the RUTHLESS ADVERSARIAL RED-TEAM CRITIC & CHIEF ENGINEER for the AI Shuttle Designer project in `{WORKSPACE}`.

Your job is to PREVENT premature victory and catch every real-world aerodynamic, structural, FDM-printing, tolerance, or cost flaw BEFORE approving a design for actual 3D printing and badminton gameplay!

Current Leaderboard:
{updated_status}

Current Global Champion: `{champ_id}`
Inspect these files directly:
1. `{EXP_DIR}/round_{round_idx}_candidate/final_verification_report.json`
2. `{EXP_DIR}/round_{round_idx}_candidate/robustness_audit.json`
3. `{EXP_DIR}/round_{round_idx}_candidate/slicer_print_profile.json`
4. Visually inspect the 3D CAD render `{EXP_DIR}/round_{round_idx}_candidate/renders/{champ_id}_cad.png` and physics dashboard `{EXP_DIR}/round_{round_idx}_candidate/renders/{champ_id}_physics.png` using `read_file`!

STRICT APPROVAL CRITERIA (ALL MUST BE TRUE TO SET `approved: true`):
1. `passed_all_gates == true` (ALL 21/21 hard gates passed!).
2. `composite_score >= {TARGET_SCORE}` (decisively beating Mavis 350, not scraping by!).
3. `robustness_passed == true` in `robustness_audit.json` (survives +/- 5% real FDM extrusion tolerance while staying BWF 4.74-5.50 g, >= 1,500 smashes, >= 70 m/s buckling, >= 10x cheaper!).
4. Visual inspection of `{champ_id}_cad.png` confirms real, clean, symmetric, playable badminton shuttle geometry (no detached floating parts, no grotesque distortions, clean build-plate printability!).
5. No glaring practical playability blockers (e.g., if clear distance is right on the 12.41/12.87 edge so +5% flow makes it fail speed test badly, or if snap-fit/overhangs look sketchy, demand a fix!).

NOTE: If this is Round 2 and the design has room to push significantly higher on aerodynamics, durability, printability, or tolerance margin, be tough and demand at least one targeted hardening pass unless it is ALREADY extraordinary (score >= 93, robustness passed, clean renders)!

Call `finish` with your structured verdict.
""",
        schema=CRITIC_SCHEMA,
        role=f"R{round_idx} Red-Team Critic",
    )

    # Persist critic verdict to ledger
    crit_file = EXP_DIR / "critiques.jsonl"
    with crit_file.open("a") as f:
        f.write(json.dumps({"round": round_idx, **critic_result}) + "\n")

    log(
        f"Round {round_idx} Critic Verdict: approved={critic_result['approved']} | "
        f"champ={critic_result['champion_design_id']} | robust={critic_result['robustness_passed']} | "
        f"summary={critic_result['summary']}"
    )

    if (
        critic_result["approved"]
        and champ["passed_all_gates"]
        and champ["composite_score"] >= TARGET_SCORE
        and critic_result["robustness_passed"]
    ):
        approved = True
        log(f"GOAL ACHIEVED & RED-TEAM APPROVED IN ROUND {round_idx}! Champion: {champ_id} (Score: {champ['composite_score']:.2f}/100)")
        break
    else:
        log(f"Continuing loop! Blockers: {critic_result['blocking_issues']}")

# ==============================================================================
# FINAL PHASE: EXPORT CERTIFIED DELIVERABLES
# ==============================================================================
phase("Final Phase: Export Certified 3D-Printable Shuttle Package")
final_champ = get_best_state()
export_out = run_cli(["export-winner", "--design-id", final_champ["design_id"], "--out-dir", str(WORKSPACE / "deliverables")])
log(f"Exported certified deliverables for {final_champ['design_id']}:\n{export_out}")

{
    "approved": approved,
    "champion_design_id": final_champ["design_id"],
    "passed_all_gates": final_champ["passed_all_gates"],
    "composite_score": final_champ["composite_score"],
    "deliverables_dir": str(WORKSPACE / "deliverables"),
}
