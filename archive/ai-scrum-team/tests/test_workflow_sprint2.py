from __future__ import annotations

import builtins
import json
import os
from pathlib import Path

from orchestrator.workflow import Sprint1Workflow


def _run_workflow_with_decision(
    monkeypatch,
    tmp_path: Path,
    selection: str,
    reason: str = "test",
    env: dict[str, str | None] | None = None,
) -> tuple[dict, Path]:
    base_dir = tmp_path
    source_examples = Path("examples")
    target_examples = base_dir / "examples"
    target_examples.mkdir(parents=True, exist_ok=True)
    (target_examples / "sample_work_item.json").write_text(
        (source_examples / "sample_work_item.json").read_text(encoding="utf-8"),
        encoding="utf-8",
    )

    if env:
        for key, value in env.items():
            if value is None:
                monkeypatch.delenv(key, raising=False)
            else:
                monkeypatch.setenv(key, value)

    inputs = iter([selection, reason])
    monkeypatch.setattr(builtins, "input", lambda _: next(inputs))

    workflow = Sprint1Workflow(base_dir)
    result = workflow.run(12345)
    return result, base_dir


def test_workflow_runs_code_change_flow_only_on_approve(monkeypatch, tmp_path: Path) -> None:
    result, base_dir = _run_workflow_with_decision(monkeypatch, tmp_path, "1", "approve for local change")

    task_dir = Path(result["artifacts_dir"])
    assert (task_dir / "code_change_plan.json").exists()
    assert (task_dir / "modified_files.json").exists()
    assert (task_dir / "git_diff.patch").exists()
    assert (task_dir / "pr_draft.md").exists()
    assert (task_dir / "qa_report.md").exists()
    assert (task_dir / "code_review.md").exists()
    assert (task_dir / "acceptance_check.json").exists()
    assert (task_dir / "test_result.json").exists()
    assert (task_dir / "review_summary.md").exists()
    assert (task_dir / "human_summary.md").exists()
    assert (task_dir / "before_logging_utils.py").exists()
    assert (task_dir / "after_logging_utils.py").exists()

    diff_text = (task_dir / "git_diff.patch").read_text(encoding="utf-8")
    assert "--- before_logging_utils.py" in diff_text or "diff --git" in diff_text
    assert "+    normalized_level = level.upper()" in diff_text or "[INFO]" in diff_text

    summary = (task_dir / "human_summary.md").read_text(encoding="utf-8")
    assert "## 11. コード修正結果" in summary
    assert "- 実施有無: 実施" in summary
    assert "## 14. QA・レビュー結果" in summary
    assert "## 15. 実PR作成に進む前の判断" in summary
    assert (task_dir / "qa_report.md").as_posix() in summary
    assert (task_dir / "review_summary.md").as_posix() in summary
    assert "実PR作成に進めるか:" in summary
    assert "今回の実行で引き続き対象外とした操作" in summary
    assert "- commit" in summary
    assert "- push" in summary
    assert "- merge" in summary
    assert "- 実Azure DevOps PR作成" in summary
    assert "- Azure/SaaS/DB操作" in summary
    assert "- 本番反映" in summary
    assert "実コード変更" not in summary
    assert "Pull Request作成" not in summary
    assert "追加修正が必要か: いいえ" not in summary

    review_summary = (task_dir / "review_summary.md").read_text(encoding="utf-8")
    assert "# Review Summary" in review_summary

    audit_log = (base_dir / "logs" / result["task_id"] / "audit_log.jsonl").read_text(encoding="utf-8")
    assert '"event_type": "code_change_planned"' in audit_log
    assert '"event_type": "code_modified"' in audit_log
    assert '"event_type": "git_diff_generated"' in audit_log
    assert '"event_type": "pr_draft_generated"' in audit_log
    assert '"event_type": "qa_report_generated"' in audit_log
    assert '"event_type": "code_review_generated"' in audit_log
    assert '"event_type": "acceptance_checked"' in audit_log
    assert '"event_type": "tests_executed"' in audit_log
    assert '"event_type": "review_summary_generated"' in audit_log


def test_workflow_skips_code_change_for_non_approve_decisions(monkeypatch, tmp_path: Path) -> None:
    for selection in ("2", "3", "4"):
        case_dir = tmp_path / f"case_{selection}"
        result, base_dir = _run_workflow_with_decision(monkeypatch, case_dir, selection, "skip code change")
        task_dir = Path(result["artifacts_dir"])

        assert not (task_dir / "code_change_plan.json").exists()
        assert not (task_dir / "modified_files.json").exists()
        assert not (task_dir / "git_diff.patch").exists()
        assert not (task_dir / "pr_draft.md").exists()
        assert not (task_dir / "qa_report.md").exists()
        assert not (task_dir / "code_review.md").exists()
        assert not (task_dir / "acceptance_check.json").exists()
        assert not (task_dir / "test_result.json").exists()
        assert not (task_dir / "review_summary.md").exists()
        assert (task_dir / "human_summary.md").exists()

        summary = (task_dir / "human_summary.md").read_text(encoding="utf-8")
        assert "- 実施有無: 未実施" in summary
        assert "## 14. QA・レビュー結果" in summary
        assert "## 15. 実PR作成に進む前の判断" in summary
        assert "QA Report: 未生成" in summary
        assert "Review Summary: 未生成" in summary
        assert "今回の実行で引き続き対象外とした操作" in summary
        assert "実コード変更" not in summary
        assert "Pull Request作成" not in summary
        assert "追加修正が必要か: いいえ" not in summary

        audit_log = (base_dir / "logs" / result["task_id"] / "audit_log.jsonl").read_text(encoding="utf-8")
        assert '"event_type": "code_change_skipped"' in audit_log
        assert '"event_type": "review_skipped"' in audit_log


def test_workflow_default_runtime_preserves_orchestrator_output_shape(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.delenv("AI_SCRUM_AGENT_MODE", raising=False)
    monkeypatch.delenv("AI_SCRUM_LLM_MODEL", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    result, _ = _run_workflow_with_decision(monkeypatch, tmp_path, "2", "default runtime check")

    task_dir = Path(result["artifacts_dir"])
    task_breakdown = json.loads((task_dir / "task_breakdown.agent_output.json").read_text(encoding="utf-8"))

    assert set(task_breakdown) == {
        "task_id",
        "agent",
        "status",
        "summary",
        "outputs",
        "risks",
        "evidence",
        "created_at",
        "runtime",
    }
    assert task_breakdown["status"] == "completed"
    assert task_breakdown["outputs"]["breakdown"]
    assert task_breakdown["runtime"]["agent_runtime_mode"] == "mock"
    assert task_breakdown["runtime"]["external_api_called"] is False


def test_workflow_runs_with_mock_runtime_override(monkeypatch, tmp_path: Path) -> None:
    result, _ = _run_workflow_with_decision(
        monkeypatch,
        tmp_path,
        "2",
        "mock runtime override",
        env={
            "AI_SCRUM_AGENT_MODE": "mock",
            "OPENAI_API_KEY": None,
        },
    )

    task_dir = Path(result["artifacts_dir"])
    task_breakdown = json.loads((task_dir / "task_breakdown.agent_output.json").read_text(encoding="utf-8"))

    assert task_breakdown["status"] == "completed"
    assert all(not item.startswith("llm_error:") for item in task_breakdown["evidence"])
    assert task_breakdown["runtime"]["agent_runtime_mode"] == "mock"
    assert task_breakdown["runtime"]["actual_execution_mode"] == "mock"
    assert task_breakdown["runtime"]["external_api_called"] is False


def test_workflow_runs_with_llm_mode_without_api_key_using_fallback(monkeypatch, tmp_path: Path) -> None:
    result, _ = _run_workflow_with_decision(
        monkeypatch,
        tmp_path,
        "2",
        "llm fallback runtime",
        env={
            "AI_SCRUM_AGENT_MODE": "llm",
            "OPENAI_API_KEY": None,
        },
    )

    task_dir = Path(result["artifacts_dir"])
    task_breakdown = json.loads((task_dir / "task_breakdown.agent_output.json").read_text(encoding="utf-8"))
    audit_log = (tmp_path / "logs" / result["task_id"] / "audit_log.jsonl").read_text(encoding="utf-8")
    summary = (task_dir / "human_summary.md").read_text(encoding="utf-8")

    assert task_breakdown["status"] == "completed"
    assert task_breakdown["outputs"]["impact_scope"]
    assert any(item.startswith("llm_error:") for item in task_breakdown["evidence"])
    assert task_breakdown["runtime"]["agent_runtime_mode"] == "llm"
    assert task_breakdown["runtime"]["actual_execution_mode"] == "llm_fallback_to_mock"
    assert task_breakdown["runtime"]["fallback_used"] is True
    assert task_breakdown["runtime"]["llm_success"] is False
    assert task_breakdown["runtime"]["llm_error"] == "OPENAI_API_KEY is not configured."
    assert task_breakdown["runtime"]["external_api_called"] is False
    assert "## Orchestrator Agent実行情報" in summary
    assert "## Development Agent実行情報" in summary
    assert "- Runtime mode: llm" in summary
    assert "- Actual execution mode: llm_fallback_to_mock" in summary
    assert "- LLM success: False" in summary
    assert "- Fallback used: True" in summary
    assert "- External API called: False" in summary
    assert "- Sanitized error: OPENAI_API_KEY is not configured." in summary
    assert "- Runtime mode: mock" in summary
    assert "- Actual execution mode: mock" in summary
    assert "PROMPT_SECRET_SHOULD_NOT_BE_SAVED" not in summary
    assert "SYSTEM_PROMPT_SECRET_SHOULD_NOT_BE_SAVED" not in summary
    assert "raw_text" not in summary
    assert '"event_type": "agent_executed"' in audit_log
    assert '"actor": "development_agent"' in audit_log
    assert '"actual_execution_mode": "mock"' in audit_log or '"actual_execution_mode":"mock"' in audit_log
    assert '"runtime": {"agent_runtime_mode": "llm"' in audit_log or '"runtime":{"agent_runtime_mode":"llm"' in audit_log
    assert '"fallback_used": true' in audit_log or '"fallback_used":true' in audit_log
    assert '"external_api_called": false' in audit_log or '"external_api_called":false' in audit_log
    assert '"OPENAI_API_KEY is not configured."' in audit_log


def test_git_diff_tool_never_runs_commit_push_or_merge() -> None:
    source = Path("tools/git_diff_tool.py").read_text(encoding="utf-8")
    assert "git diff" in source
    assert "commit" not in source
    assert "push" not in source
    assert "merge" not in source
