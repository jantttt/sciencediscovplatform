from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import pandas as pd
from PIL import Image

try:
    import fitz  # PyMuPDF
except Exception:  # pragma: no cover
    fitz = None

from .utils import safe_read_text

logger = logging.getLogger(__name__)


def extract_pdf_text(path: Path, max_pages: int = 30) -> str:
    if fitz is None:
        logger.warning("PyMuPDF not available; no PDF text extracted from %s", path)
        return ""
    chunks: list[str] = []
    try:
        with fitz.open(path) as doc:
            for i, page in enumerate(doc):
                if i >= max_pages:
                    chunks.append("[PDF truncated after max_pages]")
                    break
                chunks.append(page.get_text())
    except Exception as exc:
        logger.exception("PDF extraction failed for %s: %s", path, exc)
    return "\n".join(chunks)


def analyze_table(path: Path) -> dict[str, Any]:
    try:
        if path.suffix.lower() == ".csv":
            df = pd.read_csv(path)
        elif path.suffix.lower() in {".xlsx", ".xls"}:
            df = pd.read_excel(path)
        elif path.suffix.lower() == ".json":
            df = pd.read_json(path)
        else:
            return {"error": f"Unsupported table extension: {path.suffix}"}
        numeric = df.select_dtypes(include="number")
        summary = {
            "shape": list(df.shape),
            "columns": list(df.columns),
            "dtypes": {c: str(t) for c, t in df.dtypes.items()},
            "missing_values": df.isna().sum().to_dict(),
            "numeric_describe": numeric.describe().to_dict() if not numeric.empty else {},
            "correlations": numeric.corr(numeric_only=True).round(4).to_dict() if numeric.shape[1] > 1 else {},
            "sample_rows": df.head(10).to_dict(orient="records"),
        }
        return summary
    except Exception as exc:
        logger.exception("Table analysis failed for %s: %s", path, exc)
        return {"error": str(exc)}


def analyze_image(path: Path) -> dict[str, Any]:
    try:
        with Image.open(path) as img:
            img = img.convert("RGB")
            small = img.resize((1, 1))
            avg_color = small.getpixel((0, 0))
            return {
                "format": img.format,
                "mode": img.mode,
                "size": list(img.size),
                "average_rgb": list(avg_color),
                "metadata": {str(k): str(v) for k, v in img.getexif().items()} if hasattr(img, "getexif") else {},
                "basic_observations": [
                    "Loaded image successfully.",
                    "Use a vision-capable LLM or domain-specific image processing for semantic feature extraction.",
                ],
            }
    except Exception as exc:
        logger.exception("Image analysis failed for %s: %s", path, exc)
        return {"error": str(exc)}


def extract_json_or_text(path: Path) -> Any:
    if path.suffix.lower() == ".json":
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            return {"error": str(exc), "raw_text": safe_read_text(path)}
    return safe_read_text(path)
