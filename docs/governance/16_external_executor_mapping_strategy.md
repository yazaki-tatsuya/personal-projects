# Sprint 9 Task 5: External Executor Mapping Strategy

## 1. 目的

- 外部Executor入力サンプルからGovernance出力サンプルへの写像方針を整理する。
- 将来の自動変換ロジック実装前に、項目単位の設計を明確にする。
- 外部Executor結果をそのまま信頼せず、Governance Layer側で Runtime / Evidence / Audit Event / AI Artifact / QA Result / Human Summary へ分解して扱う。

## 2. 前提

- 今回は設計ドキュメント作成のみとする。
- 変換ロジックは実装しない。
- Adapter実装はしない。
- 外部Executor連携はしない。
- 外部接続、実API呼び出し、LLM呼び出しはしない。
- 既存サンプルファイルは変更しない。
- `jsonschema` は導入しない。
- raw prompt / raw response / system prompt は保存しない。
- secret / token / password / `.env` 内容は保存しない。
- 外部Executorの成功表示を、Governance Layer上のQA合格・Policy許可・人間承認済みと同一視しない。

## 3. 写像対象の全体像

```text
examples/external_executor/minimal_cline_run/
  executor_metadata.json
  executor_run.md
  git_diff.patch
  test_result.txt
  human_approval_note.md
  policy_check_note.md
        |
        | manual / future automated mapping
        v
examples/governance/external_executor_import/
  runtime.json
  evidence.json
  audit_event.jsonl
  ai_artifact.json
  qa_result.json
  human_summary.md
```

Sprint 9 Task 3では、上記入力セットからGovernance Layer向けの出力サンプルを手動正規化で作成した。
今回のTask 5では、その手動正規化結果を基準として、将来Taskでファイルベースの自動変換ロジックを実装するための写像方針を固定する。

## 4. 入力ファイル別の責務

| 入力ファイル | 責務 | 主な情報 | 注意点 |
| --- | --- | --- | --- |
| `executor_metadata.json` | 実行メタデータ | run_id, executor_name, status, flags | Runtimeの主要入力。承認情報ではない |
| `executor_run.md` | 実行要約 | requested work, completed work, changed files | raw logではなく安全な要約 |
| `git_diff.patch` | 変更差分 | 変更ファイル、差分概要 | secret混入確認が必要。巨大diffは参照化検討 |
| `test_result.txt` | テスト結果 | command, result, 144 passed | QA Resultの入力。ただし最終QA判断とは分ける |
| `human_approval_note.md` | 人間承認メモ | reviewed scope, approved scope, decision | Approval系の根拠。任意入力から将来必須化も検討 |
| `policy_check_note.md` | Policy確認メモ | 禁止操作未実施、外部接続なし | Policy Decision系の根拠 |

## 5. 出力ファイル別の責務

| Governance出力 | 責務 | 主な入力元 | 注意点 |
| --- | --- | --- | --- |
| `runtime.json` | 実行文脈 | `executor_metadata.json` | 実行条件・実行状態を表す。品質判断ではない |
| `evidence.json` | 根拠・参照 | 全入力ファイル | raw本文ではなく要約・参照中心 |
| `audit_event.jsonl` | 時系列イベント | metadata, test, policy, approval | JSONL。1行1イベント |
| `ai_artifact.json` | 成果物参照 | run summary, diff, test, notes | raw prompt/responseはartifactにしない |
| `qa_result.json` | QA確認結果 | `test_result.txt`, policy note, diff | Executor成功とは別にQA判断を表す |
| `human_summary.md` | 人間向け説明 | 全入力・全出力 | PMが判断できる説明にする |

## 6. 入力ファイルからGovernance出力への対応表

| 入力ファイル | `runtime.json` | `evidence.json` | `audit_event.jsonl` | `ai_artifact.json` | `qa_result.json` | `human_summary.md` |
| --- | --- | --- | --- | --- | --- | --- |
| `executor_metadata.json` | 主入力 | 参照 | 実行開始/完了 | 参照 | 一部参照 | 要約 |
| `executor_run.md` | 一部参照 | 主入力 | artifact生成 | 主入力 | 一部参照 | 主入力 |
| `git_diff.patch` | 参照 | 主入力 | artifact生成 | 主入力 | QA対象 | 要約 |
| `test_result.txt` | 参照 | 主入力 | test完了 | 参照 | 主入力 | QA要約 |
| `human_approval_note.md` | 参照 | 主入力 | approval確認 | 参照 | 一部参照 | 承認要約 |
| `policy_check_note.md` | 参照 | 主入力 | policy確認 | 参照 | QA/Policy確認 | Policy要約 |

この表の意図は、1入力ファイルを1出力ファイルへ単純変換することではなく、Governance Layer側の責務に沿って複数出力へ再配置する方針を明確にすることにある。

## 7. 項目レベルの写像方針

| 入力項目 | 入力元 | 出力先 | 写像方針 | 備考 |
| --- | --- | --- | --- | --- |
| `run_id` | `executor_metadata.json` | `runtime.json`, `evidence.json`, `audit_event.jsonl`, `ai_artifact.json`, `qa_result.json` | そのまま写す | 出力間の相関ID |
| `executor_name` | `executor_metadata.json` | `runtime.json`, `human_summary.md`, metadata | そのまま写す | Cline等 |
| `executor_type` | `executor_metadata.json` | `runtime.json`, metadata | そのまま写す | external_ai_development_tool |
| `status` | `executor_metadata.json` | `runtime.json`, `audit_event.jsonl` | そのまま写すが承認とは分離 | completedは承認済みを意味しない |
| `external_api_called` | `executor_metadata.json` | `runtime.json`, `qa_result.json`, `human_summary.md` | そのまま写す | false前提 |
| `llm_called_by_governance_layer` | `executor_metadata.json` | `runtime.json`, `qa_result.json`, `human_summary.md` | そのまま写す | false前提 |
| `workflow_executed` | `executor_metadata.json` | `runtime.json`, `qa_result.json`, `human_summary.md` | そのまま写す | false前提 |
| changed files | `executor_run.md`, `git_diff.patch` | `ai_artifact.json`, `evidence.json`, `human_summary.md` | 要約・参照化 | diff全文の扱いは要検討 |
| test summary | `test_result.txt` | `qa_result.json`, `evidence.json`, `human_summary.md` | 要約して写す | 144 passed |
| policy checks | `policy_check_note.md` | `qa_result.json`, `evidence.json`, `human_summary.md` | 要約して写す | Policy Decision本格化は後続 |
| approval decision | `human_approval_note.md` | `evidence.json`, `human_summary.md` | 要約・参照化 | Approval schemaへの正式写像は後続検討 |

補足として、`started_at` / `finished_at` / `target_repository` / `target_branch` / `task_title` などの基本メタデータも、原則として `executor_metadata.json` から `runtime.json` および必要な説明系出力へ安定的に転記する。

## 8. そのまま写す情報

そのまま写してよい情報は以下とする。

- run_id
- executor_name
- executor_type
- sprint
- task
- task_title
- status
- started_at
- finished_at
- target_repository
- target_branch
- external_api_called
- llm_called_by_governance_layer
- workflow_executed
- commit_created
- push_performed
- merge_performed
- pull_request_created

ただし、status の `completed` は、QA合格・Policy許可・人間承認を意味しない。
`completed` はあくまで外部Executor側の実行状態であり、Governance Layer側では別途 QA / Policy / Approval の根拠と判断を保持する。

## 9. 要約・参照化する情報

要約・参照化する情報は以下とする。

- executor_run.md の本文
- git_diff.patch の差分本文
- test_result.txt の詳細ログ
- human_approval_note.md の本文
- policy_check_note.md の本文

方針は以下のとおりである。

- 長大なログは保存しない。
- 原文全文を埋め込まず、source file path / summary / metadata を優先する。
- diffは将来的に artifact reference として扱う可能性がある。
- Human Summaryには人間判断に必要な要約のみ載せる。

特に `evidence.json` と `ai_artifact.json` では、ファイルへの参照・短い説明・安全性前提を優先し、原文の全面埋め込みは避ける。

## 10. 写像しない情報

写像しない情報は以下とする。

- raw prompt
- system prompt
- raw LLM response
- raw response
- API key
- secret
- password
- token
- `.env` 内容
- SaaS / DB の機密接続情報
- 本番データ
- 不要な個人情報
- 長大な生ログ全文

補足:

- 入力ファイルにこれらが含まれていた場合は、写像前にブロックまたは除外する。
- 将来的にはPolicy DecisionまたはQA Resultで検知対象にする。

## 11. QA / Policy / Approval の分離方針

- 外部Executorの `status=completed` は、QA passではない。
- pytestの `144 passed` は、QA判断の一部であり、全体承認ではない。
- `policy_check_note.md` の `passed` は、Policy確認の根拠であり、人間承認ではない。
- `human_approval_note.md` は、人間承認の根拠だが、承認範囲を限定して扱う。
- 将来的には `qa_result.json`, `policy_decision.json`, `approval.json` を分けて扱う。
- Sprint 9 Task 3では `policy_decision.json` / `approval.json` はまだ作成していないため、Evidence / Human Summary中心に表現している。

この分離方針により、外部Executorの成功表示をそのままGovernance Layer上の信頼判断へ昇格させない設計を維持する。

## 12. 変換ロジック実装時の注意点

- まずはファイルベース変換から始める。
- 入力ファイルの存在確認を行う。
- JSON / JSONL / Markdown / patch の読み込みを分離する。
- required項目が欠けた場合は安全にfailする。
- raw prompt / secret / token 等の禁止情報を検査する。
- diff本文の扱いはサイズ制限を設ける。
- 変換結果は既存の整合性テストに通す。
- 変換処理自体は外部接続しない。
- 変換処理の監査イベントを残すかは後続検討。
- schema完全validationは後続で検討する。

加えて、初期実装では「完全自動推論」よりも「決め打ち可能な安定項目の写像」と「危険情報の除外」を優先する。

## 13. 未決事項

- `policy_decision.json` と `approval.json` をSprint 9内で追加するか
- diff全文を保持するか、参照に留めるか
- 入力Markdownの標準フォーマットをどこまで厳密にするか
- `test_result.txt` を将来的にJSON化するか
- `human_approval_note.md` を任意入力のままにするか、必須にするか
- Cline以外の外部Executorに広げる際の共通入力形式
- schema完全validationの導入タイミング
- 自動変換ロジックの実装範囲
- 変換失敗時のfallback方針

## 14. 完了判定

```text
Sprint 9 Task 5では、外部Executor入力サンプルからGovernance出力サンプルへの写像方針を整理した。
これにより、後続タスクでファイルベースの変換ロジックを実装する前に、
どの入力情報をどのGovernance出力へ写すか、何を写さないか、QA / Policy / Approvalをどう分離するかが明確になった。
```
