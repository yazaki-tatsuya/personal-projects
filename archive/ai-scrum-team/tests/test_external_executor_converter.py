import json
import shutil
from pathlib import Path

import pytest

from governance.external_executor_converter import convert_external_executor_run


ROOT_DIR = Path(__file__).resolve().parent.parent
SAMPLE_INPUT_DIR = ROOT_DIR / "examples" / "external_executor" / "minimal_cline_run"
PROTECTED_OUTPUT_DIR = ROOT_DIR / "examples" / "governance" / "external_executor_import"

EXPECTED_OUTPUT_FILES = {
    "runtime.json",
    "evidence.json",
    "audit_event.jsonl",
    "ai_artifact.json",
    "qa_result.json",
    "policy_decision.json",
    "approval.json",
    "human_summary.md",
}
REVIEW_TEMPLATE_RELATIVE_PATH = Path("review") / "review_result_template.md"

JSON_OUTPUT_FILES = (
    "runtime.json",
    "evidence.json",
    "ai_artifact.json",
    "qa_result.json",
    "policy_decision.json",
    "approval.json",
)

FALSE_ONLY_FLAGS = (
    "external_api_called",
    "llm_called_by_governance_layer",
    "workflow_executed",
    "commit_created",
    "push_performed",
    "merge_performed",
    "pull_request_created",
)


def _copy_sample_input_dir(tmp_path: Path, name: str = "external_input") -> Path:
    destination = tmp_path / name
    shutil.copytree(SAMPLE_INPUT_DIR, destination)
    return destination


def _load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as file:
        payload = json.load(file)

    assert isinstance(payload, dict)
    return payload


def _load_jsonl(path: Path) -> list[dict]:
    events: list[dict] = []

    with path.open("r", encoding="utf-8") as file:
        for raw_line in file:
            line = raw_line.strip()
            if not line:
                continue

            payload = json.loads(line)
            assert isinstance(payload, dict)
            events.append(payload)

    return events


def _serialize_output_dir(output_dir: Path) -> str:
    parts: list[str] = []

    for file_name in JSON_OUTPUT_FILES:
        parts.append(json.dumps(_load_json(output_dir / file_name), ensure_ascii=False, sort_keys=True))

    for event in _load_jsonl(output_dir / "audit_event.jsonl"):
        parts.append(json.dumps(event, ensure_ascii=False, sort_keys=True))

    parts.append((output_dir / "human_summary.md").read_text(encoding="utf-8"))
    return "\n".join(parts)


def _rewrite_metadata(input_dir: Path, transform) -> None:
    metadata_path = input_dir / "executor_metadata.json"
    metadata = _load_json(metadata_path)
    transform(metadata)
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _snapshot_directory_contents(directory: Path) -> dict[str, bytes]:
    return {
        path.relative_to(directory).as_posix(): path.read_bytes()
        for path in sorted(directory.rglob("*"))
        if path.is_file()
    }


def test_convert_external_executor_run_generates_expected_files_and_valid_payloads(tmp_path: Path) -> None:
    output_dir = tmp_path / "generated_governance_outputs"

    outputs = convert_external_executor_run(SAMPLE_INPUT_DIR, output_dir)

    actual_files = {path.name for path in output_dir.iterdir() if path.is_file()}
    assert actual_files == EXPECTED_OUTPUT_FILES
    assert not (output_dir / REVIEW_TEMPLATE_RELATIVE_PATH).exists()

    for file_name in JSON_OUTPUT_FILES:
        payload = _load_json(output_dir / file_name)
        assert isinstance(payload, dict)

    audit_path = output_dir / "audit_event.jsonl"
    raw_lines = [line for line in audit_path.read_text(encoding="utf-8").splitlines() if line.strip()]

    assert raw_lines
    assert all(not line.lstrip().startswith("[") for line in raw_lines)

    events = _load_jsonl(audit_path)
    assert events
    assert all(isinstance(event, dict) for event in events)

    runtime = _load_json(output_dir / "runtime.json")
    policy_decision = _load_json(output_dir / "policy_decision.json")
    approval = _load_json(output_dir / "approval.json")
    summary_text = (output_dir / "human_summary.md").read_text(encoding="utf-8")
    event_types = {event["event_type"] for event in events}

    assert outputs.runtime["run_id"] == runtime["run_id"]
    assert policy_decision["run_id"] == runtime["run_id"]
    assert approval["run_id"] == runtime["run_id"]
    assert policy_decision["decision"] == "pass"
    assert policy_decision["checks"]
    assert approval["approval_status"] == "not_requested"
    assert approval["approval_status"] != "approved"
    assert approval["approved_by"] is None
    assert approval["approved_at"] is None
    assert "policy_decision.json" in summary_text
    assert "approval.json" in summary_text
    assert "policy_evaluated" in event_types
    assert "approval_recorded" in event_types


def test_convert_external_executor_run_optionally_generates_review_result_template(
    tmp_path: Path,
) -> None:
    output_dir = tmp_path / "generated_governance_outputs"

    outputs = convert_external_executor_run(
        SAMPLE_INPUT_DIR,
        output_dir,
        include_review_template=True,
    )

    review_template_path = output_dir / REVIEW_TEMPLATE_RELATIVE_PATH
    review_template_text = review_template_path.read_text(encoding="utf-8")

    assert review_template_path.is_file()
    assert outputs.review_result_template == review_template_text
    assert f"# Review Result Template: {outputs.runtime['run_id']}" in review_template_text
    assert "## 9. Human PM判定欄" in review_template_text
    assert "- decision: [ ] ok  [ ] needs_fix  [ ] stop" in review_template_text
    assert "`review_result.json` / `review_result.md` は Human PM レビュー後に別途作成してください。" in review_template_text


def test_generated_outputs_preserve_primary_source_information(tmp_path: Path) -> None:
    output_dir = tmp_path / "generated_governance_outputs"
    executor_metadata = _load_json(SAMPLE_INPUT_DIR / "executor_metadata.json")

    convert_external_executor_run(SAMPLE_INPUT_DIR, output_dir)

    combined_text = _serialize_output_dir(output_dir)
    combined_text_lower = combined_text.lower()

    assert executor_metadata["run_id"] in combined_text
    assert executor_metadata["executor_name"] in combined_text
    assert "Cline" in combined_text
    assert "144 passed" in combined_text
    assert (
        '"external_api_called": false' in combined_text_lower
        or "no external connection" in combined_text_lower
        or "no real api call" in combined_text_lower
    )
    assert (
        '"llm_called_by_governance_layer": false' in combined_text_lower
        or "no llm call was made" in combined_text_lower
        or "no governance-layer llm call" in combined_text_lower
    )
    assert (
        '"workflow_executed": false' in combined_text_lower
        or "no workflow was executed" in combined_text_lower
        or "workflow execution" in combined_text_lower
    )


def test_human_summary_contains_expected_sections_and_core_messages(tmp_path: Path) -> None:
    output_dir = tmp_path / "generated_governance_outputs"

    convert_external_executor_run(SAMPLE_INPUT_DIR, output_dir)

    summary_text = (output_dir / "human_summary.md").read_text(encoding="utf-8")
    summary_text_lower = summary_text.lower()

    assert "# Human Summary: External Executor Import Generated Sample" in summary_text
    assert "## 1. Overview" in summary_text
    assert "## 2. Source Inputs" in summary_text
    assert "## 3. Generated Governance Outputs" in summary_text
    assert "## 4. What Was Confirmed" in summary_text
    assert "## 5. What Was Not Performed" in summary_text
    assert "## 6. QA Summary" in summary_text
    assert "## 7. Policy / Approval Summary" in summary_text
    assert "## 8. Risks and Notes" in summary_text
    assert "## 9. Next Step" in summary_text
    assert "144 passed" in summary_text
    assert "policy_decision.json" in summary_text
    assert "approval.json" in summary_text
    assert "approval_status as not_requested" in summary_text.lower()
    assert "policy pass is not human approval" in summary_text_lower
    assert "qa pass is not human approval" in summary_text_lower
    assert "external executor completed status is not human approval" in summary_text_lower
    assert (
        "external executor success is separate from human approval" in summary_text_lower
        or "external executor success is not treated as approval" in summary_text_lower
        or (
            "external executor success" in summary_text_lower
            and "human approval" in summary_text_lower
            and "governance qa" in summary_text_lower
        )
    )


def test_convert_external_executor_run_treats_real_pytest_pass_result_as_qa_pass(tmp_path: Path) -> None:
    input_dir = _copy_sample_input_dir(tmp_path, name="real_pytest_result_input")
    (input_dir / "test_result.txt").write_text(
        "CLI tests:\nResult: 4 passed\n\nFull pytest:\nResult: 176 passed\n",
        encoding="utf-8",
    )
    output_dir = tmp_path / "generated_governance_outputs"

    convert_external_executor_run(input_dir, output_dir)

    qa_result = _load_json(output_dir / "qa_result.json")
    summary_text = (output_dir / "human_summary.md").read_text(encoding="utf-8")

    assert qa_result["passed"] is True
    assert qa_result["status"] == "passed"
    assert any(check["check_id"] == "CHK-EXT-CONV-002" and check["passed"] for check in qa_result["checks"])
    assert "176 passed" in summary_text


def test_convert_external_executor_run_marks_failed_test_result_as_failed_qa(tmp_path: Path) -> None:
    input_dir = _copy_sample_input_dir(tmp_path, name="failed_pytest_result_input")
    (input_dir / "test_result.txt").write_text(
        "CLI tests:\nResult: 4 passed\n\nFull pytest:\nResult: 1 failed, 175 passed\n",
        encoding="utf-8",
    )
    output_dir = tmp_path / "generated_governance_outputs"

    convert_external_executor_run(input_dir, output_dir)

    qa_result = _load_json(output_dir / "qa_result.json")

    assert qa_result["passed"] is False
    assert qa_result["status"] == "failed"
    assert any(check["check_id"] == "CHK-EXT-CONV-002" and not check["passed"] for check in qa_result["checks"])


def test_convert_external_executor_run_fails_when_required_input_file_is_missing(tmp_path: Path) -> None:
    input_dir = _copy_sample_input_dir(tmp_path, name="missing_required_input")
    (input_dir / "test_result.txt").unlink()

    with pytest.raises(ValueError, match=r"test_result\.txt|missing|required"):
        convert_external_executor_run(input_dir, tmp_path / "generated_governance_outputs")


def test_convert_external_executor_run_fails_when_forbidden_key_is_present(tmp_path: Path) -> None:
    input_dir = _copy_sample_input_dir(tmp_path, name="forbidden_key_input")

    def add_forbidden_key(metadata: dict) -> None:
        metadata.setdefault("metadata", {})["api_key"] = "dummy"

    _rewrite_metadata(input_dir, add_forbidden_key)

    with pytest.raises(ValueError, match=r"api_key|forbidden"):
        convert_external_executor_run(input_dir, tmp_path / "generated_governance_outputs")


@pytest.mark.parametrize("flag_name", FALSE_ONLY_FLAGS)
def test_convert_external_executor_run_fails_when_external_operation_flag_is_true(
    tmp_path: Path, flag_name: str
) -> None:
    input_dir = _copy_sample_input_dir(tmp_path, name=f"flag_true_{flag_name}")

    def enable_flag(metadata: dict) -> None:
        metadata[flag_name] = True

    _rewrite_metadata(input_dir, enable_flag)

    with pytest.raises(ValueError, match=rf"{flag_name}|must be False"):
        convert_external_executor_run(input_dir, tmp_path / f"generated_for_{flag_name}")


def test_convert_external_executor_run_does_not_overwrite_protected_manual_sample_directory(
    tmp_path: Path,
) -> None:
    before_snapshot = _snapshot_directory_contents(PROTECTED_OUTPUT_DIR)

    with pytest.raises(ValueError, match=r"overwrite|manual|protected|must not be"):
        convert_external_executor_run(SAMPLE_INPUT_DIR, PROTECTED_OUTPUT_DIR)

    after_snapshot = _snapshot_directory_contents(PROTECTED_OUTPUT_DIR)
    assert after_snapshot == before_snapshot
