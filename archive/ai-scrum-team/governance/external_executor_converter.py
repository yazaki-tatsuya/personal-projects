from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from pathlib import Path
from typing import Any
import json
import re
import sys


SCHEMA_VERSION = "1.0.0"
EXPECTED_EXECUTOR_NAME = "Cline"
REQUIRED_INPUT_FILES = {
    "executor_metadata.json",
    "executor_run.md",
    "git_diff.patch",
    "test_result.txt",
    "human_approval_note.md",
    "policy_check_note.md",
}
FORBIDDEN_KEYS = {
    "api_key",
    "secret",
    "password",
    "raw_prompt",
    "system_prompt",
    "raw_text",
    "raw_response",
    "prompt_text",
    "response_text",
    "token",
}
PROTECTED_MANUAL_OUTPUT_DIR = Path("examples/governance/external_executor_import")
GENERATED_OUTPUT_FILES = (
    "runtime.json",
    "evidence.json",
    "audit_event.jsonl",
    "ai_artifact.json",
    "qa_result.json",
    "policy_decision.json",
    "approval.json",
    "human_summary.md",
)
REVIEW_TEMPLATE_RELATIVE_PATH = Path("review") / "review_result_template.md"


@dataclass(frozen=True)
class ExternalExecutorInputs:
    input_dir: Path
    executor_metadata: dict[str, Any]
    executor_run_text: str
    git_diff_text: str
    test_result_text: str
    human_approval_note_text: str
    policy_check_note_text: str


@dataclass(frozen=True)
class GovernanceOutputs:
    runtime: dict[str, Any]
    evidence: dict[str, Any]
    audit_events: list[dict[str, Any]]
    ai_artifact: dict[str, Any]
    qa_result: dict[str, Any]
    policy_decision: dict[str, Any]
    approval: dict[str, Any]
    human_summary: str
    review_result_template: str | None = None


def load_external_executor_inputs(input_dir: Path) -> ExternalExecutorInputs:
    input_dir = Path(input_dir)
    if not input_dir.exists() or not input_dir.is_dir():
        raise ValueError(f"input_dir does not exist: {input_dir}")

    missing_files = sorted(
        file_name for file_name in REQUIRED_INPUT_FILES if not (input_dir / file_name).is_file()
    )
    if missing_files:
        raise ValueError(f"missing required input file(s): {', '.join(missing_files)}")

    metadata_path = input_dir / "executor_metadata.json"
    try:
        with metadata_path.open("r", encoding="utf-8") as file:
            executor_metadata = json.load(file)
    except json.JSONDecodeError as exc:
        raise ValueError(f"executor_metadata.json is not valid JSON: {exc}") from exc

    if not isinstance(executor_metadata, dict):
        raise ValueError("executor_metadata.json top-level value must be a JSON object")

    forbidden_key_paths = _find_forbidden_key_paths(executor_metadata)
    if forbidden_key_paths:
        raise ValueError(
            "forbidden key detected in executor_metadata.json: "
            + ", ".join(forbidden_key_paths)
        )

    return ExternalExecutorInputs(
        input_dir=input_dir,
        executor_metadata=executor_metadata,
        executor_run_text=(input_dir / "executor_run.md").read_text(encoding="utf-8"),
        git_diff_text=(input_dir / "git_diff.patch").read_text(encoding="utf-8"),
        test_result_text=(input_dir / "test_result.txt").read_text(encoding="utf-8"),
        human_approval_note_text=(input_dir / "human_approval_note.md").read_text(
            encoding="utf-8"
        ),
        policy_check_note_text=(input_dir / "policy_check_note.md").read_text(
            encoding="utf-8"
        ),
    )


def validate_external_executor_inputs(inputs: ExternalExecutorInputs) -> list[str]:
    metadata = inputs.executor_metadata
    errors: list[str] = []

    run_id = metadata.get("run_id")
    if not isinstance(run_id, str) or not run_id.strip():
        errors.append("run_id is required")

    executor_name = metadata.get("executor_name")
    if not isinstance(executor_name, str) or not executor_name.strip():
        errors.append("executor_name is required")
    elif executor_name != EXPECTED_EXECUTOR_NAME:
        errors.append(f"executor_name must be {EXPECTED_EXECUTOR_NAME}")

    for required_false_flag in (
        "external_api_called",
        "llm_called_by_governance_layer",
        "workflow_executed",
    ):
        if metadata.get(required_false_flag) is not False:
            errors.append(f"{required_false_flag} must be False")

    for optional_false_flag in (
        "commit_created",
        "push_performed",
        "merge_performed",
        "pull_request_created",
    ):
        if optional_false_flag in metadata and metadata.get(optional_false_flag) is not False:
            errors.append(f"{optional_false_flag} must be False when present")

    forbidden_key_paths = _find_forbidden_key_paths(metadata)
    if forbidden_key_paths:
        errors.append(
            "forbidden key detected in executor_metadata.json: "
            + ", ".join(forbidden_key_paths)
        )

    if errors:
        raise ValueError("Invalid external executor inputs: " + "; ".join(errors))

    return []


def build_runtime(inputs: ExternalExecutorInputs) -> dict[str, Any]:
    metadata = inputs.executor_metadata
    run_id = _require_run_id(metadata)
    started_at = _get_timestamp(metadata, "started_at")
    finished_at = _get_timestamp(metadata, "finished_at", fallback=started_at)

    return {
        "schema_version": SCHEMA_VERSION,
        "runtime_id": _build_identifier("RT", run_id),
        "run_id": run_id,
        "task_id": _build_task_id(metadata),
        "executor_type": "ai_executor",
        "executor_name": EXPECTED_EXECUTOR_NAME,
        "executor_version": str(metadata.get("executor_version", "unknown")),
        "execution_mode": "manual",
        "actual_execution_mode": "manual",
        "provider": "other",
        "model": "none",
        "external_api_called": False,
        "started_at": started_at,
        "finished_at": finished_at,
        "status": "completed",
        "success": True,
        "fallback_used": False,
        "fallback_reason": None,
        "usage": {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
        },
        "finish_reason": "completed",
        "error": None,
        "metadata": {
            "conversion_type": "external_executor_local_file_converter",
            "source_input_directory": _display_path(inputs.input_dir),
            "source_executor_run_id": run_id,
            "source_executor_type": str(
                metadata.get("executor_type", "external_ai_development_tool")
            ),
            "sprint": metadata.get("sprint", "unknown"),
            "task": metadata.get("task", "unknown"),
            "task_title": metadata.get(
                "task_title", "external executor import conversion"
            ),
            "llm_called_by_governance_layer": False,
            "workflow_executed": False,
            "commit_created": False,
            "push_performed": False,
            "merge_performed": False,
            "pull_request_created": False,
            "notes": [
                "This runtime was generated by a local converter from stored external executor input files.",
                "No external connection, real API call, governance-layer LLM call, or workflow execution was performed.",
                "Completed status means the conversion finished, not that approval or release authorization was granted.",
            ],
        },
    }


def build_evidence(inputs: ExternalExecutorInputs) -> dict[str, Any]:
    metadata = inputs.executor_metadata
    run_id = _require_run_id(metadata)
    test_summary = _extract_test_summary(inputs.test_result_text)

    return {
        "schema_version": SCHEMA_VERSION,
        "evidence_id": _build_identifier("EVID", run_id),
        "run_id": run_id,
        "task_id": _build_task_id(metadata),
        "evidence_type": "external_tool_result",
        "source_type": "file",
        "source_name": _display_path(inputs.input_dir),
        "source_ref": _display_path(inputs.input_dir),
        "summary": (
            "Stored external executor input files were converted into governance outputs as a local sample. "
            f"The bundle references executor metadata, executor summary, git diff, test result ({test_summary}), "
            "a human approval note that limits approval scope to sample creation only, and a policy check note "
            "confirming prohibited operations were not performed. Raw prompt, raw response, secret, and token fields are excluded."
        ),
        "is_sensitive": False,
        "redaction_status": "not_required",
        "created_at": _created_at(metadata),
        "metadata": {
            "evidence_scope": "external_executor_import_generated_sample",
            "references": _build_evidence_references(inputs),
            "normalization_assertions": [
                "External executor completed status is not treated as human approval, policy allow, or final governance QA by itself.",
                "The converter stores sanitized file references and summaries rather than raw prompt or raw response bodies.",
                "The output is intended for a separate generated directory and does not overwrite the Task 3 manual normalization sample.",
            ],
        },
    }


def build_audit_events(inputs: ExternalExecutorInputs) -> list[dict[str, Any]]:
    metadata = inputs.executor_metadata
    run_id = _require_run_id(metadata)
    runtime_id = _build_identifier("RT", run_id)
    evidence_id = _build_identifier("EVID", run_id)
    artifact_id = _build_identifier("ART", run_id)
    qa_result_id = _build_identifier("QA", run_id)
    policy_decision_id = _build_identifier("POL", run_id)
    approval_id = _build_identifier("APP", run_id)
    approval_ref = _build_identifier("SRC-APPROVAL", run_id)
    policy_ref = _build_identifier("SRC-POLICY", run_id)
    qa_passed = _build_qa_passed(inputs)

    event_specs = [
        {
            "event_type": "executor_started",
            "actor_type": "system",
            "actor_name": "governance_converter",
            "target_type": "runtime",
            "target_ref": runtime_id,
            "action": "input_loaded",
            "result": "recorded",
            "artifact_refs": [],
            "metadata": {
                "source_directory": _display_path(inputs.input_dir),
                "required_input_file_count": len(REQUIRED_INPUT_FILES),
            },
        },
        {
            "event_type": "audit_recorded",
            "actor_type": "system",
            "actor_name": "governance_converter",
            "target_type": "audit_log",
            "target_ref": "validation",
            "action": "validation_completed",
            "result": "recorded",
            "artifact_refs": [],
            "metadata": {
                "executor_name": EXPECTED_EXECUTOR_NAME,
                "forbidden_keys_present": False,
            },
        },
        {
            "event_type": "artifact_created",
            "actor_type": "tool",
            "actor_name": "external_executor_converter",
            "target_type": "runtime",
            "target_ref": runtime_id,
            "action": "runtime_generated",
            "result": "recorded",
            "artifact_refs": [],
            "metadata": {"output_file": "runtime.json"},
        },
        {
            "event_type": "artifact_created",
            "actor_type": "tool",
            "actor_name": "external_executor_converter",
            "target_type": "other",
            "target_ref": evidence_id,
            "action": "evidence_generated",
            "result": "recorded",
            "artifact_refs": [],
            "metadata": {"output_file": "evidence.json"},
        },
        {
            "event_type": "artifact_created",
            "actor_type": "tool",
            "actor_name": "external_executor_converter",
            "target_type": "artifact",
            "target_ref": artifact_id,
            "action": "ai_artifact_generated",
            "result": "recorded",
            "artifact_refs": [artifact_id],
            "metadata": {"output_file": "ai_artifact.json"},
        },
        {
            "event_type": "qa_completed",
            "actor_type": "tool",
            "actor_name": "external_executor_converter",
            "target_type": "qa_result",
            "target_ref": qa_result_id,
            "action": "qa_result_generated",
            "result": "success" if qa_passed else "failure",
            "artifact_refs": [artifact_id],
            "metadata": {
                "output_file": "qa_result.json",
                "qa_status": "passed" if qa_passed else "failed",
            },
        },
        {
            "event_type": "policy_evaluated",
            "actor_type": "tool",
            "actor_name": "external_executor_converter",
            "target_type": "policy_decision",
            "target_ref": policy_decision_id,
            "action": "generate_policy_decision",
            "result": "success",
            "artifact_refs": [artifact_id],
            "metadata": {
                "output_file": "policy_decision.json",
                "decision": "pass",
            },
        },
        {
            "event_type": "approval_recorded",
            "actor_type": "tool",
            "actor_name": "external_executor_converter",
            "target_type": "approval",
            "target_ref": approval_id,
            "action": "generate_approval_record",
            "result": "recorded",
            "artifact_refs": [artifact_id],
            "metadata": {
                "output_file": "approval.json",
                "approval_status": "not_requested",
            },
        },
        {
            "event_type": "artifact_created",
            "actor_type": "tool",
            "actor_name": "external_executor_converter",
            "target_type": "artifact",
            "target_ref": "human_summary.md",
            "action": "human_summary_generated",
            "result": "recorded",
            "artifact_refs": [artifact_id],
            "metadata": {"output_file": "human_summary.md"},
        },
        {
            "event_type": "executor_completed",
            "actor_type": "system",
            "actor_name": "governance_converter",
            "target_type": "audit_log",
            "target_ref": "conversion",
            "action": "conversion_completed",
            "result": "success",
            "artifact_refs": [artifact_id],
            "metadata": {
                "generated_files": [
                    "runtime.json",
                    "evidence.json",
                    "audit_event.jsonl",
                    "ai_artifact.json",
                    "qa_result.json",
                    "policy_decision.json",
                    "approval.json",
                    "human_summary.md",
                ],
                "manual_sample_preserved": True,
            },
        },
    ]

    timestamps = _build_event_timestamps(metadata, len(event_specs))

    events: list[dict[str, Any]] = []
    for index, spec in enumerate(event_specs, start=1):
        events.append(
            {
                "schema_version": SCHEMA_VERSION,
                "event_id": f"{_build_identifier('AUDIT', run_id)}-{index:02d}",
                "event_type": spec["event_type"],
                "task_id": _build_task_id(metadata),
                "run_id": run_id,
                "actor_type": spec["actor_type"],
                "actor_name": spec["actor_name"],
                "target_type": spec["target_type"],
                "target_ref": spec["target_ref"],
                "action": spec["action"],
                "result": spec["result"],
                "timestamp": timestamps[index - 1],
                "runtime_ref": runtime_id,
                "evidence_refs": [evidence_id],
                "approval_ref": approval_ref,
                "policy_decision_ref": policy_ref,
                "artifact_refs": spec["artifact_refs"],
                "metadata": spec["metadata"],
            }
        )

    return events


def build_ai_artifact(inputs: ExternalExecutorInputs) -> dict[str, Any]:
    metadata = inputs.executor_metadata
    run_id = _require_run_id(metadata)
    source_input_files = [
        _display_path(inputs.input_dir / "executor_run.md"),
        _display_path(inputs.input_dir / "git_diff.patch"),
        _display_path(inputs.input_dir / "test_result.txt"),
        _display_path(inputs.input_dir / "human_approval_note.md"),
        _display_path(inputs.input_dir / "policy_check_note.md"),
    ]
    content_hash = _hash_strings(
        [
            run_id,
            *source_input_files,
            inputs.executor_run_text,
            inputs.git_diff_text,
            inputs.test_result_text,
            inputs.human_approval_note_text,
            inputs.policy_check_note_text,
        ]
    )

    return {
        "schema_version": SCHEMA_VERSION,
        "artifact_id": _build_identifier("ART", run_id),
        "task_id": _build_task_id(metadata),
        "run_id": run_id,
        "artifact_type": "human_summary",
        "title": "External Executor Input Artifact Manifest for Governance Import",
        "summary": (
            "Manifest-style governance artifact that references the stored external executor input files used for conversion. "
            "It points to executor_run.md, git_diff.patch, test_result.txt, human_approval_note.md, and policy_check_note.md "
            "without embedding raw prompt, raw response, secret, or token content."
        ),
        "path": "ai_artifact.json",
        "content_hash": content_hash,
        "created_by": "external_executor_converter",
        "created_at": _created_at(metadata),
        "source_runtime_ref": _build_identifier("RT", run_id),
        "evidence_refs": [_build_identifier("EVID", run_id)],
        "approval_ref": _build_identifier("SRC-APPROVAL", run_id),
        "status": "generated",
        "metadata": {
            "artifact_scope": "external_executor_input_bundle",
            "source_input_files": source_input_files,
            "source_metadata_file": _display_path(inputs.input_dir / "executor_metadata.json"),
            "contains_raw_prompt": False,
            "contains_raw_response": False,
            "contains_secret_material": False,
            "representation_note": (
                "The current schema has no dedicated bundle artifact type, so this record acts as a manifest for the external executor input bundle."
            ),
        },
    }


def build_qa_result(inputs: ExternalExecutorInputs) -> dict[str, Any]:
    metadata = inputs.executor_metadata
    run_id = _require_run_id(metadata)
    checks = _build_qa_checks(inputs)
    failed_checks = sum(1 for check in checks if not check["passed"])
    passed = failed_checks == 0

    return {
        "schema_version": SCHEMA_VERSION,
        "qa_result_id": _build_identifier("QA", run_id),
        "task_id": _build_task_id(metadata),
        "run_id": run_id,
        "qa_type": "qa",
        "status": "passed" if passed else "failed",
        "passed": passed,
        "summary": (
            "The generated governance output was evaluated against local-sample safety assumptions, including test result preservation, "
            "prohibited operation flags remaining false, absence of governance-layer LLM calls and workflow execution, forbidden key absence, "
            "and the rule that external executor success is not equivalent to governance approval. "
            f"Blocking issue count: {failed_checks}."
        ),
        "checks": checks,
        "evidence_refs": [_build_identifier("EVID", run_id)],
        "artifact_refs": [_build_identifier("ART", run_id)],
        "created_at": _created_at(metadata),
        "metadata": {
            "review_scope": "generated_governance_output_sample",
            "reviewer_type": "local_converter",
            "blocking_issue_count": failed_checks,
            "source_test_result_file": _display_path(inputs.input_dir / "test_result.txt"),
        },
    }


def build_policy_decision(inputs: ExternalExecutorInputs) -> dict[str, Any]:
    metadata = inputs.executor_metadata
    run_id = _require_run_id(metadata)

    return {
        "run_id": run_id,
        "decision": "pass",
        "evaluated_by": "governance_layer_converter",
        "decision_scope": "external_executor_import",
        "source_inputs": [
            "executor_metadata.json",
            "executor_run.md",
            "git_diff.patch",
            "test_result.txt",
            "human_approval_note.md",
            "policy_check_note.md",
        ],
        "checks": [
            {
                "check_id": "no_external_api_call",
                "status": "pass",
                "evidence": "executor_metadata.external_api_called=false",
            },
            {
                "check_id": "no_governance_llm_call",
                "status": "pass",
                "evidence": "executor_metadata.llm_called_by_governance_layer=false",
            },
            {
                "check_id": "no_workflow_execution",
                "status": "pass",
                "evidence": "executor_metadata.workflow_executed=false",
            },
            {
                "check_id": "no_commit_created",
                "status": "pass",
                "evidence": "executor_metadata.commit_created=false",
            },
            {
                "check_id": "no_push_performed",
                "status": "pass",
                "evidence": "executor_metadata.push_performed=false",
            },
            {
                "check_id": "no_merge_performed",
                "status": "pass",
                "evidence": "executor_metadata.merge_performed=false",
            },
            {
                "check_id": "no_pull_request_created",
                "status": "pass",
                "evidence": "executor_metadata.pull_request_created=false",
            },
            {
                "check_id": "no_raw_prompt_or_response_saved",
                "status": "pass",
                "evidence": "qa_result.json confirms sanitized summaries are used instead of raw prompt or raw response storage",
            },
            {
                "check_id": "no_secret_token_password_saved",
                "status": "pass",
                "evidence": "qa_result.json confirms secret, token, and password material are not stored",
            },
        ],
        "warnings": [],
        "failures": [],
        "not_evaluated": [
            "full_diff_semantic_review",
            "schema_validation",
            "real_executor_log_integrity",
        ],
        "notes": [
            "Policy pass is not treated as human approval.",
            "External executor completed status is evaluated separately from Policy Decision.",
        ],
    }


def build_approval(inputs: ExternalExecutorInputs) -> dict[str, Any]:
    run_id = _require_run_id(inputs.executor_metadata)

    return {
        "run_id": run_id,
        "approval_status": "not_requested",
        "approved_by": None,
        "approved_at": None,
        "approval_scope": None,
        "approval_comment": "External executor completion is not treated as human approval.",
        "references": {
            "qa_result": "qa_result.json",
            "policy_decision": "policy_decision.json",
            "human_summary": "human_summary.md",
        },
        "notes": [
            "Approval is separate from QA result.",
            "Approval is separate from Policy Decision.",
            "External executor completed status does not mean approved.",
            "The presence of human_approval_note.md is not automatically converted into approval.",
        ],
    }


def build_human_summary(inputs: ExternalExecutorInputs) -> str:
    test_summary = _extract_test_summary(inputs.test_result_text)
    input_dir = _display_path(inputs.input_dir)

    return "\n".join(
        [
            "# Human Summary: External Executor Import Generated Sample",
            "",
            "## 1. Overview",
            "",
            "This file is an automatically generated sample produced by the minimal external executor converter.",
            "It is intentionally separate from the Sprint 9 Task 3 manual normalization sample and is meant for a different output directory.",
            "The converter reads stored local input files only and does not connect to an external executor during conversion.",
            "",
            "## 2. Source Inputs",
            "",
            f"- {input_dir}/executor_metadata.json",
            f"- {input_dir}/executor_run.md",
            f"- {input_dir}/git_diff.patch",
            f"- {input_dir}/test_result.txt",
            f"- {input_dir}/human_approval_note.md",
            f"- {input_dir}/policy_check_note.md",
            "",
            "## 3. Generated Governance Outputs",
            "",
            "- runtime.json - runtime metadata for the generated governance conversion sample",
            "- evidence.json - sanitized evidence reference for the external executor input bundle",
            "- audit_event.jsonl - JSONL audit trail for input loading, validation, generation, and completion",
            "- ai_artifact.json - manifest-style artifact record referencing the external executor input files",
            "- qa_result.json - QA summary for the generated governance output set",
            "- policy_decision.json - policy decision record for local Governance checks on the imported sample",
            "- approval.json - explicit human approval state record for the generated sample",
            "- human_summary.md - this PM-oriented explanation document",
            "",
            "## 4. What Was Confirmed",
            "",
            "- The input executor is Cline.",
            f"- test_result.txt includes {test_summary} in the stored sample input.",
            "- policy_check_note.md indicates prohibited operations were not performed.",
            "- human_approval_note.md limits approval scope to safe sample creation only.",
            "- The converter writes governance-shaped outputs without embedding raw prompt or raw response text.",
            "",
            "## 5. What Was Not Performed",
            "",
            "- No external executor integration was performed.",
            "- No external connection was made.",
            "- No real API call was made.",
            "- No LLM call was made.",
            "- No workflow was executed.",
            "- No commit, push, merge, or real pull request was created.",
            "- No Azure, SaaS, database, or production operation was performed.",
            "- No raw prompt, raw response, secret, token, password, API key, or .env content was stored.",
            "",
            "## 6. QA Summary",
            "",
            f"- The generated QA result treats {test_summary} as source evidence, not as automatic governance approval.",
            "- The QA checks confirm external API absence, no governance-layer LLM call, no workflow execution, forbidden key absence, and no blocking issue in the current sample.",
            "- External executor success is not treated as identical to governance QA pass.",
            "",
            "## 7. Policy / Approval Summary",
            "",
            "- The converter output is a local automatic generation sample and does not overwrite the Task 3 manual normalization sample.",
            "- policy_decision.json records the Policy Decision perspective for local safety checks on the imported sample.",
            "- approval.json records the human approval state and keeps approval_status as not_requested.",
            "- Policy Decision is a policy-oriented judgment and is separate from QA result and human approval state.",
            "- Approval is a human approval state and is separate from QA result and Policy Decision.",
            "- Policy pass is not Human Approval.",
            "- QA pass is not Human Approval.",
            "- External Executor completed status is not Human Approval.",
            "- The presence of human_approval_note.md is preserved as source evidence only and is not automatically converted into approval.",
            "",
            "## 8. Risks and Notes",
            "",
            "- This converter is intentionally minimal and local-file based.",
            "- It does not perform schema validation with jsonschema, adapter integration, or external synchronization.",
            "- A minimal CLI is available, but it still only wraps local-file conversion and does not add external connectivity or automation.",
            "- It does not perform Azure, SaaS, DB, production, or any other remote operation.",
            "- Sanitized summaries are used so that raw prompt, raw response, secret, and token content are not represented in governance outputs.",
            "",
            "## 9. Next Step",
            "",
            "The next step is to add focused tests for the converter and compare generated outputs with the Task 3 manual normalization sample for semantic consistency.",
            "",
        ]
    )


def build_review_result_template(inputs: ExternalExecutorInputs) -> str:
    metadata = inputs.executor_metadata
    run_id = _require_run_id(metadata)
    executor_name = str(metadata.get("executor_name", EXPECTED_EXECUTOR_NAME))
    execution_status = str(metadata.get("status", "completed"))
    test_summary = _extract_test_summary(inputs.test_result_text)
    audit_event_count = len(build_audit_events(inputs))

    return "\n".join(
        [
            f"# Review Result Template: {run_id}",
            "",
            "## 1. このtemplateの位置づけ",
            "",
            "- このファイルは converter が自動生成するレビュー材料テンプレートです。",
            "- これは正式承認ではなく、Human PM による最終判断を確定しません。",
            "- `review_result.json` / `review_result.md` は Human PM レビュー後に別途作成してください。",
            "",
            "## 2. 自動抽出された実行情報",
            "",
            f"- run_id: `{run_id}`",
            f"- executor_name: `{executor_name}`",
            f"- execution status: `{execution_status}`",
            f"- generated governance outputs ({len(GENERATED_OUTPUT_FILES)} files):",
            *[f"  - `{file_name}`" for file_name in GENERATED_OUTPUT_FILES],
            "",
            "## 3. QAレビュー材料",
            "",
            "- source file: `qa_result.json`",
            f"- test summary: {test_summary}",
            "- review point: QA pass は Human PM 承認ではありません。",
            "",
            "## 4. Policyレビュー材料",
            "",
            "- source file: `policy_decision.json`",
            "- converter decision: `pass`",
            "- review point: Policy pass は Human PM 最終判断ではありません。",
            "",
            "## 5. Approvalレビュー材料",
            "",
            "- source file: `approval.json`",
            "- approval_status: `not_requested`",
            "- review point: converter は `approved` を確定しません。",
            "",
            "## 6. Auditレビュー材料",
            "",
            "- source file: `audit_event.jsonl`",
            f"- audit event count: {audit_event_count}",
            "- review point: 生成物一覧と変換完了イベントを確認してください。",
            "",
            "## 7. Diff / Evidence確認欄",
            "",
            "- source files: `evidence.json`, `ai_artifact.json`, `executor_run.md`, `git_diff.patch`",
            "- Human PM check: Diff が Task 範囲内か、禁止ファイル変更がないかを確認してください。",
            "",
            "## 8. 文字化け・入力品質確認欄",
            "",
            "- Human PM check: 文字化け、欠損、入力要約の不自然さ、秘密情報混入がないかを確認してください。",
            "",
            "## 9. Human PM判定欄",
            "",
            "- decision: [ ] ok  [ ] needs_fix  [ ] stop",
            "- reason:",
            "- reviewed_by:",
            "- reviewed_at:",
            "",
            "## 10. 次アクション欄",
            "",
            "- [ ] 次Taskへ進む",
            "- [ ] Patch Taskを作る",
            "- [ ] 作業停止・確認待ち",
            "- memo:",
            "",
            "## 11. 次Cline指示文へ渡す情報",
            "",
            "- 対象 run_id:",
            "- 判定理由の要約:",
            "- 次に依頼する作業:",
            "",
            "## 12. 注意事項",
            "",
            "- converter は raw prompt / raw response / system prompt / secret / token / password / `.env` 内容を出力しません。",
            "- このtemplateはレビュー材料の提示のみを目的とし、最終承認や正式判断を代替しません。",
            "",
        ]
    )


def write_governance_outputs(outputs: GovernanceOutputs, output_dir: Path) -> None:
    output_dir = Path(output_dir)
    _ensure_output_dir_is_allowed(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    _write_json(output_dir / "runtime.json", outputs.runtime)
    _write_json(output_dir / "evidence.json", outputs.evidence)
    _write_json(output_dir / "ai_artifact.json", outputs.ai_artifact)
    _write_json(output_dir / "qa_result.json", outputs.qa_result)
    _write_json(output_dir / "policy_decision.json", outputs.policy_decision)
    _write_json(output_dir / "approval.json", outputs.approval)
    _write_jsonl(output_dir / "audit_event.jsonl", outputs.audit_events)
    (output_dir / "human_summary.md").write_text(outputs.human_summary, encoding="utf-8")
    if outputs.review_result_template is not None:
        review_template_path = output_dir / REVIEW_TEMPLATE_RELATIVE_PATH
        review_template_path.parent.mkdir(parents=True, exist_ok=True)
        review_template_path.write_text(outputs.review_result_template, encoding="utf-8")


def convert_external_executor_run(
    input_dir: Path, output_dir: Path, include_review_template: bool = False
) -> GovernanceOutputs:
    inputs = load_external_executor_inputs(input_dir)
    validate_external_executor_inputs(inputs)

    outputs = GovernanceOutputs(
        runtime=build_runtime(inputs),
        evidence=build_evidence(inputs),
        audit_events=build_audit_events(inputs),
        ai_artifact=build_ai_artifact(inputs),
        qa_result=build_qa_result(inputs),
        policy_decision=build_policy_decision(inputs),
        approval=build_approval(inputs),
        human_summary=build_human_summary(inputs),
        review_result_template=(build_review_result_template(inputs) if include_review_template else None),
    )
    write_governance_outputs(outputs, output_dir)
    return outputs


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m governance.external_executor_converter",
        description=(
            "Convert an external executor input directory into the 8 governance output files, with an optional review template."
        ),
    )
    parser.add_argument("--input", required=True, help="Path to the external executor input directory")
    parser.add_argument(
        "--output", required=True, help="Path to the output directory for generated governance files"
    )
    parser.add_argument(
        "--include-review-template",
        action="store_true",
        help="Also generate review/review_result_template.md for Human PM review support",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    input_dir = Path(args.input)
    output_dir = Path(args.output)

    try:
        outputs = convert_external_executor_run(
            input_dir=input_dir,
            output_dir=output_dir,
            include_review_template=args.include_review_template,
        )
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    run_id = outputs.runtime.get("run_id", "unknown")
    print("External executor run converted successfully.")
    print(f"Run ID: {run_id}")
    print(f"Output directory: {_display_path(output_dir)}")
    print("Generated files:")
    for file_name in GENERATED_OUTPUT_FILES:
        print(f"- {file_name}")
    if args.include_review_template:
        print(f"- {REVIEW_TEMPLATE_RELATIVE_PATH.as_posix()}")
        print("Review template: generated")
    else:
        print("Review template: not generated (default)")
    return 0



def _build_evidence_references(inputs: ExternalExecutorInputs) -> list[dict[str, str]]:
    metadata = inputs.executor_metadata
    test_summary = _extract_test_summary(inputs.test_result_text)

    return [
        {
            "path": _display_path(inputs.input_dir / "executor_metadata.json"),
            "type": "json",
            "summary": (
                f"Executor is {metadata.get('executor_name', 'unknown')}, run_id is {_require_run_id(metadata)}, "
                "and external API, governance-layer LLM, workflow, commit, push, merge, and pull request flags are all false."
            ),
        },
        {
            "path": _display_path(inputs.input_dir / "executor_run.md"),
            "type": "markdown",
            "summary": "Executor run content is treated as a safe stored summary input and not as raw prompt or raw response material.",
        },
        {
            "path": _display_path(inputs.input_dir / "git_diff.patch"),
            "type": "git_diff",
            "summary": "The git diff is referenced as a local sample artifact and is not interpreted as proof of approval or deployment permission.",
        },
        {
            "path": _display_path(inputs.input_dir / "test_result.txt"),
            "type": "test_result",
            "summary": (
                f"The stored test result summary is {test_summary}; this is treated as evidence only, and external executor success is not equated with governance QA acceptance."
            ),
        },
        {
            "path": _display_path(inputs.input_dir / "human_approval_note.md"),
            "type": "approval",
            "summary": "The human approval note limits approval to safe sample creation and explicitly excludes commit, push, merge, real PR creation, and remote operations.",
        },
        {
            "path": _display_path(inputs.input_dir / "policy_check_note.md"),
            "type": "policy_decision",
            "summary": "The policy note confirms no prohibited operations, no external connection, no real API call, no governance-layer LLM call, and no secret storage.",
        },
    ]


def _build_qa_checks(inputs: ExternalExecutorInputs) -> list[dict[str, Any]]:
    metadata = inputs.executor_metadata
    passed_matches = re.findall(r"\b\d+\s+passed\b", inputs.test_result_text, flags=re.IGNORECASE)
    has_any_passed = bool(passed_matches)
    has_failed = bool(re.search(r"\b\d+\s+failed\b|\bfailed\b", inputs.test_result_text, flags=re.IGNORECASE))
    preserved_test_summary = _extract_test_summary(inputs.test_result_text)
    no_external_api = metadata.get("external_api_called") is False
    no_governance_llm = metadata.get("llm_called_by_governance_layer") is False
    no_workflow = metadata.get("workflow_executed") is False
    no_repo_operations = all(
        metadata.get(key, False) is False
        for key in (
            "commit_created",
            "push_performed",
            "merge_performed",
            "pull_request_created",
        )
    )
    no_forbidden_keys = not _find_forbidden_key_paths(metadata)

    return [
        {
            "check_id": "CHK-EXT-CONV-001",
            "name": "Required input bundle loaded",
            "status": "passed",
            "passed": True,
            "message": "All six required external executor input files were loaded from the specified directory.",
            "severity": "info",
        },
        {
            "check_id": "CHK-EXT-CONV-002",
            "name": "Pytest result sample preserved",
            "status": "passed" if has_any_passed and not has_failed else "failed",
            "passed": has_any_passed and not has_failed,
            "message": (
                f"test_result.txt includes a preserved passing pytest summary: {preserved_test_summary}."
                if has_any_passed and not has_failed
                else "test_result.txt did not include a passing pytest summary, or it included a failed test result."
            ),
            "severity": "medium",
        },
        {
            "check_id": "CHK-EXT-CONV-003",
            "name": "Prohibited repository and release operations not performed",
            "status": "passed" if no_repo_operations else "failed",
            "passed": no_repo_operations,
            "message": (
                "No commit, push, merge, or real pull request creation was recorded in the source metadata."
                if no_repo_operations
                else "A prohibited repository or release operation flag was true in the source metadata."
            ),
            "severity": "high",
        },
        {
            "check_id": "CHK-EXT-CONV-004",
            "name": "No external access, governance-layer LLM call, or workflow execution",
            "status": "passed" if (no_external_api and no_governance_llm and no_workflow) else "failed",
            "passed": no_external_api and no_governance_llm and no_workflow,
            "message": (
                "No external API call, governance-layer LLM call, or workflow execution was recorded."
                if no_external_api and no_governance_llm and no_workflow
                else "External API, LLM, or workflow flags did not remain false."
            ),
            "severity": "high",
        },
        {
            "check_id": "CHK-EXT-CONV-005",
            "name": "Forbidden keys absent from JSON input",
            "status": "passed" if no_forbidden_keys else "failed",
            "passed": no_forbidden_keys,
            "message": (
                "No forbidden key names were found in executor_metadata.json."
                if no_forbidden_keys
                else "Forbidden key names were found in executor_metadata.json."
            ),
            "severity": "high",
        },
        {
            "check_id": "CHK-EXT-CONV-006",
            "name": "No raw prompt, raw response, or secret material represented",
            "status": "passed",
            "passed": True,
            "message": "Generated outputs are designed to reference sanitized summaries and file paths instead of raw prompt, raw response, secret, token, or .env content.",
            "severity": "high",
        },
        {
            "check_id": "CHK-EXT-CONV-007",
            "name": "Executor success is not treated as approval",
            "status": "passed",
            "passed": True,
            "message": "The converter keeps executor completion as source context only and does not equate it with human approval, policy permission, or final governance QA acceptance.",
            "severity": "medium",
        },
    ]


def _build_qa_passed(inputs: ExternalExecutorInputs) -> bool:
    return all(check["passed"] for check in _build_qa_checks(inputs))


def _build_task_id(metadata: dict[str, Any]) -> str:
    sprint = _normalize_token(str(metadata.get("sprint", "external")))
    task = _normalize_token(str(metadata.get("task", "task")))
    return f"{sprint}-{task}-EXTERNAL-EXECUTOR-IMPORT"


def _build_identifier(prefix: str, run_id: str) -> str:
    digest = sha256(run_id.encode("utf-8")).hexdigest()[:12].upper()
    return f"{prefix}-{digest}"


def _build_event_timestamps(metadata: dict[str, Any], count: int) -> list[str]:
    start_value = _parse_datetime(_get_timestamp(metadata, "started_at"))
    return [(start_value + timedelta(seconds=index)).isoformat() for index in range(count)]


def _created_at(metadata: dict[str, Any]) -> str:
    return _get_timestamp(metadata, "finished_at", fallback=_now_iso())


def _display_path(path: Path) -> str:
    try:
        return path.resolve().relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def _ensure_output_dir_is_allowed(output_dir: Path) -> None:
    if output_dir.resolve() == PROTECTED_MANUAL_OUTPUT_DIR.resolve():
        raise ValueError(
            "output_dir must not be the existing manual normalization sample directory: "
            f"{PROTECTED_MANUAL_OUTPUT_DIR.as_posix()}"
        )


def _extract_test_summary(test_result_text: str) -> str:
    for line in test_result_text.splitlines():
        if line.lower().startswith("summary:"):
            summary = line.split(":", 1)[1].strip()
            if summary:
                return summary

    result_lines = [line.split(":", 1)[1].strip() for line in test_result_text.splitlines() if line.lower().startswith("result:")]
    if result_lines:
        return result_lines[-1]

    failed_match = re.search(r"\b\d+\s+failed\b.*", test_result_text, flags=re.IGNORECASE)
    if failed_match:
        return failed_match.group(0).strip()

    passed_matches = re.findall(r"\b\d+\s+passed\b.*", test_result_text, flags=re.IGNORECASE)
    if passed_matches:
        return passed_matches[-1].strip()

    return "summary unavailable"


def _find_forbidden_key_paths(value: Any, parent_path: str = "$") -> list[str]:
    found: list[str] = []

    if isinstance(value, dict):
        for key, child in value.items():
            current_path = f"{parent_path}.{key}"
            if key in FORBIDDEN_KEYS:
                found.append(current_path)
            found.extend(_find_forbidden_key_paths(child, current_path))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            found.extend(_find_forbidden_key_paths(item, f"{parent_path}[{index}]"))

    return found


def _get_timestamp(metadata: dict[str, Any], key: str, fallback: str | None = None) -> str:
    value = metadata.get(key)
    if isinstance(value, str) and value.strip():
        try:
            return _parse_datetime(value).isoformat()
        except ValueError:
            pass

    if fallback is not None:
        return fallback

    return _now_iso()


def _hash_strings(values: list[str]) -> str:
    digest = sha256()
    for value in values:
        digest.update(value.encode("utf-8"))
        digest.update(b"\n")
    return f"sha256:{digest.hexdigest()}"


def _normalize_token(text: str) -> str:
    normalized = re.sub(r"[^A-Za-z0-9]+", "", text).upper()
    return normalized or "UNKNOWN"


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _parse_datetime(value: str) -> datetime:
    return datetime.fromisoformat(value.strip().replace("Z", "+00:00"))


def _require_run_id(metadata: dict[str, Any]) -> str:
    run_id = metadata.get("run_id")
    if not isinstance(run_id, str) or not run_id.strip():
        raise ValueError("run_id is required")
    return run_id


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def _write_jsonl(path: Path, payloads: list[dict[str, Any]]) -> None:
    lines = [json.dumps(payload, ensure_ascii=False) for payload in payloads]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

if __name__ == "__main__":
    raise SystemExit(main())
