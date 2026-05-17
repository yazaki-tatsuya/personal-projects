from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass
class AgentMetadata:
    name: str
    role: str
    version: str = "0.1.0"


class MockAgentRuntime:
    def run(self, metadata: AgentMetadata, task: dict, outputs: dict, summary: str, risks: list[str], evidence: list[str]) -> dict:
        return {
            "task_id": task["task_id"],
            "agent": {
                "name": metadata.name,
                "role": metadata.role,
                "version": metadata.version,
            },
            "status": "completed",
            "summary": summary,
            "outputs": outputs,
            "risks": risks,
            "evidence": evidence,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

