# IRL Testing Protocol & Real-World Troubleshooting Guide

> **What V3 verified digitally vs. what still requires a real court:** Our V3 release is verified across **five real digital engines**: 440k-cell 3D OpenFOAM $k\text{-}\omega$ SST CFD ($C_D = 0.683\text{–}0.696$, $M_z = 0.0052\text{ N}\cdot\text{m}$), real PrusaSlicer 2.9.7 Arachne G-code (`5.07–5.31 g`, `2.3+` fused hoop layers), 50k-tetrahedron 3D solid FEA (`25–43 N` cantilever hand snap-in, `2.9×` 3D smash SF, `1.0–1.2 mm` dome compression), and unmasked ±5% extrusion audits. Still, **steady RANS CFD + static FEA cannot replace live transient 3D FSI, real Z-layer polymer weld quality on your specific spool, or real string-bed feel**. Use these 6 court tests against a fresh **Yonex Mavis 350** and/or **Yonex Aerosensa 50** to close the final sim-to-real loop!

---

## Part 1: How to Test This Shuttlecock IRL (6 Reproducible Tests)

Print at least **2 shuttles** from `deliverables/v3_flagship_pp_04mm/` (best overall, 21/21 gates) or `deliverables/v3_easy_petg_04mm/` (easiest PEI print, \$0.17/shuttle), plus bring **1 fresh Yonex Mavis 350** (and ideally **1 fresh Yonex Aerosensa 50** feather shuttle) as your physical A/B controls.

### Test 1: Bench Mass, Split Weight & CG Balance Check (2 min)
- **Equipment:** `0.01 g` kitchen/jeweler scale + ruler/knife edge.
- **Target:**
  - Nose mass: **2.85–3.15 g**
  - Skirt mass: **1.95–2.25 g**
  - Total assembled mass: **4.85–5.30 g** *(ideal 5.08–5.10 g; BWF legal: 4.74–5.50 g)*
  - Balance point (Center of Gravity): Rest the assembled shuttle horizontally on a thin ruler edge. It should balance **25–27 mm from the rounded nose tip** (~31–33% of total length).
- **Quick fix before hitting the court:** If total weight is off by >0.15 g because your filament spool has different density or extrusion flow, adjust **TPU nose gyroid infill by ±1–2%** (~0.08 g per 1% infill) and reprint only the 6-minute nose!

### Test 2: Official BWF Speed Test (Court Back-to-Back Underhand Clear)
- **Protocol (BWF Law 3):** Stand at the back boundary line. Strike the shuttle with a full underhand stroke from below waist height, upward and parallel to the sideline, right after doing the exact same swing with a fresh **Yonex Mavis 350** (same player, 5 reps each, discard mishits).
- **Pass criteria:**
  - Lands **530 mm to 990 mm short** of the opposite back boundary line (between the doubles long service line and the back boundary line, i.e., **12.41 m to 12.87 m**).
  - **Drop angle check (visual / phone side video):** Compare the final 2 meters of descent against Mavis 350. It should drop at least as steeply (no excessive "floating/sailing" past the back line).

### Test 3: 240 fps Smartphone Slow-Motion Turnover, Wobble & Spin Check
- **Equipment:** Any modern iPhone/Android set to **240 fps Slow-Mo**, tripod or partner filming perpendicular to a dark gym wall.
- **Prep:** Draw a bold black/red Sharpie stripe along **one single rib** so spin revolutions are easy to count.
- **Protocol:** Hit 5 firm flat drives (~25–35 m/s) and 5 tumbling net shots across the camera frame.
- **What to measure frame-by-frame:**
  1. **180° Turnover time:** Count frames from racket contact until the nose first points straight into the flight direction. Target: **≤ 4.5 frames at 240 fps (≤ 18.8 ms)**, compared side-by-side against Mavis 350 (~5 frames / ~21 ms).
  2. **Post-flip wobble (pitch damping):** Watch whether oscillation damps out within 1–2 cycles or fishtails down the court.
  3. **Autorotation spin:** Count full revolutions of the Sharpie rib over a 2-meter travel span. Target: **~0.8–1.2 revolutions per 2 m** (~350–550 RPM at mid-rally speeds), spinning cleanly in one consistent direction without stalling.

### Test 4: Side-by-Side Vertical Free-Fall Terminal Velocity Test
- **Protocol:** Hold the 3D-printed shuttle and a fresh Yonex Mavis 350 at the exact same height (3.5–5.0 m, e.g., balcony or ladder) nose-down (or skirt-down to test passive flip!) and release simultaneously while recording video.
- **Pass criteria:**
  - Nose-down drop: Both should hit the floor within ~0.05 s of each other (terminal speed ~6.4–6.8 m/s). If ours hits way earlier, real drag ($C_D$) is too low (see Issue #1 below!).
  - Skirt-down drop: Should flip nose-down cleanly within the first ~0.6 m and descend straight vertically without spiraling off-axis.

### Test 5: Smash Survival, Frame-Mishit & Cold-Gym Torture Test
- **Protocol:**
  1. **100-Smash Rally Stress:** Play 1 full 21-point singles/doubles game + 50 consecutive full-power jump smashes. Inspect collar root fillets, snap joint, and upper hoop ring under bright light for:
     - Stress whitening (milky lines in PETG/PP)
     - Z-layer crack initiation along ribs
     - Snap-collar micro-slippage or loosening
     - Permanent outward flaring (measure tip diameter before vs after with calipers; target <1.5% / <1.0 mm growth).
  2. **Deliberate Mishit Test:** Intentionally clip the skirt edge 10 times with the racket string edge / frame at medium-hard swing speed. Check if PETG ribs snap vs PP geodesic ribs flexing and springing back.
  3. **Cold-Gym Simulation (10°C Fridge Test):** Put the shuttle in a kitchen refrigerator (~4–10°C) for 30 minutes, take it straight out, and immediately hit 20 hard smashes. Traditional PA66 nylon (Mavis 350) often cracks rapidly when cold; verify whether PETG or PP stays intact.

### Test 6: Acoustic & String-Bed Safety Check
- **Protocol:** Rally for 10 minutes with a mid-to-high tension racket (24–28 lb multifilament string like BG66 Ultimax / Aerobite).
- **Check:**
  - Sound: Crisp *pop* vs dull rubbery *thud*.
  - Feel: Not jarring/rock-hard on the wrist or elbow.
  - Strings: Inspect string intersections in the sweet spot for unusual fraying or melted polymer transfer from the TPU 98A dome.

---

## Part 2: Real-World Issues People WILL Run Into IRL (and Exact Fixes)

Below are the **8 most likely physical failure modes and sim-to-real discrepancies**, documented upfront so builders don't waste filament or blame their printer.

### 1. Real-World Flight Speed Calibration (Higher Drag vs. Fast Air / Altitude)
- **What may happen:** Our V3 dense-crown blades (`96%` coverage) achieved **real 440k-cell OpenFOAM $C_D = 0.683\text{–}0.696$** (higher bluff drag than Aerosensa 50's `0.580`, compensated by a compact `58.9–60.0 mm` tip diameter so $C_D \cdot S$ matches feather!). Depending on your local gym temperature, altitude (e.g., Bengaluru's 920 m elevation has ~10% lower air density!), or tiny retraction wisps adding extra drag, your first prototype may land `0.3–0.8 m` short or long of the BWF zone.
- **How to fix immediately:**
  - Check `speed_codes_green_blue_red.json` in your deliverable folder!
  - **If it flies slightly short/slow:** Increase TPU nose gyroid infill by **`+2–3%`** (adds ~0.18 g forward weight, speeding it up cleanly AND improving turnover!) and remove any retraction stringing hairs.
  - **If it flies slightly long/fast (e.g. high altitude or hot humid gym):** Drop nose infill to `8%` or scale skirt XY slightly (`102–103%`, widening tip diameter ~1.5 mm), or edit `winner_spec.json` and regenerate STLs in 2 seconds via `harness.cli eval --export`.

### 2. Retraction Stringing ("Spiderwebbing") Across the 16 Open Ribs
- **What may happen:** Printing 16 isolated 0.4–1.0 mm vertical ribs generates **thousands of tiny travel hops**. Slightly damp PETG or TPU 98A will bridge hair-like strings across every gap, adding phantom weight and wildly distorting drag/spin.
- **How to fix:**
  - **Dry your filament first!** PETG: `55°C for 4–6 hours`; TPU 98A: `50°C for 4–6 hours`.
  - Enable **Avoid Crossing Walls** + **Wipe on Retract** + calibrated **Pressure Advance / Linear Advance** in OrcaSlicer / Bambu Studio.
  - Print **1 skirt first** before attempting a 4-up batch plate (4-up plates travel longer distances between shuttles unless you enable **"Print by Object / Sequential Printing"**, which is **HIGHLY RECOMMENDED** for 4-up batches if your gantry clearance permits!).
  - Remove remaining ultra-fine hairs carefully with a quick 0.2 s pass of a heat gun/lighter (do NOT linger or thin vanes will curl).

### 3. Slicer Silently Dropping Thin 0.41 mm Vanes (`Classic` vs `Arachne`)
- **What may happen:** If you slice with **Classic** wall generator instead of **Arachne**, slicers drop single-wall features thinner than `~0.44 mm`, leaving disconnected floating bits or missing aerodynamic vanes!
- **How to fix:** Always set **Wall Generator = `Arachne`**, enable **Detect Thin Walls**, and **zoom into the Slicer Preview Layer-by-Layer** (especially layers `Z = 40–65 mm` and the top rim hoop) BEFORE hitting Print. Every single one of the 16 vanes, ribs, and hoop rings must show solid extruded paths.

### 4. Upper Rim Hoop & Tip Overhang Drooping (Curved Bridging Across 16 Ribs)
- **What may happen:** Even though our V2 geometry keeps all downward bevels ≤ 41° (tip lip ≤ 39.1°) and limits 16-rib chord sagitta to `0.25–0.29 mm`, printing a thin circular ring suspended across 16 flexible ribs at `Z = 60–65 mm` can vibrate slightly on bed-slinger printers (e.g. Ender-3 / Prusa MK4 / Bambu A1 moving Y-axis rapidly!).
- **How to fix:**
  - On bed-slinger printers, slow **Outer Wall / Overhang / Bridge Speed** to `15–20 mm/s` above `Z = 40 mm` and reduce Y-axis acceleration (`<= 2500 mm/s²`) so the tall flexible skirt doesn't wobble while printing the top hoop!
  - Use **100% part cooling fan** on the upper crown (`Z > 38 mm`).

### 5. PETG Z-Layer Fracture on Direct Racket-Frame Mishits
- **What may happen:** Even though PETG survives clean cork-hit smashes easily, FDM PETG has lower Z-axis impact ductility than PP or TPU. A full-speed **racket frame edge directly slicing into a thin 0.42 mm PETG rib** can cleanly shear it along a horizontal layer line, especially if printed too cold or with 100% cooling fan on the lower stem!
- **How to fix:**
  - Print the PETG skirt **hot** (`245–250°C`) with **moderate fan (40–60%)** on the lower structural collar & stems (`Z = 0–35 mm`) for maximum interlayer polymer welding, ramping to `100%` fan only on the upper crown/hoops (`Z > 38 mm`).
  - If you play aggressive doubles with frequent frame mishits, upgrade to the **Flagship PP Geodesic Edition** (`deliverables/flagship_pp_geodesic/`), which has **6× higher frame-mishit survival**.

### 6. Polypropylene (PP) Warping & Bed Adhesion Failure
- **What may happen:** Standard PEI, glass, and glue stick have almost **zero adhesion** to polypropylene, so the skirt will peel off mid-print within 10 layers.
- **How to fix:**
  - Cover your clean build plate smoothly with **clear polypropylene (PP) packing tape** (e.g., 3M Scotch Heavy Duty Shipping/Packaging Tape, overlapping strips slightly with zero bubbles), wipe with isopropyl alcohol, set bed to `80–85°C`, use a **4–5 mm outer brim**, and keep doors closed / drafts off! PP bonds thermally to PP packing tape like magic.

### 7. Snap-Fit Collar Tightness / Tolerance Stack-Up Across Printers
- **What may happen:** Our CAD builds `0.18 mm` radial clearance plus 4 gothic-arch expansion slots, but real printer XY tolerances vary ±0.10–0.20 mm depending on flow calibration and elephant's foot on Layer 1.
  - **Too tight:** Forcing a cold PETG collar onto TPU 98A can split a slot root.
  - **Too loose:** After 20–30 hard smashes (~96 N inertial pull-out), the skirt could creep backward or pop off the nose.
- **How to fix:**
  - Set **Elephant Foot Compensation = `0.15 mm`** on both plates so Layer 1 doesn't narrow the snap barb.
  - If snug, dip the female skirt collar in **hot tap water (~60°C) for 10 seconds** before snapping onto the TPU nose; it clicks on effortlessly and cools to a tight mechanical lock!
  - Fine-tune fit using slicer **XY Contour Compensation (`±0.05 mm`)** on the nose part.
  - If a test unit still loosens during brutal smashes, add **4 tiny pinpoint dabs of flexible adhesive** (Shoe Goo / E6000 / flexible CA) inside the collar groove as a permanent lock.

### 8. TPU Nose Dome Texture, String Abrasion & Hot-Car Softening
- **What may happen:**
  - Printing the TPU nose collar-down puts stair-stepped rings at the very crown of the rounded dome (`Z = 18–20 mm`). Rough layer steps + tacky TPU 98A surface friction can cause slight extra drag on high-tension multifilament strings (26–30 lb) and slightly more "thud" than leather-wrapped cork.
  - Leaving a PETG shuttle inside a hot parked car (>65°C) will warp the thin 0.42 mm skirt.
- **How to fix:**
  - Enable **Variable Layer Height** in OrcaSlicer / Bambu Studio on the **top 4 mm of the TPU nose dome** (stepping down to `0.10–0.12 mm` layers at the crown!) for a glassy-smooth impact dome with zero stair-stepping!
  - Optional pro upgrade: wrap a thin `0.2 g` strip of electrical/grip tape or matte PU film over the nose tip if you want identical low-friction string slide to a tournament cork (compensate by lowering nose infill 2%).
  - Store printed shuttles in a standard shuttle tube out of direct car-trunk heat.

---

## Part 3: Closing the Sim-to-Real Loop (Tune a V3 Shuttle From Your Own Court Data!)

Tested it IRL and found it flew 0.8 m too long or felt 0.2 g heavy? You can tune a custom V3 STL for your exact printer and gym in **under 30 seconds**:

1. Edit `winner_spec.json` (e.g., raise `vane_chord_coverage` to `0.52` if real drag was lower than modeled, or tweak `nose_infill_fraction` / `collar_snap_depth_mm`).
2. Re-evaluate, re-verify watertightness & ±5% robustness, and export fresh STLs + `.3mf` plates:
   ```bash
   .venv/bin/python -m harness.cli eval \
     --spec-file my_irl_tuned_spec.json \
     --agent-role irl_calibration --export --render
   ```
3. Share your real-world test measurements (scale weight, BWF landing distance vs Mavis 350, 240 fps flip frames, smashes before failure, printer & filament brand) in a GitHub Issue or PR so we can recalibrate `shuttle_lab/physics_aero.py` and `physics_durability.py` against real physical court data!
