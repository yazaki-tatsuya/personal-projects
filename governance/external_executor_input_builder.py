from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import json
import re


REQUIRED_FILE_NAMES = (
    "executor_metadata.json",
    "executor_run.md",
    "git_diff.patch",
    "test_result.txt",
    "human_approval_note.md",
    "policy_check_note.md",
)

FORBIDDEN_KEY_PATTERNS = (
    r"\braw_prompt\s*[:=]",
    r"\braw_response\s*[:=]",
    r"\bsystem_prompt\s*[:=]",
    r"\bapi_key\s*[:=]",
    r"\baccess_token\s*[:=]",
    r"\brefresh_token\s*[:=]",
    r"\bOPENAI_API_KEY\s*[:=]",
    r"\bAZURE_OPENAI_API_KEY\s*[:=]",
    r"(?:^|\s|['\"])\.env\s*[:=]",
    r"\bsecret\s*[:=]",
    r"\bpassword\s*[:=]",
)


@dataclass(frozen=True)
class ValidationIssue:
    severity: str
    code: str
    field: str
    message: str


@dataclass(frozen=True)
class ValidationResult:
    warnings: list[ValidationIssue]
    errors: list[ValidationIssue]


@dataclass(frozen=True)
class InputBuildRequest:
    run_id: str
    executor_name: str
    task_title: str
    executor_report: str
    output_dir: Path
    diff_text: str | None = None
    diff_path: Path | None = None
    test_result_text: str | None = None
    test_result_path: Path | None = None
    source_prompt_reference: str | None = None
    previous_next_prompt_path: Path | None = None
    created_at: str | None = None


@dataclass(frozen=True)
class InputBuildResult:
    output_dir: Path
    created_files: list[Path]
    warnings: list[ValidationIssue]
    errors: list[ValidationIssue]


def load_text_from_path(path: Path) -> str:
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError:
        return ""


def validate_input_build_request(request: InputBuildRequest) -> ValidationResult:
    warnings: list[ValidationIssue] = []
    errors: list[ValidationIssue] = []

    output_dir = Path(request.output_dir) if request.output_dir is not None else None

    if not str(request.run_id).strip():
        errors.append(_error("missing_required_field", "run_id is required.", "run_id"))
    if not str(request.executor_name).strip():
        errors.append(_error("missing_required_field", "executor_name is required.", "executor_name"))
    if not str(request.task_title).strip():
        errors.append(_error("missing_required_field", "task_title is required.", "task_title"))
    if not str(request.executor_report).strip():
        errors.append(_error("missing_required_field", "executor_report is required.", "executor_report"))
    if output_dir is None:
        errors.append(_error("missing_required_field", "output_dir is required.", "output_dir"))

    if request.diff_text is not None and request.diff_path is not None:
        errors.append(_error("duplicate_diff_source", "Specify either diff_text or diff_path, not both.", "diff"))
    if request.test_result_text is not None and request.test_result_path is not None:
        errors.append(
            _error(
                "duplicate_test_result_source",
                "Specify either test_result_text or test_result_path, not both.",
                "test_result",
            )
        )

    if request.diff_path is not None and not Path(request.diff_path).is_file():
        errors.append(_error("diff_path_not_found", "diff_path does not exist.", "diff_path"))
    if request.test_result_path is not None and not Path(request.test_result_path).is_file():
        errors.append(_error("test_result_path_not_found", "test_result_path does not exist.", "test_result_path"))

    if request.previous_next_prompt_path is not None and not Path(request.previous_next_prompt_path).exists():
        warnings.append(
            _warning(
                "previous_next_prompt_path_not_found",
                "previous_next_prompt_path does not exist.",
                "previous_next_prompt_path",
            )
        )

    if request.diff_text is None and request.diff_path is None:
        warnings.append(_warning("diff_not_provided", "No diff was provided.", "diff"))
    if request.test_result_text is None and request.test_result_path is None:
        warnings.append(_warning("test_result_not_provided", "No test result was provided.", "test_result"))
    if len(str(request.executor_report).strip()) < 40:
        warnings.append(_warning("executor_report_too_short", "executor_report looks too short.", "executor_report"))
    if not str(request.created_at or "").strip():
        warnings.append(_warning("created_at_missing", "created_at is not specified.", "created_at"))
    if not str(request.source_prompt_reference or "").strip():
        warnings.append(
            _warning(
                "source_prompt_reference_missing",
                "source_prompt_reference is not specified.",
                "source_prompt_reference",
            )
        )

    errors.extend(check_forbidden_content("executor_report", request.executor_report).errors)

    diff_validation_text = _resolve_optional_text(request.diff_text, request.diff_path)
    if diff_validation_text is not None:
        errors.extend(check_forbidden_content("git_diff.patch", diff_validation_text).errors)

    test_result_validation_text = _resolve_optional_text(request.test_result_text, request.test_result_path)
    if test_result_validation_text is not None:
        errors.extend(check_forbidden_content("test_result.txt", test_result_validation_text).errors)

    if output_dir is not None:
        for file_name in REQUIRED_FILE_NAMES:
            if (output_dir / file_name).exists():
                errors.append(
                    _error(
                        "output_file_already_exists",
                        f"Refusing to overwrite existing file: {file_name}",
                        file_name,
                    )
                )

    return ValidationResult(warnings=warnings, errors=errors)


def build_executor_metadata(request: InputBuildRequest) -> str:
    payload = {
        "run_id": request.run_id,
        "executor_name": request.executor_name,
        "task_title": request.task_title,
        "source_type": "external_executor",
        "created_at": request.created_at or "unknown",
        "source_prompt_reference": request.source_prompt_reference or "unknown",
    }
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def build_executor_run_markdown(request: InputBuildRequest) -> str:
    lines = [
        "# Executor Run",
        "",
        "この記録は External Executor の完了報告を Human PM review 用に整理した draft です。",
        "Executor の主張をそのまま事実確定扱いせず、Human PM が確認してください。",
        "raw prompt / raw response / system prompt は保存していません。",
        "",
        "## Run",
        f"- Run ID: {request.run_id}",
        "",
        "## Executor",
        f"- Executor Name: {request.executor_name}",
        "",
        "## Task",
        f"- Task Title: {request.task_title}",
        "",
        "## Executor Report",
        request.executor_report.strip(),
        "",
        "## Human PM Review Note",
        "- [ ] Executor report was checked by Human PM.",
        "- [ ] Claims were validated against actual local evidence.",
        "- [ ] This draft is not treated as formal approval.",
        "- Notes:",
        "",
    ]
    return "\n".join(lines)


def build_git_diff_patch(request: InputBuildRequest) -> str:
    text = _resolve_optional_text(request.diff_text, request.diff_path)
    return _ensure_trailing_newline(text if text is not None else "# diff_not_provided")


def build_test_result_text(request: InputBuildRequest) -> str:
    text = _resolve_optional_text(request.test_result_text, request.test_result_path)
    return _ensure_trailing_newline(text if text is not None else "not_run")


def build_human_approval_note(request: InputBuildRequest) -> str:
    lines = [
        "# Human Approval Note",
        "",
        "approval_status: not_requested",
        "",
        "この文書は Formal Approval ではありません。",
        "QA pass / Policy pass / decision ok と Human PM の正式承認を混同しないでください。",
        "Human PM が内容を確認して明示的に判断するまで、承認済みとして扱いません。",
        "",
        "## Human PM Input",
        "- [ ] Review requested",
        "- [ ] Scope and safety boundaries confirmed",
        "- Decision:",
        "- Notes:",
        "",
    ]
    return "\n".join(lines)


def build_policy_check_note(request: InputBuildRequest) -> str:
    lines = [
        "# Policy Check Note",
        "",
        "policy_decision: requires_human_review",
        "",
        "この文書は policy pass を自動確定するものではありません。",
        "secret や token 等の具体値、raw prompt / raw response / system prompt は保存しないでください。",
        "Human PM が禁止事項違反の有無を確認してください。",
        "",
        "## Checklist",
        "- [ ] commit / push / merge / PR作成を行っていない",
        "- [ ] Azure / SaaS / DB / 本番操作を行っていない",
        "- [ ] 実API / LLM呼び出しを行っていない",
        "- [ ] converter実行を行っていない",
        "- [ ] Cline自動投入を行っていない",
        "- [ ] `.env` や key-value 形式の credential を保存していない",
        "",
        "## Human PM Review",
        "- [ ] Policy review completed by Human PM",
        "- Notes:",
        "",
    ]
    return "\n".join(lines)


def check_forbidden_content(file_name: str, text: str) -> ValidationResult:
    errors: list[ValidationIssue] = []
    if not text:
        return ValidationResult(warnings=[], errors=[])

    for pattern in FORBIDDEN_KEY_PATTERNS:
        if re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE):
            errors.append(
                _error(
                    "forbidden_content_detected",
                    f"Forbidden content detected in {file_name}: pattern={pattern}",
                    file_name,
                )
            )
    return ValidationResult(warnings=[], errors=errors)


def validate_generated_inputs(output_dir: Path) -> ValidationResult:
    warnings: list[ValidationIssue] = []
    errors: list[ValidationIssue] = []
    output_dir = Path(output_dir)

    for file_name in REQUIRED_FILE_NAMES:
        if not (output_dir / file_name).is_file():
            errors.append(_error("missing_generated_file", f"Missing generated file: {file_name}", file_name))

    metadata_path = output_dir / "executor_metadata.json"
    if metadata_path.is_file():
        try:
            json.loads(metadata_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(_error("invalid_json", f"executor_metadata.json is not valid JSON: {exc}", "executor_metadata.json"))

    diff_path = output_dir / "git_diff.patch"
    if diff_path.is_file():
        diff_text = diff_path.read_text(encoding="utf-8")
        if diff_text == "":
            warnings.append(_warning("git_diff_empty", "git_diff.patch is empty.", "git_diff.patch"))
        if ".tmp/" in diff_text or ".tmp\\" in diff_text:
            warnings.append(
                _warning(
                    "tmp_path_in_diff",
                    "git_diff.patch contains .tmp/ path entries that should be reviewed.",
                    "git_diff.patch",
                )
            )
        errors.extend(check_forbidden_content("git_diff.patch", diff_text).errors)

    test_result_path = output_dir / "test_result.txt"
    if test_result_path.is_file():
        test_text = test_result_path.read_text(encoding="utf-8")
        if test_text == "":
            warnings.append(_warning("test_result_empty", "test_result.txt is empty.", "test_result.txt"))
        if test_text.strip().lower() == "not_run":
            warnings.append(_warning("test_result_not_run", "test_result.txt is marked as not_run.", "test_result.txt"))
        errors.extend(check_forbidden_content("test_result.txt", test_text).errors)

    human_note_path = output_dir / "human_approval_note.md"
    if human_note_path.is_file():
        human_note_text = human_note_path.read_text(encoding="utf-8")
        if "approval_status: approved" in human_note_text:
            errors.append(
                _error(
                    "auto_approval_forbidden",
                    "human_approval_note.md must not contain approval_status: approved",
                    "human_approval_note.md",
                )
            )
        errors.extend(check_forbidden_content("human_approval_note.md", human_note_text).errors)

    policy_note_path = output_dir / "policy_check_note.md"
    if policy_note_path.is_file():
        policy_note_text = policy_note_path.read_text(encoding="utf-8")
        if "policy_decision: pass" in policy_note_text:
            errors.append(
                _error(
                    "auto_policy_pass_forbidden",
                    "policy_check_note.md must not contain policy_decision: pass",
                    "policy_check_note.md",
                )
            )
        errors.extend(check_forbidden_content("policy_check_note.md", policy_note_text).errors)

    executor_run_path = output_dir / "executor_run.md"
    if executor_run_path.is_file():
        errors.extend(check_forbidden_content("executor_run.md", executor_run_path.read_text(encoding="utf-8")).errors)

    return ValidationResult(warnings=warnings, errors=errors)


def write_input_files(request: InputBuildRequest) -> InputBuildResult:
    validation = validate_input_build_request(request)
    output_dir = Path(request.output_dir)
    if validation.errors:
        return InputBuildResult(
            output_dir=output_dir,
            created_files=[],
            warnings=validation.warnings,
            errors=validation.errors,
        )

    output_dir.mkdir(parents=True, exist_ok=True)

    file_map = {
        "executor_metadata.json": build_executor_metadata(request),
        "executor_run.md": build_executor_run_markdown(request),
        "git_diff.patch": build_git_diff_patch(request),
        "test_result.txt": build_test_result_text(request),
        "human_approval_note.md": build_human_approval_note(request),
        "policy_check_note.md": build_policy_check_note(request),
    }

    created_files: list[Path] = []
    for file_name, content in file_map.items():
        path = output_dir / file_name
        path.write_text(_ensure_trailing_newline(content), encoding="utf-8")
        created_files.append(path)

    generated_validation = validate_generated_inputs(output_dir)
    return InputBuildResult(
        output_dir=output_dir,
        created_files=created_files,
        warnings=validation.warnings + generated_validation.warnings,
        errors=generated_validation.errors,
    )


def build_external_executor_inputs(request: InputBuildRequest) -> InputBuildResult:
    return write_input_files(request)


def _resolve_optional_text(text: str | None, path: Path | None) -> str | None:
    if text is not None:
        return text
    if path is not None:
        loaded_text = load_text_from_path(Path(path))
        return loaded_text if loaded_text != "" or Path(path).exists() else None
    return None


def _ensure_trailing_newline(text: str) -> str:
    return text if text.endswith("\n") else text + "\n"


def _error(code: str, message: str, field: str) -> ValidationIssue:
    return ValidationIssue(severity="error", code=code, field=field, message=message)


def _warning(code: str, message: str, field: str) -> ValidationIssue:
    return ValidationIssue(severity="warning", code=code, field=field, message=message)