from __future__ import annotations

import json
import re
from pathlib import Path

from stores.task_store import TaskStore
from tools.code_modifier import CodeModifier
from tools.code_modifier import DEFAULT_SOURCE


def test_code_modifier_updates_logging_utils(tmp_path: Path) -> None:
    base_dir = tmp_path
    task_store = TaskStore(base_dir / "artifacts")
    modifier = CodeModifier(base_dir, task_store)

    result = modifier.apply("TASK-0001")

    source = (base_dir / "sample_app" / "logging_utils.py").read_text(encoding="utf-8")
    assert "%Y-%m-%d %H:%M:%S" in source
    assert "[{normalized_level}]" in source

    plan = json.loads((base_dir / result["plan_path"]).read_text(encoding="utf-8"))
    assert plan["target_file"] == "sample_app/logging_utils.py"
    assert (base_dir / result["before_snapshot_path"]).exists()
    assert (base_dir / result["after_snapshot_path"]).exists()
    assert (base_dir / result["before_snapshot_path"]).read_text(encoding="utf-8") == DEFAULT_SOURCE


def test_modified_logging_function_formats_expected_structure(tmp_path: Path) -> None:
    base_dir = tmp_path
    task_store = TaskStore(base_dir / "artifacts")
    modifier = CodeModifier(base_dir, task_store)
    modifier.apply("TASK-0002")

    namespace: dict = {}
    exec((base_dir / "sample_app" / "logging_utils.py").read_text(encoding="utf-8"), namespace)
    formatted = namespace["format_log"]("info", "hello")

    assert re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} \[INFO\] hello", formatted)
