# Review Result Output Design

## 1. この文書の目的

- 人間PMがGovernance出力8ファイルをレビューした結果を記録するための `review_result` を設計する。
- Phase 1 MVPではレビュー手順はできたが、レビュー結果そのものはまだ構造化されていない。
- Phase 2入口として、まずは出力形式を設計する。
- 今回は実装ではなく設計である。

## 2. review_resultが必要な理由

- `human_summary.md` はconverterが生成する要約であり、人間PMの最終判断ではない。
- `qa_result.json` はQA結果であり、人間PMレビュー結果ではない。
- `policy_decision.json` はPolicy判定であり、人間PMレビュー結果ではない。
- `approval.json` は承認状態であり、レビュー判断の詳細記録ではない。
- OK / 要修正 / 停止を、次Taskへ引き継げる形で残す必要がある。
- 次Cline指示文を作るために、レビュー結果を構造化したい。

## 3. review_resultの位置づけ

`review_result` は以下の位置づけである。

- 人間PMのレビュー結果を記録する成果物。
- Governance出力8ファイルを読んだ後に作成される。
- OK / 要修正 / 停止の判断を記録する。
- 次Cline指示文作成の入力になる。
- Human Approvalそのものではない。
- `approval_status = approved` を自動付与するものではない。
- Phase 2でconverterやCLIに組み込む候補である。

## 4. 既存8出力との関係

| 既存出力 | 役割 | review_resultで参照する観点 |
| --- | --- | --- |
| `runtime.json` | 実行文脈 | run_id / executor / status |
| `evidence.json` | 入力根拠 | 入力ファイルの妥当性 |
| `audit_event.jsonl` | 監査イベント | event整合性 / generated_files |
| `ai_artifact.json` | 成果物参照 | 変更対象がTask範囲内か |
| `qa_result.json` | QA結果 | passed / failed / test summary |
| `policy_decision.json` | Policy判定 | pass / warnings / failures |
| `approval.json` | 承認状態 | not_requested / approved / denied |
| `human_summary.md` | 人間PM向け要約 | 作業概要 / 注意点 / 次アクション |

`review_result` は、上記8出力の代替ではなく、人間PMがそれらを読んだ後の最終レビュー記録である。

## 5. approval.jsonとの責務分離

- `approval.json` は承認状態を表す。
- `review_result.json` はレビュー結果を表す。
- review resultがOKでも、自動的に `approval_status = approved` にはしない。
- `approval_status = not_requested` のまま、人間PMレビュー結果としてOKを記録することはあり得る。
- `review_result.decision = ok` は「次へ進める判断」であり、正式承認とは別である。
- 将来、明示承認ワークフローを作る場合は、`approval.json` と連携させる。

つまり、`approval.json` は approval state を表すレコードであり、`review_result` は review outcome を表すレコードである。両者は近いが同一ではない。

## 6. review_result.jsonの設計方針

設計方針:

- 機械可読である。
- 次Cline指示文作成に使える。
- run_idで既存Governance出力と紐づく。
- OK / 要修正 / 停止を表現できる。
- QA / Policy / Approval / Audit / Diff / 文字化け確認結果を分けて記録できる。
- 人間PMレビュー済みかを表現できる。
- ただし正式承認とは分離する。
- secret / token / raw prompt を含めない。

補足:

- Phase 1では手動記入でもよい。
- Phase 2ではconverter拡張や補助CLIの入力候補にできる。
- 将来schema化する場合も、まずは運用で必要なレビュー観点を固定することを優先する。

## 7. review_result.jsonの項目案

```json
{
  "review_id": "REVIEW-S11-T1-001",
  "run_id": "RUN-S11-T1-TASK11-CLI-REHEARSAL",
  "reviewed_at": null,
  "reviewed_by": null,
  "decision": "ok",
  "decision_reason": "Governance outputs were reviewed and no blocking issue was found.",
  "next_action": "proceed_to_next_task",
  "next_task_candidate": "Sprint 11 Task 2: Governance出力レビュー手順作成",
  "qa_review": {
    "status": "passed",
    "summary": "178 passed",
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
      "approval_status = not_requested is not a failure in Phase 1."
    ]
  },
  "audit_review": {
    "events_present": true,
    "required_events_present": true,
    "blocking": false,
    "notes": []
  },
  "diff_review": {
    "within_scope": true,
    "forbidden_files_changed": false,
    "encoding_issue_found": false,
    "blocking": false,
    "notes": []
  },
  "input_quality_review": {
    "raw_prompt_saved": false,
    "secret_or_token_found": false,
    "encoding_issue_found": false,
    "blocking": false,
    "notes": []
  },
  "human_notes": [],
  "next_prompt_inputs": {
    "previous_task_result": "ok",
    "constraints_to_carry_forward": [],
    "allowed_files": [],
    "forbidden_files": [],
    "required_checks": []
  }
}
```

補足:

- `reviewed_at` / `reviewed_by` はPhase 1ではnullでもよい。
- 個人名を入れる場合は運用ルールが必要。
- `decision` は `ok` / `needs_fix` / `stop` を想定する。
- `next_action` は次Task作成やPatch Task作成に使う。
- `human_notes` にはsecretやraw promptを書かない。

追加の運用観点:

- `review_id` は `run_id` とは別に、レビュー行為自体を識別するIDとして使う。
- `blocking` は各観点の局所判定であり、最終 `decision` と合わせて人間PMが整合を取る。
- `next_prompt_inputs` は次Cline指示文の完全自動生成ではなく、人間PMが転記しやすい最小材料として持つ。

## 8. review_result.mdの設計方針

- 人間PMが読みやすいレビュー結果サマリー。
- `review_result.json` の人間向け表現。
- 次Cline指示文を作る際に参照する。
- 詳細なdiff全文やsecretは含めない。
- OK / 要修正 / 停止の理由を短く説明する。
- 次アクションを明記する。

`review_result.md` は詳細記録の原本ではなく、レビュー判断を安全に共有するための短い要約と位置づける。

## 9. review_result.mdの構成案

```markdown
# Review Result: <run_id>

## 1. 判定

## 2. 判定理由

## 3. QAレビュー

## 4. Policyレビュー

## 5. Approvalレビュー

## 6. Auditレビュー

## 7. Diff / Evidenceレビュー

## 8. 文字化け・入力品質レビュー

## 9. 次アクション

## 10. 次Cline指示文へ渡す情報

## 11. 注意事項
```

この構成により、最初に結論を示し、その後に根拠と次アクションを追える。

## 10. 判定値の定義

| decision | 意味 | 次アクション |
| --- | --- | --- |
| `ok` | 次へ進めてよい | 次Taskへ進む |
| `needs_fix` | 軽微または限定的な補正が必要 | Patch Taskを作る |
| `stop` | 安全上または品質上の停止条件あり | 新規実装を止めて原因調査 |

補足:

- `ok` は正式承認ではない。
- `needs_fix` では修正範囲を極小化する。
- `stop` では新規実装しない。
- `approval_status = not_requested` だけでは `stop` ではない。

## 11. QAレビュー結果の記録方法

記録する観点:

- `qa_result.json.status`
- `qa_result.json.passed`
- `test_result.txt` の実結果
- `N passed`
- `failed` の有無
- テスト未実行の有無
- 実結果と異なる互換用文字列がないか

例:

```json
"qa_review": {
  "status": "passed",
  "summary": "178 passed",
  "blocking": false,
  "notes": []
}
```

運用上は、QA pass をそのまま最終OKにせず、人間PMが他の観点と合わせて最終 `decision` を決める。

## 12. Policyレビュー結果の記録方法

記録する観点:

- `policy_decision.json.decision`
- warnings
- failures
- not_evaluated
- forbidden operation有無
- raw prompt / secret / token / `.env` 有無

例:

```json
"policy_review": {
  "decision": "pass",
  "warnings": [],
  "failures": [],
  "blocking": false,
  "notes": []
}
```

`not_evaluated` がある場合は、それ自体をfail扱いにするかではなく、次Taskへ持ち越す注意点として `notes` や `constraints_to_carry_forward` に残す。

## 13. Approvalレビュー結果の記録方法

記録する観点:

- `approval_status`
- `approved_by`
- `approved_at`
- formal approvalかどうか
- 自動承認になっていないか

例:

```json
"approval_review": {
  "approval_status": "not_requested",
  "is_formal_approval": false,
  "blocking": false,
  "notes": [
    "approval_status = not_requested is not a failure in Phase 1."
  ]
}
```

Approvalレビューの目的は、承認済みに見える誤記録を防ぐことであり、承認そのものを代行することではない。

## 14. Audit / Diff / Evidenceレビュー結果の記録方法

Audit:

- required events有無
- run_id整合性
- generated_files 8件

Diff:

- Task範囲内か
- forbidden files変更なし
- secret/tokenなし
- 文字化けなし、または注意点化

Evidence:

- 入力ファイルが揃っているか
- 根拠が妥当か

補足:

- `audit_review` はイベント記録の妥当性を見る。
- `diff_review` は変更の安全境界と品質を見る。
- Evidence観点は `diff_review.notes` または将来の `evidence_review` 分離候補として扱える。
- Phase 2初期では項目数を増やしすぎず、まずは人間PMが判断に使う観点を失わないことを優先する。

## 15. 文字化け・入力品質レビュー結果の記録方法

記録する観点:

- README/docs本文の文字化け
- `git_diff.patch` の文字化け
- `human_summary.md` の文字化け
- `test_result.txt` の実結果
- raw prompt保存なし
- secret/tokenなし
- `.env` なし

文字化けがある場合:

- `encoding_issue_found = true`
- blockingにするかは影響範囲で判断
- README/docs本文なら要修正または停止
- diff内の一部文字化けなら要確認としてnotesへ記録

入力品質は安全性と可読性の両方に関わるため、QAやPolicyとは別に記録する価値がある。

## 16. 次Cline指示文への接続

`review_result` から次Cline指示文へ渡す情報:

- decision
- decision_reason
- next_action
- next_task_candidate
- QA結果
- Policy結果
- Approval状態
- Audit確認結果
- Diff / 入力品質の注意点
- allowed_files
- forbidden_files
- required_checks
- constraints_to_carry_forward

補足:

- 次Cline指示文の完全自動生成はまだしない。
- ただし、次指示文の材料として使える構造にする。

このため、`next_prompt_inputs` はテンプレートエンジン向けの完成データではなく、人間PMの転記負荷を下げるための整理済みメモとする。

## 17. review_resultのサンプルイメージ

#### OK例

- `decision = ok`
- QA passed
- Policy pass
- Approval not_requested
- blockingなし
- 次Taskへ進む

#### 要修正例

- `decision = needs_fix`
- README文字化け
- QA passed
- Policy pass
- blockingは限定的
- Patch Taskを作る

#### 停止例

- `decision = stop`
- pytest failed または Policy fail
- secret/token混入疑い
- 新規実装停止
- 原因調査へ

## 18. まだ実装しないこと

- `review_result.json` の自動生成
- `review_result.md` の自動生成
- schema追加
- converter出力への組み込み
- CLIへの `--review-result` オプション追加
- 次Cline指示文の完全自動生成
- 人間承認の自動付与
- `approval_status = approved` への自動変更
- secret自動削除
- 文字化け自動修復
- 外部SaaS / MCP / Workato連携

## 19. 次Taskへの接続

次Task候補:

```text
Sprint 11 Task 7: review_result手動サンプル追加
```

目的:

- 今回設計した `review_result.json` / `review_result.md` の手動サンプルを作る。
- Sprint 11 Task 1の実リハーサル出力を題材にする。
- converter実装前に、期待する出力イメージを固定する。

ただし、必要に応じて先に以下を挟んでもよい。

```text
Sprint 11 Task 6.1: review_result設計レビュー
```

## 20. 完了判定

```text
Sprint 11 Task 6では、人間PMがGovernance出力8ファイルをレビューした結果を記録する `review_result.json` / `review_result.md` の出力設計を整理した。
これにより、OK / 要修正 / 停止の判断、QA / Policy / Approval / Audit / Diff / 文字化け確認結果、次Cline指示文に渡す情報を構造化する前提が整った。
```
