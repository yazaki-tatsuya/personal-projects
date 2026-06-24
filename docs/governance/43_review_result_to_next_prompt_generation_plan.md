# Review Result to Next Prompt Generation Plan

## 1. この文書の目的

* `review_result.json` から next prompt 生成支援を行うための計画を整理する。
* いきなり実装ではなく、責務範囲・入出力・保存場所・安全境界を整理する。
* Human PM確認前提のdraft生成支援であることを明確にする。

## 2. 現在の到達点

* `review_result` の設計・schema・template仕様は整備済みである。
* `review_result_template.md` optional出力は実装済みである。
* 確定版 `review_result.json` / `review_result.md` の手動作成手順は整理済みである。
* `next_cline_prompt.md` 仕様は整理済みである。
* `ok` / `needs_fix` / `stop` の3パターンの手動サンプルは作成済みである。
* Task 6で `Go with planning` と判断済みである。

## 3. 生成支援の位置づけ

* 生成支援はClineへ直接投入するものではない。
* 生成支援の出力はHuman PM確認前のdraftである。
* Human PMが確認し、必要なら編集してからClineへ貼る。
* 生成支援はFormal Approvalではない。
* 生成支援はHuman PM判断の代替ではない。
* Governance Layerの次サイクルを開始しやすくするための補助機能である。
* `decision = ok` は正式承認ではない。
* `approval_status = approved` を自動付与しない。

## 4. converterに入れる案

converterへ組み込む案のメリット:

* 既存CLIの流れに乗せやすい。
* `--include-review-template` と同じ操作感にできる。
* run単位の出力にまとめやすい。

converterへ組み込む案のデメリット:

* converterの責務が広がりすぎる。
* External Executor出力の正規化と、Human PMレビュー後の次指示文生成が混ざる。
* `review_result` が未確定の段階で生成してしまう誤用リスクがある。
* Formal ApprovalやHuman PM判断と混同されやすい。

## 5. 別utilityにする案

別utilityにする案のメリット:

* converterの責務を保てる。
* 確定版 `review_result.json` を入力にすることを明確化できる。
* Human PMレビュー後の支援機能として分離できる。
* 将来、複数Executorや複数AIチーム化に拡張しやすい。

別utilityにする案のデメリット:

* CLIが増える。
* 初期実装では導線が少し複雑になる。
* README / usage guide で説明が必要になる。

## 6. 推奨方針

```text
推奨: 別utilityとして next prompt draft生成支援を設計する
```

理由:

* converterはExternal Executor出力をGovernance成果物へ正規化する責務に留める。
* next prompt生成支援はHuman PMレビュー後の支援機能である。
* 確定版 `review_result.json` を入力にする境界を明確にできる。
* Human PM確認前提のdraft生成として扱いやすい。
* 将来の複数AIエージェント運用にも分離したほうが拡張しやすい。

補足:

* 将来CLI上は同一入口に見せる可能性はある。

## 7. 入力ファイル

初期の基本入力は以下とする。

```text
review_result.json
```

補助入力として、将来以下を許容する可能性がある。

```text
review_result.md
human_summary.md
governance outputs
changes.diff
```

ただし初期実装では、基本入力は `review_result.json` のみにする方針とする。

必須参照フィールド:

```text
review_id
run_id
decision
decision_reason
next_action
next_task_candidate
human_notes
next_prompt_inputs.previous_task_result
next_prompt_inputs.constraints_to_carry_forward
next_prompt_inputs.allowed_files
next_prompt_inputs.forbidden_files
next_prompt_inputs.required_checks
```

## 8. 出力ファイル

初期の出力ファイルとして以下を推奨する。

```text
next_cline_prompt_draft.md
```

理由:

* Human PM確認前であることを明確にするため。
* 自動生成物をそのままClineへ投入しないため。
* `next_cline_prompt.md` と区別できるため。

補足:

* Human PM確認後に必要に応じて以下へ整理できる。

```text
next_cline_prompt.md
```

## 9. 保存場所

保存場所の推奨は以下とする。

```text
<run_dir>/review/next_cline_prompt_draft.md
```

例:

```text
runs/external_executor/<RUN_ID>/review/next_cline_prompt_draft.md
```

補足:

* `review_result.json` と同じ review ディレクトリに置く。
* Human PMレビュー結果と次指示文draftを近くに置く。
* docs配下のsampleは仕様・例示用であり、実run成果物ではない。

## 10. decision別の生成方針

| decision    | next_action            | 出力するdraftの性格             |
| ----------- | ---------------------- | ------------------------ |
| `ok`        | `proceed_to_next_task` | 次Task用draft              |
| `needs_fix` | `create_patch_task`    | Patch Task用draft         |
| `stop`      | `stop_and_investigate` | Investigation Task用draft |

追加方針:

* 不整合がある場合は生成しない。
* `decision` が未知の場合は生成しない。
* `next_action` が未知の場合は生成しない。
* 必須フィールド不足時はHuman PM確認エラーにする。

## 11. ok の生成方針

* `ok` の場合は次Task用draftを作る。
* `next_task_candidate` を次Task名の候補にする。
* allowed_files が空の場合はHuman PM追記欄を残す。
* forbidden_files と required_checks をそのまま引き継ぐ。
* `ok` は正式承認ではないことを必ず出力する。

## 12. needs_fix の生成方針

* `needs_fix` の場合はPatch Task用draftを作る。
* 次Taskへ進まない。
* 修正対象を allowed_files に限定する。
* 追加実装禁止を強調する。
* required_checks は関連テストまたは全体pytestを含める。
* 修正後に再レビューを受けることを明記する。
* `needs_fix` を次Task化しない。

## 13. stop の生成方針

* `stop` の場合はInvestigation Task用draftを作る。
* 次Taskへ進まない。
* Patch Taskにも進まない。
* 実装変更・自動修正は禁止する。
* allowed_files は原則空、または調査メモのみとする。
* `changes.diff 作成` セクションは原則出力しない。
* 調査結果をHuman PMへ報告し、次判断を待つ。
* `stop` をPatch Task化しない。

## 14. Human PM確認欄

* すべての出力draftにHuman PM確認欄を入れる。
* `ok` / `needs_fix` / `stop` で確認内容を変える。
* この確認欄は正式承認ではない。
* Human PMがCline投入前に確認する。
* 将来自動生成しても削除しない。

想定する確認観点:

* `ok`: 次Taskとして貼り付けてよいか、allowed_files が妥当か、正式承認と誤解しないか。
* `needs_fix`: 修正対象が限定されているか、追加実装禁止が明示されているか、再レビュー前提になっているか。
* `stop`: 実装を進めないことが明示されているか、調査範囲だけに留まっているか、Patch Task化していないか。

## 15. 自動化してよいこと

* decision に応じたテンプレート選択。
* review_result主要値の転記。
* next_prompt_inputs の転記。
* Human PM確認欄の挿入。
* 安全境界の挿入。
* 確認コマンド欄の下書き。
* 完了報告欄の下書き。
* allowed_files が空の場合のHuman PM追記欄挿入。
* forbidden_files の転記。
* required_checks の転記。

## 16. 自動化してはいけないこと

* Human PM判断の代替。
* Formal Approval付与。
* `approval_status = approved` の自動付与。
* decision の自動変更。
* next_action の自動変更。
* allowed_files の勝手な拡張。
* forbidden_files を削らない。
* required_checks を弱めない。
* `needs_fix` を次Task化すること。
* `stop` をPatch Task化すること。
* `stop` に `changes.diff 作成` を原則追加すること。
* allowed_files が空の場合に勝手に補完しないことに反する処理。
* commit / push / merge / PR作成。
* Azure / SaaS / DB / 本番操作。
* 実API / LLM呼び出し。

## 17. validation / safety check 方針

生成前チェック候補:

* `review_result.json` が存在する。
* JSONとして読める。
* `decision` が `ok` / `needs_fix` / `stop` のいずれかである。
* `decision` と `next_action` が整合している。
* `approval_status = approved` を自動付与しない。
* `next_prompt_inputs` が存在する。
* forbidden_files が空の場合は警告する。
* required_checks が空の場合は警告する。
* `stop` で allowed_files が広い場合は警告する。
* `needs_fix` で allowed_files が広い場合は警告する。
* raw prompt / secret / `.env` を出力しない。

## 18. CLI案

将来案として、以下のようなCLI案が考えられる。

```powershell
python -m governance.next_prompt_generator --review-result runs/external_executor/<RUN_ID>/review/review_result.json --output runs/external_executor/<RUN_ID>/review/next_cline_prompt_draft.md
```

別案:

```powershell
python -m governance.next_prompt_generator --run-dir runs/external_executor/<RUN_ID>
```

ただし今回のTaskではCLI実装しない。

## 19. 実装しないこと

今回実装しないものは以下である。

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

また、今回のTaskは、review_resultからnext prompt生成支援を行うための計画文書作成である。converter実装、CLI実装、utility実装、schema変更、tests変更、next prompt自動生成は行わない。

## 20. 次Taskへの接続

次Task候補:

```text
Sprint 12 Task 8: next prompt生成支援の詳細設計
```

目的:

* `governance.next_prompt_generator` の入出力・関数構成を設計する。
* decision別テンプレートをどう持つか決める。
* validation / safety check を具体化する。
* tests方針を決める。
* 最小実装へ進める前提を作る。

## 21. 残課題

* `needs_fix` / `stop` の実在review_resultサンプルは未整備である。
* `next_prompt_inputs` 欠落時の補完ルールが未決定である。
* warning / error の粒度が未決定である。
* 生成先ファイル名の最終確定が未完了である。
* converterとの関係整理に実装前の追加検討余地がある。
* tests設計が未着手である。
* docs sampleとrun artifactの整理方針が未確定である。
* 将来の複数Executor対応の整理が必要である。

## 22. 完了判定

```text
Sprint 12 Task 7では、review_result.json から next prompt draft を生成支援するための計画を整理した。
結論として、初期方針は converter へ統合せず、別utilityとして Human PM確認前提の next_cline_prompt_draft.md を生成支援する方向とした。
これにより、次Taskで詳細設計へ進む前提が整った。
```
