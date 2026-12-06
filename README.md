# AI Shuttle Designer: V3 Full-Stack Digital Twin (3D OpenFOAM CFD + 3D FEA + PrusaSlicer G-Code)

![AI Shuttle Designer V3 Certified Family Studio Render](docs/renders/v3_family_studio_lineup.png)

An autonomous multi-agent engineering research harness that spins up competing AI architects, specialists, continuous optimizers, and an **Adversarial Red-Team Critic** in a closed loop until it designs, certifies, and exports a **3D-printable badminton shuttlecock** that beats the **Yonex Mavis 350** on **aerodynamics**, **durability**, and **≥ 10× lower cost**, verified across **five independent physics & manufacturing engines** before printing a single gram of plastic:

1. **6-Core ARM64 OpenFOAM `kOmegaSST` 3D Navier-Stokes CFD** (~440k cells directly on the exported `.stl`)
2. **Real PrusaSlicer 2.9.7 Arachne G-Code Toolpath Verification** (exact extruded mass, fused hoop layers, 16-sector continuity, Random Z-seam XY balance, real retraction count & print time)
3. **50k-Tetrahedron 3D Solid FEA (`scikit-fem`)** (240 N smash von Mises stress, 16-finger cantilever hand snap-assembly force & strain, 60 m/s 3D radial deflection, TPU nose dome oil-canning)
4. **21-Gate Coupled Aero-Elastic / 4-Stroke Flight / 10°C Cold-Gym Fatigue / Unit Economics Verifier**
5. **Unmasked All-7-Parameter ±5% Extrusion Tolerance Audit & Climate/Altitude Speed Codes** (Green / Blue / Red / 920 m High-Altitude)

---

## Why V3 Replaced V2 (How Real 3D OpenFOAM CFD + 3D FEA Caught Critical Blindspots)

In V2, our analytical drag curve rewarded sparse ~40%-covered vanes starting at `0.68`, and our 4-notch collar hid high assembly hoop tension. Running **real 3D OpenFOAM CFD, 3D FEA, and PrusaSlicer G-code** caught all three immediately:
- **OpenFOAM CFD caught the sparse-vane exploit:** V2 sparse-crown STLs dropped to $C_D = 0.248$ (PETG) and $0.334$ (PP) in real 3D airflow (vs. `0.580` for our Yonex Aerosensa 50 twin!), meaning they would have flown like darts IRL. Switching to **V3 dense overlapping feather crowns** lifted real 440k-cell OpenFOAM drag to **$C_D = 0.683$ (0.40 mm PP)**, **$0.696$ (0.40 mm PETG)**, and **$0.599$ (0.25 mm Precision PP, within 3% of Aerosensa 50!)** with **5–7× higher spin torque**!
- **3D FEA caught collar cracking during hand snap-assembly:** V2's short 2.2 mm relief notches took `815–1,190 N` (`4.2–4.5%` strain > PETG yield). Redesigning to **slender low-camber cantilever snap-fingers** slashed real 3D FEA thumb insertion force to **24.9 N (PP)** and **43.0 N (PETG)** at **0.46–0.48% strain** (6.5× below PETG yield) with **0.000 mm³ solid clash**.
- **PrusaSlicer 2.9.7 caught thin 1.6-layer hoops & exact gyroid nose mass:** V3 enforces `hoop_fused_layers >= 2.27` (3 fused layers at `0.20–0.22 mm` layer height), `Random` skirt seams (`0.02 mm` XY balance), and centers **actual PrusaSlicer extruded mass** at **5.07–5.31 g**.

---

## Certified V3 Ready-to-Print Shuttlecock Editions (`deliverables/`)

| Five-Engine Verification Metric | Yonex Aerosensa 50 *(Feather Ref)* | Yonex Mavis 350 *(Baseline to Beat)* | **V3 Flagship PP 0.40 mm** (`v3_pp04_champion`) | **V3 Easy-PEI PETG 0.40 mm** (`v3_petg04_champion`) | **V3 Precision PP 0.25 mm** (`v3_pp025_12_champion`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Hard Analytical + CAD Gates** | Benchmark | Benchmark | **21/21 PASS (84.08)** | 19/21 *(PETG density CG)* | 20/21 *(0.25mm time cost)* |
| **Materials (Zero Glue)** | Goose Feather + Cork | PA66 Nylon + Cork | **TPU 98A Nose + PP Skirt** | **TPU 98A Nose + PETG Skirt** | **TPU 98A Nose + PP (16-rib)** |
| **OpenFOAM 3D CFD $C_D$ (~440k cells)** | **`0.580`** *(473k cells)* | `~0.54` *(molded)* | **`0.683`** *(439k cells, PASS)* | **`0.696`** *(437k cells, PASS)* | **`0.599`** *(460k cells, AS-50 match!)* |
| **OpenFOAM 3D Spin Torque $M_z$** | **`0.00422 N·m`** | `~0.0020 N·m` | **`0.00521 N·m`** *(PASS)* | **`0.00527 N·m`** *(PASS)* | **`0.00385 N·m`** *(PASS)* |
| **PrusaSlicer 2.9.7 Real Mass** | 5.16 g | 5.27 g | **`5.071 g`** *(PASS, 2.32 hoopL)* | **`5.306 g`** *(PASS, 2.27 hoopL)* | **`5.112 g`** *(PASS, 2.50 hoopL)* |
| **3D FEA Smash SF / Snap Force** | Ref | Ref | **`2.87 SF` / `24.9 N` (`0.46%` ε)** | **`2.99 SF` / `43.0 N` (`0.48%` ε)** | **`2.95 SF` / `30.5 N` (`0.60%` ε)** |
| **3D FEA 60 m/s Shrink / Nose Dome** | 0.76% / Cork | 7.90% / Cork | **`0.07%` / `1.18 mm`** *(PASS)* | **`0.07%` / `1.00 mm`** *(PASS)* | **`0.04%` / `2.66 mm`** *(PASS)* |
| **BWF Speed Clear / RMSE vs AS-50** | 12.73 m / 0.00 m | 14.43 m / 0.67 m | **12.645 m / `3.29 cm`** | **12.644 m / `3.33 cm`** | **12.687 m / `1.83 cm`** |
| **Buckling Speed / Flip / Damping** | 108 m/s / 17.2 ms / 0.257 | 50 m/s / 21.2 ms / 0.159 | **117.5 m/s / 18.4 ms / 0.220** | **99.0 m/s / 20.1 ms / 0.146** | **101.7 m/s / 17.5 ms / 0.227** |
| **Cold-Gym (10°C) Smash Fatigue** | 50 smashes | 154 *(548 @ 25°C)* | **25,000+ smashes** *(26.6× mishit)* | **3,976 smashes** *(4.5× mishit)* | **25,000+ smashes** *(22.1× mishit)* |
| **All-In Unit Cost (incl. real print time)** | \$3.60 | \$2.20 (₹185) | **\$0.219 (₹18.40), 10.04× cheaper** | **\$0.171 (₹14.37), 12.86× cheaper** | \$0.265 (₹22.22), 8.32× cheaper |

> **Honest engineering note on Single-Spool TPU 98A & `+5%` Cost:** We also evaluated a **Single-Spool 2-Piece TPU 98A** track (`v3_tpu98_geod16_5h_bal`, zero second spool): it passed PrusaSlicer (`5.336 g`), 3D FEA (`2.49 SF`, `2.2 N` snap), and OpenFOAM CFD ($C_D = 0.654$), proving printability, but TPU 98A's higher density (`1.22 g/cm³`) and lower modulus (`115 MPa`) prevent it from beating Mavis 350 on flip/damping/recovery. On `v3_pp04_champion`, every mass/aero/FEA/durability check passes at both `-5%` and `+5%` unmasked tolerances, while `+5%` extra plastic nudges unit cost from `$0.219` (`10.04×` vs `$2.20`) to `$0.232` (`9.5×` vs `$2.20`, still `13×` cheaper than US/EU `$3.00` retail).

---

## High-Fidelity Studio PBR Renders & Multi-Physics Verification

All 3D renders below are physically-based (PBR + SSAO) studio renders generated directly from the exact exported watertight `.stl` meshes via [shuttle_lab/render_studio.py](shuttle_lab/render_studio.py) (zero AI hallucination).

### 1. V3 Flagship 0.40 mm Dense-Crown PP (`deliverables/v3_flagship_pp_04mm/`)
![V3 Flagship PP Studio Quad Inspection](docs/renders/v3_pp04_studio_quad.png)
![V3 Flagship PP Studio Hero](docs/renders/v3_pp04_studio_hero.png)
![V3 Flagship PP Physics Dashboard](deliverables/v3_flagship_pp_04mm/renders/v3_pp04_champion_physics.png)

### 2. V3 Easy-PEI 0.40 mm Dense-Crown PETG (`deliverables/v3_easy_petg_04mm/`)
![V3 Easy-PEI PETG Studio Quad Inspection](docs/renders/v3_petg04_studio_quad.png)
![V3 Easy-PEI PETG Physics Dashboard](deliverables/v3_easy_petg_04mm/renders/v3_petg04_champion_physics.png)

### 3. V3 Precision 0.25 mm Ultra-Feather PP (`deliverables/v3_precision_pp_025mm/`, OpenFOAM $C_D = 0.599$ AS-50 Match)
![V3 Precision 0.25mm PP Studio Quad Inspection](docs/renders/v3_pp025_studio_quad.png)

---

## Climate & Altitude Speed Codes (Green / Blue / Red / 920 m Altitude)

Every deliverable folder includes `speed_codes_green_blue_red.json` tuned so BWF clear lands dead-center (`12.61–12.73 m`) for your gym temperature or elevation:

| Speed Code / Environment | Air Density $\rho$ | `v3_pp04_champion` TPU Infill / Tip Dia | `v3_petg04_champion` TPU Infill / Tip Dia | BWF Clear |
| :--- | :---: | :---: | :---: | :---: |
| **Green (Slow / Hot 28°C Sea-Level)** | 1.168 kg/m³ | `8.0%` gyroid / `59.25 mm` | `8.0%` gyroid / `61.06 mm` | 12.66 m (PASS) |
| **Blue (Medium / 20°C Standard)** | 1.204 kg/m³ | **`9.3%` gyroid / `58.92 mm`** *(default STL)* | **`8.0%` gyroid / `60.02 mm`** *(default STL)* | **12.64 m (PASS)** |
| **Red (Fast / Cold 10°C Sea-Level)** | 1.247 kg/m³ | `11.7%` gyroid / `58.92 mm` *(same skirt!)* | `10.6%` gyroid / `60.02 mm` *(same skirt!)* | 12.62 m (PASS) |
| **High-Altitude (~920 m e.g. Bengaluru / Denver)** | 1.095 kg/m³ | `8.0%` gyroid / `61.27 mm` | `8.0%` gyroid / `63.30 mm` | 12.73 m (PASS) |

---

## Hardware Needed, Snap-Fit Assembly & IRL Testing

> **New to printing these?** Start with:
> - **[HARDWARE_AND_ASSEMBLY.md](HARDWARE_AND_ASSEMBLY.md)**: Complete verified hardware & filament shopping links, bench flatlay overview, 3-step zero-glue snap-assembly guide, and pull-test verification.
> - **[IRL_TESTING.md](IRL_TESTING.md)**: 6 reproducible court & 240 fps slow-mo tests plus real-world troubleshooting tips.

![Complete 3D-Printing Hardware Kit](docs/renders/hardware_kit_overview.jpg)
![3-Step Exact-STL Cantilever Snap-Fit Assembly Guide](docs/renders/v3_snap_assembly_guide.png)

> Always slice the **separate single-material `.3mf` plates** (1-up or 4-up batch; all fit a 180×180 mm mini bed).

1. **Slicer Settings (OrcaSlicer / Bambu Studio / PrusaSlicer 2.8+):**
   - Nozzle: `0.40 mm` | Layer height: `0.22 mm` | Wall generator: **`Arachne`** *(mandatory so 0.34 mm single-wall vanes slice cleanly!)* | Supports: **NONE**.
   - **Skirt Z-Seam:** Set **`Seam Position = Random`** so seam mass never creates a hook/corkscrew flight bias!
   - **Elephant Foot Compensation:** `0.15 mm`.
   - **TPU Nose Dome:** Enable **Variable Layer Height (`0.10–0.12 mm`)** on the top 4 mm of the rounded dome crown for smooth multifilament string slide.
2. **Plate 1: Nose (`*_nose_print_plate.3mf` or `*_batch4_plate.3mf`):**
   - Material: **TPU 98A** (`230°C` / `50°C` textured PEI + light glue stick release), `2 walls`, `4 top / 3 bottom shells`, **Gyroid infill** per speed-code table above (`9.3%` Blue default on PP edition, `8.0%` on PETG edition).
3. **Plate 2: Skirt (`*_skirt_conical_print_plate.3mf` or `*_batch4_plate.3mf`):**
   - **PP Edition:** `235°C` / `85°C` on **clear polypropylene packing tape** (3M Scotch shipping tape applied smoothly to bed), `4 mm outer brim`, `2 walls`, `100% infill`.
   - **PETG Edition:** `245–250°C` / `75°C` standard textured PEI (dry filament first!), `3 mm outer brim`, `40–60%` fan on lower stems (`Z < 32 mm`) for max Z-layer fusion, `100%` fan on upper crown/hoops.
4. **Tool-Free Snap Assembly & Weight Verification:**
   - Trim skirt brim cleanly and click the 10–16 compliant cantilever snap-fingers straight over the chamfered TPU 98A nose collar (`~25–43 N` thumb press, zero glue!).
   - Verify assembled weight on a `0.01 g` scale (`5.05–5.15 g` Blue default) and run the 6 court tests in [IRL_TESTING.md](IRL_TESTING.md).

---

## Running & Extending the V3 Harness

### Repository Layout
```text
ai-shuttle/
├── shuttle_lab/                 # Deterministic Five-Engine Physics, CAD & Verification Lab
│   ├── materials.py             # FDM polymer database + Mavis 350 / AS-50 benchmarks
│   ├── schema.py                # Parametric ShuttleSpec across 4 architectural families
│   ├── physics_mass.py          # Axial mass, CG, and inertia tensor integrator
│   ├── physics_aero.py          # OpenFOAM-calibrated aero-elastic FSI, spin, turnover & 4-stroke flight
│   ├── physics_durability.py    # 240 N smash shell stress, 10C/25C fatigue & snap-lock mechanics
│   ├── economics.py             # PrusaSlicer-retraction-calibrated unit cost & print time
│   ├── cad_generator.py         # manifold3d watertight STL + separate 1-up/4-up 3MF builder
│   ├── slicer_verify.py         # Real headless PrusaSlicer 2.9.7 Arachne G-code parser & auditor
│   ├── fea_3d.py                # Real 50k-tet 3D Solid FEA (scikit-fem) across 4 load cases
│   ├── cfd_openfoam.py          # Real 6-core ARM64 OpenFOAM k-omega SST 3D RANS wind tunnel
│   ├── render_shuttle.py        # Full-triangle 3D CAD + 4-panel physics dashboard renderer
│   └── evaluator.py             # 21 hard engineering & DFM admissibility gates
├── harness/                     # Autonomous Multi-Agent Closed-Loop Research Orchestrator
│   ├── ledger.py                # Experiment ledger (690+ runs), MAP-Elites & exploit-lock protection
│   ├── optimizer.py             # Local Powell sizing refiner + unmasked all-7-param +/-5% audit
│   ├── cli.py                   # Agent & human CLI (eval, refine, verify-v3 --cfd, audit, export-winner)
│   ├── workflow.py              # General multi-round Antigravity run_workflow loop
│   ├── v3_campaign_workflow.py  # 4-track V3 dense-crown + OpenFOAM + 3D FEA + PrusaSlicer campaign
│   └── v3_finalize_workflow.py  # V3 polish, CFD certification & Red-Team sign-off workflow
├── tests/                       # Calibration & watertight CAD test suite
├── experiments/                 # Full ledger.jsonl & critiques.jsonl from all 690+ evaluations
└── deliverables/
    ├── v3_flagship_pp_04mm/     # Primary V3 0.40mm PP + TPU 98A certified package
    ├── v3_easy_petg_04mm/       # Easy-PEI V3 0.40mm PETG + TPU 98A certified package
    └── v3_precision_pp_025mm/   # Enthusiast 0.25mm ultra-feather PP + TPU 98A package
```

### CLI Commands
```bash
# Run calibration & watertight CAD tests
.venv/bin/pytest -q

# Full V3 Five-Engine Verification (21 gates + +/-5% audit + PrusaSlicer G-code + 3D FEA + 6-core OpenFOAM CFD!)
.venv/bin/python -m harness.cli verify-v3 --design-id v3_pp04_champion --cfd

# Fast V3 verification without Docker OpenFOAM (~12s: 21 gates + PrusaSlicer + 3D FEA)
.venv/bin/python -m harness.cli verify-v3 --design-id v3_pp04_champion

# Evaluate a custom IRL-tuned ShuttleSpec JSON and export STL + separate 3MF plates
.venv/bin/python -m harness.cli eval --spec-file deliverables/v3_flagship_pp_04mm/winner_spec.json --export --render
```
