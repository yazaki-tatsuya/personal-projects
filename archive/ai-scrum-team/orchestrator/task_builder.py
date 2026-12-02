from __future__ import annotations

from datetime import datetime, timezone


DEFAULT_ALLOWED_ACTIONS = [
    "read_work_item",
    "generate_task_breakdown",
    "generate_implementation_plan",
    "write_local_artifacts",
    "write_audit_log",
]

DEFAULT_PROHIBITED_ACTIONS = [
    "modify_code",
    "create_branch",
    "commit_changes",
    "create_pull_request",
    "merge_to_main",
    "deploy_to_production",
    "update_database",
    "change_permissions",
    "update_saas_data",
    "modify_azure_resources",
]

DEFAULT_REQUIRES_APPROVAL_BEFORE = [
    "start_implementation",
    "modify_code",
    "create_pull_request",
    "rerun_pipeline",
    "merge_to_main",
]


def build_task(work_item: dict, task_id: str, created_by: str = "system") -> dict:
    title = work_item.get("title", "")
    description = work_item.get("description", "")
    acceptance_criteria = work_item.get("acceptance_criteria", [])

    return {
        "task_id": task_id,
        "status": "created",
        "source_item": {
            "id": work_item.get("id"),
            "type": work_item.get("type"),
            "title": title,
            "state": work_item.get("state"),
            "tags": work_item.get("tags", []),
            "area_path": work_item.get("area_path"),
            "iteration_path": work_item.get("iteration_path"),
        },
        "objective": description or title,
        "scope": {
            "in_scope": [
                "work item analysis",
                "task breakdown generation",
                "implementation plan generation",
                "policy evaluation",
                "human approval logging",
            ],
            "out_of_scope": [
                "code modification",
                "git operations",
                "pull request creation",
                "azure devops live connection",
            ],
        },
        "constraints": {
            "allowed_actions": DEFAULT_ALLOWED_ACTIONS,
            "prohibited_actions": DEFAULT_PROHIBITED_ACTIONS,
            "requires_approval_before": DEFAULT_REQUIRES_APPROVAL_BEFORE,
        },
        "requested_outputs": [
            "task_breakdown.agent_output.json",
            "implementation_plan.agent_output.json",
            "policy_result.json",
            "approval_log.json",
            "human_summary.md",
        ],
        "acceptance_criteria": acceptance_criteria,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "created_by": created_by,
    }

