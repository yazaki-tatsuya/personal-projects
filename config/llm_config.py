from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class LLMConfig:
    default_mode: str = "mock"
    provider: str = "openai"
    model: str = "gpt-4.1-mini"
    temperature: float = 0.2
    timeout_seconds: int = 60
    fallback_to_mock: bool = True


def _as_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def load_llm_config(config_path: str | Path = "config/llm.yaml") -> LLMConfig:
    path = Path(config_path)
    data: dict[str, Any] = {}

    if path.exists():
        loaded = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        data = loaded if isinstance(loaded, dict) else {}

    agent_runtime = _as_dict(data.get("agent_runtime"))
    llm = _as_dict(data.get("llm"))

    default_mode = str(agent_runtime.get("default_mode", "mock"))
    provider = str(llm.get("provider", "openai"))
    model = str(llm.get("model", "gpt-4.1-mini"))
    temperature = float(llm.get("temperature", 0.2))
    timeout_seconds = int(llm.get("timeout_seconds", 60))
    fallback_to_mock = bool(llm.get("fallback_to_mock", True))

    default_mode = os.getenv("AI_SCRUM_AGENT_MODE", default_mode)
    model = os.getenv("AI_SCRUM_LLM_MODEL", model)

    return LLMConfig(
        default_mode=default_mode,
        provider=provider,
        model=model,
        temperature=temperature,
        timeout_seconds=timeout_seconds,
        fallback_to_mock=fallback_to_mock,
    )