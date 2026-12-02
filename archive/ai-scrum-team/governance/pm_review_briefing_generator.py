from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import re
import sys
from typing import Any


REQUIRED_JSON_ARTIFACTS = {
    "runtime.json": "runtime",
    "evidence.json": "evidence",
    "ai_artifact.json": "ai_artifact",
    "qa_result.json": "qa_result",
    "policy_decision.json": "policy_decision",
    "approval.json": "approval",
}
REQUIRED_TEXT_ARTIFACTS = {
    "audit_event.jsonl": "audit_event_text",
    "human_summary.md": "human_summary_text",
}
OPTIONAL_ARTIFACT_PATHS = (
    Path("qa_review_note.md"),
    Path("policy_review_note.md"),
    Path("artifact_summary.md"),
    Path("next_cline_prompt.md"),
    Path("next_cline_prompt_draft.md"),
    Path("review") / "review_result_template.md",
    Path("review") / "review_result.json",
    Path("review") / "review_result.md",
    Path("review") / "next_cline_prompt_draft.md",
)


@dataclass(frozen=True)
class ValidationIssue:
    code: str
    message: str
    severity: str
    path: str | None = None


@dataclass(frozen=True)
class ValidationResult:
    errors: list[ValidationIssue]
    warnings: list[ValidationIssue]

    @property
    def ok(self) -> bool:
        return not self.errors


@dataclass(frozen=True)
class GovernanceArtifacts:
    input_dir: Path
    runtime: dict[str, Any] | None
    evidence: dict[str, Any] | None
    ai_artifact: dict[str, Any] | None
    qa_result: dict[str, Any] | None
    policy_decision: dict[str, Any] | None
    approval: dict[str, Any] | None
    audit_event_text: str | None
    human_summary_text: str | None
    optional_artifacts: dict[str, str]


@dataclass(frozen=True)
class BriefingGenerationResult:
    output_path: Path
    content: str | None
    errors: list[ValidationIssue]
    warnings: list[ValidationIssue]


def load_governance_artifacts(input_dir: Path) -> tuple[GovernanceArtifacts | None, ValidationResult]:
    base_dir = Path(input_dir)
    errors: list[ValidationIssue] = []
    warnings: list[ValidationIssue] = []

    if not base_dir.exists() or not base_dir.is_dir():
        errors.append(_error("input_dir_not_found", f"input_dir does not exist: {base_dir}", str(base_dir)))
        return None, ValidationResult(errors=errors, warnings=warnings)

    missing_required = [
        file_name
        for file_name in [*REQUIRED_JSON_ARTIFACTS.keys(), *REQUIRED_TEXT_ARTIFACTS.keys()]
        if not (base_dir / file_name).is_file()
    ]
    if missing_required:
        for file_name in sorted(missing_required):
            errors.append(
                _error(
                    "missing_required_artifact",
                    f"Required governance artifact is missing: {file_name}",
                    file_name,
                )
            )
        return None, ValidationResult(errors=errors, warnings=warnings)

    loaded_json: dict[str, dict[str, Any] | None] = {}
    for file_name, field_name in REQUIRED_JSON_ARTIFACTS.items():
        payload, issue = _read_json_artifact(base_dir / file_name)
        if issue is not None:
            errors.append(issue)
        loaded_json[field_name] = payload

    loaded_text: dict[str, str | None] = {}
    for file_name, field_name in REQUIRED_TEXT_ARTIFACTS.items():
        payload, issue = _read_text_artifact(base_dir / file_name)
        if issue is not None:
            errors.append(issue)
        loaded_text[field_name] = payload

    optional_artifacts: dict[str, str] = {}
    for relative_path in OPTIONAL_ARTIFACT_PATHS:
        artifact_path = base_dir / relative_path
        if not artifact_path.exists():
            continue
        payload, issue = _read_text_artifact(artifact_path, severity="warning")
        if issue is not None:
            warnings.append(issue)
            continue
        if payload is not None:
            optional_artifacts[_display_path(relative_path)] = payload

    if errors:
        return None, ValidationResult(errors=errors, warnings=warnings)

    artifacts = GovernanceArtifacts(
        input_dir=base_dir,
        runtime=loaded_json["runtime"],
        evidence=loaded_json["evidence"],
        ai_artifact=loaded_json["ai_artifact"],
        qa_result=loaded_json["qa_result"],
        policy_decision=loaded_json["policy_decision"],
        approval=loaded_json["approval"],
        audit_event_text=loaded_text["audit_event_text"],
        human_summary_text=loaded_text["human_summary_text"],
        optional_artifacts=optional_artifacts,
    )
    return artifacts, ValidationResult(errors=errors, warnings=warnings)


def validate_pm_briefing_inputs(artifacts: GovernanceArtifacts) -> ValidationResult:
    errors: list[ValidationIssue] = []
    warnings: list[ValidationIssue] = []

    required_values = {
        "runtime.json": artifacts.runtime,
        "evidence.json": artifacts.evidence,
        "ai_artifact.json": artifacts.ai_artifact,
        "qa_result.json": artifacts.qa_result,
        "policy_decision.json": artifacts.policy_decision,
        "approval.json": artifacts.approval,
        "audit_event.jsonl": artifacts.audit_event_text,
        "human_summary.md": artifacts.human_summary_text,
    }
    for path, value in required_values.items():
        if value is None:
            errors.append(
                _error(
                    "required_artifact_not_loaded",
                    f"Required governance artifact could not be loaded: {path}",
                    path,
                )
            )

    if errors:
        return ValidationResult(errors=errors, warnings=warnings)

    forbidden_targets = {
        "runtime.json": _serialize_json_like(artifacts.runtime),
        "evidence.json": _serialize_json_like(artifacts.evidence),
        "ai_artifact.json": _serialize_json_like(artifacts.ai_artifact),
        "qa_result.json": _serialize_json_like(artifacts.qa_result),
        "policy_decision.json": _serialize_json_like(artifacts.policy_decision),
        "approval.json": _serialize_json_like(artifacts.approval),
        "audit_event.jsonl": artifacts.audit_event_text or "",
        "human_summary.md": artifacts.human_summary_text or "",
    }
    for relative_path, content in artifacts.optional_artifacts.items():
        forbidden_targets[relative_path] = content

    for path, content in forbidden_targets.items():
        errors.extend(_detect_forbidden_content(content, path))

    review_result_json_path = artifacts.input_dir / "review" / "review_result.json"
    review_result_md_path = artifacts.input_dir / "review" / "review_result.md"
    ai_note_paths = {
        "qa_review_note.md": "qa_note_missing",
        "policy_review_note.md": "policy_note_missing",
        "artifact_summary.md": "artifact_summary_missing",
    }

    if not (review_result_json_path.exists() or review_result_md_path.exists()):
        warnings.append(
            _warning(
                "review_result_missing",
                "Finalized review_result was not found. Review remains pending until Human PM finalizes it.",
                "review/",
            )
        )
    for relative_path, code in ai_note_paths.items():
        if not (artifacts.input_dir / relative_path).exists():
            warnings.append(
                _warning(
                    code,
                    f"Optional AI note artifact was not found: {relative_path}. Human PM should treat the related conclusion as missing or unknown evidence.",
                    relative_path,
                )
            )

    if not _next_prompt_available(artifacts):
        warnings.append(
            _warning(
                "next_prompt_readiness_unknown",
                "No next prompt artifact was found at next_cline_prompt.md or next_cline_prompt_draft.md. Next prompt readiness remains unknown for Human PM review.",
                "next_cline_prompt.md / next_cline_prompt_draft.md",
            )
        )

    statuses = _collect_statuses(artifacts)
    unknown_fields = [name for name in ("qa_status", "policy_status", "approval_status") if statuses[name] == "unknown"]
    for field_name in unknown_fields:
        warnings.append(
            _warning(
                "status_unknown",
                f"{field_name} could not be confidently determined and remains unknown.",
                field_name,
            )
        )

    return ValidationResult(errors=errors, warnings=warnings)


def extract_current_state(artifacts: GovernanceArtifacts) -> dict[str, str]:
    statuses = _collect_statuses(artifacts)
    return {
        "Input status": "input_ready" if _required_artifacts_loaded(artifacts) else "unknown",
        "Governance output status": (
            "governance_output_ready" if _required_artifacts_loaded(artifacts) else "unknown"
        ),
        "QA status": statuses["qa_status"],
        "Policy status": statuses["policy_status"],
        "Approval status": statuses["approval_status"],
        "Review status": statuses["review_status"],
        "Next prompt status": statuses["next_prompt_status"],
    }


def build_source_artifacts_table(artifacts: GovernanceArtifacts) -> str:
    rows = [
        ("runtime.json", "yes", "yes", "Required governance runtime artifact loaded"),
        ("evidence.json", "yes", "yes", "Required evidence artifact loaded"),
        ("audit_event.jsonl", "yes", "yes", "Required audit event log loaded"),
        ("ai_artifact.json", "yes", "yes", "Required AI artifact summary loaded"),
        ("qa_result.json", "yes", "yes", f"QA status: {_collect_statuses(artifacts)['qa_status']}"),
        (
            "policy_decision.json",
            "yes",
            "yes",
            f"Policy status: {_collect_statuses(artifacts)['policy_status']}",
        ),
        (
            "approval.json",
            "yes",
            "yes",
            f"Approval status: {_collect_statuses(artifacts)['approval_status']}",
        ),
        ("human_summary.md", "yes", "yes", "Required human summary loaded"),
    ]

    for relative_path in OPTIONAL_ARTIFACT_PATHS:
        artifact_path = artifacts.input_dir / relative_path
        key = _display_path(relative_path)
        present = "yes" if artifact_path.exists() else "no"
        reviewed = "yes" if key in artifacts.optional_artifacts else "no"
        if present == "no":
            note = "Optional artifact not present"
        elif reviewed == "yes":
            note = "Optional artifact loaded"
        else:
            note = "Optional artifact present but could not be read"
        rows.append((key, present, reviewed, note))

    lines = ["| Artifact | Present | Reviewed | Notes |", "|---|---:|---:|---|"]
    lines.extend(f"| {artifact} | {present} | {reviewed} | {notes} |" for artifact, present, reviewed, notes in rows)
    return "\n".join(lines)


def build_key_findings(artifacts: GovernanceArtifacts) -> str:
    statuses = _collect_statuses(artifacts)
    recommendation, _, _ = _determine_recommended_action(artifacts)
    findings = [
        (
            f"QA status is `{statuses['qa_status']}`.",
            "qa_result.json",
            _impact_for_qa_status(statuses["qa_status"]),
            "QA pass is not approval; QA fail should return to patch planning.",
        ),
        (
            f"Policy status is `{statuses['policy_status']}`.",
            "policy_decision.json",
            _impact_for_policy_status(statuses["policy_status"]),
            "Policy pass is not approval; Human PM must confirm any warning or unknown state.",
        ),
        (
            f"Approval status is `{statuses['approval_status']}`.",
            "approval.json",
            _impact_for_approval_status(statuses["approval_status"]),
            "Approval is Human PM only and must not be auto-inferred from this briefing.",
        ),
        (
            f"Review status is `{statuses['review_status']}`.",
            "review/review_result.json or review/review_result.md",
            "Formal review_result remains separate from this draft briefing.",
            "If review is pending, Human PM still needs to finalize the review result.",
        ),
        (
            f"Recommended next action candidate is `{recommendation}`.",
            "qa_result.json / policy_decision.json / approval.json",
            "This is a recommendation only and not a final decision.",
            "Human PM may adopt, revise, or reject the candidate.",
        ),
    ]
    lines = ["| Finding | Evidence Artifact | Impact | PM Attention |", "| --- | --- | --- | --- |"]
    lines.extend(
        f"| {finding} | {evidence} | {impact} | {attention} |"
        for finding, evidence, impact, attention in findings
    )
    return "\n".join(lines)


def build_risk_summary(artifacts: GovernanceArtifacts) -> str:
    risk_summary = _calculate_risk_summary(artifacts)
    lines = [
        "| Risk Category | Level | Evidence | Recommended Handling |",
        "| ------------- | ----- | -------- | -------------------- |",
    ]
    for category, details in risk_summary.items():
        lines.append(
            f"| {category} | {details['level']} | {details['evidence']} | {details['handling']} |"
        )
    return "\n".join(lines)


def build_qpa_highlights(artifacts: GovernanceArtifacts) -> str:
    statuses = _collect_statuses(artifacts)
    sections = [
        "### QA",
        f"- Status: {statuses['qa_status']}",
        "- Evidence: qa_result.json",
        "- Concern: QA pass is not approval.",
        "",
        "### Policy",
        f"- Status: {statuses['policy_status']}",
        "- Evidence: policy_decision.json",
        "- Concern: Policy pass is not approval.",
        "",
        "### Approval",
        f"- Status: {statuses['approval_status']}",
        "- Evidence: approval.json",
        "- Concern: Approval is Human PM only.",
    ]
    return "\n".join(sections)


def build_decision_options() -> str:
    return "\n".join(
        [
            "| Option | When to choose | Benefits | Risks | Next step |",
            "| --- | --- | --- | --- | --- |",
            "| ok | Evidence looks sufficient and Human PM confirms governance boundaries | Enables continued progress | May be misread as approval if wording is careless | Finalize review_result explicitly before any downstream action |",
            "| needs_fix | Artifact gaps, QA failure, or localized corrections are needed | Supports targeted repair without widening scope | Adds another review cycle | Return for a patch task and re-review the result |",
            "| stop | Policy failure, forbidden content, or severe boundary confusion is found | Prevents unsafe progression | Blocks momentum until resolved | Stop and investigate the issue with Human PM oversight |",
            "| defer | Evidence is incomplete or too unknown for a confident call | Preserves decision quality under uncertainty | Delays the next step | Wait for Human PM clarification or missing artifacts |",
        ]
    )


def build_recommended_next_action(artifacts: GovernanceArtifacts) -> str:
    recommendation, confidence, reason = _determine_recommended_action(artifacts)
    return "\n".join(
        [
            f"- Recommended action candidate: {recommendation}",
            f"- Confidence: {confidence}",
            f"- Reason: {reason}",
            "- This is not a final decision. Human PM may adopt, revise, defer, or reject this candidate.",
        ]
    )


def build_escalation_points(artifacts: GovernanceArtifacts) -> str:
    statuses = _collect_statuses(artifacts)
    review_exists = _review_result_exists(artifacts)
    next_prompt_exists = _next_prompt_available(artifacts)
    points = [
        (
            "test failed",
            _present_bool(statuses["qa_status"] == "failed"),
            "qa_result.json",
            "Return to patch planning if QA failure is confirmed.",
        ),
        (
            "test not_run",
            _present_bool(statuses["qa_status"] == "not_run", unknown_when=statuses["qa_status"] == "unknown"),
            "qa_result.json",
            "Confirm whether test execution happened before proceeding.",
        ),
        (
            "policy warning / fail",
            _present_bool(
                statuses["policy_status"] in {"blocked", "needs_human_review"},
                unknown_when=statuses["policy_status"] == "unknown",
            ),
            "policy_decision.json",
            "Human PM should inspect policy interpretation before deciding.",
        ),
        (
            "approval_status approved",
            _present_bool(statuses["approval_status"] == "approved", unknown_when=statuses["approval_status"] == "unknown"),
            "approval.json",
            "Treat automatic or unexpected approved state as a Human PM escalation item.",
        ),
        (
            "forbidden content疑い",
            "no",
            "Validated loaded artifacts",
            "Generation stops before writing if forbidden content is detected.",
        ),
        (
            ".env / secret / token混入疑い",
            "no",
            "Validated loaded artifacts",
            "Generation stops before writing if sensitive material is detected.",
        ),
        (
            "artifact不足",
            "no" if _required_artifacts_loaded(artifacts) else "yes",
            "Required governance artifacts",
            "Missing required artifacts block generation and must be fixed first.",
        ),
        (
            "next prompt未作成",
            "no" if next_prompt_exists else "yes",
            "review/next_cline_prompt_draft.md",
            "Do not treat briefing readiness as prompt readiness.",
        ),
        (
            "review_result未確定",
            "no" if review_exists else "yes",
            "review/review_result.json or review/review_result.md",
            "Human PM still needs to finalize the review result separately.",
        ),
    ]
    lines = [
        "| Escalation Point | Present | Evidence | Required Human PM Action |",
        "| ---------------- | ------: | -------- | ------------------------ |",
    ]
    lines.extend(
        f"| {name} | {present} | {evidence} | {action} |"
        for name, present, evidence, action in points
    )
    return "\n".join(lines)


def build_human_pm_checklist() -> str:
    return "\n".join(
        [
            "- [ ] Executive Summaryを読んだ",
            "- [ ] Current Stateを確認した",
            "- [ ] Source Artifactsの不足を確認した",
            "- [ ] QA状態を確認した",
            "- [ ] Policy状態を確認した",
            "- [ ] Approval状態が自動approvedでないことを確認した",
            "- [ ] Risk Summaryを確認した",
            "- [ ] Decision Optionsを確認した",
            "- [ ] Recommended Next Actionを採用するか判断した",
            "- [ ] 必要なエスカレーションがないか確認した",
            "- [ ] Formal Approvalとreview判断を混同していない",
            "- [ ] 次Taskへ進むか、patchに戻すか、stopするかを判断した",
        ]
    )


def render_pm_review_briefing(
    artifacts: GovernanceArtifacts, warnings: list[ValidationIssue] | None = None
) -> str:
    warning_list = warnings or []
    runtime = artifacts.runtime or {}
    current_state = extract_current_state(artifacts)
    recommendation, _, _ = _determine_recommended_action(artifacts)
    ai_note_summary = _build_ai_note_summary(artifacts)
    missing_unknown_lines = _build_missing_unknown_lines(artifacts, ai_note_summary)
    sections = [
        "# PM Review Briefing",
        "",
        "## Header",
        "",
        f"- Run ID: `{runtime.get('run_id', 'unknown')}`",
        f"- Task ID: `{runtime.get('task_id', 'unknown')}`",
        f"- Generated by: PM review briefing generator",
        "- Briefing status: ready_for_human_review",
        "- Integrated notes: qa_review_note.md, policy_review_note.md, artifact_summary.md",
        "- Formal approval: not_generated",
        "- Human PM final authority: required",
        "",
        "## 1. Executive Summary",
        "",
        f"- Current status: governance outputs are ready for Human PM review with QA=`{current_state['QA status']}`, policy=`{current_state['Policy status']}`, and approval=`{current_state['Approval status']}`.",
        f"- Main finding: required governance artifacts were loaded and the current recommendation candidate is `{recommendation}`.",
        f"- Main risk: unknown and high-risk states remain on the safe side; next prompt status is `{current_state['Next prompt status']}` and review status is `{current_state['Review status']}`.",
        "- Human PM attention: this draft is not Formal Approval, not a finalized review_result, and not a next prompt.",
        "- PM briefing generated is not approval.",
        "- PM briefing integrated view is not approval.",
        "- Human PM final authority remains required.",
    ]
    if warning_list:
        sections.append(f"- Open warnings: {len(warning_list)}")
    sections.extend(
        [
            "",
            "## 2. Current State",
            "",
            *[f"- {name}: {value}" for name, value in current_state.items()],
            "",
            "## 3. Source Artifacts",
            "",
            build_source_artifacts_table(artifacts),
            "",
            "## AI Note Integration Summary",
            "",
            _render_ai_note_integration_summary(ai_note_summary),
            "",
            "## QA Review Note Summary",
            "",
            _render_qa_review_note_summary(artifacts, ai_note_summary),
            "",
            "## Policy Review Note Summary",
            "",
            _render_policy_review_note_summary(artifacts, ai_note_summary),
            "",
            "## Artifact Summary Highlights",
            "",
            _render_artifact_summary_highlights(artifacts, ai_note_summary),
            "",
            "## Missing / Unknown Evidence",
            "",
            *missing_unknown_lines,
            "",
            "## Cross-note Conflict Summary",
            "",
            _render_cross_note_conflict_summary(artifacts, ai_note_summary),
            "",
            "## Human PM Attention Aggregated",
            "",
            _render_human_pm_attention_aggregated(),
            "",
            "## Next Prompt Readiness",
            "",
            _render_next_prompt_readiness(artifacts, ai_note_summary),
            "",
            "## Source Artifact Traceability",
            "",
            _render_source_artifact_traceability(artifacts, ai_note_summary),
            "",
            "## 4. Key Findings",
            "",
            build_key_findings(artifacts),
            "",
            "## 5. Risk Summary",
            "",
            build_risk_summary(artifacts),
            "",
            "## 6. QA / Policy / Approval Highlights",
            "",
            build_qpa_highlights(artifacts),
            "",
            "## 7. Decision Options",
            "",
            build_decision_options(),
            "",
            "## 8. Recommended Next Action",
            "",
            build_recommended_next_action(artifacts),
            "",
            "## 9. Escalation Points",
            "",
            build_escalation_points(artifacts),
            "",
            "## 10. Human PM Checklist",
            "",
            build_human_pm_checklist(),
            "",
            "## 11. PM Notes",
            "",
            "- PM decision:",
            "- PM reason:",
            "- Next task instruction:",
            "- Follow-up note:",
            "",
            "## Final Boundary Reminder",
            "",
            "- PM briefing generated is not approval.",
            "- PM briefing integrated view is not approval.",
            "- Summary generated is not approval.",
            "- Artifact summary is not Formal Approval.",
            "- External Executor completed is not approval.",
            "- QA pass is not approval.",
            "- Policy pass is not approval.",
            "- Review ok is not approval.",
            "- QA decision candidate is not Formal Approval.",
            "- Policy decision candidate is not Formal Approval.",
            "- Next prompt readiness is not approval.",
            "- Human PM final authority remains required.",
            "- Human PM may adopt, revise, defer, or reject any AI-generated summary, briefing, note, candidate, or next-step suggestion.",
        ]
    )
    return "\n".join(sections)


def write_pm_review_briefing(output_path: Path, content: str) -> ValidationResult:
    path = Path(output_path)
    errors: list[ValidationIssue] = []
    warnings: list[ValidationIssue] = []

    if path.exists():
        errors.append(
            _error(
                "output_already_exists",
                f"Output file already exists and will not be overwritten: {path}",
                str(path),
            )
        )
        return ValidationResult(errors=errors, warnings=warnings)

    path.parent.mkdir(parents=True, exist_ok=True)
    normalized_content = content.rstrip("\n") + "\n"
    try:
        with path.open("w", encoding="utf-8", newline="\n") as file:
            file.write(normalized_content)
    except OSError as exc:
        errors.append(_error("output_write_failed", f"Failed to write output file: {exc}", str(path)))
    return ValidationResult(errors=errors, warnings=warnings)


def generate_pm_review_briefing(input_dir: Path, output_path: Path) -> BriefingGenerationResult:
    artifacts, load_validation = load_governance_artifacts(input_dir)
    errors = list(load_validation.errors)
    warnings = list(load_validation.warnings)

    if artifacts is None:
        return BriefingGenerationResult(
            output_path=Path(output_path),
            content=None,
            errors=errors,
            warnings=warnings,
        )

    validation = validate_pm_briefing_inputs(artifacts)
    errors.extend(validation.errors)
    warnings.extend(validation.warnings)
    if errors:
        return BriefingGenerationResult(
            output_path=Path(output_path),
            content=None,
            errors=errors,
            warnings=warnings,
        )

    content = render_pm_review_briefing(artifacts, warnings=warnings)
    write_validation = write_pm_review_briefing(output_path, content)
    errors.extend(write_validation.errors)
    warnings.extend(write_validation.warnings)

    if errors:
        return BriefingGenerationResult(
            output_path=Path(output_path),
            content=None,
            errors=errors,
            warnings=warnings,
        )

    return BriefingGenerationResult(
        output_path=Path(output_path),
        content=content,
        errors=errors,
        warnings=warnings,
    )


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m governance.pm_review_briefing_generator",
        description="Generate a Human PM review briefing draft from a governance output directory.",
    )
    parser.add_argument("--input", required=True, help="Path to the governance outputs directory")
    parser.add_argument("--output", required=True, help="Path to the generated pm_review_briefing.md file")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    input_dir = Path(args.input)
    output_path = Path(args.output)
    result = generate_pm_review_briefing(input_dir=input_dir, output_path=output_path)

    if result.errors:
        print("PM review briefing generation failed.", file=sys.stderr)
        print(f"Errors: {len(result.errors)}", file=sys.stderr)
        for issue in result.errors:
            print(f"- {issue.code}: {issue.message}", file=sys.stderr)
        return 1

    print("PM review briefing generated.")
    print(f"Output: {output_path}")
    print(f"Warnings: {len(result.warnings)}")
    for issue in result.warnings:
        print(f"- {issue.code}: {issue.message}")
    return 0


def _read_json_artifact(path: Path) -> tuple[dict[str, Any] | None, ValidationIssue | None]:
    try:
        with path.open("r", encoding="utf-8") as file:
            payload = json.load(file)
    except json.JSONDecodeError as exc:
        return None, _error("json_parse_failed", f"Failed to parse JSON artifact: {exc}", _display_path(path))
    except OSError as exc:
        return None, _error("artifact_read_failed", f"Failed to read artifact: {exc}", _display_path(path))

    if not isinstance(payload, dict):
        return None, _error(
            "json_top_level_not_object",
            "JSON artifact top-level value must be an object.",
            _display_path(path),
        )
    return payload, None


def _read_text_artifact(path: Path, severity: str = "error") -> tuple[str | None, ValidationIssue | None]:
    try:
        return path.read_text(encoding="utf-8"), None
    except OSError as exc:
        if severity == "warning":
            return None, _warning("artifact_read_warning", f"Could not read optional artifact: {exc}", _display_path(path))
        return None, _error("artifact_read_failed", f"Failed to read artifact: {exc}", _display_path(path))


def _collect_statuses(artifacts: GovernanceArtifacts) -> dict[str, str]:
    qa_status = _normalize_qa_status(_find_candidate_value(artifacts.qa_result or {}, ["qa_status", "status", "result", "summary"]))
    policy_status = _normalize_policy_status(
        _find_candidate_value(artifacts.policy_decision or {}, ["policy_decision", "decision", "status", "summary"])
    )
    approval_status = _normalize_approval_status(
        _find_candidate_value(artifacts.approval or {}, ["approval_status", "status", "decision", "summary"])
    )
    return {
        "qa_status": qa_status,
        "policy_status": policy_status,
        "approval_status": approval_status,
        "review_status": "review_finalized" if _review_result_exists(artifacts) else "review_pending",
        "next_prompt_status": "draft_ready" if _next_prompt_available(artifacts) else "not_started",
    }


def _required_artifacts_loaded(artifacts: GovernanceArtifacts) -> bool:
    return all(
        value is not None
        for value in (
            artifacts.runtime,
            artifacts.evidence,
            artifacts.ai_artifact,
            artifacts.qa_result,
            artifacts.policy_decision,
            artifacts.approval,
            artifacts.audit_event_text,
            artifacts.human_summary_text,
        )
    )


def _review_result_exists(artifacts: GovernanceArtifacts) -> bool:
    return any(
        (artifacts.input_dir / relative_path).exists()
        for relative_path in (Path("review") / "review_result.json", Path("review") / "review_result.md")
    )


def _next_prompt_exists(artifacts: GovernanceArtifacts) -> bool:
    return (artifacts.input_dir / "review" / "next_cline_prompt_draft.md").exists()


def _next_prompt_available(artifacts: GovernanceArtifacts) -> bool:
    return any(
        (artifacts.input_dir / relative_path).exists()
        for relative_path in (
            Path("next_cline_prompt.md"),
            Path("next_cline_prompt_draft.md"),
            Path("review") / "next_cline_prompt_draft.md",
        )
    )


def _calculate_risk_summary(artifacts: GovernanceArtifacts) -> dict[str, dict[str, str]]:
    statuses = _collect_statuses(artifacts)
    qa_status = statuses["qa_status"]
    policy_status = statuses["policy_status"]
    approval_status = statuses["approval_status"]
    optional_unreadable = [
        _display_path(relative_path)
        for relative_path in OPTIONAL_ARTIFACT_PATHS
        if (artifacts.input_dir / relative_path).exists()
        and _display_path(relative_path) not in artifacts.optional_artifacts
    ]

    qa_level = "low" if qa_status == "passed" else "high" if qa_status == "failed" else "unknown"
    if qa_status == "not_run":
        qa_level = "unknown"

    if policy_status == "blocked":
        policy_level = "high"
    elif policy_status == "needs_human_review":
        policy_level = "medium"
    elif policy_status == "ok":
        policy_level = "low"
    else:
        policy_level = "unknown"

    if approval_status == "approved":
        approval_level = "high"
    elif approval_status == "not_requested":
        approval_level = "low"
    elif approval_status == "denied":
        approval_level = "medium"
    else:
        approval_level = "unknown"

    if not _required_artifacts_loaded(artifacts):
        artifact_level = "high"
    elif optional_unreadable:
        artifact_level = "unknown"
    else:
        artifact_level = "low"

    prompt_level = "low" if _next_prompt_available(artifacts) else "unknown"

    has_unknown = any(level == "unknown" for level in (qa_level, policy_level, approval_level, artifact_level, prompt_level))
    unknown_level = "unknown" if has_unknown else "low"

    return {
        "qa_risk": {
            "level": qa_level,
            "evidence": "qa_result.json",
            "handling": "QA pass is not approval; QA fail or unknown should be reviewed conservatively.",
        },
        "policy_risk": {
            "level": policy_level,
            "evidence": "policy_decision.json",
            "handling": "Human PM should confirm policy interpretation before progression.",
        },
        "approval_risk": {
            "level": approval_level,
            "evidence": "approval.json",
            "handling": "Keep approval separate from briefing generation and Human PM review notes.",
        },
        "artifact_quality_risk": {
            "level": artifact_level,
            "evidence": "Required governance artifacts and optional review artifacts",
            "handling": "Missing required artifacts block generation; unreadable optional artifacts should be checked manually.",
        },
        "prompt_risk": {
            "level": prompt_level,
            "evidence": "review/next_cline_prompt_draft.md",
            "handling": "Do not infer prompt readiness when next prompt draft is absent.",
        },
        "unknown_risk": {
            "level": unknown_level,
            "evidence": "Cross-artifact status extraction",
            "handling": "Unknown must not be treated as low; return to Human PM when uncertainty remains.",
        },
    }


def _determine_recommended_action(artifacts: GovernanceArtifacts) -> tuple[str, str, str]:
    statuses = _collect_statuses(artifacts)
    qa_status = statuses["qa_status"]
    policy_status = statuses["policy_status"]
    approval_status = statuses["approval_status"]
    unknown_count = sum(1 for value in (qa_status, policy_status, approval_status) if value == "unknown")

    if policy_status == "blocked":
        return (
            "stop_and_investigate",
            "high",
            "Policy status indicates blocked, so progression should stop until Human PM investigates.",
        )
    if approval_status == "approved":
        return (
            "stop_and_investigate",
            "medium",
            "approval_status approved is treated as a Human PM escalation signal rather than an automatic go decision.",
        )
    if qa_status == "failed":
        return (
            "create_patch_task",
            "high",
            "QA status failed, so the safest next step is a targeted patch task candidate.",
        )
    if unknown_count >= 2 or qa_status in {"unknown", "not_run"} or policy_status == "unknown":
        return (
            "defer_until_human_review",
            "low",
            "Too much uncertainty remains to proceed safely without Human PM confirmation.",
        )
    if qa_status == "passed" and approval_status == "not_requested" and policy_status != "blocked":
        return (
            "proceed_to_next_task",
            "medium",
            "QA passed, approval remains not_requested, and no policy blocked state was detected; Human PM can consider progression.",
        )
    return (
        "defer_until_human_review",
        "unknown",
        "The current artifact state does not clearly justify proceed, patch, or stop without Human PM judgment.",
    )


def _find_candidate_value(payload: Any, candidate_keys: list[str]) -> str | None:
    candidate_set = {key.lower() for key in candidate_keys}
    queue: list[Any] = [payload]
    while queue:
        current = queue.pop(0)
        if isinstance(current, dict):
            for key, value in current.items():
                if key.lower() in candidate_set and value is not None:
                    if isinstance(value, (str, int, float, bool)):
                        return str(value)
                queue.append(value)
        elif isinstance(current, list):
            queue.extend(current)
    return None


def _normalize_qa_status(value: str | None) -> str:
    normalized = _normalize_text(value)
    if normalized is None:
        return "unknown"
    if "fail" in normalized:
        return "failed"
    if "pass" in normalized:
        return "passed"
    if "not_run" in normalized or "not run" in normalized or "not-run" in normalized:
        return "not_run"
    return "unknown"


def _normalize_policy_status(value: str | None) -> str:
    normalized = _normalize_text(value)
    if normalized is None:
        return "unknown"
    if "blocked" in normalized or "fail" in normalized or "forbid" in normalized or normalized == "stop":
        return "blocked"
    if "needs_human_review" in normalized or "requires_human_review" in normalized or "human review" in normalized or "warn" in normalized:
        return "needs_human_review"
    if normalized == "ok" or "pass" in normalized:
        return "ok"
    return "unknown"


def _normalize_approval_status(value: str | None) -> str:
    normalized = _normalize_text(value)
    if normalized is None:
        return "unknown"
    if "not_requested" in normalized or "not requested" in normalized:
        return "not_requested"
    if "denied" in normalized or "reject" in normalized:
        return "denied"
    if "approved" in normalized:
        return "approved"
    return "unknown"


def _normalize_text(value: str | None) -> str | None:
    if value is None:
        return None
    text = str(value).strip().lower()
    return text or None


def _impact_for_qa_status(status: str) -> str:
    if status == "failed":
        return "A patch-oriented loop is likely needed before any next task consideration."
    if status == "passed":
        return "No immediate QA blocker is visible, but QA pass is still not approval."
    return "QA confidence remains incomplete and should not be softened to low risk."


def _impact_for_policy_status(status: str) -> str:
    if status == "blocked":
        return "Progress should stop until the policy concern is investigated."
    if status == "needs_human_review":
        return "Human PM review is required before safely moving forward."
    if status == "ok":
        return "No immediate policy fail is visible, but policy pass is still not approval."
    return "Policy state remains uncertain and should be escalated conservatively."


def _impact_for_approval_status(status: str) -> str:
    if status == "approved":
        return "Unexpected approval state should be escalated because this generator must not finalize approval."
    if status == "not_requested":
        return "Approval separation remains intact and Human PM authority is preserved."
    if status == "denied":
        return "Human PM may need to resolve or document the approval denial before any further step."
    return "Approval state is unclear and should be checked directly by Human PM."


def _serialize_json_like(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def _detect_forbidden_content(text: str, path: str) -> list[ValidationIssue]:
    patterns = [
        (
            "forbidden_raw_prompt_detected",
            re.compile(r"(?i)\braw_prompt\b"),
            "Forbidden raw_prompt-like content was detected.",
        ),
        (
            "forbidden_raw_response_detected",
            re.compile(r"(?i)\braw_response\b"),
            "Forbidden raw_response-like content was detected.",
        ),
        (
            "forbidden_system_prompt_detected",
            re.compile(r"(?i)\bsystem_prompt\b"),
            "Forbidden system_prompt-like content was detected.",
        ),
        (
            "forbidden_secret_assignment_detected",
            re.compile(r"(?i)\b(?:api_key|access_token|refresh_token|password|secret|OPENAI_API_KEY|AZURE_OPENAI_API_KEY)\b"),
            "Sensitive key or secret-like content was detected.",
        ),
        (
            "forbidden_env_file_detected",
            re.compile(r"(?im)(diff --git a/\.env\b|--- a/\.env\b|\+\+\+ b/\.env\b|[/\\]\.env\b|\b\.env\b)"),
            "A suspicious .env file reference was detected.",
        ),
    ]

    issues: list[ValidationIssue] = []
    for code, pattern, message in patterns:
        if pattern.search(text):
            issues.append(_error(code, message, path))
    return issues


def _display_path(path: Path) -> str:
    return path.as_posix()


def _present_bool(value: bool, unknown_when: bool = False) -> str:
    if unknown_when:
        return "unknown"
    return "yes" if value else "no"


def _error(code: str, message: str, path: str | None = None) -> ValidationIssue:
    return ValidationIssue(code=code, message=message, severity="error", path=path)


def _warning(code: str, message: str, path: str | None = None) -> ValidationIssue:
    return ValidationIssue(code=code, message=message, severity="warning", path=path)


def _optional_text(artifacts: GovernanceArtifacts, relative_path: str) -> str | None:
    return artifacts.optional_artifacts.get(relative_path)


def _optional_exists(artifacts: GovernanceArtifacts, relative_path: str) -> bool:
    return (artifacts.input_dir / Path(relative_path)).exists()


def _extract_note_status(text: str | None, artifact: str) -> str:
    normalized = _normalize_text(text)
    if normalized is None:
        return "unknown"
    if artifact == "qa_review_note.md":
        if "failed" in normalized or re.search(r"\bfail(?:ed)?\b", normalized):
            return "failed"
        if "not_run" in normalized or "not run" in normalized or "not-run" in normalized:
            return "not_run"
        if "passed" in normalized or re.search(r"\bpass(?:ed)?\b", normalized):
            return "passed"
        return "unknown"
    if artifact == "policy_review_note.md":
        if "blocked" in normalized:
            return "blocked"
        if "needs_human_review" in normalized or "human review" in normalized:
            return "needs_human_review"
        if re.search(r"\bok\b", normalized) or re.search(r"\bpass(?:ed)?\b", normalized):
            return "ok"
        return "unknown"
    if artifact == "artifact_summary.md":
        if "ready_for_human_review" in normalized:
            return "ready_for_human_review"
        if "warning" in normalized:
            return "warning"
        if "error" in normalized:
            return "error"
        return "unknown"
    return "unknown"


def _extract_decision_candidate(text: str | None, artifact: str) -> str:
    normalized = _normalize_text(text)
    if normalized is None:
        return "qa_unknown_candidate" if artifact == "qa_review_note.md" else "policy_unknown_candidate"
    if artifact == "qa_review_note.md":
        if "qa_blocked_candidate" in normalized:
            return "qa_blocked_candidate"
        if "qa_needs_human_review_candidate" in normalized:
            return "qa_needs_human_review_candidate"
        if "qa_ok_candidate" in normalized:
            return "qa_ok_candidate"
        return "qa_unknown_candidate"
    if artifact == "policy_review_note.md":
        if "policy_blocked_candidate" in normalized:
            return "policy_blocked_candidate"
        if "policy_needs_human_review_candidate" in normalized:
            return "policy_needs_human_review_candidate"
        if "policy_ok_candidate" in normalized:
            return "policy_ok_candidate"
        return "policy_unknown_candidate"
    return "not_applicable"


def _risk_for_note(artifact: str, status: str, present: bool) -> str:
    if not present:
        return "unknown"
    if artifact == "qa_review_note.md":
        if status == "failed":
            return "high"
        if status == "passed":
            return "low"
        if status == "not_run":
            return "medium"
        return "unknown"
    if artifact == "policy_review_note.md":
        if status == "blocked":
            return "high"
        if status == "needs_human_review":
            return "medium"
        if status == "ok":
            return "low"
        return "unknown"
    if artifact == "artifact_summary.md":
        if status == "error":
            return "high"
        if status == "warning":
            return "medium"
        if status == "ready_for_human_review":
            return "low"
        return "unknown"
    return "unknown"


def _summarize_note(artifacts: GovernanceArtifacts, artifact: str) -> dict[str, str]:
    present = _optional_exists(artifacts, artifact)
    text = _optional_text(artifacts, artifact)
    status = _extract_note_status(text, artifact)
    candidate = _extract_decision_candidate(text, artifact) if artifact != "artifact_summary.md" else "not_applicable"
    risk = _risk_for_note(artifact, status, present)
    if not present:
        finding = f"{artifact} is missing from the available evidence."
        attention = "Human PM should treat the related conclusion as missing or unknown evidence."
    elif text is None:
        finding = f"{artifact} is present but could not be read."
        attention = "Human PM should inspect the unreadable artifact directly before relying on it."
    else:
        finding = f"Detected status `{status}` from {artifact}."
        attention = f"Review {artifact} before relying on its specialist conclusion."
    return {
        "artifact": artifact,
        "present": "yes" if present else "no",
        "status": status,
        "candidate": candidate,
        "risk": risk,
        "finding": finding,
        "attention": attention,
    }


def _build_next_prompt_summary(artifacts: GovernanceArtifacts, ai_note_summary: dict[str, dict[str, str]]) -> dict[str, str]:
    next_prompt_present = _optional_exists(artifacts, "next_cline_prompt.md")
    next_prompt_draft_present = _optional_exists(artifacts, "next_cline_prompt_draft.md") or _optional_exists(
        artifacts, "review/next_cline_prompt_draft.md"
    )
    policy_status = ai_note_summary["policy_review_note.md"]["status"]
    qa_status = ai_note_summary["qa_review_note.md"]["status"]

    if policy_status == "blocked":
        readiness_status = "blocked"
    elif policy_status == "needs_human_review":
        readiness_status = "needs_revision"
    elif next_prompt_present or next_prompt_draft_present:
        readiness_status = "ready_for_human_review"
    else:
        readiness_status = "not_generated"

    if policy_status == "blocked":
        policy_impact = "Policy status is blocked, so automatic next prompt use must not proceed."
    elif policy_status == "needs_human_review":
        policy_impact = "Policy status needs_human_review, so Human PM should revise, defer, or reject automatic next prompt use."
    elif policy_status == "ok":
        policy_impact = "Policy status is ok, but policy pass is not approval."
    else:
        policy_impact = "Policy status remains unknown, so next prompt readiness must stay conservative."

    if qa_status == "failed":
        qa_impact = "QA status is failed, so the next prompt likely needs revision or follow-up repair planning."
    elif qa_status == "passed":
        qa_impact = "QA status is passed, but QA pass is not approval."
    elif qa_status == "not_run":
        qa_impact = "QA status is not_run, so next prompt use should remain cautious."
    else:
        qa_impact = "QA status remains unknown, so unknown evidence is not treated as low risk."

    if next_prompt_present or next_prompt_draft_present:
        missing_impact = "A next prompt artifact is available for Human PM review, but availability is not approval."
    else:
        missing_impact = "No next prompt artifact is available; Human PM may still decide to draft, defer, or reject the next prompt."

    return {
        "next_prompt_present": "yes" if next_prompt_present else "no",
        "next_prompt_draft_present": "yes" if next_prompt_draft_present else "no",
        "status": readiness_status,
        "policy_impact": policy_impact,
        "qa_impact": qa_impact,
        "missing_impact": missing_impact,
    }


def _build_ai_note_summary(artifacts: GovernanceArtifacts) -> dict[str, Any]:
    qa_note = _summarize_note(artifacts, "qa_review_note.md")
    policy_note = _summarize_note(artifacts, "policy_review_note.md")
    artifact_summary = _summarize_note(artifacts, "artifact_summary.md")
    next_prompt = _build_next_prompt_summary(
        artifacts,
        {
            "qa_review_note.md": qa_note,
            "policy_review_note.md": policy_note,
            "artifact_summary.md": artifact_summary,
        },
    )
    pm_briefing_risk = "medium" if "unknown" in {qa_note["risk"], policy_note["risk"], artifact_summary["risk"]} else "low"
    return {
        "qa_review_note.md": qa_note,
        "policy_review_note.md": policy_note,
        "artifact_summary.md": artifact_summary,
        "pm_review_briefing.md": {
            "artifact": "pm_review_briefing.md",
            "present": "yes",
            "status": "ready_for_human_review",
            "candidate": "not_applicable",
            "risk": pm_briefing_risk,
            "finding": "Integrated Human PM view across governance artifacts and AI notes.",
            "attention": "PM briefing integrated view is not approval.",
        },
        "next_prompt": next_prompt,
    }


def _render_ai_note_integration_summary(ai_note_summary: dict[str, Any]) -> str:
    rows = [
        "| AI note / artifact | Present | Status | Candidate | Risk | Approval | Human PM attention |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for key in ("qa_review_note.md", "policy_review_note.md", "artifact_summary.md", "pm_review_briefing.md"):
        row = ai_note_summary[key]
        rows.append(
            f"| {row['artifact']} | {row['present']} | {row['status']} | {row['candidate']} | {row['risk']} | no | {row['attention']} |"
        )
    return "\n".join(rows)


def _render_qa_review_note_summary(artifacts: GovernanceArtifacts, ai_note_summary: dict[str, Any]) -> str:
    qa = ai_note_summary["qa_review_note.md"]
    test_result_present = "yes" if (artifacts.input_dir / "test_result.txt").exists() else "no"
    return "\n".join(
        [
            f"- QA note presence: {'available' if qa['present'] == 'yes' else 'missing'}",
            f"- QA status: {qa['status']}",
            f"- QA decision candidate: {qa['candidate']}",
            f"- QA risk: {qa['risk']}",
            f"- Source artifacts: qa_review_note.md ({qa['present']}), qa_result.json (yes), test_result.txt ({test_result_present})",
            f"- Main finding: {qa['finding']}",
            "- QA pass is not approval.",
            "- QA decision candidate is not Formal Approval.",
            "- PM briefing does not replace QA review note.",
        ]
    )


def _render_policy_review_note_summary(artifacts: GovernanceArtifacts, ai_note_summary: dict[str, Any]) -> str:
    policy = ai_note_summary["policy_review_note.md"]
    return "\n".join(
        [
            f"- Policy note presence: {'available' if policy['present'] == 'yes' else 'missing'}",
            f"- Policy status: {policy['status']}",
            f"- Policy decision candidate: {policy['candidate']}",
            f"- Policy risk: {policy['risk']}",
            f"- Source artifacts: policy_review_note.md ({policy['present']}), policy_decision.json (yes)",
            f"- Main finding: {policy['finding']}",
            "- Policy pass is not approval.",
            "- Policy decision candidate is not Formal Approval.",
            "- PM briefing does not replace Policy review note.",
        ]
    )


def _render_artifact_summary_highlights(artifacts: GovernanceArtifacts, ai_note_summary: dict[str, Any]) -> str:
    summary = ai_note_summary["artifact_summary.md"]
    return "\n".join(
        [
            f"- Artifact summary presence: {'available' if summary['present'] == 'yes' else 'missing'}",
            f"- Artifact summary status: {summary['status']}",
            f"- Artifact summary risk: {summary['risk']}",
            "- Source artifacts: artifact_summary.md, human_summary.md, qa_result.json, policy_decision.json",
            f"- Main finding: {summary['finding']}",
            "- Artifact summary is not Formal Approval.",
            "- Summary generated is not approval.",
            "- PM briefing does not replace artifact_summary.md.",
        ]
    )


def _build_missing_unknown_lines(artifacts: GovernanceArtifacts, ai_note_summary: dict[str, Any]) -> list[str]:
    next_prompt = ai_note_summary["next_prompt"]
    missing_checks = [
        ("missing qa_review_note.md", ai_note_summary["qa_review_note.md"]["present"] == "no"),
        ("missing policy_review_note.md", ai_note_summary["policy_review_note.md"]["present"] == "no"),
        ("missing artifact_summary.md", ai_note_summary["artifact_summary.md"]["present"] == "no"),
        ("missing next_cline_prompt.md", not _optional_exists(artifacts, "next_cline_prompt.md")),
        ("missing next_cline_prompt_draft.md", not _optional_exists(artifacts, "next_cline_prompt_draft.md")),
        ("unknown QA status", ai_note_summary["qa_review_note.md"]["status"] == "unknown"),
        ("unknown Policy status", ai_note_summary["policy_review_note.md"]["status"] == "unknown"),
        ("unknown Artifact Summary status", ai_note_summary["artifact_summary.md"]["status"] == "unknown"),
        (
            "unknown next prompt readiness",
            next_prompt["status"] == "unknown" or (next_prompt["status"] == "not_generated" and next_prompt["next_prompt_present"] == "no" and next_prompt["next_prompt_draft_present"] == "no"),
        ),
    ]

    flagged = [f"- {name}: {'yes' if present else 'no'}" for name, present in missing_checks]
    if not any(present for _, present in missing_checks[:3]):
        flagged.append("- No missing key AI notes detected in available evidence.")
    flagged.append("- unknown evidence is not treated as low risk.")
    return flagged


def _render_cross_note_conflict_summary(artifacts: GovernanceArtifacts, ai_note_summary: dict[str, Any]) -> str:
    qa = ai_note_summary["qa_review_note.md"]
    policy = ai_note_summary["policy_review_note.md"]
    summary = ai_note_summary["artifact_summary.md"]
    next_prompt = ai_note_summary["next_prompt"]
    lines: list[str] = []

    if qa["status"] == "passed" and policy["status"] == "needs_human_review":
        lines.append(
            "- QA passed and Policy needs_human_review are role-specific findings and not automatic approval."
        )
    if policy["status"] == "blocked" and (
        next_prompt["next_prompt_present"] == "yes" or next_prompt["next_prompt_draft_present"] == "yes"
    ):
        lines.append(
            "- Policy blocked and next prompt exists should be treated as a high or medium risk attention."
        )
    if summary["status"] == "ready_for_human_review" and (
        qa["present"] == "no" or policy["present"] == "no" or summary["present"] == "no"
    ):
        lines.append("- Missing AI note while summary claims ready should require Human PM review.")
    if qa["present"] == "no" or policy["present"] == "no" or summary["present"] == "no":
        lines.append("- Missing AI note artifacts remain visible and should not be normalized away.")
    if not lines:
        lines.append("- No direct cross-note conflict detected in available evidence.")
    lines.append("- AI does not automatically resolve cross-note conflicts.")
    return "\n".join(lines)


def _render_human_pm_attention_aggregated() -> str:
    return "\n".join(
        [
            "- Confirm that PM briefing is not Formal Approval.",
            "- Confirm that PM briefing generated is not approval.",
            "- Confirm that PM briefing integrated view is not approval.",
            "- Confirm that Summary generated is not approval.",
            "- Confirm that Artifact summary is not Formal Approval.",
            "- Confirm that External Executor completed is not approval.",
            "- Confirm that QA pass is not approval.",
            "- Confirm that Policy pass is not approval.",
            "- Confirm that QA / Policy decision candidates are not Formal Approval.",
            "- Review QA review note before relying on quality conclusions.",
            "- Review Policy review note before relying on policy conclusions.",
            "- Review artifact_summary.md before relying on artifact completeness.",
            "- Review missing / unknown evidence.",
            "- Decide whether to proceed to the next task.",
            "- Decide whether a next prompt should be drafted, revised, deferred, or rejected.",
        ]
    )


def _render_next_prompt_readiness(artifacts: GovernanceArtifacts, ai_note_summary: dict[str, Any]) -> str:
    next_prompt = ai_note_summary["next_prompt"]
    return "\n".join(
        [
            f"- next prompt present: {next_prompt['next_prompt_present']}",
            f"- next prompt draft present: {next_prompt['next_prompt_draft_present']}",
            f"- next prompt readiness status: {next_prompt['status']}",
            f"- policy status impact: {next_prompt['policy_impact']}",
            f"- QA status impact: {next_prompt['qa_impact']}",
            f"- missing evidence impact: {next_prompt['missing_impact']}",
            "- Human PM decision required: yes",
            "- next prompt exists does not mean it should be used.",
            "- next prompt missing is not necessarily a problem.",
            "- Next prompt readiness is not approval.",
            "- PM briefing generator does not generate next prompt.",
        ]
    )


def _render_source_artifact_traceability(artifacts: GovernanceArtifacts, ai_note_summary: dict[str, Any]) -> str:
    def present(path: str) -> str:
        return "yes" if (artifacts.input_dir / Path(path)).exists() else "no"

    rows = [
        "| Claim / section | Source artifact | Present | Notes |",
        "| --- | --- | --- | --- |",
        f"| QA conclusion | qa_review_note.md | {present('qa_review_note.md')} | Specialist QA note |",
        f"| QA conclusion | qa_result.json | {present('qa_result.json')} | Governance QA status source |",
        f"| QA conclusion | test_result.txt | {present('test_result.txt')} | Raw QA evidence |",
        f"| Policy conclusion | policy_review_note.md | {present('policy_review_note.md')} | Specialist Policy note |",
        f"| Policy conclusion | policy_decision.json | {present('policy_decision.json')} | Governance Policy status source |",
        f"| Artifact completeness | artifact_summary.md | {present('artifact_summary.md')} | Summary AI artifact |",
        f"| Scope conclusion | git_diff.patch | {present('git_diff.patch')} | Scope evidence |",
        f"| Approval boundary | approval.json | {present('approval.json')} | Human PM controlled approval artifact |",
        f"| Approval boundary | policy_decision.json | {present('policy_decision.json')} | Policy evidence for approval boundary review |",
        f"| Approval boundary | policy_review_note.md | {present('policy_review_note.md')} | Policy note for Human PM review |",
        "| Missing / unknown | artifact inventory | yes | Missing / unknown evidence remains visible |",
        f"| Next prompt readiness | next_cline_prompt.md | {present('next_cline_prompt.md')} | Optional next prompt candidate |",
        f"| Next prompt readiness | next_cline_prompt_draft.md | {present('next_cline_prompt_draft.md')} | Optional draft prompt candidate |",
    ]
    return "\n".join(rows)


if __name__ == "__main__":
    raise SystemExit(main())
