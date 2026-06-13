from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from tools.test_runner import ALLOWED_COMMAND, TestRunner


def test_test_runner_generates_test_result_json(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("AI_SCRUM_AGENT_MODE", "llm")
    monkeypatch.setenv("OPENAI_API_KEY", "dummy-secret")

    def fake_run(command, cwd, env, capture_output, text, check):
        assert command == ["pytest", "-q"]
        assert cwd == tmp_path
        assert env["AI_SCRUM_AGENT_MODE"] == "mock"
        assert "OPENAI_API_KEY" not in env
        assert capture_output is True
        assert text is True
        assert check is False
        return subprocess.CompletedProcess(command, 0, stdout="2 passed", stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)

    runner = TestRunner(tmp_path)
    result, output_path = runner.generate(tmp_path)
    saved = json.loads(output_path.read_text(encoding="utf-8"))

    assert output_path.exists()
    assert result["status"] == "passed"
    assert saved["command"] == "pytest -q"
    assert saved["exit_code"] == 0
    assert saved["stdout"] == "2 passed"
    assert os.environ.get("AI_SCRUM_AGENT_MODE") == "llm"
    assert os.environ.get("OPENAI_API_KEY") == "dummy-secret"


def test_test_runner_uses_only_pytest_command() -> None:
    assert ALLOWED_COMMAND == ["pytest", "-q"]


def test_test_runner_handles_missing_pytest_without_crashing(monkeypatch, tmp_path: Path) -> None:
    def fake_run(command, cwd, env, capture_output, text, check):
        raise FileNotFoundError("pytest not found")

    monkeypatch.setattr(subprocess, "run", fake_run)

    runner = TestRunner(tmp_path)
    result, output_path = runner.generate(tmp_path)

    assert output_path.exists()
    assert result["status"] == "skipped"
    assert result["exit_code"] == -1