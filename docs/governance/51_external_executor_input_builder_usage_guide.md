# External Executor Input Builder Usage Guide

## 1. この文書の目的

この文書は、`governance.external_executor_input_builder` の利用手順を整理するための usage guide です。Cline完了後にGovernance入力6ファイルdraftを作る方法を説明し、Human PMが確認すべき観点を整理します。

今回のTaskは usage guide 作成であり、実装変更ではありません。`governance.external_executor_input_builder` の実装、CLI、converter、schema、tests、examples、runs は変更しません。

## 2. input builder の位置づけ

`governance.external_executor_input_builder` は、External Executor完了後の入力6ファイルdraft作成を支援するutilityです。

位置づけは以下のとおりです。

* External Executor完了後の入力6ファイルdraft作成支援utilityである
* converterの前段である
* Governance出力を直接作らない
* Human PM確認前提である
* Formal Approvalではない
* policy pass確定ではない
* Cline自動投入ではない

このinput builderは Human PM判断の代替ではありません。生成された6ファイルは Human PM確認前提のdraft です。Cline完了報告をそのまま無検証で正式記録化しません。

## 3. Sprint 13の位置づけ

Sprint 13はPhase 2.5、つまりPhase 3前のGovernance loop実用化補強である。

補足すると、以下の位置づけです。

* Phase 2は完了済み
* Sprint 13はPhase 3本体ではない
* 目的は、Cline完了後の入力6ファイル作成の手作業を減らすこと
* Sprint 13を長引かせず、Task 5〜7程度で区切ってPhase 3へ進む

## 4. 利用前提

利用前提は以下です。

* `.venv\Scripts\python.exe` が使える
* `governance/external_executor_input_builder.py` が存在する
* Cline完了報告がある
* diffまたはchanges.diffがある
* pytest結果がある、または `not_run` として扱う
* 出力先はまず `.tmp/` にする
* converterはまだ実行しない
* CLIはまだない

現時点では CLI は未実装のため、Python関数呼び出しで利用します。実run配下保存はまだ行いません。実API / LLM呼び出しはしません。

## 5. 入力6ファイルとは

input builder が作る対象は以下の6ファイルです。

```text
executor_metadata.json
executor_run.md
git_diff.patch
test_result.txt
human_approval_note.md
policy_check_note.md
```

これらは、External Executorの作業結果をGovernance Layerに取り込むための境界です。converterはこの6ファイルを元にGovernance出力を作ります。

入力品質はGovernance出力品質に影響します。そのため、生成された6ファイルは Human PM確認前提のdraft として扱い、無確認で正式記録化しません。

## 6. input builder でできること

input builder でできることは以下です。

* 6ファイルdraftを生成する
* metadata draftを作る
* executor run markdown draftを作る
* 渡されたdiffを保存する
* 渡されたtest resultを保存する
* 未承認のhuman approval noteを作る
* Human review前提のpolicy checklistを作る
* warning / errorを返す
* 既存ファイル上書きを防ぐ

## 7. input builder でできないこと

input builder でできないことは以下です。

* Human PM判断
* Formal Approval
* policy pass確定
* converter実行
* Cline自動投入
* git diff取得の自動実行
* pytestの自動実行
* 実API / LLM呼び出し
* commit / push / merge / PR作成
* 実run配下への自動保存

特に、`human_approval_note.md` は自動承認ではありません。`approval_status: approved` を自動生成しません。`policy_check_note.md` も自動policy passではありません。`policy_decision: pass` を自動生成しません。

## 8. 基本利用フロー

基本利用フローは以下です。

```text
1. Cline作業完了
2. Cline完了報告を確認する
3. changes.diff または git diff を準備する
4. pytest結果を準備する
5. .tmp 配下に output_dir を決める
6. InputBuildRequest を作る
7. build_external_executor_inputs() を実行する
8. warnings / errors を確認する
9. 生成された6ファイルを確認する
10. 問題なければ次Taskでconverter実行手順へ接続する
```

converter実行は次ステップであり、今回のguideでは接続方針までに留めます。

## 9. 入力値の準備

準備する主な入力値は以下です。

* `run_id`
* `executor_name`
* `task_title`
* `executor_report`
* `output_dir`
* `diff_text` または `diff_path`
* `test_result_text` または `test_result_path`
* `source_prompt_reference`
* `created_at`

注意点:

* raw prompt本文は入れない
* raw response本文は入れない
* system promptは入れない
* secret / token / `.env` は入れない
* diffやtest resultは実在するものを使う
* 捏造しない

`diff_text` と `diff_path`、`test_result_text` と `test_result_path` は二重指定しません。

## 10. 出力先の決め方

初期推奨の出力先は以下です。

```text
.tmp/external_executor_input_builder/<RUN_ID>/
```

方針は以下です。

* `.tmp/` は確認用
* commit対象にしない
* `changes.diff` に含めない
* 実run配下保存はまだ行わない
* 既存ファイルがある場合は上書きしないため、必要なら別run_idや出力先を使う

`.tmp/` は確認用であり commit対象ではありません。sample run後や確認後は削除して構いません。

## 11. Python関数呼び出し例

現時点では CLI がないため、Python関数呼び出しで利用します。簡潔な例は以下です。

```python
from pathlib import Path
from governance.external_executor_input_builder import InputBuildRequest, build_external_executor_inputs

request = InputBuildRequest(
    run_id="RUN-S13-T4-INPUT-BUILDER-SAMPLE",
    executor_name="Cline",
    task_title="Sprint 13 Task 4: input builder sample run",
    executor_report="...",
    output_dir=Path(".tmp/external_executor_input_builder/RUN-S13-T4-INPUT-BUILDER-SAMPLE"),
    diff_text="diff --git ...",
    test_result_text="206 passed, 6 skipped in 1.52s",
    source_prompt_reference="Sprint 13 Task 4 sample run instruction",
    created_at="2026-06-27T00:00:00Z",
)

result = build_external_executor_inputs(request)
print(result.errors)
print(result.warnings)
print(result.created_files)
```

## 12. 生成される6ファイル

| ファイル | 内容 | 確認要否 |
| --- | --- | --- |
| `executor_metadata.json` | run/executor/task情報 | 必須 |
| `executor_run.md` | Executor完了報告draft | 必須 |
| `git_diff.patch` | 変更差分 | 必須 |
| `test_result.txt` | テスト結果 | 必須 |
| `human_approval_note.md` | 未承認テンプレート | 必須 |
| `policy_check_note.md` | policy確認チェックリスト | 必須 |

## 13. executor_metadata.json の確認観点

確認観点は以下です。

* JSONとして読める
* run_idが正しい
* executor_nameが正しい
* task_titleが正しい
* source_typeが `external_executor`
* raw prompt / secretを含まない

## 14. executor_run.md の確認観点

確認観点は以下です。

* Cline完了報告の要点が入っている
* 事実確定扱いしない注意書きがある
* Human PM確認欄がある
* raw prompt / raw responseを含まない
* 実施内容が過大に記載されていない

## 15. git_diff.patch の確認観点

確認観点は以下です。

* diffが空ではない
* 最新のdiffである
* `.tmp/` が混入していない
* 対象外ファイルが混入していない
* 捏造ではなく実際のdiffまたは渡したdiff_textである

## 16. test_result.txt の確認観点

確認観点は以下です。

* 最新のpytest結果である
* `passed` / `failed` / `skipped` が確認できる
* 実行していない場合は `not_run`
* テスト結果を捏造していない
* failedがある場合はconverter実行前にHuman PM確認する

## 17. human_approval_note.md の確認観点

確認観点は以下です。

* `approval_status: not_requested` である
* `approval_status: approved` ではない
* Formal Approvalではない注意書きがある
* Human PM記入欄がある
* QA passやpolicy passと承認を混同していない

このファイルは Human PM判断の代替ではありません。自動承認を示す文書として扱ってはいけません。

## 18. policy_check_note.md の確認観点

確認観点は以下です。

* `policy_decision: requires_human_review` である
* `policy_decision: pass` ではない
* prohibited operations checklistがある
* 実API / LLM呼び出し、本番操作、commit/push/merge/PR作成がないか確認できる
* secret / token / `.env` を保存していない
* Human PM確認欄がある

このファイルは自動policy passではありません。最終的なpolicy判断は Human PM確認前提です。

## 19. warning が出た場合

warning があってもファイル生成される場合があります。warning は Human PM が必ず確認してください。

例:

* diff未提供
* test_result未提供
* created_at未指定
* source_prompt_reference未指定
* `.tmp/` 混入diff
* test_resultが `not_run`

warningがある場合は、converter実行前に補正または許容判断を行います。warning を放置したまま無確認でconverterへ進めません。

## 20. error が出た場合

error がある場合、原則ファイル生成されません。

例:

* 必須入力欠落
* forbidden content検出
* 既存ファイルがある
* path不存在
* diff/test resultの二重指定

errorを無視してconverterへ進みません。入力を直して再実行します。

## 21. 既存ファイルがある場合

input builder は既存6ファイルを上書きしません。既存ファイルがある場合は error になります。

対応は以下です。

* 別のoutput_dirを使う
* またはHuman PM確認の上、手動で削除して再実行する
* 自動上書きはしない

## 22. .tmp 出力の扱い

`.tmp/` の扱いは以下です。

* `.tmp/` は確認用
* commit対象にしない
* `changes.diff` に含めない
* sample run後は削除してよい
* 実run artifact化は別Taskで判断する

## 23. converter 実行前の確認

converter 実行前には、少なくとも以下を確認します。

- [ ] errorsが0である
- [ ] warningsを確認した
- [ ] 6ファイルが存在する
- [ ] `executor_metadata.json` がJSONとして読める
- [ ] `executor_run.md` の内容を確認した
- [ ] `git_diff.patch` が最新である
- [ ] `test_result.txt` が最新である
- [ ] `human_approval_note.md` が自動approvedではない
- [ ] `policy_check_note.md` が自動passではない
- [ ] raw prompt / raw response / system prompt / secret / token / `.env` が含まれていない
- [ ] converterへ渡してよいとHuman PMが判断した

## 24. やってよいこと

やってよいことは以下です。

* `.tmp/` に6ファイルdraftを生成する
* Human PMが生成物を確認する
* 必要に応じて `.tmp/` 内のdraftを手動修正する
* warningを見て入力を補正する
* `.tmp/` を削除する
* 次Taskでconverter接続を検討する

## 25. やってはいけないこと

やってはいけないことは以下です。

* 生成物をFormal Approvalとして扱う
* `approval_status: approved` に自動変更する
* `policy_decision: pass` に自動変更する
* 無確認でconverterへ渡す
* `.tmp/` をcommitする
* `.tmp/` をchanges.diffに含める
* 実run配下へ勝手に保存する
* 実API / LLM呼び出しを行う
* commit / push / merge / PR作成を行う
* Azure / SaaS / DB / 本番操作を行う

加えて、Cline自動投入もしません。

## 26. トラブルシューティング

### `.venv\Scripts\python.exe` が見つからない

* `.venv` 作成状況を確認する
* system Pythonで代替せず、一旦止めて確認する

### `ModuleNotFoundError`

* repo rootで実行しているか確認

### `existing_output_file`

* 既存出力があるため、別output_dirを使うか手動削除する

### `forbidden_content_detected`

* raw prompt / secret / token / `.env` が混入していないか確認

### `missing_required_field`

* `run_id` / `executor_name` / `task_title` / `executor_report` / `output_dir` を確認

### warningが出る

* converter実行前にHuman PMが許容可否を判断する

## 27. 今回の対象外

今回の対象外は以下です。

* input builder実装変更
* CLI追加
* converter実行
* converter変更
* schema変更
* tests変更
* examples変更
* runs変更
* 実run配下保存
* Cline自動投入
* Formal Approval自動化
* policy pass自動化
* 実API / LLM呼び出し

## 28. 次Taskへの接続

次Task候補は以下です。

```text
Sprint 13 Task 6: input builder と converter 実行手順の接続
```

目的:

* input builderで作った6ファイルdraftを、converter CLIへ渡す手順を整理する
* `.tmp/` 生成物をそのままconverterに渡せるか確認する
* converterが期待する入力構成との整合を確認する
* 実run配下に保存する前の安全な接続手順を作る

## 29. 完了判定

Sprint 13 Task 5では、input builder のHuman PM向け利用手順を整理した。
これにより、Cline完了後に .tmp 配下へ6入力ファイルdraftを生成し、Human PMが確認してからconverter接続へ進む運用手順が明確になった。
