# Review Result Template Specification

## 1. この文書の目的

* converter / CLI が将来optional生成する `review_result_template` の仕様を固定する。
* 今回は実装ではなく仕様固定である。
* 次Taskで converter optional出力を安全に実装する前提を作る。

## 2. template仕様を固定する理由

* `review_result` は人間PMレビュー後に意味を持つ成果物である。
* converterが確定版 `review_result` を自動生成すると責務境界が曖昧になる。
* ただし、レビュー材料を自動で揃えることは有用である。
* そのため、converterは確定版ではなくtemplateを生成する。
* 実装前に、templateの範囲を固定する必要がある。

## 3. 結論

```text
Phase 2初期では、converter / CLI が optional 生成する対象は review_result_template.md のみにする。
review_result_template.json は生成しない。
template専用schemaは作らない。
確定版 review_result.json / review_result.md は Human PMレビュー後に作成する。
```

理由:

* 確定版 `review_result.schema.json` を崩さない。
* JSON templateのために `decision = null` や `needs_review` を追加しない。
* 初期実装を小さくできる。
* Human PMレビュー境界を守れる。
* Markdown templateなら人間PMが読みやすく、編集しやすい。

## 4. templateと確定版review_resultの責務分離

| 成果物                         | 作成者             | 目的                   | 判定を含むか | schema対象 |
| --------------------------- | --------------- | -------------------- | ------ | -------- |
| `review_result_template.md` | converter / CLI | レビュー材料を提示           | 未確定    | 対象外      |
| `review_result.json`        | Human PMレビュー後   | レビュー結果を構造化          | 確定     | 対象       |
| `review_result.md`          | Human PMレビュー後   | 人間向けレビュー結果          | 確定     | 対象外      |

以下を責務分離の前提とする。

* templateは正式承認ではない。
* templateは `decision = ok` を確定しない。
* 確定版 `review_result.json` のみ `review_result.schema.json` 対象とする。
* `review_result.md` は人間向けなのでschema対象外である。

## 5. 初期実装で生成するファイル

初期実装でconverter / CLIがoptional生成するファイルは以下のみとする。

```text
review/review_result_template.md
```

生成条件:

* defaultでは生成しない。
* 将来CLI option指定時のみ生成する。
* 想定option名は `--include-review-template` とする。
* 既存8出力は維持する。

## 6. 初期実装で生成しないファイル

初期実装で生成しないものは以下である。

```text
review/review_result_template.json
review/review_result.json
review/review_result.md
schemas/governance/review_result_template.schema.json
```

理由:

* JSON templateは確定版schemaと衝突しやすい。
* 確定版 `review_result.json` はHuman PMレビュー後の成果物である。
* template専用schemaは後続Taskで必要性を見て判断する。
* 初期実装を小さく安全にする。

## 7. review_result_template.mdの出力場所

converter出力ディレクトリの場合:

```text
<output_dir>/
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

run配下の場合:

```text
runs/external_executor/<run_id>/
  input/
  governance/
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
    review_result.json
    review_result.md
```

以下を明記する。

* `governance/` はconverter生成領域である。
* `review/` は人間PMレビュー領域である。
* converterが作るtemplateも `review/` に置くが、未確定成果物であることを明記する。

## 8. review_result_template.mdの構成

以下の構成を初期仕様として固定する。

```markdown
# Review Result Template: <run_id>

## 1. このtemplateの位置づけ

## 2. 自動抽出された実行情報

## 3. QAレビュー材料

## 4. Policyレビュー材料

## 5. Approvalレビュー材料

## 6. Auditレビュー材料

## 7. Diff / Evidence確認欄

## 8. 文字化け・入力品質確認欄

## 9. Human PM判定欄

## 10. 次アクション欄

## 11. 次Cline指示文へ渡す情報

## 12. 注意事項
```

この構成により、converterはレビュー材料を先に揃え、人間PMは後半の判定欄と次アクション欄で確定判断を追記しやすくなる。

## 9. converterが自動記載してよい内容

converterが自動記載してよい内容は以下とする。

* run_id
* executor_name
* execution status
* 生成済みGovernance出力8ファイル一覧
* QA結果
* Policy結果
* approval_status
* audit event概要
* generated files概要
* test summary
* known warnings
* required checks候補
* allowed / forbidden files候補。ただし確定ではない
* Human PM確認チェックリスト

ここでの自動記載は、既存Governance出力や入力メタデータから安全に抽出できるレビュー材料に限定する。

## 10. converterが自動記載してはいけない内容

converterは以下を自動記載・自動確定しない。

* `decision = ok`
* `decision = needs_fix`
* `decision = stop`
* `approval_status = approved`
* `is_formal_approval = true`
* reviewed_by
* reviewed_at
* Human PMの最終判断
* 次Taskへ進む正式判断
* secret / raw promptの安全性の最終保証
* raw prompt本文
* raw response本文
* system prompt
* secret / token / password / `.env` 内容

これらはHuman PMが最終確認した後にのみ扱うべき内容であり、converterの自動生成範囲に含めない。

## 11. Human PMが記載・確定する内容

Human PMが記載・確定する内容は以下である。

* `ok` / `needs_fix` / `stop` の判断
* 判断理由
* DiffがTask範囲内か
* 禁止ファイル変更がないか
* 文字化けがあるか
* secret / token / raw prompt がないか
* 次Taskへ進むか
* Patch Taskを作るか
* 停止するか
* 確定版 `review_result.json`
* 確定版 `review_result.md`

つまり、templateは材料まで、最終判断と確定成果物はHuman PMが担う。

## 12. review_result.schema.jsonとの関係

* `review_result.schema.json` は確定版 `review_result.json` のためのschemaである。
* `review_result_template.md` はschema対象外である。
* 初期実装では `review_result_template.json` を作らないため、template専用schemaは不要である。
* 将来JSON templateが必要になった場合は、別Taskで `review_result_template.schema.json` を検討する。
* 確定版schemaに `needs_review` や `draft` を安易に追加しない。

この方針により、既存の `review_result.schema.json` が表す「Human PMレビュー後の確定結果」という意味を維持する。

## 13. CLI optionとの関係

想定option:

```text
--include-review-template
```

方針:

* defaultでは既存8出力のみ。
* option指定時のみ `review/review_result_template.md` を生成する。
* CLI成功メッセージにtemplate生成有無を表示する。
* 既存CLI互換性を壊さない。
* 既存テストを壊さない。

## 14. Human PMレビュー運用

運用流れ:

```text
converter実行
  ↓
既存8出力生成
  ↓
optionalでreview_result_template.md生成
  ↓
Human PMがtemplateを確認
  ↓
Human PMがok / needs_fix / stopを判断
  ↓
Human PMが確定版review_result.json / review_result.mdを作成
  ↓
次Cline指示文へ接続
```

この運用では、converterは前段の材料整備、Human PMは後段のレビュー確定を担当する。

## 15. 次Cline指示文支援への接続

* templateは次Cline指示文の直接入力ではなく、Human PMレビューを促す材料である。
* 確定版 `review_result.json` が次Cline指示文支援の主入力になる。
* `next_prompt_inputs` は確定版 `review_result.json` に含める。
* 将来、`review_result.json` から `next_cline_prompt.md` を生成する候補がある。

## 16. テスト方針

Task 13以降のテスト候補:

* default converter出力が既存8出力のまま変わらないこと
* option指定時のみ `review/review_result_template.md` が生成されること
* template生成時も既存8出力が壊れないこと
* templateに `decision = ok` が書かれないこと
* templateに `approval_status = approved` が書かれないこと
* templateに `is_formal_approval = true` が書かれないこと
* templateに raw prompt / raw response / system prompt / secret / token / `.env` が含まれないこと
* CLI成功メッセージにtemplate生成有無が表示されること

## 17. 安全境界

* converterはHuman PMの代わりに判断しない。
* converterは正式承認しない。
* converterは `decision = ok` を自動確定しない。
* converterは `approval_status = approved` を自動付与しない。
* templateはレビュー材料であり、承認記録ではない。
* secret / raw prompt / raw response / system prompt を保存しない。
* stop / needs_fix / ok はHuman PMが確定する。

## 18. 実装ステップ案

#### Step 1: template仕様固定

今回Task 12。

#### Step 2: converter optional template出力実装

```text
Sprint 11 Task 13: converter optional review_result_template.md出力実装
```

#### Step 3: CLI option追加

```text
Sprint 11 Task 14: CLI --include-review-template 追加
```

#### Step 4: 確定版review_result作成支援

```text
Sprint 12 Task 1: review_result確定支援 / next prompt接続
```

## 19. 残課題

* `review_result_template.json` が必要か
* template専用schemaが必要か
* Human PMが確定版review_resultを作る手順の支援
* 確定版review_resultから次Cline指示文を生成する支援
* 複数Executor時のreview_result統合
* approval workflowとの接続

## 20. 完了判定

```text
Sprint 11 Task 12では、converter / CLI が optional 生成する review_result template の初期仕様を review_result_template.md に限定して固定した。
これにより、確定版 review_result.json / review_result.md と template の責務分離を保ったまま、次Taskで converter optional template出力実装へ進む前提が整った。
```
