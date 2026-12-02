from __future__ import annotations

import json
from pathlib import Path

from tools.acceptance_checker import AcceptanceCriteriaChecker


def test_acceptance_checker_generates_criteria_results(tmp_path: Path) -> None:
    diff_path = tmp_path / "git_diff.patch"
    diff_path.write_text(
        """diff --git a/sample_app/logging_utils.py b/sample_app/logging_utils.py
+    timestamp = datetime.now().strftime(\"%Y-%m-%d %H:%M:%S\")
+    normalized_level = level.upper()
""",
        encoding="utf-8",
    )
    pr_path = tmp_path / "pr_draft.md"
    pr_path.write_text(
        """# PR Draft

## 変更内容
- ログフォーマット統一

## テスト観点
- ログ形式確認

## リスク・確認事項
- 軽微な回帰確認が必要
""",
        encoding="utf-8",
    )
    work_item = json.loads(Path("examples/sample_work_item.json").read_text(encoding="utf-8"))

    checker = AcceptanceCriteriaChecker()
    result, output_path = checker.generate(
        task_dir=tmp_path,
        task_id="TASK-0001",
        work_item=work_item,
        diff_path=diff_path.as_posix(),
        pr_draft_path=pr_path.as_posix(),
    )

    assert output_path.exists()
    assert result["task_id"] == "TASK-0001"
    assert result["work_item_id"] == 12345
    assert len(result["criteria_results"]) >= 3
    assert all("criterion" in item for item in result["criteria_results"])
    assert all("status" in item for item in result["criteria_results"])
    assert all("reason" in item for item in result["criteria_results"])
    assert all("evidence" in item for item in result["criteria_results"])