# Next Cline Prompt Manual Sample

## 1. この文書の目的

- Sprint 12 Task 2で設計した仕様に基づき、手動サンプルを作成したことを記録する。
- 今回は `decision = ok` パターンである。
- 自動生成ではなく手動サンプルである。

## 2. サンプル対象

```text
runs/external_executor/RUN-S11-T1-TASK11-CLI-REHEARSAL/review/review_result.json
```

## 3. 入力にしたreview_result

- `review_id`: `REVIEW-S11-T1-001`
- `run_id`: `RUN-S11-T1-TASK11-CLI-REHEARSAL`
- `decision`: `ok`
- `next_action`: `proceed_to_next_task`
- `next_task_candidate`: `Sprint 11 Task 2: Governance出力レビュー手順作成`

## 4. 作成したnext_cline_prompt.md

```text
runs/external_executor/RUN-S11-T1-TASK11-CLI-REHEARSAL/review/next_cline_prompt.md
```

## 5. decision = ok の反映

- 次Taskへ進む指示文として作成した。
- `ok` は正式承認ではないことを明記した。
- `next_action = proceed_to_next_task` を反映した。

## 6. next_prompt_inputs の反映

- `previous_task_result`
  - 前Taskが完了扱いである背景説明に反映した。
- `constraints_to_carry_forward`
  - `raw prompt` / `raw response` / `system prompt` / `secret` / `token` / `password` / `.env` を保存しないこと、承認境界を混同しないこと、文字化け確認継続を `実施内容` と `安全境界` に反映した。
- `allowed_files`
  - `docs/governance/<next_task_document>.md` と `README.md` を `変更対象` に反映した。
  - 具体的な文書名は Human PM 追記対象にした。
- `forbidden_files`
  - `governance/`、`tests/`、`schemas/`、`examples/`、`runs/`、`agents/`、`stores/`、`tools/`、`orchestrator/`、`requirements.txt` を `変更してはいけないもの` に反映した。
  - 追加で `.env` も明記した。
- `required_checks`
  - `git status --short`
  - `pytest -q when feasible`
  - 上記を `確認コマンド` に反映した。文書中心Taskでは pytest 任意であることも補足した。

空の場合は Human PM 追記対象にする方針だが、今回は不足箇所のみ Human PM 追記欄で扱った。

## 7. Human PM確認欄

- Cline投入前の確認欄を設けた。
- 自動承認ではない。
- Human PMが最終確認する。

## 8. 安全境界

- commit / push / merge / PR作成禁止
- Azure / SaaS / DB / 本番操作禁止
- 実API呼び出し禁止
- LLM呼び出し禁止
- raw prompt / raw response / system prompt / secret / token / `.env` 保存禁止
- Human PMが最終判断

加えて、`decision = ok`、QA pass、Policy pass はいずれも正式承認ではないことを明記した。

## 9. 今回実行しないこと

- next prompt自動生成実装
- converter変更
- CLI変更
- schema変更
- tests変更
- 実際の次Task実行
- `review_result.json` / `review_result.md` の変更

## 10. 次Taskへの接続

次Task候補として以下を記載する。

```text
Sprint 12 Task 4: needs_fix / stop パターンのnext_cline_promptサンプル方針整理
```

または、実装寄りに進む場合の候補として以下も記載する。

```text
Sprint 12 Task 4: review_resultからnext prompt生成支援の計画
```

## 11. 完了判定

Sprint 12 Task 3では、確定版review_resultをもとに、decision = ok パターンの next_cline_prompt.md 手動サンプルを作成した。
これにより、次Taskで needs_fix / stop パターンまたは生成支援計画へ進む前提が整った。
