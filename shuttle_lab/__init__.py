"""AI Shuttle Designer Physics, Parametric CAD & Verification Lab."""

from .schema import ShuttleSpec, VALID_ARCHITECTURES, mavis_350_reference_spec, aerosensa_50_reference_spec
from .materials import MATERIALS, BENCHMARKS
from .evaluator import EvaluationReport, evaluate_shuttle, get_reference_baselines

__all__ = [
    "ShuttleSpec",
    "VALID_ARCHITECTURES",
    "MATERIALS",
    "BENCHMARKS",
    "EvaluationReport",
    "evaluate_shuttle",
    "get_reference_baselines",
    "mavis_350_reference_spec",
    "aerosensa_50_reference_spec",
]
