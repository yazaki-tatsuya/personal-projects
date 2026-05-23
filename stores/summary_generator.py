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
        code_change_result: dict | None = None,
    ) -> Path:
        summary_path = task_dir / "human_summary.md"
        risks = task_breakdown.get("risks", []) + implementation_plan.get("risks", [])
        breakdown_items = task_breakdown.get("outputs", {}).get("breakdown", [])
        plan = implementation_plan.get("outputs", {}).get("implementation_plan", {})
        impact_scope = task_breakdown.get("outputs", {}).get("impact_scope", {})
        prerequisites = task_breakdown.get("outputs", {}).get("prerequisites", [])
        open_questions = task_breakdown.get("outputs", {}).get("open_questions", [])

        def render_list(items: list[str]) -> str:
            if not items:
                return "- なし\n"
            return "".join(f"- {item}\n" for item in items)

        content = f"""# AIスクラムPoC Sprint 1 実行サマリ

## 1. 対象Task
- Task ID: {task['task_id']}
- Work Item ID: {work_item['id']}
- Title: {work_item['title']}
- Status: {task['status']}

## 2. 対象PBI概要
{work_item['description']}

### 受け入れ条件
{render_list(work_item.get('acceptance_criteria', []))}

## 3. AIによるタスク分解
"""
        for item in breakdown_items:
            content += (
                f"### Step {item['step']}: {item['name']}\n"
                f"- 目的: {item.get('purpose', '未設定')}\n"
                f"- 確認対象: {', '.join(item.get('verification_targets', [])) or 'なし'}\n"
                f"- 成果物: {', '.join(item.get('deliverables', [])) or 'なし'}\n"
            )

        content += "\n### 影響範囲\n"
        content += "#### In Scope\n"
        content += render_list(impact_scope.get("in_scope", []))
        content += "\n#### Out of Scope\n"
        content += render_list(impact_scope.get("out_of_scope", []))
        content += "\n### 前提条件\n"
        content += render_list(prerequisites)
        content += "\n### 未確認事項\n"
        content += render_list(open_questions)

        content += "\n## 4. 実装方針案\n"
        content += "### 対象ファイル候補\n"
        content += render_list(plan.get("target_file_candidates", []))
        content += "\n### 修正方針\n"
        content += render_list(plan.get("modification_policy", []))
        content += "\n### 変更しない範囲\n"
        content += render_list(plan.get("non_goals", []))
        content += "\n### テスト方針\n"
        test_strategy = plan.get("test_strategy", {})
        content += render_list(test_strategy.get("focus", []))
        content += "\n### リスク\n"
        content += render_list(plan.get("risks", []))
        content += "\n### 人間PMへの確認事項\n"
        content += render_list(plan.get("pm_confirmations", []))

        content += "\n## 5. リスク・懸念点\n"
        content += render_list(risks)

        content += f"""

## 6. Policy判定
- policy_status: {policy_result['policy_status']}
- approval_required: {policy_result['approval_required']}
- approval_required_for: {', '.join(policy_result['approval_required_for'])}
- allowed_actions_on_approval: {', '.join(policy_result.get('allowed_actions_on_approval', [])) or 'なし'}
- prohibited_actions: {', '.join(policy_result.get('prohibited_actions', [])) or 'なし'}
- recommendation: {policy_result['recommendation']}

## 7. 人間PMの承認結果
- decision: {approval_log['decision']}
- reason: {approval_log['reason']}
- approved_by: {approval_log['approved_by']}

## 8. PM判断サマリ
### 実装に進んでよいか
- 判定: {"はい（承認後に実装フェーズへ着手可能）" if policy_result['approval_required'] else "はい"}

### 追加確認が必要な点
{render_list(open_questions + plan.get('pm_confirmations', []))}

### 実装に進む場合の対象候補
{render_list(impact_scope.get('in_scope', []) + plan.get('target_file_candidates', []))}

### 今回の実行では対象外とした操作
{render_list(impact_scope.get('out_of_scope', []) + plan.get('non_goals', []))}

## 9. 監査ログ要約
- 監査ログ: {audit_log_path.as_posix()}

## 10. 次フェーズに向けた申し送り
- Agent Runtimeを本物のLLM呼び出しに差し替え可能な構造のまま維持する
- Azure DevOps実接続前に入出力スキーマを固定化する
- コード修正フローは、人間PMの承認後に次フェーズで扱う
"""

        change_result = code_change_result or {}
        executed = change_result.get("executed", False)
        change_summary = change_result.get("change_summary", [])
        modified_files = change_result.get("modified_files", [])
        diff_path = change_result.get("diff_path", "なし")
        pr_path = change_result.get("pr_draft_path", "なし")
        remaining_risks = change_result.get("remaining_risks", [])

        content += "\n## 11. コード修正結果\n"
        content += f"- 実施有無: {'実施' if executed else '未実施'}\n"
        content += "- 変更ファイル\n"
        content += render_list(modified_files)
        content += "- 変更内容\n"
        content += render_list(change_summary)
        content += f"- diffファイル: {diff_path}\n"
        content += f"- PR本文案: {pr_path}\n"

        content += "\n## 12. 人間PMレビュー観点\n"
        content += render_list([
            "変更内容はPBIの受け入れ条件に合っているか",
            "変更範囲が過剰でないか",
            "テスト観点が妥当か",
            "実PR作成に進んでよいか",
        ])

        content += "\n## 13. 今回まだ実施していないこと\n"
        content += render_list([
            "commit",
            "push",
            "merge",
            "実Azure DevOps PR作成",
            "Azure/SaaS/DB操作",
        ])

        content += "\n### 残リスク\n"
        content += render_list(remaining_risks)

        with summary_path.open("w", encoding="utf-8") as file:
            file.write(content)

        return summary_path

