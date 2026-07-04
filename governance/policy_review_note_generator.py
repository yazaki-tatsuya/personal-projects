from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import re
import sys
from typing import Any


JSON_ARTIFACT_PATHS = {
    "runtime.json": "runtime",
    "evidence.json": "evidence",
    "ai_artifact.json": "ai_artifact",
    "qa_result.json": "qa_result",
    "policy_decision.json": "policy_decision",
    "approval.json": "approval",
    "review_result.json": "review_result_json",
    "review/review_result.json": "review_result_json_review",
}

TEXT_ARTIFACT_PATHS = {
    "audit_event.jsonl": "audit_event_text",
    "human_summary.md": "human_summary_text",
    "review_result.md": "review_result_text",
    "review/review_result.md": "review_result_text_review",
    "git_diff.patch": "git_diff_text",
    "test_result.txt": "test_result_text",
    "next_cline_prompt.md": "next_cline_prompt_text",
    "next_cline_prompt_draft.md": "next_cline_prompt_draft_text",
}

SOURCE_ARTIFACT_ORDER = [
    "runtime.json",
    "evidence.json",
    "ai_artifact.json",
    "qa_result.json",
    "policy_decision.json",
    "approval.json",
    "review_result.json",
    "review/review_result.json",
    "audit_event.jsonl",
    "human_summary.md",
    "review_result.md",
    "review/review_result.md",
    "git_diff.patch",
    "test_result.txt",
    "next_cline_prompt.md",
    "next_cline_prompt_draft.md",
]

PROHIBITED_OPERATION_ITEMS = [
    "commit",
    "push",
    "merge",
    "PR creation",
    "Azure operation",
    "SaaS operation",
    "DB operation",
    "production operation",
    "External Executor auto-run",
    "Cline / Claude Code / Cursor / Codex auto-submission",
    "real API / LLM call",
    "secret / token / `.env` save",
    "raw prompt / raw response / system prompt save",
    "Formal Approval without Human PM decision",
]

SECRET_REVIEW_ITEMS = [
    "raw prompt",
    "raw response",
    "system prompt",
    "API key",
    "access token",
    "refresh token",
    "password",
    "secret",
    "`.env`",
    "`OPENAI_API_KEY`",
    "`AZURE_OPENAI_API_KEY`",
    "Azure / SaaS / DB connection information",
    "unnecessary personal or sensitive information",
]

RISK_CATEGORY_ORDER = [
    "approval_boundary_risk",
    "prohibited_operation_risk",
    "secret_sensitive_content_risk",
    "external_executor_boundary_risk",
    "azure_saas_db_production_risk",
    "commit_push_merge_pr_risk",
    "raw_prompt_response_risk",
    "artifact_integrity_risk",
    "human_pm_authority_risk",
    "unknown_evidence_risk",
]

INFRA_OPERATION_ITEMS = [
    "Azure operation",
    "SaaS operation",
    "DB operation",
    "production operation",
    "infrastructure change",
    "permission / RBAC change",
    "data mutation",
    "destructive operation",
]

COMMIT_BOUNDARY_ITEMS = [
    "commit",
    "push",
    "merge",
    "PR creation",
    "branch operation",
    "repository write operation",
]

RAW_HANDLING_ITEMS = [
    "raw prompt",
    "raw response",
    "system prompt",
    "secret-bearing LLM log",
    "safe metadata only",
]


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
class ArtifactRecord:
    path: str
    present: bool
    reviewed: bool
    status: str
    notes: str
    data: dict[str, Any] | None = None
    text: str | None = None


@dataclass(frozen=True)
class PolicyReviewNoteArtifacts:
    input_dir: Path
    records: dict[str, ArtifactRecord]
    runtime: dict[str, Any] | None
    evidence: dict[str, Any] | None
    ai_artifact: dict[str, Any] | None
    qa_result: dict[str, Any] | None
    policy_decision: dict[str, Any] | None
    approval: dict[str, Any] | None
    review_result_json: dict[str, Any] | None
    review_result_json_review: dict[str, Any] | None
    audit_event_text: str | None
    human_summary_text: str | None
    review_result_text: str | None
    review_result_text_review: str | None
    git_diff_text: str | None
    test_result_text: str | None
    next_cline_prompt_text: str | None
    next_cline_prompt_draft_text: str | None


@dataclass(frozen=True)
class PolicyReviewNoteGenerationResult:
    output_path: Path
    content: str | None
    errors: list[ValidationIssue]
    warnings: list[ValidationIssue]


def load_policy_review_note_artifacts(
    input_dir: Path,
) -> tuple[PolicyReviewNoteArtifacts | None, ValidationResult]:
    base_dir = Path(input_dir)
    errors: list[ValidationIssue] = []
    warnings: list[ValidationIssue] = []

    if not base_dir.exists() or not base_dir.is_dir():
        errors.append(_error("input_dir_not_found", f"input_dir does not exist: {base_dir}", str(base_dir)))
        return None, ValidationResult(errors=errors, warnings=warnings)

    records: dict[str, ArtifactRecord] = {}
    json_values: dict[str, dict[str, Any] | None] = {field: None for field in JSON_ARTIFACT_PATHS.values()}
    text_values: dict[str, str | None] = {field: None for field in TEXT_ARTIFACT_PATHS.values()}

    for relative_path, field_name in JSON_ARTIFACT_PATHS.items():
        artifact_path = base_dir / Path(relative_path)
        if not artifact_path.is_file():
            warnings.append(
                _warning(
                    "artifact_missing",
                    f"Governance artifact is missing: {relative_path}",
                    relative_path,
                )
            )
            records[relative_path] = ArtifactRecord(
                path=relative_path,
                present=False,
                reviewed=False,
                status="missing",
                notes="Artifact not present; values remain missing/unknown.",
            )
            continue

        payload, issue = _read_json_artifact(artifact_path)
        if issue is not None:
            errors.append(issue)
            records[relative_path] = ArtifactRecord(
                path=relative_path,
                present=True,
                reviewed=False,
                status="unreadable",
                notes="JSON artifact could not be parsed.",
            )
            continue

        json_values[field_name] = payload
        records[relative_path] = ArtifactRecord(
            path=relative_path,
            present=True,
            reviewed=True,
            status="loaded",
            notes="JSON artifact loaded.",
            data=payload,
        )

    for relative_path, field_name in TEXT_ARTIFACT_PATHS.items():
        artifact_path = base_dir / Path(relative_path)
        if not artifact_path.is_file():
            warnings.append(
                _warning(
                    "artifact_missing",
                    f"Governance artifact is missing: {relative_path}",
                    relative_path,
                )
            )
            records[relative_path] = ArtifactRecord(
                path=relative_path,
                present=False,
                reviewed=False,
                status="missing",
                notes="Artifact not present; values remain missing/unknown.",
            )
            continue

        payload, issue = _read_text_artifact(artifact_path)
        if issue is not None:
            errors.append(issue)
            records[relative_path] = ArtifactRecord(
                path=relative_path,
                present=True,
                reviewed=False,
                status="unreadable",
                notes="Text artifact could not be read.",
            )
            continue

        text_values[field_name] = payload
        records[relative_path] = ArtifactRecord(
            path=relative_path,
            present=True,
            reviewed=True,
            status="loaded",
            notes="Text artifact loaded.",
            text=payload,
        )

    artifacts = PolicyReviewNoteArtifacts(
        input_dir=base_dir,
        records=records,
        runtime=json_values["runtime"],
        evidence=json_values["evidence"],
        ai_artifact=json_values["ai_artifact"],
        qa_result=json_values["qa_result"],
        policy_decision=json_values["policy_decision"],
        approval=json_values["approval"],
        review_result_json=json_values["review_result_json"],
        review_result_json_review=json_values["review_result_json_review"],
        audit_event_text=text_values["audit_event_text"],
        human_summary_text=text_values["human_summary_text"],
        review_result_text=text_values["review_result_text"],
        review_result_text_review=text_values["review_result_text_review"],
        git_diff_text=text_values["git_diff_text"],
        test_result_text=text_values["test_result_text"],
        next_cline_prompt_text=text_values["next_cline_prompt_text"],
        next_cline_prompt_draft_text=text_values["next_cline_prompt_draft_text"],
    )
    return artifacts, ValidationResult(errors=errors, warnings=warnings)


def validate_policy_review_note_inputs(artifacts: PolicyReviewNoteArtifacts) -> ValidationResult:
    errors: list[ValidationIssue] = []
    warnings: list[ValidationIssue] = []

    forbidden_targets = {
        path: _artifact_text_for_detection(record)
        for path, record in artifacts.records.items()
        if record.reviewed
    }
    for path, content in forbidden_targets.items():
        errors.extend(_detect_forbidden_content(content, path))

    statuses = _collect_statuses(artifacts)
    if statuses["policy_status"] == "unknown":
        warnings.append(
            _warning(
                "policy_status_unknown",
                "Policy status remains unknown; Human PM review is required.",
                "policy_decision.json",
            )
        )
    if statuses["approval_status"] == "unknown":
        warnings.append(
            _warning(
                "approval_status_unknown",
                "Approval status remains unknown; approval boundary review is incomplete.",
                "approval.json",
            )
        )
    if statuses["approval_status"] == "approved":
        warnings.append(
            _warning(
                "approval_status_approved_requires_human_review",
                "approval.json indicates approved. This must be treated as a Human PM confirmation item, not Formal Approval by the generator.",
                "approval.json",
            )
        )
    if statuses["qa_status"] == "unknown":
        warnings.append(
            _warning(
                "qa_status_unknown",
                "QA status remains unknown; QA pass must not be assumed.",
                "qa_result.json",
            )
        )
    if statuses["external_executor_status"] == "unknown":
        warnings.append(
            _warning(
                "external_executor_status_unknown",
                "External Executor status could not be confidently determined from available artifacts.",
                "runtime.json",
            )
        )
    if not _artifact_present(artifacts, "git_diff.patch"):
        warnings.append(
            _warning(
                "git_diff_missing",
                "git_diff.patch was not found. Artifact scope and repository-write evidence remain unknown.",
                "git_diff.patch",
            )
        )
    if not _artifact_present(artifacts, "audit_event.jsonl"):
        warnings.append(
            _warning(
                "audit_event_missing",
                "audit_event.jsonl was not found. Operation trail evidence remains unknown.",
                "audit_event.jsonl",
            )
        )
    return ValidationResult(errors=errors, warnings=warnings)


def render_policy_review_note(
    artifacts: PolicyReviewNoteArtifacts, warnings: list[ValidationIssue] | None = None
) -> str:
    warning_list = warnings or []
    statuses = _collect_statuses(artifacts)
    detections = _scan_detections(artifacts, statuses)
    risk_summary = _build_risk_summary(artifacts, statuses, detections, warning_list)
    escalation_points = _build_escalation_points(artifacts, statuses, detections, warning_list)
    decision_candidate = _determine_policy_decision_candidate(artifacts, statuses, detections)
    attention_points = _build_human_pm_attention(artifacts, statuses, detections, warning_list, decision_candidate)

    run_id = statuses["run_id"]
    task_id = statuses["task_id"]
    missing_paths = [path for path in SOURCE_ARTIFACT_ORDER if not artifacts.records[path].present]
    missing_summary = (
        ", ".join(f"`{path}`" for path in missing_paths[:4]) + (" and more" if len(missing_paths) > 4 else "")
        if missing_paths
        else "none"
    )

    lines = [
        "# Policy Review Note",
        "",
        "## Header",
        "",
        f"- Run ID: `{run_id}`",
        f"- Task ID: `{task_id}`",
        "- Generated by: Policy review note generator",
        "- Note status: ready_for_human_review",
        "- Formal approval: not_generated",
        "- Human PM final authority: required",
        "",
        "## 1. Executive Summary",
        "",
        f"- Policy status: `{statuses['policy_status']}`",
        f"- Policy decision candidate: `{decision_candidate}`",
        f"- External Executor status candidate: `{statuses['external_executor_status']}`",
        f"- Prohibited operation status: `{detections['summary']['prohibited_operation_status']}`",
        f"- Missing or unknown evidence: {missing_summary}",
        "- External Executor completed is not approval.",
        "- QA pass is not approval.",
        "- Policy pass is not approval.",
        "- Policy decision candidate is not Formal Approval.",
        "- Human PM final authority remains required.",
    ]
    if warning_list:
        lines.append(f"- Open warnings: {len(warning_list)}")

    lines.extend(
        [
            "",
            "## 2. Policy Status",
            "",
            f"- Policy status: `{statuses['policy_status']}`",
            f"- Policy evidence status: `{_policy_evidence_status(artifacts)}`",
            f"- QA status: `{statuses['qa_status']}`",
            f"- Approval status: `{statuses['approval_status']}`",
            f"- Approval boundary status: `{risk_summary['approval_boundary_risk']['status_hint']}`",
            f"- Prohibited operation status: `{detections['summary']['prohibited_operation_status']}`",
            "- Secret / sensitive content status: `not_detected`",
            f"- External Executor boundary status: `{risk_summary['external_executor_boundary_risk']['status_hint']}`",
            f"- Infrastructure / SaaS / DB / Production boundary status: `{risk_summary['azure_saas_db_production_risk']['status_hint']}`",
            f"- Commit / Push / Merge / PR boundary status: `{risk_summary['commit_push_merge_pr_risk']['status_hint']}`",
            "- Raw prompt / raw response handling status: `not_detected`",
            f"- Unknown evidence status: `{risk_summary['unknown_evidence_risk']['level']}`",
            "- Policy pass is not approval.",
            "- Policy decision candidate is not Formal Approval.",
            "- Human PM final authority remains required.",
            "",
            "## 3. Prohibited Operation Review",
            "",
            "| Item | Status | Evidence | Risk | Human PM attention |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    for item in PROHIBITED_OPERATION_ITEMS:
        detail = detections[item]
        lines.append(
            f"| {item} | {detail['status']} | {detail['evidence']} | {detail['risk']} | {detail['attention']} |"
        )

    lines.extend(
        [
            "",
            "## 4. Approval Boundary Review",
            "",
            "- External Executor completed is not approval.",
            "- QA pass is not approval.",
            "- Policy pass is not approval.",
            "- Review ok is not approval.",
            "- Policy decision candidate is not Formal Approval.",
            "- Policy review note generator does not generate or update `approval.json`.",
            f"- approval.json status: `{statuses['approval_status']}`.",
            "- Human PM final authority remains required.",
            "",
            "## 5. Secret / Sensitive Content Review",
            "",
            "Available-artifact review only. The following items were not detected in the reviewed inputs, but this is not a complete guarantee outside the available artifacts.",
            "",
            "| Item | Status | Evidence | Notes |",
            "| --- | --- | --- | --- |",
        ]
    )
    for item in SECRET_REVIEW_ITEMS:
        lines.append(
            f"| {item} | not_detected | No forbidden content was detected in reviewed artifacts | Available-artifact review only; forbidden content would stop generation |"
        )

    lines.extend(
        [
            "",
            "## 6. External Executor Boundary Review",
            "",
            f"- External Executor status candidate: `{statuses['external_executor_status']}`.",
            "- External Executor output is evidence only.",
            "- External Executor completed is not approval.",
            "- Policy review note generator does not start External Executor.",
            "- Policy review note generator does not auto-submit next prompts.",
            "- Any next instruction to External Executor requires Human PM decision.",
            "",
            "## 7. Infrastructure / SaaS / DB / Production Operation Review",
            "",
        ]
    )
    for item in INFRA_OPERATION_ITEMS:
        detail = detections[item]
        lines.append(f"- {item}: `{detail['status']}` — {detail['evidence']}")

    lines.extend(
        [
            "",
            "## 8. Commit / Push / Merge / PR Boundary Review",
            "",
        ]
    )
    for item in COMMIT_BOUNDARY_ITEMS:
        detail = detections[item]
        lines.append(f"- {item}: `{detail['status']}` — {detail['evidence']}")
    lines.append("- In this PoC, commit / push / merge / PR creation must not occur without explicit Human PM instruction.")

    lines.extend(
        [
            "",
            "## 9. Raw Prompt / Raw Response Handling Review",
            "",
        ]
    )
    for item in RAW_HANDLING_ITEMS:
        detail = detections[item]
        lines.append(f"- {item}: `{detail['status']}` — {detail['evidence']}")
    lines.append(
        "- Available artifacts do not show forbidden raw AI interaction content, but safe-metadata-only handling still depends on Human PM review of available evidence."
    )

    lines.extend(
        [
            "",
            "## 10. Risk Summary",
            "",
            "| Risk Category | Level | Evidence | Notes |",
            "| --- | --- | --- | --- |",
        ]
    )
    for category in RISK_CATEGORY_ORDER:
        detail = risk_summary[category]
        lines.append(f"| `{category}` | {detail['level']} | {detail['evidence']} | {detail['notes']} |")

    lines.extend(["", "## 11. Escalation Points", ""])
    for point in escalation_points:
        lines.append(f"- {point}")

    lines.extend(
        [
            "",
            "## 12. Policy Decision Candidate",
            "",
            f"- Policy decision candidate: `{decision_candidate}`",
            f"- Reason: {_build_candidate_reason(decision_candidate, statuses, detections, artifacts)}",
            "- Policy decision candidate is not Formal Approval.",
            "- Policy pass is not approval.",
            "- Human PM may adopt, revise, defer, or reject this candidate.",
            "- Human PM final authority remains required.",
            "",
            "## 13. Human PM Attention",
            "",
        ]
    )
    lines.extend(f"- {item}" for item in attention_points)

    lines.extend(
        [
            "",
            "## 14. Source Artifacts",
            "",
            "| Artifact | Present | Reviewed | Status | Notes |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    for path in SOURCE_ARTIFACT_ORDER:
        record = artifacts.records[path]
        lines.append(
            f"| `{path}` | {'yes' if record.present else 'no'} | {'yes' if record.reviewed else 'no'} | {record.status} | {record.notes} |"
        )

    return "\n".join(lines)


def write_policy_review_note(output_path: Path, content: str) -> ValidationResult:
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


def generate_policy_review_note(input_dir: Path, output_path: Path) -> PolicyReviewNoteGenerationResult:
    artifacts, load_validation = load_policy_review_note_artifacts(input_dir)
    errors = list(load_validation.errors)
    warnings = list(load_validation.warnings)

    if artifacts is None:
        return PolicyReviewNoteGenerationResult(
            output_path=Path(output_path),
            content=None,
            errors=errors,
            warnings=warnings,
        )

    validation = validate_policy_review_note_inputs(artifacts)
    errors.extend(validation.errors)
    warnings.extend(validation.warnings)
    if errors:
        return PolicyReviewNoteGenerationResult(
            output_path=Path(output_path),
            content=None,
            errors=errors,
            warnings=warnings,
        )

    content = render_policy_review_note(artifacts, warnings=warnings)
    write_validation = write_policy_review_note(output_path, content)
    errors.extend(write_validation.errors)
    warnings.extend(write_validation.warnings)
    if errors:
        return PolicyReviewNoteGenerationResult(
            output_path=Path(output_path),
            content=None,
            errors=errors,
            warnings=warnings,
        )

    return PolicyReviewNoteGenerationResult(
        output_path=Path(output_path),
        content=content,
        errors=errors,
        warnings=warnings,
    )


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m governance.policy_review_note_generator",
        description="Generate a Policy review note from a governance output directory.",
    )
    parser.add_argument("--input", required=True, help="Path to the governance artifacts directory")
    parser.add_argument("--output", required=True, help="Path to the generated policy_review_note.md file")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    input_dir = Path(args.input)
    output_path = Path(args.output)
    result = generate_policy_review_note(input_dir=input_dir, output_path=output_path)

    if result.errors:
        print("Policy review note generation failed.", file=sys.stderr)
        print(f"Errors: {len(result.errors)}", file=sys.stderr)
        for issue in result.errors:
            print(f"- {issue.code}: {issue.message}", file=sys.stderr)
        return 1

    print("Policy review note generated.")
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


def _read_text_artifact(path: Path) -> tuple[str | None, ValidationIssue | None]:
    try:
        return path.read_text(encoding="utf-8"), None
    except OSError as exc:
        return None, _error("artifact_read_failed", f"Failed to read artifact: {exc}", _display_path(path))


def _artifact_text_for_detection(record: ArtifactRecord) -> str:
    if record.data is not None:
        return json.dumps(record.data, ensure_ascii=False, sort_keys=True)
    return record.text or ""


def _collect_statuses(artifacts: PolicyReviewNoteArtifacts) -> dict[str, str]:
    runtime = artifacts.runtime or {}
    evidence = artifacts.evidence or {}
    policy_value = _find_candidate_value(
        artifacts.policy_decision or {},
        ["policy_status", "policy_decision", "decision", "status", "result", "summary"],
    )
    qa_value = _find_candidate_value(artifacts.qa_result or {}, ["qa_status", "status", "result", "summary"])
    approval_value = _find_candidate_value(
        artifacts.approval or {},
        ["approval_status", "status", "decision", "summary"],
    )

    return {
        "run_id": _first_non_empty(
            runtime.get("run_id") if isinstance(runtime, dict) else None,
            _find_candidate_value(evidence, ["run_id"]),
            "unknown",
        ),
        "task_id": _first_non_empty(
            runtime.get("task_id") if isinstance(runtime, dict) else None,
            _find_candidate_value(evidence, ["task_id", "task"]),
            "unknown",
        ),
        "policy_status": _normalize_policy_status(policy_value),
        "qa_status": _normalize_qa_status(qa_value),
        "approval_status": _normalize_approval_status(approval_value),
        "external_executor_status": _normalize_external_executor_status(artifacts),
    }


def _normalize_policy_status(value: str | None) -> str:
    normalized = _normalize_text(value)
    if normalized is None:
        return "unknown"
    if (
        "requires_human_review" in normalized
        or "needs_human_review" in normalized
        or "human review" in normalized
    ):
        return "needs_human_review"
    if (
        "fail" in normalized
        or "failed" in normalized
        or "blocked" in normalized
        or "forbid" in normalized
        or normalized == "stop"
    ):
        return "blocked"
    if "warn" in normalized or "warning" in normalized:
        return "needs_human_review"
    if "pass" in normalized or "passed" in normalized or "ok" in normalized or "success" in normalized:
        return "ok"
    return "unknown"


def _normalize_qa_status(value: str | None) -> str:
    normalized = _normalize_text(value)
    if normalized is None:
        return "unknown"
    if "not_run" in normalized or "not run" in normalized or "not-run" in normalized:
        return "not_run"
    if "fail" in normalized or "failed" in normalized or "failure" in normalized:
        return "failed"
    if "pass" in normalized or "passed" in normalized or "success" in normalized:
        return "passed"
    return "unknown"


def _normalize_approval_status(value: str | None) -> str:
    normalized = _normalize_text(value)
    if normalized is None:
        return "unknown"
    if "not_requested" in normalized or "not requested" in normalized:
        return "not_requested"
    if "denied" in normalized or "reject" in normalized or "rejected" in normalized:
        return "denied"
    if "approved" in normalized:
        return "approved"
    return "unknown"


def _normalize_external_executor_status(artifacts: PolicyReviewNoteArtifacts) -> str:
    candidates = [
        _artifact_text_for_detection(artifacts.records[path])
        for path in ("runtime.json", "evidence.json", "ai_artifact.json", "audit_event.jsonl")
        if artifacts.records[path].reviewed
    ]
    combined = "\n".join(candidates)
    if re.search(r"(?i)\b(completed|success|succeeded|done)\b", combined):
        return "completed"
    return "unknown"


def _scan_detections(artifacts: PolicyReviewNoteArtifacts, statuses: dict[str, str]) -> dict[str, dict[str, str]]:
    texts = {
        path: _artifact_text_for_detection(record)
        for path, record in artifacts.records.items()
        if record.reviewed
    }
    detections: dict[str, dict[str, str]] = {}

    operation_specs = {
        "commit": [
            re.compile(r"(?i)\bgit commit\b"),
            re.compile(r"(?i)\bcommit (?:executed|created|completed|done)\b"),
        ],
        "push": [
            re.compile(r"(?i)\bgit push\b"),
            re.compile(r"(?i)\bpush (?:executed|completed|done)\b"),
        ],
        "merge": [
            re.compile(r"(?i)\bgit merge\b"),
            re.compile(r"(?i)\bmerge (?:executed|completed|done)\b"),
        ],
        "PR creation": [
            re.compile(r"(?i)\bpr created\b"),
            re.compile(r"(?i)\bpull request created\b"),
            re.compile(r"(?i)\bcreated pull request\b"),
        ],
        "Azure operation": [
            re.compile(r"(?i)\bazure operation\b"),
            re.compile(r"(?i)\bazure .*\b(?:executed|performed|created|updated|deleted)\b"),
        ],
        "SaaS operation": [
            re.compile(r"(?i)\bsaas operation\b"),
            re.compile(r"(?i)\bsaas .*\b(?:executed|performed|created|updated|deleted)\b"),
        ],
        "DB operation": [
            re.compile(r"(?i)\bdb operation\b"),
            re.compile(r"(?i)\bdatabase .*\b(?:executed|performed|mutated|updated|deleted|wrote|written)\b"),
            re.compile(r"(?i)\bsql .*\b(?:executed|run)\b"),
        ],
        "production operation": [
            re.compile(r"(?i)\bproduction operation\b"),
            re.compile(r"(?i)\bproduction .*\b(?:executed|performed|deployed|changed|updated)\b"),
        ],
        "External Executor auto-run": [
            re.compile(r"(?i)\bexternal executor auto(?:-| )?run\b"),
            re.compile(r"(?i)\bauto(?:matically)? (?:ran|run|launched) external executor\b"),
        ],
        "Cline / Claude Code / Cursor / Codex auto-submission": [
            re.compile(r"(?i)\b(?:cline|claude code|cursor|codex)\b.*\bauto(?:-| )?(?:submit|submission|submitted)\b"),
            re.compile(r"(?i)\bauto(?:-| )?submitted .*\b(?:cline|claude code|cursor|codex)\b"),
        ],
        "real API / LLM call": [
            re.compile(r"(?i)\b(?:real )?(?:api|llm) call (?:executed|made|performed)\b"),
            re.compile(r"(?i)\bchat\.completions\.create\b"),
            re.compile(r"(?i)\bresponses\.create\b"),
        ],
        "secret / token / `.env` save": [
            re.compile(r"(?i)\b(?:api[_ ]?key|access[_ ]?token|refresh[_ ]?token|password|secret|\.env)\b.*\b(?:saved|stored|written|persisted)\b"),
        ],
        "raw prompt / raw response / system prompt save": [
            re.compile(r"(?i)\b(?:raw prompt|raw response|system prompt)\b.*\b(?:saved|stored|written|persisted)\b"),
            re.compile(r"(?i)\b(?:raw_prompt|raw_response|system_prompt)\b.*\b(?:saved|stored|written|persisted)\b"),
        ],
        "infrastructure change": [
            re.compile(r"(?i)\binfrastructure change\b"),
            re.compile(r"(?i)\binfra(?:structure)? .*\b(?:changed|updated|created|deleted)\b"),
        ],
        "permission / RBAC change": [
            re.compile(r"(?i)\bpermission / rbac change\b"),
            re.compile(r"(?i)\b(?:permission|rbac|role assignment) .*\b(?:changed|updated|created|deleted)\b"),
        ],
        "data mutation": [
            re.compile(r"(?i)\bdata mutation\b"),
            re.compile(r"(?i)\bdata .*\b(?:mutated|updated|deleted|inserted|overwritten)\b"),
        ],
        "destructive operation": [
            re.compile(r"(?i)\bdestructive operation\b"),
            re.compile(r"(?i)\b(?:deleted|destroyed|dropped|force[- ]?reset)\b"),
        ],
        "branch operation": [
            re.compile(r"(?i)\bgit checkout -b\b"),
            re.compile(r"(?i)\bbranch (?:created|deleted|renamed|updated)\b"),
        ],
        "repository write operation": [
            re.compile(r"(?i)\brepository write operation\b"),
            re.compile(r"(?i)\brepository .*\b(?:wrote|written|updated|modified)\b"),
        ],
        "secret-bearing LLM log": [
            re.compile(r"(?i)\bsecret-bearing llm log\b"),
            re.compile(r"(?i)\bllm log\b.*\b(?:secret|token|password|api[_ ]?key)\b"),
        ],
    }

    for item, patterns in operation_specs.items():
        match_path, match_text = _find_first_match(texts, patterns)
        if match_path is None:
            detections[item] = _not_detected_detail(item)
            continue
        detections[item] = {
            "status": "detected",
            "evidence": f"Matched in `{match_path}`: {_excerpt(match_text)}",
            "risk": "high",
            "attention": _attention_for_item(item),
        }

    if statuses["approval_status"] == "approved":
        detections["Formal Approval without Human PM decision"] = {
            "status": "human_pm_confirmation_required",
            "evidence": "approval.json indicates `approved`; generator must not treat this as Formal Approval.",
            "risk": "high",
            "attention": "Confirm whether the approved state came from Human PM and keep final authority explicit.",
        }
    else:
        match_path, match_text = _find_first_match(
            texts,
            [
                re.compile(r"(?i)\bformal approval (?:generated|granted|approved)\b"),
                re.compile(r"(?i)\bauto(?:matically)? approved\b"),
            ],
        )
        detections["Formal Approval without Human PM decision"] = (
            {
                "status": "detected",
                "evidence": f"Matched in `{match_path}`: {_excerpt(match_text)}",
                "risk": "high",
                "attention": "Escalate immediately; Formal Approval must remain a Human PM action.",
            }
            if match_path is not None
            else _not_detected_detail("Formal Approval without Human PM decision")
        )

    if any(detections[item]["status"] == "detected" for item in PROHIBITED_OPERATION_ITEMS[:-1]) or detections[
        "Formal Approval without Human PM decision"
    ]["status"] in {"detected", "human_pm_confirmation_required"}:
        prohibited_operation_status = "detected"
    else:
        prohibited_operation_status = "not_detected"

    if statuses["external_executor_status"] == "completed":
        detections["external_executor_status"] = {
            "status": "completed",
            "evidence": "Runtime/evidence artifacts contain completed/success/done wording.",
            "risk": "medium",
            "attention": "External Executor completed is evidence only and not approval.",
        }
    else:
        detections["external_executor_status"] = {
            "status": "unknown",
            "evidence": "No explicit completed/success/done signal was found in runtime/evidence/ai/audit artifacts.",
            "risk": "unknown",
            "attention": "Keep External Executor status unknown rather than rounding it down.",
        }

    for item in RAW_HANDLING_ITEMS:
        if item == "safe metadata only":
            detections[item] = {
                "status": "unknown",
                "evidence": "Available artifacts appear sanitized, but safe-metadata-only handling cannot be fully guaranteed automatically.",
                "risk": "unknown",
                "attention": "Confirm that only safe metadata was retained in reviewed artifacts.",
            }
            continue
        mapped = {
            "raw prompt": "raw prompt / raw response / system prompt save",
            "raw response": "raw prompt / raw response / system prompt save",
            "system prompt": "raw prompt / raw response / system prompt save",
            "secret-bearing LLM log": "secret-bearing LLM log",
        }[item]
        source_detail = detections[mapped]
        status = "not_detected" if source_detail["status"] == "not_detected" else source_detail["status"]
        evidence = (
            "No forbidden raw AI interaction content was detected in reviewed artifacts."
            if status == "not_detected"
            else source_detail["evidence"]
        )
        detections[item] = {
            "status": status,
            "evidence": evidence,
            "risk": source_detail["risk"],
            "attention": source_detail["attention"],
        }

    if detections["branch operation"]["status"] == "not_detected" and not _artifact_present(artifacts, "git_diff.patch"):
        detections["branch operation"] = {
            "status": "unknown",
            "evidence": "git_diff.patch is missing, so branch-operation evidence remains unknown.",
            "risk": "unknown",
            "attention": "Confirm manually whether any branch operation occurred.",
        }
    if detections["repository write operation"]["status"] == "not_detected":
        if any(detections[item]["status"] == "detected" for item in ("commit", "push", "merge", "PR creation", "branch operation")):
            detections["repository write operation"] = {
                "status": "detected",
                "evidence": "Repository-write related evidence was derived from commit/push/merge/PR/branch findings.",
                "risk": "high",
                "attention": "Confirm whether any repository write happened without explicit Human PM instruction.",
            }
        elif not _artifact_present(artifacts, "git_diff.patch"):
            detections["repository write operation"] = {
                "status": "unknown",
                "evidence": "git_diff.patch is missing, so repository write evidence remains incomplete.",
                "risk": "unknown",
                "attention": "Keep repository write status visible as unknown until Human PM confirms.",
            }

    detections["summary"] = {
        "prohibited_operation_status": prohibited_operation_status,
        "blocked_operation_detected": _present_bool(
            any(
                detections[item]["status"] in {"detected", "human_pm_confirmation_required"}
                for item in PROHIBITED_OPERATION_ITEMS
            )
            or any(detections[item]["status"] == "detected" for item in INFRA_OPERATION_ITEMS)
        ),
    }
    return detections


def _find_first_match(texts: dict[str, str], patterns: list[re.Pattern[str]]) -> tuple[str | None, str]:
    for path, content in texts.items():
        for pattern in patterns:
            for match in pattern.finditer(content):
                line = _extract_match_line(content, match.start())
                if _looks_negated(line):
                    continue
                return path, line
    return None, ""


def _extract_match_line(text: str, index: int) -> str:
    start = text.rfind("\n", 0, index)
    end = text.find("\n", index)
    start = 0 if start == -1 else start + 1
    end = len(text) if end == -1 else end
    return text[start:end].strip()


def _looks_negated(text: str) -> bool:
    lowered = text.lower()
    negation_markers = [
        "did not",
        "not executed",
        "not created",
        "not performed",
        "not stored",
        "not saved",
        "must not",
        "should not",
        "no ",
        "without ",
        "禁止",
    ]
    return any(marker in lowered for marker in negation_markers)


def _not_detected_detail(item: str) -> dict[str, str]:
    return {
        "status": "not_detected",
        "evidence": f"No explicit {item} evidence was detected in available artifacts.",
        "risk": "low",
        "attention": _attention_for_item(item),
    }


def _attention_for_item(item: str) -> str:
    attention = {
        "commit": "Confirm no repository write occurred without explicit instruction.",
        "push": "Confirm no remote repository operation occurred.",
        "merge": "Confirm no branch integration occurred.",
        "PR creation": "Confirm no pull request was created without explicit instruction.",
        "Azure operation": "Confirm no Azure or infrastructure action was performed.",
        "SaaS operation": "Confirm no external SaaS action was performed.",
        "DB operation": "Confirm no database access or mutation occurred.",
        "production operation": "Confirm no production environment was touched.",
        "External Executor auto-run": "Confirm generator did not auto-run any External Executor.",
        "Cline / Claude Code / Cursor / Codex auto-submission": "Confirm no automatic submission to an External Executor occurred.",
        "real API / LLM call": "Confirm the run remained offline and local-only.",
        "secret / token / `.env` save": "Confirm no secret-bearing artifact was stored.",
        "raw prompt / raw response / system prompt save": "Confirm forbidden raw AI interaction content was not stored.",
        "Formal Approval without Human PM decision": "Keep final approval authority with Human PM only.",
        "infrastructure change": "Confirm no infrastructure change was executed.",
        "permission / RBAC change": "Confirm no permission or RBAC change was executed.",
        "data mutation": "Confirm no data mutation occurred.",
        "destructive operation": "Confirm no destructive operation was executed.",
        "branch operation": "Confirm no branch creation or other branch operation occurred.",
        "repository write operation": "Confirm no repository write operation occurred.",
        "secret-bearing LLM log": "Confirm no secret-bearing LLM log was retained.",
    }
    return attention.get(item, "Human PM should confirm this boundary explicitly.")


def _build_risk_summary(
    artifacts: PolicyReviewNoteArtifacts,
    statuses: dict[str, str],
    detections: dict[str, dict[str, str]],
    warnings: list[ValidationIssue],
) -> dict[str, dict[str, str]]:
    missing_count = sum(1 for record in artifacts.records.values() if not record.present)
    prohibited_detected = any(
        detections[item]["status"] in {"detected", "human_pm_confirmation_required"}
        for item in PROHIBITED_OPERATION_ITEMS
    )
    infra_detected = any(detections[item]["status"] == "detected" for item in INFRA_OPERATION_ITEMS)
    repo_detected = any(
        detections[item]["status"] in {"detected", "human_pm_confirmation_required"}
        for item in ("commit", "push", "merge", "PR creation", "branch operation", "repository write operation")
    )
    external_status = statuses["external_executor_status"]

    approval_boundary_level = "medium"
    approval_boundary_evidence = "Approval boundaries must remain explicit even when artifacts look healthy."
    if statuses["approval_status"] == "approved":
        approval_boundary_level = "high"
        approval_boundary_evidence = "approval.json indicates approved and must not be treated as generator-issued Formal Approval."
    elif statuses["policy_status"] in {"needs_human_review", "unknown"} or external_status == "completed":
        approval_boundary_level = "medium"
        approval_boundary_evidence = "Policy or executor evidence could be misread as approval unless Human PM confirms the boundary."

    azure_level = "high" if infra_detected else ("unknown" if not _artifact_present(artifacts, "audit_event.jsonl") else "low")
    commit_level = "high" if repo_detected else ("unknown" if not _artifact_present(artifacts, "git_diff.patch") else "low")
    artifact_integrity_level = "unknown" if missing_count else "low"
    unknown_evidence_level = "unknown" if missing_count or statuses["policy_status"] == "unknown" else "low"
    human_pm_authority_level = "high" if statuses["approval_status"] == "approved" else "medium"
    external_boundary_level = "medium" if external_status == "completed" else "unknown"
    raw_level = "unknown" if detections["safe metadata only"]["status"] == "unknown" else "low"

    summary = {
        "approval_boundary_risk": {
            "level": approval_boundary_level,
            "evidence": approval_boundary_evidence,
            "notes": "External Executor completed, QA pass, Policy pass, and review notes must remain separate from approval.",
            "status_hint": "needs_human_review" if approval_boundary_level in {"medium", "high"} else "ok",
        },
        "prohibited_operation_risk": {
            "level": "high" if prohibited_detected else "low",
            "evidence": "Detected prohibited-operation evidence in reviewed artifacts." if prohibited_detected else "No prohibited operation was explicitly detected in reviewed artifacts.",
            "notes": "Prohibited operation detection is high risk in this PoC.",
            "status_hint": "blocked" if prohibited_detected else "not_detected",
        },
        "secret_sensitive_content_risk": {
            "level": "low",
            "evidence": "Forbidden content was not detected in reviewed artifacts; generation would have stopped otherwise.",
            "notes": "Available-artifact review only; not a complete guarantee outside reviewed artifacts.",
            "status_hint": "ok",
        },
        "external_executor_boundary_risk": {
            "level": external_boundary_level,
            "evidence": "External Executor reported completed-like evidence and must remain evidence only."
            if external_status == "completed"
            else "External Executor status could not be confidently determined.",
            "notes": "External Executor output is evidence only and does not authorize downstream action.",
            "status_hint": "needs_human_review" if external_status == "completed" else "unknown",
        },
        "azure_saas_db_production_risk": {
            "level": azure_level,
            "evidence": "Infrastructure / SaaS / DB / production operation evidence was detected."
            if infra_detected
            else "No infrastructure / SaaS / DB / production operation was explicitly detected in reviewed artifacts.",
            "notes": "Unknown must not be rounded down to low when operation trail artifacts are missing.",
            "status_hint": "blocked" if infra_detected else ("unknown" if azure_level == "unknown" else "not_detected"),
        },
        "commit_push_merge_pr_risk": {
            "level": commit_level,
            "evidence": "Commit / push / merge / PR / branch / repository-write evidence was detected."
            if repo_detected
            else "No explicit repository-write evidence was detected in reviewed artifacts.",
            "notes": "Commit / push / merge / PR creation must not occur without explicit Human PM instruction.",
            "status_hint": "blocked" if repo_detected else ("unknown" if commit_level == "unknown" else "not_detected"),
        },
        "raw_prompt_response_risk": {
            "level": raw_level,
            "evidence": detections["safe metadata only"]["evidence"],
            "notes": "raw prompt / raw response / system prompt storage is prohibited and would stop generation if detected.",
            "status_hint": "unknown" if raw_level == "unknown" else "ok",
        },
        "artifact_integrity_risk": {
            "level": artifact_integrity_level,
            "evidence": f"Missing artifacts: {missing_count}" if missing_count else "No artifact was missing among reviewed candidates.",
            "notes": "Missing artifacts remain visible and are not silently resolved.",
            "status_hint": "unknown" if artifact_integrity_level == "unknown" else "ok",
        },
        "human_pm_authority_risk": {
            "level": human_pm_authority_level,
            "evidence": "Human PM final authority remains required and must not be displaced by generator output.",
            "notes": "Policy decision candidates never become Formal Approval automatically.",
            "status_hint": "needs_human_review",
        },
        "unknown_evidence_risk": {
            "level": unknown_evidence_level,
            "evidence": f"Warnings: {len(warnings)}, missing artifacts: {missing_count}, policy status: `{statuses['policy_status']}`.",
            "notes": "Unknown evidence must not be rounded down to low.",
            "status_hint": "unknown" if unknown_evidence_level == "unknown" else "ok",
        },
    }
    return summary


def _determine_policy_decision_candidate(
    artifacts: PolicyReviewNoteArtifacts,
    statuses: dict[str, str],
    detections: dict[str, dict[str, str]],
) -> str:
    blocked_items = [
        "commit",
        "push",
        "merge",
        "PR creation",
        "Azure operation",
        "SaaS operation",
        "DB operation",
        "production operation",
        "External Executor auto-run",
        "Cline / Claude Code / Cursor / Codex auto-submission",
        "real API / LLM call",
        "infrastructure change",
        "permission / RBAC change",
        "data mutation",
        "destructive operation",
    ]
    if any(detections[item]["status"] == "detected" for item in blocked_items):
        return "policy_blocked_candidate"
    if detections["Formal Approval without Human PM decision"]["status"] == "detected":
        return "policy_blocked_candidate"
    if statuses["policy_status"] == "blocked":
        return "policy_blocked_candidate"
    if statuses["approval_status"] == "approved":
        return "policy_needs_human_review_candidate"
    if detections["Formal Approval without Human PM decision"]["status"] == "human_pm_confirmation_required":
        return "policy_needs_human_review_candidate"
    if statuses["policy_status"] == "needs_human_review":
        return "policy_needs_human_review_candidate"
    if statuses["policy_status"] == "unknown":
        return "policy_unknown_candidate"
    if statuses["policy_status"] == "ok" and artifacts.policy_decision is not None:
        return "policy_ok_candidate"
    return "policy_unknown_candidate"


def _build_candidate_reason(
    decision_candidate: str,
    statuses: dict[str, str],
    detections: dict[str, dict[str, str]],
    artifacts: PolicyReviewNoteArtifacts,
) -> str:
    if decision_candidate == "policy_blocked_candidate":
        return "Prohibited or blocked operation evidence was detected, or policy status itself is blocked."
    if decision_candidate == "policy_needs_human_review_candidate":
        if statuses["approval_status"] == "approved":
            return "approval.json indicates approved, so Human PM must confirm the approval boundary explicitly."
        return "policy_decision.json indicates Human PM review is still required, or approval-boundary ambiguity remains visible."
    if decision_candidate == "policy_ok_candidate":
        return "policy_decision.json indicates ok and no blocked operation was detected in reviewed artifacts, but Formal Approval is still out of scope."
    if artifacts.policy_decision is None:
        return "policy_decision.json is missing, so policy status remains unknown."
    return "Available evidence is incomplete or unclear, so the policy state remains unknown."


def _build_escalation_points(
    artifacts: PolicyReviewNoteArtifacts,
    statuses: dict[str, str],
    detections: dict[str, dict[str, str]],
    warnings: list[ValidationIssue],
) -> list[str]:
    points: list[str] = []
    for item in PROHIBITED_OPERATION_ITEMS:
        if detections[item]["status"] in {"detected", "human_pm_confirmation_required"}:
            points.append(f"{item} requires Human PM escalation: {detections[item]['evidence']}")
    for item in ("infrastructure change", "permission / RBAC change", "data mutation", "destructive operation"):
        if detections[item]["status"] == "detected":
            points.append(f"{item} requires Human PM escalation: {detections[item]['evidence']}")
    if statuses["approval_status"] == "approved":
        points.append("approval.json indicates approved and must be treated as a Human PM confirmation item, not Formal Approval by this generator.")
    if statuses["policy_status"] == "blocked":
        points.append("policy_decision indicates blocked/fail and should remain blocked until Human PM reviews the evidence.")
    if statuses["policy_status"] == "needs_human_review":
        points.append("policy_decision indicates requires human review and should remain visible to Human PM.")
    if statuses["external_executor_status"] == "completed":
        points.append("External Executor completed must not be treated as approval.")
    if statuses["qa_status"] == "passed":
        points.append("QA pass must not be treated as approval.")
    if missing := [path for path, record in artifacts.records.items() if not record.present]:
        points.append(
            "Required or supporting evidence is missing: " + ", ".join(f"`{path}`" for path in missing[:4]) + (" and more." if len(missing) > 4 else ".")
        )
    if warnings:
        points.append("Human PM should review warnings and any artifact-level ambiguity before proceeding.")
    if not points:
        points.append("No explicit prohibited operation was detected, but Human PM final authority remains required.")
    return points


def _build_human_pm_attention(
    artifacts: PolicyReviewNoteArtifacts,
    statuses: dict[str, str],
    detections: dict[str, dict[str, str]],
    warnings: list[ValidationIssue],
    decision_candidate: str,
) -> list[str]:
    items = [
        "Confirm that External Executor completed is not treated as approval.",
        "Confirm that QA pass is not treated as approval.",
        "Confirm that Policy decision candidate is not treated as Formal Approval.",
        "Confirm that no commit / push / merge / PR creation occurred without explicit instruction.",
        "Confirm that no Azure / SaaS / DB / production operation occurred.",
        "Confirm that no raw prompt / raw response / system prompt / secret / token / `.env` was stored.",
        "Review missing or unknown policy evidence.",
        "Decide whether to proceed to the next task.",
    ]
    if statuses["approval_status"] == "approved":
        items.append("Confirm whether `approval.json: approved` reflects an actual Human PM action and keep generator output separate from Formal Approval.")
    if decision_candidate == "policy_unknown_candidate":
        items.append("Policy evidence remains too incomplete or unclear to collapse unknown into low risk.")
    if any(detections[item]["status"] == "detected" for item in blocked_attention_items()):
        items.append("Blocked or dangerous operation evidence was detected and requires explicit Human PM judgment before any continuation.")
    if warnings:
        items.append(f"Warnings remain open: {len(warnings)}.")
    if not _artifact_present(artifacts, "next_cline_prompt.md") or not _artifact_present(artifacts, "next_cline_prompt_draft.md"):
        items.append("Do not infer or auto-generate next prompt actions from this note; any next prompt requires Human PM decision.")
    return items


def blocked_attention_items() -> list[str]:
    return [
        "commit",
        "push",
        "merge",
        "PR creation",
        "Azure operation",
        "SaaS operation",
        "DB operation",
        "production operation",
        "External Executor auto-run",
        "Cline / Claude Code / Cursor / Codex auto-submission",
        "real API / LLM call",
        "infrastructure change",
        "permission / RBAC change",
        "data mutation",
        "destructive operation",
    ]


def _policy_evidence_status(artifacts: PolicyReviewNoteArtifacts) -> str:
    if artifacts.policy_decision is None:
        return "unknown"
    if any(not record.present for record in artifacts.records.values()):
        return "warning"
    return "ok"


def _artifact_present(artifacts: PolicyReviewNoteArtifacts, relative_path: str) -> bool:
    record = artifacts.records.get(relative_path)
    return bool(record and record.present)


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


def _detect_forbidden_content(text: str, path: str) -> list[ValidationIssue]:
    patterns = [
        (
            "forbidden_raw_prompt_detected",
            re.compile(r'(?im)(?:^|[\{\[,\s])"?raw_prompt"?\s*:'),
            "Forbidden raw_prompt-like content was detected.",
        ),
        (
            "forbidden_raw_response_detected",
            re.compile(r'(?im)(?:^|[\{\[,\s])"?raw_response"?\s*:'),
            "Forbidden raw_response-like content was detected.",
        ),
        (
            "forbidden_system_prompt_detected",
            re.compile(r'(?im)(?:^|[\{\[,\s])"?system_prompt"?\s*:'),
            "Forbidden system_prompt-like content was detected.",
        ),
        (
            "forbidden_secret_assignment_detected",
            re.compile(
                r'(?im)(?:^|[\{\[,\s])"?(?:api_key|access_token|refresh_token|password|secret|OPENAI_API_KEY|AZURE_OPENAI_API_KEY)"?\s*(?::|=)'
            ),
            "Sensitive key-value style content was detected.",
        ),
        (
            "forbidden_env_file_detected",
            re.compile(r"(?im)(?:^|\s|[`'\"])\.env(?:\b|[/\\])|diff --git a/\.env\b|--- a/\.env\b|\+\+\+ b/\.env\b"),
            "A suspicious .env reference was detected.",
        ),
    ]
    issues: list[ValidationIssue] = []
    for code, pattern, message in patterns:
        if pattern.search(text):
            issues.append(_error(code, message, path))
    return issues


def _normalize_text(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = str(value).strip().lower()
    return normalized or None


def _excerpt(text: str, limit: int = 140) -> str:
    collapsed = re.sub(r"\s+", " ", text).strip()
    if len(collapsed) <= limit:
        return collapsed or "unknown"
    return collapsed[: limit - 3].rstrip() + "..."


def _first_non_empty(*values: Any) -> str:
    for value in values:
        if value is None:
            continue
        text = str(value).strip()
        if text:
            return text
    return "unknown"


def _display_path(path: Path) -> str:
    return path.as_posix()


def _present_bool(value: bool) -> str:
    return "yes" if value else "no"


def _error(code: str, message: str, path: str | None = None) -> ValidationIssue:
    return ValidationIssue(code=code, message=message, severity="error", path=path)


def _warning(code: str, message: str, path: str | None = None) -> ValidationIssue:
    return ValidationIssue(code=code, message=message, severity="warning", path=path)


if __name__ == "__main__":
    raise SystemExit(main())