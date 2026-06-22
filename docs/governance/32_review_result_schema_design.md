# Review Result Schema Design

## 1. この文書の目的

- Sprint 11 Task 7で追加した `review_result.json` 手動サンプルをもとに schema 設計を行う。
- 今回は schema 実装ではなく設計である。
- 次Taskで `schemas/governance/review_result.schema.json` を作る前提を整える。

## 2. schema設計の対象

対象ファイルは以下である。

```text
runs/external_executor/RUN-S11-T1-TASK11-CLI-REHEARSAL/review/review_result.json
```

設計対象は `review_result.json` であり、`review_result.md` は人間向けサマリなので JSON schema 対象外である。

## 3. review_result schemaの基本方針

- 機械可読である。
- 既存Governance出力と `run_id` で紐づく。
- 人間PMレビュー結果を記録する。
- `ok / needs_fix / stop` を表現できる。
- QA / Policy / Approval / Audit / Diff / 入力品質を分けて記録する。
- 次Cline指示文作成に使える。
- Human Approvalそのものではない。
- `approval_status = approved` を自動付与しない。
- secret / token / raw prompt を含めない。

## 4. top-level項目一覧

| 項目 | 型 | 必須 | 説明 |
| --- | --- | --- | --- |
| `review_id` | string | required | review_resultの識別子 |
| `run_id` | string | required | 対象runの識別子 |
| `reviewed_at` | string or null | required | レビュー日時。Phase 1ではnull可 |
| `reviewed_by` | string or null | required | レビュー者。Phase 1ではnull可 |
| `decision` | string | required | `ok` / `needs_fix` / `stop` |
| `decision_reason` | string | required | 判定理由 |
| `next_action` | string | required | 次アクション |
| `next_task_candidate` | string or null | required | 次Task候補 |
| `qa_review` | object | required | QAレビュー |
| `policy_review` | object | required | Policyレビュー |
| `approval_review` | object | required | Approvalレビュー |
| `audit_review` | object | required | Auditレビュー |
| `diff_review` | object | required | Diffレビュー |
| `input_quality_review` | object | required | 入力品質レビュー |
| `human_notes` | array of string | required | 人間PM向け補足 |
| `next_prompt_inputs` | object | required | 次Cline指示文への入力 |

## 5. 必須項目と任意項目

- Phase 2初期では top-level 項目は原則すべて required とする。
- `reviewed_at` / `reviewed_by` は required だが値は `null` を許可する。
- `next_task_candidate` も required だが `null` を許可する。
- nested object の主要項目も required とする。
- 未使用でも空配列 `[]` で表現する。
- 項目欠落より、明示的な空値の方が監査しやすい。

## 6. enum項目の定義

### `decision`

| 値 | 意味 |
| --- | --- |
| `ok` | 次へ進めてよい |
| `needs_fix` | 限定的な補正が必要 |
| `stop` | 安全上または品質上の停止条件あり |

### `next_action`

| 値 | 意味 |
| --- | --- |
| `proceed_to_next_task` | 次Taskへ進む |
| `create_patch_task` | Patch Taskを作る |
| `stop_and_investigate` | 停止して原因調査する |

### `qa_review.status`

| 値 | 意味 |
| --- | --- |
| `passed` | QA通過 |
| `failed` | QA失敗 |
| `not_run` | テスト未実行 |
| `unknown` | 判定不能 |

### `policy_review.decision`

| 値 | 意味 |
| --- | --- |
| `pass` | Policy通過 |
| `warn` | warningあり |
| `fail` | Policy失敗 |
| `unknown` | 判定不能 |

### `approval_review.approval_status`

| 値 | 意味 |
| --- | --- |
| `not_requested` | 承認未要求 |
| `approved` | 承認済み |
| `denied` | 却下 |
| `unknown` | 不明 |

## 7. nullable項目の扱い

nullableを許可する項目:

- `reviewed_at`
- `reviewed_by`
- `next_task_candidate`

理由:

- Phase 1 / Phase 2初期では、個人名やレビュー日時の運用がまだ固定されていないため。
- ただし、キー自体は存在させる。
- 将来、承認ワークフローができたら必須値化を検討する。

## 8. qa_reviewの制約

| 項目 | 型 | 必須 | 制約 |
| --- | --- | --- | --- |
| `status` | string | required | `passed` / `failed` / `not_run` / `unknown` |
| `summary` | string or null | required | 例: `178 passed` |
| `blocking` | boolean | required | QAがブロッカーか |
| `notes` | array of string | required | 補足 |

方針:

- `status = passed` の場合でも正式承認ではない。
- `failed` が含まれる場合は原則 `blocking = true`。
- テスト未実行なら `status = not_run`。

## 9. policy_reviewの制約

| 項目 | 型 | 必須 | 制約 |
| --- | --- | --- | --- |
| `decision` | string | required | `pass` / `warn` / `fail` / `unknown` |
| `warnings` | array | required | warning一覧 |
| `failures` | array | required | failure一覧 |
| `blocking` | boolean | required | Policyがブロッカーか |
| `notes` | array of string | required | 補足 |

方針:

- `decision = pass` は Human Approval ではない。
- `failures` がある場合は原則 `blocking = true`。
- `warnings` がある場合は `needs_fix` または注意付きOKの判断材料になる。

補足として、Phase 2初期の schema 実装では `warnings` / `failures` はまず `array of string` に固定する案が安全である。

## 10. approval_reviewの制約

| 項目 | 型 | 必須 | 制約 |
| --- | --- | --- | --- |
| `approval_status` | string | required | `not_requested` / `approved` / `denied` / `unknown` |
| `is_formal_approval` | boolean | required | 正式承認か |
| `blocking` | boolean | required | 承認状態がブロッカーか |
| `notes` | array of string | required | 補足 |

方針:

- `review_result.decision = ok` でも `is_formal_approval = false` が通常。
- `approval_status = not_requested` はPhase 1では停止条件ではない。
- `approval_status = approved` を使う場合は、将来の明示承認ワークフローが必要。
- `approval_status = denied` は原則 `blocking = true`。

## 11. audit_reviewの制約

| 項目 | 型 | 必須 | 制約 |
| --- | --- | --- | --- |
| `events_present` | boolean | required | audit_eventがあるか |
| `required_events_present` | boolean | required | 必須イベントがあるか |
| `blocking` | boolean | required | Audit不足がブロッカーか |
| `notes` | array of string | required | 補足 |

方針:

- `policy_evaluated`
- `approval_recorded`
- generated_files 8件
- run_id整合性

これらが確認観点になる。

## 12. diff_reviewの制約

| 項目 | 型 | 必須 | 制約 |
| --- | --- | --- | --- |
| `within_scope` | boolean | required | Task範囲内か |
| `forbidden_files_changed` | boolean | required | 禁止ファイル変更の有無 |
| `encoding_issue_found` | boolean | required | 文字化けの有無 |
| `blocking` | boolean | required | Diff上のブロッカーか |
| `notes` | array of string | required | 補足 |

方針:

- `forbidden_files_changed = true` は要修正または停止。
- README/docs本文の文字化けは要修正または停止。
- diff内一部文字化けはnotesへ記録し、影響度で判断する。

## 13. input_quality_reviewの制約

| 項目 | 型 | 必須 | 制約 |
| --- | --- | --- | --- |
| `raw_prompt_saved` | boolean | required | raw prompt保存有無 |
| `secret_or_token_found` | boolean | required | secret/token有無 |
| `encoding_issue_found` | boolean | required | 文字化け有無 |
| `blocking` | boolean | required | 入力品質上のブロッカーか |
| `notes` | array of string | required | 補足 |

方針:

- `raw_prompt_saved = true` は原則停止。
- `secret_or_token_found = true` は停止。
- `.env` 内容が含まれる場合も停止。
- 文字化けは影響範囲で要修正または停止。

## 14. human_notesの制約

- array of string
- required
- 空配列可
- secret / token / raw prompt を書かない
- 判断理由や補足のみを書く
- 長すぎる全文ログを入れない

## 15. next_prompt_inputsの制約

| 項目 | 型 | 必須 | 制約 |
| --- | --- | --- | --- |
| `previous_task_result` | string | required | `ok` / `needs_fix` / `stop` |
| `constraints_to_carry_forward` | array of string | required | 次指示に引き継ぐ制約 |
| `allowed_files` | array of string | required | 変更許可ファイル |
| `forbidden_files` | array of string | required | 変更禁止ファイル |
| `required_checks` | array of string | required | 確認コマンド |

方針:

- 次Cline指示文の材料にする。
- 完全自動生成はまだしない。
- allowed / forbidden files は曖昧にしない。
- required_checks は人間が実行・確認できる表現にする。

補足として、`previous_task_result` は top-level の `decision` と同じ enum を採用することで、次Taskへ安全に引き継ぎやすくする。

## 16. additionalProperties方針

Phase 2初期の推奨:

- top-level は `additionalProperties: false`
- nested object も原則 `additionalProperties: false`
- ただし将来拡張が見込まれる場合は `metadata` のような拡張枠を別途設ける
- 現時点の `review_result` には安易な `metadata` を入れず、まずは固定項目で運用する
- schema実装時は既存 `schemas/governance/*.schema.json` の方針と揃える

## 17. approval.jsonとの責務分離を守るschema観点

- `approval_review.is_formal_approval` を必須にする。
- `review_result.decision = ok` と `approval_review.approval_status = approved` を同一視しない。
- `approval_status = not_requested` でも `decision = ok` は許容する。
- `approval_status = denied` の場合は `decision = stop` を推奨する。
- schemaだけで全ビジネスルールは表現しきれないため、後続テストで補完する。

## 18. secret / raw promptを含めないためのschema観点

- schemaだけではsecret検出はできない。
- ただし、raw promptやraw responseを格納する専用フィールドを設けない。
- notes / human_notes に危険情報を書かない運用を明記する。
- `input_quality_review.raw_prompt_saved`
- `input_quality_review.secret_or_token_found`
- これらを必須booleanにすることで確認結果を明示する。
- 実際の検出強化はPhase 2以降。

## 19. 次Taskで実装するschema案

次Task候補:

```text
Sprint 11 Task 9: review_result schema実装
```

必要に応じて、先に以下を挟んでもよい。

```text
Sprint 11 Task 8.1: review_result schema設計レビュー
```

実装時の方針:

- `schemas/governance/review_result.schema.json` を追加
- `schemas/governance/README.md` を最小更新
- `tests/test_governance_schemas.py` または新規テストで構文・サンプル整合性を確認
- 手動サンプル `review_result.json` がschemaに通ることを確認
- 既存テストを壊さない
- まだconverterには組み込まない

## 20. 完了判定

Sprint 11 Task 8では、review_result.json の schema実装に向けて、top-level項目、必須項目、enum、nullable、nested object、additionalProperties、approval.jsonとの責務分離、secret / raw promptを含めないための観点を設計した。
これにより、次Taskで review_result.schema.json を安全に実装する前提が整った。
