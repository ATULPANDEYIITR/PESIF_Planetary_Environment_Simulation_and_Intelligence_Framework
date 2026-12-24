"""PESIF: a transparent educational planetary-environment scenario framework."""

from .analysis import compare_scenarios, run_ensemble, run_sensitivity
from .model import ScenarioConfig, SimulationReport, YearResult, run_simulation

__all__ = [
    "ScenarioConfig",
    "SimulationReport",
    "YearResult",
    "run_simulation",
    "run_ensemble",
    "run_sensitivity",
    "compare_scenarios",
]
__version__ = "0.2.0"
