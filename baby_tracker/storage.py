"""Utilities for persisting tracker data."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict

DEFAULT_DATA_FILE = Path.home() / ".baby_tracker" / "data.json"


def ensure_storage_directory(path: Path = DEFAULT_DATA_FILE) -> None:
    """Ensure that the parent directory for the storage file exists."""
    path.parent.mkdir(parents=True, exist_ok=True)


def load_data(path: Path = DEFAULT_DATA_FILE) -> Dict[str, Any]:
    """Load tracker data from *path*, returning an empty structure if missing."""
    if not path.exists():
        return {"feeds": [], "diapers": [], "growth": []}
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    # Ensure missing keys are present to avoid KeyError when older files are read.
    data.setdefault("feeds", [])
    data.setdefault("diapers", [])
    data.setdefault("growth", [])
    return data


def save_data(data: Dict[str, Any], path: Path = DEFAULT_DATA_FILE) -> None:
    """Persist *data* to *path* in JSON format."""
    ensure_storage_directory(path)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def append_entry(category: str, entry: Any, path: Path = DEFAULT_DATA_FILE) -> None:
    """Append *entry* to a *category* and persist the change."""
    data = load_data(path)
    data.setdefault(category, []).append(asdict(entry))
    save_data(data, path)


def list_entries(category: str | None = None, path: Path = DEFAULT_DATA_FILE) -> Dict[str, Any]:
    """Return entries filtered by *category* or all data if *category* is None."""
    data = load_data(path)
    if category:
        return {category: data.get(category, [])}
    return data
