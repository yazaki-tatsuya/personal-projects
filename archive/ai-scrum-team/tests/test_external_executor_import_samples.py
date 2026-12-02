import json
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
EXTERNAL_INPUT_DIR = ROOT_DIR / "examples" / "external_executor" / "minimal_cline_run"
GOVERNANCE_OUTPUT_DIR = ROOT_DIR / "examples" / "governance" / "external_executor_import"

EXPECTED_EXTERNAL_INPUT_FILES = {
    "executor_metadata.json",
    "executor_run.md",
    "git_diff.patch",
    "test_result.txt",
    "human_approval_note.md",
    "policy_check_note.md",
}

EXPECTED_GOVERNANCE_OUTPUT_FILES = {
    "runtime.json",
    "evidence.json",
    "audit_event.jsonl",
    "ai_artifact.json",
    "qa_result.json",
    "policy_decision.json",
    "approval.json",
    "human_summary.md",
}

JSON_INPUT_FILES = [
    EXTERNAL_INPUT_DIR / "executor_metadata.json",
]

JSON_OUTPUT_FILES = [
    GOVERNANCE_OUTPUT_DIR / "runtime.json",
    GOVERNANCE_OUTPUT_DIR / "evidence.json",
    GOVERNANCE_OUTPUT_DIR / "ai_artifact.json",
    GOVERNANCE_OUTPUT_DIR / "qa_result.json",
    GOVERNANCE_OUTPUT_DIR / "policy_decision.json",
    GOVERNANCE_OUTPUT_DIR / "approval.json",
]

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


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as file:
        payload = json.load(file)

    assert isinstance(payload, dict)
    return payload


def load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def load_jsonl(path: Path) -> list[dict]:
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


def collect_keys(value: object) -> set[str]:
    if isinstance(value, dict):
        keys = set(value.keys())
        for child in value.values():
            keys |= collect_keys(child)
        return keys

    if isinstance(value, list):
        keys: set[str] = set()
        for item in value:
            keys |= collect_keys(item)
        return keys

    return set()


def serialize_json(payload: dict) -> str:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True)


def contains_any(text: str, phrases: list[str]) -> bool:
    normalized = text.lower()
    return any(phrase.lower() in normalized for phrase in phrases)


def governance_json_payloads() -> list[dict]:
    return [load_json(path) for path in JSON_OUTPUT_FILES]


def governance_jsonl_events() -> list[dict]:
    return load_jsonl(GOVERNANCE_OUTPUT_DIR / "audit_event.jsonl")


def governance_combined_text() -> str:
    json_parts = [serialize_json(payload) for payload in governance_json_payloads()]
    jsonl_parts = [serialize_json(event) for event in governance_jsonl_events()]
    summary_text = load_text(GOVERNANCE_OUTPUT_DIR / "human_summary.md")
    return "\n".join([*json_parts, *jsonl_parts, summary_text])


def test_expected_external_executor_input_files_exist_exactly() -> None:
    actual_files = {path.name for path in EXTERNAL_INPUT_DIR.iterdir() if path.is_file()}
    assert actual_files == EXPECTED_EXTERNAL_INPUT_FILES


def test_expected_governance_output_files_exist_exactly() -> None:
    actual_files = {path.name for path in GOVERNANCE_OUTPUT_DIR.iterdir() if path.is_file()}
    assert actual_files == EXPECTED_GOVERNANCE_OUTPUT_FILES


def test_required_json_files_are_loadable_as_dicts() -> None:
    for path in [*JSON_INPUT_FILES, *JSON_OUTPUT_FILES]:
        payload = load_json(path)
        assert isinstance(payload, dict)


def test_audit_event_jsonl_is_loadable_line_by_line() -> None:
    path = GOVERNANCE_OUTPUT_DIR / "audit_event.jsonl"

    assert path.exists()
    assert path.stat().st_size > 0

    events = governance_jsonl_events()

    assert events != []
    assert len(events) >= 1
    assert all(isinstance(event, dict) for event in events)


def test_primary_references_connect_external_input_to_governance_output() -> None:
    executor_metadata = load_json(EXTERNAL_INPUT_DIR / "executor_metadata.json")
    governance_text = governance_combined_text()

    source_run_id = executor_metadata["run_id"]
    executor_name = executor_metadata["executor_name"]

    assert source_run_id
    assert source_run_id in governance_text
    assert executor_name == "Cline"
    assert executor_name in governance_text
    assert executor_metadata["external_api_called"] is False
    assert executor_metadata["llm_called_by_governance_layer"] is False

    governance_text_lower = governance_text.lower()
    assert (
        '"external_api_called": false' in governance_text_lower
        or '"real_api_call": false' in governance_text_lower
        or "no real api call" in governance_text_lower
    )
    assert (
        '"llm_called_by_governance_layer": false' in governance_text_lower
        or '"llm_call_by_governance_layer": false' in governance_text_lower
        or "no governance layer llm call" in governance_text_lower
    )


def test_governance_outputs_reference_all_expected_input_files() -> None:
    governance_text = governance_combined_text()

    for file_name in sorted(EXPECTED_EXTERNAL_INPUT_FILES):
        assert file_name in governance_text


def test_human_summary_contains_expected_lines_and_no_known_garbled_entries() -> None:
    summary_text = load_text(GOVERNANCE_OUTPUT_DIR / "human_summary.md")
    summary_text_lower = summary_text.lower()

    assert "runtime.json - runtime metadata" in summary_text
    assert "evidence.json - consolidated evidence reference" in summary_text
    assert "audit_event.jsonl - event timeline" in summary_text
    assert "ai_artifact.json - manifest-style artifact" in summary_text
    assert "qa_result.json - QA result sample" in summary_text
    assert "policy_decision.json - policy decision sample" in summary_text
    assert "approval.json - approval state sample" in summary_text
    assert "human_summary.md - this PM-oriented explanation document" in summary_text
    assert "test_result.txt shows 144 passed" in summary_text
    assert "policy_decision.json" in summary_text
    assert "approval.json" in summary_text
    assert "not_requested" in summary_text
    assert ("Policy pass" in summary_text) or ("Policy" in summary_text)
    assert ("Human Approval" in summary_text) or ("Approval" in summary_text)
    assert ("External executor completed" in summary_text) or ("completed" in summary_text)
    assert "approval" in summary_text_lower
    assert "not" in summary_text_lower

    assert "\n- untime.json" not in summary_text
    assert "\n- udit_event.jsonl" not in summary_text
    assert "\n- i_artifact.json" not in summary_text
    assert "- \\test_result.txt shows" not in summary_text


def test_policy_and_approval_json_outputs_have_expected_run_id_and_basic_shape() -> None:
    runtime = load_json(GOVERNANCE_OUTPUT_DIR / "runtime.json")
    qa_result = load_json(GOVERNANCE_OUTPUT_DIR / "qa_result.json")
    policy_decision = load_json(GOVERNANCE_OUTPUT_DIR / "policy_decision.json")
    approval = load_json(GOVERNANCE_OUTPUT_DIR / "approval.json")

    expected_run_id = runtime["run_id"]

    assert expected_run_id == qa_result["run_id"]
    assert policy_decision["run_id"] == expected_run_id
    assert approval["run_id"] == expected_run_id
    assert isinstance(policy_decision, dict)
    assert isinstance(approval, dict)


def test_policy_decision_sample_has_expected_meaning() -> None:
    policy_decision = load_json(GOVERNANCE_OUTPUT_DIR / "policy_decision.json")

    assert policy_decision["decision"] == "pass"
    assert policy_decision["evaluated_by"]
    assert isinstance(policy_decision["checks"], list)
    assert policy_decision["checks"] != []
    assert isinstance(policy_decision["warnings"], list)
    assert isinstance(policy_decision["failures"], list)
    assert isinstance(policy_decision["not_evaluated"], list)

    notes_text = "\n".join(policy_decision.get("notes", []))
    assert contains_any(
        notes_text,
        [
            "not treated as human approval",
            "not human approval",
            "not approval",
            "separate from",
        ],
    )


def test_approval_sample_has_expected_meaning() -> None:
    approval = load_json(GOVERNANCE_OUTPUT_DIR / "approval.json")

    assert "approval_status" in approval
    assert approval["approval_status"] == "not_requested"
    assert approval["approval_status"] != "approved"
    assert approval["approved_by"] is None
    assert approval["approved_at"] is None
    assert approval["references"]["qa_result"] == "qa_result.json"
    assert approval["references"]["policy_decision"] == "policy_decision.json"

    approval_text = "\n".join(
        [approval.get("approval_comment", ""), *approval.get("notes", [])]
    )
    assert contains_any(
        approval_text,
        [
            "Approval is separate from QA result",
            "Approval is separate from Policy Decision",
            "completed status does not mean approved",
            "does not mean approved",
            "not approved",
        ],
    )


def test_audit_events_include_policy_and_approval_additions_with_consistent_run_id() -> None:
    runtime = load_json(GOVERNANCE_OUTPUT_DIR / "runtime.json")
    events = governance_jsonl_events()
    event_types = {event["event_type"] for event in events}
    original_event_types = {
        event.get("metadata", {}).get("original_event_type")
        for event in events
        if isinstance(event.get("metadata"), dict)
    }

    assert (
        "policy_evaluated" in event_types
        or "policy_decision_sample_added" in original_event_types
    )
    assert (
        "approval_recorded" in event_types
        or "approval_sample_added" in original_event_types
    )

    policy_or_approval_events = [
        event
        for event in events
        if event.get("event_type") in {"policy_evaluated", "approval_recorded"}
        or event.get("metadata", {}).get("original_event_type")
        in {"policy_decision_sample_added", "approval_sample_added"}
    ]

    assert policy_or_approval_events != []
    assert all(event["run_id"] == runtime["run_id"] for event in policy_or_approval_events)


def test_json_and_jsonl_objects_do_not_contain_forbidden_keys() -> None:
    json_payloads = [load_json(path) for path in [*JSON_INPUT_FILES, *JSON_OUTPUT_FILES]]
    jsonl_payloads = governance_jsonl_events()

    for payload in [*json_payloads, *jsonl_payloads]:
        found_keys = collect_keys(payload)
        assert found_keys.isdisjoint(FORBIDDEN_KEYS)


def test_external_operation_flags_remain_false_and_governance_outputs_preserve_that_assumption() -> None:
    executor_metadata = load_json(EXTERNAL_INPUT_DIR / "executor_metadata.json")
    governance_text = governance_combined_text().lower()

    assert executor_metadata["external_api_called"] is False
    assert executor_metadata["llm_called_by_governance_layer"] is False
    assert executor_metadata["workflow_executed"] is False
    assert executor_metadata["commit_created"] is False
    assert executor_metadata["push_performed"] is False
    assert executor_metadata["merge_performed"] is False
    assert executor_metadata["pull_request_created"] is False

    assert '"external_api_called": false' in governance_text or '"real_api_call": false' in governance_text
    assert (
        '"llm_called_by_governance_layer": false' in governance_text
        or '"llm_call_by_governance_layer": false' in governance_text
        or "no governance layer llm call" in governance_text
    )
    assert '"workflow_executed": false' in governance_text or "no workflow was executed" in governance_text
    assert '"commit_created": false' in governance_text or "no commit" in governance_text
    assert '"push_performed": false' in governance_text or "no commit, push, merge" in governance_text
    assert '"merge_performed": false' in governance_text or "no commit, push, merge" in governance_text
    assert '"pull_request_created": false' in governance_text or "no real pull request" in governance_text


def test_pytest_result_sample_is_preserved_in_input_and_governance_output() -> None:
    test_result_text = load_text(EXTERNAL_INPUT_DIR / "test_result.txt")
    governance_text = governance_combined_text()

    assert "144 passed" in test_result_text
    assert "external_api_called: false" in test_result_text
    assert "llm_called_by_governance_layer: false" in test_result_text
    assert "workflow_executed: false" in test_result_text
    assert "144 passed" in governance_text