from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

import pytest

from governance.artifact_summary_generator import main


def _base_runtime() -> dict:
    return {
        "run_id": "RUN-S14-T5-5-CLI-001",
        "task_id": "Sprint 14 Task 5.5 CLI",
        "metadata": {"sprint": "Sprint 14", "task": "Task 5.5 CLI"},
    }


def _base_artifacts() -> dict[str, object]:
    return {
        "runtime.json": _base_runtime(),
        "evidence.json": {"summary": "evidence summary"},
        "ai_artifact.json": {"summary": "ai artifact summary"},
        "qa_result.json": {"qa_status": "passed", "decision": "qa_ok_candidate"},
        "policy_decision.json": {"policy_status": "ok", "decision": "policy_ok_candidate"},
        "approval.json": {"approval_status": "not_requested"},
        "audit_event.jsonl": '{"event":"generated"}\n',
        "human_summary.md": "# Human Summary\n\nSummary for CLI test.\n",
        "test_result.txt": "================ 264 passed in 12.34s ================\n",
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


def test_cli_success_returns_zero_and_generates_output(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    input_dir = _write_governance_dir(tmp_path, _base_artifacts())
    output_path = tmp_path / "output" / "artifact_summary.md"

    exit_code = main(["--input", str(input_dir), "--output", str(output_path)])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert output_path.exists()
    assert "Artifact summary generated." in captured.out


def test_cli_warning_display_keeps_exit_code_zero(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    payloads = _base_artifacts()
    del payloads["test_result.txt"]
    input_dir = _write_governance_dir(tmp_path, payloads)
    output_path = tmp_path / "output" / "artifact_summary.md"

    exit_code = main(["--input", str(input_dir), "--output", str(output_path)])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "Warnings:" in captured.out


def test_cli_error_returns_one_for_json_parse_failure(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    input_dir = tmp_path / "governance_output"
    input_dir.mkdir()
    for name, payload in _base_artifacts().items():
        target = input_dir / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if name == "qa_result.json":
            target.write_text("{not valid json", encoding="utf-8")
        elif isinstance(payload, dict):
            target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        else:
            target.write_text(str(payload), encoding="utf-8")
    output_path = tmp_path / "output" / "artifact_summary.md"

    exit_code = main(["--input", str(input_dir), "--output", str(output_path)])

    captured = capsys.readouterr()
    assert exit_code == 1
    assert output_path.exists() is False
    assert "Artifact summary generation failed." in captured.err
    assert "json_parse_failed" in captured.err


def test_cli_existing_output_returns_one_and_does_not_overwrite(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    input_dir = _write_governance_dir(tmp_path, _base_artifacts())
    output_path = tmp_path / "output" / "artifact_summary.md"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("existing content\n", encoding="utf-8")

    exit_code = main(["--input", str(input_dir), "--output", str(output_path)])

    captured = capsys.readouterr()
    assert exit_code == 1
    assert "Artifact summary generation failed." in captured.err
    assert "output_already_exists" in captured.err
    assert output_path.read_text(encoding="utf-8") == "existing content\n"


def test_python_m_cli_executes_successfully(tmp_path: Path) -> None:
    input_dir = _write_governance_dir(tmp_path, _base_artifacts())
    output_path = tmp_path / "output" / "artifact_summary.md"

    completed = subprocess.run(
        [
            sys.executable,
            "-m",
            "governance.artifact_summary_generator",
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
    assert "Artifact summary generated." in completed.stdout