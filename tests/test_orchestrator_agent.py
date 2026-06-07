from __future__ import annotations

import json
from pathlib import Path

import orchestrator.main as orchestrator_main
from agents.agent_runtime import AgentRuntime
from agents.orchestrator_agent import OrchestratorAgent
from orchestrator.task_builder import build_task


def _load_sample_task_and_work_item() -> tuple[dict, dict]:
    sample_path = Path("examples/sample_work_item.json")
    work_item = json.loads(sample_path.read_text(encoding="utf-8"))
    task = build_task(work_item, "TASK-20260517-ORCH")
    return task, work_item


def _assert_common_agent_output_shape(result: dict) -> None:
    assert result["task_id"] == "TASK-20260517-ORCH"
    assert result["agent"]["name"] == "orchestrator-agent"
    assert result["agent"]["role"] == "task_breakdown"
    assert result["agent"]["version"] == "0.1.0"
    assert result["status"] == "completed"
    assert isinstance(result["summary"], str)
    assert isinstance(result["outputs"], dict)
    assert isinstance(result["risks"], list)
    assert isinstance(result["evidence"], list)
    assert isinstance(result["created_at"], str)
    assert isinstance(result["runtime"], dict)


def test_orchestrator_agent_without_runtime_keeps_legacy_behavior() -> None:
    task, work_item = _load_sample_task_and_work_item()

    result = OrchestratorAgent().execute(task, work_item)

    _assert_common_agent_output_shape(result)
    assert "breakdown" in result["outputs"]
    assert "impact_scope" in result["outputs"]
    assert "prerequisites" in result["outputs"]
    assert "open_questions" in result["outputs"]
    assert all(not item.startswith("llm_error:") for item in result["evidence"])
    assert result["runtime"] == {
        "agent_runtime_mode": "mock",
        "actual_execution_mode": "mock",
        "llm_provider": None,
        "llm_model": None,
        "llm_success": False,
        "llm_error": None,
        "fallback_used": False,
        "external_api_called": False,
    }


def test_orchestrator_agent_with_mock_runtime_keeps_output_contract() -> None:
    task, work_item = _load_sample_task_and_work_item()
    runtime = AgentRuntime(mode="mock")

    result = OrchestratorAgent(runtime=runtime).execute(task, work_item)

    _assert_common_agent_output_shape(result)
    assert result["outputs"]["breakdown"]
    assert all(not item.startswith("llm_error:") for item in result["evidence"])
    assert result["runtime"]["agent_runtime_mode"] == "mock"
    assert result["runtime"]["actual_execution_mode"] == "mock"
    assert result["runtime"]["llm_provider"] == "openai"
    assert result["runtime"]["llm_model"] == "gpt-4.1-mini"
    assert result["runtime"]["llm_success"] is False
    assert result["runtime"]["external_api_called"] is False


def test_orchestrator_agent_falls_back_to_mock_when_llm_mode_has_no_api_key(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    task, work_item = _load_sample_task_and_work_item()
    runtime = AgentRuntime(mode="llm", fallback_to_mock=True)

    result = OrchestratorAgent(runtime=runtime).execute(task, work_item)

    _assert_common_agent_output_shape(result)
    assert result["outputs"]["breakdown"]
    assert any(item.startswith("llm_error:") for item in result["evidence"])
    assert result["runtime"]["agent_runtime_mode"] == "llm"
    assert result["runtime"]["actual_execution_mode"] == "llm_fallback_to_mock"
    assert result["runtime"]["fallback_used"] is True
    assert result["runtime"]["llm_success"] is False
    assert result["runtime"]["llm_error"] == "OPENAI_API_KEY is not configured."
    assert result["runtime"]["external_api_called"] is False


def test_orchestrator_main_cli_entrypoint_still_runs(monkeypatch, capsys) -> None:
    class StubWorkflow:
        def __init__(self, base_dir: Path) -> None:
            self.base_dir = base_dir

        def run(self, work_item_id: int) -> dict:
            assert work_item_id == 12345
            return {
                "task_id": "TASK-CLI-001",
                "artifacts_dir": Path("artifacts/TASK-CLI-001"),
                "audit_log_path": Path("logs/TASK-CLI-001/audit_log.jsonl"),
            }

    monkeypatch.setattr(orchestrator_main, "Sprint1Workflow", StubWorkflow)
    monkeypatch.setattr(
        orchestrator_main,
        "parse_args",
        lambda: type("Args", (), {"work_item_id": 12345})(),
    )

    orchestrator_main.main()

    captured = capsys.readouterr()
    assert "Task ID: TASK-CLI-001" in captured.out
    assert "Artifacts: artifacts" in captured.out
    assert "Audit Log: logs" in captured.out