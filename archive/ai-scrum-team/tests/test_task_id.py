from datetime import datetime
from pathlib import Path

from orchestrator.task_id import generate_task_id


def test_generate_task_id_format(tmp_path: Path) -> None:
    task_id = generate_task_id(tmp_path, now=datetime(2026, 5, 17, 10, 0, 0))
    assert task_id == "TASK-20260517-001"

