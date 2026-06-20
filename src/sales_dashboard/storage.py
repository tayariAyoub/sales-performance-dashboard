"""Small JSON repository with safe atomic writes."""

from __future__ import annotations
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any


class JsonRepository:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as error:
            raise ValueError(f"Could not read data file: {error}") from error
        if not isinstance(data, list):
            raise ValueError("Data file must contain a JSON list.")
        return data

    def save(self, records: list[dict[str, Any]]) -> None:
        with NamedTemporaryFile("w", encoding="utf-8", delete=False, dir=self.path.parent) as handle:
            json.dump(records, handle, indent=2, ensure_ascii=False)
            temporary = Path(handle.name)
        temporary.replace(self.path)
