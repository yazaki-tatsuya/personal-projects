from __future__ import annotations

from agents.agent_runtime import AgentMetadata, AgentRuntime, MockAgentRuntime


class OrchestratorAgent:
    def __init__(self, runtime: AgentRuntime | MockAgentRuntime | None = None) -> None:
        self.runtime = runtime or MockAgentRuntime()
        self.metadata = AgentMetadata(
            name="orchestrator-agent",
            role="task_breakdown",
        )

    def execute(self, task: dict, work_item: dict) -> dict:
        title = work_item.get("title", "")
        acceptance_criteria = work_item.get("acceptance_criteria", [])
        outputs = {
            "breakdown": [
                {
                    "step": 1,
                    "name": "要求と完了条件の整理",
                    "purpose": f"対象PBI『{title}』の目的と受け入れ条件を具体的な作業単位へ落とし込む。",
                    "verification_targets": [
                        "work_item.title",
                        "work_item.description",
                        "work_item.acceptance_criteria",
                    ],
                    "deliverables": [
                        "要求整理メモ",
                        "受け入れ条件対応表",
                    ],
                },
                {
                    "step": 2,
                    "name": "現行ログ出力ポイントの棚卸し",
                    "purpose": "ログ形式の揺れが発生しそうな処理箇所と責務境界を洗い出す。",
                    "verification_targets": [
                        "アプリケーション内のログ出力箇所",
                        "共通ユーティリティ候補",
                        "既存のログ利用前提",
                    ],
                    "deliverables": [
                        "ログ出力ポイント一覧",
                        "影響範囲メモ",
                    ],
                },
                {
                    "step": 3,
                    "name": "フォーマット統一方針の定義",
                    "purpose": "共通ログフォーマットの適用方法を決め、差分最小での実現方針を明確にする。",
                    "verification_targets": [
                        "yyyy-MM-dd HH:mm:ss [LEVEL] message 形式への適合性",
                        "共通フォーマッタ導入可否",
                        "既存挙動への影響有無",
                    ],
                    "deliverables": [
                        "修正方針案",
                        "適用対象/非対象の切り分け",
                    ],
                },
                {
                    "step": 4,
                    "name": "非機能影響の確認観点整理",
                    "purpose": "監視、解析、運用手順に対する副作用確認の観点を事前に整理する。",
                    "verification_targets": [
                        "ログ監視設定への影響",
                        "外部連携や解析ジョブの依存",
                        "運用上の可読性",
                    ],
                    "deliverables": [
                        "リスク一覧",
                        "追加確認事項一覧",
                    ],
                },
                {
                    "step": 5,
                    "name": "テスト観点の具体化",
                    "purpose": "受け入れ条件を検証可能な観点へ変換し、実装フェーズでの確認方針を準備する。",
                    "verification_targets": acceptance_criteria,
                    "deliverables": [
                        "テスト観点一覧",
                        "回帰確認ポイント一覧",
                    ],
                },
                {
                    "step": 6,
                    "name": "承認前提の整理",
                    "purpose": "実装開始前に人間PMが判断すべき論点と承認条件を明示する。",
                    "verification_targets": [
                        "実装着手可否",
                        "未確認事項の有無",
                        "実装フェーズへ持ち込む対象範囲",
                    ],
                    "deliverables": [
                        "PM確認事項",
                        "承認判断材料サマリ",
                    ],
                },
            ],
            "impact_scope": {
                "in_scope": [
                    "ログ出力形式の統一方針検討",
                    "関連処理の影響範囲整理",
                    "テスト観点の整理",
                ],
                "out_of_scope": [
                    "実コード変更",
                    "Git操作",
                    "Pull Request作成",
                    "Azure DevOps実接続",
                ],
            },
            "prerequisites": [
                "対象Work Itemの内容が最新であること",
                "Sprint 1ではローカルファイルのみで検証すること",
                "実装着手前に人間PM承認が必要であること",
            ],
            "open_questions": [
                "ログ形式統一の対象がアプリケーション全体か一部モジュールか未確定",
                "既存の監視・解析が現行ログ形式に依存しているか未確認",
                "実装フェーズで変更対象とするファイル範囲が未確定",
            ],
        }
        return self.runtime.run(
            metadata=self.metadata,
            task=task,
            outputs=outputs,
            summary="対象PBIを基に、影響範囲・前提条件・未確認事項を分けた具体的な作業タスクへ分解しました。",
            risks=[
                "ログ形式変更は複数箇所に影響する可能性がある。",
                "既存の監視や解析処理がログ文字列に依存している場合、追加確認が必要。",
            ],
            evidence=[
                f"work_item:{work_item.get('id')}",
                f"acceptance_criteria:{len(acceptance_criteria)}",
                "local_mock:sprint1_5",
            ],
        )


