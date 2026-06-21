import json
from pathlib import Path

from governance.external_executor_converter import convert_external_executor_run


ROOT_DIR = Path(__file__).resolve().parent.parent
SAMPLE_INPUT_DIR = ROOT_DIR / "examples" / "external_executor" / "minimal_cline_run"
MANUAL_SAMPLE_DIR = ROOT_DIR / "examples" / "governance" / "external_executor_import"

EXPECTED_GOVERNANCE_FILES = {
    "runtime.json",
    "evidence.json",
    "audit_event.jsonl",
    "ai_artifact.json",
    "qa_result.json",
    "human_summary.md",
}

JSON_FILES = (
    "runtime.json",
    "evidence.json",
    "ai_artifact.json",
    "qa_result.json",
)

EXPECTED_INPUT_REFERENCES = {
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

FALSE_ONLY_FLAGS = (
    "external_api_called",
    "llm_called_by_governance_layer",
    "workflow_executed",
    "commit_created",
    "push_performed",
    "merge_performed",
    "pull_request_created",
)

HUMAN_SUMMARY_SECTIONS = (
    "## 1. Overview",
    "## 2. Source Inputs",
    "## 3. Generated Governance Outputs",
    "## 4. What Was Confirmed",
    "## 5. What Was Not Performed",
    "## 6. QA Summary",
    "## 7. Policy / Approval Summary",
    "## 8. Risks and Notes",
    "## 9. Next Step",
)


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as file:
        payload = json.load(file)

    assert isinstance(payload, dict), f"Expected JSON object at {path}"
    return payload


def load_jsonl(path: Path) -> list[dict]:
    rows: list[dict] = []

    with path.open("r", encoding="utf-8") as file:
        for raw_line in file:
            line = raw_line.strip()
            if not line:
                continue

            payload = json.loads(line)
            assert isinstance(payload, dict), f"Expected JSON object row at {path}"
            rows.append(payload)

    assert rows, f"Expected at least one JSONL row in {path}"
    return rows


def collect_text(directory: Path) -> str:
    parts: list[str] = []

    for path in sorted(directory.iterdir()):
        if not path.is_file():
            continue
        parts.append(f"===== {path.name} =====")
        parts.append(path.read_text(encoding="utf-8"))

    return "\n".join(parts)


def snapshot_directory(directory: Path) -> dict[str, bytes]:
    return {
        path.relative_to(directory).as_posix(): path.read_bytes()
        for path in sorted(directory.rglob("*"))
        if path.is_file()
    }


def assert_forbidden_keys_absent(value: object, path: str = "$") -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            assert key not in FORBIDDEN_KEYS, f"Forbidden key detected at {path}.{key}"
            assert_forbidden_keys_absent(child, f"{path}.{key}")
        return

    if isinstance(value, list):
        for index, item in enumerate(value):
            assert_forbidden_keys_absent(item, f"{path}[{index}]")


def assert_human_summary_sections(summary_text: str) -> None:
    for section in HUMAN_SUMMARY_SECTIONS:
        assert section in summary_text


def assert_contains_any(text: str, candidates: tuple[str, ...], description: str) -> None:
    assert any(candidate in text for candidate in candidates), description


def assert_no_external_operation_meaning(text: str) -> None:
    lower_text = text.lower()

    assert_contains_any(
        lower_text,
        (
            '"external_api_called": false',
            "no external api",
            "external api",
            "no external connection",
            "no real api call",
        ),
        "Expected external API / external connection non-execution meaning",
    )
    assert_contains_any(
        lower_text,
        (
            '"llm_called_by_governance_layer": false',
            "no llm",
            "governance-layer llm",
            "governance layer llm",
            "no llm call was made",
        ),
        "Expected governance-layer LLM non-execution meaning",
    )
    assert_contains_any(
        lower_text,
        (
            '"workflow_executed": false',
            "no workflow",
            "workflow execution",
            "workflow was executed",
        ),
        "Expected workflow non-execution meaning",
    )
    assert_contains_any(
        lower_text,
        (
            '"commit_created": false',
            "no commit, push, merge, or real pull request",
            "commit, push, merge, and pull request flags are all false",
            "commit, push, merge, real pull request",
        ),
        "Expected commit / push / merge / PR non-execution meaning",
    )


def assert_executor_success_is_separate_from_approval_policy_and_qa(text: str) -> None:
    lower_text = text.lower()

    assert_contains_any(
        lower_text,
        ("external executor", "外部executor"),
        "Expected external executor context",
    )
    assert_contains_any(
        lower_text,
        (
            "separate from",
            "not treated as",
            "not interpreted as",
            "not equated with",
            "not equivalent",
            "does not mean",
            "not mean",
            "同一視",
            "別の概念",
        ),
        "Expected separation / non-equivalence wording",
    )
    assert_contains_any(
        lower_text,
        ("human approval", "approval"),
        "Expected approval wording",
    )
    assert_contains_any(
        lower_text,
        ("policy", "policy allow", "policy permission", "policy allowance", "policy_decision"),
        "Expected policy wording",
    )
    assert_contains_any(
        lower_text,
        ("governance qa", "qa acceptance", "qa pass", "qa completion", "qa_result", "final governance qa"),
        "Expected QA wording",
    )


def test_generated_outputs_are_semantically_consistent_with_manual_normalization_sample(
    tmp_path: Path,
) -> None:
    manual_snapshot_before = snapshot_directory(MANUAL_SAMPLE_DIR)
    generated_dir = tmp_path / "generated"

    convert_external_executor_run(SAMPLE_INPUT_DIR, generated_dir)

    generated_files = {path.name for path in generated_dir.iterdir() if path.is_file()}
    manual_files = {path.name for path in MANUAL_SAMPLE_DIR.iterdir() if path.is_file()}

    assert generated_files == EXPECTED_GOVERNANCE_FILES
    assert manual_files == EXPECTED_GOVERNANCE_FILES

    generated_json_payloads = [load_json(generated_dir / file_name) for file_name in JSON_FILES]
    manual_json_payloads = [load_json(MANUAL_SAMPLE_DIR / file_name) for file_name in JSON_FILES]
    generated_audit_rows = load_jsonl(generated_dir / "audit_event.jsonl")
    manual_audit_rows = load_jsonl(MANUAL_SAMPLE_DIR / "audit_event.jsonl")

    metadata = load_json(SAMPLE_INPUT_DIR / "executor_metadata.json")
    input_test_result_text = (SAMPLE_INPUT_DIR / "test_result.txt").read_text(encoding="utf-8")
    generated_text = collect_text(generated_dir)
    manual_text = collect_text(MANUAL_SAMPLE_DIR)

    run_id = metadata["run_id"]
    executor_name = metadata["executor_name"]

    assert executor_name == "Cline"
    assert "144 passed" in input_test_result_text

    for flag_name in FALSE_ONLY_FLAGS:
        assert metadata[flag_name] is False

    assert run_id in generated_text
    assert run_id in manual_text
    assert executor_name in generated_text
    assert executor_name in manual_text
    assert "Cline" in generated_text
    assert "Cline" in manual_text
    assert "144 passed" in generated_text
    assert "144 passed" in manual_text

    for file_name in EXPECTED_INPUT_REFERENCES:
        assert file_name in generated_text
        assert file_name in manual_text

    assert_no_external_operation_meaning(generated_text)
    assert_no_external_operation_meaning(manual_text)

    generated_summary_text = (generated_dir / "human_summary.md").read_text(encoding="utf-8")
    manual_summary_text = (MANUAL_SAMPLE_DIR / "human_summary.md").read_text(encoding="utf-8")

    assert_human_summary_sections(generated_summary_text)
    assert_human_summary_sections(manual_summary_text)

    assert_executor_success_is_separate_from_approval_policy_and_qa(generated_text)
    assert_executor_success_is_separate_from_approval_policy_and_qa(manual_text)

    for payload in generated_json_payloads + manual_json_payloads + generated_audit_rows + manual_audit_rows:
        assert_forbidden_keys_absent(payload)

    manual_snapshot_after = snapshot_directory(MANUAL_SAMPLE_DIR)
    assert manual_snapshot_after == manual_snapshot_before
