from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path


class AuditLogger:
    def __init__(self, logs_root: Path) -> None:
        self.logs_root = logs_root

    def log(
        self,
        task_id: str,
        event_type: str,
        actor: str,
        action: str,
        input_data: dict | None = None,
        output_data: dict | None = None,
        result: str = "success",
        error: str | None = None,
        related_artifacts: list[str] | None = None,
    ) -> Path:
        task_log_dir = self.logs_root / task_id
        task_log_dir.mkdir(parents=True, exist_ok=True)
        log_path = task_log_dir / "audit_log.jsonl"

        event = {
            "event_id": str(uuid.uuid4()),
            "task_id": task_id,
            "event_type": event_type,
            "actor": actor,
            "action": action,
            "input": input_data or {},
            "output": output_data or {},
            "result": result,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "error": error,
            "related_artifacts": related_artifacts or [],
        }

        with log_path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(event, ensure_ascii=False) + "\n")

        return log_path

