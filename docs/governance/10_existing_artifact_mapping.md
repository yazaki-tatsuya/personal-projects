# Sprint 8 Task 1: Existing Artifact Mapping

## 1. 目的

Sprint 8 Task 1 の目的は、Sprint 7 で定義した Governance Schema と、既存 AIスクラムチームPoC で生成してきた成果物の対応関係を整理することである。

特に以下を明確にする。

- Sprint 7 で定義した Governance Schema と、既存 AIスクラムチーム成果物の対応関係を整理する
- 既存資産を捨てずに、Governance Layer の資産として再解釈する
- Sprint 9 で外部 Executor の実行結果を取り込む前に、既存成果物の意味を整理する

本タスクでは、まだ既存成果物を新Schemaへ変換しない。先に「何が何を意味していたのか」「今後どのSchemaに正規化するのか」を言語化し、移行の入力地図を作ることを優先する。

## 2. 前提

本対応表は、Sprint 6.5〜7 で整理されたピボット方針を前提にする。

- 既存Agent実装は当面「参照実装・凍結寄り」として扱う
- 自作Development Agentを賢くしていく方向はいったん止める
- ただし、Runtime / Evidence / Human Summary / Audit Log / Mapper / Fallback / Approval / QA成果物は重要資産として残す
- Cline / Claude Code / Cursor / Codex / GitHub Copilot などは将来の Executor 候補として扱う
- GitHub Actions / Azure DevOps などは将来の DevOps Adapter 候補として扱う
- MCP / Workato / iPaaS / n8n / Dify / 社内API などは将来の Connector Adapter 候補として扱う
- 今回は変換実装ではなく、対応表と移行設計のみを行う

また、既存リポジトリ上では `development_plan.agent_output.json` という名称が説明文に現れることがあるが、実ファイル名としては `implementation_plan.agent_output.json` が使われている。以降の棚卸し・対応表では、実在ファイル名を優先して記載する。

## 3. 既存成果物の棚卸し

既存PoCでは、`artifacts/{task_id}/` と `logs/{task_id}/` に成果物が保存される。README、Artifact Guide、Module Map、workflow 周辺の実装・テストを踏まえると、Sprint 8 時点で重要な成果物は以下のとおりである。

| 既存成果物 | 主な意味 | 生成元 | 現在の役割 | 今後の扱い |
| --- | --- | --- | --- | --- |
| `task_breakdown.agent_output.json` | Work Item をタスクへ分解した結果。runtime / evidence を含む場合がある | Orchestrator Agent | タスク分解結果の中核成果物 | `ai_artifact` を中心に、必要に応じて `runtime` / `evidence` へ分割 |
| `implementation_plan.agent_output.json` | 実装計画・変更方針・対象ファイル候補 | Development Agent | 実装前計画、Policy判定やSummaryの入力 | `ai_artifact` を中心に、必要に応じて `runtime` / `evidence` へ分割 |
| `policy_result.json` | 危険操作、承認要否、許可・禁止の判定結果 | Policy Checker | 実行可否の判断 | `policy_decision` へ変換 |
| `approval_log.json` | 人間PMの承認・却下判断 | Approval Manager | 後続処理へ進めるかの記録 | `approval` を中心に、一部を `policy_decision` と関連付け |
| `human_summary.md` | 人間PM向けの総合説明。Policy、承認、変更結果、未実施事項の説明 | Summary Generator | 実行結果の説明責任の中心 | Markdown を維持しつつ、必要に応じて `ai_artifact` メタデータで参照 |
| `audit_log.jsonl` | 時系列の実行証跡 | Audit Logger / workflow | 監査・追跡 | `audit_event` へ段階的に正規化 |
| `code_change_plan.json` | コード変更計画 | Code Modifier | approve 後の変更作業前計画 | `ai_artifact` 候補 |
| `modified_files.json` | 変更対象ファイル一覧 | Code Modifier | 変更範囲の記録 | `ai_artifact` または `evidence` 候補 |
| `before_logging_utils.py` / `after_logging_utils.py` | 修正前後スナップショット | Code Modifier | 変更比較の材料 | `evidence` 候補 |
| `git_diff.patch` | 実際の差分 | Git Diff Tool | レビュー・説明・証跡 | `ai_artifact` と `evidence` の両候補 |
| `pr_draft.md` | 人間が実PRを作る前の説明文ドラフト | PR Draft Generator | 対外説明の準備 | `ai_artifact` 候補 |
| `qa_report.md` | QA観点の確認結果 | QA Agent | 品質確認 | `qa_result` を中心に、原本は `ai_artifact` 候補 |
| `code_review.md` | レビュー観点の所見 | Code Review Agent | レビュー記録 | `qa_result` または `ai_artifact` として扱う候補 |
| `acceptance_check.json` | 受入条件の確認結果 | Acceptance Checker | 完了可否の判定 | `qa_result` と `policy_decision` に分割候補 |
| `test_result.json` | テスト実行結果 | Test Runner | 実行結果の確認 | `qa_result` と `evidence` 候補 |
| `review_summary.md` | QA / review / acceptance / test の要約 | Review Summary Generator | 人間向け品質判断の補助 | 当面 Markdown 維持、必要に応じて `ai_artifact` 候補 |
| Runtime情報 | 実行モード、実行主体、外部API呼び出し有無、fallback有無、usage など | Agent Runtime / Agent 出力 | 実行文脈の記録 | `runtime` へ変換 |
| Evidence情報 | work item、acceptance criteria、mapper由来の採用根拠、fallback理由など | Agent 出力 / Mapper | 採用理由・証跡 | `evidence` へ変換 |

### 補足観点

- `task_breakdown.agent_output.json` と `implementation_plan.agent_output.json` は、旧来の「Agentの主成果物」であると同時に、Sprint 5〜6 の拡張で runtime / evidence 的な要素も抱え込むようになっている。
- `human_summary.md` は JSON schema 化されていないが、PM や監査担当が最初に読む説明責任の成果物として価値が高い。
- QA / Review / Acceptance / Test は、現在はファイル形式が JSON と Markdown に分かれているが、新 Governance Schema では `qa_result` を中心に再整理できる。
- `audit_log.jsonl` はすでに JSONL 形式で保存されているため、将来 `audit_event` へ変換する際の土台として使いやすい。

## 4. 新 Governance Schema の位置づけ

Sprint 7 で整備した Governance Schema の位置づけは以下のとおりである。

| 新Schema | 役割 |
| --- | --- |
| `runtime.schema.json` | 実行モード、実行主体、外部API呼び出し有無、fallback有無などの実行文脈 |
| `evidence.schema.json` | 判断・生成・採用の根拠、参照情報、トレース情報 |
| `approval.schema.json` | 人間PM承認、承認状態、承認範囲 |
| `audit_event.schema.json` | 監査可能な時系列イベント |
| `ai_artifact.schema.json` | AIまたはExecutorが生成した成果物の共通表現 |
| `policy_decision.schema.json` | 禁止操作・許可操作・制約判断の結果 |
| `qa_result.schema.json` | QA / Review / Acceptance Check の確認結果 |

これらの schema は、既存の自作Agentを前提にした形式ではなく、将来 Cline / Claude Code / Cursor / Codex / GitHub Copilot / GitHub Actions / Azure DevOps / MCP / Workato など複数の実行基盤からの結果を、同一の Governance Layer に正規化して蓄積するための受け皿である。

## 5. 既存成果物と新Schemaの対応表

既存成果物を、新 Governance Schema にどう対応させるかを整理すると以下のようになる。

| 既存成果物 | 対応する新Schema | 対応種別 | 変換方針 | 備考 |
| --- | --- | --- | --- | --- |
| `task_breakdown.agent_output.json` | `ai_artifact`, `evidence`, `runtime` | 分割 | タスク分解結果本体は `ai_artifact`、生成根拠は `evidence`、実行情報は `runtime` へ分離 | Orchestrator Agent 由来 |
| `implementation_plan.agent_output.json` | `ai_artifact`, `evidence`, `runtime` | 分割 | 実装計画は `ai_artifact`、LLM / mapper / fallback 情報は `runtime` と `evidence` へ分離 | Development Agent 由来 |
| `policy_result.json` | `policy_decision` | 変換 | 禁止操作・承認要否・許可条件を `policy_decision` の判断結果へ対応 | 旧 Policy Checker 結果 |
| `approval_log.json` | `approval`, `policy_decision` | 分割 | 承認状態・承認者・理由は `approval`、承認がどの操作可否に影響したかは `policy_decision` と関連付ける | 人間PM承認 |
| `human_summary.md` | 既存Markdown維持 + `ai_artifact` 候補 | 併存 | 人間向け説明は Markdown のまま維持し、必要に応じて artifact metadata で参照 | 説明責任の中心 |
| `audit_log.jsonl` | `audit_event` | 変換 | 1行1イベントの構造を維持しつつ、`event_type` / `actor` / `action` / `result` / ref 群を `audit_event` へ正規化 | Sprint 9以降で段階的変換 |
| `qa_report.md` | `qa_result`, `ai_artifact` | 併存 | QA判定の要点は `qa_result`、元Markdownは `ai_artifact` として参照可能にする | QA Agent 由来 |
| `code_review.md` | `qa_result` または `ai_artifact` | 要判断 | レビュー結果を quality gate と見なす場合は `qa_result`、説明文として残す場合は `ai_artifact` | 判断保留 |
| `acceptance_check.json` | `qa_result`, `policy_decision` | 分割 | 受入確認の pass / fail は `qa_result`、禁止操作や承認条件と結びつく部分は `policy_decision` へ分離 | Acceptance Checker 由来 |
| `test_result.json` | `qa_result`, `evidence` | 分割 | テスト可否は `qa_result`、詳細ログや実行根拠は `evidence` として参照 | Test Runner 由来 |
| `review_summary.md` | 既存Markdown維持 + `ai_artifact` 候補 | 併存 | 人間向けの統合レビュー要約として残し、必要時のみ `ai_artifact` で管理 | Review Summary Generator |
| `code_change_plan.json` | `ai_artifact`, `evidence` | 分割 | 計画本体は `ai_artifact`、どの根拠でその変更にしたかは `evidence` に切り出す余地がある | approve 後の変更計画 |
| `modified_files.json` | `ai_artifact`, `evidence` | 分割 | 変更対象一覧は artifact として保持しつつ、差分やレビューの参照根拠にも利用 | 補助成果物 |
| `git_diff.patch` | `ai_artifact`, `evidence` | 併存 | 保存物としては `ai_artifact`、レビュー・QA・受入判断の証拠としては `evidence` | 外部Executor連携後も重要 |
| `pr_draft.md` | `ai_artifact` | 変換 | 人間が利用する説明成果物として `ai_artifact` に正規化 | 対外説明用 |
| `before_logging_utils.py` / `after_logging_utils.py` | `evidence`, `ai_artifact` | 要判断 | 比較の証拠としては `evidence`、ファイル成果物として管理するなら `ai_artifact` | スナップショット系 |
| Runtime情報 | `runtime` | 変換 | `execution_mode` / `actual_execution_mode` / `external_api_called` / `fallback_used` / `usage` / `finish_reason` などを対応 | Executor 非依存に再表現 |
| Evidence情報 | `evidence` | 変換 | `evidence_id` / `source_type` / `source_ref` / `summary` / `metadata` へ整理 | Mapper / acceptance criteria / policy 根拠を含む |

### 対応表の読み方

- **変換**: 旧成果物を、新Schemaの1レコードへ比較的素直に移せるもの
- **分割**: 1つの旧成果物の中に複数の意味が混在しており、新Schemaでは複数レコードへ分けるもの
- **併存**: 原本はそのまま残しつつ、必要なメタ情報だけ新Schemaで保持するもの
- **要判断**: Sprint 8 時点では単一方針に固定せず、Sprint 9 以降の実運用を見て決めるもの

## 6. 変換方針

### 6.1 そのまま残すもの

以下は、少なくとも当面は原本形式のまま残す。

- `human_summary.md`
- `review_summary.md`
- 既存 docs 一式
- 既存の参照用 `agent_output.json` sample
- 既存の smoke test / completion summary / 設計メモ

理由は、これらが単なる機械変換対象ではなく、意思決定の背景、運用知見、説明責任の補助資料として価値を持つためである。

### 6.2 新Schemaへ変換するもの

以下は、Governance Layer の共通成果物として正規化する対象である。

- Runtime情報 → `runtime.schema.json`
- Evidence情報 → `evidence.schema.json`
- Policy判定結果 → `policy_decision.schema.json`
- Approval情報 → `approval.schema.json`
- Audit Log → `audit_event.schema.json`
- QA / Review / Acceptance / Test の判定結果 → `qa_result.schema.json`

### 6.3 分割して扱うもの

以下は、旧成果物1つに複数の意味が含まれているため、新Schemaでは分割する方が自然である。

- `task_breakdown.agent_output.json` → `ai_artifact` / `runtime` / `evidence`
- `implementation_plan.agent_output.json` → `ai_artifact` / `runtime` / `evidence`
- `approval_log.json` → `approval` / `policy_decision` との関連
- `acceptance_check.json` → `qa_result` / `policy_decision`
- `test_result.json` → `qa_result` / `evidence`
- `git_diff.patch` → `ai_artifact` / `evidence`

### 6.4 統合して扱うもの

以下は、現在は成果物が分散しているが、Governance Layer では広義の quality gate として統合的に扱える可能性がある。

- `qa_report.md`
- `code_review.md`
- `acceptance_check.json`
- `test_result.json`

これらは作成主体や形式が異なっても、最終的には「何を確認し、何が pass / fail / warning だったか」という同一の問いに還元できるため、`qa_result` を中心に束ねやすい。

### 6.5 まだ判断しないもの

以下は、Sprint 8 Task 1 では方針だけ示し、詳細設計は先送りにする。

- 外部Executor固有ログの詳細形式
- GitHub Actions / Azure DevOps / Workato / MCP連携時の詳細項目
- 完全な JSON Schema validation 導入タイミング
- 新 repo 化の判断
- `human_summary.md` を厳密 schema 化するかどうか

## 7. 既存Agent実装の扱い

既存 Agent 実装の扱いは以下のとおりとする。

- Orchestrator Agent / Development Agent は、当面は参照実装として保持する
- 自作Agentを高度化して既存AI開発ツールと競争する方向には進めない
- 既存Agent出力は、外部Executor出力をGovernance Layerに載せるためのサンプルとして活用する
- Mapper / Fallback / Runtime / Evidence / Human Summary / Audit Log の考え方は継続利用する
- 将来的には Executor Adapter Interface の先に Cline / Claude Code / Cursor / Codex / GitHub Copilot などを接続する

要するに、既存Agentは今後の主役ではないが、Governance Layer の要求を満たす成果物がどのように見えるべきかを示す参照実装として価値がある。特に Sprint 5〜6 で積み上げた mapper / fallback / runtime / evidence の知見は、外部Executor統合でもそのまま再利用しやすい。

## 8. Sprint 9 外部Executor取り込みPoCへの示唆

Sprint 9 に向けては、以下の示唆が得られる。

- 外部Executor取り込みでは、まず Cline 実行ログ / git diff / test result を候補にする
- 外部Executorの出力を直接信頼せず、Governance Schemaへ正規化する
- 最低限、以下の成果物を作れることを目指す

  - `runtime.json`
  - `evidence.json`
  - `audit_event.jsonl`
  - `ai_artifact.json`
  - `qa_result.json`
  - `human_summary.md`

- Sprint 9 の主張は「自作Agentがコードを書ける」ではなく、「既存AI開発ツールの結果をGovernance Layerに載せられる」である

また、既存PoCの観点でいえば、外部Executorから受け取る生データは旧 `agent_output.json` と同じく「意味が混ざった状態」で到着する可能性が高い。そのため Sprint 9 では、最初から raw output をそのまま保存して終わりにせず、少なくとも runtime / evidence / artifact / qa / audit の責務に分けて保存することが重要になる。

## 9. 未決事項

Sprint 8 Task 1 時点での未決事項は以下のとおりである。

- Review Result を `qa_result` として扱うか、`ai_artifact` として扱うか
- Acceptance Check をどこまで `qa_result` に寄せ、どこから `policy_decision` に分けるか
- Evidence の粒度
- Audit Event の粒度
- 外部Executorログの最小取り込み形式
- Human Summary を schema 化するか、Markdown のまま維持するか
- `jsonschema` 導入タイミング
- 新repo化の判断タイミング

加えて、`git_diff.patch`、`test_result.json`、`qa_report.md` のように「原本を artifact として持ちながら、判定の根拠として evidence / qa_result にも参照される」成果物については、二重管理ではなく、参照関係としてどう切り分けるかを今後詰める必要がある。

## 10. 完了判定

```text
Sprint 8 Task 1では、既存AIスクラムチーム成果物と新 Governance Schema の対応関係を整理した。
これにより、Sprint 8後続タスクで変換方針を深掘りし、Sprint 9で外部Executor取り込みPoCへ進むための前提が整った。
```
