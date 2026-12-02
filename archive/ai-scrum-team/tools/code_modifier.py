from __future__ import annotations

from pathlib import Path

from stores.task_store import TaskStore


TARGET_FILE = Path("sample_app/logging_utils.py")
DEFAULT_SOURCE = '''from __future__ import annotations


def format_log(level: str, message: str) -> str:
    return f"[{level}] {message}"
'''
UPDATED_SOURCE = '''from __future__ import annotations

from datetime import datetime


def format_log(level: str, message: str) -> str:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    normalized_level = level.upper()
    return f"{timestamp} [{normalized_level}] {message}"
'''


class CodeModifier:
    def __init__(self, base_dir: Path, task_store: TaskStore) -> None:
        self.base_dir = base_dir
        self.task_store = task_store

    def apply(self, task_id: str) -> dict:
        task_dir = self.task_store.ensure_task_dir(task_id)
        target_path = self.base_dir / TARGET_FILE
        target_path.parent.mkdir(parents=True, exist_ok=True)
        before_snapshot_path = task_dir / "before_logging_utils.py"
        after_snapshot_path = task_dir / "after_logging_utils.py"

        if not target_path.exists():
            target_path.write_text(DEFAULT_SOURCE, encoding="utf-8")

        current_source = target_path.read_text(encoding="utf-8")
        before_source = current_source if current_source != UPDATED_SOURCE else DEFAULT_SOURCE
        before_snapshot_path.write_text(before_source, encoding="utf-8")
        target_path.write_text(UPDATED_SOURCE, encoding="utf-8")
        after_snapshot_path.write_text(UPDATED_SOURCE, encoding="utf-8")

        plan = {
            "task_id": task_id,
            "target_file": TARGET_FILE.as_posix(),
            "change_summary": [
                "format_log を yyyy-MM-dd HH:mm:ss [LEVEL] message 形式へ統一",
                "ログレベルを大文字化して既存呼び出し側の挙動差分を最小化",
            ],
            "test_points": [
                "タイムスタンプが yyyy-MM-dd HH:mm:ss 形式で出力されること",
                "レベルが [LEVEL] 形式で表示されること",
                "message がそのまま末尾に連結されること",
            ],
        }
        modified_files = {
            "task_id": task_id,
            "files": [TARGET_FILE.as_posix()],
        }

        plan_path = self.task_store.write_json(task_dir, "code_change_plan.json", plan)
        modified_files_path = self.task_store.write_json(task_dir, "modified_files.json", modified_files)

        return {
            "task_id": task_id,
            "modified_files": modified_files["files"],
            "plan_path": plan_path.as_posix(),
            "modified_files_path": modified_files_path.as_posix(),
            "before_snapshot_path": before_snapshot_path.as_posix(),
            "after_snapshot_path": after_snapshot_path.as_posix(),
            "change_summary": plan["change_summary"],
            "test_points": plan["test_points"],
        }
