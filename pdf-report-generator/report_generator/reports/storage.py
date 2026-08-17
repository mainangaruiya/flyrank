"""Filesystem artifact storage for generated PDF reports."""

from __future__ import annotations

import os
from pathlib import Path


def artifacts_dir() -> Path:
    path = Path(os.environ.get("REPORT_ARTIFACT_DIR", "/workspace/pdf-report-generator/artifacts"))
    path.mkdir(parents=True, exist_ok=True)
    return path


def artifact_reference(path: Path) -> dict:
    base = artifacts_dir().resolve()
    resolved = path.resolve()
    try:
        relative = resolved.relative_to(base)
    except ValueError:
        relative = Path(resolved.name)
    return {
        "filename": resolved.name,
        "path": str(resolved),
        "reference": f"/reports/artifacts/{relative.as_posix()}",
    }

