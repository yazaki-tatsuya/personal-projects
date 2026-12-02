from __future__ import annotations

from pathlib import Path


class PRDraftGenerator:
    def generate(
        self,
        task_dir: Path,
        task: dict,
        work_item: dict,
        modified_files: list[str],
        change_summary: list[str],
        test_points: list[str],
        risks: list[str],
    ) -> Path:
        pr_path = task_dir / "pr_draft.md"

        def bullets(items: list[str]) -> str:
            if not items:
                return "- なし"
            return "\n".join(f"- {item}" for item in items)

        content = f"""# PR Draft

## 概要
- Task ID: {task['task_id']}
- Work Item Title: {work_item['title']}

## 対象PBI
- Work Item ID: {work_item['id']}
- Description: {work_item['description']}

## 変更内容
{bullets(change_summary)}

## 変更ファイル
{bullets(modified_files)}

## テスト観点
{bullets(test_points)}

## リスク・確認事項
{bullets(risks)}

## 今回実施していないこと
- 実Azure DevOpsへのPR作成
- commit
- push
- merge
- Azure/SaaS/DB操作

## 人間PMへの確認事項
- 変更内容が受け入れ条件に合致しているか確認してください
- 変更範囲が sample_app 配下の軽微修正に留まっているか確認してください
- 実PR作成へ進める前に diff とテスト観点を確認してください
"""
        pr_path.write_text(content, encoding="utf-8")
        return pr_path
