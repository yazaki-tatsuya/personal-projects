from __future__ import annotations

import json
from pathlib import Path

from governance.next_prompt_generator import generate_next_prompt_draft


def _base_review_result(decision: str = "ok", next_action: str = "proceed_to_next_task") -> dict:
    return {
        "review_id": "REVIEW-S12-T9-001",
        "run_id": "RUN-S12-T9",
        "decision": decision,
        "decision_reason": "Minimum governance review result for next prompt generation.",
        "next_action": next_action,
        "next_task_candidate": "Sprint 12 Task 10: CLI integration",
        "human_notes": [
            "Human PM must verify this draft before using it.",
            "This draft is not a formal approval.",
        ],
        "next_prompt_inputs": {
            "previous_task_result": ["next prompt generator minimum implementation was completed"],
            "constraints_to_carry_forward": [
                "Do not auto-approve or auto-invoke Cline.",
                "Do not save secrets or prompt internals.",
            ],
            "allowed_files": [
                "governance/next_prompt_generator.py",
                "tests/test_next_prompt_generator.py",
            ],
            "forbidden_files": [
                "governance/external_executor_converter.py",
                "schemas/",
                "runs/",
            ],
            "required_checks": [
                "git status --short",
                "python -m pytest tests/test_next_prompt_generator.py -q",
            ],
        },
    }


def _write_review_result(tmp_path: Path, payload: dict) -> Path:
    path = tmp_path / "review_result.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def test_generate_ok_prompt_draft(tmp_path: Path) -> None:
    review_result_path = _write_review_result(tmp_path, _base_review_result())
    output_path = tmp_path / "next_cline_prompt_draft.md"

    result = generate_next_prompt_draft(review_result_path, output_path)

    assert result.success is True
    assert output_path.exists()
    content = output_path.read_text(encoding="utf-8")
    assert "# Next Cline Prompt Draft" in content
    assert "Next Task draft" in content
    assert "## Human PM確認" in content
    assert "## 安全境界" in content
    assert "## changes.diff 作成" in content
    assert "前Taskのレビュー結果は `ok` でした。" in content


def test_generate_needs_fix_prompt_draft(tmp_path: Path) -> None:
    payload = _base_review_result(decision="needs_fix", next_action="create_patch_task")
    payload["next_task_candidate"] = None
    review_result_path = _write_review_result(tmp_path, payload)
    output_path = tmp_path / "next_cline_prompt_draft.md"

    result = generate_next_prompt_draft(review_result_path, output_path)

    assert result.success is True
    content = output_path.read_text(encoding="utf-8")
    assert "Patch Task draft" in content
    assert "今回は次Taskへ進みません。" in content
    assert "追加実装禁止。" in content
    assert "## changes.diff 作成" in content


def test_generate_stop_prompt_draft(tmp_path: Path) -> None:
    payload = _base_review_result(decision="stop", next_action="stop_and_investigate")
    payload["next_task_candidate"] = None
    payload["next_prompt_inputs"]["allowed_files"] = []
    review_result_path = _write_review_result(tmp_path, payload)
    output_path = tmp_path / "next_cline_prompt_draft.md"

    result = generate_next_prompt_draft(review_result_path, output_path)

    assert result.success is True
    content = output_path.read_text(encoding="utf-8")
    assert "Investigation Task draft" in content
    assert "Patch Task にも進みません。" in content
    assert "実装変更禁止。" in content
    assert "## changes.diff 作成" not in content


def test_does_not_generate_when_decision_and_next_action_mismatch(tmp_path: Path) -> None:
    payload = _base_review_result(decision="ok", next_action="create_patch_task")
    review_result_path = _write_review_result(tmp_path, payload)
    output_path = tmp_path / "next_cline_prompt_draft.md"

    result = generate_next_prompt_draft(review_result_path, output_path)

    assert result.success is False
    assert output_path.exists() is False
    assert result.errors


def test_does_not_generate_when_required_field_is_missing(tmp_path: Path) -> None:
    payload = _base_review_result()
    del payload["decision_reason"]
    review_result_path = _write_review_result(tmp_path, payload)
    output_path = tmp_path / "next_cline_prompt_draft.md"

    result = generate_next_prompt_draft(review_result_path, output_path)

    assert result.success is False
    assert output_path.exists() is False
    assert any(error.code == "missing_required_field" for error in result.errors)


def test_does_not_generate_when_forbidden_key_exists(tmp_path: Path) -> None:
    payload = _base_review_result()
    payload["raw_prompt"] = "should not be present"
    review_result_path = _write_review_result(tmp_path, payload)
    output_path = tmp_path / "next_cline_prompt_draft.md"

    result = generate_next_prompt_draft(review_result_path, output_path)

    assert result.success is False
    assert output_path.exists() is False
    assert any(error.code == "forbidden_key_detected" for error in result.errors)


def test_returns_warning_when_forbidden_files_is_empty(tmp_path: Path) -> None:
    payload = _base_review_result()
    payload["next_prompt_inputs"]["forbidden_files"] = []
    review_result_path = _write_review_result(tmp_path, payload)
    output_path = tmp_path / "next_cline_prompt_draft.md"

    result = generate_next_prompt_draft(review_result_path, output_path)

    assert result.success is True
    assert any(warning.code == "forbidden_files_empty" for warning in result.warnings)
    content = output_path.read_text(encoding="utf-8")
    assert "## Warnings" in content


def test_returns_warning_when_required_checks_is_empty(tmp_path: Path) -> None:
    payload = _base_review_result()
    payload["next_prompt_inputs"]["required_checks"] = []
    review_result_path = _write_review_result(tmp_path, payload)
    output_path = tmp_path / "next_cline_prompt_draft.md"

    result = generate_next_prompt_draft(review_result_path, output_path)

    assert result.success is True
    assert any(warning.code == "required_checks_empty" for warning in result.warnings)
    content = output_path.read_text(encoding="utf-8")
    assert "## Human PM確認" in content


def test_always_includes_human_pm_checklist(tmp_path: Path) -> None:
    review_result_path = _write_review_result(tmp_path, _base_review_result())
    output_path = tmp_path / "next_cline_prompt_draft.md"

    result = generate_next_prompt_draft(review_result_path, output_path)

    assert result.success is True
    content = output_path.read_text(encoding="utf-8")
    assert "## Human PM確認" in content
    assert "この確認欄は正式承認ではありません。" in content


def test_does_not_auto_add_approval_status_approved(tmp_path: Path) -> None:
    review_result_path = _write_review_result(tmp_path, _base_review_result())
    output_path = tmp_path / "next_cline_prompt_draft.md"

    result = generate_next_prompt_draft(review_result_path, output_path)

    assert result.success is True
    content = output_path.read_text(encoding="utf-8")
    assert "approval_status: approved" not in content
    assert '"approval_status": "approved"' not in content
    assert "`approval_status = approved` を意味しない。" in content