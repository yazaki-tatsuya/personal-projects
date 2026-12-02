# Sprint 9 Task 1: External Executor Input Sample Design

## 1. 目的

- Sprint 9で外部Executor結果を Governance Layer に取り込むため、最初に扱う入力サンプルの形を設計する。
- 外部Executor結果を直接信頼せず、Runtime / Evidence / Audit Event / AI Artifact / QA Result / Human Summary に正規化する前提を作る。
- Cline等の実行結果を、API連携ではなくファイルベースで安全に取り込む準備をする。

## 2. 前提

- 今回は設計ドキュメント作成のみであり、変換ロジックは実装しない。
- 外部ExecutorとのAPI連携は行わない。
- Cline等の実行ログ・git diff・pytest結果を、まずはファイルベースで扱う。
- 外部Executorの「成功」表示は、Governance Layer上の承認済み・QA合格・Policy許可とは別物として扱う。
- commit / push / merge / 実PR作成は行わない。
- Azure / SaaS / DB / 本番環境操作は行わない。
- raw prompt / raw response / secret / api key / token / `.env` 内容は保存しない。

## 3. Sprint 9 PoCの位置づけ

Sprint 9の主張は、以下である。

```text
「自作Agentがコードを書ける」ではなく、
「既存AI開発ツールの結果をGovernance Layerに載せられる」
```

Sprint 9では、外部Executorとしてまず以下を想定する。

- Cline実行ログ
- git diff
- pytest結果
- 人間PMの確認・承認メモ

ただし、今回のTask 1では実サンプルファイル作成までは行わず、入力設計のみを行う。

## 4. 最小入力サンプルの考え方

最小入力サンプルは、外部Executorの全ログを保存するものではなく、Governance Layerで説明・監査・QAできる最小情報を集めたものとする。

考え方は以下のとおりである。

- Executorが何をしたか
- どのファイルが変更されたか
- テストがどうなったか
- 人間が何を確認・承認したか
- 禁止操作が行われていないか
- 後続でどのGovernance Schemaへ正規化できるか

重要なのは、外部Executor固有の生ログをできるだけそのまま持ち込むことではなく、Governance Layerの責務に沿って必要十分な説明材料を用意することである。

## 5. 入力ファイル候補

| 入力ファイル候補 | 役割 | 必須/任意 | 想定元 | 備考 |
| --- | --- | --- | --- | --- |
| `executor_run.md` | 外部Executorの実行概要 | 必須 | Cline等の実行ログ要約 | raw prompt/responseは含めない |
| `executor_metadata.json` | executor名、実行時刻、対象task等 | 必須 | 手動作成またはExecutorログ | Runtimeの元情報 |
| `git_diff.patch` | 変更差分 | 必須 | `git diff` | secret混入に注意 |
| `test_result.txt` | pytest結果 | 必須 | pytest出力 | 長大ログは避ける |
| `human_approval_note.md` | 人間PMの確認・承認メモ | 任意 | 手動作成 | Approval / Human Summaryの元情報 |
| `policy_check_note.md` | 禁止操作確認メモ | 任意 | 手動作成 | Policy Decisionの元情報 |

## 6. 最小入力セット

Sprint 9の最小PoCでは、以下を最小入力セットとする。

```text
external_executor_sample/
  executor_metadata.json
  executor_run.md
  git_diff.patch
  test_result.txt
```

任意入力として、以下を置ける想定にする。

```text
external_executor_sample/
  human_approval_note.md
  policy_check_note.md
```

ただし、今回のTask 1ではこのディレクトリやファイルは作成しない。後続タスクで作成する想定の設計としてのみ扱う。

## 7. 入力ファイルとGovernance Schemaの対応

| 入力ファイル | 主な正規化先 | 変換方針 |
| --- | --- | --- |
| `executor_metadata.json` | `runtime.json`, `audit_event.jsonl` | executor名、実行時刻、status、対象taskをRuntimeへ。import開始/完了をAudit Eventへ |
| `executor_run.md` | `ai_artifact.json`, `evidence.json`, `human_summary.md` | 実施内容要約をAI Artifact / Evidenceへ。人間向けにはHuman Summaryへ |
| `git_diff.patch` | `ai_artifact.json`, `evidence.json`, `qa_result.json` | 変更差分をartifactまたは参照として扱い、QA対象にする |
| `test_result.txt` | `qa_result.json`, `evidence.json`, `audit_event.jsonl` | pytest結果をQA Resultへ。pass/fail要約をEvidenceへ。test completedをAudit Eventへ |
| `human_approval_note.md` | `approval.json`, `human_summary.md`, `audit_event.jsonl` | 人間PMの確認・承認範囲をApprovalへ |
| `policy_check_note.md` | `policy_decision.json`, `human_summary.md`, `audit_event.jsonl` | 禁止操作確認結果をPolicy Decisionへ |

この対応の意図は、1つの入力ファイルを1つのschemaへ単純変換することではなく、必要に応じて Runtime / Evidence / Audit Event / AI Artifact / QA Result / Human Summary / Approval / Policy Decision に責務分離して載せる前提を明確にすることにある。

## 8. 入力サンプルに含める情報

### `executor_metadata.json` に含める候補

- `executor_name`
- `executor_type`
- `run_id`
- `sprint`
- `task`
- `started_at`
- `finished_at`
- `status`
- `target_repository`
- `target_branch`
- `external_api_called`
- `metadata`

### `executor_run.md` に含める候補

- 実行概要
- 外部Executorが行った作業
- 変更対象ファイル
- 実行したテスト
- 発生したエラー・警告
- 未実施操作
- 注意点

### `git_diff.patch` に含める候補

- `git diff` の出力
- ただし secret / token / `.env` 内容が含まれないことを前提にする

### `test_result.txt` に含める候補

- 実行コマンド
- pass/fail
- テスト件数
- 失敗時の要約
- 実行時間

### `human_approval_note.md` に含める候補

- 人間PMが確認した内容
- 承認した範囲
- 承認していない範囲
- 次に進めてよいか
- 禁止操作の継続有無

### `policy_check_note.md` に含める候補

- commit / push / merge / 実PR作成を行っていないこと
- Azure / SaaS / DB / 本番操作を行っていないこと
- 外部API呼び出し有無
- 追加依存の有無
- `.env` 変更有無

## 9. 入力サンプルに含めない情報

保存しない情報は以下のとおりである。

- `api_key`
- `secret`
- `password`
- raw prompt
- system prompt
- raw LLM response
- raw text
- 認証トークン
- `.env` 内容
- SaaS / DB の機密接続情報
- 長大な生ログ全文
- 不要な個人情報
- 本番データ

注意点は以下のとおりである。

- Cline等のログをそのまま丸ごと保存しない。
- 必要な場合も要約・参照・ID化を優先する。
- diffにsecretが混入していないか注意する。
- 外部Executorの成功表示をそのまま承認済みと見なさない。

## 10. 後続タスクで作成する想定サンプル

後続タスクでは、以下のようなサンプルを作る想定である。

```text
examples/external_executor/minimal_cline_run/
  executor_metadata.json
  executor_run.md
  git_diff.patch
  test_result.txt
  human_approval_note.md
  policy_check_note.md
```

ただし、今回のTask 1では作成しない。

さらに、その後の正規化結果として以下を作る想定である。

```text
examples/governance/external_executor_import/
  runtime.json
  evidence.json
  audit_event.jsonl
  ai_artifact.json
  qa_result.json
  human_summary.md
```

必要に応じて、後続タスクでは `approval.json` や `policy_decision.json` のサンプル追加も検討できるが、Sprint 9の最初のPoCではまず Runtime / Evidence / Audit Event / AI Artifact / QA Result / Human Summary の主要導線を優先する。

## 11. 未決事項

- `git_diff.patch` をそのままartifactとして保持するか、参照に留めるか
- `executor_run.md` の標準フォーマットをどこまで決めるか
- `test_result.txt` をテキストで持つかJSON化するか
- `human_approval_note.md` を任意とするか必須とするか
- `policy_check_note.md` を任意とするか必須とするか
- 外部Executorログの最小共通形式
- Cline以外の Claude Code / Cursor / Codex / GitHub Copilot へ広げるタイミング
- 実変換ロジックの実装タイミング
- `jsonschema` による完全validation導入タイミング

## 12. 完了判定

```text
Sprint 9 Task 1では、外部Executor取り込みPoCで扱う最小入力サンプルの設計を整理した。
これにより、後続タスクで Cline実行ログ / git diff / pytest結果 / 人間承認メモをファイルベースで用意し、
Runtime / Evidence / Audit Event / AI Artifact / QA Result / Human Summary へ正規化するPoCへ進む前提が整った。
```
