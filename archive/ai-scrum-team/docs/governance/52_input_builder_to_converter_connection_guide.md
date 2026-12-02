# Input Builder to Converter Connection Guide

## 1. この文書の目的

* input builderで生成した6入力ファイルdraftをconverter CLIへ渡す手順を整理する
* converter実行前後のHuman PM確認観点を整理する
* `.tmp/` 出力と実run artifact化の境界を整理する
* 今回は接続手順の文書化であり、実装変更ではない

## 2. Sprint 13の位置づけ

Sprint 13はPhase 2.5、つまりPhase 3前のGovernance loop実用化補強である。

* Phase 2は完了済み
* Sprint 13はPhase 3本体ではない
* Sprint 13の目的は、Cline完了後からGovernance出力生成までの手作業を減らすこと
* Task 6でinput builderとconverter実行手順を接続し、Task 7でSprint 13を完了評価する

## 3. 接続対象

* input builder:
  * module: `governance.external_executor_input_builder`
  * main function: `build_external_executor_inputs`
  * output: 6 input draft files
* converter:
  * module: `governance.external_executor_converter`
  * CLI: `python -m governance.external_executor_converter`
  * input: 6 input files
  * output: Governance output files
* Human PM:
  * input builder出力を確認する
  * converter実行可否を判断する
  * converter出力を確認する

## 4. 全体フロー

```text
1. Cline作業完了
2. Cline完了報告・diff・pytest結果を準備
3. input builderを実行
4. .tmp 配下に6入力ファイルdraftを生成
5. Human PMが6入力ファイルdraftを確認
6. 問題があれば入力修正または再生成
7. 問題がなければ converter CLI を .tmp 出力先に対して実行
8. converter が Governance出力を .tmp 配下に生成
9. Human PMがGovernance出力を確認
10. 必要に応じてreview_result作成やnext prompt生成へ進む
11. 実run artifact化は別途判断
```

## 5. input builder 実行後の前提

* 6入力ファイルが生成済み
* errorsが0
* warningsは確認済み
* `.tmp/external_executor_input_builder/<RUN_ID>/` などに出力済み
* `human_approval_note.md` は `approval_status: not_requested`
* `policy_check_note.md` は `policy_decision: requires_human_review`
* raw prompt / secret / token / `.env` が含まれていないことを確認済み
* input builder出力はHuman PM確認前提のdraftである
* converter実行はHuman PM確認後に行う
* `.tmp/` は確認用でありcommit対象ではない

## 6. converter 実行前のHuman PM確認

```markdown
- [ ] input builder result の errors が0である
- [ ] warningsを確認し、許容または補正済みである
- [ ] 6入力ファイルが存在する
- [ ] `executor_metadata.json` がJSONとして読める
- [ ] `executor_run.md` がCline完了報告を過大表現していない
- [ ] `git_diff.patch` が最新である
- [ ] `git_diff.patch` に `.tmp/` や対象外ファイルが混入していない
- [ ] `test_result.txt` が最新である
- [ ] 失敗テストがある場合、内容を確認済みである
- [ ] `human_approval_note.md` が自動approvedではない
- [ ] `policy_check_note.md` が自動passではない
- [ ] raw prompt / raw response / system prompt / secret / token / `.env` が含まれていない
- [ ] converterへ渡してよいとHuman PMが判断した
```

補足:

* `human_approval_note.md` は自動承認ではない
* `approval_status: approved` を自動生成しない
* `policy_check_note.md` は自動policy passではない
* `policy_decision: pass` を自動生成しない
* Cline完了報告をそのまま無検証で正式記録化しない

## 7. converter input directory の決め方

基本形:

```text
.tmp/external_executor_input_builder/<RUN_ID>/
```

例:

```text
.tmp/external_executor_input_builder/RUN-S13-T4-INPUT-BUILDER-SAMPLE/
```

* input builderが生成した6ファイルのあるディレクトリを指定する
* 実run配下ではなくまず `.tmp/` を使う
* converterが期待する入力6ファイルが直下にある必要がある
* `input/` サブディレクトリを使う場合はconverter inputにそのサブディレクトリを指定する

## 8. converter output directory の決め方

初期推奨:

```text
.tmp/governance_output/<RUN_ID>/
```

例:

```text
.tmp/governance_output/RUN-S13-T4-INPUT-BUILDER-SAMPLE/
```

* converter出力もまず `.tmp/` に出す
* 実run配下にはまだ保存しない
* 既存出力がある場合は削除するか別output_dirを使う
* `.tmp/` はcommit対象にしない
* `changes.diff` に含めない

## 9. converter CLI 実行例

```powershell
.venv\Scripts\python.exe -m governance.external_executor_converter `
  --input .tmp\external_executor_input_builder\RUN-S13-T4-INPUT-BUILDER-SAMPLE `
  --output .tmp\governance_output\RUN-S13-T4-INPUT-BUILDER-SAMPLE
```

* `.venv\Scripts\python.exe` を使う
* system Pythonで代替しない
* repo rootで実行する
* 今回の文書では実行手順を整理するが、実run保存には進めない
* 実API / LLM呼び出しはしない

## 10. review template を生成する場合

```powershell
.venv\Scripts\python.exe -m governance.external_executor_converter `
  --input .tmp\external_executor_input_builder\RUN-S13-T4-INPUT-BUILDER-SAMPLE `
  --output .tmp\governance_output\RUN-S13-T4-INPUT-BUILDER-SAMPLE `
  --include-review-template
```

* `--include-review-template` は任意
* `review/review_result_template.md` を生成する
* templateはHuman PM判断の補助
* finalized `review_result.json/md` ではない
* Formal Approvalではない
* `review_result_template.md` は判断補助であり、Human PMの最終判断ではない

## 11. converter 実行後に生成されるGovernance出力

標準出力:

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

optional:

```text
review/review_result_template.md
```

* converterの出力はGovernance記録であり、Human PMの最終承認ではない
* converterのGovernance出力もFormal Approvalではない
* `approval.json` が `not_requested` であることが安全側
* `policy_decision.json` は入力に応じたpolicy判断材料であり、Human PM確認が必要

## 12. Governance出力の確認順序

```text
1. human_summary.md
2. qa_result.json
3. policy_decision.json
4. approval.json
5. audit_event.jsonl
6. evidence.json
7. ai_artifact.json
8. runtime.json
9. review/review_result_template.md
```

* まずHuman PMが読めるsummaryから確認する
* QA / policy / approval の安全境界を確認する
* audit / evidence / runtime で記録の整合を見る
* review templateは最後に判断補助として見る

## 13. human_summary.md の確認

* run_idやtask内容が合っている
* 変更内容が過大表現されていない
* QA結果が反映されている
* policy / approval の状態が安全側である
* Human PMが次判断に使える内容である

## 14. qa_result.json の確認

* test_result.txt の内容が反映されている
* passed / failed / not_run の扱いが妥当
* failedがある場合はconverter出力があっても先へ進まない可能性がある
* QA pass はFormal Approvalではない

## 15. policy_decision.json の確認

* policy_decision が安全側である
* forbidden contentや禁止操作が混入していない
* policy passを自動承認と混同しない
* warningやfailがある場合はHuman PMが止める

## 16. approval.json の確認

* `approval_status` が `not_requested` など安全側である
* `approved` になっていないことを確認する
* Formal ApprovalはHuman PMが別途行う
* QA pass / policy pass / review ok とapprovalを混同しない

## 17. audit_event.jsonl の確認

* run_idが合っている
* 実行イベントが記録されている
* converter由来の記録として自然か
* secret / raw prompt / raw response が含まれていない

## 18. evidence.json / ai_artifact.json / runtime.json の確認

* evidenceが入力ファイルを参照している
* ai_artifactがExecutor成果物の要約になっている
* runtimeがExternal Executor由来として記録されている
* raw prompt / secret を含まない

## 19. review_result_template.md の確認

* 生成されている場合のみ確認する
* Human PM review用のtemplateである
* finalized review_resultではない
* `ok / needs_fix / stop` はHuman PMが判断する
* Formal Approvalではない

## 20. warning / error がある場合の扱い

* input builderでerrorがある場合はconverterへ進まない
* input builderでwarningがある場合はHuman PMが確認してから進む
* converterが失敗した場合は出力を正式記録扱いしない
* converter出力にpolicy warning/failがある場合はHuman PMが止める
* converter出力にapproval approvedが出ていた場合は異常として扱う

## 21. .tmp 出力の扱い

* input builder出力もconverter出力もまず `.tmp/` に置く
* `.tmp/` はcommit対象にしない
* `changes.diff` に含めない
* sample / rehearsal用途
* 必要に応じて削除してよい
* 実run artifact化は別途Human PM判断

## 22. 実run artifact化の判断

* `.tmp/` でHuman PM確認後、必要に応じて `runs/external_executor/<RUN_ID>/` へ保存する
* ただし現時点では自動化しない
* 保存対象候補:
  * input 6 files
  * governance outputs
  * review template
  * finalized review_result
  * next prompt
* 実run artifact化は次フェーズまたは別Taskで方針化する
* Human PMが「記録として残す価値あり」と判断したもののみ保存する

## 23. やってよいこと

* `.tmp/` でinput builderを実行する
* `.tmp/` でconverterを実行する
* 6入力ファイルをHuman PMが確認する
* Governance出力をHuman PMが確認する
* review templateを判断補助として使う
* `.tmp/` を削除する
* 実run artifact化の要否をHuman PMが判断する

## 24. やってはいけないこと

* input builder出力を無確認でconverterへ渡す
* converter出力をFormal Approvalとして扱う
* `approval_status: approved` を自動設定する
* `policy_decision: pass` を自動確定する
* review templateをfinalized review_resultとして扱う
* `.tmp/` をcommitする
* `.tmp/` をchanges.diffに含める
* 実run配下に勝手に保存する
* 実API / LLM呼び出しを行う
* commit / push / merge / PR作成を行う
* Azure / SaaS / DB / 本番操作を行う
* Cline自動投入を行う

## 25. トラブルシューティング

* `.venv\Scripts\python.exe` が見つからない
  * `.venv` の有無を確認し、system Pythonで代替しない
* converter input missing file
  * 6入力ファイルがinput directory直下にあるか確認
* converter output already exists
  * 別output_dirを使うか、Human PM確認後に削除する
* policy warning/fail
  * 内容を確認し、修正または停止する
* approvalがapprovedになっている
  * 異常として扱い、converter/inputの設計を確認する
* mojibake
  * UTF-8で保存されているか確認する
* `.tmp/` がgit statusに出る
  * commitしない。必要なら削除する

## 26. 次Taskへの接続

次Task候補として以下を想定する。

```text
Sprint 13 Task 7: Phase 2.5 completion assessment
```

目的:

* Sprint 13で実用化補強として何ができたかを総括する
* input builder設計・実装・sample run・usage guide・converter接続手順を完了評価する
* Phase 3に進める状態か判断する
* Phase 3の最初のTask候補を整理する

## 27. 完了判定

```text
Sprint 13 Task 6では、input builderで生成した6入力ファイルdraftをconverter CLIへ渡す手順を整理した。
これにより、Cline完了後からGovernance出力生成までの入口側の手作業削減フローが明確になり、Sprint 13 completion assessmentへ進む前提が整った。
```

補足安全境界:

* 実run配下保存はまだ自動化しない
* Cline完了報告をそのまま無検証で正式記録化しない
* commit / push / merge / PR作成はしない
* Azure / SaaS / DB / 本番操作はしない
* 実API / LLM呼び出しはしない
* Cline自動投入はしない
