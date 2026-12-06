# AI Shuttle Designer: V3 Full-Stack Digital Twin (3D OpenFOAM CFD + 3D FEA + PrusaSlicer G-Code)

![AI Shuttle Designer V3 Certified Family Studio Render](docs/renders/v3_family_studio_lineup.png)

An autonomous multi-agent engineering research harness that spins up competing AI architects, specialists, continuous optimizers, and an **Adversarial Red-Team Critic** in a closed loop until it designs, certifies, and exports a **3D-printable badminton shuttlecock** that beats the **Yonex Mavis 350** on **aerodynamics**, **durability**, and **≥ 10× lower cost**, verified across **five independent physics & manufacturing engines** before printing a single gram of plastic:

1. **6-Core ARM64 OpenFOAM `kOmegaSST` 3D Navier-Stokes CFD** (~440k cells directly on the exported `.stl`)
2. **Real PrusaSlicer 2.9.7 Arachne G-Code Toolpath Verification** (exact extruded mass, fused hoop layers, 16-sector continuity, Random Z-seam XY balance, real retraction count & print time)
3. **50k-Tetrahedron 3D Solid FEA (`scikit-fem`)** (240 N smash von Mises stress, 16-finger cantilever hand snap-assembly force & strain, 60 m/s 3D radial deflection, TPU nose dome oil-canning)
4. **21-Gate Coupled Aero-Elastic / 4-Stroke Flight / 10°C Cold-Gym Fatigue / Unit Economics Verifier**
5. **Unmasked All-7-Parameter ±5% Extrusion Tolerance Audit & Climate/Altitude Speed Codes** (Green / Blue / Red / 920 m High-Altitude)

> **Documentation & Guides:**
> - **[Full Technical Whitepaper (PDF)](docs/paper/ai_shuttle_whitepaper.pdf)** ([LaTeX Source](docs/paper/ai_shuttle_whitepaper.tex)): First-principles aero-elastic intuitions, governing equations, five-engine verification scorecard, honest V4 roadmap, and 14 FAQs.
> - **[Hardware & Snap-Assembly Manual](HARDWARE_AND_ASSEMBLY.md)**: Verified printer/filament shopping links, bench kit overview, 3-step zero-glue snap assembly, and pull-test verification.
> - **[IRL Court Testing Guide](IRL_TESTING.md)**: 6 reproducible on-court & 240 fps slow-mo tests plus real-world troubleshooting.

---

## First-Principles Intuitions: Why This Works Better Than Existing Alternatives

Every existing badminton shuttlecock paradigm hits a specific physical wall. Understanding those three failure mechanisms explains why our V3 architecture simultaneously outperforms synthetic nylon on flight, durability, and cost.

### 1. Why Natural Goose Feather (Yonex Aerosensa 50) Flies Beautifully Yet Dies in 15 Minutes
Tournament feather shuttles (~\$3.60 each) achieve iconic flight through three physical traits:
- **Forward Center of Gravity:** ~60% of the 5.0 g mass sits in the dense Portuguese cork base while 16 hollow keratin shafts weigh only ~2.0 g, creating a large static stability margin (`x_CP - x_CG`) that flips the shuttle 180° in ~17 ms with strong pitch damping (`ζ ≈ 0.25`).
- **Rigid Bluff-Cup Drag (`C_D ≈ 0.58–0.61`):** Keratin is remarkably stiff (`E ≈ 3,200 MPa`), so even in a 70 m/s jump smash the skirt shrinks by `< 1%` and never buckles, keeping `C_D(U)` flat and creating the steep ~80° "aerodynamic wall" drop.
- **Steady Autorotation:** Sixteen angled feather barbs spin at ~380 RPM at 15 m/s, adding gyroscopic stability and outward centrifugal stiffening.
- **The fatal flaw:** Keratin is brittle (`ε_break ≈ 4%`). A single off-center racket-frame mishit snaps shafts cleanly, limiting real rallies to 50–90 smashes per \$3.60 birdie.

### 2. Why Injection-Molded Nylon (Yonex Mavis 350) Compromises Flight & Cracks When Cold
The Yonex Mavis 350 (\$2.20–\$3.30 retail) replaces feathers with a PA66 nylon skirt glued to cork, surviving 4–6× longer than feather but introducing four documented weaknesses:
- **High-Speed Skirt Compression & Buckling (~50–58 m/s):** Thin molded PA66 ribs (`~0.68 mm`, `E ≈ 950 MPa`) lack a stiff trailing rim hoop. Above ~51 m/s, radial air pressure collapses the skirt by 8–14% into asymmetric oval/square modes, distorting `C_D(U)` by `> 9%` and causing clears to sail past the back line relative to feather.
- **Sluggish Turnover & Wobble:** Lower vane cant produces weaker spin torque, and flexible skirt lag slows 180° flip to ~21 ms while cutting pitch damping to `ζ ≈ 0.16`, creating visible fishtailing on drives and net tumbles.
- **Cold-Gym Embrittlement:** PA66 nylon stiffens dramatically in cold winter gyms (10°C), dropping fatigue life to ~150 smashes as thin stems crack near the glue band.
- **Manufacturing Overhead:** Multi-cavity injection molds, natural cork sourcing, manual adhesive assembly, and sports-retail distribution lock pricing at \$2.20–\$3.30 per shuttle.

### 3. Why Previous 3D-Printed Shuttles (Monolithic TPU) Fail on Court
Hobbyist single-piece 3D-printed TPU 95A shuttles hit the **Mass-Stiffness Paradox**:
- Standard TPU 95A is dense (`1.21 g/cm³`) and soft (`E ≈ 45 MPa`). Printing a full-size shuttle at 0.40 mm nozzle width typically produces a 7.5–11 g projectile that drops like a rock and feels rubbery off the strings.
- Thinning the walls to hit 5.1 g makes soft TPU fold inward below 35 m/s.

### The Core V3 Breakthrough: Decoupling Nose, Structural Skeleton & Drag Crown
Instead of forcing one polymer to act as cushion, structural truss, and feather-light cup at once, our autonomous harness converged on a **decoupled two-polymer snap-lock architecture** printed support-free on any 180×180 mm desktop printer:
1. **Tuned Cellular Gyroid Nose (TPU 98A, 9.3% Gyroid Infill):** Replaces cork with a hollow 2-wall TPU 98A hemisphere filled with 9.3% gyroid cellular lattice, independently dialing exact mass (~3.0 g for forward CG), cork-matched bounce (`e = 0.56`, felt hardness ~86A, gentle on 28 lb strings), and 240 N dome stiffness (`1.18 mm` deflection in 3D FEA, zero oil-canning).
2. **Deep Blade-Ribbed, Tri-Hooped Polypropylene Crown (PP, `0.90 g/cm³`):** Because bending stiffness scales with the *cube* of radial rib depth (`I = w d³ / 12`), pairing ultra-light PP (21% lighter than PA66 nylon, 26% lighter than TPU) with deep 1.15 mm radial blade ribs and three fused anti-buckling hoops raises buckling speed from Mavis 350's **51 m/s** to **117.5 m/s** and cuts 60 m/s radial contraction from **7.9%** down to **0.07%** (verified in 3D FEA).
3. **Dense Overlapping 0.34 mm Arachne Vanes (17° Cant):** Modern Arachne variable-width slicing prints crisp 0.34 mm single-wall blades on a standard 0.40 mm nozzle. Ten broad overlapping canted blades create a genuine bluff cup (439k-cell OpenFOAM $C_D = 0.683$, spin torque `0.00521 N·m`, 2.5× stronger than Mavis 350) whose centrifugal spin actively resists collapse.
4. **Living-Hinge Cold-Gym Fatigue Immunity:** Polypropylene is the industrial gold standard for living hinges surviving hundreds of thousands of flex cycles and stays ductile at 10°C. With 4.0 mm root fillets, fatigue life reaches **25,000+ smashes** at both 25°C and 10°C with a **26.6×** frame-mishit survival factor.
5. **Zero-Glue 10-Finger Cantilever Snap-Lock:** Ten slender low-camber snap-fingers click over a 42° recessed undercut on the TPU nose at **24.9 N** thumb pressure (`0.46%` peak strain in 3D FEA) while resisting 96 N smash inertial pull-out with a **3.23×** safety factor, and skirts are hot-swappable onto reusable noses.
6. **10×–13× Lower Economics:** 5.1 g of commodity filament (\$0.11–\$0.13) plus brim waste, electricity, and printer amortization totals **\$0.219** (PP, 10.04× cheaper than Mavis 350's \$2.20 floor) or **\$0.171** (PETG, 12.86× cheaper).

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

## Frequently Asked Questions (FAQ)

1. **Is this shuttlecock legal for official BWF tournaments?**
   No. BWF tournament rules mandate natural goose or duck feathers for official international play. Our V3 designs comply with BWF Regulation 4 dimensional, weight (`4.74–5.50 g`), and speed-test (`530–990 mm` short of the back boundary line) standards for club play, coaching, and recreational matches, directly targeting the synthetic Yonex Mavis 350 market.

2. **Why not just 3D print the entire shuttlecock in one piece out of TPU?**
   We evaluated 19 monolithic TPU/PEBA/LW-TPU designs in Round 1 and a dedicated single-spool 2-piece TPU 98A track in V3. Because TPU 98A is both dense (`1.22 g/cm³`) and flexible (`115 MPa` vs. PP's `1,150 MPa`), a skirt stiff enough not to buckle consumes `> 3 g` of TPU, starving the nose of mass, shifting CG rearward, and degrading flip time and pitch damping. Separating a compliant TPU 98A nose from a stiff, ultra-light PP skirt breaks this physics bottleneck.

3. **How can a 3D-printed shuttle really be 10× to 13× cheaper than a Yonex Mavis 350?**
   A Yonex Mavis 350 retails for \$2.20–\$3.30 per birdie (₹170–240 in India) due to multi-cavity injection-mold amortization, Portuguese cork sourcing, manual assembly, branding, and retail margins. Our shuttle uses `5.1 g` of commodity 1.75 mm filament (\$0.11–\$0.13), 8% brim/purge waste (\$0.01), ~0.11 kWh electricity (\$0.01–\$0.02), and consumer printer depreciation (\$0.04–\$0.06 at \$0.10/hr), totaling **\$0.219** (PP, 10.04× cheaper) or **\$0.171** (PETG, 12.86× cheaper). One \$25–\$28 spool prints roughly 200 shuttles.

4. **Do I need a multi-material printer (like a Bambu AMS) since the nose and skirt use different filaments?**
   No. Every deliverable folder ships **separate single-material 1-up and 4-up `.3mf` build plates**. Print 4 TPU noses on Plate 1, swap spools manually, print 4 PP or PETG skirts on Plate 2, and snap them together in 5 seconds.

5. **Once snapped together, do the nose and skirt actually stay stuck during a 300 km/h smash without glue?**
   Yes, when printed within normal `±0.10 mm` XY accuracy. Peak racket impact drives the nose *into* the skirt collar; on rebound and mishits, the 360° recessed undercut barb provides a **3.23× (PP)** and **2.62× (PETG)** safety factor against the ~96 N inertial pull-out load. Always run a 5-second hand tug-and-twist test on your first print: if your printer under-extruded and the click feels loose, nudge nose XY contour compensation by `+0.05–0.10 mm` or add 4 pinpoint drops of flexible adhesive (Shoe Goo / E6000 / flexible gel CA) inside the groove.

6. **Which of the three V3 editions should I print first?**
   If you have (or can grab) PP filament + clear PP packing tape, start with **`v3_flagship_pp_04mm`** (passes all 21/21 gates, 25,000+ smashes, 24.9 N thumb snap, 117.5 m/s buckling). If you want the cheapest, easiest print on a standard textured PEI plate with filament you likely already own, print **`v3_easy_petg_04mm`** (\$0.171, 12.86× cheaper). If you have a \$10 `0.25 mm` nozzle and want the closest OpenFOAM aerodynamic match to an Aerosensa 50 ($C_D = 0.599$, `1.83 cm` RMSE), try **`v3_precision_pp_025mm`**.

7. **Can I substitute standard TPU 95A or PLA instead of TPU 98A / PP?**
   **TPU 95A for the nose:** Yes. Raise nose gyroid infill by `+2–3%` to restore crisp cork-like bounce (`e ≈ 0.56`) while keeping assembled weight near `5.10 g`. **PLA for the skirt:** Not recommended for real games. PLA is brittle under high-strain-rate smashes and shatters on frame mishits, though it works fine for a quick visual fit-check prototype.

8. **Why does Polypropylene (PP) require clear packing tape on the print bed?**
   PP is chemically nonpolar and barely sticks to textured PEI, glass, or standard glue stick. Clear shipping tape (such as 3M Scotch Heavy Duty Packaging Tape) is made of oriented polypropylene film; heated to 80–85°C, molten PP welds thermally to the tape with rock-solid adhesion and zero warping.

9. **Will a 3D-printed TPU nose fray or snap high-tension badminton strings (26–30 lb)?**
   Our TPU 98A 9.3% gyroid nose has an effective felt hardness of ~86A (close to natural cork's ~82A) and compresses smoothly by `1.18 mm` under 240 N with no hard edges. Enable **Variable Layer Height (`0.10–0.12 mm`)** on the top 4 mm of the nose dome so the crown prints glassy-smooth with zero stair-stepping against thin multifilament strings (like Yonex BG66 Ultimax).

10. **What does it sound and feel like off the racket compared to cork?**
    TPU 98A at 9–15% gyroid infill delivers a crisp, springy rebound (`e ≈ 0.56` vs. cork's `0.60`), with a slightly deeper acoustic "thump" than leather-wrapped Portuguese cork's sharp "crack." Wrapping a tiny `0.15 g` strip of smooth matte PU/electrical tape over the dome crown further sharpens slide and acoustic snap if desired (lower nose infill by 1–2% to compensate).

11. **Has this been physically flight-tested in a wind tunnel yet, or only digitally simulated?**
    All results so far are **digital verification** (440k-cell OpenFOAM 3D RANS CFD, 50k-tet 3D FEA, and real PrusaSlicer 2.9.7 G-code), calibrated against published wind-tunnel datasets for Yonex Aerosensa 50 and Mavis 350. Real physical court testing is the essential next milestone; [IRL_TESTING.md](IRL_TESTING.md) documents a 6-test court protocol and a 1-command CLI loop so anyone can calibrate V4 STLs from real court measurements.

12. **What if my first print flies slightly too fast or too slow in my local gym?**
    Check `speed_codes_green_blue_red.json` inside each deliverable folder. First clean off any fine retraction stringing wisps (stringing adds large phantom drag). If it still flies short, raise nose gyroid infill by `+2%`; if it flies long (common at high altitude like Bengaluru/Denver or hot humid gyms), drop nose infill to `8%` or scale skirt XY by `102–103%` (widening the tip diameter by ~1.5 mm).

13. **Why did V3 switch from 16 sparse ribs (V2) to 10 broad overlapping blades on the 0.40 mm nozzle?**
    Real OpenFOAM CFD proved that 16 thin ribs with sparse 40% vanes let air blow straight through (`C_D = 0.248`). Packing full 90–96% overlapping vanes onto a 0.40 mm nozzle adds mass; using 10 deeper, wider blade-ribs (`1.28 × 1.15 mm`) saves ~0.4 g of redundant stem mass, cuts retractions by 38%, holds 3D FEA smash safety factor at `2.87`, and lets all 10 broad overlapping blades hit high bluff drag (`C_D = 0.683`) inside the strict 5.1 g BWF weight cap. (On a finer `0.25 mm` nozzle, all 16 classic ribs fit comfortably at `5.11 g`.)

14. **Can I reuse the TPU nose if a skirt eventually wears out or breaks?**
    Yes. Because the snap-lock uses zero glue, you can gently flex the cantilever fingers open, remove a worn skirt, and click a fresh \$0.08–\$0.11 skirt onto the same intact TPU nose in seconds.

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
