import json
from pathlib import Path

from agents.development_agent import DevelopmentAgent
from agents.orchestrator_agent import OrchestratorAgent
from orchestrator.task_builder import build_task
from stores.summary_generator import SummaryGenerator


def test_task_builder_creates_task_from_sample_work_item() -> None:
    sample_path = Path("examples/sample_work_item.json")
    work_item = json.loads(sample_path.read_text(encoding="utf-8"))

    task = build_task(work_item, "TASK-20260517-001")

    assert task["task_id"] == "TASK-20260517-001"
    assert task["source_item"]["id"] == 12345
    assert "write_local_artifacts" in task["constraints"]["allowed_actions"]


def test_orchestrator_agent_generates_detailed_breakdown() -> None:
    sample_path = Path("examples/sample_work_item.json")
    work_item = json.loads(sample_path.read_text(encoding="utf-8"))
    task = build_task(work_item, "TASK-20260517-001")

    result = OrchestratorAgent().execute(task, work_item)

    breakdown = result["outputs"]["breakdown"]
    assert 5 <= len(breakdown) <= 7
    assert all("purpose" in item for item in breakdown)
    assert all("verification_targets" in item for item in breakdown)
    assert all("deliverables" in item for item in breakdown)
    assert "impact_scope" in result["outputs"]
    assert "prerequisites" in result["outputs"]
    assert "open_questions" in result["outputs"]


def test_development_agent_generates_detailed_plan() -> None:
    sample_path = Path("examples/sample_work_item.json")
    work_item = json.loads(sample_path.read_text(encoding="utf-8"))
    task = build_task(work_item, "TASK-20260517-001")

    result = DevelopmentAgent().execute(task, work_item)
    plan = result["outputs"]["implementation_plan"]

    assert "target_file_candidates" in plan
    assert "modification_policy" in plan
    assert "non_goals" in plan
    assert "test_strategy" in plan
    assert "risks" in plan
    assert "pm_confirmations" in plan
    assert plan["next_action"] == "start_implementation"


def test_summary_generator_includes_pm_decision_sections(tmp_path: Path) -> None:
    sample_path = Path("examples/sample_work_item.json")
    work_item = json.loads(sample_path.read_text(encoding="utf-8"))
    task = build_task(work_item, "TASK-20260517-001")
    task_dir = tmp_path / task["task_id"]
    task_dir.mkdir(parents=True)

    task_breakdown = OrchestratorAgent().execute(task, work_item)
    implementation_plan = DevelopmentAgent().execute(task, work_item)
    policy_result = {
        "task_id": task["task_id"],
        "policy_status": "approval_required",
        "approval_required": True,
        "approval_required_for": ["start_implementation"],
        "recommendation": "実装着手前に人間PMの承認を取得してください。",
    }
    approval_log = {
        "decision": "approve",
        "reason": "次フェーズ準備として妥当",
        "approved_by": "human_pm",
    }

    summary_path = SummaryGenerator().generate(
        task_dir=task_dir,
        task=task,
        work_item=work_item,
        task_breakdown=task_breakdown,
        implementation_plan=implementation_plan,
        policy_result=policy_result,
        approval_log=approval_log,
        audit_log_path=Path("logs") / task["task_id"] / "audit_log.jsonl",
    )

    content = summary_path.read_text(encoding="utf-8")
    assert "## 8. PM判断サマリ" in content
    assert "### 実装に進んでよいか" in content
    assert "### 追加確認が必要な点" in content
    assert "### 実装に進む場合の対象候補" in content
    assert "### 今回の実行で引き続き対象外とした操作" in content
    assert "## Orchestrator Agent実行情報" in content
    assert "- Runtime mode: mock" in content
    assert "- Actual execution mode: mock" in content
    assert "- Fallback used: False" in content
    assert "- External API called: False" in content


def test_summary_generator_includes_llm_runtime_details_without_secrets(tmp_path: Path) -> None:
    sample_path = Path("examples/sample_work_item.json")
    work_item = json.loads(sample_path.read_text(encoding="utf-8"))
    task = build_task(work_item, "TASK-20260517-LLM")
    task_dir = tmp_path / task["task_id"]
    task_dir.mkdir(parents=True)

    task_breakdown = {
        "task_id": task["task_id"],
        "agent": "orchestrator_agent",
        "status": "completed",
        "summary": "LLM generated orchestrator summary",
        "outputs": {
            "breakdown": [
                {
                    "step": 1,
                    "name": "Analyze impact",
                    "purpose": "Review scope and constraints before implementation.",
                    "verification_targets": ["stores/summary_generator.py"],
                    "deliverables": ["human_summary.md"],
                }
            ],
            "impact_scope": {"in_scope": ["stores/summary_generator.py"]},
            "prerequisites": ["Runtime metadata is available"],
            "open_questions": [],
        },
        "risks": [],
        "evidence": [],
        "created_at": "2026-06-13T00:00:00+00:00",
        "runtime": {
            "agent_runtime_mode": "llm",
            "actual_execution_mode": "llm",
            "llm_provider": "openai",
            "llm_model": "gpt-4.1-mini",
            "llm_success": True,
            "llm_error": None,
            "fallback_used": False,
            "external_api_called": True,
            "usage": {"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30},
            "finish_reason": "stop",
            "prompt": "PROMPT_SECRET_SHOULD_NOT_BE_DISPLAYED",
            "system_prompt": "SYSTEM_PROMPT_SECRET_SHOULD_NOT_BE_DISPLAYED",
            "raw_text": "RAW_TEXT_SECRET_SHOULD_NOT_BE_DISPLAYED",
        },
    }
    implementation_plan = DevelopmentAgent().execute(task, work_item)
    policy_result = {
        "task_id": task["task_id"],
        "policy_status": "approval_required",
        "approval_required": True,
        "approval_required_for": ["start_implementation"],
        "recommendation": "実装着手前に人間PMの承認を取得してください。",
    }
    approval_log = {
        "decision": "approve",
        "reason": "runtime visibility check",
        "approved_by": "human_pm",
    }

    summary_path = SummaryGenerator().generate(
        task_dir=task_dir,
        task=task,
        work_item=work_item,
        task_breakdown=task_breakdown,
        implementation_plan=implementation_plan,
        policy_result=policy_result,
        approval_log=approval_log,
        audit_log_path=Path("logs") / task["task_id"] / "audit_log.jsonl",
    )

    content = summary_path.read_text(encoding="utf-8")
    assert "- Runtime mode: llm" in content
    assert "- Actual execution mode: llm" in content
    assert "- Provider: openai" in content
    assert "- Model: gpt-4.1-mini" in content
    assert "- LLM success: True" in content
    assert "- Fallback used: False" in content
    assert "- External API called: True" in content
    assert '- Usage: {"completion_tokens": 20, "prompt_tokens": 10, "total_tokens": 30}' in content
    assert "- Finish reason: stop" in content
    assert "PROMPT_SECRET_SHOULD_NOT_BE_DISPLAYED" not in content
    assert "SYSTEM_PROMPT_SECRET_SHOULD_NOT_BE_DISPLAYED" not in content
    assert "RAW_TEXT_SECRET_SHOULD_NOT_BE_DISPLAYED" not in content
