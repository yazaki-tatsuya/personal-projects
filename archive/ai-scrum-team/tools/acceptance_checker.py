from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


VALID_STATUSES = {"satisfied", "needs_human_review", "not_satisfied"}


class AcceptanceCriteriaChecker:
    def evaluate(
        self,
        task_id: str,
        work_item: dict,
        diff_path: str,
        pr_draft_path: str,
    ) -> dict:
        diff_text = Path(diff_path).read_text(encoding="utf-8") if Path(diff_path).exists() else ""
        pr_text = Path(pr_draft_path).read_text(encoding="utf-8") if Path(pr_draft_path).exists() else ""
        combined_text = f"{diff_text}\n{pr_text}"

        criteria_results = []
        for criterion in work_item.get("acceptance_criteria", []):
            lowered = criterion.lower()

            if "yyyy-mm-dd hh:mm:ss [level] message" in lowered:
                has_timestamp = "%Y-%m-%d %H:%M:%S" in combined_text
                has_uppercase = "upper()" in combined_text
                status = "satisfied" if has_timestamp and has_uppercase else "needs_human_review"
                reason = (
                    "差分に timestamp フォーマット指定と level 大文字化が含まれているため"
                    if status == "satisfied"
                    else "差分とPRドラフトだけではログ形式の成立を断定しきれないため"
                )
                evidence = [
                    "git_diff.patch に %Y-%m-%d %H:%M:%S が含まれる" if has_timestamp else "timestamp フォーマットの明示が見つからない",
                    "git_diff.patch に upper() が含まれる" if has_uppercase else "level 大文字化の明示が見つからない",
                ]
            elif "既存処理の挙動に影響がない" in criterion:
                limited_change = "logging_utils.py" in combined_text or "format_log" in combined_text
                documented_risk = "リスク" in pr_text or "確認事項" in pr_text
                status = "needs_human_review"
                reason = "差分上は軽微変更に見えるが、回帰影響は人間確認またはテスト結果と併せた判断が必要なため"
                evidence = [
                    "差分は主に logging_utils.py / format_log に関する変更" if limited_change else "差分範囲の追加確認が必要",
                    "pr_draft.md にリスクまたは確認事項が記載されている" if documented_risk else "PRドラフトの補足説明が不足している",
                ]
            elif "変更方針とテスト観点が明記されている" in criterion:
                has_test_points = "## テスト観点" in pr_text
                has_change_policy = "## 変更内容" in pr_text or "## リスク・確認事項" in pr_text
                status = "satisfied" if has_test_points and has_change_policy else "not_satisfied"
                reason = (
                    "PRドラフトに変更内容とテスト観点が記載されているため"
                    if status == "satisfied"
                    else "PRドラフト内の変更方針またはテスト観点の記述が不足しているため"
                )
                evidence = [
                    "pr_draft.md に ## テスト観点 がある" if has_test_points else "テスト観点セクションなし",
                    "pr_draft.md に変更内容または確認事項の記述がある" if has_change_policy else "変更方針を判断できる記述なし",
                ]
            else:
                status = "needs_human_review"
                reason = "この受け入れ条件に対する自動判定ルールが未定義のため"
                evidence = ["manual_check_required"]

            criteria_results.append(
                {
                    "criterion": criterion,
                    "status": status,
                    "reason": reason,
                    "evidence": evidence,
                }
            )

        statuses = {item["status"] for item in criteria_results}
        if "not_satisfied" in statuses:
            overall_status = "not_satisfied"
        elif statuses == {"satisfied"}:
            overall_status = "satisfied"
        else:
            overall_status = "needs_human_review"

        remaining_questions = []
        if any(item["status"] == "needs_human_review" for item in criteria_results):
            remaining_questions.extend(
                [
                    "既存処理への非影響をどこまで追加確認するか",
                    "実PR作成前に追加の回帰テストが必要か",
                ]
            )

        return {
            "task_id": task_id,
            "work_item_id": work_item["id"],
            "criteria_results": criteria_results,
            "overall_status": overall_status,
            "remaining_questions": remaining_questions,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

    def generate(
        self,
        task_dir: Path,
        task_id: str,
        work_item: dict,
        diff_path: str,
        pr_draft_path: str,
    ) -> tuple[dict, Path]:
        result = self.evaluate(
            task_id=task_id,
            work_item=work_item,
            diff_path=diff_path,
            pr_draft_path=pr_draft_path,
        )
        output_path = task_dir / "acceptance_check.json"
        output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        return result, output_path