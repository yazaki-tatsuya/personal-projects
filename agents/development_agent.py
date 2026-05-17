from __future__ import annotations

from agents.agent_runtime import AgentMetadata, MockAgentRuntime


class DevelopmentAgent:
    def __init__(self, runtime: MockAgentRuntime | None = None) -> None:
        self.runtime = runtime or MockAgentRuntime()
        self.metadata = AgentMetadata(
            name="development-agent",
            role="implementation_plan",
        )

    def execute(self, task: dict, work_item: dict) -> dict:
        outputs = {
            "implementation_plan": {
                "approach": [
                    "ログ出力箇所を棚卸しし、共通フォーマッタ導入候補を整理する。",
                    "既存挙動へ影響を与えない差分最小の変更方針を立てる。",
                    "受け入れ条件に対応するテスト観点を明文化する。",
                ],
                "test_points": work_item.get("acceptance_criteria", []),
                "next_action": "start_implementation",
            }
        }
        return self.runtime.run(
            metadata=self.metadata,
            task=task,
            outputs=outputs,
            summary="実装着手前の実装方針案とテスト観点を作成しました。",
            risks=["既存ログ依存の監視や解析処理への影響確認が必要。"],
            evidence=[f"acceptance_criteria:{len(work_item.get('acceptance_criteria', []))}"],
        )

