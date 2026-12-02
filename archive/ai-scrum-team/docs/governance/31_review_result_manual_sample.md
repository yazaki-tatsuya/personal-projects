# Review Result Manual Sample

## 1. この文書の目的

- Sprint 11 Task 6で設計した `review_result` を手動サンプルとして固定する。
- converter実装前に期待する出力形を確認する。
- 今回は実装ではなく、手動サンプル追加である。

## 2. サンプル対象run

以下の run を対象とする。

```text
runs/external_executor/RUN-S11-T1-TASK11-CLI-REHEARSAL/
```

この run は、Sprint 10 Task 11 の実Cline作業結果を取り込んだリハーサル run である。

## 3. 作成したreview_resultファイル

今回追加したファイルは以下である。

```text
runs/external_executor/RUN-S11-T1-TASK11-CLI-REHEARSAL/review/review_result.json
runs/external_executor/RUN-S11-T1-TASK11-CLI-REHEARSAL/review/review_result.md
```

## 4. review_result.jsonの要点

- `review_id = REVIEW-S11-T1-001`
- `run_id = RUN-S11-T1-TASK11-CLI-REHEARSAL`
- `decision = ok`
- `next_action = proceed_to_next_task`
- `qa_review.summary = 178 passed`
- `policy_review.decision = pass`
- `approval_review.approval_status = not_requested`
- `approval_review.is_formal_approval = false`
- diff / input quality には文字化け注意点を notes として残している
- `next_prompt_inputs` には次Cline指示文に引き継ぐ制約を残している

## 5. review_result.mdの要点

- 人間PMが読みやすいレビュー結果サマリである。
- OK判定の理由を最初に確認できる。
- QA / Policy / Approval / Audit / Diff / 入力品質のレビュー結果を章ごとに分けている。
- 次アクションを明記している。
- 次Cline指示文に渡す情報をまとめている。
- 注意事項として、正式承認との違いを明示している。

## 6. 判定の意味

- `decision = ok` は、次へ進めるレビュー判断を意味する。
- これは正式承認ではない。
- `approval_status = approved` に変えるものではない。
- `needs_fix` や `stop` は今回のサンプルでは使っていないが、将来サンプル候補である。

## 7. approval.jsonとの関係

- `approval.json` は承認状態を表す。
- `review_result.json` はレビュー結果を表す。
- 今回の `approval_status` は `not_requested` である。
- `review_result.decision = ok` でも `approved_by` / `approved_at` は埋めない。
- Phase 1 / Phase 2初期では、承認とレビュー結果を分離する。

## 8. 次Cline指示文への接続

- `next_prompt_inputs` を使って次Cline指示文に制約を渡す。
- QA / Policy / Approval / 文字化け注意点を引き継ぐ。
- allowed files / forbidden files / required checks を明示する。
- 次Cline指示文の完全自動生成はまだしない。

## 9. 今回まだ実装していないこと

- converterによる自動生成
- CLIオプション追加
- schema追加
- tests追加
- approval連携
- 次Cline指示文自動生成
- `needs_fix` / `stop` サンプル追加
- 外部連携

## 10. 次Taskへの接続

次Task候補は以下である。

```text
Sprint 11 Task 8: review_result schema設計
```

また、より実用化優先の候補として以下も考えられる。

```text
Sprint 11 Task 8: review_result converter出力追加計画
```

推奨は、まず **schema設計** である。手動サンプルを固定した直後に項目制約を整理すると、後続の converter 拡張が安全になるためである。

## 11. 完了判定

Sprint 11 Task 7では、Sprint 11 Task 6で設計した review_result の手動サンプルとして、review_result.json / review_result.md を実リハーサルrunに追加した。
これにより、人間PMレビュー結果を OK / 要修正 / 停止として記録し、次Cline指示文へ接続するための具体的な出力イメージが固定された。
