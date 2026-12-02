from __future__ import annotations

from pathlib import Path

from agents.agent_runtime import AgentMetadata, MockAgentRuntime


class QAAgent:
    def __init__(self, runtime: MockAgentRuntime | None = None) -> None:
        self.runtime = runtime or MockAgentRuntime()
        self.metadata = AgentMetadata(
            name="qa-agent",
            role="qa_report",
        )

    def execute(
        self,
        task: dict,
        work_item: dict,
        implementation_plan: dict,
        diff_path: str,
    ) -> dict:
        acceptance_criteria = work_item.get("acceptance_criteria", [])
        plan = implementation_plan.get("outputs", {}).get("implementation_plan", {})
        diff_text = Path(diff_path).read_text(encoding="utf-8") if Path(diff_path).exists() else ""

        test_observations = [
            "yyyy-MM-dd HH:mm:ss [LEVEL] message の形式になっているか",
            "level が大文字化されるか",
            "message が維持されるか",
            "既存処理に過剰な変更が入っていないか",
        ]
        regression_checks = [
            "既存の format_log 呼び出し側が追加引数なしで継続利用できること",
            "ログ文字列以外のビジネスロジック変更が差分に含まれていないこと",
            "sample_app/app.py など周辺コードに不要な変更が波及していないこと",
        ]
        edge_cases = [
            "level に小文字や mixed case を渡しても大文字で出力されること",
            "message が空文字でもフォーマットが崩れないこと",
            "message に記号や空白を含んでもそのまま維持されること",
        ]
        pm_checks = [
            "ログフォーマット変更が受け入れ条件の範囲に収まっているか",
            "監視・解析で旧フォーマット依存がないか",
            "実PR作成前に追加テストの要否を判断すること",
        ]
        additional_tests = [
            "実行時に生成される timestamp 部分を正規表現で検証する自動テスト",
            "level 正規化と message 維持を単体テストで固定化すること",
        ]

        outputs = {
            "qa_report": {
                "task_title": task.get("title", work_item.get("title", "")),
                "pbi_title": work_item.get("title", ""),
                "acceptance_criteria": acceptance_criteria,
                "test_observations": test_observations,
                "regression_checks": regression_checks,
                "edge_cases": edge_cases,
                "pm_checks": pm_checks,
                "additional_tests": additional_tests,
                "diff_focus": [
                    "normalized_level = level.upper()" if "upper()" in diff_text else "level 正規化の差分確認が必要",
                    "timestamp フォーマット変更あり" if "%Y-%m-%d %H:%M:%S" in diff_text else "timestamp 実装の追加確認が必要",
                ],
                "linked_test_strategy": plan.get("test_strategy", {}).get("focus", []),
            }
        }

        return self.runtime.run(
            metadata=self.metadata,
            task=task,
            outputs=outputs,
            summary="差分・受け入れ条件・実装方針案を基にQA観点を整理しました。",
            risks=[
                "時刻は実行時値のため、固定値前提のテストでは追加工夫が必要。",
                "差分だけでは既存処理の完全な非影響は断定できず、人間確認が必要。",
            ],
            evidence=[
                f"diff_path:{diff_path}",
                f"acceptance_criteria:{len(acceptance_criteria)}",
            ],
        )

    def generate_report(
        self,
        task_dir: Path,
        task: dict,
        work_item: dict,
        implementation_plan: dict,
        diff_path: str,
    ) -> tuple[dict, Path]:
        result = self.execute(task, work_item, implementation_plan, diff_path)
        report = result["outputs"]["qa_report"]
        report_path = task_dir / "qa_report.md"

        def bullets(items: list[str]) -> str:
            if not items:
                return "- なし"
            return "\n".join(f"- {item}" for item in items)

        content = f"""# QA Report

## 対象Task
- Task ID: {task['task_id']}
- Title: {task.get('title', work_item['title'])}

## 対象PBI
- Work Item ID: {work_item['id']}
- Title: {work_item['title']}

## 受け入れ条件
{bullets(report['acceptance_criteria'])}

## テスト観点
{bullets(report['test_observations'] + report.get('linked_test_strategy', []))}

## 回帰確認観点
{bullets(report['regression_checks'])}

## 境界値・異常系観点
{bullets(report['edge_cases'])}

## 人間PMが確認すべき観点
{bullets(report['pm_checks'])}

## 追加テストが必要な箇所
{bullets(report['additional_tests'])}
"""
        report_path.write_text(content, encoding="utf-8")
        return result, report_path