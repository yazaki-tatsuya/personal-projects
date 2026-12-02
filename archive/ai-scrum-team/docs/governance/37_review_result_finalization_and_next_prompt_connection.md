# Review Result Finalization and Next Prompt Connection

## 1. この文書の目的

* `review_result_template.md` を見たHuman PMが確定版 `review_result` を作成する手順を整理する。
* 確定版 `review_result` から次Cline指示文へ接続する考え方を整理する。
* 今回は実装ではなく、運用・接続ルールの文書化である。

## 2. 現在の位置づけ

* converter / CLI は optional で `review_result_template.md` を生成できる。
* templateは未確定のレビュー材料である。
* 確定版 `review_result.json` / `review_result.md` はHuman PMレビュー後に作る。
* 確定版 `review_result.json` は `review_result.schema.json` の対象である。
* 確定版 `review_result` は次Cline指示文の入力になる。

## 3. 入力となる成果物

Human PMは、少なくとも以下の成果物を入力として確認する。

```text
runtime.json
evidence.json
audit_event.jsonl
ai_artifact.json
qa_result.json
policy_decision.json
approval.json
human_summary.md
review/review_result_template.md
changes.diff
Cline完了報告
```

確認時の前提:

* `review_result_template.md` だけで判断しない。
* 既存8出力、diff、Cline完了報告を合わせて確認する。
* 必要に応じて対象ファイルそのものも確認する。

## 4. Human PMが確認する観点

Human PMは以下の観点でレビューする。

* QA結果は通っているか。
* Policy結果はpass / warn / fail のどれか。
* Approval状態は `not_requested` のままか。
* Audit eventは存在するか。
* diffがTask範囲内か。
* 禁止ファイル変更がないか。
* 文字化けがないか。
* secret / token / raw prompt / raw response が含まれていないか。
* Cline完了報告とdiffが整合しているか。
* 次Taskに進めるか。
* Patch Taskが必要か。
* 停止して調査すべきか。

## 5. 確定版review_resultの作成手順

以下の流れで確定版 `review_result` を作成する。

```text
1. review_result_template.md を開く
2. 既存8出力を確認する
3. changes.diff を確認する
4. Cline完了報告と照合する
5. Human PMが ok / needs_fix / stop を判断する
6. review_result.json を作成する
7. review_result.md を作成する
8. review_result.json を schema validation する
9. 次Cline指示文へ渡す情報を整理する
```

補足:

* `review_result.json` は構造化された確定版レビュー結果として扱う。
* `review_result.md` は人間向け要約として扱う。
* schema validation は `schemas/governance/review_result.schema.json` を基準に行う。

## 6. decision別の扱い

| decision    | 意味            | next_action            | 次Cline指示文      |
| ----------- | ------------- | ---------------------- | -------------- |
| `ok`        | Task完了と判断     | `proceed_to_next_task` | 次Taskの実装・文書化指示 |
| `needs_fix` | 軽微または限定修正が必要  | `create_patch_task`    | Patch Task指示   |
| `stop`      | 安全上・品質上の問題で停止 | `stop_and_investigate` | 調査・停止指示        |

追加ルール:

* `ok` は正式承認ではない。
* `needs_fix` は失敗ではなく、修正タスク化である。
* `stop` は次実装に進まない。
* どの場合もHuman PMが判断する。

## 7. next_prompt_inputsの考え方

`review_result.json` の `next_prompt_inputs` には、次Cline指示文へ引き継ぐ材料を入れる。

* `previous_task_result`: 前Taskで何が完了したか、または `ok` / `needs_fix` / `stop` の結果を示す。
* `constraints_to_carry_forward`: 次Taskにも引き継ぐ制約を列挙する。
* `allowed_files`: 次Taskで変更してよいファイル候補を示す。
* `forbidden_files`: 次Taskで変更してはいけないファイル候補を示す。
* `required_checks`: 次Task完了時に必要な確認コマンドを示す。

整理の観点:

* `previous_task_result`: 前Taskで何が完了したかを短く明示する。
* `constraints_to_carry_forward`: 禁止操作、変更禁止領域、承認境界などを次Taskへ持ち越す。
* `allowed_files`: 次Taskのスコープを広げすぎないように変更可能範囲を限定する。
* `forbidden_files`: 既存制約や安全境界に関わる変更禁止領域を維持する。
* `required_checks`: `git status --short` や必要な pytest など、完了時確認を具体化する。

## 8. okの場合の次Cline指示文接続

`decision = ok` の場合:

* 次Taskに進む。
* `next_action = proceed_to_next_task` とする。
* `previous_task_result` に今回の完了内容を入れる。
* 次Taskの目的を明確にする。
* 前Taskから引き継ぐ禁止事項を明記する。
* 変更可能ファイルを限定する。
* 必要なテストを明記する。

次Cline指示文の方向性:

```text
前Taskは完了済み。
次Taskでは <next_task_candidate> に進む。
ただし、前Taskで守った安全境界を引き継ぎ、禁止ファイル・禁止操作を維持する。
```

## 9. needs_fixの場合の次Cline指示文接続

`decision = needs_fix` の場合:

* 次Taskには進まない。
* Patch Taskを作る。
* `next_action = create_patch_task` とする。
* 修正対象を限定する。
* 追加実装ではなく、指摘箇所だけを直す。
* 全体pytestまたは関連テストを確認する。

次Cline指示文の方向性:

```text
前Taskは未完了。
レビューで以下の修正が必要と判断した。
今回は追加実装ではなく、指摘箇所の軽微補正のみを行う。
```

## 10. stopの場合の次Cline指示文接続

`decision = stop` の場合:

* 実装を進めない。
* `next_action = stop_and_investigate` とする。
* 原因調査、差分確認、安全確認を優先する。
* 必要に応じて人間PMへエスカレーションする。
* commit / push / merge / PR作成は禁止する。

次Cline指示文の方向性:

```text
前Taskは停止判断。
今回は実装を進めず、原因調査と影響範囲確認のみを行う。
```

## 11. review_result.mdの役割

* `review_result.md` は人間向けの確定レビュー結果である。
* `review_result.json` の内容を読みやすく要約する。
* 次Taskへ進む理由または止める理由を明記する。
* 正式承認書ではない。
* Human PMのレビュー結果を共有するための文書である。

## 12. approval.jsonとの責務分離

* `approval.json` は正式承認状態を扱う。
* `review_result.json` は作業レビュー結果を扱う。
* `decision = ok` は `approval_status = approved` ではない。
* `approval_status = not_requested` はPhase 1 / Phase 2初期では通常状態である。
* Human PMレビューとFormal Approvalは分ける。
* converterやtemplateはFormal Approvalを付与しない。

## 13. 安全境界

* Human PMが最終判断する。
* converterは判断しない。
* templateは判断しない。
* `ok` は正式承認ではない。
* QA passは承認ではない。
* Policy passは承認ではない。
* raw prompt / raw response / system prompt / secret / token / `.env` は保存しない。
* commit / push / merge / PR作成は明示依頼がない限り行わない。
* Azure / SaaS / DB / 本番操作は行わない。

## 14. Human PMレビューのチェックリスト

```markdown
- [ ] Cline完了報告とdiffが一致している
- [ ] 変更ファイルがTask範囲内である
- [ ] 禁止ファイルが変更されていない
- [ ] QA結果が確認済みである
- [ ] Policy結果が確認済みである
- [ ] Approval状態が確認済みである
- [ ] Audit eventが確認済みである
- [ ] 文字化けがない
- [ ] secret / token / raw prompt / raw response が含まれていない
- [ ] next_action が妥当である
- [ ] next_prompt_inputs が次Taskに使える粒度になっている
```

## 15. next_cline_prompt.mdへの将来接続

* 将来、確定版 `review_result.json` から `next_cline_prompt.md` を生成する候補がある。
* 初期段階ではHuman PMが手動で次Cline指示文を作る。
* `next_prompt_inputs` はその材料になる。
* next prompt生成は次Task以降で扱う。
* 自動生成する場合も、Human PMが最終確認する。

## 16. 実装しないこと

今回実装しないものは以下である。

* `review_result.json` 自動生成
* `review_result.md` 自動生成
* `next_cline_prompt.md` 自動生成
* schema変更
* converter変更
* CLI変更
* tests変更
* approval workflow実装
* 複数Executor統合

## 17. テスト・検証方針

今回のTaskでは文書追加のみであるため、pytestは必須ではない。

ただし、今後実装する場合の検証候補は以下である。

* `review_result.json` がschemaに通ること
* `decision` と `next_action` の組み合わせが妥当であること
* `approval_status = approved` を自動付与していないこと
* `next_prompt_inputs` が空でないこと
* `next_cline_prompt.md` に禁止事項が引き継がれること

## 18. 次Taskへの接続

次Task候補:

```text
Sprint 12 Task 2: next_cline_prompt.md 仕様設計
```

目的:

* 確定版 `review_result` から次Cline指示文へ接続するための `next_cline_prompt.md` の構成を設計する。
* `decision = ok` / `needs_fix` / `stop` それぞれのプロンプト形を整理する。
* Human PMが最終確認できる形にする。

## 19. 残課題

* 確定版 `review_result.json` の作成支援
* 確定版 `review_result.md` の作成支援
* `next_cline_prompt.md` の仕様設計
* `review_result.json` からの自動プロンプト生成
* 複数Executor時のレビュー統合
* Formal Approval workflowとの接続

## 20. 完了判定

```text
Sprint 12 Task 1では、review_result_template.md を起点に Human PM が確定版 review_result を作成し、次Cline指示文へ接続する運用手順を整理した。
これにより、次Taskで next_cline_prompt.md の仕様設計へ進む前提が整った。
```
