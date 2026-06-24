# Sprint X Task Y Patch: レビュー指摘事項の軽微補正

## Human PM確認

- [ ] 前Taskの `review_result.json` を確認した
- [ ] `decision = needs_fix` であることを確認した
- [ ] 修正対象が限定されている
- [ ] 追加実装が禁止されている
- [ ] 確認コマンドが明記されている
- [ ] ClineへPatch Taskとして貼り付けてよい

このチェックは正式承認ではない。
Human PMがCline投入前に確認する。

## 背景

- 前Taskのレビュー結果は `needs_fix` です。
- `decision = needs_fix` は正式承認ではありません。
- `approval_status = approved` を意味しません。
- 今回は次Taskへ進むのではなく、レビュー指摘事項に対する限定修正を行う Patch Task です。
- 前Taskは方向性としては妥当でしたが、軽微補正待ちのため未完了です。

## レビュー結果

- `review_id`: `REVIEW-SAMPLE-NEEDS-FIX-001`
- `run_id`: `RUN-SAMPLE-NEEDS-FIX`
- `decision`: `needs_fix`
- `decision_reason`: `README の参照追記は完了しているが、新規ドキュメント末尾に改行がなく、changes.diff に対象外の一時ファイルが混入しているため軽微補正が必要。`
- `next_action`: `create_patch_task`
- `next_task_candidate`: `null`
- `human_notes`:
  - `Task本体の方向性は妥当。`
  - `ただし、差分に対象外ファイルが含まれているため、このまま完了承認しない。`
  - `今回は追加実装ではなく、指摘箇所の軽微補正のみを行う。`

## 修正対象

レビュー指摘に基づき、今回修正してよい対象は以下のみです。

- 新規ドキュメント末尾の改行不足を補正する
- `changes.diff` から対象外の一時ファイル差分を除外する
- 必要最小限の範囲で `README.md` と対象ドキュメントの記載整合を確認する

`next_prompt_inputs.allowed_files` の例示:

- `docs/governance/<target_document>.md`
- `README.md`
- `changes.diff`

allowed files に含まれないものは原則変更しない。

## 修正してはいけないもの

- 次Taskへ進むこと
- 追加実装
- 周辺改善のついで修正
- 関連しないリファクタリング
- 修正対象を独断で広げること
- `governance/`
- `tests/`
- `schemas/`
- `examples/`
- `runs/`
- `agents/`
- `stores/`
- `tools/`
- `orchestrator/`
- `requirements.txt`
- `.env`

`needs_fix` は「次へ進む」ではなく「限定修正」です。

## 実施内容

- `previous_task_result` を「前Taskは未完了。軽微補正待ち。」として扱う
- `decision = needs_fix` を前提に、次Taskへは進まず Patch Task として作業する
- 指摘箇所のみを直す
- 追加実装は禁止する
- 周辺改善のついで修正は禁止する
- 変更対象をレビュー指摘箇所に限定する
- 修正後に再レビューを受ける前提で完了報告をまとめる

## 安全境界

- `decision = needs_fix` は正式承認ではない
- `approval_status = approved` を意味しない
- Human PMがCline投入前に確認する
- commit / push / merge / PR作成禁止
- Azure / SaaS / DB / 本番操作禁止
- 実API / LLM呼び出し禁止
- raw prompt / raw response / system prompt / secret / token / `.env` 保存禁止
- allowed files にない変更は禁止
- Human PMが最終判断する

## 確認コマンド

`next_prompt_inputs.required_checks` を踏まえ、修正後は以下を確認する。

```powershell
git status --short
pytest -q when feasible
```

補足:

- 文書修正中心でも `git status --short` は必須です。
- pytest を実行できる場合は実行し、難しい場合は未実施理由を報告に含めてください。

## changes.diff 作成

- 今回の Patch Task 後は `changes.diff` を再作成する
- `changes.diff` には今回の修正対象のみを含める
- 対象外の一時ファイルや allowed files 外の差分を混入させない
- 差分範囲を広げる必要がある場合は、独断で進めず Human PM に確認する

## 完了報告に含めるもの

- 変更ファイル一覧
- レビュー指摘に対して何を補正したか
- 修正対象を広げていないこと
- 実行した確認コマンド
- pytest を実行した場合は結果
- `git status --short`
- 最新の `changes.diff`
- 再レビュー前提であること

## 期待するゴール

`needs_fix` 判定に対して、次Taskへ進まず、指摘箇所のみを安全に補正した Patch Task 指示文サンプルとして利用できること。
