from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.artifact_manager import ArtifactManager
from src.ingestion import register_source
from src.pipeline_layers import run_full_pipeline
from src.reporting import build_final_report
from src.utils import setup_logging

setup_logging()

sources = [
    register_source(ROOT / "data/literature/example_notes.md", "literature", "Example literature note"),
    register_source(ROOT / "data/datasets/example_experiment.csv", "dataset", "Example experimental dataset"),
    register_source(ROOT / "data/simulations/example_simulation.json", "simulation", "Example simulation output"),
]

desired = """
prioritize falsifiable hypotheses
emphasize mechanistic explanations
include uncertainty estimates
compare competing explanations
include simulation-ready predictions
include source provenance
distinguish evidence from inference
"""
undesired = """
avoid speculative claims without evidence
avoid vague hypotheses
avoid unsupported causal claims
avoid treating simulations as direct empirical proof
"""

manager = ArtifactManager()
artifacts = run_full_pipeline(sources, desired, undesired, manager)
report = build_final_report(artifacts, manager)
print(f"Created {len(artifacts)} artifacts")
print(f"Final report: {report}")
