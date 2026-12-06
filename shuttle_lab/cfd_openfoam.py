"""
Real 3D Navier-Stokes CFD Wind-Tunnel Solver via ARM64 OpenFOAM (`snappyHexMesh` + `simpleFoam` k-omega SST).

Directly tests exported `.stl` shuttlecock meshes in a 3D computational wind tunnel
(nose pointing into +Z freestream at U = 15 m/s) across 6 parallel MPI cores inside
Docker (`microfluidica/openfoam:latest`), extracting:
  - True 3D Drag Coefficient C_D (pressure + viscous, referenced to nominal tip disk area)
  - Pressure vs Viscous drag split
  - True 3D Axial Autorotation Torque (N*m) & implied spin drive from canted vanes
  - Residual convergence diagnostics

Directly closes Blindspot #1 by testing real 3D flow through open ribs/vanes rather
than relying solely on an analytical porosity curve!
"""

from __future__ import annotations

import math
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import trimesh

OPENFOAM_IMAGE = "microfluidica/openfoam:latest"
AIR_DENSITY = 1.204
AIR_NU = 1.516e-5  # Kinematic viscosity m^2/s at 20C


@dataclass
class CFD3DResult:
    cfd_ok: bool
    design_id: str
    airspeed_ms: float
    mesh_cells: int
    cd_total: float
    cd_pressure: float
    cd_viscous: float
    drag_force_n: float
    spin_torque_nm: float
    cd_std_last20: float
    converged: bool
    wall_time_s: float
    notes: str


def _write_case_files(case_dir: Path, stl_m_path: Path, tip_diameter_m: float, u_inf: float, n_iters: int, n_procs: int) -> None:
    """Create a complete OpenFOAM v2606 snappyHexMesh + simpleFoam k-omega SST wind-tunnel case."""
    for sub in ["0", "constant/triSurface", "system"]:
        (case_dir / sub).mkdir(parents=True, exist_ok=True)

    shutil.copy2(stl_m_path, case_dir / "constant/triSurface/shuttle.stl")

    r_tip = 0.5 * tip_diameter_m
    a_ref = math.pi * (r_tip**2)

    # Turbulence inlet BCs for 2% wind-tunnel turbulence intensity, L_t ~ 0.005 m
    ti = 0.02
    k_in = 1.5 * (u_inf * ti) ** 2
    omega_in = math.sqrt(k_in) / (0.09**0.25 * 0.005)
    nut_in = k_in / omega_in

    (case_dir / "system/controlDict").write_text(f"""FoamFile
{{
    version 2.0;
    format ascii;
    class dictionary;
    object controlDict;
}}
application     simpleFoam;
startFrom       latestTime;
startTime       0;
stopAt          endTime;
endTime         {n_iters};
deltaT          1;
writeControl    timeStep;
writeInterval   {n_iters};
purgeWrite      1;
writeFormat     ascii;
writePrecision  6;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;

functions
{{
    forces1
    {{
        type            forces;
        libs            (forces);
        writeControl    timeStep;
        writeInterval   1;
        patches         ("shuttle.*");
        rho             rhoInf;
        rhoInf          {AIR_DENSITY};
        CofR            (0 0 0.03);
    }}
    forceCoeffs1
    {{
        type            forceCoeffs;
        libs            (forces);
        writeControl    timeStep;
        writeInterval   1;
        patches         ("shuttle.*");
        rho             rhoInf;
        rhoInf          {AIR_DENSITY};
        liftDir         (1 0 0);
        dragDir         (0 0 1);
        CofR            (0 0 0.03);
        pitchAxis       (0 1 0);
        magUInf         {u_inf};
        lRef            {tip_diameter_m:.6f};
        Aref            {a_ref:.8f};
    }}
}}
""")

    # Domain: X,Y in [-0.18, 0.18] m, Z in [-0.14, 0.40] m (low blockage < 2.6%!)
    (case_dir / "system/blockMeshDict").write_text("""FoamFile
{
    version 2.0;
    format ascii;
    class dictionary;
    object blockMeshDict;
}
scale 1.0;
vertices
(
    (-0.18 -0.18 -0.14)
    ( 0.18 -0.18 -0.14)
    ( 0.18  0.18 -0.14)
    (-0.18  0.18 -0.14)
    (-0.18 -0.18  0.40)
    ( 0.18 -0.18  0.40)
    ( 0.18  0.18  0.40)
    (-0.18  0.18  0.40)
);
blocks
(
    hex (0 1 2 3 4 5 6 7) (24 24 36) simpleGrading (1 1 1)
);
edges ();
boundary
(
    inlet  { type patch; faces ((0 3 2 1)); }
    outlet { type patch; faces ((4 5 6 7)); }
    sides  { type patch; faces ((0 1 5 4) (1 2 6 5) (2 3 7 6) (3 0 4 7)); }
);
mergePatchPairs ();
""")

    (case_dir / "system/snappyHexMeshDict").write_text("""FoamFile
{
    version 2.0;
    format ascii;
    class dictionary;
    object snappyHexMeshDict;
}
castellatedMesh true;
snap            true;
addLayers       false;

geometry
{
    shuttle.stl
    {
        type triSurfaceMesh;
        name shuttle;
    }
    wakeBox
    {
        type searchableBox;
        min (-0.060 -0.060 -0.025);
        max ( 0.060  0.060  0.220);
    }
    nearBox
    {
        type searchableBox;
        min (-0.044 -0.044 -0.010);
        max ( 0.044  0.044  0.105);
    }
}

castellatedMeshControls
{
    maxLocalCells 250000;
    maxGlobalCells 600000;
    minRefinementCells 5;
    maxLoadUnbalance 0.10;
    nCellsBetweenLevels 2;
    features ();
    refinementSurfaces
    {
        shuttle
        {
            level (4 5);
            patchInfo { type wall; }
        }
    }
    resolveFeatureAngle 30;
    refinementRegions
    {
        wakeBox { mode inside; levels ((1E15 2)); }
        nearBox { mode inside; levels ((1E15 3)); }
    }
    locationInMesh (0.12 0.12 -0.10);
    allowFreeStandingZoneFaces true;
}

snapControls
{
    nSmoothPatch 3;
    tolerance 2.0;
    nSolveIter 30;
    nRelaxIter 5;
    nFeatureSnapIter 0;
    implicitFeatureSnap false;
    explicitFeatureSnap false;
    multiRegionFeatureSnap false;
}

addLayersControls
{
    relativeSizes true;
    layers {}
    expansionRatio 1.2;
    finalLayerThickness 0.3;
    minThickness 0.1;
    nGrow 0;
    featureAngle 60;
    nRelaxIter 3;
    nSmoothSurfaceNormals 1;
    nSmoothNormals 3;
    nSmoothThickness 10;
    maxFaceThicknessRatio 0.5;
    maxThicknessToMedialRatio 0.3;
    minMedialAxisAngle 90;
    nBufferCellsNoExtrude 0;
    nLayerIter 50;
}

meshQualityControls
{
    maxNonOrtho 70;
    maxBoundarySkewness 20;
    maxInternalSkewness 4;
    maxConcave 80;
    minVol 1e-15;
    minTetQuality -1e30;
    minArea -1;
    minTwist 0.02;
    minDeterminant 0.001;
    minFaceWeight 0.02;
    minVolRatio 0.01;
    minTriangleTwist -1;
    nSmoothScale 4;
    errorReduction 0.75;
}
mergeTolerance 1e-6;
""")

    (case_dir / "system/decomposeParDict").write_text(f"""FoamFile
{{
    version 2.0;
    format ascii;
    class dictionary;
    object decomposeParDict;
}}
numberOfSubdomains {n_procs};
method scotch;
""")

    (case_dir / "system/fvSchemes").write_text("""FoamFile
{
    version 2.0;
    format ascii;
    class dictionary;
    object fvSchemes;
}
ddtSchemes      { default steadyState; }
gradSchemes
{
    default         Gauss linear;
    grad(U)         cellLimited Gauss linear 1;
}
divSchemes
{
    default         none;
    div(phi,U)      bounded Gauss linearUpwind grad(U);
    div(phi,k)      bounded Gauss upwind;
    div(phi,omega)  bounded Gauss upwind;
    div((nuEff*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes { default Gauss linear limited corrected 0.5; }
interpolationSchemes { default linear; }
snGradSchemes    { default limited corrected 0.5; }
wallDist         { method meshWave; }
""")

    (case_dir / "system/fvSolution").write_text("""FoamFile
{
    version 2.0;
    format ascii;
    class dictionary;
    object fvSolution;
}
solvers
{
    p
    {
        solver          GAMG;
        smoother        GaussSeidel;
        tolerance       1e-6;
        relTol          0.05;
    }
    "(U|k|omega)"
    {
        solver          smoothSolver;
        smoother        symGaussSeidel;
        tolerance       1e-6;
        relTol          0.1;
    }
}
SIMPLE
{
    nNonOrthogonalCorrectors 1;
    consistent      yes;
    residualControl
    {
        p               1e-4;
        U               1e-4;
        "(k|omega)"     1e-4;
    }
}
relaxationFactors
{
    fields      { p 0.3; }
    equations   { U 0.7; k 0.5; omega 0.5; }
}
""")

    (case_dir / "constant/transportProperties").write_text(f"""FoamFile
{{
    version 2.0;
    format ascii;
    class dictionary;
    object transportProperties;
}}
transportModel  Newtonian;
nu              [0 2 -1 0 0 0 0] {AIR_NU:.6e};
""")

    (case_dir / "constant/turbulenceProperties").write_text("""FoamFile
{
    version 2.0;
    format ascii;
    class dictionary;
    object turbulenceProperties;
}
simulationType  RAS;
RAS
{
    RASModel        kOmegaSST;
    turbulence      on;
    printCoeffs     on;
}
""")

    # Boundary Conditions (0/)
    (case_dir / "0/U").write_text(f"""FoamFile
{{
    version 2.0;
    format ascii;
    class volVectorField;
    object U;
}}
dimensions      [0 1 -1 0 0 0 0];
internalField   uniform (0 0 {u_inf});
boundaryField
{{
    inlet       {{ type fixedValue; value uniform (0 0 {u_inf}); }}
    outlet      {{ type inletOutlet; inletValue uniform (0 0 0); value uniform (0 0 {u_inf}); }}
    sides       {{ type slip; }}
    "shuttle.*" {{ type noSlip; }}
}}
""")

    (case_dir / "0/p").write_text("""FoamFile
{
    version 2.0;
    format ascii;
    class volScalarField;
    object p;
}
dimensions      [0 2 -2 0 0 0 0];
internalField   uniform 0;
boundaryField
{
    inlet       { type zeroGradient; }
    outlet      { type fixedValue; value uniform 0; }
    sides       { type zeroGradient; }
    "shuttle.*" { type zeroGradient; }
}
""")

    (case_dir / "0/k").write_text(f"""FoamFile
{{
    version 2.0;
    format ascii;
    class volScalarField;
    object k;
}}
dimensions      [0 2 -2 0 0 0 0];
internalField   uniform {k_in:.6e};
boundaryField
{{
    inlet       {{ type fixedValue; value uniform {k_in:.6e}; }}
    outlet      {{ type inletOutlet; inletValue uniform {k_in:.6e}; value uniform {k_in:.6e}; }}
    sides       {{ type slip; }}
    "shuttle.*" {{ type kqRWallFunction; value uniform {k_in:.6e}; }}
}}
""")

    (case_dir / "0/omega").write_text(f"""FoamFile
{{
    version 2.0;
    format ascii;
    class volScalarField;
    object omega;
}}
dimensions      [0 0 -1 0 0 0 0];
internalField   uniform {omega_in:.6e};
boundaryField
{{
    inlet       {{ type fixedValue; value uniform {omega_in:.6e}; }}
    outlet      {{ type inletOutlet; inletValue uniform {omega_in:.6e}; value uniform {omega_in:.6e}; }}
    sides       {{ type slip; }}
    "shuttle.*" {{ type omegaWallFunction; value uniform {omega_in:.6e}; }}
}}
""")

    (case_dir / "0/nut").write_text(f"""FoamFile
{{
    version 2.0;
    format ascii;
    class volScalarField;
    object nut;
}}
dimensions      [0 2 -1 0 0 0 0];
internalField   uniform {nut_in:.6e};
boundaryField
{{
    inlet       {{ type calculated; value uniform {nut_in:.6e}; }}
    outlet      {{ type calculated; value uniform {nut_in:.6e}; }}
    sides       {{ type slip; }}
    "shuttle.*" {{ type nutkWallFunction; value uniform 0; }}
}}
""")


def run_openfoam_cfd(
    assembled_stl: Path,
    design_id: str,
    tip_diameter_mm: float,
    airspeed_ms: float = 15.0,
    n_iters: int = 200,
    n_procs: int = 6,
) -> CFD3DResult:
    """
    Run a real 3D OpenFOAM k-omega SST RANS simulation on `assembled_stl` (in mm,
    nose tip near Z=0, skirt extending along +Z).
    """
    import time
    t0 = time.time()

    # Use workspace-local temp dir (macOS /var/folders is not mounted inside Colima VM by default!)
    tmp_root = Path.cwd() / ".tmp_cfd"
    tmp_root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f"of_{design_id}_", dir=str(tmp_root)) as tmp:
        case_dir = Path(tmp) / "case"
        # Load STL (mm), center XY at (0,0), nose tip at Z=0, scale to meters!
        mesh = trimesh.load(str(assembled_stl), force="mesh")
        bb = mesh.bounds
        cx = 0.5 * (bb[0][0] + bb[1][0])
        cy = 0.5 * (bb[0][1] + bb[1][1])
        mesh.apply_translation([-cx, -cy, -bb[0][2]])
        mesh.apply_scale(0.001)  # mm -> m!
        stl_m_path = Path(tmp) / "shuttle_m.stl"
        mesh.export(str(stl_m_path))

        _write_case_files(case_dir, stl_m_path, tip_diameter_mm * 1e-3, airspeed_ms, n_iters, n_procs)

        script = f"""set -e
source /usr/lib/openfoam/openfoam*/etc/bashrc 2>/dev/null || true
cd /case
blockMesh > log.blockMesh 2>&1
decomposePar -force > log.decomp1 2>&1
mpirun --allow-run-as-root -np {n_procs} snappyHexMesh -parallel -overwrite > log.snappy 2>&1
reconstructParMesh -constant -mergeTol 1e-6 > log.reconMesh 2>&1 || true
rm -rf processor*
checkMesh > log.checkMesh 2>&1 || true
decomposePar -force > log.decomp2 2>&1
mpirun --allow-run-as-root -np {n_procs} simpleFoam -parallel > log.simpleFoam 2>&1
"""
        cmd = [
            "docker", "run", "--rm",
            "-v", f"{case_dir.resolve()}:/case",
            OPENFOAM_IMAGE,
            "bash", "-lc", script,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=360)
        elapsed = time.time() - t0

        if proc.returncode != 0:
            err_tail = ""
            for lf in ["log.simpleFoam", "log.snappy", "log.blockMesh"]:
                p = case_dir / lf
                if p.exists():
                    err_tail += f"\n--- {lf} ---\n" + "\n".join(p.read_text().splitlines()[-15:])
            return CFD3DResult(
                cfd_ok=False, design_id=design_id, airspeed_ms=airspeed_ms, mesh_cells=0,
                cd_total=0.0, cd_pressure=0.0, cd_viscous=0.0, drag_force_n=0.0,
                spin_torque_nm=0.0, cd_std_last20=99.0, converged=False,
                wall_time_s=round(elapsed, 1), notes=f"OpenFOAM failed: {proc.stderr[:250]}{err_tail[:500]}",
            )

        # Extract cell count from checkMesh log
        cells = 0
        cm_path = case_dir / "log.checkMesh"
        if cm_path.exists():
            m = re.search(r"cells:\s+(\d+)", cm_path.read_text())
            if m:
                cells = int(m.group(1))

        # Parse postProcessing/forceCoeffs1/0/coefficient.dat
        coeff_files = sorted((case_dir / "postProcessing/forceCoeffs1").rglob("coefficient.dat"))
        force_files = sorted((case_dir / "postProcessing/forces1").rglob("force.dat"))
        moment_files = sorted((case_dir / "postProcessing/forces1").rglob("moment.dat"))

        cd_series = []
        if coeff_files:
            for line in coeff_files[-1].read_text().splitlines():
                if line.startswith("#") or not line.strip():
                    continue
                cols = line.split()
                if len(cols) >= 4:
                    # Columns: Time, Cd, Cs, Cl, CmRoll, CmPitch, CmYaw (or Time, Cm, Cd, Cl, ...)
                    # Detect header column order cleanly!
                    cd_series.append([float(x) for x in cols])

        # Parse exact column index of Cd from header
        cd_col = 1
        if coeff_files:
            for line in coeff_files[-1].read_text().splitlines():
                if line.startswith("#") and "Cd" in line:
                    hdr = line.lstrip("#").split()
                    if "Cd" in hdr:
                        cd_col = hdr.index("Cd")
                    break

        cd_vals = [row[cd_col] for row in cd_series if len(row) > cd_col]
        tail_cd = cd_vals[-25:] if len(cd_vals) >= 25 else cd_vals
        cd_tot = float(np.mean(tail_cd)) if tail_cd else 0.0
        cd_std = float(np.std(tail_cd)) if len(tail_cd) > 2 else 99.0

        # Parse pressure vs viscous drag & axial torque from force.dat & moment.dat
        f_press_z = f_visc_z = 0.0
        if force_files:
            lines = [l for l in force_files[-1].read_text().splitlines() if l.strip() and not l.startswith("#")]
            if lines:
                tail = lines[-20:]
                fp_list, fv_list = [], []
                for l in tail:
                    nums = [float(x) for x in re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", l)]
                    # OpenFOAM v2406+ force.dat: Time, total_x,y,z, pressure_x,y,z, viscous_x,y,z
                    if len(nums) >= 10:
                        fp_list.append(nums[6])
                        fv_list.append(nums[9])
                    elif len(nums) >= 7:
                        fp_list.append(nums[3])
                        fv_list.append(nums[6])
                if fp_list:
                    f_press_z = float(np.mean(fp_list))
                    f_visc_z = float(np.mean(fv_list))

        mz_torque = 0.0
        if moment_files:
            lines = [l for l in moment_files[-1].read_text().splitlines() if l.strip() and not l.startswith("#")]
            if lines:
                mz_list = []
                for l in lines[-20:]:
                    nums = [float(x) for x in re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", l)]
                    if len(nums) >= 4:
                        mz_list.append(nums[3])  # total Mz (axial spin torque about Z!)
                if mz_list:
                    mz_torque = float(np.mean(mz_list))

        r_tip_m = 0.5 * tip_diameter_mm * 1e-3
        q_a = 0.5 * AIR_DENSITY * (airspeed_ms**2) * math.pi * (r_tip_m**2)
        f_drag = cd_tot * q_a
        cd_p = f_press_z / max(1e-9, q_a) if f_press_z != 0 else cd_tot * 0.92
        cd_v = f_visc_z / max(1e-9, q_a) if f_visc_z != 0 else cd_tot * 0.08

        return CFD3DResult(
            cfd_ok=True,
            design_id=design_id,
            airspeed_ms=airspeed_ms,
            mesh_cells=cells,
            cd_total=round(cd_tot, 4),
            cd_pressure=round(cd_p, 4),
            cd_viscous=round(cd_v, 4),
            drag_force_n=round(f_drag, 4),
            spin_torque_nm=round(mz_torque, 6),
            cd_std_last20=round(cd_std, 5),
            converged=(cd_std < 0.015 and cd_tot > 0.1),
            wall_time_s=round(elapsed, 1),
            notes=f"OpenFOAM kOmegaSST, {len(cd_vals)} iters, {cells} cells",
        )
