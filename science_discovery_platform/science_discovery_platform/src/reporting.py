from __future__ import annotations

from pathlib import Path
import json
from typing import Any

from config import REPORT_DIR
from .artifact_manager import ArtifactManager
from .utils import utc_now_iso


def build_final_report(artifacts: list[dict[str, Any]], manager: ArtifactManager | None = None) -> Path:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    manager = manager or ArtifactManager()
    index = manager.index()
    latest = artifacts[-1] if artifacts else {}
    report = [
        "# AI-Assisted Scientific Discovery Report",
        f"Generated: {utc_now_iso()}",
        "",
        "## Executive Scientific Summary",
        latest.get("summary", "No final artifact available."),
        "",
        "## Source Inventory and Provenance Table",
        "| Source ID | File | Type | Status |",
        "|---|---|---|---|",
    ]
    for src in artifacts[0].get("structured_results", {}).get("data_inventory", []) if artifacts else []:
        report.append(f"| {src.get('source_id')} | {src.get('file_name')} | {src.get('source_type')} | {src.get('processing_status')} |")
    report += ["", "## Structured Intermediate Artifact Index", "| Layer | Artifact | Summary |", "|---:|---|---|"]
    for row in index:
        report.append(f"| {row.get('layer_number')} | {row.get('artifact_id')} | {str(row.get('summary','')).replace('|','/')} |")
    section_names = [
        "Extracted Claims and Observations", "Cross-Source Synthesis", "Contradictions and Unresolved Tensions",
        "Knowledge Gaps", "Candidate Mechanisms", "Analogies and Transferable Mechanisms", "Novel Hypotheses",
        "Falsification Tests", "Simulation Suggestions", "Experiment Suggestions", "Dataset Reanalysis Suggestions",
        "Ranking of Hypotheses and Questions", "Confidence and Uncertainty Notes",
        "Recommended Next Experiment, Simulation, or Analysis", "Prioritized Scientific Opportunity Roadmap",
    ]
    for name in section_names:
        report += ["", f"## {name}", "See layer-specific JSON and Markdown artifacts. Final structured result excerpt:", "```json", json.dumps(latest.get("structured_results", {}), indent=2, default=str)[:4000], "```"]
    path = REPORT_DIR / f"final_report_{utc_now_iso().replace(':','').replace('-','').replace('.','')}.md"
    path.write_text("\n".join(report), encoding="utf-8")
    return path
