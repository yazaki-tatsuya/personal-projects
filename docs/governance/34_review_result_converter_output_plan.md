# Review Result Converter Output Plan

## 1. この文書の目的

* `review_result` を converter / CLI 出力フローへどう組み込むかを設計する。
* 今回は実装ではなく計画である。
* 人間PMレビューと converter 自動生成の責務境界を明確にする。
* 次Taskで最小実装へ進める前提を作る。

## 2. 現在のconverter出力

現在の converter は、外部Executor入力6ファイルから Governance出力8ファイルを生成する前提で整理されている。

入力6ファイル:

```text
executor_metadata.json
executor_run.md
git_diff.patch
test_result.txt
human_approval_note.md
policy_check_note.md
```

既存8出力:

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

整理事項:

* これらは converter によって生成される。
* `approval.json` は原則 `approval_status = not_requested` で生成される。
* converter は正式承認を付与しない。
* converter は人間PMレビュー結果を確定しない。
* 現行実装では `GENERATED_OUTPUT_FILES` と converter / CLI テストが既存8出力を前提としているため、いきなり default 出力数を増やすと影響が大きい。

## 3. review_resultの特殊性

`review_result` は既存8出力と異なり、人間PMレビュー後に意味を持つ成果物である。

特殊性:

* Governance出力8ファイルを読んだ後に作成される。
* OK / 要修正 / 停止の判断を含む。
* 次Cline指示文作成の入力になる。
* Human Approvalそのものではない。
* `decision = ok` は正式承認ではない。
* converter が勝手に `ok` を確定すると責務が曖昧になる。

つまり、`review_result` は「converter が作る通常出力」ではなく、「Governance出力を読んだ人間PMのレビュー結果」という二段階目の成果物である。

## 4. converterが自動生成してよいもの

converter が自動生成してよい候補:

* `review_result_draft.json`
* `review_result_draft.md`
* または `review_result_template.json`
* または `review_result_template.md`

自動生成してよい内容:

* `run_id`
* 既存8出力から読み取れるQA結果
* 既存8出力から読み取れるPolicy結果
* `approval_status`
* audit event の存在
* generated files数
* `next_prompt_inputs` の初期候補
* allowed / forbidden files の初期候補
* required checks の初期候補
* `decision = needs_human_review` 相当の未確定状態

ただし、現行schemaの `decision` enum には `needs_human_review` がないため、最小実装では以下のどちらかを選ぶ必要がある。

1. converterでは `review_result` を確定生成せず、template生成に留める。
2. schemaに `draft` / `needs_review` を追加する別Taskを立てる。

現時点では 1 を優先するのが安全である。

## 5. converterが自動確定してはいけないもの

converter は以下を自動確定しない。

* `decision = ok`
* `decision = needs_fix`
* `decision = stop`
* `approval_status = approved`
* `is_formal_approval = true`
* `reviewed_by`
* `reviewed_at`
* Human PMの最終判断
* 次Taskへ進む正式判断
* secret や raw prompt の安全性の最終保証

これらはすべて Human PM が Governance出力と差分・安全性を確認した後にのみ確定すべき項目である。

## 6. 出力方式の候補

### 案A: converterが `review_result.json` / `review_result.md` を直接生成

メリット:

* 出力が1回で揃う。
* CLI利用者に分かりやすい。

デメリット:

* 人間PMレビュー前に `review_result` が確定したように見える。
* `decision` をどう扱うか難しい。
* 承認境界が曖昧になる。

### 案B: converterが `review_result_template.json` / `review_result_template.md` を生成

メリット:

* 人間PMレビュー前の未確定状態を明確にできる。
* template を人間PMが編集・確定できる。
* 承認境界を守りやすい。

デメリット:

* schema や命名が追加で必要。
* 既存 `review_result.schema.json` とは別管理になる可能性がある。

### 案C: converterは生成せず、別CLI / 別手順でreview_resultを作る

メリット:

* 人間PMレビュー後成果物としての意味を守りやすい。
* converter責務が増えすぎない。

デメリット:

* 手作業が残る。
* 実用化のスピードが落ちる。
* 次Cline指示文支援への接続が遅くなる。

## 7. 推奨方式

推奨は **案B: template生成方式** である。

理由:

* Human PMレビュー前に `decision = ok` を自動確定しないで済む。
* `approval.json` との責務分離を守りやすい。
* converter は「材料を揃える」役割に留まれる。
* 人間PMが template を確認・編集して `review_result` として確定できる。
* 将来の次Cline指示文支援に接続しやすい。

ただし、Task 12の最小実装では、以下のどちらにするかを次Taskで判断する。

* `review_result_template.*` として生成する。
* 既存schemaに `decision = needs_review` を追加して `review_result_draft.*` として生成する。

このTask 11での結論は、**いきなり確定版 `review_result.json` をconverterが自動生成するのは避ける**、である。

## 8. 推奨ディレクトリ構成

出力先が単独 directory の場合の候補:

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
    review_result_template.json
    review_result_template.md
```

run 配下で管理する場合の候補:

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
    review_result_template.json
    review_result_template.md
    review_result.json
    review_result.md
```

整理事項:

* `governance/` はconverter生成物。
* `review/` は人間PMレビュー領域。
* template は converter が作成可能。
* 確定版 `review_result.*` は人間PMレビュー後に作成する。

## 9. review_result.json draft案

converter が template / draft として生成する場合の初期値案は以下である。

```json
{
  "review_id": null,
  "run_id": "RUN-...",
  "reviewed_at": null,
  "reviewed_by": null,
  "decision": null,
  "decision_reason": "Pending Human PM review.",
  "next_action": null,
  "next_task_candidate": null,
  "qa_review": {
    "status": "passed",
    "summary": "182 passed, 6 skipped",
    "blocking": false,
    "notes": []
  },
  "policy_review": {
    "decision": "pass",
    "warnings": [],
    "failures": [],
    "blocking": false,
    "notes": []
  },
  "approval_review": {
    "approval_status": "not_requested",
    "is_formal_approval": false,
    "blocking": false,
    "notes": [
      "This template is not a formal approval record."
    ]
  },
  "audit_review": {
    "events_present": true,
    "required_events_present": true,
    "blocking": false,
    "notes": []
  },
  "diff_review": {
    "within_scope": null,
    "forbidden_files_changed": null,
    "encoding_issue_found": null,
    "blocking": null,
    "notes": []
  },
  "input_quality_review": {
    "raw_prompt_saved": false,
    "secret_or_token_found": false,
    "encoding_issue_found": null,
    "blocking": null,
    "notes": []
  },
  "human_notes": [],
  "next_prompt_inputs": {
    "previous_task_result": null,
    "constraints_to_carry_forward": [],
    "allowed_files": [],
    "forbidden_files": [],
    "required_checks": []
  }
}
```

ただし、現行 `review_result.schema.json` は `decision` / `next_action` 等に `null` を許可していないため、このままではschemaに通らないことを明記する。

そのため、次Taskでは以下の検討が必要である。

* template専用schemaを作る。
* review_result schemaにdraft状態を追加する。
* まずは `review_result_template.md` だけ生成する。
* あるいはconverter実装前にschema拡張Taskを挟む。

## 10. review_result.md draft案

以下のようなtemplate構成を提案する。

```markdown
# Review Result Template: <run_id>

## 1. 判定

未判定。Human PMレビュー後に `ok` / `needs_fix` / `stop` を記載する。

## 2. 自動抽出された材料

- QA:
- Policy:
- Approval:
- Audit:
- Generated files:

## 3. 人間PMが確認すること

- DiffがTask範囲内か
- 禁止ファイル変更がないか
- 文字化けがないか
- secret / token / raw prompt がないか
- 次Taskへ進めるか

## 4. 次アクション

Human PMレビュー後に記載する。

## 5. 注意事項

このtemplateは正式承認ではない。
```

## 11. 既存8出力への影響

* 既存8出力は維持する。
* 既存テストを壊さない。
* いきなり既存8出力を10出力必須にしない。
* `review/` 配下のtemplateは optional 追加から始めるのが安全。
* converter出力テストでは、最初は optional または別テストにする。
* semantic consistency test を更新する場合は段階的に行う。

特に現行の converter / CLI テストは generated file set を固定比較しているため、default 挙動を変えないことが重要である。

## 12. schema validationへの接続

現行schema:

```text
schemas/governance/review_result.schema.json
```

これは確定版 `review_result.json` 用である。

template / draft に対応するには候補がある。

* `review_result_template.schema.json` を別に作る。
* `review_result.schema.json` に `draft` / `needs_review` を追加する。
* `review_result.json` は確定版のみ、templateはschema対象外にする。

推奨は、まず **確定版schemaは維持し、templateは別扱い** とすることである。
理由は、確定版 `review_result` の意味を崩さないためである。

## 13. CLIへの接続方針

候補:

* defaultでは既存8出力のみ。
* `--include-review-template` を指定した場合のみtemplateを生成。
* または将来 `--review-template` オプションを追加。
* CLI成功メッセージにはtemplate生成有無を明記する。

推奨:

* 初期実装では既存挙動を壊さない。
* optional flagで `review_result_template.*` を生成する。
* default出力数をいきなり変えない。

## 14. Human PMレビュー運用との接続

* Human PMはtemplateを確認し、必要に応じて編集する。
* Human PMが `decision` を確定する。
* Human PMが `review_result.json` / `review_result.md` を確定版として保存する。
* converterは材料を揃えるだけである。
* `approval_status = approved` にはしない。
* formal approval workflowは別途設計する。

## 15. 次Cline指示文支援への接続

* 確定版 `review_result` は次Cline指示文ドラフトの入力になる。
* template段階では次指示文を自動生成しない。
* `next_prompt_inputs` を使って制約を引き継ぐ。
* 将来、`review_result` から `next_cline_prompt.md` を生成する候補がある。

## 16. テスト方針

最小実装時のテスト候補:

* default converter出力が既存8出力のまま変わらないこと。
* optional flag指定時のみ `review/` 配下にtemplateが生成されること。
* template生成時も既存8出力が壊れないこと。
* templateに `approval_status = approved` が入らないこと。
* templateに `is_formal_approval = true` が入らないこと。
* templateに raw prompt / raw response / secret / token専用フィールドがないこと。
* CLI成功メッセージにtemplate生成有無が出ること。

## 17. 安全境界

* converterはHuman PMの代わりに判断しない。
* converterは正式承認しない。
* converterは `decision = ok` を自動確定しない。
* converterは `approval_status = approved` を自動付与しない。
* raw prompt / raw response / secret / token / `.env` を保存しない。
* templateはレビュー材料であり、承認記録ではない。
* stop / needs_fix / ok はHuman PMが確定する。

## 18. 実装ステップ案

### Step 1: 計画

今回Task 11。

### Step 2: template仕様固定

次Task候補。

```text
Sprint 11 Task 12: review_result template仕様固定
```

### Step 3: converter最小実装

```text
Sprint 11 Task 13: converter optional review_template出力実装
```

### Step 4: CLI option追加

```text
Sprint 11 Task 14: CLI --include-review-template 追加
```

### Step 5: review_result確定支援

```text
Sprint 12 Task 1: review_result確定支援 / next prompt接続
```

## 19. 残課題

* template用schemaを作るかどうか。
* `decision = needs_review` を追加するかどうか。
* `review_result_template.json` をJSONで持つかMarkdownだけにするか。
* Human PMが確定版に変換する手順。
* next prompt生成との接続。
* approval workflowとの接続。
* 複数Executor時のreview_result統合。

## 20. 完了判定

Sprint 11 Task 11では、review_resultをconverter / CLIに組み込む際の責務境界と出力方式を整理した。
結論として、converterが確定版review_resultを自動生成するのではなく、Human PMレビュー前のtemplateをoptionalに生成する方式が安全であると整理した。
これにより、次Taskでtemplate仕様固定またはconverter optional出力実装へ進む前提が整った。
