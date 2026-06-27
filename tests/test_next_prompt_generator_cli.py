from __future__ import annotations

import json
from pathlib import Path

import pytest

from governance.next_prompt_generator import main


def _base_review_result(decision: str = "ok", next_action: str = "proceed_to_next_task") -> dict:
    return {
        "review_id": "REVIEW-S12-T10-001",
        "run_id": "RUN-S12-T10",
        "decision": decision,
        "decision_reason": "Minimum governance review result for CLI draft generation.",
        "next_action": next_action,
        "next_task_candidate": "Sprint 12 Task 10: next prompt generator minimum CLI",
        "human_notes": [
            "Human PM must verify this draft before using it.",
            "This draft is not a formal approval.",
        ],
        "next_prompt_inputs": {
            "previous_task_result": ["next prompt generator minimum utility was completed"],
            "constraints_to_carry_forward": [
                "Do not auto-approve or auto-invoke Cline.",
                "Do not save secrets or prompt internals.",
            ],
            "allowed_files": [
                "governance/next_prompt_generator.py",
                "tests/test_next_prompt_generator_cli.py",
            ],
            "forbidden_files": [
                "governance/external_executor_converter.py",
                "schemas/",
                "runs/",
            ],
            "required_checks": [
                "git status --short",
                "python -m pytest tests/test_next_prompt_generator.py tests/test_next_prompt_generator_cli.py -q",
            ],
        },
    }


def _write_review_result(tmp_path: Path, payload: dict) -> Path:
    path = tmp_path / "review_result.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def test_cli_generates_draft_successfully(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    review_result_path = _write_review_result(tmp_path, _base_review_result())
    output_path = tmp_path / "next_cline_prompt_draft.md"

    exit_code = main(["--review-result", str(review_result_path), "--output", str(output_path)])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert output_path.exists()
    assert "Generated next prompt draft" in captured.out
    assert f"Output path: {output_path}" in captured.out
    assert "Warning count: 0" in captured.out

    content = output_path.read_text(encoding="utf-8")
    assert "# Next Cline Prompt Draft" in content
    assert "## Human PM確認" in content


def test_cli_returns_non_zero_when_generation_fails(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    payload = _base_review_result(decision="ok", next_action="create_patch_task")
    review_result_path = _write_review_result(tmp_path, payload)
    output_path = tmp_path / "next_cline_prompt_draft.md"

    exit_code = main(["--review-result", str(review_result_path), "--output", str(output_path)])

    captured = capsys.readouterr()
    assert exit_code == 1
    assert output_path.exists() is False
    assert "Failed to generate next prompt draft" in captured.err
    assert "decision_next_action_mismatch" in captured.err


def test_cli_requires_arguments() -> None:
    with pytest.raises(SystemExit) as exc_info:
        main([])

    assert exc_info.value.code != 0


def test_cli_does_not_auto_add_approval_status_approved(tmp_path: Path) -> None:
    review_result_path = _write_review_result(tmp_path, _base_review_result())
    output_path = tmp_path / "next_cline_prompt_draft.md"

    exit_code = main(["--review-result", str(review_result_path), "--output", str(output_path)])

    assert exit_code == 0
    content = output_path.read_text(encoding="utf-8")
    assert "approval_status: approved" not in content
    assert '"approval_status": "approved"' not in content


def test_cli_accepts_string_previous_task_result_for_sample_run_compatibility(
    tmp_path: Path,
) -> None:
    payload = _base_review_result()
    payload["next_prompt_inputs"]["previous_task_result"] = "ok"
    review_result_path = _write_review_result(tmp_path, payload)
    output_path = tmp_path / "next_cline_prompt_draft.md"

    exit_code = main(["--review-result", str(review_result_path), "--output", str(output_path)])

    assert exit_code == 0
    content = output_path.read_text(encoding="utf-8")
    assert "### previous_task_result" in content
    assert "- ok" in content
