from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from config import SCHEMA_DIR


class SchemaValidator:
    def __init__(self, schema_dir: Path = SCHEMA_DIR):
        self.schema_dir = schema_dir

    def load_schema(self, layer_number: int) -> dict[str, Any] | None:
        matches = sorted(self.schema_dir.glob(f"layer_{layer_number}_*_schema.json"))
        if not matches:
            return None
        return json.loads(matches[0].read_text(encoding="utf-8"))

    def validate(self, artifact: dict[str, Any], layer_number: int) -> tuple[bool, list[str]]:
        schema = self.load_schema(layer_number)
        if not schema:
            return True, []
        validator = Draft202012Validator(schema)
        errors = sorted(validator.iter_errors(artifact), key=lambda e: e.path)
        return len(errors) == 0, [f"{list(e.path)}: {e.message}" for e in errors]
