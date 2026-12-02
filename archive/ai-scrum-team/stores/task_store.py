from __future__ import annotations

import json
from pathlib import Path


class TaskStore:
    def __init__(self, artifacts_root: Path) -> None:
        self.artifacts_root = artifacts_root

    def ensure_task_dir(self, task_id: str) -> Path:
        task_dir = self.artifacts_root / task_id
        task_dir.mkdir(parents=True, exist_ok=True)
        return task_dir

    def write_json(self, task_dir: Path, filename: str, data: dict) -> Path:
        path = task_dir / filename
        with path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
        return path

