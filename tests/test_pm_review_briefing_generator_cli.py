from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

import pytest

from governance.pm_review_briefing_generator import main


def _base_runtime() -> dict:
    return {
        "run_id": "RUN-S14-T2-7-001",
        "task_id": "TASK-S14-T2-7",
        "metadata": {"sprint": "Sprint 14", "task": "Task 2.7"},
    }


def _base_artifacts(
    qa_status: str = "passed",
    policy_status: str = "ok",
    approval_status: str = "not_requested",
) -> dict[str, object]:
    return {
        "runtime.json": _base_runtime(),
        "evidence.json": {"summary": "governance evidence summary"},
        "audit_event.jsonl": '{"event":"generated"}\n',
        "ai_artifact.json": {"summary": "ai artifact summary"},
        "qa_result.json": {"qa_status": qa_status, "summary": f"QA is {qa_status}"},
        "policy_decision.json": {"decision": policy_status, "summary": f"Policy is {policy_status}"},
        "approval.json": {
            "approval_status": approval_status,
            "summary": f"Approval is {approval_status}",
        },
        "human_summary.md": "# Human Summary\n\nGovernance output summary for Human PM review.\n",
    }


def _write_governance_dir(tmp_path: Path, payloads: dict[str, object]) -> Path:
    input_dir = tmp_path / "governance_output"
    input_dir.mkdir()
    for name, payload in payloads.items():
        target = input_dir / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(payload, dict):
            target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        else:
            target.write_text(str(payload), encoding="utf-8")
    return input_dir


def _ai_note_payloads(
    qa_note: str | None = None,
    policy_note: str | None = None,
    artifact_summary: str | None = None,
    next_prompt: str | None = None,
) -> dict[str, object]:
    payloads: dict[str, object] = {}
    if qa_note is not None:
        payloads["qa_review_note.md"] = qa_note
    if policy_note is not None:
        payloads["policy_review_note.md"] = policy_note
    if artifact_summary is not None:
        payloads["artifact_summary.md"] = artifact_summary
    if next_prompt is not None:
        payloads["next_cline_prompt.md"] = next_prompt
    return payloads


def test_cli_success_returns_zero_and_generates_output(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    input_dir = _write_governance_dir(tmp_path, _base_artifacts())
    output_path = tmp_path / "output" / "pm_review_briefing.md"

    exit_code = main(["--input", str(input_dir), "--output", str(output_path)])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert output_path.exists()
    assert "PM review briefing generated." in captured.out
    assert f"Output: {output_path}" in captured.out


def test_cli_success_prints_warning_count_and_warning_details(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    input_dir = _write_governance_dir(tmp_path, _base_artifacts())
    output_path = tmp_path / "output" / "pm_review_briefing.md"

    exit_code = main(["--input", str(input_dir), "--output", str(output_path)])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "Warnings: 5" in captured.out
    assert "- review_result_missing: Finalized review_result was not found." in captured.out
    assert "- qa_note_missing: Optional AI note artifact was not found: qa_review_note.md." in captured.out
    assert "- policy_note_missing: Optional AI note artifact was not found: policy_review_note.md." in captured.out
    assert "- artifact_summary_missing: Optional AI note artifact was not found: artifact_summary.md." in captured.out
    assert "- next_prompt_readiness_unknown: No next prompt artifact was found at next_cline_prompt.md or next_cline_prompt_draft.md." in captured.out


def test_cli_missing_required_artifact_returns_one_and_does_not_create_output(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    payloads = _base_artifacts()
    del payloads["qa_result.json"]
    input_dir = _write_governance_dir(tmp_path, payloads)
    output_path = tmp_path / "output" / "pm_review_briefing.md"

    exit_code = main(["--input", str(input_dir), "--output", str(output_path)])

    captured = capsys.readouterr()
    assert exit_code == 1
    assert output_path.exists() is False
    assert "PM review briefing generation failed." in captured.err
    assert "Errors: 1" in captured.err
    assert "- missing_required_artifact: Required governance artifact is missing: qa_result.json" in captured.err


def test_cli_existing_output_returns_one_and_does_not_overwrite(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    input_dir = _write_governance_dir(tmp_path, _base_artifacts())
    output_path = tmp_path / "output" / "pm_review_briefing.md"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("existing content\n", encoding="utf-8")

    exit_code = main(["--input", str(input_dir), "--output", str(output_path)])

    captured = capsys.readouterr()
    assert exit_code == 1
    assert "PM review briefing generation failed." in captured.err
    assert "output_already_exists" in captured.err
    assert output_path.read_text(encoding="utf-8") == "existing content\n"


def test_cli_output_does_not_include_briefing_status_approved(tmp_path: Path) -> None:
    input_dir = _write_governance_dir(tmp_path, _base_artifacts())
    output_path = tmp_path / "output" / "pm_review_briefing.md"

    exit_code = main(["--input", str(input_dir), "--output", str(output_path)])

    assert exit_code == 0
    content = output_path.read_text(encoding="utf-8")
    assert "Briefing status: approved" not in content


def test_python_m_cli_executes_successfully(tmp_path: Path) -> None:
    input_dir = _write_governance_dir(tmp_path, _base_artifacts())
    output_path = tmp_path / "output" / "pm_review_briefing.md"

    completed = subprocess.run(
        [
            sys.executable,
            "-m",
            "governance.pm_review_briefing_generator",
            "--input",
            str(input_dir),
            "--output",
            str(output_path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert completed.returncode == 0
    assert output_path.exists()
    assert "PM review briefing generated." in completed.stdout
    assert "Warnings:" in completed.stdout


def test_cli_success_with_ai_notes_includes_integration_sections(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    payloads = _base_artifacts()
    payloads.update(
        _ai_note_payloads(
            qa_note="# QA Review Note\n\nStatus: passed\nDecision: qa_ok_candidate\n",
            policy_note="# Policy Review Note\n\nStatus: ok\nDecision: policy_ok_candidate\n",
            artifact_summary="# Artifact Summary\n\nStatus: ready_for_human_review\n",
            next_prompt="# Next Prompt\n\nAvailable for human review.\n",
        )
    )
    input_dir = _write_governance_dir(tmp_path, payloads)
    output_path = tmp_path / "output" / "pm_review_briefing.md"

    exit_code = main(["--input", str(input_dir), "--output", str(output_path)])

    captured = capsys.readouterr()
    content = output_path.read_text(encoding="utf-8")
    assert exit_code == 0
    assert output_path.exists()
    assert "PM review briefing generated." in captured.out
    assert "AI Note Integration Summary" in content
    assert "Policy Review Note Summary" in content
    assert "Artifact Summary Highlights" in content


def test_cli_missing_ai_notes_still_succeeds_and_shows_missing_unknown(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    input_dir = _write_governance_dir(tmp_path, _base_artifacts())
    output_path = tmp_path / "output" / "pm_review_briefing.md"

    exit_code = main(["--input", str(input_dir), "--output", str(output_path)])

    captured = capsys.readouterr()
    content = output_path.read_text(encoding="utf-8")
    assert exit_code == 0
    assert output_path.exists()
    assert "Warnings:" in captured.out
    assert "Missing / Unknown Evidence" in content
    assert "unknown evidence is not treated as low risk." in content


def test_cli_forbidden_content_in_ai_note_fails_and_does_not_create_output(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    payloads = _base_artifacts()
    payloads.update(_ai_note_payloads(qa_note="# QA Review Note\n\nOPENAI_API_KEY leaked\n"))
    input_dir = _write_governance_dir(tmp_path, payloads)
    output_path = tmp_path / "output" / "pm_review_briefing.md"

    exit_code = main(["--input", str(input_dir), "--output", str(output_path)])

    captured = capsys.readouterr()
    assert exit_code == 1
    assert output_path.exists() is False
    assert "forbidden_secret_assignment_detected" in captured.err
