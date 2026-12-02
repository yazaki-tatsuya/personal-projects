from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any


class DevelopmentOutputMappingError(ValueError):
    pass


_SAFE_RUNTIME_KEYS = {
    "agent_runtime_mode",
    "actual_execution_mode",
    "llm_provider",
    "llm_model",
    "llm_success",
    "llm_error",
    "fallback_used",
    "external_api_called",
    "usage",
    "finish_reason",
}

_LIST_FIELDS = (
    "target_file_candidates",
    "modification_policy",
    "non_goals",
    "risks",
    "pm_confirmations",
)


def _mapping_error(message: str) -> DevelopmentOutputMappingError:
    return DevelopmentOutputMappingError(message)


def _normalize_string_list(value: Any, field_name: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list):
        raise _mapping_error(f"Invalid development output: '{field_name}' must be a list.")

    normalized: list[str] = []
    for item in value:
        if not isinstance(item, str):
            raise _mapping_error(f"Invalid development output: '{field_name}' items must be strings.")
        normalized.append(item)
    return normalized


def _normalize_test_strategy(value: Any) -> dict[str, list[str]]:
    if value is None:
        return {"focus": [], "candidate_tests": []}

    if isinstance(value, list):
        return {
            "focus": _normalize_string_list(value, "implementation_plan.test_strategy"),
            "candidate_tests": [],
        }

    if not isinstance(value, dict):
        raise _mapping_error("Invalid development output: 'implementation_plan.test_strategy' must be an object.")

    focus = _normalize_string_list(value.get("focus"), "implementation_plan.test_strategy.focus")
    candidate_tests = _normalize_string_list(
        value.get("candidate_tests"),
        "implementation_plan.test_strategy.candidate_tests",
    )
    return {
        "focus": focus,
        "candidate_tests": candidate_tests,
    }


def _sanitize_runtime(runtime: dict | None) -> dict[str, Any]:
    if runtime is None:
        return {}
    if not isinstance(runtime, dict):
        raise _mapping_error("Invalid development output: 'runtime' must be an object when provided.")

    sanitized: dict[str, Any] = {}
    for key in _SAFE_RUNTIME_KEYS:
        if key in runtime:
            sanitized[key] = runtime[key]
    return sanitized


def _build_evidence(work_item: dict, runtime: dict[str, Any]) -> list[str]:
    evidence = ["development_llm_mapped:sprint6"]

    work_item_id = work_item.get("id")
    if isinstance(work_item_id, str) and work_item_id:
        evidence.append(f"work_item:{work_item_id}")

    provider = runtime.get("llm_provider")
    if isinstance(provider, str) and provider:
        evidence.append(f"llm_provider:{provider}")

    model = runtime.get("llm_model")
    if isinstance(model, str) and model:
        evidence.append(f"llm_model:{model}")

    mode = runtime.get("agent_runtime_mode") or runtime.get("actual_execution_mode")
    if isinstance(mode, str) and mode:
        evidence.append(f"llm_mode:{mode}")

    return evidence


def map_development_llm_output(
    *,
    raw_text: str,
    task: dict,
    work_item: dict,
    runtime: dict | None = None,
) -> dict[str, Any]:
    if not isinstance(raw_text, str) or not raw_text.strip():
        raise _mapping_error("Invalid development output: raw_text must not be empty.")

    if not isinstance(task, dict):
        raise _mapping_error("Invalid development output: 'task' must be an object.")
    if not isinstance(work_item, dict):
        raise _mapping_error("Invalid development output: 'work_item' must be an object.")

    try:
        parsed = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise _mapping_error("Invalid development output: raw_text must be valid JSON.") from exc

    if not isinstance(parsed, dict):
        raise _mapping_error("Invalid development output: parsed JSON must be an object.")

    summary = parsed.get("summary")
    if not isinstance(summary, str):
        raise _mapping_error("Invalid development output: 'summary' must be a string.")

    if "implementation_plan" not in parsed:
        raise _mapping_error("Invalid development output: 'implementation_plan' is required.")

    implementation_plan = parsed["implementation_plan"]
    if not isinstance(implementation_plan, dict):
        raise _mapping_error("Invalid development output: 'implementation_plan' must be an object.")

    normalized_plan: dict[str, Any] = {}
    for field_name in _LIST_FIELDS:
        normalized_plan[field_name] = _normalize_string_list(
            implementation_plan.get(field_name),
            f"implementation_plan.{field_name}",
        )

    normalized_plan["test_strategy"] = _normalize_test_strategy(implementation_plan.get("test_strategy"))

    next_action = implementation_plan.get("next_action", "")
    if next_action is None:
        next_action = ""
    if not isinstance(next_action, str):
        raise _mapping_error("Invalid development output: 'implementation_plan.next_action' must be a string.")
    normalized_plan["next_action"] = next_action

    sanitized_runtime = _sanitize_runtime(runtime)

    return {
        "task_id": task.get("task_id", ""),
        "agent": "DevelopmentAgent",
        "status": "completed",
        "summary": summary,
        "outputs": {
            "implementation_plan": normalized_plan,
        },
        "risks": normalized_plan["risks"],
        "evidence": _build_evidence(work_item, sanitized_runtime),
        "runtime": sanitized_runtime,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }