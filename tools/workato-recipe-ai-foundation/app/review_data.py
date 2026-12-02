"""Local artifact reader for the read-only Streamlit review UI."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / ".workato-local" / "outputs"
PROFILE = ROOT / ".workato-local" / "change_profile.json"

ARTIFACTS = {
    "diff": OUTPUTS / "update_code_diff.md",
    "validation": OUTPUTS / "update_code_validation.md",
    "before": OUTPUTS / "update_target_before.json",
    "result": OUTPUTS / "update_recipe_result.json",
    "after": OUTPUTS / "update_target_after.json",
    "change profile": PROFILE,
}

SENSITIVE_KEYS = re.compile(
    r"(^|_)(id|token|secret|password|authorization|connection|webhook|url|email|user)(_|$)",
    re.IGNORECASE,
)
ABSOLUTE_PATH = re.compile(r"(?:[A-Za-z]:[\\/]|/(?:Users|home|var|tmp)/)[^\s\"']+", re.IGNORECASE)
URL = re.compile(r"https?://[^\s\"')]+", re.IGNORECASE)
RECIPE_ID = re.compile(r"(?i)(recipe(?:_id| id|/))\s*[:=]?\s*\d+")


@dataclass
class ReviewData:
    decision: str = "NO DATA"
    purpose: str = "—"
    user_value: str = "—"
    target_step: str = "—"
    target_setting: str = "—"
    before_value: str = "—"
    after_value: str = "—"
    diff_count: int = 0
    api_status: str = "未実行"
    rollback_value: str = "—"
    validation_passed: bool = False
    safety_checks: list[tuple[str, str]] = field(default_factory=list)
    evidence: dict[str, str] = field(default_factory=dict)


def _read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8-sig") if path.is_file() else None
    except (OSError, UnicodeError):
        return None


def _read_json(path: Path) -> Any:
    text = _read_text(path)
    if text is None:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


def _as_code(value: Any) -> dict[str, Any] | None:
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        try:
            decoded = json.loads(value)
            return decoded if isinstance(decoded, dict) else None
        except json.JSONDecodeError:
            return None
    return None


def _display_value(value: Any) -> str:
    if isinstance(value, bool):
        return "ON" if value else "OFF"
    text = str(value).strip().lower()
    if text == "true":
        return "ON"
    if text == "false":
        return "OFF"
    return str(value)


def _setting_label(path: str) -> str:
    field_name = path.rsplit(".", 1)[-1]
    labels = {"force_quotes": "Force quotes"}
    return labels.get(field_name, field_name.replace("_", " ").title())


def _step_label(path: str, before: Any) -> str:
    match = re.search(r"\.block\[(\d+)\]", path)
    code = _as_code(before.get("code")) if isinstance(before, dict) else None
    if match and code and isinstance(code.get("block"), list):
        index = int(match.group(1))
        if index < len(code["block"]):
            step = code["block"][index]
            if isinstance(step, dict):
                candidate = step.get("name") or step.get("keyword") or step.get("as")
                if candidate and "csv" in str(candidate).lower():
                    return "CSV生成step"
    return "CSV生成step" if path.endswith(".force_quotes") else "変更対象step"


def _check_state(validation: str, phrase: str) -> str:
    matching = [line for line in validation.splitlines() if phrase in line]
    if any(line.lstrip().startswith("- [x]") for line in matching):
        return "VERIFIED"
    if any(line.lstrip().startswith("- [ ]") for line in matching):
        return "CHANGED"
    return "NOT VERIFIED"


def _sanitize(value: Any, key: str = "") -> Any:
    if SENSITIVE_KEYS.search(key):
        return "[MASKED]"
    if isinstance(value, dict):
        return {str(k): _sanitize(v, str(k)) for k, v in value.items()}
    if isinstance(value, list):
        return [_sanitize(item, key) for item in value]
    if isinstance(value, str):
        text = URL.sub("[MASKED URL]", value)
        text = ABSOLUTE_PATH.sub("[MASKED PATH]", text)
        text = RECIPE_ID.sub(lambda m: f"{m.group(1)}[MASKED]", text)
        return text
    return value


def _safe_evidence(name: str, path: Path) -> str:
    if name in {"before", "result", "after"}:
        state = "あり" if path.is_file() else "なし"
        return f"{name}: {state}\n詳細は機密値を安全にマスクできないため表示しません。"
    value = _read_json(path)
    if value is not None:
        sanitized = _sanitize(value)
        return json.dumps(sanitized, ensure_ascii=False, indent=2)
    text = _read_text(path)
    if text is not None:
        sanitized = _sanitize(text)
        return sanitized if isinstance(sanitized, str) else str(sanitized)
    return f"{name}: なし"


def load_review_data() -> ReviewData:
    data = ReviewData()
    profile = _read_json(PROFILE)
    validation = _read_text(ARTIFACTS["validation"]) or ""
    before = _read_json(ARTIFACTS["before"])
    result = _read_json(ARTIFACTS["result"])
    after = _read_json(ARTIFACTS["after"])

    data.evidence = {name: _safe_evidence(name, path) for name, path in ARTIFACTS.items()}
    if not isinstance(profile, dict) and not validation:
        return data

    data.validation_passed = "**結果: PASS（PUT投入可能）**" in validation
    validation_failed = "**結果: FAIL（PUT投入禁止）**" in validation
    if isinstance(profile, dict):
        path = str(profile.get("allowed_path", ""))
        data.purpose = str(profile.get("purpose", "—"))
        data.user_value = str(profile.get("user_value", "—"))
        data.target_step = _step_label(path, before if isinstance(before, dict) else {})
        data.target_setting = _setting_label(path) if path else "—"
        data.before_value = _display_value(profile.get("expected_before", "—"))
        data.after_value = _display_value(profile.get("after", "—"))
        data.rollback_value = _display_value(profile.get("rollback", "—"))
        data.diff_count = 1 if profile.get("expected_before") != profile.get("after") else 0

    applied = isinstance(result, dict) and result.get("success") is True and isinstance(after, dict)
    immutable_verified = (
        applied
        and isinstance(before, dict)
        and all(before.get(key) == after.get(key) for key in ("name", "folder_id", "config"))
        and after.get("running") is False
    )
    if validation_failed or (validation and not data.validation_passed):
        data.decision = "BLOCKED"
    elif data.validation_passed and applied and immutable_verified:
        data.decision = "APPLIED AND VERIFIED"
        data.api_status = "適用済み・事後成果物あり"
    elif data.validation_passed:
        data.decision = "REVIEW READY"
        data.api_status = "未実行（レビュー待ち）"

    structure = _check_state(validation, "stepの追加・削除・並べ替え")
    all_code = _check_state(validation, "許可対象外のinput")
    data.safety_checks = [
        ("trigger", _check_state(validation, "triggerが完全一致")),
        ("step数", _check_state(validation, "step数が完全一致")),
        ("step順序", structure),
        ("step識別子", structure),
        ("connector/provider", _check_state(validation, "connector/provider")),
        ("許可対象外input", all_code),
        ("output schema", all_code),
        ("connection", all_code),
        ("recipe name", "VERIFIED" if immutable_verified else "NOT APPLICABLE"),
        ("folder", "VERIFIED" if immutable_verified else "NOT APPLICABLE"),
        ("config", "VERIFIED" if immutable_verified else "NOT APPLICABLE"),
        ("running状態", "VERIFIED" if applied and after.get("running") is False else "NOT APPLICABLE"),
    ]
    return data