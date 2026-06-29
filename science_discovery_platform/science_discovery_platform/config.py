from __future__ import annotations

from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = DATA_DIR / "outputs"
MARKDOWN_DIR = OUTPUT_DIR / "markdown"
JSON_DIR = OUTPUT_DIR / "json"
CSV_DIR = OUTPUT_DIR / "csv"
REPORT_DIR = OUTPUT_DIR / "reports"
PROMPT_DIR = BASE_DIR / "prompts"
SCHEMA_DIR = BASE_DIR / "schemas"

SUPPORTED_TEXT_EXTENSIONS = {".txt", ".md", ".bib"}
SUPPORTED_PDF_EXTENSIONS = {".pdf"}
SUPPORTED_TABLE_EXTENSIONS = {".csv", ".xlsx", ".xls", ".json"}
SUPPORTED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp"}
SUPPORTED_SIM_EXTENSIONS = {".csv", ".json", ".txt", ".log", ".md", ".out", ".dat"}

LLM_PROVIDER = os.getenv("SCI_DISCOVERY_LLM_PROVIDER", "placeholder")
LLM_MODEL = os.getenv("SCI_DISCOVERY_LLM_MODEL", "placeholder-model")
LOG_LEVEL = os.getenv("SCI_DISCOVERY_LOG_LEVEL", "INFO")

DEFAULT_SYSTEM_INSTRUCTIONS = """
You are an AI assistant for scientific analysis and hypothesis generation.
Never claim candidate hypotheses are true. Separate observed evidence, extracted claims,
model outputs, inferred mechanisms, speculative hypotheses, and validation steps.
Preserve source provenance and uncertainty. Avoid hallucinated citations.
""".strip()
