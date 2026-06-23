# --include-review-template Usage Guide

## 1. この文書の目的

* `--include-review-template` の使い方を説明する。
* default実行との違いを説明する。
* `review_result_template.md` の位置づけを説明する。
* Human PMがtemplateをどう扱うかを説明する。
* 今回は利用ガイドであり、実装変更ではない。

## 2. --include-review-template の位置づけ

* converter CLIのoptional flagである。
* 指定時のみ `review/review_result_template.md` を生成する。
* templateはHuman PMレビュー材料である。
* templateは正式承認ではない。
* templateは確定版 `review_result.json` / `review_result.md` ではない。
* converterはHuman PMの代わりに判断しない。

## 3. default実行との違い

| 実行方法 | 出力 | 用途 |
| --- | --- | --- |
| default | 既存8出力のみ | 従来どおりのGovernance出力生成 |
| `--include-review-template` あり | 既存8出力 + `review/review_result_template.md` | Human PMレビュー材料も生成 |

* default互換性は維持される。
* optionを指定しなければ既存挙動は変わらない。
* template生成は任意である。

## 4. 基本コマンド

#### default実行

```powershell
python -m governance.external_executor_converter --input examples/external_executor/minimal_cline_run --output .tmp/governance_output
```

#### template付き実行

```powershell
python -m governance.external_executor_converter --input examples/external_executor/minimal_cline_run --output .tmp/governance_output --include-review-template
```

Windows venvの場合:

```powershell
.venv\Scripts\python.exe -m governance.external_executor_converter --input examples/external_executor/minimal_cline_run --output .tmp/governance_output --include-review-template
```

## 5. 出力されるファイル

default出力:

```text
runtime.json
evidence.json
audit_event.jsonl
ai_artifact.json
qa_result.json
policy_decision.json
approval.json
human_summary.md
```

template付き出力:

```text
runtime.json
evidence.json
audit_event.jsonl
ai_artifact.json
qa_result.json
policy_decision.json
approval.json
human_summary.md
review/
  review_result_template.md
```

* `review_result.json` は自動生成しない。
* `review_result.md` は自動生成しない。
* `review_result_template.json` は自動生成しない。
* template専用schemaはない。

## 6. review_result_template.md の読み方

templateに含まれるもの:

* run_id
* execution status
* QAレビュー材料
* Policyレビュー材料
* Approvalレビュー材料
* Auditレビュー材料
* Diff / Evidence確認欄
* 文字化け・入力品質確認欄
* Human PM判定欄
* 次アクション欄
* 次Cline指示文へ渡す情報
* 注意事項

* Human PM判定欄は未確定である。
* templateは記入済みレビュー結果ではない。
* Human PMが確認・判断するための下書きである。

## 7. Human PMが行うこと

Human PMは以下を確認する。

* QA結果
* Policy結果
* Approval状態
* Audit event
* DiffがTask範囲内か
* 禁止ファイル変更がないか
* 文字化けがないか
* secret / token / raw prompt がないか
* 次Taskへ進めるか
* Patch Taskにすべきか
* 停止すべきか

Human PMが確定するもの:

* `ok` / `needs_fix` / `stop`
* 判断理由
* 次アクション
* 確定版 `review_result.json`
* 確定版 `review_result.md`

## 8. templateから確定版review_resultへ進む流れ

```text
converter CLI実行
  ↓
既存8出力生成
  ↓
--include-review-template 指定時のみ template生成
  ↓
Human PMが template と 8出力を確認
  ↓
Human PMが ok / needs_fix / stop を判断
  ↓
Human PMが確定版 review_result.json / review_result.md を作成
  ↓
次Cline指示文へ接続
```

## 9. 使うべきタイミング

* 実Cline作業結果をGovernance化するとき
* 次Cline指示文へつなげたいとき
* QA / Policy / Approval / Audit / Diffをまとめて確認したいとき
* Human PMレビューの抜け漏れを減らしたいとき
* Phase 2以降の運用でreview_result確定支援へつなげたいとき

## 10. 使わなくてよいタイミング

* 既存8出力だけ確認したいとき
* CIなどで最小出力だけを確認したいとき
* review_result運用をまだ使わないとき
* template生成を不要にしたいとき

## 11. 安全境界

* templateは正式承認ではない。
* converterは `decision = ok` を自動確定しない。
* converterは `approval_status = approved` を自動付与しない。
* converterは `is_formal_approval = true` を自動付与しない。
* templateはHuman PMの判断を代替しない。
* raw prompt / raw response / system prompt / secret / token / `.env` は保存しない。
* `ok / needs_fix / stop` はHuman PMが確定する。

## 12. よくある誤解

| 誤解 | 正しい理解 |
| --- | --- |
| templateが出たら承認済み | 承認済みではない |
| templateが出たら次へ進んでよい | Human PM判断が必要 |
| QA passならOK | QA passは承認ではない |
| Policy passならOK | Policy passは承認ではない |
| `approval_status = not_requested` は失敗 | Phase 1 / Phase 2初期では通常状態 |
| `review_result_template.md` は `review_result.md` と同じ | templateは未確定、review_result.mdは確定版 |

## 13. 次Cline指示文への接続

* templateは次Cline指示文の直接入力ではない。
* Human PMが確定版review_resultを作った後に、次Cline指示文へ接続する。
* 将来、確定版 `review_result.json` から `next_cline_prompt.md` を生成する候補がある。
* `next_prompt_inputs` は確定版review_result側で扱う。

## 14. 確認コマンド

```powershell
git status --short
```

```powershell
python -m pytest tests/test_external_executor_converter.py tests/test_external_executor_converter_cli.py -q
```

```powershell
python -m pytest -q
```

## 15. 次Taskへの接続

次Task候補:

```text
Sprint 12 Task 1: review_result確定支援 / next prompt接続
```

目的:

* templateを見たHuman PMが確定版review_resultを作る支援手順を整える。
* 確定版review_resultから次Cline指示文へ接続する。
* 複数AIエージェント運用に向けた「判断結果の引き継ぎ」を強化する。

## 16. 完了判定

```text
Sprint 11 Task 14では、--include-review-template の利用方法、default実行との差分、review_result_template.md の位置づけ、Human PMレビュー運用、安全境界を文書化した。
これにより、optional template出力を安全に利用し、次の review_result確定支援 / next prompt接続へ進む前提が整った。
```
