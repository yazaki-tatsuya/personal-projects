# Phase 1 MVP Operating Procedure

## 1. この文書の目的

- Phase 1 MVPで、人間PMがAI開発作業結果をGovernance Layerに取り込むための手順をまとめる。
- Cline作業結果を、6入力ファイル、converter CLI、8出力、レビュー、次Cline指示文へ接続する。
- 完全自動化ではなく、人間PM補助型の運用として定義する。

## 2. Phase 1 MVPの位置づけ

- 既存AI coding toolを置き換えない。
- Clineなどの外部Executorをそのまま使う。
- Governance Layerは、外部Executorの結果を監査可能・レビュー可能・次アクション化可能にする薄い層である。
- Phase 1では以下を重視する。
  - 記録できる
  - レビューできる
  - 止められる
  - 次指示に反映できる
- Phase 1では完全自律エージェントチーム化はまだ行わない。

## 3. 全体運用ループ

```text
Cline作業依頼
  ↓
Cline作業完了報告
  ↓
6入力ファイル作成
  ↓
converter CLI実行
  ↓
Governance出力8ファイル生成
  ↓
人間PMレビュー
  ↓
OK / 要修正 / 停止
  ↓
次Cline指示文作成
  ↓
次Taskへ進む
```

- このループは毎Taskまたは重要Taskごとに実行する。
- 小さなdocs更新では軽量化してもよい。
- code / converter / schema / policy / approvalに関わる変更では原則実行する。

## 4. Step 1: Clineに作業を依頼する

Cline指示文に必ず含めるもの:

- Task名
- 背景
- 目的
- 変更してよいファイル
- 変更してはいけないファイル
- 実施内容
- 確認コマンド
- 完了報告に含めること
- 禁止事項

禁止事項の例:

```text
- raw prompt / raw response 保存禁止
- secret / token / password / `.env` 保存禁止
- commit / push / merge / PR作成禁止
- 実API / LLM / Azure / SaaS / DB / 本番操作禁止
```

運用意図:

- Clineに曖昧な変更許可を与えない。
- 完了報告に必要な材料を最初から要求する。
- 安全境界をTask開始時点で固定する。

## 5. Step 2: Cline作業結果を受け取る

確認すること:

- 変更ファイル一覧
- 実施内容
- テスト結果
- 制約違反なし
- `git status --short`
- `changes.diff`
- 未追跡ファイルの有無
- 文字化けの有無
- 余計なファイル変更の有無

注意:

- Clineの「完了」は人間承認ではない。
- pytest greenも人間承認ではない。
- まずは受領し、Governance Layerへ取り込む。

人間PMはこの段階で即時承認せず、取り込み対象の作業結果として扱う。

## 6. Step 3: 6入力ファイルを作成する

Phase 1で扱う6入力ファイルは以下である。

| ファイル | 目的 |
| --- | --- |
| `executor_metadata.json` | run_id、executor、task、status、禁止操作有無 |
| `executor_run.md` | Cline作業結果の人間向け要約 |
| `git_diff.patch` | 実変更内容 |
| `test_result.txt` | 実行した確認コマンドと結果 |
| `human_approval_note.md` | 人間承認メモ。ただし自動承認ではない |
| `policy_check_note.md` | policy観点の自己確認 |

作成時のルール:

- raw prompt / raw response / system promptは保存しない。
- secret / token / password / `.env` は保存しない。
- 実テスト結果を記録する。
- 実結果と異なる互換用の合格文字列を入れない。
- `human_approval_note.md` は `approval_status = approved` へ自動変換しない。

補足:

- `executor_run.md` には会話全文ではなく、変更内容・確認コマンド・結果の要約だけを残す。
- `git_diff.patch` は人間PMが変更範囲を確認できる形式で保存する。
- `policy_check_note.md` には禁止操作未実施、機密未保存、Task範囲内であることなどを簡潔に残す。

## 7. Step 4: converter CLIを実行する

実行例:

```powershell
.venv\Scripts\python.exe -m governance.external_executor_converter --input runs/external_executor/<RUN_ID>/input --output runs/external_executor/<RUN_ID>/governance
```

代替:

```powershell
python -m governance.external_executor_converter --input runs/external_executor/<RUN_ID>/input --output runs/external_executor/<RUN_ID>/governance
```

`--include-review-template` は任意利用である。defaultでは既存8出力のみを生成し、option指定時のみ `review/review_result_template.md` を追加生成する。

optional:

```powershell
.venv\Scripts\python.exe -m governance.external_executor_converter --input runs/external_executor/<RUN_ID>/input --output runs/external_executor/<RUN_ID>/governance --include-review-template
```

成功時の期待:

- 終了コード `0`
- `External executor run converted successfully.`
- `Run ID: <RUN_ID>`
- 8ファイル生成

失敗時:

- エラーメッセージを確認
- 入力ファイル不足を確認
- policy fail / qa fail / protected output の可能性を確認
- 新規実装に進まず原因確認する

Phase 1ではCLIは薄い変換導線として扱い、入力の自動収集や承認自動化までは行わない。

## 8. Step 5: Governance出力8ファイルを確認する

8出力の役割は以下である。

| ファイル | 確認目的 |
| --- | --- |
| `runtime.json` | 実行文脈 |
| `evidence.json` | 入力根拠 |
| `audit_event.jsonl` | 監査イベント |
| `ai_artifact.json` | 成果物参照 |
| `qa_result.json` | QA結果 |
| `policy_decision.json` | Policy判定 |
| `approval.json` | 人間承認状態 |
| `human_summary.md` | 人間PM向け要約 |

推奨確認順序:

1. `human_summary.md`
2. `qa_result.json` / `test_result.txt`
3. `policy_decision.json`
4. `approval.json`
5. `audit_event.jsonl`
6. `git_diff.patch`
7. `evidence.json` / `ai_artifact.json` / `runtime.json`

確認意図:

- まず要約で全体像を掴む。
- 次にQA、Policy、Approvalを分離して確認する。
- その後に監査とdiffで裏取りする。
- 最後に根拠・成果物・実行文脈を詳細確認する。

`--include-review-template` を使った場合は、上記8出力に加えて `review/review_result_template.md` を人間PMレビュー材料として確認してよい。ただし、templateは `ok / needs_fix / stop` を確定せず、正式承認でもない。確定判断は人間PMが行う。

## 9. Step 6: OK / 要修正 / 停止を判断する

| 判定 | 条件 | 次アクション |
| --- | --- | --- |
| OK | pytest green、Policy pass、重大warningなし、差分がTask範囲内、人間PMレビュー済み | 次Taskへ進む |
| 要修正 | 軽微な文言不足、文字化け、記録不足、warningsあり、説明不足 | Patch Taskを作る |
| 停止 | pytest failed、Policy fail、secret/token混入、raw prompt保存、承認偽装、禁止操作検出 | 新規実装を止めて安全確認 |

判断時の注意:

- `approval_status = not_requested` だけでは停止ではない。
- ただし、自動承認ではない。
- 人間PMレビューが必要。
- OKはAIによる承認ではなく、人間PMの前進判断である。
- templateを生成した場合でも、templateは未確定下書きであり、Human PMが `ok` / `needs_fix` / `stop` を確定する。
- templateは正式承認ではない。

## 10. Step 7: 次Cline指示文を作成する

次Cline指示文に反映するもの:

- 前回Taskの判定
- QA結果
- Policy結果
- Approval状態
- Audit確認結果
- Diff / Evidence確認結果
- 文字化け有無
- 変更許可ファイル
- 変更禁止ファイル
- 確認コマンド
- 完了報告項目
- 禁止事項

テンプレートの参照先:

```text
docs/governance/27_sprint11_next_cline_prompt_from_governance_review.md
```

運用ポイント:

- 前回レビュー結果を冒頭に要約してから今回のTask目的を書く。
- `approval_status = not_requested` を approval済みと誤解させない文言を使う。
- 要修正や停止では、変更範囲を通常よりさらに狭くする。

## 11. OK時の運用

- 次の予定Taskへ進む。
- 前回Taskのレビュー結果を冒頭に入れる。
- approvalは自動承認ではなく、人間PMレビュー済みとして扱う。
- 変更許可ファイルと禁止ファイルを明確にする。
- 確認コマンドを明記する。

OK時でも、QA / Policy / Approval / Audit の結果を省略せずに引き継ぐ。

## 12. 要修正時の運用

- Patch Taskにする。
- 修正範囲を極小化する。
- 変更してよいファイルを限定する。
- 新規実装を混ぜない。
- 修正理由を明記する。
- 修正後は再レビューする。

例:

```text
Sprint 11 Task 1.1
Sprint 11 Task 1.2
```

要修正は「失敗」ではなく、前回Taskを安全に閉じるための小さな補正Taskとして扱う。

## 13. 停止時の運用

- 新規実装を止める。
- 原因調査と安全確認だけ行う。
- secret / token / raw prompt がある場合は再掲しない。
- commit / push / merge / PR作成禁止。
- 必要なら人間判断を待つ。
- 復旧方針を作る。

停止時は、是正より先に被害拡大防止と情報再掲防止を優先する。

## 14. 安全境界

保存しないもの:

- raw prompt
- raw response
- system prompt
- secret
- token
- password
- `.env`
- 実APIレスポンス
- LLM内部推論

実行しないもの:

- 実API呼び出し
- LLM呼び出し
- Azure / SaaS / DB / 本番操作
- commit / push / merge / PR作成

混同しないもの:

- External Executor completed
- QA pass
- Policy pass
- Human Approval

Phase 1では、この境界を守ること自体がGovernance Layer運用の前提である。

## 15. 文字化け・入力品質の扱い

確認対象:

- README
- docs markdown
- `git_diff.patch`
- `executor_run.md`
- `human_summary.md`
- `test_result.txt`

文字化け例:

```text
讎りｦ・
縺薙・PoC縺ｯ
```

対応:

- README/docs本文の文字化けは要修正または停止。
- diff内文字化けは元ファイル確認または再diff取得。
- Human Summary文字化けはレビュー不能として要修正。
- UTF-8保存を確認。
- BOM混入が疑われる場合は除去。

Phase 1では文字化け検出も人間PMのレビュー責務に含める。

## 16. 人間PMが毎回見るチェックリスト

```markdown
- [ ] Cline完了報告を受け取った
- [ ] 変更ファイル一覧を確認した
- [ ] 6入力ファイルを作成した
- [ ] raw prompt / secret / token を保存していない
- [ ] converter CLIを実行した
- [ ] Governance出力8ファイルが生成された
- [ ] `human_summary.md` を確認した
- [ ] `qa_result.json` を確認した
- [ ] 実pytest結果を確認した
- [ ] `policy_decision.json` を確認した
- [ ] `approval.json` が自動承認になっていない
- [ ] `audit_event.jsonl` を確認した
- [ ] `git_diff.patch` を確認した
- [ ] 文字化け有無を確認した
- [ ] OK / 要修正 / 停止を判断した
- [ ] 次Cline指示文へレビュー結果を反映した
```

## 17. Phase 1でまだ自動化しないこと

- 6入力ファイルの完全自動生成
- Clineログ自動取得
- Governanceレビューの完全自動化
- 次Cline指示文の完全自動生成
- 人間承認の自動付与
- `approval_status = approved` への自動変更
- secret検出時の自動削除
- 文字化け自動修復
- commit / push / merge / PR作成
- 実API / LLM / Azure / SaaS / DB / 本番操作

## 18. Phase 1 MVPとして成立していること

Phase 1 MVPとして成立している点:

- 外部Executorの作業結果を6入力ファイルに整理できる。
- CLIでGovernance出力8ファイルを生成できる。
- QA / Policy / Approval / Audit / Summary を分離できる。
- 人間PMがレビューできる。
- OK / 要修正 / 停止を判断できる。
- 次Cline指示文へレビュー結果を反映できる。
- AI作業結果をそのまま信じず、Governance Layerを挟める。

まだPhase 1で弱い点:

- 入力ファイル作成が手作業。
- レビュー判断が手作業。
- 次Cline指示文作成が手作業。
- 文字化け検出が手作業。
- schema validationはまだ最小段階。
- approval workflowはまだ明示承認管理ではない。

## 19. 次Taskへの接続

次Taskは以下が自然である。

```text
Sprint 11 Task 5: Phase 1 MVP完了判定
```

目的:

- Phase 1 MVPとしてどこまでできたかを総括する。
- 残課題を整理する。
- Phase 2候補を整理する。
- README / docs / run sample / CLI / schemas / tests の到達点を整理する。

## 20. 完了判定

```text
Sprint 11 Task 4では、Cline作業依頼から、6入力ファイル作成、converter CLI実行、Governance出力8ファイル確認、OK / 要修正 / 停止判断、次Cline指示文作成までのPhase 1 MVP運用手順を1本化した。
これにより、AI Development Governance Layer PoCは、サンプル実装ではなく、人間PM補助型の反復可能な運用ループとして使える状態に近づいた。
```
