# Sprint 7: Schema First Design

## 1. 目的

- AI Development Governance Layerの中核スキーマを定義する
- Executor / Connector / DevOps / Audit Store / LLMを差し替えても、承認・証跡・QA・監査の型を維持する
- Sprint 7では外部ツール接続に進まず、まずスキーマを固定する

## 2. スキーマ一覧

| Schema                      | Purpose                  |
| --------------------------- | ------------------------ |
| runtime.schema.json         | 実行メタ情報                   |
| evidence.schema.json        | 判断・生成の根拠                 |
| approval.schema.json        | 人間承認                     |
| audit_event.schema.json     | 監査イベント                   |
| ai_artifact.schema.json     | AI成果物                    |
| policy_decision.schema.json | Policy判定                 |
| qa_result.schema.json       | QA / Review / Acceptance |

## 3. 設計原則

- Tool-independent
- Schema-first
- Artifact-centric
- Human approval as first-class data
- Policy before dangerous operations
- Raw prompt / raw response非保存
- Adapter output normalization
- Future enterprise replacement

## 4. 個人PoCと将来Enterpriseの関係

- 個人PoCではJSON / Markdownで保存する
- 将来はDB / DWH / 監査基盤へ移行可能
- 個人PoCではCline / Claude Code等の結果を取り込む
- 将来はWorkato / Azure DevOps / GitHub Enterprise / ServiceNow等をAdapter経由で接続する
- スキーマはその差し替えに耐える抽象レイヤーとして維持する

Sprint 7時点では、個人PoCの保存先はローカルファイルで十分である。重要なのは保存先ではなく、Runtime / Evidence / Approval / Audit Event / AI Artifact / Policy Decision / QA Result が一貫した型で表現されることである。

このため、当面は JSON Schema と example JSON を整備し、後続Sprintで Executor Adapter や Connector Adapter が増えても、同じ抽象レイヤーに正規化して蓄積できる状態を目指す。

## 5. Sprint 7で実施しないこと

- Cline実行
- Claude Code実行
- Codex実行
- GitHub API実接続
- Workato接続
- Azure DevOps接続
- MCPサーバー実接続
- 実PR作成
- commit / push / merge
- 本番操作

## 6. 次アクション候補

- JSON Schema validationテスト追加
- 既存agent_output.jsonから新スキーマへの対応表作成
- Cline実行結果取り込みPoC
- Claude Code実行結果取り込みPoC
- GitHub Actions結果取り込みPoC
- 将来的な新repo化判断
