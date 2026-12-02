from __future__ import annotations

import json
from pathlib import Path

from stores.review_summary_generator import ReviewSummaryGenerator


def _write_review_artifacts(task_dir: Path, *, acceptance_status: str = "satisfied", test_status: str = "passed", code_review_text: str | None = None) -> None:
    (task_dir / "qa_report.md").write_text(
        """# QA Report

## テスト観点
- ログ形式確認
- 回帰確認
""",
        encoding="utf-8",
    )
    (task_dir / "code_review.md").write_text(
        code_review_text
        or """# Code Review

## 良い点
- 変更範囲が限定的

## 懸念点
- 軽微な確認事項あり
""",
        encoding="utf-8",
    )
    (task_dir / "acceptance_check.json").write_text(
        json.dumps(
            {
                "task_id": "TASK-0001",
                "work_item_id": 12345,
                "criteria_results": [
                    {
                        "criterion": "ログ出力形式が yyyy-MM-dd HH:mm:ss [LEVEL] message の形式になっていること",
                        "status": acceptance_status,
                        "reason": "test",
                        "evidence": ["e1"],
                    }
                ],
                "overall_status": acceptance_status,
                "remaining_questions": [],
                "created_at": "2026-01-01T00:00:00+00:00",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    (task_dir / "test_result.json").write_text(
        json.dumps(
            {
                "command": "pytest -q",
                "exit_code": 0 if test_status == "passed" else 1,
                "stdout": "ok",
                "stderr": "",
                "status": test_status,
                "created_at": "2026-01-01T00:00:00+00:00",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    (task_dir / "pr_draft.md").write_text(
        """# PR Draft

## 変更内容
- ログフォーマット統一
""",
        encoding="utf-8",
    )
    (task_dir / "git_diff.patch").write_text(
        "+ normalized_level = level.upper()\n+ return f\"2026-01-01 00:00:00 [INFO] message\"\n",
        encoding="utf-8",
    )


def test_review_summary_generator_creates_review_summary_when_files_exist(tmp_path: Path) -> None:
    _write_review_artifacts(tmp_path)
    generator = ReviewSummaryGenerator()

    summary_path = generator.generate(
        task_dir=tmp_path,
        task={"task_id": "TASK-0001", "title": "ログ出力形式を統一する"},
        work_item={"id": 12345, "title": "ログ出力形式を統一する"},
    )

    content = summary_path.read_text(encoding="utf-8")
    assert summary_path.exists()
    assert "# Review Summary" in content
    assert "## 対象Task" in content
    assert "## QA結果" in content
    assert "## Code Review結果" in content


def test_review_summary_generator_does_not_crash_when_some_files_are_missing(tmp_path: Path) -> None:
    generator = ReviewSummaryGenerator()

    summary_path = generator.generate(
        task_dir=tmp_path,
        task={"task_id": "TASK-0002", "title": "missing artifacts"},
        work_item={"id": 99999, "title": "missing artifacts"},
    )

    content = summary_path.read_text(encoding="utf-8")
    assert summary_path.exists()
    assert "未生成" in content or "確認不可" in content
    assert "- 判定: needs_human_review" in content


def test_review_summary_generator_lists_not_performed_items(tmp_path: Path) -> None:
    _write_review_artifacts(tmp_path)
    generator = ReviewSummaryGenerator()

    content = generator.generate(
        task_dir=tmp_path,
        task={"task_id": "TASK-0003"},
        work_item={"id": 12345, "title": "ログ出力形式を統一する"},
    ).read_text(encoding="utf-8")

    assert "- commit" in content
    assert "- push" in content
    assert "- merge" in content
    assert "- 実Azure DevOps PR作成" in content
    assert "- Azure/SaaS/DB操作" in content


def test_review_summary_generator_returns_proceed_with_caution_when_passed_and_acceptance_ok(tmp_path: Path) -> None:
    _write_review_artifacts(tmp_path, acceptance_status="satisfied", test_status="passed")
    generator = ReviewSummaryGenerator()

    content = generator.generate(
        task_dir=tmp_path,
        task={"task_id": "TASK-0004"},
        work_item={"id": 12345, "title": "ログ出力形式を統一する"},
    ).read_text(encoding="utf-8")

    assert "- 判定: proceed_with_caution" in content


def test_review_summary_generator_returns_needs_fix_when_failed_or_not_satisfied(tmp_path: Path) -> None:
    _write_review_artifacts(tmp_path, acceptance_status="not_satisfied", test_status="failed")
    generator = ReviewSummaryGenerator()

    content = generator.generate(
        task_dir=tmp_path,
        task={"task_id": "TASK-0005"},
        work_item={"id": 12345, "title": "ログ出力形式を統一する"},
    ).read_text(encoding="utf-8")

    assert "- 判定: needs_fix" in content
    assert "追加修正が必要" in content