from __future__ import annotations

from typing import Any
from .artifact_manager import ArtifactManager
from .pipeline_layers import run_llm_layer


def run_layer(layer_number: int, prior_artifacts: list[dict[str, Any]], manager: ArtifactManager, desired_methods: str = "", undesired_methods: str = "") -> dict[str, Any]:
    return run_llm_layer(layer_number, prior_artifacts, manager, desired_methods, undesired_methods)
