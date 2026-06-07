from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

from agents.llm_client import LLMClient
from agents.llm_response import LLMResponse
from config.llm_config import load_llm_config


@dataclass
class AgentMetadata:
    name: str
    role: str
    version: str = "0.1.0"


class MockAgentRuntime:
    def _build_runtime_metadata(
        self,
        *,
        agent_runtime_mode: str = "mock",
        actual_execution_mode: str = "mock",
        llm_provider: str | None = None,
        llm_model: str | None = None,
        llm_success: bool = False,
        llm_error: str | None = None,
        fallback_used: bool = False,
    ) -> dict[str, Any]:
        return {
            "agent_runtime_mode": agent_runtime_mode,
            "actual_execution_mode": actual_execution_mode,
            "llm_provider": llm_provider,
            "llm_model": llm_model,
            "llm_success": llm_success,
            "llm_error": llm_error,
            "fallback_used": fallback_used,
            "external_api_called": False,
        }

    def _build_result(
        self,
        metadata: AgentMetadata,
        task: dict,
        outputs: dict,
        summary: str,
        risks: list[str],
        evidence: list[str],
        status: str = "completed",
        runtime: dict[str, Any] | None = None,
    ) -> dict:
        return {
            "task_id": task["task_id"],
            "agent": {
                "name": metadata.name,
                "role": metadata.role,
                "version": metadata.version,
            },
            "status": status,
            "summary": summary,
            "outputs": outputs,
            "risks": risks,
            "evidence": evidence,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "runtime": runtime or self._build_runtime_metadata(),
        }

    def run(self, metadata: AgentMetadata, task: dict, outputs: dict, summary: str, risks: list[str], evidence: list[str]) -> dict:
        return self._build_result(
            metadata=metadata,
            task=task,
            outputs=outputs,
            summary=summary,
            risks=risks,
            evidence=evidence,
            runtime=self._build_runtime_metadata(),
        )


class AgentRuntime(MockAgentRuntime):
    def __init__(
        self,
        mode: str = "mock",
        llm_client: LLMClient | None = None,
        fallback_to_mock: bool = True,
    ) -> None:
        self.mode = mode
        self.llm_client = llm_client or LLMClient(mode=mode)
        self.fallback_to_mock = fallback_to_mock
        self.last_llm_response: LLMResponse | None = None

    def _build_prompt(
        self,
        metadata: AgentMetadata,
        task: dict,
        outputs: dict,
        summary: str,
        risks: list[str],
        evidence: list[str],
    ) -> str:
        payload = {
            "agent": {
                "name": metadata.name,
                "role": metadata.role,
                "version": metadata.version,
            },
            "task": task,
            "expected_outputs": outputs,
            "summary": summary,
            "risks": risks,
            "evidence": evidence,
        }
        return json.dumps(payload, ensure_ascii=False, indent=2)

    def run(self, metadata: AgentMetadata, task: dict, outputs: dict, summary: str, risks: list[str], evidence: list[str]) -> dict:
        if self.mode != "llm":
            return self._build_result(
                metadata=metadata,
                task=task,
                outputs=outputs,
                summary=summary,
                risks=risks,
                evidence=evidence,
                runtime=self._build_runtime_metadata(
                    agent_runtime_mode=self.mode,
                    actual_execution_mode="mock",
                    llm_provider=self.llm_client.provider,
                    llm_model=self.llm_client.model,
                    llm_success=False,
                    llm_error=None,
                    fallback_used=False,
                ),
            )

        llm_response = self.llm_client.generate_text(
            prompt=self._build_prompt(metadata, task, outputs, summary, risks, evidence),
            system_prompt=(
                "Return a concise agent response that can later be mapped to the existing "
                "AI Scrum Team artifact format."
            ),
        )
        self.last_llm_response = llm_response

        runtime_evidence = list(evidence)
        if llm_response.success:
            runtime_evidence.extend(
                [
                    f"llm_provider:{llm_response.provider}",
                    f"llm_model:{llm_response.model}",
                    f"llm_mode:{llm_response.mode}",
                ]
            )
            return self._build_result(
                metadata=metadata,
                task=task,
                outputs=outputs,
                summary=summary,
                risks=risks,
                evidence=runtime_evidence,
                runtime=self._build_runtime_metadata(
                    agent_runtime_mode=self.mode,
                    actual_execution_mode="llm",
                    llm_provider=llm_response.provider,
                    llm_model=llm_response.model,
                    llm_success=True,
                    llm_error=None,
                    fallback_used=False,
                ),
            )

        runtime_evidence.append(f"llm_error:{llm_response.error or 'unknown_error'}")
        if self.fallback_to_mock:
            return self._build_result(
                metadata=metadata,
                task=task,
                outputs=outputs,
                summary=summary,
                risks=risks,
                evidence=runtime_evidence,
                runtime=self._build_runtime_metadata(
                    agent_runtime_mode=self.mode,
                    actual_execution_mode="llm_fallback_to_mock",
                    llm_provider=llm_response.provider,
                    llm_model=llm_response.model,
                    llm_success=False,
                    llm_error=llm_response.error,
                    fallback_used=True,
                ),
            )

        return self._build_result(
            metadata=metadata,
            task=task,
            outputs=outputs,
            summary=f"{summary} (LLM runtime failed: {llm_response.error or 'unknown_error'})",
            risks=risks,
            evidence=runtime_evidence,
            status="failed",
            runtime=self._build_runtime_metadata(
                agent_runtime_mode=self.mode,
                actual_execution_mode="llm",
                llm_provider=llm_response.provider,
                llm_model=llm_response.model,
                llm_success=False,
                llm_error=llm_response.error,
                fallback_used=False,
            ),
        )


def create_agent_runtime_from_config(config_path: str | Path = "config/llm.yaml") -> AgentRuntime:
    llm_config = load_llm_config(config_path)
    llm_client = LLMClient(
        mode=llm_config.default_mode,
        provider=llm_config.provider,
        model=llm_config.model,
        temperature=llm_config.temperature,
        timeout_seconds=llm_config.timeout_seconds,
    )
    return AgentRuntime(
        mode=llm_config.default_mode,
        llm_client=llm_client,
        fallback_to_mock=llm_config.fallback_to_mock,
    )




