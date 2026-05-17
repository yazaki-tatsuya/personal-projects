import json
from pathlib import Path

from orchestrator.task_builder import build_task


def test_task_builder_creates_task_from_sample_work_item() -> None:
    sample_path = Path("examples/sample_work_item.json")
    work_item = json.loads(sample_path.read_text(encoding="utf-8"))

    task = build_task(work_item, "TASK-20260517-001")

    assert task["task_id"] == "TASK-20260517-001"
    assert task["source_item"]["id"] == 12345
    assert "write_local_artifacts" in task["constraints"]["allowed_actions"]
