# Sprint 8 Task 4: Agent Freeze and Adapter Strategy

## 1. 目的

本ドキュメントの目的は、既存AIスクラムチームPoCで作ってきたAgent実装を、今後どのように扱うか整理することである。

- 既存AIスクラムチームPoCのAgent実装を、今後どう扱うかを整理する
- 自作Agent本体を高度化する方向ではなく、Governance Layer の参照実装・設計資産として再解釈する
- 将来の外部Executor / Connector / DevOps / Audit Store / LLM差し替えに備え、Adapter化する範囲を明確にする

Sprint 8 Task 1〜3 では、既存成果物と新 Governance Schema の対応、Runtime / Evidence / Audit Event への分離、Human Summary / QA / Policy / Approval の責務整理を行った。本タスクではその延長として、既存Agent実装そのものを「今後の主役」として育て続けるのではなく、Governance Layer を設計するうえでの参照実装として位置づけ直す。

## 2. 前提

本タスクの前提は以下のとおりである。

- 既存Agent実装は当面「参照実装・凍結寄り」として扱う
- 自作Development Agentを賢くして、Cline / Claude Code / Cursor / Codex / GitHub Copilot と競争する方向には進めない
- 既存AI開発ツールは、将来の Executor として扱う
- MCP / Workato / iPaaS / n8n / Dify / 社内API などは、将来の Connector 候補として扱う
- GitHub / GitHub Actions / Azure DevOps / GitHub Enterprise などは、将来の DevOps Adapter 候補として扱う
- OpenAI / Anthropic / Gemini / Local LLM などは、将来の LLM Adapter 候補として扱う
- 今回は設計ドキュメント作成のみであり、Adapter実装はしない

加えて、Sprint 7 の Schema First 方針と Sprint 8 Task 1〜3 の整理を前提に、既存PoCの価値は「AIが直接コードを書くこと」そのものよりも、「AIや外部Executorの結果を承認・証跡・QA・監査に載せる設計知見」にあるとみなす。

## 3. 既存Agent実装の位置づけ

既存実装は、これまでPoCの実行本体として機能してきたが、今後は Governance Layer を設計するための参照実装・比較対象・原型として位置づける。

| 既存要素 | これまでの役割 | 今後の位置づけ |
| --- | --- | --- |
| Orchestrator Agent | Work Itemをタスクへ分解 | 参照実装・外部Executor取り込み時の比較対象 |
| Development Agent | 実装計画を生成 | 参照実装・将来Executor出力のサンプル比較対象 |
| LLMClient | LLM呼び出し抽象化 | 将来LLM Adapterの原型 |
| AgentRuntime | 実行モード・LLM有無・fallback等の保持 | Runtime schema設計の原型 |
| Mapper | LLM出力を構造化・fallback制御 | 外部Executor出力正規化の重要資産 |
| Fallback | LLM失敗時の安全側動作 | Governance Layerの安全設計として継続 |
| Human Summary | 人間PM向け説明 | Governance Layerの説明責任の中心 |
| Audit Log | 実行証跡 | Audit Event設計の原型 |
| QA / Review / Acceptance | 品質・受入確認 | QA Result設計の原型 |
| TestRunner環境分離 | 実API混入防止 | 外部Executor取り込み時にも継続すべき安全設計 |

要点として、既存Agent実装は「これからも機能拡張して戦う製品本体」ではなく、「どのような成果物・証跡・説明責任が必要かを示す設計資産」として再解釈する。

## 4. 凍結寄りに扱う範囲

今後は、以下の範囲を凍結寄りに扱う。

- Orchestrator Agentをさらに高度な自律タスク分解Agentへ進化させることは、当面止める
- Development Agentを本格的なAIコーディングエージェントへ進化させることは、当面止める
- Code Modifierを実コード変更主体として発展させることは、当面止める
- 自作Agentでcommit / push / merge / 実PR作成 / Azure操作 / SaaS操作 / DB操作 / 本番操作を行う方向には進めない
- LLMプロンプト改善によるAgent高度化より、外部Executor結果の取り込み・正規化を優先する
- 既存Agent出力は、参照サンプル・schema検討材料として残す

| 凍結寄りにする範囲 | 理由 | 今後の扱い |
| --- | --- | --- |
| Orchestrator Agentの高度化 | 既存AI開発ツールと競争しないため | 参照実装として保持 |
| Development Agentの高度化 | Cline等が下位Executorとして強いため | 既存出力をサンプル化 |
| 自作Code Modifier強化 | 実装実行は外部Executorに寄せるため | Governance対象として扱う |
| 実DevOps操作 | 安全性・既存基盤活用のため | DevOps Adapter候補へ移譲 |
| SaaS/DB操作 | 誤操作リスクが高いため | Connector Adapter候補へ移譲 |

ここでいう「凍結寄り」とは、削除することではない。既存実装は保持しつつ、主たる投資先を自作Agent高度化から Adapter境界の整理と外部Executor取り込みへ移す、という意味である。

## 5. 継続して価値がある範囲

一方で、既存PoCの中には Governance Layer に引き継いで継続的に価値がある要素がある。

- Runtime
- Evidence
- Mapper
- Fallback
- Human Summary
- Audit Log / Audit Event
- QA / Review / Acceptance
- Approval
- Policy Decision
- TestRunner環境分離
- 禁止操作の明示
- JSON / Markdown成果物管理
- schema validation test

| 継続資産 | 理由 | Governance Layerでの使い方 |
| --- | --- | --- |
| Runtime | 実行文脈を説明できる | `runtime.schema.json` に対応 |
| Evidence | 採用根拠を説明できる | `evidence.schema.json` に対応 |
| Mapper | 非構造出力を安全に扱える | 外部Executor出力正規化に応用 |
| Fallback | 失敗時に安全側へ倒せる | Runtime / Evidence / Human Summaryに反映 |
| Human Summary | 人間PMが理解できる | Markdown維持 |
| Audit Log | 監査証跡になる | `audit_event.schema.json` へ対応 |
| QA / Review / Acceptance | 品質ゲートになる | `qa_result.schema.json` へ対応 |
| Policy Decision | 禁止操作・許可操作を説明できる | `policy_decision.schema.json` に対応 |
| Approval | 人間PM承認を保持できる | `approval.schema.json` に対応 |

特に Mapper / Fallback / Runtime / Evidence の考え方は、外部Executorを取り込むときにこそ重要になる。外部ツールの出力をそのまま信頼するのではなく、構造化・根拠化・安全側フォールバックという既存PoCの知見を、そのまま Governance Layer の中核に残せるためである。

## 6. 将来Adapter化する範囲

今後の差し替え可能性を明確にするため、Adapter化候補を以下のように整理する。

### 6.1 Executor Adapter

対象候補:

- Cline
- Claude Code
- Cursor
- Codex
- GitHub Copilot
- Devin系ツール
- ローカルスクリプト
- 手動実行ログ

役割:

- 外部AI開発ツールや実行結果を Governance Layer に取り込む
- 実行ログ / git diff / test result / generated artifact を受け取る
- 直接信頼せず、schemaへ正規化する

### 6.2 Connector Adapter

対象候補:

- MCPサーバー
- n8n
- Dify
- Workato / Workato One / Enterprise MCP
- iPaaS
- 社内API
- SaaS API
- DB / DWH

役割:

- 外部システム接続を抽象化する
- SaaS / DB / 社内API操作は、明示承認とPolicy Decisionを前提に扱う
- 個人PoCでは依存しないが、将来候補として残す

### 6.3 DevOps Adapter

対象候補:

- GitHub
- GitHub Actions
- Azure DevOps
- GitHub Enterprise
- CI/CD基盤

役割:

- PR / CI / test / branch / approval / environment protection を扱う
- commit / push / merge / 実PR作成は現PoCでは実施しない
- 将来はPolicy Decision / Approvalと連携する

### 6.4 Audit Store Adapter

対象候補:

- ローカルJSONL
- Git管理されたaudit log
- DB
- DWH
- SIEM
- 監査基盤
- 企業向けガバナンス製品

役割:

- Audit Eventを保存・検索・追跡する
- まずはJSONLで十分
- 将来は企業向け監査基盤へ差し替え可能にする

### 6.5 LLM Adapter

対象候補:

- OpenAI
- Anthropic
- Gemini
- Azure OpenAI
- Local LLM

役割:

- LLM呼び出しを抽象化する
- API key / secretは保存しない
- LLM出力は直接採用せず、Mapper / Evidence / Fallbackを通す

## 7. Adapter境界の整理

Governance Layer における受け皿を明確にするため、各Adapterの入力・出力・注意点を以下に整理する。

| Adapter | 入力 | 出力 | Governance Layerでの受け皿 | 注意点 |
| --- | --- | --- | --- | --- |
| Executor Adapter | 実行ログ、diff、test result | normalized executor result | Runtime / Evidence / AI Artifact / QA Result / Audit Event | 外部Executor成功を過信しない |
| Connector Adapter | SaaS/API/DB操作要求・結果 | normalized connector event | Policy Decision / Approval / Audit Event / Evidence | 明示承認なしに危険操作しない |
| DevOps Adapter | PR/CI/branch/test結果 | normalized devops event | Policy Decision / Approval / QA Result / Audit Event | commit/push/mergeは現PoCで禁止 |
| Audit Store Adapter | audit event | persisted audit record | Audit Event | raw secretを保存しない |
| LLM Adapter | prompt相当の指示・context | mapped structured result | AI Artifact / Evidence / Runtime | raw prompt/responseは保存しない |

重要なのは、Adapterの出力先を各ツール固有形式にせず、あくまで Runtime / Evidence / AI Artifact / Policy Decision / Approval / QA Result / Audit Event という共通の Governance Schema 側に寄せることである。

## 8. 既存実装と将来Adapterの対応表

既存実装や概念を、将来どのAdapterまたはSchemaへ再配置していくかを以下に整理する。

| 既存実装/概念 | 将来Adapter/Schema | 方針 |
| --- | --- | --- |
| Orchestrator Agent | Executor Adapter / AI Artifact | 参照実装として保持し、将来は外部Executor出力に置き換える |
| Development Agent | Executor Adapter / AI Artifact | 実装計画生成の参照例として保持 |
| LLMClient | LLM Adapter | 抽象化の原型として活用 |
| AgentRuntime | Runtime Schema | 実行文脈の原型として継続 |
| Mapper | Executor Adapter / LLM Adapter | 出力正規化の中核として継続 |
| TestRunner | QA Result / DevOps Adapter | 将来CI結果取り込みと接続 |
| Summary Generator | Human Summary / AI Artifact | 説明責任の中心として継続 |
| Audit Store | Audit Store Adapter / Audit Event | JSONL等の保存基盤へ発展可能 |
| Policy / Approval | Policy Decision / Approval Schema | 危険操作制御の中心として継続 |

この対応表の意味は、既存実装を無効化することではなく、「どの責務を残し、どの責務を将来差し替えるか」を明確にすることである。既存Agentの役割をそのまま延長するのではなく、責務ごとに Adapter または Schema に再配置する。

## 9. Sprint 9 外部Executor取り込みPoCへの示唆

Sprint 9 に向けて、最初の外部Executor取り込みPoCは以下の方針で進めるのが妥当である。

- 最初の外部Executor取り込み候補は Cline実行ログ / git diff / pytest結果 とする
- いきなりClineをAPI連携するのではなく、まずはログ・diff・テスト結果を手動またはファイルベースで取り込む
- 取り込んだ結果を以下に正規化する

  - `runtime.json`
  - `evidence.json`
  - `audit_event.jsonl`
  - `ai_artifact.json`
  - `qa_result.json`
  - `human_summary.md`

- Sprint 9では、Executor Adapterの本格実装ではなく、Executor取り込みサンプルの作成を優先する
- 主張は「自作Agentがコードを書ける」ではなく、「既存AI開発ツールの結果をGovernance Layerに載せられる」である

特に重要なのは、Cline や類似ツールの出力を raw のまま保存して終わりにせず、Runtime / Evidence / Audit / QA / Human Summary へ責務分離して取り込むことである。これにより、Executor が何であっても統制・承認・監査の中心構造を変えずに運用できる。

## 10. やらないこと

本タスクおよび現時点の方針として、以下は行わない。

- 既存Agentをさらに自律化しない
- Development Agentを本格的なAIコーディングツールにしない
- Cline / Claude Code / Cursor / Codex / GitHub Copilot と競争しない
- 現PoCでは commit / push / merge / 実PR作成をしない
- 現PoCでは Azure / SaaS / DB / 本番環境操作をしない
- Workato / Azure DevOps / GitHub Enterprise を今すぐ実装依存にしない
- Adapterの本格実装は今回行わない
- 変換ロジックは今回行わない

## 11. 未決事項

Sprint 8 Task 4 時点の未決事項は以下のとおりである。

- Executor Adapter Interface の最小入力形式
- Cline実行ログの最小取り込み形式
- git diffをartifactとして持つか、Evidence参照に留めるか
- test resultの保存粒度
- Audit Storeを当面JSONLにするか
- DevOps AdapterをGitHub先行にするかAzure DevOps先行にするか
- Workato / MCP / iPaaS をどの段階で検証対象にするか
- LLM Adapterを既存 `LLMClient` から発展させるか、新規境界として切るか
- 既存repo継続か新repo化かの判断タイミング

これらは、Sprint 9 で最小の外部Executor取り込みサンプルを作る中で、どこまで schema 側で吸収できるか、どこから Adapter Interface を先に固定すべきかを見ながら詰めるのが現実的である。

## 12. 完了判定

```text
Sprint 8 Task 4では、既存Agent実装を参照実装・凍結寄りとして扱う範囲と、将来Adapter化する範囲を整理した。
これにより、AIコーディング実行本体を自作し続けるのではなく、既存AI開発ツールの結果を Governance Layer に取り込む方向性が明確になった。
Sprint 9では、外部Executor結果をファイルベースで取り込み、Runtime / Evidence / Audit / QA / Human Summaryへ正規化するPoCへ進む準備が整った。
```
