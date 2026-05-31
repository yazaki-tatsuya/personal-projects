from __future__ import annotations

import json
from pathlib import Path


class ReviewSummaryGenerator:
    def generate(
        self,
        task_dir: Path,
        task: dict,
        work_item: dict,
    ) -> Path:
        summary_path = task_dir / "review_summary.md"

        qa_report = self._read_text(task_dir / "qa_report.md")
        code_review = self._read_text(task_dir / "code_review.md")
        acceptance_check = self._read_json(task_dir / "acceptance_check.json")
        test_result = self._read_json(task_dir / "test_result.json")
        pr_draft = self._read_text(task_dir / "pr_draft.md")
        diff_text = self._read_text(task_dir / "git_diff.patch")

        decision = self._determine_decision(
            qa_report=qa_report,
            code_review=code_review,
            acceptance_check=acceptance_check,
            test_result=test_result,
            pr_draft=pr_draft,
            diff_text=diff_text,
        )

        def bullets(items: list[str]) -> str:
            if not items:
                return "- なし\n"
            return "".join(f"- {item}\n" for item in items)

        content = f"""# Review Summary

## 対象Task
- Task ID: {task.get('task_id', '確認不可')}
- Work Item ID: {work_item.get('id', '確認不可')}
- Title: {work_item.get('title', task.get('title', '確認不可'))}

## コード修正概要
{bullets(self._build_code_change_summary(pr_draft, diff_text))}

## QA結果
{bullets(self._build_qa_summary(qa_report))}

## Code Review結果
{bullets(self._build_code_review_summary(code_review))}

## Acceptance Criteria判定
{bullets(self._build_acceptance_summary(acceptance_check))}

## Test実行結果
{bullets(self._build_test_summary(test_result))}

## 実PR作成に進めるか
- 判定: {decision}

## 追加修正が必要な点
{bullets(self._build_additional_fixes(decision, acceptance_check, test_result, code_review))}

## 人間PMの判断ポイント
{bullets(self._build_pm_points(decision, acceptance_check, test_result))}

## 今回まだ実施していないこと
- commit
- push
- merge
- 実Azure DevOps PR作成
- Azure/SaaS/DB操作
"""
        summary_path.write_text(content, encoding="utf-8")
        return summary_path

    def _read_text(self, path: Path) -> str:
        if not path.exists():
            return "未生成"
        return path.read_text(encoding="utf-8")

    def _read_json(self, path: Path) -> dict | None:
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def _extract_section_bullets(self, markdown_text: str, heading: str) -> list[str]:
        if not markdown_text or markdown_text == "未生成":
            return []

        lines = markdown_text.splitlines()
        collected: list[str] = []
        in_section = False
        for line in lines:
            if line.startswith("## "):
                if in_section:
                    break
                in_section = line.strip() == heading
                continue
            if in_section and line.strip().startswith("-"):
                collected.append(line.strip().lstrip("- ").strip())
        return collected

    def _build_code_change_summary(self, pr_draft: str, diff_text: str) -> list[str]:
        pr_changes = self._extract_section_bullets(pr_draft, "## 変更内容")
        if pr_changes:
            return pr_changes
        if diff_text == "未生成":
            return ["git_diff.patch が未生成のため確認不可"]

        changed_lines = sum(1 for line in diff_text.splitlines() if line.startswith("+") and not line.startswith("+++"))
        return [f"git_diff.patch から {changed_lines} 行の追加差分を確認"]

    def _build_qa_summary(self, qa_report: str) -> list[str]:
        if qa_report == "未生成":
            return ["qa_report.md: 未生成"]
        bullets = self._extract_section_bullets(qa_report, "## テスト観点")
        return bullets[:3] or ["qa_report.md は存在するが要点抽出は確認不可"]

    def _build_code_review_summary(self, code_review: str) -> list[str]:
        if code_review == "未生成":
            return ["code_review.md: 未生成"]
        good_points = self._extract_section_bullets(code_review, "## 良い点")
        concerns = self._extract_section_bullets(code_review, "## 懸念点")
        summary: list[str] = []
        if good_points:
            summary.append(f"良い点: {good_points[0]}")
        if concerns:
            summary.append(f"懸念点: {concerns[0]}")
        return summary or ["code_review.md は存在するが要点抽出は確認不可"]

    def _build_acceptance_summary(self, acceptance_check: dict | None) -> list[str]:
        if not acceptance_check:
            return ["acceptance_check.json: 未生成"]

        summary = [f"overall_status: {acceptance_check.get('overall_status', '確認不可')}"]
        for item in acceptance_check.get("criteria_results", []):
            summary.append(f"{item.get('status', '確認不可')}: {item.get('criterion', '確認不可')}")
        return summary

    def _build_test_summary(self, test_result: dict | None) -> list[str]:
        if not test_result:
            return ["test_result.json: 未生成"]
        return [
            f"status: {test_result.get('status', '確認不可')}",
            f"command: {test_result.get('command', '確認不可')}",
            f"exit_code: {test_result.get('exit_code', '確認不可')}",
        ]

    def _build_additional_fixes(
        self,
        decision: str,
        acceptance_check: dict | None,
        test_result: dict | None,
        code_review: str,
    ) -> list[str]:
        items: list[str] = []
        if decision == "needs_fix":
            items.append("受け入れ条件またはテスト結果に基づき追加修正が必要")
        if acceptance_check and acceptance_check.get("overall_status") == "not_satisfied":
            items.append("acceptance_check.json の not_satisfied 項目を解消する")
        if test_result and test_result.get("status") == "failed":
            items.append("pytest failed の原因を解消する")
        if code_review != "未生成" and ("追加修正" in code_review or "重大" in code_review):
            items.append("Code Review の指摘に基づく修正を確認する")
        return items or ["現時点で追加修正は必須とは断定できない"]

    def _build_pm_points(self, decision: str, acceptance_check: dict | None, test_result: dict | None) -> list[str]:
        points = [f"簡易判定: {decision}"]
        if acceptance_check:
            points.append(f"Acceptance Criteria overall_status を確認する: {acceptance_check.get('overall_status', '確認不可')}")
        else:
            points.append("Acceptance Criteria 判定成果物が不足している")

        if test_result:
            points.append(f"pytest 結果を確認する: {test_result.get('status', '確認不可')}")
        else:
            points.append("Test 実行結果が不足している")
        return points

    def _determine_decision(
        self,
        qa_report: str,
        code_review: str,
        acceptance_check: dict | None,
        test_result: dict | None,
        pr_draft: str,
        diff_text: str,
    ) -> str:
        required_artifacts_present = all(
            item not in (None, "未生成")
            for item in (qa_report, code_review, pr_draft, diff_text)
        ) and acceptance_check is not None and test_result is not None

        if not required_artifacts_present:
            return "needs_human_review"

        acceptance_statuses = {item.get("status") for item in acceptance_check.get("criteria_results", [])}
        test_status = test_result.get("status")
        code_review_requires_fix = "重大" in code_review or "追加修正が必要" in code_review

        if "not_satisfied" in acceptance_statuses or test_status == "failed" or code_review_requires_fix:
            return "needs_fix"

        if test_status == "skipped":
            return "needs_human_review"

        if acceptance_statuses <= {"satisfied", "needs_human_review"} and test_status == "passed":
            return "proceed_with_caution"

        return "needs_human_review"