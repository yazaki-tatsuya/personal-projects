from __future__ import annotations

from config.llm_config import LLMConfig, load_llm_config


def test_load_llm_config_reads_defaults_from_yaml(monkeypatch) -> None:
    monkeypatch.delenv("AI_SCRUM_AGENT_MODE", raising=False)
    monkeypatch.delenv("AI_SCRUM_LLM_MODEL", raising=False)

    config = load_llm_config()

    assert config == LLMConfig(
        default_mode="mock",
        provider="openai",
        model="gpt-4.1-mini",
        temperature=0.2,
        timeout_seconds=60,
        fallback_to_mock=True,
    )


def test_load_llm_config_overrides_default_mode_from_env(monkeypatch) -> None:
    monkeypatch.setenv("AI_SCRUM_AGENT_MODE", "llm")
    monkeypatch.delenv("AI_SCRUM_LLM_MODEL", raising=False)

    config = load_llm_config()

    assert config.default_mode == "llm"


def test_load_llm_config_overrides_model_from_env(monkeypatch) -> None:
    monkeypatch.delenv("AI_SCRUM_AGENT_MODE", raising=False)
    monkeypatch.setenv("AI_SCRUM_LLM_MODEL", "gpt-test-mini")

    config = load_llm_config()

    assert config.model == "gpt-test-mini"