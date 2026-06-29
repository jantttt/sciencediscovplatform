from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from config import DATA_DIR, SUPPORTED_IMAGE_EXTENSIONS, SUPPORTED_PDF_EXTENSIONS, SUPPORTED_TABLE_EXTENSIONS, SUPPORTED_TEXT_EXTENSIONS, SUPPORTED_SIM_EXTENSIONS
from .extractors import analyze_image, analyze_table, extract_json_or_text, extract_pdf_text
from .utils import file_sha256, utc_now_iso


def infer_source_type(path: Path, user_type: str | None = None) -> str:
    if user_type:
        return user_type
    ext = path.suffix.lower()
    if ext in SUPPORTED_PDF_EXTENSIONS or ext in SUPPORTED_TEXT_EXTENSIONS:
        return "literature"
    if ext in SUPPORTED_IMAGE_EXTENSIONS:
        return "visual"
    if ext in SUPPORTED_TABLE_EXTENSIONS:
        return "dataset"
    if ext in SUPPORTED_SIM_EXTENSIONS:
        return "simulation"
    return "unknown"


def register_source(path: Path, source_type: str | None = None, user_notes: str = "", copy_into_data: bool = False) -> dict[str, Any]:
    path = Path(path)
    stype = infer_source_type(path, source_type)
    stored_path = path
    if copy_into_data and path.exists():
        target_dir = DATA_DIR / {"literature":"literature", "dataset":"datasets", "simulation":"simulations", "visual":"visuals"}.get(stype, "")
        target_dir.mkdir(parents=True, exist_ok=True)
        stored_path = target_dir / path.name
        if path.resolve() != stored_path.resolve():
            shutil.copy2(path, stored_path)
    status = "missing" if not stored_path.exists() else "registered"
    metadata = {
        "source_id": f"src_{utc_now_iso().replace(':','').replace('-','').replace('.','')}_{path.stem[:24]}",
        "file_name": path.name,
        "path": str(stored_path),
        "source_type": stype,
        "extension": path.suffix.lower(),
        "upload_timestamp": utc_now_iso(),
        "user_notes": user_notes,
        "processing_status": status,
        "sha256": file_sha256(stored_path) if stored_path.exists() and stored_path.is_file() else None,
        "provenance": {"original_path": str(path), "registered_path": str(stored_path)},
        "processing_notes": [],
    }
    return metadata


def extract_source_content(source: dict[str, Any]) -> dict[str, Any]:
    path = Path(source["path"])
    ext = path.suffix.lower()
    content: Any = None
    if not path.exists():
        return {**source, "processing_status": "failed", "processing_notes": ["File not found"], "content": None}
    if ext == ".pdf":
        content = extract_pdf_text(path)
    elif ext in SUPPORTED_TEXT_EXTENSIONS or source["source_type"] == "simulation":
        if ext in {".csv", ".xlsx", ".xls"}:
            content = analyze_table(path)
        else:
            content = extract_json_or_text(path)
    elif ext in SUPPORTED_TABLE_EXTENSIONS:
        content = analyze_table(path)
    elif ext in SUPPORTED_IMAGE_EXTENSIONS:
        content = analyze_image(path)
    else:
        content = extract_json_or_text(path)
    return {**source, "processing_status": "extracted", "content": content}
