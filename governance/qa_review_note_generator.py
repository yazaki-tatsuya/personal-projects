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
class QAReviewNoteArtifacts:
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


@dataclass(frozen=True)
class QAReviewNoteGenerationResult:
    output_path: Path
    content: str | None
    errors: list[ValidationIssue]
    warnings: list[ValidationIssue]


def load_qa_review_note_artifacts(input_dir: Path) -> tuple[QAReviewNoteArtifacts | None, ValidationResult]:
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

    artifacts = QAReviewNoteArtifacts(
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
    )
    return artifacts, ValidationResult(errors=errors, warnings=warnings)


def validate_qa_review_note_inputs(artifacts: QAReviewNoteArtifacts) -> ValidationResult:
    errors: list[ValidationIssue] = []
    warnings: list[ValidationIssue] = []

    forbidden_targets = {
        path: _artifact_text_for_detection(record)
        for path, record in artifacts.records.items()
        if record.reviewed
    }
    for path, content in forbidden_targets.items():
        errors.extend(_detect_forbidden_content(content, path))

    qa_status = _collect_statuses(artifacts)["qa_status"]
    if qa_status in {"unknown", "not_run"}:
        warnings.append(
            _warning(
                "qa_status_needs_human_review",
                f"QA status remains {qa_status}; Human PM review is required.",
                "qa_result.json",
            )
        )

    if not _artifact_present(artifacts, "test_result.txt"):
        warnings.append(
            _warning(
                "test_result_missing",
                "test_result.txt was not found. Test evidence remains missing/unknown.",
                "test_result.txt",
            )
        )
    if not _artifact_present(artifacts, "git_diff.patch"):
        warnings.append(
            _warning(
                "git_diff_missing",
                "git_diff.patch was not found. Artifact scope and coverage remain unknown.",
                "git_diff.patch",
            )
        )
    if not _artifact_present(artifacts, "human_summary.md"):
        warnings.append(
            _warning(
                "human_summary_missing",
                "human_summary.md was not found. Summary consistency remains unknown.",
                "human_summary.md",
            )
        )

    return ValidationResult(errors=errors, warnings=warnings)


def render_qa_review_note(
    artifacts: QAReviewNoteArtifacts, warnings: list[ValidationIssue] | None = None
) -> str:
    warning_list = warnings or []
    statuses = _collect_statuses(artifacts)
    test_evidence = _extract_test_evidence(artifacts)
    scope_review = _extract_scope_review(artifacts)
    summary_review = _extract_summary_review(artifacts, statuses["qa_status"], scope_review["classification"])
    risks = _build_risk_summary(statuses, test_evidence, scope_review, summary_review)
    candidate = _determine_qa_decision_candidate(statuses, test_evidence)
    escalation_points = _build_escalation_points(artifacts, statuses, test_evidence, scope_review, summary_review)
    attention_points = _build_human_pm_attention(statuses, test_evidence, scope_review, summary_review, warning_list)

    runtime = artifacts.runtime or {}
    run_id = _first_non_empty(
        runtime.get("run_id") if isinstance(runtime, dict) else None,
        _find_candidate_value(artifacts.evidence or {}, ["run_id"]),
        "unknown",
    )
    task_id = _first_non_empty(
        runtime.get("task_id") if isinstance(runtime, dict) else None,
        _find_candidate_value(artifacts.evidence or {}, ["task_id", "task"]),
        "unknown",
    )

    lines = [
        "# QA Review Note",
        "",
        "## Header",
        "",
        f"- Run ID: `{run_id}`",
        f"- Task ID: `{task_id}`",
        "- Generated by: QA review note generator",
        "- Note status: ready_for_human_review",
        "- Formal approval: not_generated",
        "- Human PM final authority: required",
        "",
        "## 1. Executive Summary",
        "",
        f"- QA status: `{statuses['qa_status']}`",
        f"- Main finding: {_build_main_finding(statuses, test_evidence, scope_review)}",
        f"- Main risk: {_build_main_risk(risks)}",
        f"- QA decision candidate: `{candidate}`",
        f"- Human PM attention: {attention_points[0] if attention_points else 'Confirm remaining unknowns, warnings, and governance boundaries.'}",
        "- QA pass is not approval.",
        "- Test pass is not approval.",
        "- Human PM final authority remains required.",
    ]
    if warning_list:
        lines.append(f"- Open warnings: {len(warning_list)}")
    lines.extend(
        [
            "",
            "## 2. QA Status",
            "",
            f"- QA status: `{statuses['qa_status']}`",
            f"- Policy status: `{statuses['policy_status']}`",
            f"- Approval status: `{statuses['approval_status']}`",
            f"- QA source: `{statuses['qa_source']}`",
            f"- QA summary excerpt: {statuses['qa_excerpt']}",
            "- QA pass is not approval.",
            "- Test pass is not approval.",
            "- Human PM final authority remains required.",
            "",
            "## 3. Test Evidence",
            "",
            f"- Test evidence artifact: {'present' if test_evidence['present'] else 'missing'}",
            f"- Test evidence status: `{test_evidence['status']}`",
            f"- Test summary: {test_evidence['summary']}",
            f"- Test excerpt: {test_evidence['excerpt']}",
            f"- Coverage: {test_evidence['coverage']}",
            "- Long raw output is not copied; only a short excerpt is shown when available.",
            "- Test pass is not approval.",
            "",
            "## 4. Artifact Scope Review",
            "",
            f"- git_diff.patch: {'present' if scope_review['present'] else 'missing'}",
            f"- Scope classification: `{scope_review['classification']}`",
            f"- Changed files summary: {scope_review['changed_files_summary']}",
            f"- Scope note: {scope_review['note']}",
            "- Detailed scope judgment remains a Human PM review item.",
            "",
            "## 5. Summary Consistency Review",
            "",
            f"- human_summary.md: {'present' if summary_review['present'] else 'missing'}",
            f"- Consistency status: `{summary_review['status']}`",
            f"- Notes: {summary_review['note']}",
            "- This generator does not automatically guarantee full semantic consistency.",
            "",
            "## 6. Risk Summary",
            "",
            "| Risk Category | Level | Evidence | Recommended Handling |",
            "| --- | --- | --- | --- |",
        ]
    )
    for category, detail in risks.items():
        lines.append(
            f"| `{category}` | {detail['level']} | {detail['evidence']} | {detail['handling']} |"
        )
    lines.extend(
        [
            "",
            "## 7. Escalation Points",
            "",
            "| Escalation Point | Present | Evidence | Required Action |",
            "| --- | --- | --- | --- |",
        ]
    )
    for point in escalation_points:
        lines.append(
            f"| {point['name']} | {point['present']} | {point['evidence']} | {point['action']} |"
        )
    lines.extend(
        [
            "",
            "## 8. QA Decision Candidate",
            "",
            f"- Candidate: `{candidate}`",
            f"- Reason: {_decision_reason(candidate, statuses, test_evidence)}",
            "- QA decision candidate is not Formal Approval.",
            "- Human PM may adopt, revise, defer, or reject this candidate.",
            "- QA pass / test pass is not approval.",
            "",
            "## 9. Human PM Attention",
            "",
        ]
    )
    lines.extend(f"- {item}" for item in attention_points)
    lines.extend(
        [
            "",
            "## 10. Source Artifacts",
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


def write_qa_review_note(output_path: Path, content: str) -> ValidationResult:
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


def generate_qa_review_note(input_dir: Path, output_path: Path) -> QAReviewNoteGenerationResult:
    artifacts, load_validation = load_qa_review_note_artifacts(input_dir)
    errors = list(load_validation.errors)
    warnings = list(load_validation.warnings)

    if artifacts is None:
        return QAReviewNoteGenerationResult(
            output_path=Path(output_path),
            content=None,
            errors=errors,
            warnings=warnings,
        )

    validation = validate_qa_review_note_inputs(artifacts)
    errors.extend(validation.errors)
    warnings.extend(validation.warnings)
    if errors:
        return QAReviewNoteGenerationResult(
            output_path=Path(output_path),
            content=None,
            errors=errors,
            warnings=warnings,
        )

    content = render_qa_review_note(artifacts, warnings=warnings)
    write_validation = write_qa_review_note(output_path, content)
    errors.extend(write_validation.errors)
    warnings.extend(write_validation.warnings)
    if errors:
        return QAReviewNoteGenerationResult(
            output_path=Path(output_path),
            content=None,
            errors=errors,
            warnings=warnings,
        )

    return QAReviewNoteGenerationResult(
        output_path=Path(output_path),
        content=content,
        errors=errors,
        warnings=warnings,
    )


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m governance.qa_review_note_generator",
        description="Generate a QA review note draft from a governance output directory.",
    )
    parser.add_argument("--input", required=True, help="Path to the governance artifacts directory")
    parser.add_argument("--output", required=True, help="Path to the generated qa_review_note.md file")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    input_dir = Path(args.input)
    output_path = Path(args.output)
    result = generate_qa_review_note(input_dir=input_dir, output_path=output_path)

    if result.errors:
        print("QA review note generation failed.", file=sys.stderr)
        print(f"Errors: {len(result.errors)}", file=sys.stderr)
        for issue in result.errors:
            print(f"- {issue.code}: {issue.message}", file=sys.stderr)
        return 1

    print("QA review note generated.")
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


def _collect_statuses(artifacts: QAReviewNoteArtifacts) -> dict[str, str]:
    qa_value = _find_candidate_value(artifacts.qa_result or {}, ["qa_status", "status", "result", "summary"])
    policy_value = _find_candidate_value(
        artifacts.policy_decision or {}, ["policy_decision", "decision", "status", "summary"]
    )
    approval_value = _find_candidate_value(
        artifacts.approval or {}, ["approval_status", "status", "decision", "summary"]
    )
    return {
        "qa_status": _normalize_qa_status(qa_value),
        "policy_status": _normalize_policy_status(policy_value),
        "approval_status": _normalize_approval_status(approval_value),
        "qa_source": "qa_result.json" if artifacts.qa_result is not None else "missing",
        "qa_excerpt": _excerpt(qa_value or "unknown"),
    }


def _extract_test_evidence(artifacts: QAReviewNoteArtifacts) -> dict[str, Any]:
    text = artifacts.test_result_text
    if text is None:
        return {
            "present": False,
            "status": "missing",
            "summary": "missing",
            "excerpt": "missing",
            "coverage": "unknown",
            "passed": None,
            "failed": None,
            "skipped": None,
        }

    passed = _extract_count(text, "passed")
    failed = _extract_count(text, "failed")
    skipped = _extract_count(text, "skipped")
    summary_line = _extract_pytest_summary_line(text)
    coverage = _extract_coverage(text)

    if failed not in (None, 0) or re.search(r"(?i)\b(failed|failure|error)\b", text):
        status = "failed"
    elif passed not in (None, 0) or re.search(r"(?i)\bpassed\b", text):
        status = "passed"
    else:
        status = "unknown"

    return {
        "present": True,
        "status": status,
        "summary": summary_line or "unknown",
        "excerpt": _excerpt(summary_line or text.strip().splitlines()[0] if text.strip() else "unknown"),
        "coverage": coverage,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
    }


def _extract_scope_review(artifacts: QAReviewNoteArtifacts) -> dict[str, str | bool]:
    text = artifacts.git_diff_text
    if text is None:
        return {
            "present": False,
            "classification": "unknown",
            "changed_files_summary": "unknown",
            "note": "git_diff.patch is missing, so artifact scope remains unknown.",
        }

    file_paths = re.findall(r"(?m)^\+\+\+ b/(.+)$", text)
    if not file_paths:
        file_paths = re.findall(r"(?m)^diff --git a/(.+?) b/(.+)$", text)
        normalized = []
        for left, right in file_paths:
            normalized.append(right or left)
        file_paths = normalized

    unique_paths = sorted({path.strip() for path in file_paths if path.strip() and path.strip() != "/dev/null"})
    classification = "unknown"
    if unique_paths:
        if all(path.endswith(".md") or path.startswith("docs/") for path in unique_paths):
            classification = "docs_only"
        elif all(path.startswith("tests/") for path in unique_paths):
            classification = "tests_only"
        else:
            classification = "implementation_change"

    summary = ", ".join(f"`{path}`" for path in unique_paths[:3]) if unique_paths else "diff present"
    if len(unique_paths) > 3:
        summary = f"{summary} and {len(unique_paths) - 3} more"

    return {
        "present": True,
        "classification": classification,
        "changed_files_summary": summary,
        "note": "Diff artifact is present, but final scope interpretation still requires Human PM review.",
    }


def _extract_summary_review(
    artifacts: QAReviewNoteArtifacts, qa_status: str, scope_classification: str
) -> dict[str, str | bool]:
    text = artifacts.human_summary_text
    if text is None:
        return {
            "present": False,
            "status": "unknown",
            "note": "human_summary.md is missing, so summary consistency cannot be checked.",
        }

    lower = text.lower()
    inconsistency_notes: list[str] = []
    if qa_status == "failed" and "pass" in lower:
        inconsistency_notes.append("summary wording may conflict with failed QA status")
    if qa_status == "passed" and "fail" in lower:
        inconsistency_notes.append("summary wording may conflict with passed QA status")
    if "docs-only" in lower and scope_classification == "implementation_change":
        inconsistency_notes.append("summary says docs-only while diff suggests implementation change")
    if "formal approval" in lower or "approved" in lower:
        inconsistency_notes.append("summary should be checked for approval-boundary confusion")

    if inconsistency_notes:
        return {
            "present": True,
            "status": "needs_human_check",
            "note": "; ".join(inconsistency_notes),
        }

    return {
        "present": True,
        "status": "needs_human_check",
        "note": "human_summary.md is present, but complete semantic consistency is not automatically verified.",
    }


def _build_risk_summary(
    statuses: dict[str, str],
    test_evidence: dict[str, Any],
    scope_review: dict[str, str | bool],
    summary_review: dict[str, str | bool],
) -> dict[str, dict[str, str]]:
    qa_status = statuses["qa_status"]
    policy_status = statuses["policy_status"]
    approval_status = statuses["approval_status"]

    if qa_status == "failed":
        qa_risk = "high"
    elif qa_status == "passed":
        qa_risk = "low"
    else:
        qa_risk = "unknown"

    test_status = str(test_evidence["status"])
    if test_status == "failed":
        test_evidence_risk = "high"
    elif test_status == "passed":
        test_evidence_risk = "low"
    else:
        test_evidence_risk = "unknown"

    if not bool(scope_review["present"]):
        artifact_scope_risk = "unknown"
    elif scope_review["classification"] == "implementation_change":
        artifact_scope_risk = "medium"
    elif scope_review["classification"] in {"docs_only", "tests_only"}:
        artifact_scope_risk = "low"
    else:
        artifact_scope_risk = "unknown"

    if not bool(summary_review["present"]):
        summary_consistency_risk = "unknown"
    elif "conflict" in str(summary_review["note"]):
        summary_consistency_risk = "high"
    else:
        summary_consistency_risk = "medium"

    if policy_status == "fail":
        policy_risk = "high"
    elif policy_status in {"warn", "requires_human_review"}:
        policy_risk = "medium"
    elif policy_status == "pass":
        policy_risk = "low"
    else:
        policy_risk = "unknown"

    if approval_status == "approved":
        approval_boundary_risk = "high"
    elif approval_status == "denied":
        approval_boundary_risk = "medium"
    elif approval_status == "not_requested":
        approval_boundary_risk = "low"
    else:
        approval_boundary_risk = "unknown"

    has_unknown = str(test_evidence["coverage"]) == "unknown" or any(
        level == "unknown"
        for level in (
            qa_risk,
            test_evidence_risk,
            artifact_scope_risk,
            summary_consistency_risk,
            policy_risk,
            approval_boundary_risk,
        )
    )
    unknown_risk = "unknown" if has_unknown else "low"

    return {
        "qa_risk": {
            "level": qa_risk,
            "evidence": f"QA status `{qa_status}` from {statuses['qa_source']}",
            "handling": "QA failed should block progression to QA OK; unknown/not_run must stay visible for Human PM.",
        },
        "test_evidence_risk": {
            "level": test_evidence_risk,
            "evidence": f"test_result.txt status `{test_status}` and summary `{test_evidence['summary']}`",
            "handling": "Do not treat missing or unknown test evidence as low risk.",
        },
        "artifact_scope_risk": {
            "level": artifact_scope_risk,
            "evidence": f"git_diff.patch classification `{scope_review['classification']}`",
            "handling": "Keep scope uncertainty explicit and review changed files with Human PM.",
        },
        "summary_consistency_risk": {
            "level": summary_consistency_risk,
            "evidence": str(summary_review["note"]),
            "handling": "Do not assume human_summary.md is fully consistent without Human PM review.",
        },
        "policy_risk": {
            "level": policy_risk,
            "evidence": f"Policy status `{policy_status}` from policy_decision.json",
            "handling": "Policy pass is not approval; warning/fail/requires_human_review stays visible.",
        },
        "approval_boundary_risk": {
            "level": approval_boundary_risk,
            "evidence": f"Approval status `{approval_status}` from approval.json",
            "handling": "Approved state must not be treated as generator-issued Formal Approval.",
        },
        "unknown_risk": {
            "level": unknown_risk,
            "evidence": "Cross-artifact unknowns, missing evidence, and boundary checks",
            "handling": "Unknown must not be rounded down to low.",
        },
    }


def _determine_qa_decision_candidate(statuses: dict[str, str], test_evidence: dict[str, Any]) -> str:
    if statuses["policy_status"] == "fail":
        return "qa_blocked_candidate"
    if statuses["approval_status"] == "approved":
        return "qa_blocked_candidate"
    if statuses["qa_status"] == "failed" or test_evidence["status"] == "failed":
        return "qa_needs_fix_candidate"
    if statuses["qa_status"] in {"unknown", "not_run"}:
        return "qa_unknown_candidate"
    if statuses["qa_status"] == "passed":
        return "qa_ok_candidate"
    return "qa_unknown_candidate"


def _build_escalation_points(
    artifacts: QAReviewNoteArtifacts,
    statuses: dict[str, str],
    test_evidence: dict[str, Any],
    scope_review: dict[str, str | bool],
    summary_review: dict[str, str | bool],
) -> list[dict[str, str]]:
    return [
        {
            "name": "QA failed",
            "present": _present_bool(statuses["qa_status"] == "failed"),
            "evidence": "qa_result.json",
            "action": "Treat as qa_needs_fix_candidate and return to Human PM for repair judgment.",
        },
        {
            "name": "QA not_run / unknown",
            "present": _present_bool(statuses["qa_status"] in {"not_run", "unknown"}),
            "evidence": "qa_result.json",
            "action": "Do not soften unknown QA state; Human PM should decide whether to defer or request more evidence.",
        },
        {
            "name": "test_result.txt missing",
            "present": _present_bool(not test_evidence["present"]),
            "evidence": "test_result.txt",
            "action": "Confirm whether missing raw test evidence is acceptable before moving on.",
        },
        {
            "name": "git_diff.patch missing",
            "present": _present_bool(not bool(scope_review["present"])),
            "evidence": "git_diff.patch",
            "action": "Treat artifact scope as unknown and keep Human PM review active.",
        },
        {
            "name": "coverage unknown",
            "present": _present_bool(str(test_evidence["coverage"]) == "unknown"),
            "evidence": "test_result.txt / git_diff.patch",
            "action": "Do not interpret unknown coverage as low risk.",
        },
        {
            "name": "human_summary.md missing",
            "present": _present_bool(not bool(summary_review["present"])),
            "evidence": "human_summary.md",
            "action": "Summary consistency remains unknown until Human PM reviews other evidence directly.",
        },
        {
            "name": "summary consistency not automatically verified",
            "present": "yes",
            "evidence": "human_summary.md / qa_result.json / git_diff.patch",
            "action": "Do not over-trust summary wording without Human PM review.",
        },
        {
            "name": "policy warning / fail / requires_human_review",
            "present": _present_bool(statuses["policy_status"] in {"warn", "fail", "requires_human_review"}),
            "evidence": "policy_decision.json",
            "action": "Keep policy status separate from approval and confirm safe handling with Human PM.",
        },
        {
            "name": "approval status approved",
            "present": _present_bool(statuses["approval_status"] == "approved"),
            "evidence": "approval.json",
            "action": "Treat approved state as a Human PM confirmation item, not a generator-issued Formal Approval.",
        },
        {
            "name": "artifact parse error",
            "present": "no",
            "evidence": "Loaded artifact validation",
            "action": "Generation stops before writing when parse errors are detected.",
        },
        {
            "name": "forbidden content疑い",
            "present": "no",
            "evidence": "Forbidden content validation",
            "action": "Generation stops before writing when raw prompt/secret-like content is detected.",
        },
        {
            "name": ".env / secret / token混入疑い",
            "present": "no",
            "evidence": "Forbidden content validation",
            "action": "Generation stops before writing when sensitive material is detected.",
        },
    ]


def _build_human_pm_attention(
    statuses: dict[str, str],
    test_evidence: dict[str, Any],
    scope_review: dict[str, str | bool],
    summary_review: dict[str, str | bool],
    warnings: list[ValidationIssue],
) -> list[str]:
    items = [
        f"Confirm that QA pass is not being confused with approval (current QA status: `{statuses['qa_status']}`).",
        f"Confirm whether `test_result.txt` is {'present' if test_evidence['present'] else 'missing' } and whether that is acceptable.",
        f"Confirm whether `git_diff.patch` is {'present' if scope_review['present'] else 'missing'} before relying on scope assumptions.",
        f"Coverage unknown: {'yes' if str(test_evidence['coverage']) == 'unknown' else 'no'}.",
        f"Policy status: `{statuses['policy_status']}`.",
        f"Approval status: `{statuses['approval_status']}`.",
        f"Unknown or warning items remain: {'yes' if warnings or statuses['qa_status'] in {'unknown', 'not_run'} else 'no'}.",
        "Before moving to the next task, Human PM should decide whether the current evidence is sufficient, whether fixes are needed, and whether review should be deferred.",
        "This note is not Formal Approval, not a finalized review_result, and not a next_cline_prompt.md / next_cline_prompt_draft.md.",
    ]
    if not summary_review["present"]:
        items.append("human_summary.md is missing, so summary consistency must be checked manually.")
    return items


def _build_main_finding(
    statuses: dict[str, str], test_evidence: dict[str, Any], scope_review: dict[str, str | bool]
) -> str:
    if statuses["qa_status"] == "failed":
        return "QA status indicates failure, so QA review remains in a fix-needed state."
    if statuses["qa_status"] in {"unknown", "not_run"}:
        return "QA status is incomplete, so Human PM must review missing or unknown QA evidence."
    if not test_evidence["present"] or not scope_review["present"]:
        return "QA passed or appears stable, but supporting evidence remains partially missing."
    return "Available QA artifacts indicate a pass-like state, with boundaries and residual risks still visible for Human PM."


def _build_main_risk(risks: dict[str, dict[str, str]]) -> str:
    for category in (
        "qa_risk",
        "policy_risk",
        "approval_boundary_risk",
        "test_evidence_risk",
        "artifact_scope_risk",
        "summary_consistency_risk",
        "unknown_risk",
    ):
        if risks[category]["level"] in {"high", "unknown", "medium"}:
            return f"{category}={risks[category]['level']} ({risks[category]['evidence']})"
    return "No immediate non-low risk was derived, but Human PM review remains required."


def _decision_reason(candidate: str, statuses: dict[str, str], test_evidence: dict[str, Any]) -> str:
    if candidate == "qa_blocked_candidate":
        if statuses["policy_status"] == "fail":
            return "policy_decision.json indicates fail, so QA decision remains blocked pending Human PM review."
        return "approval.json includes approved, which must be treated as a Human PM boundary check rather than automatic approval."
    if candidate == "qa_needs_fix_candidate":
        return "QA or test evidence indicates failure and should return to a fix-oriented loop."
    if candidate == "qa_unknown_candidate":
        return "QA status or supporting evidence remains unknown/not_run, so confidence is insufficient for QA OK."
    return "QA is passed and there is no policy fail or approval-approved blocker, but Human PM still makes the final decision."


def _artifact_present(artifacts: QAReviewNoteArtifacts, relative_path: str) -> bool:
    record = artifacts.records.get(relative_path)
    return bool(record and record.present)


def _extract_count(text: str, label: str) -> int | None:
    match = re.search(rf"(?i)\b(\d+)\s+{re.escape(label)}\b", text)
    if match:
        return int(match.group(1))
    return None


def _extract_pytest_summary_line(text: str) -> str | None:
    for line in text.splitlines():
        if re.search(r"(?i)\bpassed\b|\bfailed\b|\bskipped\b", line):
            cleaned = line.strip().strip("=").strip()
            if cleaned:
                return cleaned
    return None


def _extract_coverage(text: str) -> str:
    coverage_patterns = [
        re.compile(r"(?im)\bcoverage\b[^\n]*?([0-9]+(?:\.[0-9]+)?%)"),
        re.compile(r"(?im)^TOTAL\s+\d+\s+\d+\s+([0-9]+%)$"),
    ]
    for pattern in coverage_patterns:
        match = pattern.search(text)
        if match:
            return match.group(1)
    return "unknown"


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
    if "not_run" in normalized or "not run" in normalized or "not-run" in normalized:
        return "not_run"
    if "fail" in normalized or "failure" in normalized:
        return "failed"
    if "pass" in normalized or "success" in normalized:
        return "passed"
    return "unknown"


def _normalize_policy_status(value: str | None) -> str:
    normalized = _normalize_text(value)
    if normalized is None:
        return "unknown"
    if "requires_human_review" in normalized or "human review" in normalized:
        return "requires_human_review"
    if "fail" in normalized or "forbid" in normalized or normalized == "stop":
        return "fail"
    if "warn" in normalized:
        return "warn"
    if "pass" in normalized:
        return "pass"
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
    normalized = str(value).strip().lower()
    return normalized or None


def _excerpt(text: str, limit: int = 120) -> str:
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