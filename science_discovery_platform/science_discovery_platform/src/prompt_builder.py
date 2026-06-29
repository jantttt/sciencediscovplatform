from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from config import DEFAULT_SYSTEM_INSTRUCTIONS, PROMPT_DIR


class PromptTemplateManager:
    def __init__(self, prompt_dir: Path = PROMPT_DIR):
        self.prompt_dir = prompt_dir

    def load(self, name: str) -> str:
        path = self.prompt_dir / name
        if not path.exists():
            return ""
        return path.read_text(encoding="utf-8")

    def build(
        self,
        template_name: str,
        stage: str,
        source_content: Any,
        prior_artifacts: Any,
        desired_methods: str,
        undesired_methods: str,
        markdown_format: str,
        json_schema: dict[str, Any] | None,
    ) -> str:
        template = self.load(template_name)
        schema_text = json.dumps(json_schema or {}, indent=2)
        return f"""
{DEFAULT_SYSTEM_INSTRUCTIONS}

TEN-LAYER WORKFLOW STAGE:
{stage}

TEMPLATE GUIDANCE:
{template}

SOURCE CONTENT:
{json.dumps(source_content, indent=2, default=str)[:50000]}

PRIOR STRUCTURED ARTIFACTS:
{json.dumps(prior_artifacts, indent=2, default=str)[:50000]}

DESIRED OUTPUT METHODS:
{desired_methods or "No extra desired methods provided."}

UNDESIRED OUTPUT METHODS / BEHAVIORS TO AVOID:
{undesired_methods or "No extra undesired methods provided."}

REQUESTED MARKDOWN FORMAT:
{markdown_format}

REQUESTED JSON SCHEMA:
{schema_text}

Return evidence-grounded content. Preserve provenance and uncertainty. Do not invent citations.
""".strip()
