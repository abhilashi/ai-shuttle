"""
Persistent Experiment Ledger & MAP-Elites Architectural Archive.

Stores every evaluated shuttlecock candidate in experiments/ledger.jsonl,
maintains per-architecture champions, Pareto frontier, and adversarial critiques,
and generates concise briefings for autonomous researcher agents in the loop.
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any

from shuttle_lab.evaluator import EvaluationReport


class ExperimentLedger:
    def __init__(self, root_dir: Path | str = "experiments") -> None:
        self.root = Path(root_dir)
        self.root.mkdir(parents=True, exist_ok=True)
        self.ledger_path = self.root / "ledger.jsonl"
        self.critiques_path = self.root / "critiques.jsonl"
        self.best_path = self.root / "best_report.json"
        self.reports_dir = self.root / "reports"
        self.reports_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _rank_key(rec: dict[str, Any]) -> tuple[int, int, float]:
        return (
            1 if rec.get("passed_all_gates") else 0,
            int(rec.get("gates_passed_count", 0)),
            float(rec.get("composite_score", 0.0)),
        )

    def record(
        self,
        report: EvaluationReport,
        agent_role: str = "manual",
        round_idx: int = 0,
    ) -> dict[str, Any]:
        """Append evaluation report to ledger and update global champion if beaten."""
        full_dict = asdict(report)
        # Save complete report file
        (self.reports_dir / f"{report.design_id}.json").write_text(json.dumps(full_dict, indent=2))

        entry = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "round": round_idx,
            "agent_role": agent_role,
            "design_id": report.design_id,
            "name": report.name,
            "architecture": report.architecture,
            "nose_material": report.spec["nose_material"],
            "skirt_material": report.spec["skirt_material"],
            "hypothesis": report.spec.get("hypothesis", ""),
            "parent_id": report.spec.get("parent_id"),
            "passed_all_gates": report.passed_all_gates,
            "gates_passed_count": report.gates_passed_count,
            "gates_total_count": report.gates_total_count,
            "composite_score": report.composite_score,
            "aero_score": report.aero_score,
            "durability_score": report.durability_score,
            "cost_score": report.cost_score,
            "printability_score": report.printability_score,
            "mass_g": report.mass["total_mass_g"],
            "nose_mass_g": report.mass["nose_mass_g"],
            "skirt_mass_g": report.mass["skirt_mass_g"],
            "cg_mm": report.mass["cg_from_tip_mm"],
            "clear_m": report.aero["bwf_clear_distance_m"],
            "drop_deg": report.aero["bwf_clear_drop_angle_deg"],
            "cd_var_pct": report.aero["cd_variation_pct"],
            "buckle_ms": report.aero["buckling_speed_ms"],
            "shrink60_pct": report.aero["radial_shrinkage_60ms_pct"],
            "flip_ms": report.aero["turnover_time_ms"],
            "damp_zeta": report.aero["pitch_damping_ratio"],
            "traj_rmse_m": report.aero["feather_trajectory_rmse_m"],
            "fatigue_min": report.durability["smashes_to_failure_min"],
            "recov_ms": report.durability["shape_recovery_time_ms"],
            "snap_sf": report.durability["snap_joint_safety_factor"],
            "cost_usd": report.economics["total_unit_cost_usd"],
            "cost_ratio": report.economics["cost_ratio_vs_mavis350"],
            "print_min": report.economics["print_time_per_shuttle_min"],
            "overhang_deg": report.cad["max_overhang_deg"] if report.cad else None,
            "failed_gates": report.failed_gates,
            "diagnostic_summary": report.diagnostic_summary,
        }

        with self.ledger_path.open("a") as f:
            f.write(json.dumps(entry) + "\n")

        # Update best_report.json if this beats current best
        current_best = self.get_best_report()
        if current_best is None or self._rank_key(full_dict) > self._rank_key(current_best):
            self.best_path.write_text(json.dumps(full_dict, indent=2))

        return entry

    def record_critique(self, round_idx: int, critique: dict[str, Any]) -> None:
        payload = {"timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"), "round": round_idx, **critique}
        with self.critiques_path.open("a") as f:
            f.write(json.dumps(payload) + "\n")

    def load_all(self) -> list[dict[str, Any]]:
        if not self.ledger_path.exists():
            return []
        rows = []
        for line in self.ledger_path.read_text().splitlines():
            line = line.strip()
            if line:
                rows.append(json.loads(line))
        return rows

    def load_critiques(self) -> list[dict[str, Any]]:
        if not self.critiques_path.exists():
            return []
        rows = []
        for line in self.critiques_path.read_text().splitlines():
            line = line.strip()
            if line:
                rows.append(json.loads(line))
        return rows

    def load_rejected_ids(self) -> set[str]:
        """Return design_ids explicitly rejected by the Red-Team Critic so exploit-lock can NEVER occur."""
        rejected: set[str] = set()
        for c in self.load_critiques():
            if not c.get("approved") and c.get("champion_design_id"):
                rejected.add(str(c["champion_design_id"]))
        return rejected

    def get_best_report(self, exclude_rejected: bool = True) -> dict[str, Any] | None:
        rows = self.load_all()
        if not rows:
            return None
        rejected = self.load_rejected_ids() if exclude_rejected else set()
        candidates = [r for r in rows if r["design_id"] not in rejected]
        if not candidates:
            candidates = rows
        best_entry = max(candidates, key=self._rank_key)
        return self.load_report(best_entry["design_id"])

    def load_report(self, design_id: str) -> dict[str, Any] | None:
        p = self.reports_dir / f"{design_id}.json"
        if not p.exists():
            return None
        return json.loads(p.read_text())

    def get_architecture_champions(self) -> dict[str, dict[str, Any]]:
        rows = self.load_all()
        champs: dict[str, dict[str, Any]] = {}
        for r in rows:
            arch = r["architecture"]
            if arch not in champs or self._rank_key(r) > self._rank_key(champs[arch]):
                champs[arch] = r
        return champs

    def summarize_for_agents(self, top_k: int = 8) -> str:
        """Build a concise research state briefing for AI agents in the loop."""
        rows = self.load_all()
        if not rows:
            return "No experiments logged yet. You are starting Generation 1."

        ranked = sorted(rows, key=self._rank_key, reverse=True)
        best = ranked[0]
        champs = self.get_architecture_champions()
        critiques = self.load_critiques()

        n_failed = len(best["failed_gates"])
        status_label = "ALL GATES PASSED" if best["passed_all_gates"] else f"FAILING ({n_failed} failed)"
        lines = [
            f"=== EXPERIMENT LEDGER SUMMARY ({len(rows)} total evaluations) ===",
            f"GLOBAL CHAMPION: {best['design_id']} ({best['architecture']}, {best['nose_material']}/{best['skirt_material']})",
            f"  Status: {status_label} "
            f"| Gates: {best['gates_passed_count']}/{best['gates_total_count']} | Composite: {best['composite_score']:.2f}/100",
            f"  Subscores: Aero={best['aero_score']:.1f}, Dur={best['durability_score']:.1f}, "
            f"Cost={best['cost_score']:.1f}, Print={best['printability_score']:.1f}",
            f"  KPIs: Mass={best['mass_g']:.2f}g (N={best['nose_mass_g']:.2f}g/S={best['skirt_mass_g']:.2f}g), "
            f"Clear={best['clear_m']:.2f}m @ {best['drop_deg']:.1f}deg, CD_var={best['cd_var_pct']:.1f}%, "
            f"Buckle={best['buckle_ms']:.1f}m/s, Shrink60={best['shrink60_pct']:.1f}%, Flip={best['flip_ms']:.1f}ms, "
            f"Damp={best['damp_zeta']:.3f}, RMSE={best['traj_rmse_m']:.3f}m",
            f"  Dur & Cost: Fatigue={best['fatigue_min']} smashes, Recov={best['recov_ms']:.1f}ms, "
            f"SnapSF={best['snap_sf']:.2f}, Cost=${best['cost_usd']:.3f} ({best['cost_ratio']:.1f}x cheaper), "
            f"Print={best['print_min']:.1f}min, OH={best['overhang_deg']}deg",
        ]
        if best["failed_gates"]:
            lines.append(f"  Remaining Failed Gates: {', '.join(best['failed_gates'])}")

        lines.append("\n--- MAP-ELITES CHAMPIONS BY ARCHITECTURE ---")
        for arch, c in sorted(champs.items()):
            tag = "PASS" if c["passed_all_gates"] else f"FAIL({len(c['failed_gates'])})"
            lines.append(
                f"  {arch:26s} | {c['design_id']:24s} | {tag:8s} | Score={c['composite_score']:5.1f} | "
                f"Mass={c['mass_g']:.2f}g | Clear={c['clear_m']:.2f}m | Buckle={c['buckle_ms']:.0f}m/s | "
                f"Fat={c['fatigue_min']:5d} | ${c['cost_usd']:.3f} ({c['cost_ratio']:.1f}x) | Fails={c['failed_gates'][:3]}"
            )

        lines.append(f"\n--- TOP {min(top_k, len(ranked))} OVERALL DESIGNS ---")
        for r in ranked[:top_k]:
            lines.append(
                f"  {r['design_id']:26s} [{r['architecture'][:14]:14s}] {r['nose_material']}/{r['skirt_material']:7s} | "
                f"G={r['gates_passed_count']:2d}/{r['gates_total_count']} S={r['composite_score']:5.1f} | "
                f"M={r['mass_g']:.2f}g C={r['clear_m']:.2f}m B={r['buckle_ms']:.0f} F={r['fatigue_min']} ${r['cost_usd']:.3f}"
            )

        if critiques:
            last_c = critiques[-1]
            lines.append(f"\n--- LATEST ADVERSARIAL RED-TEAM CRITIQUE (Round {last_c.get('round')}) ---")
            lines.append(f"  Approved: {last_c.get('approved')} | Summary: {last_c.get('summary', '')}")
            for issue in last_c.get("blocking_issues", []):
                lines.append(f"  BLOCKER: {issue}")
            for rec in last_c.get("recommendations", []):
                lines.append(f"  ACTION: {rec}")

        return "\n".join(lines)
