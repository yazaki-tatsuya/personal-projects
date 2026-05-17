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
        title = work_item.get("title", "")
        acceptance_criteria = work_item.get("acceptance_criteria", [])
        outputs = {
            "implementation_plan": {
                "target_file_candidates": [
                    "logging関連の共通ユーティリティモジュール",
                    "ログ出力を行う主要アプリケーション層",
                    "設定値や初期化処理を定義するファイル",
                ],
                "modification_policy": [
                    f"対象PBI『{title}』に対し、まず共通フォーマットを1箇所で定義できる構成を優先する。",
                    "既存の呼び出し側変更を最小にするため、共通処理へ寄せる方針を採る。",
                    "実装フェーズではログ文字列の見た目統一と回帰影響確認を主対象とする。",
                ],
                "non_goals": [
                    "ビジネスロジックの振る舞い変更",
                    "ログレベル設計の全面見直し",
                    "外部監視基盤やAzure DevOps連携の実装",
                    "Git操作・PR作成・コード修正実行そのもの",
                ],
                "test_strategy": {
                    "focus": [
                        "ログ形式が受け入れ条件どおりかを確認する",
                        "既存挙動に影響がないことを回帰観点で確認する",
                        "変更方針とテスト観点が成果物に明記されていることを確認する",
                    ],
                    "candidate_tests": acceptance_criteria,
                },
                "risks": [
                    "ログメッセージを前提にした既存テストや監視設定が壊れる可能性がある。",
                    "フォーマッタ適用箇所が分散している場合、対象範囲が想定より広がる可能性がある。",
                ],
                "pm_confirmations": [
                    "実装フェーズで変更対象に含めるモジュール範囲をどこまで許容するか。",
                    "監視・解析向けの既存ログ互換性を維持する必要があるか。",
                    "ログ形式統一を優先し、文言の微修正は今回は対象外でよいか。",
                ],
                "next_action": "start_implementation",
            }
        }
        return self.runtime.run(
            metadata=self.metadata,
            task=task,
            outputs=outputs,
            summary="対象ファイル候補、修正方針、非対象範囲、テスト方針、リスク、PM確認事項を含む実装方針案を作成しました。",
            risks=[
                "既存ログ依存の監視や解析処理への影響確認が必要。",
                "対象ファイル範囲が未確定のため、実装着手前にスコープ確認が必要。",
            ],
            evidence=[
                f"acceptance_criteria:{len(acceptance_criteria)}",
                "local_mock:sprint1_5",
            ],
        )

