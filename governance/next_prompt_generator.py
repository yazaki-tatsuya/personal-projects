from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional


DECISION_TO_NEXT_ACTION = {
    "ok": "proceed_to_next_task",
    "needs_fix": "create_patch_task",
    "stop": "stop_and_investigate",
}

FORBIDDEN_KEYS = {
    "raw_prompt",
    "raw_response",
    "system_prompt",
    "api_key",
    "password",
    "secret_value",
    "access_token",
    "refresh_token",
}


@dataclass
class ValidationIssue:
    severity: str
    code: str
    message: str
    field: Optional[str] = None


@dataclass
class ValidationResult:
    ok: bool
    issues: List[ValidationIssue] = field(default_factory=list)


@dataclass
class PromptContext:
    review_id: str
    run_id: str
    decision: str
    decision_reason: str
    next_action: str
    next_task_candidate: Optional[str]
    human_notes: List[str]
    previous_task_result: List[str]
    constraints_to_carry_forward: List[str]
    allowed_files: List[str]
    forbidden_files: List[str]
    required_checks: List[str]
    warnings: List[ValidationIssue] = field(default_factory=list)


@dataclass
class GenerationResult:
    success: bool
    output_path: Optional[str]
    warnings: List[ValidationIssue] = field(default_factory=list)
    errors: List[ValidationIssue] = field(default_factory=list)


def load_review_result(path: str | Path) -> Dict[str, Any]:
    review_result_path = Path(path)
    with review_result_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def validate_review_result_for_prompt(review_result: Dict[str, Any]) -> ValidationResult:
    issues: List[ValidationIssue] = []

    required_fields = [
        "review_id",
        "run_id",
        "decision",
        "decision_reason",
        "next_action",
        "next_task_candidate",
        "human_notes",
        "next_prompt_inputs",
    ]
    for field_name in required_fields:
        if field_name not in review_result:
            issues.append(_error("missing_required_field", f"Required field is missing: {field_name}", field_name))

    next_prompt_inputs = review_result.get("next_prompt_inputs")
    if not isinstance(next_prompt_inputs, dict):
        issues.append(
            _error(
                "missing_next_prompt_inputs",
                "next_prompt_inputs is required and must be an object.",
                "next_prompt_inputs",
            )
        )
        return ValidationResult(ok=False, issues=issues)

    _find_forbidden_keys(review_result, issues)

    _require_type(review_result, "review_id", str, issues)
    _require_type(review_result, "run_id", str, issues)
    _require_type(review_result, "decision", str, issues)
    _require_type(review_result, "decision_reason", str, issues)
    _require_type(review_result, "next_action", str, issues)

    if "next_task_candidate" in review_result:
        next_task_candidate = review_result["next_task_candidate"]
        if next_task_candidate is not None and not isinstance(next_task_candidate, str):
            issues.append(
                _error(
                    "invalid_type",
                    "next_task_candidate must be a string or null.",
                    "next_task_candidate",
                )
            )

    _require_list(review_result, "human_notes", issues)

    required_nested_fields = [
        "previous_task_result",
        "constraints_to_carry_forward",
        "allowed_files",
        "forbidden_files",
        "required_checks",
    ]
    for field_name in required_nested_fields:
        if field_name not in next_prompt_inputs:
            issues.append(
                _error(
                    "missing_required_field",
                    f"Required field is missing: next_prompt_inputs.{field_name}",
                    f"next_prompt_inputs.{field_name}",
                )
            )

    _require_string_or_list(next_prompt_inputs, "previous_task_result", issues, prefix="next_prompt_inputs")
    _require_list(next_prompt_inputs, "constraints_to_carry_forward", issues, prefix="next_prompt_inputs")
    _require_list(next_prompt_inputs, "allowed_files", issues, prefix="next_prompt_inputs")
    _require_list(next_prompt_inputs, "forbidden_files", issues, prefix="next_prompt_inputs")
    _require_list(next_prompt_inputs, "required_checks", issues, prefix="next_prompt_inputs")

    human_notes = review_result.get("human_notes")
    if isinstance(human_notes, list) and not human_notes:
        issues.append(
            _warning(
                "human_notes_empty",
                "human_notes is empty. Human PM should confirm whether supplemental notes are needed.",
                "human_notes",
            )
        )

    allowed_files = next_prompt_inputs.get("allowed_files")
    if isinstance(allowed_files, list) and not allowed_files:
        issues.append(
            _warning(
                "allowed_files_empty",
                "allowed_files is empty. Do not auto-fill it; Human PM should add scope if needed.",
                "next_prompt_inputs.allowed_files",
            )
        )

    forbidden_files = next_prompt_inputs.get("forbidden_files")
    if isinstance(forbidden_files, list) and not forbidden_files:
        issues.append(
            _warning(
                "forbidden_files_empty",
                "forbidden_files is empty. Human PM should confirm repository boundaries remain explicit.",
                "next_prompt_inputs.forbidden_files",
            )
        )

    required_checks = next_prompt_inputs.get("required_checks")
    if isinstance(required_checks, list) and not required_checks:
        issues.append(
            _warning(
                "required_checks_empty",
                "required_checks is empty. Human PM should confirm verification commands.",
                "next_prompt_inputs.required_checks",
            )
        )

    if review_result.get("decision") == "ok" and review_result.get("next_task_candidate") is None:
        issues.append(
            _warning(
                "next_task_candidate_missing_for_ok",
                "next_task_candidate is null even though decision is ok.",
                "next_task_candidate",
            )
        )

    if review_result.get("decision") == "needs_fix" and isinstance(allowed_files, list) and _looks_broad_scope(allowed_files):
        issues.append(
            _warning(
                "allowed_files_too_broad",
                "allowed_files may be too broad for needs_fix. Limit the patch scope to pointed issues only.",
                "next_prompt_inputs.allowed_files",
            )
        )

    if review_result.get("decision") == "stop" and isinstance(allowed_files, list) and allowed_files:
        issues.append(
            _warning(
                "allowed_files_present_for_stop",
                "allowed_files is populated even though stop should avoid implementation changes.",
                "next_prompt_inputs.allowed_files",
            )
        )

    has_error = any(issue.severity == "error" for issue in issues)
    return ValidationResult(ok=not has_error, issues=issues)


def check_decision_next_action_consistency(review_result: Dict[str, Any]) -> ValidationResult:
    issues: List[ValidationIssue] = []
    decision = review_result.get("decision")
    next_action = review_result.get("next_action")

    if decision not in DECISION_TO_NEXT_ACTION:
        issues.append(_error("unknown_decision", f"Unknown decision: {decision}", "decision"))

    if next_action not in DECISION_TO_NEXT_ACTION.values():
        issues.append(_error("unknown_next_action", f"Unknown next_action: {next_action}", "next_action"))

    if not issues and DECISION_TO_NEXT_ACTION[decision] != next_action:
        issues.append(
            _error(
                "decision_next_action_mismatch",
                f"decision '{decision}' requires next_action '{DECISION_TO_NEXT_ACTION[decision]}', got '{next_action}'.",
                "next_action",
            )
        )

    return ValidationResult(ok=not issues, issues=issues)


def classify_prompt_kind(review_result: Dict[str, Any]) -> str:
    return str(review_result["decision"])


def build_prompt_context(review_result: Dict[str, Any]) -> PromptContext:
    validation = validate_review_result_for_prompt(review_result)
    consistency = check_decision_next_action_consistency(review_result)
    errors = [issue for issue in validation.issues + consistency.issues if issue.severity == "error"]
    if errors:
        message = "; ".join(issue.message for issue in errors)
        raise ValueError(f"review_result is not valid for prompt generation: {message}")

    warnings = [issue for issue in validation.issues + consistency.issues if issue.severity == "warning"]
    next_prompt_inputs = review_result["next_prompt_inputs"]

    return PromptContext(
        review_id=review_result["review_id"],
        run_id=review_result["run_id"],
        decision=review_result["decision"],
        decision_reason=review_result["decision_reason"],
        next_action=review_result["next_action"],
        next_task_candidate=review_result.get("next_task_candidate"),
        human_notes=list(review_result["human_notes"]),
        previous_task_result=_normalize_string_list(next_prompt_inputs["previous_task_result"]),
        constraints_to_carry_forward=list(next_prompt_inputs["constraints_to_carry_forward"]),
        allowed_files=list(next_prompt_inputs["allowed_files"]),
        forbidden_files=list(next_prompt_inputs["forbidden_files"]),
        required_checks=list(next_prompt_inputs["required_checks"]),
        warnings=warnings,
    )


def render_next_prompt_draft(context: PromptContext) -> str:
    if context.decision == "ok":
        return render_ok_prompt(context)
    if context.decision == "needs_fix":
        return render_needs_fix_prompt(context)
    if context.decision == "stop":
        return render_stop_prompt(context)
    raise ValueError(f"Unsupported prompt kind: {context.decision}")


def render_ok_prompt(context: PromptContext) -> str:
    sections = [
        "# Next Cline Prompt Draft",
        "",
        "Next Task draft for Human PM review before any Cline input.",
        "",
        build_human_pm_checklist(context),
        _render_warnings(context),
        "## 前Taskのレビュー結果",
        f"- review_id: `{context.review_id}`",
        f"- run_id: `{context.run_id}`",
        "- 前Taskのレビュー結果は `ok` でした。",
        f"- decision_reason: {context.decision_reason}",
        "- `ok` は正式承認ではありません。",
        "- `review_result.decision = ok` は `approval_status = approved` を意味しません。",
        "",
        "## 今回の目的",
        f"- 次Taskとして `{context.next_task_candidate or 'Human PMが追記してください'}` を進めるための draft を整える。",
        "- 生成支援はHuman PM判断の代替ではない。",
        "- 生成物はCline投入前のdraftであり、Human PMが最終確認してからClineへ貼る。",
        "",
        "## 変更対象または調査対象",
        _render_allowed_files(context, "- allowed_files が空です。Human PMが変更対象を追記してください。"),
        "",
        "## 変更してはいけないもの",
        _render_forbidden_files(context),
        "",
        "## 実施内容",
        f"- Next Task として `{context.next_task_candidate or 'Human PMがTask名を追記してください'}` に取り組む。",
        "- 前Taskの完了内容と制約を踏まえて必要最小限の作業のみを行う。",
        "- `forbidden_files` を維持し、`required_checks` を弱めない。",
        "- Clineへの自動投入はしない。",
        "",
        "## 引き継ぐ文脈",
        "### previous_task_result",
        _render_bullets(context.previous_task_result),
        "",
        "### human_notes",
        _render_bullets(context.human_notes, "- human_notes は空です。Human PMが補足してください。"),
        "",
        "### constraints_to_carry_forward",
        _render_bullets(context.constraints_to_carry_forward),
        "",
        "### required_checks",
        _render_bullets(context.required_checks, "- required_checks は空です。Human PMが確認コマンドを補足してください。"),
        "",
        build_safety_boundary(context),
        "",
        "## 確認コマンド",
        _render_checks(context.required_checks),
        "",
        "## changes.diff 作成",
        "- 今回変更したファイルを対象に `changes.diff` を更新する。",
        "",
        "## 完了報告に含めるもの",
        "- 変更ファイル一覧",
        "- 実施内容の要約",
        "- 実行した確認コマンドと結果",
        "- warning の有無とHuman PMへの確認事項",
        "- 最新の `changes.diff`",
        "",
        "## 期待するゴール",
        "- 次Taskの draft が Human PM によって安全に確認できる。",
        "- 制約と確認コマンドを維持したまま次の作業に進める。",
    ]
    return "\n".join(section for section in sections if section is not None)


def render_needs_fix_prompt(context: PromptContext) -> str:
    sections = [
        "# Next Cline Prompt Draft",
        "",
        "Patch Task draft for Human PM review before any Cline input.",
        "",
        build_human_pm_checklist(context),
        _render_warnings(context),
        "## 前Taskのレビュー結果",
        f"- review_id: `{context.review_id}`",
        f"- run_id: `{context.run_id}`",
        "- 前Taskのレビュー結果は `needs_fix` でした。",
        f"- decision_reason: {context.decision_reason}",
        "- 今回は次Taskへ進みません。",
        "",
        "## 今回の目的",
        "- Patch Task としてレビュー指摘箇所のみを修正する。",
        "- 追加実装は禁止する。",
        "- 修正後に再レビューを受ける。",
        "",
        "## 変更対象または調査対象",
        _render_allowed_files(context, "- allowed_files が空です。Human PMが修正対象を明示してください。"),
        "",
        "## 変更してはいけないもの",
        _render_forbidden_files(context),
        "",
        "## 実施内容",
        "- Patch Task として指摘箇所のみ修正する。",
        "- 次Taskへ進まない。",
        "- 追加実装禁止。",
        "- 周辺改善のついで修正禁止。",
        "- `allowed_files` を修正対象として扱い、それ以外へ広げない。",
        "- 修正後に再レビューを受ける。",
        "",
        "## 引き継ぐ文脈",
        "### previous_task_result",
        _render_bullets(context.previous_task_result),
        "",
        "### human_notes",
        _render_bullets(context.human_notes, "- human_notes は空です。Human PMが補足してください。"),
        "",
        "### constraints_to_carry_forward",
        _render_bullets(context.constraints_to_carry_forward),
        "",
        "### required_checks",
        _render_bullets(context.required_checks, "- required_checks は空です。Human PMが確認コマンドを補足してください。"),
        "",
        build_safety_boundary(context),
        "",
        "## 確認コマンド",
        _render_checks(context.required_checks),
        "",
        "## changes.diff 作成",
        "- 今回の Patch Task の差分を対象に `changes.diff` を更新する。",
        "",
        "## 完了報告に含めるもの",
        "- 修正対象と修正内容",
        "- 指摘箇所のみを修正したことの説明",
        "- 実行した確認コマンドと結果",
        "- 再レビュー前提であることの明記",
        "- 最新の `changes.diff`",
        "",
        "## 期待するゴール",
        "- レビュー指摘箇所だけが安全に補正される。",
        "- スコープ外の追加実装なく再レビューへ戻せる。",
    ]
    return "\n".join(section for section in sections if section is not None)


def render_stop_prompt(context: PromptContext) -> str:
    sections = [
        "# Next Cline Prompt Draft",
        "",
        "Investigation Task draft for Human PM review before any Cline input.",
        "",
        build_human_pm_checklist(context),
        _render_warnings(context),
        "## 前Taskのレビュー結果",
        f"- review_id: `{context.review_id}`",
        f"- run_id: `{context.run_id}`",
        "- 前Taskのレビュー結果は `stop` でした。",
        f"- decision_reason: {context.decision_reason}",
        "- 今回は次Taskへ進みません。",
        "- Patch Task にも進みません。",
        "",
        "## 今回の目的",
        "- Investigation Task として原因調査と影響範囲確認のみを行う。",
        "- 調査結果をHuman PMへ報告し、次判断を待つ。",
        "",
        "## 変更対象または調査対象",
        "- 調査対象は `decision_reason` と `human_notes` に基づく原因と影響範囲。",
        "- 既存ファイルの読み取りや状況確認を中心に行う。",
        "",
        "## 変更してはいけないもの",
        _render_forbidden_files(context),
        "- 実装変更禁止。",
        "- 自動修正禁止。",
        "- ファイル変更は原則禁止。",
        "",
        "## 実施内容",
        "- 原因調査と影響範囲確認のみ行う。",
        "- 実装を進めない。",
        "- Patch Task として修正しない。",
        "- 自動修正しない。",
        "- 調査結果をHuman PMへ報告し、次判断を待つ。",
        "",
        "## 引き継ぐ文脈",
        "### previous_task_result",
        _render_bullets(context.previous_task_result),
        "",
        "### human_notes",
        _render_bullets(context.human_notes, "- human_notes は空です。Human PMが補足してください。"),
        "",
        "### constraints_to_carry_forward",
        _render_bullets(context.constraints_to_carry_forward),
        "",
        "### required_checks",
        _render_bullets(context.required_checks, "- required_checks は空です。Human PMが確認コマンドを補足してください。"),
        "",
        build_safety_boundary(context),
        "",
        "## 確認コマンド",
        _render_checks(context.required_checks),
        "",
        "## 完了報告に含めるもの",
        "- 調査対象と調査結果",
        "- 影響範囲の整理",
        "- 実装変更を行っていないことの明記",
        "- Human PMへ引き継ぐ判断材料",
        "",
        "## 期待するゴール",
        "- 実装変更を伴わずに安全な調査結果が整理される。",
        "- Human PM が次判断を行う材料がそろう。",
    ]
    return "\n".join(section for section in sections if section is not None)


def build_human_pm_checklist(context: PromptContext) -> str:
    if context.decision == "ok":
        items = [
            "- [ ] 前Taskの `review_result.json` を確認した",
            "- [ ] `decision = ok` であることを確認した",
            "- [ ] 今回Taskの目的が明確である",
            "- [ ] 変更対象が限定されている",
            "- [ ] 禁止事項が維持されている",
            "- [ ] 確認コマンドが明記されている",
            "- [ ] Clineへ次Taskとして貼り付けてよい",
        ]
    elif context.decision == "needs_fix":
        items = [
            "- [ ] 前Taskの `review_result.json` を確認した",
            "- [ ] `decision = needs_fix` であることを確認した",
            "- [ ] 修正対象が限定されている",
            "- [ ] 追加実装が禁止されている",
            "- [ ] 確認コマンドが明記されている",
            "- [ ] ClineへPatch Taskとして貼り付けてよい",
        ]
    else:
        items = [
            "- [ ] 前Taskの `review_result.json` を確認した",
            "- [ ] `decision = stop` であることを確認した",
            "- [ ] 今回は実装を進めない",
            "- [ ] 調査対象が限定されている",
            "- [ ] ファイル変更は原則禁止されている",
            "- [ ] Clineへ調査指示として貼り付けてよい",
        ]

    return "\n".join([
        "## Human PM確認",
        "",
        *items,
        "",
        "この確認欄は正式承認ではありません。",
        "Human PMがCline投入前に確認するための欄です。",
    ])


def build_safety_boundary(context: PromptContext) -> str:
    return "\n".join([
        "## 安全境界",
        "",
        "- このdraftは正式承認ではない。",
        "- `review_result.decision` は正式承認ではない。",
        "- `approval_status = approved` を意味しない。",
        "- QA passは承認ではない。",
        "- Policy passは承認ではない。",
        "- converterは正式承認しない。",
        "- ClineはHuman PMの判断を代替しない。",
        "- commit / push / merge / PR作成は禁止。",
        "- Azure / SaaS / DB / 本番操作は禁止。",
        "- 実API / LLM呼び出しは禁止。",
        "- raw prompt / raw response / system prompt / secret / token / `.env` は保存しない。",
        "- Human PMが最終判断する。",
    ])


def write_next_prompt_draft(output_path: str | Path, content: str) -> None:
    draft_path = Path(output_path)
    draft_path.parent.mkdir(parents=True, exist_ok=True)
    draft_path.write_text(content, encoding="utf-8")


def generate_next_prompt_draft(review_result_path: str | Path, output_path: str | Path) -> GenerationResult:
    warnings: List[ValidationIssue] = []
    errors: List[ValidationIssue] = []

    try:
        review_result = load_review_result(review_result_path)
    except FileNotFoundError:
        errors.append(_error("review_result_not_found", "review_result.json was not found.", "review_result_path"))
        return GenerationResult(success=False, output_path=None, warnings=warnings, errors=errors)
    except json.JSONDecodeError as exc:
        errors.append(_error("json_load_failed", f"Failed to parse review_result.json: {exc}", "review_result_path"))
        return GenerationResult(success=False, output_path=None, warnings=warnings, errors=errors)

    validation = validate_review_result_for_prompt(review_result)
    consistency = check_decision_next_action_consistency(review_result)
    warnings = [issue for issue in validation.issues + consistency.issues if issue.severity == "warning"]
    errors = [issue for issue in validation.issues + consistency.issues if issue.severity == "error"]

    if errors:
        return GenerationResult(success=False, output_path=None, warnings=warnings, errors=errors)

    context = build_prompt_context(review_result)
    content = render_next_prompt_draft(context)
    write_next_prompt_draft(output_path, content)
    return GenerationResult(success=True, output_path=str(output_path), warnings=warnings, errors=[])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate next_cline_prompt_draft.md from review_result.json."
    )
    parser.add_argument(
        "--review-result",
        required=True,
        dest="review_result",
        help="Path to the input review_result.json file.",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Path to the output next_cline_prompt_draft.md file.",
    )

    args = parser.parse_args(argv)
    result = generate_next_prompt_draft(args.review_result, args.output)

    if result.success:
        print("Generated next prompt draft")
        print(f"Output path: {result.output_path}")
        print(f"Warning count: {len(result.warnings)}")
        for warning in result.warnings:
            field_suffix = f" ({warning.field})" if warning.field else ""
            print(f"WARNING {warning.code}{field_suffix}: {warning.message}")
        return 0

    print("Failed to generate next prompt draft", file=sys.stderr)
    for error in result.errors:
        field_suffix = f" ({error.field})" if error.field else ""
        print(f"ERROR {error.code}{field_suffix}: {error.message}", file=sys.stderr)
    return 1


def _find_forbidden_keys(payload: Any, issues: List[ValidationIssue], path: str = "") -> None:
    if isinstance(payload, dict):
        for key, value in payload.items():
            current_path = f"{path}.{key}" if path else key
            if key in FORBIDDEN_KEYS:
                issues.append(_error("forbidden_key_detected", f"Forbidden sensitive key detected: {key}", current_path))
            _find_forbidden_keys(value, issues, current_path)
    elif isinstance(payload, list):
        for index, item in enumerate(payload):
            next_path = f"{path}[{index}]" if path else f"[{index}]"
            _find_forbidden_keys(item, issues, next_path)


def _looks_broad_scope(allowed_files: List[str]) -> bool:
    broad_entries = {".", "./", "*", "**", "/", "governance/", "tests/", "docs/"}
    return any(entry in broad_entries or entry.endswith("/**") for entry in allowed_files)


def _require_type(payload: Dict[str, Any], field_name: str, expected_type: type, issues: List[ValidationIssue]) -> None:
    if field_name in payload and not isinstance(payload[field_name], expected_type):
        issues.append(_error("invalid_type", f"{field_name} must be of type {expected_type.__name__}.", field_name))


def _require_list(payload: Dict[str, Any], field_name: str, issues: List[ValidationIssue], prefix: Optional[str] = None) -> None:
    full_name = f"{prefix}.{field_name}" if prefix else field_name
    if field_name in payload:
        value = payload[field_name]
        if not isinstance(value, list):
            issues.append(_error("invalid_type", f"{full_name} must be a list.", full_name))
            return
        if not all(isinstance(item, str) for item in value):
            issues.append(_error("invalid_list_item_type", f"{full_name} must contain only strings.", full_name))


def _require_string_or_list(payload: Dict[str, Any], field_name: str, issues: List[ValidationIssue], prefix: Optional[str] = None) -> None:
    full_name = f"{prefix}.{field_name}" if prefix else field_name
    if field_name not in payload:
        return

    value = payload[field_name]
    if isinstance(value, str):
        return
    if isinstance(value, list):
        if not all(isinstance(item, str) for item in value):
            issues.append(_error("invalid_list_item_type", f"{full_name} must contain only strings.", full_name))
        return

    issues.append(_error("invalid_type", f"{full_name} must be a string or list of strings.", full_name))


def _normalize_string_list(value: str | List[str]) -> List[str]:
    if isinstance(value, str):
        return [value]
    return list(value)


def _render_warnings(context: PromptContext) -> str:
    if not context.warnings:
        return ""
    lines = ["## Warnings", ""]
    for issue in context.warnings:
        field_suffix = f" (`{issue.field}`)" if issue.field else ""
        lines.append(f"- {issue.code}{field_suffix}: {issue.message}")
    lines.append("")
    return "\n".join(lines)


def _render_allowed_files(context: PromptContext, empty_guidance: str) -> str:
    if not context.allowed_files:
        return empty_guidance
    return _render_bullets(context.allowed_files)


def _render_forbidden_files(context: PromptContext) -> str:
    if not context.forbidden_files:
        return "- forbidden_files は空です。Human PMが禁止対象を明示してください。"
    return _render_bullets(context.forbidden_files)


def _render_bullets(items: List[str], empty_message: Optional[str] = None) -> str:
    if not items:
        return empty_message or "- なし"
    return "\n".join(f"- {item}" for item in items)


def _render_checks(required_checks: List[str]) -> str:
    if not required_checks:
        return "- Human PMが必要な確認コマンドを追記してください。"
    return "\n".join(f"- `{check}`" for check in required_checks)


def _error(code: str, message: str, field: Optional[str] = None) -> ValidationIssue:
    return ValidationIssue(severity="error", code=code, message=message, field=field)


def _warning(code: str, message: str, field: Optional[str] = None) -> ValidationIssue:
    return ValidationIssue(severity="warning", code=code, message=message, field=field)


if __name__ == "__main__":
    raise SystemExit(main())