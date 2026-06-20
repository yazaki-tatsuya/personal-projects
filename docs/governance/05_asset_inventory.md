# Sprint 6.5: Existing Asset Inventory

## 1. 目的

- Sprint 1〜6で作ったAIスクラムチームPoC資産を棚卸しする。
- AIコーディングツールとしてではなく、AI Development Governance Layerとして価値が残るかを評価する。
- 残す / 凍結 / 名前変更 / 将来移植 / 廃止候補を整理する。

Sprint 6.5 のピボットでは、既存資産を「そのまま延長して強化する」のではなく、「どの部分が統制レイヤーとして再利用できるか」を見極めることが重要である。この棚卸しは、今後の再設計範囲を絞るための判断材料となる。

## 2. 棚卸し表

| 資産 | 判断 | 理由 |
| --- | --- | --- |
| Orchestrator Agent | 凍結・再定義候補 | Governance Coordinatorの参照実装にできる |
| Development Agent | 凍結寄り | 将来はExecutor Adapterに置き換える |
| Mapper | 残す | LLM出力を安全に構造化する中核 |
| Runtime | 残す | Executor非依存の実行メタ情報 |
| Evidence | 残す | 監査・説明責任の中核 |
| Human Summary | 残す | PMO・監査向け価値が高い |
| Audit Log | 残す | Governance Layerの中心 |
| fallback_used | 残す | 安全側挙動の説明に必要 |
| external_api_called | 残す | 外部接続証跡として重要 |
| TestRunner環境分離 | 残す | 個人PoCでも将来構成でも重要 |
| 人間PM承認 | 残す | 統制レイヤーの中心 |
| 禁止操作の明示 | 残す・Policy化 | Dangerous operation controlに昇格 |
| Sprint 1〜6 docs | Archive化 | 学習履歴として残すが現行方針と分離 |
| agent_output.json系 | 残す・名称再検討 | governance artifact schemaに発展可能 |
| workflow.py | 凍結・参照実装化 | 新方針ではAdapter中心に再設計したい |
| tests | 残す | 仕様の安全網として有用 |
| README | 段階的更新 | いきなり全面変更せず、Sprint 6.5方針を追記 |

## 3. AI開発統制レイヤーとして価値が残るもの

以下は、AIコーディングツールの一部ではなく、AI Development Governance Layer の中核資産として残す価値が高い。

- Mapper
- Runtime
- Evidence
- Human Summary
- Audit Log
- fallback_used
- external_api_called
- TestRunner環境分離
- 人間PM承認
- 禁止操作の明示
- agent_output.json系の成果物スキーマ
- QA / Review / Acceptance Check成果物

### なぜ価値が残るのか

- **Mapper** は、AIや外部ツールの不定形な出力を安全に構造化するため、Executor が変わっても価値が落ちにくい。
- **Runtime / Evidence / Audit Log** は、説明責任・監査・再現性の基盤であり、むしろピボット後の方が重要性が高まる。
- **Human Summary** は、PMや監査担当が短時間で判断するための成果物として有用である。
- **fallback_used / external_api_called** は、なぜその挙動になったか、どこまで外部依存したかを示す重要な説明変数となる。
- **TestRunner環境分離** は、安全な検証環境と実行環境の境界を保つ観点で引き続き有効である。
- **人間PM承認 / 禁止操作の明示** は、まさに統制レイヤーの核であり、Policy と Approval State に昇華しやすい。

## 4. 凍結・再設計候補

以下は、そのまま拡張するよりも、Sprint 6.5 以降では凍結または再設計対象として扱うのが妥当である。

- 自作Development Agentを賢くしていく方針
- 自作でコード修正機能を拡張していく方針
- 自作Orchestratorが全ての実行を直接制御する方針
- workflow.pyをそのまま将来の中核にする方針

### 理由

- 既存方針は「自作Agentを中心にAI開発を完結させる」方向に寄りやすく、今回のピボット先である「既存AIツールを統制する薄いレイヤー」とは重心が異なる。
- 開発実行そのものを自作で抱え込むほど、Cline / Claude Code / Cursor / Codex / GitHub Copilot など既存ツール活用の利点を打ち消しやすい。
- workflow.py は学習価値の高い参照実装ではあるが、将来の中核は Adapter 中心・Schema 中心で再設計した方が境界が明確になる。

## 5. 推奨する扱い

Sprint 1〜6 の成果は失敗ではなく、むしろ以下のように再定義して活かせる。

- Agent中心の実装は **参照実装** として残す
- 成果物・監査・承認・Evidence周りは **中核資産** として残す
- ドキュメント群は **Archive / Rationale** として整理する
- 今後の新規実装は **Schema / Adapter / Governance Artifact** を主軸に進める

## 6. まとめ

Existing Asset Inventory の結論は、Sprint 1〜6 の成果のうち、AI実行ロジックそのものよりも、統制・証跡・承認・構造化に関わる資産の方が、Sprint 6.5 以降の価値が高いということである。したがって、既存PoCを全面否定するのではなく、価値が残る部分を Governance Layer の中核として再配置し、Agent実装は凍結または参照実装化して扱う方針が適切である。
