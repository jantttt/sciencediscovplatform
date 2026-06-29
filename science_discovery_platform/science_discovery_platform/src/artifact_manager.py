from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

import pandas as pd

from config import CSV_DIR, JSON_DIR, MARKDOWN_DIR
from .schema_validator import SchemaValidator
from .utils import ensure_dirs, utc_now_iso


class ArtifactManager:
    def __init__(self, markdown_dir: Path = MARKDOWN_DIR, json_dir: Path = JSON_DIR, csv_dir: Path = CSV_DIR):
        self.markdown_dir = markdown_dir
        self.json_dir = json_dir
        self.csv_dir = csv_dir
        ensure_dirs([markdown_dir, json_dir, csv_dir])
        self.validator = SchemaValidator()

    def new_id(self, layer_number: int, slug: str) -> str:
        return f"L{layer_number:02d}_{slug}_{utc_now_iso().replace(':','').replace('-','').replace('.','')}_{uuid.uuid4().hex[:8]}"

    def build_artifact(self, layer_number: int, layer_name: str, input_sources: list[dict[str, Any]], structured_results: dict[str, Any], summary: str = "", uncertainties: list[str] | None = None, assumptions: list[str] | None = None, limitations: list[str] | None = None, provenance: dict[str, Any] | None = None, next_layer_inputs: dict[str, Any] | None = None, output_type: str = "structured_scientific_artifact") -> dict[str, Any]:
        artifact_id = self.new_id(layer_number, layer_name.lower().replace(" ", "_"))
        return {
            "artifact_id": artifact_id,
            "layer_number": layer_number,
            "layer_name": layer_name,
            "creation_timestamp": utc_now_iso(),
            "input_sources": input_sources,
            "output_type": output_type,
            "summary": summary,
            "structured_results": structured_results,
            "uncertainties": uncertainties or [],
            "assumptions": assumptions or [],
            "limitations": limitations or [],
            "provenance": provenance or {},
            "next_layer_inputs": next_layer_inputs or {},
        }

    def save_json(self, artifact: dict[str, Any]) -> Path:
        valid, errors = self.validator.validate(artifact, int(artifact["layer_number"]))
        artifact.setdefault("schema_validation", {"valid": valid, "errors": errors})
        path = self.json_dir / f"{artifact['artifact_id']}.json"
        path.write_text(json.dumps(artifact, indent=2, default=str), encoding="utf-8")
        return path

    def save_markdown(self, artifact: dict[str, Any], markdown: str | None = None) -> Path:
        path = self.markdown_dir / f"{artifact['artifact_id']}.md"
        text = markdown or self.default_markdown(artifact)
        path.write_text(text, encoding="utf-8")
        return path

    def save_csv(self, rows: list[dict[str, Any]], name: str) -> Path | None:
        if not rows:
            return None
        path = self.csv_dir / f"{name}.csv"
        pd.DataFrame(rows).to_csv(path, index=False)
        return path

    def load_artifact(self, artifact_id: str) -> dict[str, Any]:
        path = self.json_dir / f"{artifact_id}.json"
        return json.loads(path.read_text(encoding="utf-8"))

    def index(self) -> list[dict[str, Any]]:
        rows = []
        for path in sorted(self.json_dir.glob("*.json")):
            try:
                obj = json.loads(path.read_text(encoding="utf-8"))
                rows.append({
                    "artifact_id": obj.get("artifact_id"),
                    "layer_number": obj.get("layer_number"),
                    "layer_name": obj.get("layer_name"),
                    "creation_timestamp": obj.get("creation_timestamp"),
                    "json_path": str(path),
                    "markdown_path": str(self.markdown_dir / f"{obj.get('artifact_id')}.md"),
                    "summary": obj.get("summary"),
                })
            except Exception:
                continue
        return rows

    def default_markdown(self, artifact: dict[str, Any]) -> str:
        return f"""# {artifact['layer_name']} ({artifact['artifact_id']})

**Created:** {artifact['creation_timestamp']}  
**Layer:** {artifact['layer_number']}  

## Summary
{artifact.get('summary','')}

## Structured Results
```json
{json.dumps(artifact.get('structured_results', {}), indent=2, default=str)}
```

## Uncertainties
{chr(10).join('- ' + x for x in artifact.get('uncertainties', [])) or '- None recorded'}

## Assumptions
{chr(10).join('- ' + x for x in artifact.get('assumptions', [])) or '- None recorded'}

## Limitations
{chr(10).join('- ' + x for x in artifact.get('limitations', [])) or '- None recorded'}

## Provenance
```json
{json.dumps(artifact.get('provenance', {}), indent=2, default=str)}
```
"""

    def save_both(self, artifact: dict[str, Any], markdown: str | None = None) -> tuple[Path, Path]:
        return self.save_markdown(artifact, markdown), self.save_json(artifact)
