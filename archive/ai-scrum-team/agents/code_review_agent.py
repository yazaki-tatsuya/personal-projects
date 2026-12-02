from __future__ import annotations

from pathlib import Path

from agents.agent_runtime import AgentMetadata, MockAgentRuntime


class CodeReviewAgent:
    def __init__(self, runtime: MockAgentRuntime | None = None) -> None:
        self.runtime = runtime or MockAgentRuntime()
        self.metadata = AgentMetadata(
            name="code-review-agent",
            role="code_review",
        )

    def execute(self, task: dict, work_item: dict, diff_path: str) -> dict:
        diff_text = Path(diff_path).read_text(encoding="utf-8") if Path(diff_path).exists() else ""
        only_logging_change = all(
            forbidden not in diff_text.lower()
            for forbidden in ("commit", "push", "merge", "azure devops")
        ) and ("logging_utils.py" in diff_text or "format_log" in diff_text)

        good_points = [
            "ログフォーマット変更の中心が format_log に寄っており、呼び出し側変更を最小化している。"
            if "format_log" in diff_text
            else "差分上はログフォーマット変更の意図が確認できる。",
            "level の大文字化と message 維持が明示されている。"
            if "upper()" in diff_text
            else "level 正規化の差分は追加確認が必要。",
        ]
        concerns = [
            "timestamp が実行時値のため、テストでフォーマット確認を固定化する必要がある。",
            "差分レビューだけでは既存処理への非影響を完全には断定できない。",
        ]
        scope_assessment = [
            "変更がログフォーマットに限定されている" if only_logging_change else "変更範囲が想定より広い可能性がある",
            "commit / push / merge / 実PR作成をしていないことをワークフロー上で確認すべき",
            "テスト観点が不足していないか QA Report と突合すべき",
        ]
        alignment = [
            "yyyy-MM-dd HH:mm:ss [LEVEL] message を満たす意図が差分から読み取れる"
            if "%Y-%m-%d %H:%M:%S" in diff_text and "upper()" in diff_text
            else "受け入れ条件1は追加確認が必要",
            "既存処理の大幅変更は見当たらないが、人間レビューで最終確認が必要",
        ]
        risks = [
            "ログフォーマット依存の既存テストや監視設定がある場合に影響する可能性がある。",
            "対象がサンプルコード中心のため、実運用コードとの乖離が残る。",
        ]
        recommendations = [
            "pytest 実行結果と QA Report を併せて確認すること",
            "変更が logging_utils.py 以外に波及していないか最終確認すること",
        ]
        pm_questions = [
            "この差分内容で実PR作成判断に進めるか",
            "追加の回帰テストを要求するか",
        ]

        outputs = {
            "code_review": {
                "review_target": diff_path,
                "change_summary": [
                    "ログ出力フォーマットの統一に関する差分をレビュー対象とした",
                    "主に timestamp 追加、level 大文字化、message 維持の観点を確認した",
                ],
                "good_points": good_points,
                "concerns": concerns,
                "scope_assessment": scope_assessment,
                "acceptance_alignment": alignment,
                "risks": risks,
                "recommendations": recommendations,
                "pm_questions": pm_questions,
            }
        }

        return self.runtime.run(
            metadata=self.metadata,
            task=task,
            outputs=outputs,
            summary=f"Work Item {work_item.get('id')} の差分レビューを実施しました。",
            risks=risks,
            evidence=[f"diff_path:{diff_path}", f"only_logging_change:{only_logging_change}"],
        )

    def generate_report(self, task_dir: Path, task: dict, work_item: dict, diff_path: str) -> tuple[dict, Path]:
        result = self.execute(task, work_item, diff_path)
        review = result["outputs"]["code_review"]
        review_path = task_dir / "code_review.md"

        def bullets(items: list[str]) -> str:
            if not items:
                return "- なし"
            return "\n".join(f"- {item}" for item in items)

        content = f"""# Code Review

## レビュー対象
- Task ID: {task['task_id']}
- Work Item ID: {work_item['id']}
- Diff: {review['review_target']}

## 変更概要
{bullets(review['change_summary'])}

## 良い点
{bullets(review['good_points'])}

## 懸念点
{bullets(review['concerns'])}

## 変更範囲の妥当性
{bullets(review['scope_assessment'])}

## 受け入れ条件との整合
{bullets(review['acceptance_alignment'])}

## リスク
{bullets(review['risks'])}

## 修正推奨事項
{bullets(review['recommendations'])}

## 人間PMへの確認事項
{bullets(review['pm_questions'])}
"""
        review_path.write_text(content, encoding="utf-8")
        return result, review_path