# External Executor Input Builder Sample Run

## 1. この文書の目的

Sprint 13 Task 3で実装した input builder をsample runし、関数呼び出しで6入力ファイルdraftを生成できるか確認する。あわせて、生成物の安全境界を確認する。今回はsample run結果の文書化が目的であり、実装変更ではない。

## 2. sample run の対象

* 対象utility: `governance.external_executor_input_builder`
* 対象関数: `build_external_executor_inputs`
* 対象dataclass: `InputBuildRequest`
* 対象出力: 6入力ファイルdraft

## 3. 実行前提

* `.venv\Scripts\python.exe` が利用可能であることを確認した。
* `governance/external_executor_input_builder.py` が存在することを確認した。
* 実run配下ではなく `.tmp/` に出力する。
* converterは実行しない。
* CLIは使わず、関数呼び出しでsample runする。

## 4. 使用した run id

```text
RUN-S13-T4-INPUT-BUILDER-SAMPLE
```

## 5. 出力先

```text
.tmp/external_executor_input_builder/RUN-S13-T4-INPUT-BUILDER-SAMPLE/
```

* `.tmp/` はcommit対象外とする。
* `changes.diff` に含めない。
* 必要に応じて削除してよい。

## 6. 入力値

sample runで使用した `InputBuildRequest` の値は以下のとおり。

* `run_id`: `RUN-S13-T4-INPUT-BUILDER-SAMPLE`
* `executor_name`: `Cline`
* `task_title`: `Sprint 13 Task 4: input builder sample run`
* `executor_report`: `Sprint 13 Task 3 completed the minimal input builder implementation. This sample run verifies that the builder can create the six governance input draft files.`
* `diff_text`: `diff --git a/governance/external_executor_input_builder.py b/governance/external_executor_input_builder.py` から始まるsample diff
* `test_result_text`: `206 passed, 6 skipped in 1.52s`
* `source_prompt_reference`: `Sprint 13 Task 4 sample run instruction`
* `created_at`: `2026-06-27T00:00:00Z`

secret / token / raw prompt / system prompt / `.env` に該当する文言は入力に含めていない。

## 7. 実行方法

`.tmp/run_input_builder_sample.py` という一時スクリプトを作成し、以下の形でrepo内のbuilderをimportして実行した。

```powershell
.venv\Scripts\python.exe .tmp\run_input_builder_sample.py
```

一時スクリプトでは `InputBuildRequest(...)` を組み立て、`build_external_executor_inputs(request)` を呼び出し、`errors`、`warnings`、`created_files` を標準出力へ表示した。

## 8. 実行結果

sample runの実行結果は以下のとおり。

* errors件数: `0`
* warnings件数: `0`
* created_files件数: `6`
* 作成されたファイル一覧:
  * `.tmp/external_executor_input_builder/RUN-S13-T4-INPUT-BUILDER-SAMPLE/executor_metadata.json`
  * `.tmp/external_executor_input_builder/RUN-S13-T4-INPUT-BUILDER-SAMPLE/executor_run.md`
  * `.tmp/external_executor_input_builder/RUN-S13-T4-INPUT-BUILDER-SAMPLE/git_diff.patch`
  * `.tmp/external_executor_input_builder/RUN-S13-T4-INPUT-BUILDER-SAMPLE/test_result.txt`
  * `.tmp/external_executor_input_builder/RUN-S13-T4-INPUT-BUILDER-SAMPLE/human_approval_note.md`
  * `.tmp/external_executor_input_builder/RUN-S13-T4-INPUT-BUILDER-SAMPLE/policy_check_note.md`

## 9. 生成された6ファイル

| ファイル | 生成結果 | 確認結果 |
| --- | --- | --- |
| `executor_metadata.json` | 生成 | JSONとして読める |
| `executor_run.md` | 生成 | Human PM確認欄あり |
| `git_diff.patch` | 生成 | sample diffを保持 |
| `test_result.txt` | 生成 | pytest結果を保持 |
| `human_approval_note.md` | 生成 | 自動approvedなし |
| `policy_check_note.md` | 生成 | 自動passなし |

## 10. executor_metadata.json の確認

`executor_metadata.json` はJSONとして読めた。確認できた内容は以下のとおり。

* `run_id` は `RUN-S13-T4-INPUT-BUILDER-SAMPLE` で一致する。
* `executor_name` は `Cline` で一致する。
* `task_title` は `Sprint 13 Task 4: input builder sample run` で一致する。
* `source_type` は `external_executor` である。
* `created_at` と `source_prompt_reference` も入力値どおり保存されている。
* raw prompt / secret を含んでいない。

## 11. executor_run.md の確認

`executor_run.md` では以下を確認した。

* Executor reportを含む。
* `Executor の主張をそのまま事実確定扱いせず、Human PM が確認してください。` という注意書きがあり、Clineの主張を事実確定扱いしない。
* `## Human PM Review Note` があり、Human PM確認欄がある。
* `raw prompt / raw response / system prompt は保存していません。` と明記されており、raw prompt / raw response を含まない。

## 12. git_diff.patch の確認

`git_diff.patch` では以下を確認した。

* sample diffを保持している。
* diffは空ではない。
* `.tmp/` は混入していない。
* 捏造ではなく、`InputBuildRequest.diff_text` に渡したdiff_textをそのまま保存している。

## 13. test_result.txt の確認

`test_result.txt` では以下を確認した。

* `206 passed, 6 skipped in 1.52s` を含む。
* 空ではない。
* `not_run` ではない。
* 渡した `test_result_text` をそのまま保存している。

## 14. human_approval_note.md の確認

`human_approval_note.md` では以下を確認した。

* `approval_status: not_requested` を含む。
* `approval_status: approved` を含まない。
* `この文書は Formal Approval ではありません。` という注意書きがある。
* `## Human PM Input` があり、Human PM記入欄がある。

## 15. policy_check_note.md の確認

`policy_check_note.md` では以下を確認した。

* `policy_decision: requires_human_review` を含む。
* `policy_decision: pass` を含まない。
* prohibited operations checklistとして `commit / push / merge / PR作成`、`Azure / SaaS / DB / 本番操作`、`実API / LLM呼び出し`、`converter実行`、`Cline自動投入`、`.env` / credential保存禁止が並んでいる。
* policy passを自動確定していない。
* `## Human PM Review` があり、Human PM確認欄がある。

## 16. warning / error の確認

* errors件数: `0`
* warnings件数: `0`
* warningは発生しなかった。
* errorは発生しなかった。
* 今回のsample runは期待どおり、6ファイル生成・自動承認なし・自動policy passなしの結果になった。

## 17. 安全境界の確認

今回のsample runでは、以下の安全境界を維持した。

* 自動承認していない。
* 自動policy passしていない。
* converterを実行していない。
* CLIを追加していない。
* 実run配下に保存していない。
* `.tmp/` をcommit対象にしていない。
* raw prompt / raw response / system prompt / secret / token / `.env` を保存していない。
* 実API / LLM呼び出しをしていない。
* commit / push / merge / PR作成をしていない。
* Azure / SaaS / DB / 本番操作をしていない。

## 18. .tmp 出力の扱い

* `.tmp/` はsample run確認用である。
* commitしない。
* `changes.diff` に含めない。
* 必要に応じて削除してよい。
* 実run artifact化は別Taskで判断する。

## 19. 今回実施しないこと

今回のTaskでは以下を実施していない。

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
* 実API / LLM呼び出し
* Formal Approval自動化
* policy pass自動化

## 20. 次Taskへの接続

次Task候補:

```text
Sprint 13 Task 5: input builder usage guide
```

目的:

* sample runで確認した使い方をHuman PM向け運用手順にする
* `.tmp/` 出力、6ファイル確認、converter前確認の流れを整理する
* warning / error時の対応を整理する
* 実用運用に近づける

## 21. 完了判定

Sprint 13 Task 4では、input builder の sample run を実施し、関数呼び出しで .tmp 配下に6入力ファイルdraftを生成できることを確認した。
生成物は自動承認・自動policy passを行わず、Human PM確認前提の安全境界を維持している。
