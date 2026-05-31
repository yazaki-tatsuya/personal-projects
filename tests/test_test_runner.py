from __future__ import annotations

import json
import subprocess
from pathlib import Path

from tools.test_runner import ALLOWED_COMMAND, TestRunner


def test_test_runner_generates_test_result_json(monkeypatch, tmp_path: Path) -> None:
    def fake_run(command, cwd, capture_output, text, check):
        assert command == ["pytest", "-q"]
        assert cwd == tmp_path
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


def test_test_runner_uses_only_pytest_command() -> None:
    assert ALLOWED_COMMAND == [sys.executable, "-m", "pytest", "-q"]


def test_test_runner_handles_missing_pytest_without_crashing(monkeypatch, tmp_path: Path) -> None:
    def fake_run(command, cwd, capture_output, text, check):
        raise FileNotFoundError("pytest not found")

    monkeypatch.setattr(subprocess, "run", fake_run)

    runner = TestRunner(tmp_path)
    result, output_path = runner.generate(tmp_path)

    assert output_path.exists()
    assert result["status"] == "skipped"
    assert result["exit_code"] == -1