from __future__ import annotations

from agents.agent_runtime import AgentMetadata, MockAgentRuntime


class OrchestratorAgent:
    def __init__(self, runtime: MockAgentRuntime | None = None) -> None:
        self.runtime = runtime or MockAgentRuntime()
        self.metadata = AgentMetadata(
            name="orchestrator-agent",
            role="task_breakdown",
        )

    def execute(self, task: dict, work_item: dict) -> dict:
        title = work_item.get("title", "")
        outputs = {
            "breakdown": [
                {
                    "step": 1,
                    "name": "現状把握",
                    "description": f"対象PBI『{title}』の目的と受け入れ条件を確認する。",
                },
                {
                    "step": 2,
                    "name": "影響範囲整理",
                    "description": "ログ出力形式に関わる処理と共通化方針を整理する。",
                },
                {
                    "step": 3,
                    "name": "実装準備",
                    "description": "実装開始前に必要な承認条件と確認事項を整理する。",
                },
            ]
        }
        return self.runtime.run(
            metadata=self.metadata,
            task=task,
            outputs=outputs,
            summary="対象PBIを分析し、実装前準備として必要なタスク分解を作成しました。",
            risks=["ログ形式変更は複数箇所に影響する可能性がある。"],
            evidence=[f"work_item:{work_item.get('id')}", "local_mock:sprint1"],
        )

