# Next Prompt Generator Detailed Design

## 1. この文書の目的

* `review_result.json` から `next_cline_prompt_draft.md` を生成支援するための詳細設計を整理する。
* 次Taskで最小実装に入る前に、責務・関数・validation・CLI・tests方針を固める。
* 今回は実装ではなく詳細設計である。

## 2. 前提とスコープ

* 初期実装では、入力は確定版 `review_result.json` とする。
* 出力はHuman PM確認前の `next_cline_prompt_draft.md` とする。
* 保存場所は `<run_dir>/review/next_cline_prompt_draft.md` とする。
* `ok` / `needs_fix` / `stop` の3decisionに対応する。
* 生成支援はHuman PM判断の代替ではない。
* converterとは分離する。
* 生成されるものはCline投入前のdraftである。
* Human PMが最終確認してからClineへ貼る。

## 3. utilityの責務

将来のutility名として以下を想定する。

```text
governance.next_prompt_generator
```

責務:

* `review_result.json` を読み込む。
* 必須フィールドを検証する。
* `decision` と `next_action` の整合性を確認する。
* `decision` に応じたテンプレートを選ぶ。
* `review_result` の主要値をdraftへ転記する。
* `next_prompt_inputs` をdraftへ転記する。
* Human PM確認欄を挿入する。
* 安全境界を挿入する。
* `next_cline_prompt_draft.md` を生成する。

補足:

* 生成支援はHuman PM判断の代替ではない。
* 生成されるものはCline投入前のdraftであり、自動実行用ではない。
* `decision = ok` は正式承認ではない。
* `approval_status = approved` を自動付与しない。

## 4. 非責務

以下は `governance.next_prompt_generator` の非責務とする。

* Human PM判断の代替。
* Formal Approval付与。
* `approval_status = approved` の付与。
* `review_result.json` の生成。
* `review_result.json` の修正。
* converter処理。
* External Executor出力の正規化。
* Clineへの自動投入。
* commit / push / merge / PR作成。
* Azure / SaaS / DB / 本番操作。
* 実API / LLM呼び出し。

## 5. 入力仕様

初期入力は以下とする。

```text
review_result.json
```

必須フィールド:

```text
review_id
run_id
decision
decision_reason
next_action
next_task_candidate
human_notes
next_prompt_inputs
next_prompt_inputs.previous_task_result
next_prompt_inputs.constraints_to_carry_forward
next_prompt_inputs.allowed_files
next_prompt_inputs.forbidden_files
next_prompt_inputs.required_checks
```

補足:

* `next_task_candidate` は `needs_fix` / `stop` では null になり得る。
* `allowed_files` は空になり得るが、空の場合はHuman PM追記欄を出す。
* `forbidden_files` が空の場合はwarningとする。
* `required_checks` が空の場合はwarningとする。
* 入力は確定版 `review_result.json` を前提とし、未確定レビュー結果を扱わない。

## 6. 出力仕様

初期出力は以下とする。

```text
next_cline_prompt_draft.md
```

出力仕様:

* Human PM確認前のdraftである。
* 自動実行用ではない。
* 承認記録ではない。
* `next_cline_prompt.md` と区別する。
* Human PM確認後に必要に応じて `next_cline_prompt.md` へ整理する。
* Human PMが最終確認してからClineへ貼る。

## 7. 保存場所

推奨保存場所は以下とする。

```text
<run_dir>/review/next_cline_prompt_draft.md
```

例:

```text
runs/external_executor/<RUN_ID>/review/next_cline_prompt_draft.md
```

補足:

* `review_result.json` と同じ review ディレクトリに置く。
* docs配下のsampleは仕様・例示用であり、実run成果物とは分ける。
* 出力先が既に存在する場合の上書き方針は次Taskで具体化する。

## 8. 全体処理フロー

以下のフローを想定する。

```text
1. review_result.json のパスを受け取る
2. JSONを読み込む
3. 必須フィールドを検証する
4. decision / next_action の整合性を確認する
5. safety check を行う
6. decision別テンプレートを選ぶ
7. next_prompt_inputs を展開する
8. Human PM確認欄と安全境界を挿入する
9. next_cline_prompt_draft.md を組み立てる
10. 出力先へ保存する
11. warnings / errors を返す
```

## 9. 関数構成案

以下の関数構成案を想定する。

```text
load_review_result(path) -> dict
validate_review_result_for_prompt(review_result) -> ValidationResult
check_decision_next_action_consistency(review_result) -> ValidationResult
classify_prompt_kind(review_result) -> PromptKind
build_prompt_context(review_result) -> PromptContext
render_next_prompt_draft(context) -> str
render_ok_prompt(context) -> str
render_needs_fix_prompt(context) -> str
render_stop_prompt(context) -> str
build_human_pm_checklist(context) -> str
build_safety_boundary(context) -> str
write_next_prompt_draft(output_path, content) -> None
generate_next_prompt_draft(review_result_path, output_path) -> GenerationResult
```

ただし、今回は実装しない。

設計意図:

* 読み込み・validation・整合性確認・rendering・保存を分離する。
* decision別テンプレート分岐を `render_*` に閉じ込める。
* CLI層から再利用しやすい最小APIを残す。

## 10. data model / 戻り値方針

実装時に使う可能性がある概念:

```text
PromptKind:
- ok
- needs_fix
- stop

ValidationSeverity:
- error
- warning

ValidationIssue:
- severity
- code
- message
- field

ValidationResult:
- ok
- issues

PromptContext:
- review_id
- run_id
- decision
- decision_reason
- next_action
- next_task_candidate
- human_notes
- previous_task_result
- constraints_to_carry_forward
- allowed_files
- forbidden_files
- required_checks

GenerationResult:
- success
- output_path
- warnings
- errors
```

方針:

* error がある場合は生成しない。
* warning がある場合は生成してもよいが、draft内または完了報告に警告を出す。
* `stop` の場合はwarningを強めに扱う。
* `stop` では allowed_files や changes.diff 関連のwarningを安全側で判定する。

## 11. decision / next_action 整合性チェック

以下の対応を固定ルールとする。

```text
ok -> proceed_to_next_task
needs_fix -> create_patch_task
stop -> stop_and_investigate
```

整合性チェック方針:

* 不整合の場合は error とする。
* unknown decision は error とする。
* unknown next_action は error とする。
* 不整合時はdraft生成しない。

## 12. validation / safety check 詳細

以下のチェック候補を想定する。

* `review_result.json` が存在する。
* JSONとして読める。
* 必須フィールドが存在する。
* `decision` が `ok` / `needs_fix` / `stop` のいずれか。
* `next_action` がdecisionと整合する。
* `next_prompt_inputs` が存在する。
* `allowed_files` が配列である。
* `forbidden_files` が配列である。
* `required_checks` が配列である。
* `forbidden_files` が空なら warning。
* `required_checks` が空なら warning。
* `ok` で `next_task_candidate` が空なら warningまたはerror候補。
* `needs_fix` で `allowed_files` が広すぎる場合 warning。
* `stop` で `allowed_files` が広い場合 warningまたはerror候補。
* raw prompt / raw response / system prompt / secret / token / `.env` を出力しない。
* `approval_status = approved` を生成しない。

追加補足:

* `allowed_files` が空の場合は勝手に補完しない。
* `forbidden_files` を削らない。
* `required_checks` を弱めない。
* `needs_fix` を次Task化しない。
* `stop` をPatch Task化しない。

## 13. warning / error 方針

error例:

* JSONが読めない。
* 必須フィールドがない。
* decisionが未知。
* next_actionが未知。
* decision / next_action が不整合。
* `next_prompt_inputs` がない。

warning例:

* forbidden_files が空。
* required_checks が空。
* allowed_files が空。
* ok で next_task_candidate が null。
* needs_fix で allowed_files が広い。
* stop で allowed_files が指定されている。
* human_notes が空。

運用方針:

* error は生成停止条件とする。
* warning は生成継続可能だが、Human PMが確認できる形で露出する。
* `stop` のwarningは安全側で再判定し、必要なら error へ引き上げる余地を残す。

## 14. decision別テンプレート設計

テンプレート種別:

* `decision = ok`: Next Task draft
* `decision = needs_fix`: Patch Task draft
* `decision = stop`: Investigation Task draft

設計方針:

* テンプレートは初期実装ではコード内文字列でもよい。
* 将来テンプレートファイル化する余地がある。
* ただし初期実装では過度に複雑化しない。
* decisionごとの見出し構成差分は明示的に持つ。
* 安全境界とHuman PM確認欄は全テンプレート共通必須要素とする。

## 15. okテンプレート方針

* `next_task_candidate` をTask名候補として使う。
* allowed_files が空ならHuman PM追記欄を残す。
* forbidden_files をそのまま転記する。
* required_checks をそのまま転記する。
* `decision = ok` は正式承認ではないと明記する。
* `approval_status = approved` を意味しないと明記する。
* Cline投入前にHuman PM確認が必要と明記する。

補足:

* `ok` は「作業レビュー上、次Taskへ進める」を意味し、Formal Approvalや承認完了を意味しない。
* 次Task名候補はHuman PMが最終確定する前提でdraftに載せる。

## 16. needs_fixテンプレート方針

* Patch Taskとして出力する。
* 次Taskへ進まない。
* 指摘箇所のみ修正する。
* 追加実装を禁止する。
* allowed_files を修正対象として扱う。
* forbidden_files を広く維持する。
* required_checks を実行する。
* 修正後に再レビューを受ける。

補足:

* `needs_fix` を次Task化しない。
* レビューで指摘された範囲だけに作業を閉じ込める。
* ついで修正や周辺改善を禁止する文言を含める。

## 17. stopテンプレート方針

* Investigation Taskとして出力する。
* 次Taskへ進まない。
* Patch Taskにも進まない。
* 原因調査と影響確認のみ行う。
* 実装変更・自動修正を禁止する。
* allowed_files は原則空または調査メモのみ。
* `changes.diff 作成` セクションは原則出力しない。
* 調査結果をHuman PMへ報告し、次判断を待つ。

補足:

* `stop` をPatch Task化しない。
* `stop` では安全側の表現を最優先し、軽微修正へ丸めない。
* 調査メモ作成を許可する場合もHuman PM判断を残す。

## 18. Human PM確認欄の生成方針

* すべてのdraftにHuman PM確認欄を入れる。
* decisionごとにチェック項目を変える。
* この確認欄は正式承認ではない。
* 自動生成しても削除しない。
* Cline投入前の最終確認として扱う。

確認観点の例:

* `ok`: 次Taskとして貼り付けてよいか、allowed_files が妥当か、正式承認と誤解しないか。
* `needs_fix`: 修正対象が限定されているか、追加実装禁止が明示されているか、再レビュー前提になっているか。
* `stop`: 実装を進めないことが明示されているか、調査対象だけに留まっているか、Patch Task化していないか。

## 19. forbidden_files / allowed_files / required_checks の扱い

* allowed_files は作業可能範囲を示す。
* allowed_files が空ならHuman PM追記欄を残す。
* forbidden_files は削らず転記する。
* forbidden_files が空ならwarning。
* required_checks は弱めず転記する。
* required_checks が空ならwarning。
* `stop` では allowed_files を広げない。
* `needs_fix` では allowed_files を修正対象に限定する。

追加ルール:

* allowed_files が空の場合に勝手に補完しない。
* forbidden_files を削らない。
* required_checks を弱めない。

## 20. CLI詳細案

将来CLI案:

```powershell
python -m governance.next_prompt_generator --review-result runs/external_executor/<RUN_ID>/review/review_result.json --output runs/external_executor/<RUN_ID>/review/next_cline_prompt_draft.md
```

別案:

```powershell
python -m governance.next_prompt_generator --run-dir runs/external_executor/<RUN_ID>
```

オプション候補:

```text
--review-result
--run-dir
--output
--overwrite
--strict
--dry-run
```

CLI方針:

* 初期実装では `--review-result` と `--output` を優先する。
* `--run-dir` は後続でもよい。
* `--overwrite` の扱いは慎重にする。
* `--dry-run` では保存せず内容とwarningsを表示する案がある。

ただし、今回はCLIを実装しない。

## 21. tests方針

将来テスト候補:

* ok decision で Next Task draft が生成される。
* needs_fix decision で Patch Task draft が生成される。
* stop decision で Investigation Task draft が生成される。
* decision / next_action 不整合では生成しない。
* unknown decision では生成しない。
* 必須フィールド欠落では生成しない。
* forbidden_files が空ならwarning。
* required_checks が空ならwarning。
* stop では `changes.diff 作成` セクションを原則出さない。
* `approval_status = approved` を出力しない。
* Human PM確認欄を必ず含む。
* 安全境界を必ず含む。
* raw prompt / secret / `.env` を出力しない。

補足:

* 初期実装ではユニットテスト中心でよい。
* decision別renderingとvalidation結果の組み合わせを重点確認する。

## 22. README / usage guide 更新方針

実装時に更新する候補:

* `README.md`
* `docs/governance/24_phase1_converter_usage_guide.md`
* 新規 usage guide 候補:
  * `docs/governance/45_next_prompt_generator_usage_guide.md`

ただし、今回のTaskでは詳細設計文書とREADMEの参照追加のみとする。

## 23. 実装しないこと

今回実装しないもの:

* `governance/next_prompt_generator.py`
* CLI option
* converter統合
* schema変更
* tests追加
* `next_cline_prompt_draft.md` 実生成
* 実runへの新規出力
* next prompt自動投入
* Human PM判断の自動化
* Formal Approval連携

補足:

* 今回のTaskは詳細設計の文書作成である。
* `governance/next_prompt_generator.py` の実装、CLI実装、tests追加、schema変更、converter変更、実際の `next_cline_prompt_draft.md` 生成は行わない。

## 24. 次Taskへの接続

次Task候補:

```text
Sprint 12 Task 9: next prompt生成支援の最小実装
```

目的:

* `governance/next_prompt_generator.py` を最小実装する。
* 初期は `review_result.json` + `output_path` 入力に限定する。
* `ok` / `needs_fix` / `stop` の3decisionに対応する。
* validation / safety check を最小実装する。
* testsを追加する。

必要なら、Task 9の前に以下を挟む案もある。

```text
Sprint 12 Task 8.5: next prompt generator 詳細設計レビュー / 軽微補正
```

## 25. 残課題

* 実在の `needs_fix` / `stop` review_result サンプル未整備。
* `allowed_files` が空の場合のHuman PM補完ルール。
* warning / error の粒度。
* overwrite方針。
* dry-run方針。
* templateのコード内管理かファイル管理か。
* usage guide 作成タイミング。
* 複数Executor対応。
* Phase 3の複数AIチーム運用との接続。

## 26. 完了判定

```text
Sprint 12 Task 8では、review_result.json から next_cline_prompt_draft.md を生成支援するための詳細設計を整理した。
これにより、次Taskで governance.next_prompt_generator の最小実装へ進む前提が整った。
```
