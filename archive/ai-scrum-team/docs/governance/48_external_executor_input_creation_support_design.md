# External Executor Input Creation Support Design

## 1. この文書の目的

この文書は、External Executor完了後に必要なGovernance入力6ファイルの作成支援を設計する。目的は、現在の手作業を減らし、自動化してよい範囲とHuman PM確認が必要な範囲を分け、次Taskで詳細設計へ進める前提を作ることである。

今回のTaskは実装ではなく設計である。`governance/` 配下の実装追加、CLI変更、tests変更、schema変更、converter変更は行わない。

## 2. 現在の到達点

Phase 2後半までで、External Executor結果をGovernance出力へ変換し、さらに次Cline指示文へ接続する導線は整備済みである。

* converterは入力6ファイルを前提にGovernance出力を生成できる。
* Phase 2後半では `review_result.json` から `next_cline_prompt_draft.md` を生成する次Cline指示文支援が整備済みである。
* `python -m governance.next_prompt_generator`、usage guide、run artifact化判断、Phase 2後半 completion assessmentが整備済みである。
* ただし、Cline完了後に入力6ファイルを作る作業はまだ手作業である。
* Sprint 13では、この手作業を支援する。

## 3. 入力6ファイルの位置づけ

入力6ファイルは、External Executorの作業結果をGovernance Layerに取り込むための境界である。converterはこれらを元に、以下を生成する。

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

入力品質が低いとGovernance出力の品質も下がる。diffが古い、pytest結果が未保存、Human PM承認状態が曖昧、policy確認が不十分、Cline完了報告を無検証で正式記録化している、といった状態では後続判断も弱くなる。したがって入力6ファイル作成支援は実用化上の重要ポイントである。

## 4. 入力6ファイル一覧

| ファイル | 役割 | 主な作成元 | 自動化方針 |
| --- | --- | --- | --- |
| `executor_metadata.json` | Executorやrun情報 | Human PM入力 / 既定値 | 半自動 |
| `executor_run.md` | Executor完了報告 | Cline完了報告 | 下書き生成可 |
| `git_diff.patch` | 変更差分 | `git diff` / `changes.diff` | 取得支援可 |
| `test_result.txt` | テスト結果 | pytest出力 | 取得支援可 |
| `human_approval_note.md` | Human PMの承認・非承認メモ | Human PM | 自動承認不可 |
| `policy_check_note.md` | 禁止事項・境界確認メモ | Human PM / checklist | 下書き生成可。ただし最終確認必須 |

## 5. 現在の手作業ポイント

現在の主な手作業ポイントは以下である。

* Cline完了報告を貼り付ける。
* 変更ファイル一覧を整理する。
* `changes.diff` を作る。
* pytest結果を保存する。
* Human PMの承認状態を明記する。
* policy上の禁止事項違反がないか確認する。
* 6ファイルを所定ディレクトリに配置する。
* ファイル名や形式を間違えやすい。

特に、diffの新旧、pytest結果の実行有無、Human Approvalの扱い、保存場所、ファイル名は間違えやすい。

## 6. 作成支援の基本方針

作成支援は、まずdraft / template生成支援に留める。

* Human PMが最終確認する。
* 入力6ファイル作成支援はHuman PM判断の代替ではない。
* `human_approval_note.md` は自動で approved にしない。
* `human_approval_note.md` は自動承認ではない。
* `policy_check_note.md` は自動で pass にしない。
* `policy_check_note.md` は正式なPolicy判定の代替ではない。
* `git_diff.patch` と `test_result.txt` は実際のコマンド出力を元にする。
* raw prompt / raw response / system prompt / secret / token / `.env` は保存しない。
* Cline完了報告をそのまま無検証で正式記録化しない。
* 入力6ファイルを作った後にconverterを実行する。

また、実API / LLM呼び出し、commit / push / merge / PR作成、Azure / SaaS / DB / 本番操作はしない。

## 7. 自動生成してよいもの

自動生成してよいものは、Human PM確認前のdraftまたはtemplateに限定する。

* `executor_metadata.json` の一部。
  * executor name。
  * run id。
  * task title。
  * timestamp。
  * source type。
* `executor_run.md` の下書き。
* `policy_check_note.md` のチェックリスト下書き。
* `human_approval_note.md` のテンプレート。
  * ただし承認状態は `not_requested` / `not_approved` など安全側にする。
* `git_diff.patch` の取得コマンド案。
* `test_result.txt` の取得コマンド案。

自動生成物は確定記録ではなく確認材料として扱う。

## 8. Human PM確認が必要なもの

Human PM確認が必要なものは以下である。

* Cline完了報告が正確か。
* 変更対象が許可範囲内か。
* `changes.diff` が最新か。
* pytest結果が実際に最新か。
* policy違反がないか。
* Human approvalをどう扱うか。
* converterに渡してよいか。
* 実runとして記録してよいか。

Human PMが最終確認する。支援utilityはFormal Approval、Policy pass確定、実run記録化、次Task着手判断を自動確定しない。

## 9. 自動生成してはいけないもの

以下は自動生成してはいけない。

* Formal Approval。
* `approval_status = approved`。
* Human PM判断。
* policy pass の確定。
* `human_approval_note.md` の承認済み化。
* raw prompt。
* raw response。
* system prompt。
* secret / token / `.env`。
* 実API / LLM呼び出し結果の捏造。
* 存在しないpytest結果。
* 存在しないgit diff。

Cline完了報告をそのまま無検証で正式記録化してはいけない。

## 10. 入力元として使える情報

入力元として使える情報は以下である。

* Cline完了報告。
* `git status --short`。
* `git diff`。
* `changes.diff`。
* pytest出力。
* 前Taskの `next_cline_prompt.md` または `next_cline_prompt_draft.md`。
* Human PMメモ。
* policy checklist。
* run id / task id / executor name。

ただし、raw prompt / raw response / system prompt / secret / token / `.env` は保存しない。

## 11. executor_metadata.json の作成支援方針

`executor_metadata.json` はJSON形式で、run id、executor名、task名、作成日時などを保持する。

* JSON形式にする。
* run id、executor名、task名、作成日時、source typeなどを保持する。
* 一部は既定値やCLI引数から埋められる。
* 不明な項目は `unknown` または null にする。
* secretやraw promptは含めない。
* Human PM確認前提とする。

metadataは実行文脈を整理するためのものであり、Formal Approvalの代替ではない。

## 12. executor_run.md の作成支援方針

`executor_run.md` は、External Executor完了報告を人間向けに整理するMarkdownである。

* Cline完了報告から下書き生成可能とする。
* 変更ファイル一覧、実施内容、テスト結果、未実施事項を整理する。
* Clineの主張をそのまま事実扱いしない。
* Human PMが内容確認する。
* raw prompt / raw response は保存しない。

Cline完了報告に「テスト成功」と書かれていても、実際の `test_result.txt` が存在しない場合はテスト成功として確定しない。

## 13. git_diff.patch の作成支援方針

`git_diff.patch` は、External Executor作業による変更差分を保存するためのファイルである。

* 実際の `git diff` または既存 `changes.diff` を元にする。
* 自動で差分を捏造しない。
* `.tmp/` や不要生成物を含めない。
* 対象外ファイル混入をwarningにする。
* diffが空の場合はHuman PM確認を要求する。

forbidden filesが含まれる場合はerror候補にする。古いdiff、空diff、関係ないファイルを含むdiff、禁止ファイルを含むdiffをそのままconverterへ渡さない。

## 14. test_result.txt の作成支援方針

`test_result.txt` は、実際に実行したpytest結果などを保存するためのファイルである。

* 実際に実行したpytest結果を保存する。
* 実行していない場合は `not_run` と明記する。
* 成功・失敗・skip数を記録する。
* テスト結果を捏造しない。
* 失敗時はconverter実行前にHuman PM確認を要求する。

初期支援では、pytest自動実行よりも、保存コマンド案や貼り付け先テンプレート提示を優先する。

## 15. human_approval_note.md の作成支援方針

`human_approval_note.md` は、Human PMの承認・非承認・未承認状態を記録するためのメモである。

* 自動承認しない。
* 初期テンプレートは `approval_status: not_requested` または `not_approved` 相当にする。
* Human PMが明示的に記入する。
* `ok` やQA passをformal approvalと混同しない。
* 自動生成する場合は未承認テンプレートまでとする。

`human_approval_note.md` は自動承認ではない。

## 16. policy_check_note.md の作成支援方針

`policy_check_note.md` は、禁止事項・安全境界・運用制約を確認するためのメモである。

* 禁止事項チェックリストの下書きは生成可能とする。
* 最終policy判断はHuman PM確認が必要である。
* secret / raw prompt / `.env` / 実API / 本番操作 / commit push merge PR などを確認する。
* `policy pass` を自動確定しない。
* warningがあればconverter前に確認する。

`policy_check_note.md` は正式なPolicy判定の代替ではない。チェックリスト下書きは確認漏れを減らすための補助である。

## 17. 将来utility案

将来utility名の候補は以下である。

```text
governance.external_executor_input_builder
```

または、以下の名前でもよい。

```text
governance.input_file_builder
```

責務候補は以下である。

* 入力6ファイルのテンプレート生成。
* Cline完了報告から `executor_run.md` draft 作成。
* `executor_metadata.json` draft 作成。
* `human_approval_note.md` 未承認テンプレート作成。
* `policy_check_note.md` checklist draft 作成。
* `git_diff.patch` / `test_result.txt` の保存支援。
* 必須ファイル存在チェック。
* forbidden file / secret key の簡易チェック。

このutilityはHuman PM判断の代替ではなく、作成漏れ、形式ミス、保存場所ミス、危険情報混入を減らすための支援に留める。

## 18. 入出力仕様案

入力候補は以下である。

```text
--run-id
--executor-name
--task-title
--executor-report
--diff
--test-result
--output-dir
```

出力候補は以下である。

```text
executor_metadata.json
executor_run.md
git_diff.patch
test_result.txt
human_approval_note.md
policy_check_note.md
```

初期方針は以下である。

* 最初はテンプレート生成とファイル配置支援。
* Human PM確認前提。
* converter実行は別ステップ。
* 実API / LLM呼び出しはしない。
* Cline自動投入はしない。

## 19. 保存場所と命名方針

推奨保存場所は以下である。

```text
runs/external_executor/<RUN_ID>/input/
```

または、既存サンプル構成に合わせる場合は以下も候補である。

```text
runs/external_executor/<RUN_ID>/
```

方針は以下である。

* 既存構成との整合を次Taskで確認する。
* run id は一意にする。
* `.tmp/` は下書き・確認用。
* run配下に置く場合はHuman PM確認後にする。

今回Taskでは実run配下への新規ファイル生成は行わない。

## 20. validation / safety check 方針

validation / safety check候補は以下である。

* 6ファイルが存在するか。
* JSONが読めるか。
* 必須項目があるか。
* diffが空でないか。
* diffに `.tmp/` が混入していないか。
* forbidden files が混入していないか。
* test_result が not_run / passed / failed のどれか判定できるか。
* `human_approval_note.md` が自動承認になっていないか。
* `policy_check_note.md` が自動passになっていないか。
* raw prompt / raw response / system prompt / secret / token / `.env` が含まれていないか。

これらはHuman PM確認を不要にするものではない。

## 21. warning / error 方針

error候補は以下である。

* 必須ファイル欠落。
* JSON不正。
* secret / token / `.env` 混入。
* raw prompt / system prompt 混入。
* diffに禁止ファイルが含まれる。
* 自動承認状態になっている。

warning候補は以下である。

* diffが空。
* test_result が not_run。
* pytest失敗。
* Cline完了報告が空。
* metadataの一部が unknown。
* policy checklist未確認。
* Human PM note未記入。

errorはconverter実行前に止めるべき状態を表す。warningはHuman PM確認を要求する状態を表す。

## 22. 実装しないこと

今回実装しないものは以下である。

* `governance/external_executor_input_builder.py`。
* CLI追加。
* tests追加。
* converter変更。
* schema変更。
* 実runファイル生成。
* Cline完了報告の自動取得。
* 実API / LLM呼び出し。
* Human PM判断の自動化。
* Formal Approval自動化。

加えて、next prompt generator変更、examples変更、runs変更、requirements変更、`.env` 作成・変更、commit / push / merge / PR作成、Azure / SaaS / DB / 本番操作、workflow実行、Cline自動投入も行わない。

## 23. 実用化ステップ

実用化は以下の段階で進める。

1. Task 1: 設計。
2. Task 2: 詳細設計。
3. Task 3: 最小テンプレート生成実装。
4. Task 4: sample run。
5. Task 5: usage guide。
6. Task 6: converter実行手順との接続。
7. Task 7: Phase 3役割分担への接続。

最初から完全自動化せず、Human PM確認前提で段階的に実用化する。

## 24. Phase 3への接続

入力6ファイル作成支援は、人間PM補助型AIチームの前段である。

* PM補助AIは、Cline完了報告を見て入力ファイルdraftを整える役割を持てる。
* Policy AIは、`policy_check_note.md` の確認を支援できる。
* QA AIは、`test_result.txt` の解釈を支援できる。
* Summary AIは、`executor_run.md` / `human_summary.md` / `review_result` の整理を支援できる。

ただしHuman PMが最終判断する。

## 25. Sprint 13次Taskへの接続

次Task候補は以下である。

```text
Sprint 13 Task 2: 入力6ファイル作成支援の詳細設計
```

目的は以下である。

* 将来utilityの関数構成を設計する。
* 入出力と保存場所を確定する。
* draft生成対象を決める。
* validation / safety checkを具体化する。
* tests方針を決める。

## 26. 残課題

残課題は以下である。

* 既存サンプル構成と `runs/.../input/` 構成の整合。
* Cline完了報告の入力形式。
* `changes.diff` と `git_diff.patch` の使い分け。
* pytest結果の形式ゆれ。
* Human PM noteの安全な初期値。
* policy checklistの粒度。
* 実在runでの試行タイミング。
* 複数Executor対応。
* Phase 3の役割分担。

## 27. 完了判定

```text
Sprint 13 Task 1では、External Executor完了後に必要となる入力6ファイル作成支援の設計を整理した。
結論として、まずはテンプレート生成とファイル配置支援から始め、Human PM確認前提で段階的に実用化する方針とした。
```

このTaskの完了時点で、6入力ファイルの目的、手作業で重い点、自動生成してよい範囲、Human PM確認が必要な範囲、将来utility案、次に詳細設計へ進んでよい理由を説明できる状態になった。
