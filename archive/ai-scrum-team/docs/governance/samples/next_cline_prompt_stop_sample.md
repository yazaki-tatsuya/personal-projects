# Sprint X Task Y Investigation: 停止判断に伴う調査

## Human PM確認

- [ ] 前Taskの `review_result.json` を確認した
- [ ] `decision = stop` であることを確認した
- [ ] 今回は実装を進めない
- [ ] 調査対象が限定されている
- [ ] ファイル変更は原則禁止されている
- [ ] Clineへ調査指示として貼り付けてよい

このチェックは正式承認ではない。
Human PMがCline投入前に確認する。

## 背景

- 前Taskのレビュー結果は `stop` です。
- `decision = stop` は正式承認ではありません。
- `approval_status = approved` を意味しません。
- 今回は次Taskへ進みません。
- Patch Task にも進みません。
- 今回は Investigation Task として、原因調査と影響範囲確認のみを行います。

## 停止判断の理由

- `review_id`: `REVIEW-SAMPLE-STOP-001`
- `run_id`: `RUN-SAMPLE-STOP`
- `decision`: `stop`
- `decision_reason`: `許可されていないファイル変更、またはsecret / raw prompt混入の疑いがあり、安全確認なしに修正へ進めない。`
- `next_action`: `stop_and_investigate`
- `next_task_candidate`: `null`
- `human_notes`:
  - `この状態では次Taskへ進まない。`
  - `Patch Taskとして修正させるのではなく、まず原因調査と影響範囲確認を行う。`
  - `調査結果をHuman PMへ報告し、次判断を待つ。`

## 調査対象

今回の調査対象は以下に限定する。

- 許可されていない変更ファイルがあるかどうか
- `raw prompt` / `secret` / `token` / `.env` 相当情報の混入有無
- 差分範囲と影響範囲の確認
- 前Task成果物のどこで停止判断に至ったかの整理

`next_prompt_inputs.allowed_files` の例示:

- 原則なし
- Human PMが明示した場合のみ調査メモ

## 変更してはいけないもの

- 次Taskへ進むこと
- Patch Task として修正すること
- 実装変更
- 自動修正
- 新規機能追加
- 周辺改善
- 原則としてファイル変更全般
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

`stop` は「修正する」ではなく「調査・停止」です。

## 実施内容

- `previous_task_result` を「前Taskは停止判断。実装・修正へ進まない。」として扱う
- 実装変更は行わず、原因調査と影響範囲確認のみを行う
- 自動修正は禁止する
- 既存ファイルの読み取りと差分確認に限定する
- 調査結果を Human PM へ報告する
- 報告後は次の判断を待つ
- 調査メモを作成する場合のみ、Human PM の明示許可を得る

## 安全境界

- `decision = stop` は正式承認ではない
- `approval_status = approved` を意味しない
- Human PMがCline投入前に確認する
- commit / push / merge / PR作成禁止
- Azure / SaaS / DB / 本番操作禁止
- 実API / LLM呼び出し禁止
- raw prompt / raw response / system prompt / secret / token / `.env` 保存禁止
- 実装変更・自動修正・独断でのファイル作成を禁止する
- Human PMが最終判断する

## 確認コマンド

`next_prompt_inputs.required_checks` を踏まえ、調査時は以下を実行する。

```powershell
git status --short
git diff --stat
git diff --name-only
```

補足:

- `stop` では原則 pytest は不要です。
- 必要なら Human PM が追加の確認コマンドを指定します。

## 完了報告に含めるもの

- 調査対象ごとの確認結果
- 許可されていないファイル変更の有無
- secret / raw prompt / `.env` 混入疑いの有無
- 影響範囲の整理
- 実行した確認コマンド
- `git status --short`
- `git diff --stat`
- `git diff --name-only`
- Human PMへの報告事項と要エスカレーション項目

調査メモを作成する場合のみ、Human PM 判断で `changes.diff` を作成してください。

## 期待するゴール

`stop` 判定に対して、修正へ進まず、安全に調査・停止を行う Investigation Task 指示文サンプルとして利用できること。
