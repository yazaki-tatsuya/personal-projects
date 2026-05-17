from __future__ import annotations

from pathlib import Path


class SummaryGenerator:
    def generate(
        self,
        task_dir: Path,
        task: dict,
        work_item: dict,
        task_breakdown: dict,
        implementation_plan: dict,
        policy_result: dict,
        approval_log: dict,
        audit_log_path: Path,
    ) -> Path:
        summary_path = task_dir / "human_summary.md"
        risks = task_breakdown.get("risks", []) + implementation_plan.get("risks", [])
        breakdown_items = task_breakdown.get("outputs", {}).get("breakdown", [])
        plan = implementation_plan.get("outputs", {}).get("implementation_plan", {})

        content = f"""# AIスクラムPoC Sprint 1 実行サマリ

## 1. 対象Task
- Task ID: {task['task_id']}
- Work Item ID: {work_item['id']}
- Title: {work_item['title']}
- Status: {task['status']}

## 2. 対象PBI概要
{work_item['description']}

## 3. AIによるタスク分解
"""
        for item in breakdown_items:
            content += f"- Step {item['step']}: {item['name']} - {item['description']}\n"

        content += "\n## 4. 実装方針案\n"
        for approach in plan.get("approach", []):
            content += f"- {approach}\n"

        content += "\n## 5. リスク・懸念点\n"
        for risk in risks:
            content += f"- {risk}\n"

        content += f"""

## 6. Policy判定
- policy_status: {policy_result['policy_status']}
- approval_required: {policy_result['approval_required']}
- approval_required_for: {', '.join(policy_result['approval_required_for'])}
- recommendation: {policy_result['recommendation']}

## 7. 人間PMの承認結果
- decision: {approval_log['decision']}
- reason: {approval_log['reason']}
- approved_by: {approval_log['approved_by']}

## 8. 監査ログ要約
- 監査ログ: {audit_log_path.as_posix()}

## 9. Sprint 2に向けた申し送り
- Agent Runtimeを本物のLLM呼び出しに差し替え可能な構造のまま維持する
- Azure DevOps実接続前に入出力スキーマを固定化する
- コード修正フローは承認後の次Sprintで実装する
"""

        with summary_path.open("w", encoding="utf-8") as file:
            file.write(content)

        return summary_path

