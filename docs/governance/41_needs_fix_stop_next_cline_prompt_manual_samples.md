# Needs Fix / Stop Next Cline Prompt Manual Samples

## 1. この文書の目的

- Sprint 12 Task 4の方針に基づき、`needs_fix` / `stop` の手動サンプルを作成したことを記録する。
- Sprint 12 Task 3の `ok` サンプルと比較できるようにする。
- 今回は自動生成ではなく、docs配下の例示用手動サンプルである。

## 2. 作成したサンプル

今回作成したサンプルは以下です。

```text
docs/governance/samples/next_cline_prompt_needs_fix_sample.md
docs/governance/samples/next_cline_prompt_stop_sample.md
```

既存の `ok` サンプルは以下を参照する。

```text
runs/external_executor/RUN-S11-T1-TASK11-CLI-REHEARSAL/review/next_cline_prompt.md
```

## 3. needs_fix サンプルの前提

`needs_fix` サンプルは、実在runではなく以下の例示用 review_result 相当情報を前提にしている。

- `review_id`: `REVIEW-SAMPLE-NEEDS-FIX-001`
- `run_id`: `RUN-SAMPLE-NEEDS-FIX`
- `decision`: `needs_fix`
- `decision_reason`: `README の参照追記は完了しているが、新規ドキュメント末尾に改行がなく、changes.diff に対象外の一時ファイルが混入しているため軽微補正が必要。`
- `next_action`: `create_patch_task`
- `next_task_candidate`: `null`

## 4. needs_fix サンプルの要点

- 次Taskへ進まない。
- Patch Taskとして指摘箇所だけ直す。
- 修正対象を限定する。
- 追加実装は禁止する。
- 修正後に再レビューを受ける。

## 5. stop サンプルの前提

`stop` サンプルは、実在runではなく以下の例示用 review_result 相当情報を前提にしている。

- `review_id`: `REVIEW-SAMPLE-STOP-001`
- `run_id`: `RUN-SAMPLE-STOP`
- `decision`: `stop`
- `decision_reason`: `許可されていないファイル変更、またはsecret / raw prompt混入の疑いがあり、安全確認なしに修正へ進めない。`
- `next_action`: `stop_and_investigate`
- `next_task_candidate`: `null`

## 6. stop サンプルの要点

- 次Taskへ進まない。
- Patch Taskにも進まない。
- Investigation Taskとして原因調査・影響確認に限定する。
- 実装変更・自動修正は禁止する。
- 調査結果をHuman PMへ報告し、次判断を待つ。

## 7. ok サンプルとの違い

| decision    | サンプル                                                            | 性格        | 次に進むか |
| ----------- | --------------------------------------------------------------- | --------- | ----- |
| `ok`        | `runs/.../review/next_cline_prompt.md`                          | 次Task実行指示 | 進む    |
| `needs_fix` | `docs/governance/samples/next_cline_prompt_needs_fix_sample.md` | 限定修正指示    | 進まない  |
| `stop`      | `docs/governance/samples/next_cline_prompt_stop_sample.md`      | 調査・停止指示   | 進まない  |

## 8. Human PM確認欄

- `needs_fix` / `stop` の両方にHuman PM確認欄を設けた。
- この確認欄は正式承認ではない。
- Cline投入前の最終確認である。

## 9. 安全境界

- `needs_fix` / `stop` は正式承認ではない。
- `approval_status = approved` を意味しない。
- commit / push / merge / PR作成禁止。
- Azure / SaaS / DB / 本番操作禁止。
- 実API / LLM呼び出し禁止。
- raw prompt / raw response / system prompt / secret / token / `.env` 保存禁止。
- Human PMが最終判断する。

## 10. 今回実行しないこと

- next prompt自動生成実装
- converter変更
- CLI変更
- schema変更
- tests変更
- 実際のPatch Task実行
- 実際のInvestigation Task実行
- 実在のreview_result変更
- 実在のruns成果物変更

## 11. 3パターン比較

| 観点           | ok        | needs_fix  | stop               |
| ------------ | --------- | ---------- | ------------------ |
| 主目的          | 次Taskへ進む  | 指摘箇所を直す    | 調査する               |
| 作業種別         | Next Task | Patch Task | Investigation Task |
| ファイル変更       | 次Task範囲で可 | 指摘箇所のみ可    | 原則不可               |
| changes.diff | 必要        | 必要         | 原則不要               |
| pytest       | Task内容次第  | 関連/全体推奨    | 原則不要、確認中心          |
| Human PM判断   | 必須        | 必須         | 必須                 |

## 12. 次Taskへの接続

次Task候補:

```text
Sprint 12 Task 6: 3パターン比較 / next prompt生成支援前レビュー
```

または実装寄りに進む場合の候補:

```text
Sprint 12 Task 6: review_resultからnext prompt生成支援の計画
```

## 13. 完了判定

Sprint 12 Task 5では、decision = needs_fix / stop の next_cline_prompt.md 手動サンプルを作成した。
これにより、ok / needs_fix / stop の3パターンが揃い、生成支援計画へ進む前提が整った。
