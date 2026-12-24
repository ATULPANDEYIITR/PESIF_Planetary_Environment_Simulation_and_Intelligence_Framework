"""PESIF: a transparent educational planetary-environment scenario framework."""

from .analysis import compare_scenarios, run_ensemble, run_sensitivity
from .model import ScenarioConfig, SimulationReport, YearResult, run_simulation

__all__ = [
    "ScenarioConfig",
    "SimulationReport",
    "YearResult",
    "compare_scenarios",
    "run_ensemble",
    "run_sensitivity",
    "run_simulation",
]
__version__ = "0.2.0"
