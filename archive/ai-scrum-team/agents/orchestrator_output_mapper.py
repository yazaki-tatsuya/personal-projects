from __future__ import annotations

from datetime import datetime, timezone
import json
from typing import Any


class OrchestratorOutputMappingError(ValueError):
    pass


def _mapping_error(message: str) -> OrchestratorOutputMappingError:
    return OrchestratorOutputMappingError(message)


def _normalize_string_list(value: Any, field_name: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list):
        raise _mapping_error(f"Invalid orchestrator output: '{field_name}' must be a list.")
    normalized: list[str] = []
    for item in value:
        if not isinstance(item, str):
            raise _mapping_error(f"Invalid orchestrator output: '{field_name}' items must be strings.")
        normalized.append(item)
    return normalized


def _validate_and_normalize_task_breakdown(value: Any) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise _mapping_error("Invalid orchestrator output: 'task_breakdown' must be a list.")

    normalized_steps: list[dict[str, Any]] = []
    for item in value:
        if not isinstance(item, dict):
            raise _mapping_error("Invalid orchestrator output: each 'task_breakdown' item must be an object.")
        if "step" not in item:
            raise _mapping_error("Invalid orchestrator output: each 'task_breakdown' item must include 'step'.")
        if "title" not in item:
            raise _mapping_error("Invalid orchestrator output: each 'task_breakdown' item must include 'title'.")
        if "description" not in item:
            raise _mapping_error("Invalid orchestrator output: each 'task_breakdown' item must include 'description'.")
        if not isinstance(item["title"], str):
            raise _mapping_error("Invalid orchestrator output: 'task_breakdown.title' must be a string.")
        if not isinstance(item["description"], str):
            raise _mapping_error("Invalid orchestrator output: 'task_breakdown.description' must be a string.")

        normalized_item = dict(item)
        normalized_item.setdefault("owner", "AI Scrum Team")
        normalized_item.setdefault("requires_human_approval", False)
        normalized_steps.append(normalized_item)

    return normalized_steps


def map_orchestrator_llm_output(
    *,
    task_id: str,
    raw_text: str,
    agent_name: str = "Orchestrator Agent",
    agent_role: str = "Task planning and orchestration",
    agent_version: str = "sprint5-patch4-task1",
    runtime: dict | None = None,
) -> dict:
    if not isinstance(raw_text, str) or not raw_text.strip():
        raise _mapping_error("Invalid orchestrator output: raw_text must not be empty.")

    try:
        parsed = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise _mapping_error("Invalid orchestrator output: raw_text must be valid JSON.") from exc

    if not isinstance(parsed, dict):
        raise _mapping_error("Invalid orchestrator output: parsed JSON must be an object.")

    summary = parsed.get("summary")
    if not isinstance(summary, str):
        raise _mapping_error("Invalid orchestrator output: 'summary' must be a string.")

    if "task_breakdown" not in parsed:
        raise _mapping_error("Invalid orchestrator output: 'task_breakdown' is required.")

    task_breakdown = _validate_and_normalize_task_breakdown(parsed["task_breakdown"])
    assumptions = _normalize_string_list(parsed.get("assumptions"), "assumptions")
    risks = _normalize_string_list(parsed.get("risks"), "risks")
    human_review_points = _normalize_string_list(parsed.get("human_review_points"), "human_review_points")
    out_of_scope = _normalize_string_list(parsed.get("out_of_scope"), "out_of_scope")
    next_conditions = _normalize_string_list(parsed.get("next_conditions"), "next_conditions")

    return {
        "task_id": task_id,
        "agent": {
            "name": agent_name,
            "role": agent_role,
            "version": agent_version,
        },
        "status": "completed",
        "summary": summary,
        "outputs": {
            "task_breakdown": task_breakdown,
            "assumptions": assumptions,
            "human_review_points": human_review_points,
            "out_of_scope": out_of_scope,
            "next_conditions": next_conditions,
        },
        "risks": risks,
        "evidence": [],
        "runtime": runtime if runtime is not None else {},
        "created_at": datetime.now(timezone.utc).isoformat(),
    }