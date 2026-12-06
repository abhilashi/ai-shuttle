# AI Shuttle Designer — Autonomous Multi-Agent Physics, CAD & Printability Harness

An autonomous multi-agent engineering research harness that spins up competing AI architects, physics specialists, continuous optimizers, and an **Adversarial Red-Team Critic** in a closed loop until it designs, certifies, and exports a **3D-printable badminton shuttlecock** that decisively beats the **Yonex Mavis 350** on **aerodynamics**, **durability**, and **>10× lower cost** — ready to slice, print on any 180×180 mm consumer FDM printer, snap together with zero glue, and play a real badminton game.

---

## Certified Ready-to-Print Deliverables (`deliverables/`)

After **635+ multi-agent evaluations across 7 closed-loop rounds** (including a hardened V2 forensic CAD/DFM pass), the Adversarial Red-Team Critic certified **two ready-to-print shuttlecock editions** (both passing **21/21 hard engineering gates**, **0.000 mm³ nose-skirt clash**, **0 floating slivers**, **reload-watertight STLs**, **separate single-material 1-up & 4-up `.3mf` plates <= 148.4 mm**, and an **unmasked all-7-parameter ±5% FDM extrusion tolerance audit**):

| Metric | Yonex Aerosensa 50 (Feather Ref) | Yonex Mavis 350 (Nylon Baseline) | **Easy-Print PETG Edition** (`v2_petg_conical_16r_champion`) | **Flagship PP Geodesic Edition** (`v2_pp_geod_16r_champion`) |
| :--- | :---: | :---: | :---: | :---: |
| **Composite Score** | Ref | Ref | **92.74 / 100** (21/21 gates) | **92.34 / 100** (21/21 gates) |
| **Materials (Zero Glue)** | Goose Feather + Cork | PA66 Nylon + Cork | **TPU 98A Nose + PETG Skirt** | **TPU 98A Nose + PP Geodesic Skirt** |
| **Total Mass (BWF 4.74–5.50 g)** | 5.16 g | 5.27 g | **5.085 g** (±5%: 4.78–5.41 g) | **5.093 g** (±5%: 4.79–5.40 g) |
| **BWF Speed Test Clear (12.41–12.87 m)** | 12.84 m | 13.87 m *(sails long)* | **12.640 m** *(dead center)* | **12.641 m** *(dead center)* |
| **Terminal Drop Angle** | 80.01° | 79.72° | **80.12°** | **80.05°** |
| **4-Stroke RMSE vs AS-50 Feather** | 0.000 m | 0.403 m | **0.092 m** *(4.4× closer)* | **0.099 m** *(4.1× closer)* |
| **$C_D(U)$ Variation (5–65 m/s)** | 3.86% | 9.24% | **3.64%** *(2.5× flatter)* | **2.72%** *(3.4× flatter)* |
| **Critical Skirt Buckling Speed** | 108.0 m/s | 51.0 m/s | **106.4 m/s** *(2.1× higher)* | **130.0 m/s** *(2.5× higher)* |
| **Radial Contraction @ 60 m/s** | 0.76% | 7.90% | **0.35%** *(22× stiffer)* | **0.37%** *(21× stiffer)* |
| **180° Turnover Time** | 17.13 ms | 20.47 ms | **15.67 ms** *(1.3× faster)* | **14.88 ms** *(1.4× faster)* |
| **Pitch Damping Ratio ($\zeta$)** | 0.259 | 0.166 | **0.226** (+5%: 0.220) | **0.231** (+5%: 0.224) |
| **Cold-Gym (10°C) Smash Fatigue Life** | 50 smashes | 154 smashes *(548 @ 25°C)* | **12,160 smashes** *(18,032 @ 25°C)* | **25,000+ smashes** *(10°C & 25°C)* |
| **Frame-Mishit Survival Safety Factor** | 0.67 | 16.20 | **5.38** | **32.95** *(virtually indestructible)* |
| **Zero-Glue Snap-Joint Pull-Out SF** | 3.20 *(glued)* | 3.20 *(glued)* | **4.44** *(4 gothic-arch slots)* | **5.22** *(4 gothic-arch slots)* |
| **Post-Smash Recovery Time** | 12.12 ms | 20.04 ms | **13.98 ms** | **13.57 ms** |
| **String-Bed Feel ($e$ / Shore A)** | 0.60 / 82A | 0.60 / 82A | **0.56 / 86A** *(cork-like)* | **0.56 / 86A** *(cork-like)* |
| **All-In Unit Cost** | $3.60 | $2.20 (₹185) | **$0.158 (₹13.24) — 13.96× cheaper** | **$0.194 (₹16.25) — 11.37× cheaper** |
| **Print Time / Shuttle** | Molded | Molded | **20.7 min** *(4-up batch: 83 min)* | **24.5 min** *(4-up batch: 98 min)* |

### Which Edition Should You Print First?
- **Start with `deliverables/easy_print_petg/` (`v2_petg_conical_16r_champion`)** if you have a standard consumer FDM printer (Bambu A1 Mini / P1S / X1C, Prusa MK4/Mini, Ender-3 V3): prints effortlessly on a standard textured PEI sheet with common **TPU 98A + PETG**, costs **$0.158/shuttle (14× cheaper than Mavis 350)**, and prints in ~21 minutes.
- **Upgrade to `deliverables/flagship_pp_geodesic/` (`v2_pp_geod_16r_champion`)** if you are a hard smasher wanting near-indestructible club durability (**25,000+ smashes**, **33× mishit SF**, **130 m/s anti-buckling geodesic truss**). Apply clear polypropylene (PP) packing tape to your build plate for rock-solid PP skirt adhesion.

---

## Visual CAD & Multi-Physics Verification

### Easy-Print PETG + TPU 98A (`v2_petg_conical_16r_champion`)
![Easy-Print PETG CAD Views](deliverables/easy_print_petg/renders/v2_petg_conical_16r_champion_cad.png)
![Easy-Print PETG Physics Dashboard](deliverables/easy_print_petg/renders/v2_petg_conical_16r_champion_physics.png)

### Flagship PP Geodesic Truss + TPU 98A (`v2_pp_geod_16r_champion`)
![Flagship PP Geodesic CAD Views](deliverables/flagship_pp_geodesic/renders/v2_pp_geod_16r_champion_cad.png)
![Flagship PP Geodesic Physics Dashboard](deliverables/flagship_pp_geodesic/renders/v2_pp_geod_16r_champion_physics.png)

---

## IRL Testing Protocol & Real-World Issues to Expect

> **Read [IRL_TESTING.md](IRL_TESTING.md) before your first court test!** Because this project uses calibrated semi-empirical aerodynamics + aero-elastic FSI rather than full 3D transient wind-tunnel CFD, real-world testing is essential to close the sim-to-real gap.

### Quick Summary of IRL Court Tests (Full Step-by-Step in [IRL_TESTING.md](IRL_TESTING.md))
1. **Bench Mass & CG Check:** Verify **5.05–5.15 g** on a 0.01 g scale and balance point **25–27 mm** from nose tip (adjust TPU nose gyroid infill ±1–2% to dial exact weight).
2. **Official BWF Speed Test (A/B vs Yonex Mavis 350):** Full underhand clear from the back boundary line — should land **530–990 mm short** of the opposite back line with a steeper, feather-like drop angle.
3. **240 fps Phone Slow-Mo Flip & Spin Check:** Mark one rib with a Sharpie and film drives/net shots at 240 fps — verify 180° flip in **≤ 4.5 frames (≤ 18.8 ms)**, minimal post-flip wobble, and steady spin (~0.8–1.2 revs per 2 m).
4. **Simultaneous Vertical Drop Test:** Drop side-by-side with a Mavis 350 from 4–5 m to verify matched terminal velocity (~6.4–6.8 m/s) and stable vertical alignment.
5. **100-Smash + Frame-Mishit + 10°C Fridge Cold Test:** Play a full game + intentional frame clips + chill 30 min in a fridge before 20 hard smashes to check for stress whitening, Z-layer cracking, snap-collar creep, or permanent flare.

### Top Real-World Issues Builders May Encounter (and Fixes)
- **Sim-to-real drag offset (flying slightly too fast or slow):** Open vanes (`vane_chord_coverage ≈ 0.40`) may bleed more air in real turbulent wakes than modeled, or print stringing may add drag. Clean stringing wisps first; if it still flies long, nudge nose infill down 2–3% or raise `vane_chord_coverage` to `0.52–0.62` in `winner_spec.json` and regenerate STLs in 2 seconds.
- **Retraction stringing across 16 thin ribs:** Dry PETG/TPU 98A before printing, calibrate Pressure Advance + wipe on retract, and use **Sequential / Print-by-Object** if printing a 4-up batch.
- **Vanishing thin walls if `Arachne` is off:** Always set **Wall Generator = `Arachne`** and inspect the slicer preview layer-by-layer before printing so all 16 vanes and hoops slice continuously.
- **Bed-slinger top-rim wobble:** Slow outer wall/bridge speed to `15–20 mm/s` above `Z = 40 mm` with 100% fan.
- **PETG Z-layer snapping on hard racket-frame mishits:** Print PETG hot (`245–250°C`) with moderate fan (`40–60%`) on the lower stem (`Z < 35 mm`) for strong layer fusion — or switch to the **Flagship PP Geodesic** edition (6× higher frame-mishit survival).
- **PP bed adhesion:** Polypropylene will NOT stick to PEI — cover the bed with **clear PP packing tape** + 4–5 mm brim.
- **Snap-fit tolerance stack-up across printers:** Enable `0.15 mm` elephant-foot compensation; warm the female collar 10 s in 60°C hot water if tight, or tune nose **XY Contour Compensation ±0.05 mm**.
- **TPU nose dome stair-stepping on strings:** Enable **Variable Layer Height** (`0.10–0.12 mm`) on the top 4 mm of the TPU nose dome so it glides smoothly across 26–28 lb multifilament strings.

---

## Quick 3D Print & Snap-Assembly Guide

> **IMPORTANT:** Nose and skirt use different polymers and bed temperatures. **Always slice the separate single-material build plates** (1-up or 4-up batch `.3mf` files) — never mix TPU and PETG/PP on one plate.

1. **Slicer Settings (OrcaSlicer / Bambu Studio / PrusaSlicer 2.8+)**:
   - **Nozzle**: `0.40 mm` | **Layer Height**: `0.28 mm` | **Wall Generator**: **`Arachne`** *(critical for crisp single-wall aerodynamic vanes!)* | **Supports**: **NONE** (max overhang 41.0°; trailing vortex-trip lip ≤ 39.1°).
   - **Plate 1 — Nose (`*_nose_print_plate.3mf` or `*_batch4_plate.3mf`)**:
     - Material: **TPU 98A** (`230°C` nozzle / `50°C` textured PEI + thin glue stick as release agent).
     - Walls: `2 loops` | Top/Bottom shells: `4 / 3` | Infill: **Gyroid** (`15.5%` for PETG edition, `15.5%` for PP edition — check `slicer_print_profile.json` in each folder).
   - **Plate 2 — Skirt (`*_skirt_conical_print_plate.3mf` or `*_batch4_plate.3mf`)**:
     - Material: **PETG** (`240°C` / `75°C` PEI) or **PP** (`235°C` / `85°C` clear PP packing tape on bed).
     - Walls: `2 loops`, `100%` infill, `3 mm` outer brim, `100%` part cooling fan.
2. **Weigh & Dial-In**: Weigh your first printed nose + skirt on a 0.01 g scale (target **5.08–5.10 g**). If your filament density varies slightly, nudge nose gyroid infill by ±1–2% to center the BWF flight speed dead-on!
3. **Zero-Glue Snap Assembly**: Trim the 3 mm skirt brim cleanly, align the 4-slotted female snap-collar over the chamfered TPU 98A nose collar, and press firmly until the 360° undercut barb clicks flush into the groove. Go play!

---

## Running & Extending the AI Research Harness

### Repository Layout
```text
ai-shuttle/
├── shuttle_lab/                 # Deterministic Multi-Physics, CAD & Verification Lab
│   ├── materials.py             # FDM polymer database + Mavis 350 / AS-50 benchmarks
│   ├── schema.py                # Parametric ShuttleSpec across 4 architectural families
│   ├── physics_mass.py          # Axial mass, CG, and inertia tensor integrator
│   ├── physics_aero.py          # Coupled FSI buckling, spin, turnover ODE & 4-stroke flight
│   ├── physics_durability.py    # 240 N smash shell stress, 10C/25C fatigue & snap-lock mechanics
│   ├── economics.py             # Filament + waste + power + depreciation + print-time model
│   ├── cad_generator.py         # manifold3d/trimesh watertight STL & single-material 3MF builder
│   ├── render_shuttle.py        # 4-view 3D CAD + 4-panel physics dashboard renderer
│   └── evaluator.py             # 21 hard engineering & DFM admissibility gates
├── harness/                     # Multi-Agent Closed-Loop Research Orchestrator
│   ├── ledger.py                # Experiment ledger, MAP-Elites archive & exploit-lock protection
│   ├── optimizer.py             # Local Powell sizing refiner + unmasked all-7-param +/-5% audit
│   ├── cli.py                   # Agent & human CLI (eval, refine, status, audit, export-winner)
│   ├── workflow.py              # Full multi-round Antigravity run_workflow loop
│   └── v2_certify_workflow.py   # V2-hardened polish & forensic Red-Team certification workflow
├── tests/                       # Calibration & CAD watertightness test suite
├── experiments/                 # Full ledger.jsonl (635+ runs), critiques.jsonl & per-design JSONs
└── deliverables/
    ├── easy_print_petg/         # Ready-to-print Easy-PEI PETG + TPU 98A package
    └── flagship_pp_geodesic/    # Ready-to-print Flagship PP Geodesic + TPU 98A package
```

### CLI Commands
```bash
# Run calibration & watertight CAD verification tests
.venv/bin/pytest -q

# Inspect the full experiment leaderboard & MAP-Elites champions
.venv/bin/python -m harness.cli status

# Evaluate a custom ShuttleSpec JSON with full 3D CAD & renders
.venv/bin/python -m harness.cli eval --spec-file deliverables/easy_print_petg/winner_spec.json --export --render

# Run the unmasked all-7-parameter +/-5% FDM extrusion tolerance audit
.venv/bin/python -m harness.cli audit --design-id v2_petg_conical_16r_champion

# Locally optimize continuous dimensions around any logged design
.venv/bin/python -m harness.cli refine --design-id v2_petg_conical_16r_champion --new-id my_custom_v1 --budget 120

# Export complete STL, separate single-material 3MF plates, slicer profile & renders
.venv/bin/python -m harness.cli export-winner --design-id v2_petg_conical_16r_champion --out-dir deliverables/custom_out
```

To run another full autonomous multi-agent research campaign inside Antigravity, invoke `run_workflow` on `harness/workflow.py` (with optional `Args={"max_rounds": 5, "target_score": 92.0}`).
