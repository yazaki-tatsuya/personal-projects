from __future__ import annotations

import json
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
        orchestrator_runtime = task_breakdown.get("runtime", {})
        development_runtime = implementation_plan.get("runtime", {}) if implementation_plan else {}

        def render_list(items: list[str]) -> str:
            if not items:
                return "- なし\n"
            return "".join(f"- {item}\n" for item in items)

        def read_text_if_exists(path: Path) -> str | None:
            if not path.exists():
                return None
            return path.read_text(encoding="utf-8")

        def read_json_if_exists(path: Path) -> dict | None:
            if not path.exists():
                return None
            return json.loads(path.read_text(encoding="utf-8"))

        def format_runtime_value(value: object) -> str:
            if value is None:
                return "n/a"
            if isinstance(value, (dict, list)):
                return json.dumps(value, ensure_ascii=False, sort_keys=True)
            return str(value)

        def runtime_display_value(runtime: dict, key: str, default: str = "確認不可") -> str:
            if not runtime or key not in runtime:
                return default
            return format_runtime_value(runtime.get(key))

        def append_runtime_section(content: str, heading: str, runtime: dict) -> str:
            content += f"\n## {heading}\n"
            content += f"- Runtime mode: {runtime_display_value(runtime, 'agent_runtime_mode', 'unknown')}\n"
            content += f"- Actual execution mode: {runtime_display_value(runtime, 'actual_execution_mode', 'unknown')}\n"
            content += f"- Provider: {runtime_display_value(runtime, 'llm_provider', 'n/a')}\n"
            content += f"- Model: {runtime_display_value(runtime, 'llm_model', 'n/a')}\n"
            content += f"- LLM success: {runtime_display_value(runtime, 'llm_success')}\n"
            content += f"- Fallback used: {runtime_display_value(runtime, 'fallback_used')}\n"
            content += f"- External API called: {runtime_display_value(runtime, 'external_api_called')}\n"
            if runtime and runtime.get("usage") is not None:
                content += f"- Usage: {format_runtime_value(runtime.get('usage'))}\n"
            if runtime and runtime.get("finish_reason") is not None:
                content += f"- Finish reason: {format_runtime_value(runtime.get('finish_reason'))}\n"
            if runtime and runtime.get("llm_error"):
                content += f"- Sanitized error: {runtime['llm_error']}\n"
            return content

        def first_bullet_from_markdown(markdown_text: str | None, heading: str) -> str:
            if not markdown_text:
                return "未生成"

            in_section = False
            for line in markdown_text.splitlines():
                if line.startswith("## "):
                    if in_section:
                        break
                    in_section = line.strip() == heading
                    continue
                if in_section and line.strip().startswith("-"):
                    return line.strip().lstrip("- ").strip()
            return "確認不可"

        def normalize_review_decision(value: str) -> str:
            if value.startswith("判定:"):
                return value.split(":", 1)[1].strip()
            return value

        qa_report_path = task_dir / "qa_report.md"
        code_review_path = task_dir / "code_review.md"
        acceptance_check_path = task_dir / "acceptance_check.json"
        test_result_path = task_dir / "test_result.json"
        review_summary_path = task_dir / "review_summary.md"

        qa_report_text = read_text_if_exists(qa_report_path)
        code_review_text = read_text_if_exists(code_review_path)
        acceptance_check = read_json_if_exists(acceptance_check_path)
        test_result = read_json_if_exists(test_result_path)
        review_summary_text = read_text_if_exists(review_summary_path)
        acceptance_status = acceptance_check.get("overall_status") if acceptance_check else None
        test_status = test_result.get("status") if test_result else None
        code_review_concern = first_bullet_from_markdown(code_review_text, "## 懸念点")

        review_decision = normalize_review_decision(
            first_bullet_from_markdown(review_summary_text, "## 実PR作成に進めるか")
        )
        if review_decision in {"未生成", "確認不可"}:
            if acceptance_status == "not_satisfied" or test_status == "failed":
                review_decision = "needs_fix"
            elif acceptance_check is None or test_result is None or test_status == "skipped":
                review_decision = "needs_human_review"
            else:
                review_decision = "proceed_with_caution"

        if review_decision == "needs_fix":
            additional_fix_needed = "needs_fix"
        elif acceptance_status == "needs_human_review" or code_review_concern not in {"未生成", "確認不可"}:
            additional_fix_needed = "必須とは断定しないが、追加確認・テスト強化の余地あり"
        elif review_decision == "needs_human_review":
            additional_fix_needed = "needs_human_review"
        else:
            additional_fix_needed = "必須とは断定しないが、追加確認・テスト強化の余地あり"

        excluded_operations = [
            "commit",
            "push",
            "merge",
            "実Azure DevOps PR作成",
            "Azure/SaaS/DB操作",
            "本番反映",
        ]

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
        content += "\n#### 今回の実行で引き続き対象外とした操作\n"
        content += render_list(excluded_operations)
        content = append_runtime_section(content, "Orchestrator Agent実行情報", orchestrator_runtime)
        content = append_runtime_section(content, "Development Agent実行情報", development_runtime)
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

### 今回の実行で引き続き対象外とした操作
{render_list(excluded_operations)}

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

        content += "\n## 14. QA・レビュー結果\n"
        content += render_list([
            f"QA Report: {qa_report_path.as_posix() if qa_report_text else '未生成'} ({first_bullet_from_markdown(qa_report_text, '## テスト観点')})",
            f"Code Review: {code_review_path.as_posix() if code_review_text else '未生成'} ({code_review_concern})",
            (
                f"Acceptance Criteria判定: {acceptance_check_path.as_posix()} "
                f"(overall_status: {acceptance_check.get('overall_status', '確認不可')})"
            )
            if acceptance_check
            else "Acceptance Criteria判定: 未生成",
            (
                f"Test実行結果: {test_result_path.as_posix()} "
                f"(status: {test_result.get('status', '確認不可')})"
            )
            if test_result
            else "Test実行結果: 未生成",
            f"Review Summary: {review_summary_path.as_posix() if review_summary_text else '未生成'} ({review_decision})",
        ])

        content += "\n## 15. 実PR作成に進む前の判断\n"
        content += render_list([
            f"実PR作成に進めるか: {review_decision}",
            f"追加修正が必要か: {additional_fix_needed}",
            "人間PMが確認すべき点: Acceptance Criteria の needs_human_review 項目 / Code Review上の懸念点 / pytest結果 / git_diff.patch の変更範囲",
        ])

        with summary_path.open("w", encoding="utf-8") as file:
            file.write(content)

        return summary_path







