# Review Result Schema Implementation Review

## 1. この文書の目的

* Sprint 11 Task 9で実装した `review_result.schema.json` をレビューする。
* 次の converter / CLI 組み込みへ進む前に、schema実装が安定しているか確認する。
* 今回は大きな機能追加ではなく、実装レビューと軽微補正である。

## 2. レビュー対象

以下をレビュー対象とした。

```text
schemas/governance/review_result.schema.json
schemas/governance/README.md
tests/test_governance_schemas.py
runs/external_executor/RUN-S11-T1-TASK11-CLI-REHEARSAL/review/review_result.json
```

`runs/` 配下の手動サンプルは参照のみとし、今回のTaskでは変更しない。

## 3. Task 9で追加された内容

* `review_result.schema.json` を追加。
* `schemas/governance/README.md` にschema説明を追加。
* `tests/test_governance_schemas.py` にreview_result schema検証を追加。
* 手動サンプルがschemaに通ることを確認。
* `decision = ok` かつ `approval_status = not_requested` が有効であることを確認。
* 余計な top-level property と `raw_prompt` が拒否されることを確認。

## 4. schema実装レビュー結果

| 観点 | 判定 | コメント |
| --- | --- | --- |
| schema存在 | OK | `review_result.schema.json` が存在する |
| JSON構文 | OK | `json.tool` で確認可能 |
| top-level制約 | OK | `additionalProperties: false` |
| required | OK | Task 8設計に沿う |
| nested object | OK | 主要objectが制約されている |
| enum | OK | `decision` / `next_action` / QA / Policy / Approval を定義 |
| nullable | OK | Phase 2初期に必要なnull許可を維持 |
| approval分離 | OK | `ok` と `approved` を同一視しない |
| secret対策 | OK | raw prompt専用フィールドなし |
| テスト | OK | schema関連・全体pytestが通過 |

## 5. top-level制約の確認

`review_result.schema.json` では top-level に対して以下を確認した。

* `type: object`
* `additionalProperties: false`
* required項目が定義されている
* `review_id`
* `run_id`
* `decision`
* `next_action`
* `qa_review`
* `policy_review`
* `approval_review`
* `audit_review`
* `diff_review`
* `input_quality_review`
* `human_notes`
* `next_prompt_inputs`

加えて、実装上は `reviewed_at`、`reviewed_by`、`decision_reason`、`next_task_candidate` も required に含まれており、Task 8 / Task 9 の設計意図と矛盾しない。

## 6. nested object制約の確認

以下のobjectについて、個別に `type: object` と required 項目が定義され、原則として `additionalProperties: false` が適用されていることを確認した。

* `qa_review`
* `policy_review`
* `approval_review`
* `audit_review`
* `diff_review`
* `input_quality_review`
* `next_prompt_inputs`

このため、review結果の主要構造に不要なフィールドが混入しにくい状態が保たれている。

## 7. enum / nullable制約の確認

enum確認:

* `decision`: `ok` / `needs_fix` / `stop`
* `next_action`: `proceed_to_next_task` / `create_patch_task` / `stop_and_investigate`
* `qa_review.status`: `passed` / `failed` / `not_run` / `unknown`
* `policy_review.decision`: `pass` / `warn` / `fail` / `unknown`
* `approval_review.approval_status`: `not_requested` / `approved` / `denied` / `unknown`

nullable確認:

* `reviewed_at`
* `reviewed_by`
* `next_task_candidate`

これにより、Phase 2初期で人間レビューの記録粒度が一定でない場合でも、暫定的に `null` を許容しつつ構造は固定できる。

## 8. approval.jsonとの責務分離確認

以下の観点で `approval.json` との責務分離が保たれていることを確認した。

* `review_result.decision = ok` は正式承認ではない。
* `approval_review.approval_status = not_requested` でも `decision = ok` が許容される。
* `approval_review.is_formal_approval` が必須。
* `approval_status = approved` への自動変更はしない。
* schemaだけでは全ビジネスルールを表現しない。
* 後続のconverter/CLI実装でもこの分離を維持する必要がある。

これは「レビュー上 proceed 可能であること」と「正式な approval 記録」が別責務であるという Task 8 の方針と整合する。

## 9. secret / raw promptを含めない設計確認

以下の観点で、secret / raw prompt を直接格納しない設計が維持されていることを確認した。

* raw prompt専用フィールドはない。
* raw response専用フィールドはない。
* secret/token専用フィールドはない。
* `input_quality_review.raw_prompt_saved` が required boolean。
* `input_quality_review.secret_or_token_found` が required boolean。
* schemaだけではsecret検出はできない。
* 実検出はPhase 2以降の補強対象。

この設計は「危険情報を保存するための専用格納先を作らず、レビュー結果として検出有無だけを持つ」という最小方針に沿っている。

## 10. テスト確認

以下を確認した。

* schema関連テストが通過。
* 全体pytestが通過。
* 手動サンプルがschemaに通る。
* `decision = ok` かつ `approval_status = not_requested` が有効。
* 余計な top-level property が拒否される。
* `raw_prompt` top-level property が拒否される。

実行結果:

* `python -m pytest tests/test_governance_schemas.py -q` → `55 passed, 6 skipped`
* `python -m pytest -q` → `182 passed, 6 skipped`

## 11. 軽微補正内容

今回のTaskで行った軽微補正は以下のとおり。

* `README.md` の governance docs 一覧にレビュー文書への1行を追記。
* `schemas/governance/review_result.schema.json` の末尾改行を追加。
* `schemas/governance/README.md` の表記は維持。
* `tests/test_governance_schemas.py` の意味的変更は行っていない。
* 意味的なschema変更は行っていない。

## 12. 残課題

* converterはまだ `review_result` を生成しない。
* CLIはまだ `review_result` を生成しない。
* `review_result.md` のschema対象化はしない。
* cross-field validationはまだ最小。
* secret scanの実検出はまだない。
* review_resultから次Cline指示文を自動生成する機能はまだない。

## 13. 次Taskへの接続

次Task候補:

```text
Sprint 11 Task 11: review_result converter出力追加計画
```

目的:

* converterで `review_result.json` / `review_result.md` を生成するか、どの段階で生成するかを設計する。
* 既存8出力に対して、review_resultを9番目/10番目の出力にするか検討する。
* 人間PMレビュー後に生成する成果物なので、converter生成対象にする場合の責務を整理する。
* 自動生成と人間レビューの境界を明確にする。

## 14. 完了判定

Sprint 11 Task 10では、review_result.schema.json の実装内容をレビューし、Task 8の設計、Task 7の手動サンプル、既存schema方針と整合していることを確認した。
これにより、次Taskで converter / CLI への review_result 組み込み計画を検討する前提が整った。
