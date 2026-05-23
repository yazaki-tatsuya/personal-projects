from __future__ import annotations

from pathlib import Path

from tools.pr_draft_generator import PRDraftGenerator


def test_pr_draft_generator_creates_markdown(tmp_path: Path) -> None:
    generator = PRDraftGenerator()
    task_dir = tmp_path / "artifacts" / "TASK-0001"
    task_dir.mkdir(parents=True)

    path = generator.generate(
        task_dir=task_dir,
        task={"task_id": "TASK-0001"},
        work_item={"id": 12345, "title": "Update logging format", "description": "Adjust local logging output"},
        modified_files=["sample_app/logging_utils.py"],
        change_summary=["ログ形式を統一"],
        test_points=["フォーマット確認"],
        risks=["追加の統合確認が未実施"],
    )

    content = path.read_text(encoding="utf-8")
    assert "# PR Draft" in content
    assert "## 今回実施していないこと" in content
    assert "- commit" in content
    assert "sample_app/logging_utils.py" in content
    assert "## 人間PMへの確認事項" in content
