from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from datetime import datetime, timezone
from typing import Any

from config import LOG_LEVEL


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def setup_logging() -> None:
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


def safe_read_text(path: Path, max_chars: int = 50000) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")[:max_chars]
    except Exception as exc:
        logging.getLogger(__name__).warning("Could not read text file %s: %s", path, exc)
        return ""


def file_sha256(path: Path, chunk_size: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(chunk_size), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_dirs(paths: list[Path]) -> None:
    for p in paths:
        p.mkdir(parents=True, exist_ok=True)


def short_text(value: Any, limit: int = 1200) -> str:
    text = str(value)
    return text if len(text) <= limit else text[:limit] + "... [truncated]"
