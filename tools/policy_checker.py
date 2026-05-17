from __future__ import annotations

from datetime import datetime, timezone


class PolicyChecker:
    def evaluate(self, task: dict, implementation_plan: dict) -> dict:
        next_action = implementation_plan.get("outputs", {}).get("implementation_plan", {}).get("next_action")
        required_for = []
        if next_action == "start_implementation":
            required_for.append("start_implementation")

        return {
            "task_id": task["task_id"],
            "policy_status": "approval_required",
            "approval_required": True,
            "approval_required_for": required_for or ["start_implementation"],
            "prohibited_action_detected": False,
            "prohibited_actions": [],
            "recommendation": "実装着手前に人間PMの承認を取得してください。",
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

