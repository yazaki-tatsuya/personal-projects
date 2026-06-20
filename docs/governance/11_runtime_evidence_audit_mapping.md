# Sprint 8 Task 2: Runtime / Evidence / Audit Event Mapping

## 1. 目的

本ドキュメントの目的は、既存AIスクラムチームPoC成果物から、Governance Schemaの中核である `runtime.schema.json` / `evidence.schema.json` / `audit_event.schema.json` へどう分離・正規化するかを整理することである。

特に以下を明確にする。

- 既存AIスクラムチーム成果物から Runtime / Evidence / Audit Event へ分離する方針を整理する
- 旧 `agent_output.json` 系成果物をそのまま使い続けるのではなく、実行文脈・根拠・監査イベントに分解して扱う
- Sprint 9 で外部Executor結果を取り込むための正規化方針を準備する

今回の主眼は、既存PoCの価値ある情報を「どこに残すべきか」を責務ごとに明確にし、外部Executor取り込み時にも再利用できる共通ルールを作ることである。

## 2. 前提

本タスクの前提は以下のとおりである。

- 今回は設計ドキュメント作成のみであり、変換ロジックは実装しない
- 既存Agent実装は当面「参照実装・凍結寄り」として扱う
- 自作Development Agentを高度化する方向には進めない
- Runtime / Evidence / Audit Log / Human Summary / Mapper / Fallback / Approval / QA成果物は Governance Layer の重要資産として残す
- 外部Executorの出力は直接信頼せず、Governance Schemaへ正規化する
- raw prompt / raw response / secret / api key 等は保存しない

加えて、Sprint 7 で整備した Schema First 方針を踏まえ、保存先よりも「責務ごとに意味を分離した型」を優先する。

また、現在のschemaに存在しないが将来必要になりそうな情報は、無理にトップレベル項目へ拡張せず、当面は `metadata` に退避するか未決事項として管理する。

## 3. Runtime / Evidence / Audit Event の責務境界

3つのschemaの責務境界は以下のとおりである。

| 区分 | 主な役割 | 含める情報 | 含めない情報 |
| --- | --- | --- | --- |
| Runtime | 実行文脈 | 実行モード、実行主体、LLM使用有無、外部API呼び出し有無、fallback有無、開始/終了時刻、対象executor | 生成物本文、詳細な判断根拠、秘密情報 |
| Evidence | 判断・生成・採用の根拠 | 参照した成果物、採用理由、mapper成功/失敗、fallback理由、テスト結果参照、diff参照 | raw prompt、raw response、secret、api key |
| Audit Event | 監査可能な時系列イベント | 承認、実行開始、実行完了、fallback発生、テスト実行、QA完了、禁止操作ブロック | 大きな成果物本文、長文ログ全文、秘密情報 |

責務境界を一文で言うと、以下になる。

- Runtime は「この実行はどういう条件で走ったか」
- Evidence は「なぜこの結果を採用できるのか」
- Audit Event は「いつ何が起きたか」

同じ事象が複数schemaに現れる場合でも、意味を分けて保持する。

例: fallback発生

- Runtime: `fallback_used = true`、`fallback_reason` に要約を保持
- Evidence: fallbackした理由、mapper失敗やLLM失敗の要約、採用判断の根拠を保持
- Audit Event: fallbackが発生した事実をイベントとして記録

この分離により、1つの現象を「状態」「根拠」「出来事」の3視点で追跡できる。

## 4. Runtime への変換方針

Runtime は、既存成果物に混在している runtime 情報や workflow 実行文脈を、`schemas/governance/runtime.schema.json` に合わせて正規化する。

現在のschemaで重要なのは、`execution_mode` / `actual_execution_mode` / `executor_type` / `executor_name` / `provider` / `model` / `external_api_called` / `started_at` / `finished_at` / `status` / `success` / `fallback_used` / `fallback_reason` / `usage` / `finish_reason` / `error` / `metadata` である。

注意点として、既存PoCでは `llm_provider` / `llm_model` という表現が多いが、Governance Schema ではトップレベル項目名は `provider` / `model` である。よって変換時は schema 名を優先し、旧名称は必要に応じて `metadata.original_runtime_keys` などに残す。

| 既存情報 | Runtime項目候補 | 変換方針 | 備考 |
| --- | --- | --- | --- |
| `AgentRuntime.mode` | `execution_mode` | 期待された実行モードとして保持 | `mock` / `llm` など |
| 実際の実行経路 | `actual_execution_mode` | 実際に採用された経路を保持 | `llm` / `mock_fallback` / `workflow` など |
| `agent.name` | `executor_name` | 現在の agent 名、将来の外部Executor名を保持 | `orchestrator-agent` / `development-agent` / `cline` など |
| agent種別 / workflow種別 | `executor_type` | schema enum に正規化 | 現行Agentは主に `ai_executor`、workflowは `workflow_engine` |
| `llm_provider` | `provider` | LLM使用時は provider を保持 | API key は保存しない |
| `llm_model` | `model` | LLM使用時のみ保持 | モデル名のみ保持 |
| `llm_success` | `success` / `status` / `metadata.llm_success` | 実行全体成功とLLM成功を分ける | schema上の `success` は実行結果、LLM局所結果は `metadata` に退避可 |
| `fallback_used` | `fallback_used` | fallback発生有無として保持 | 理由は `fallback_reason` と Evidence にも残す |
| `llm_error` | `error` / `fallback_reason` | 秘密情報を除去した要約へ変換 | raw response は保存しない |
| `external_api_called` | `external_api_called` | 外部API呼び出し有無として保持 | TestRunner/Mockでは `false` を期待 |
| `usage` | `usage` | token等の要約だけ保持 | 使用量要約のみ |
| `finish_reason` | `finish_reason` | 正規化して保持 | `completed` / `fallback` / `tool_stopped` 等へ寄せる |
| `created_at` や監査ログ時刻 | `started_at`, `finished_at` | 最も妥当な開始/終了時刻を採用 | 開始が取れない場合は未決扱い、初回は近似値でも可 |
| `status` | `status` | schema enum に正規化 | `completed` / `failed` / `partial` など |
| ローカル/CI/テスト環境情報 | `metadata.environment` | schemaに専用項目がないため metadata へ | 将来必要なら独立項目化候補 |
| 実行主体の補足 | `metadata` | `agent_role`、`workflow_phase`、`source_artifact` 等を保持 | 非機密のみ |

Runtime へ載せるべき基本方針は以下である。

- Runtime は「採用理由」ではなく「実行条件」を持つ
- 実行主体は `executor_name` と `executor_type` で表現する
- LLM利用時も prompt 本文や response 本文は保持しない
- 実行経路差分は `execution_mode` と `actual_execution_mode` の差で表現する
- fallback の有無は Runtime の中で必須級に扱う

既存PoCに存在するが schemaに直接ない項目の扱いは以下とする。

- `agent_name` は `executor_name` に統合
- `environment` は当面 `metadata.environment` に格納
- `llm_success` は `status` / `success` と完全一致しないことがあるため、必要なら `metadata.llm_success` に保持
- `started_at` が既存成果物だけでは不足する場合は、`audit_log.jsonl` の開始イベントから補完する

## 5. Evidence への変換方針

Evidence には、判断・生成・採用の根拠を載せる。成果物本文そのものではなく、「何を根拠にしたか」「なぜその判断に至ったか」を、秘密情報を含まない要約と参照で持つ。

現行 schema では、`evidence_id` / `evidence_type` / `source_type` / `source_name` / `source_ref` / `summary` / `is_sensitive` / `redaction_status` / `created_at` / `metadata` が中心になる。

ユーザーが求める `claim` / `reason` / `confidence` / `mapper result` / `fallback reason` / `test result reference` / `diff reference` / `qa result reference` / `approval reference` は、そのまま専用トップレベル項目としては存在しない。したがって、当面は以下の原則で保持する。

- 主張・採用理由・fallback理由は `summary` に要約
- `confidence` は必要なら `metadata.confidence` に格納
- mapper結果、diff参照、test参照、approval参照は `source_ref` と `metadata` で表現

| 既存情報 | Evidence項目候補 | 変換方針 | 備考 |
| --- | --- | --- | --- |
| Mapper成功 | evidence item | LLM出力を構造化できた根拠として保持 | raw response は保存しない |
| Mapper失敗 | evidence item | fallback判断の根拠として保持 | エラー概要のみ |
| fallback理由 | evidence item | mock fallback採用理由として保持 | Runtimeにも `fallback_used` を保持 |
| pytest結果 | evidence item | 品質確認根拠として保持 | 詳細ログ全文ではなく要約・参照 |
| git diff | evidence item | 変更内容確認の根拠として保持 | diff本文を持つか参照にするかは未決 |
| Human Summary | evidence reference | 人間向け説明への参照として保持 | Markdownは維持 |
| Approval Log | evidence reference | 承認根拠として保持 | Approval schema と連携 |
| acceptance criteria | evidence item | 何を満たすべきだったかの根拠として保持 | `evidence_type=acceptance_criteria` 候補 |
| work item | evidence item | 要求元の根拠として保持 | `evidence_type=work_item` |
| policy result | evidence item | 禁止操作や承認必須判断の根拠として保持 | `evidence_type=policy_decision` |
| qa report / code review / acceptance check | evidence item | 採用・未採用判断の補助根拠として保持 | `evidence_type=qa_result` 候補 |

Evidence の設計方針は以下とする。

- Evidence は「証跡・根拠」だが、秘密情報や生LLM入出力を置く場所ではない
- raw prompt / raw response / raw text / system prompt は保存しない
- 長文ログ全文より、要約・参照・ID連携を優先する
- 原本ファイルがある場合は `source_name` / `source_ref` を優先し、本文の重複保存を避ける

Evidence の具体例は以下のように整理できる。

- `task_breakdown.agent_output.json` の `evidence` 配列にある `work_item:12345`、`acceptance_criteria:3`、`llm_mapped:sprint5_patch4`
- `implementation_plan.agent_output.json` における fallback 由来の判断要約
- `test_result.json` から得られる `pytest -q` 実行結果要約
- `git_diff.patch` や `modified_files.json` を参照する変更確認根拠
- `approval_log.json` による人間PM承認の記録

Evidence では、以下のような整理を推奨する。

- 1つの大きな成果物に対して Evidence を1件だけ作るのではなく、採用判断に意味のある粒度で分割する
- ただし細かくしすぎると運用不能になるため、Sprint 9 では「work item」「acceptance criteria」「diff」「test」「approval」「policy」「QA」程度を最小共通単位とする

## 6. Audit Event への変換方針

Audit Event には、時系列で追跡すべき出来事を記録する。重要なのは「1イベント = 1行」で JSONL 化しやすい粒度を保つことである。

現行 schema の `event_type` enum は以下に限定されている。

- `task_created`
- `approval_requested`
- `approval_recorded`
- `executor_started`
- `executor_completed`
- `artifact_created`
- `policy_evaluated`
- `qa_completed`
- `audit_recorded`
- `workflow_completed`

そのため、既存 `audit_log.jsonl` や Sprint 9 の外部Executorログに含まれる細かいイベントは、まずは最も近い `event_type` に正規化し、詳細は `action` と `metadata` に載せる。

| イベント | Audit Event化する理由 | 主な項目 | 備考 |
| --- | --- | --- | --- |
| workflow started | ワークフロー開始の証跡 | `timestamp`, `actor_name`, `target_ref`, `action` | 現行schemaでは `audit_recorded` または将来拡張候補 |
| approval requested | 人間PM判断待ちの証跡 | `timestamp`, `actor_name`, `target_ref`, `approval_ref` | schemaの `approval_requested` を使用 |
| approval granted | 人間PM承認の証跡 | `timestamp`, `actor_name`, `approval_ref`, `action` | `event_type=approval_recorded`, `result=success` |
| approval denied | 却下判断の証跡 | `timestamp`, `actor_name`, `approval_ref`, `action` | `event_type=approval_recorded`, `result=blocked` などで表現 |
| agent started | Agent実行開始の証跡 | `timestamp`, `actor_name`, `runtime_ref`, `action` | `event_type=executor_started` |
| agent completed | Agent実行完了の証跡 | `timestamp`, `actor_name`, `status`, `artifact_refs` | `event_type=executor_completed` |
| llm called | LLM利用の事実 | `timestamp`, `actor_name`, `runtime_ref`, `metadata.provider` | 現行schemaでは `executor_started`/`executor_completed` の `action` に寄せる |
| mapper completed | 構造化完了の証跡 | `timestamp`, `actor_name`, `evidence_refs`, `artifact_refs` | 現行schemaでは `artifact_created` または `audit_recorded` |
| mapper failed | fallback前提の重要証跡 | `timestamp`, `actor_name`, `runtime_ref`, `result` | 現行schemaでは `audit_recorded` + `action=mapper_failed` |
| fallback used | fallback発生の監査証跡 | `timestamp`, `reason`, `runtime_ref` | `event_type=audit_recorded` または `executor_completed` + `metadata.fallback_used=true` |
| test started | 品質確認開始の証跡 | `timestamp`, `actor_name`, `action` | 現行schemaでは `audit_recorded` 候補 |
| test completed | 品質確認の証跡 | `timestamp`, `action`, `result`, `artifact_refs` | 現行schemaでは `qa_completed` |
| qa completed | QA完了の証跡 | `timestamp`, `artifact_refs`, `evidence_refs` | `event_type=qa_completed` |
| review completed | レビュー完了の証跡 | `timestamp`, `artifact_refs`, `action` | `event_type=qa_completed` + `action=review_completed` |
| acceptance completed | 受入確認完了の証跡 | `timestamp`, `artifact_refs`, `action` | `event_type=qa_completed` + `action=acceptance_completed` |
| policy checked | Policy判定実施の証跡 | `timestamp`, `policy_decision_ref`, `result` | `event_type=policy_evaluated` |
| prohibited operation blocked | 禁止操作の統制証跡 | `timestamp`, `policy_decision_ref`, `action`, `result` | `event_type=policy_evaluated`, `result=blocked` |
| human summary generated | 人間向け説明作成の証跡 | `timestamp`, `artifact_refs`, `action` | `event_type=artifact_created` 候補 |
| executor result imported | Sprint 9以降の外部Executor取り込み証跡 | `timestamp`, `actor_name`, `artifact_refs`, `action` | 現行schemaでは `audit_recorded` か `artifact_created` |

Audit Event の注意点は以下である。

- Audit Event は JSONL 化しやすい単位で考える
- 1イベント = 1行にしやすい粒度を意識する
- 大きな成果物本文や長文ログ全文は Audit Event に直接入れない
- secret / api key / raw prompt / raw response は保存しない

既存 `audit_log.jsonl` では `work_item_fetched`、`agent_executed`、`policy_checked`、`tests_executed`、`summary_generated` などの細かいイベント名が使われている。Sprint 9 以降は、それらを Governance Schema 側の限定 enum に合わせて以下のように丸める。

- `agent_executed` → `executor_completed`
- `policy_checked` → `policy_evaluated`
- `tests_executed` → `qa_completed`
- `summary_generated` → `artifact_created`
- `approval_recorded` → `approval_recorded`

詳細な元イベント名は `metadata.original_event_type` に保持するのが安全である。

## 7. 既存成果物からの抽出方針

既存成果物ごとに、Runtime / Evidence / Audit Event へどう切り出すかを以下に整理する。

| 既存成果物 | Runtimeに切り出す情報 | Evidenceに切り出す情報 | Audit Eventに切り出す情報 |
| --- | --- | --- | --- |
| `task_breakdown.agent_output.json` | Orchestrator実行モード、実実行経路、LLM使用有無、外部API有無、fallback有無 | タスク分解採用理由、`work_item:*`、`acceptance_criteria:*`、mapper結果 | Orchestrator開始/完了、mapper完了、fallback発生 |
| `implementation_plan.agent_output.json` | Development Agent実行モード、LLM使用有無、fallback有無 | 実装計画採用理由、fallback理由、参照した acceptance criteria | Development Agent開始/完了、fallback発生 |
| Human Summary (`human_summary.md`) | 生成有無、生成主体、生成時刻の近似参照 | 説明対象artifactへの参照、説明責任の根拠 | `summary generated` 相当の artifact/event |
| Audit Log (`audit_log.jsonl`) | 既存runtime参照、開始/終了時刻補完 | 既存evidence参照、イベント由来の補助根拠 | `audit_event` へ再構成 |
| QA Result (`qa_report.md`, `code_review.md`, `acceptance_check.json`, `test_result.json`) | 実行環境、テスト実行有無、実行成否 | QA判定根拠、pytest結果参照、diff参照、受入判断理由 | `qa completed` / `test completed` / `review completed` / `acceptance completed` |
| Approval Log (`approval_log.json`) | 承認状態、承認記録時刻 | 承認理由・承認範囲 | `approval requested` / `approval granted` / `approval denied` |
| Policy Result (`policy_result.json`) | policy実行有無、承認要否の実行文脈 | 禁止操作判断の根拠、許可条件 | `policy checked` / `blocked` |
| `git_diff.patch` | 変更有無、対象repoや対象ファイルの補助情報 | diff参照、変更理由、レビュー根拠 | `diff captured` / `artifact created` 相当 |
| `test_result.json` | `status`、実行コマンド、実行時刻の参照 | pass/fail要約、テスト結果参照 | `test completed` |
| `modified_files.json`, before/after snapshot | 変更対象の補助情報 | 変更範囲・比較根拠 | `artifact created` |

補足として、既存 `agent_output.json` 系成果物は「成果物本体」「runtime」「evidence」が1つの JSON に混在している。このため新 Governance Schema では、以下の分離を基本ルールとする。

- `summary` や `outputs` の本文は主に `ai_artifact` 側の責務
- `runtime` ブロックは `runtime` へ
- `evidence` 配列や採用理由は `evidence` へ
- 実行の前後関係は `audit_event` へ

## 8. 外部Executor取り込み時の適用方針

Sprint 9 で Cline / Claude Code / Cursor / Codex / GitHub Copilot などの実行結果を取り込む場合の方針は以下とする。

- 外部Executorの実行ログは、そのまま信頼せず Governance Schemaへ正規化する
- Executor固有形式は `metadata` または参照として扱い、中心schemaを汚さない
- Cline実行ログ / git diff / test result から最低限以下を作る
  - `runtime.json`
  - `evidence.json`
  - `audit_event.jsonl`

さらに、Runtime / Evidence / Audit Event への最低限の載せ方は以下とする。

- Runtime には executor名、実行モード、外部API有無、status を載せる
- Evidence には diff参照、test result参照、採用理由、fallback有無を載せる
- Audit Event には import開始、import完了、test完了、policy確認などを載せる

| 外部Executor入力 | Runtime | Evidence | Audit Event |
| --- | --- | --- | --- |
| Cline実行ログ | `executor_name`, `status`, `started_at` / `finished_at` | 実行結果要約、参照ログID | executor result imported |
| git diff | 変更有無、対象repo | diff参照、変更理由 | diff captured |
| pytest結果 | test実行有無、`status` | test result参照、pass/fail要約 | test completed |
| 人間承認 | approval scope の補助文脈 | 承認理由・範囲 | approval granted |

外部Executor取り込み時の基本原則は以下である。

1. 外部ログを raw のまま保存して終わらせない
2. Runtime / Evidence / Audit Event に責務分離してから保存する
3. 外部Executor固有キーは `metadata` に退避する
4. 中核schemaの意味を Executor 依存にしない

たとえば Cline の場合、以下のように整理できる。

- Cline がどの executor として動いたか → Runtime
- Cline 実行結果を採用した理由、diff や test がどう裏づけたか → Evidence
- Cline 結果をいつ取り込み、いつQAを通したか → Audit Event

## 9. 変換しない情報・保存しない情報

以下は保存しない。

- `api_key`
- `secret`
- `password`
- raw prompt
- system prompt
- raw LLM response
- raw text
- 長大な生ログ全文
- 不要な個人情報
- `.env` 内容
- 認証トークン
- SaaS / DB の機密接続情報

以下は変換しない、または参照に留める。

- 外部Executor固有の冗長ログ
- LLMの詳細なプロンプト全文
- 差分全文をEvidenceに埋め込むかどうかは未決
- テストログ全文は要約または参照を優先

追加方針として、以下も徹底する。

- 監査可能性のために「何も残さない」のではなく、非機密な要約・参照・ID連携を残す
- 機密性のために「全部残す」のではなく、用途に必要な最小限のみ残す

## 10. 未決事項

現時点の未決事項は以下のとおりである。

- Evidence の粒度
- Audit Event の粒度
- diff本文をEvidenceに持つか、ファイル参照にするか
- pytestログ全文を保存するか、要約にするか
- Human Summaryをschema化するか、Markdown維持にするか
- 外部Executorログの最小共通形式
- Runtime に executor固有情報をどこまで持たせるか
- Audit Event を JSONL としてどこに保存するか
- `jsonschema` 導入タイミング
- 変換ロジック実装の開始タイミング

加えて、現行schemaに関しては以下の論点もある。

- `runtime.schema.json` の `provider` / `model` と、既存PoCの `llm_provider` / `llm_model` の差をどこまで吸収するか
- `evidence.schema.json` に `claim` / `reason` / `confidence` を将来追加するか
- `audit_event.schema.json` の `event_type` enum を Sprint 9 以降にどこまで細分化するか

## 11. 完了判定

```text
Sprint 8 Task 2では、既存AIスクラムチーム成果物から Runtime / Evidence / Audit Event へ情報を分離する方針を整理した。
これにより、Sprint 8後続タスクで Human Summary / QA / Policy との関係を整理し、Sprint 9で外部Executor結果を Governance Layer に正規化する準備が進んだ。
```
