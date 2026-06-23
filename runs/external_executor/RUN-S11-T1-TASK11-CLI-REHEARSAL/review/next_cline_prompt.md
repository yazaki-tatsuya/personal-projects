# Sprint 11 Task 2: Governance出力レビュー手順作成

## Human PM確認

- [ ] 前Taskの `review_result.json` を確認した
- [ ] 前Taskの `review_result.md` を確認した
- [ ] 今回Taskの目的が明確である
- [ ] 変更対象が限定されている
- [ ] 禁止事項が維持されている
- [ ] 確認コマンドが明記されている
- [ ] Clineへ貼り付けてよい

このチェックは正式承認ではない。
Human PMがCline投入前に確認する。

## 背景

- 前Taskのレビュー結果は `ok` です。
- ただし、`ok` は正式承認ではありません。
- 前Taskでは、Sprint 11 Task 1 のリハーサル出力について、Task 1.1 / Task 1.2 の補正後状態を再確認し、blocking issue が残っていないことを確認しました。
- 今回は `review_result.next_prompt_inputs` をもとに次Taskへ接続する手動サンプルです。

## 前Taskのレビュー結果

- `review_id`: `REVIEW-S11-T1-001`
- `run_id`: `RUN-S11-T1-TASK11-CLI-REHEARSAL`
- `decision`: `ok`
- `decision_reason`: `Sprint 11 Task 1 rehearsal outputs were reviewed after Task 1.1 and Task 1.2 corrections. No blocking issue remains.`
- `next_action`: `proceed_to_next_task`
- `next_task_candidate`: `Sprint 11 Task 2: Governance出力レビュー手順作成`
- `human_notes`:
  - `Sprint 11 Task 1 initially required small corrections in Task 1.1 and Task 1.2.`
  - `After corrections, the rehearsal is considered OK for proceeding.`
  - `The OK decision means proceed to the next task; it is not formal approval.`

Human PM追記欄:

- 必要に応じて前Taskの補足背景や注意点を追記する。

## 今回の目的

- `decision = ok` のため、次Taskへ進む指示文になっている。
- `next_action = proceed_to_next_task` を前提にする。
- `next_task_candidate` を今回Taskとして扱う。
- ただし、Human PMの確認後にClineへ貼り付ける。

## 変更対象

`review_result.json` の `next_prompt_inputs.allowed_files` を反映した変更候補は以下のとおり。

- `docs/governance/<next_task_document>.md`
- `README.md`

Human PM追記欄:

- 実際に使用する文書ファイル名を `docs/governance/<next_task_document>.md` に具体化する。
- allowed files に含まれないファイルは、Human PMが必要性を確認するまで追加しない。

## 変更してはいけないもの

`review_result.json` の `next_prompt_inputs.forbidden_files` を反映し、以下は変更してはいけない。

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

Human PM追記欄:

- `docs/` や `runs/` の特定ファイルを変更対象にする必要がある場合でも、広く許可せず Human PM が個別に確定する。

## 実施内容

- `Sprint 11 Task 2: Governance出力レビュー手順作成` に向けて、Governance出力レビュー手順を文書化する作業指示文として整理する。
- 前Taskの完了内容、引き継ぐ制約、安全境界、確認コマンドを次Taskの前提として明記する。
- `next_prompt_inputs.previous_task_result = ok` を踏まえ、前Taskが完了扱いであることを背景に含める。
- `next_prompt_inputs.constraints_to_carry_forward` にある秘密情報非保存、承認境界の分離、文字化け確認継続を引き継ぐ。

この `next_cline_prompt.md` は手動サンプルであり、このファイル作成時点では次Taskを実行しない。

## 安全境界

- `next_cline_prompt.md` は正式承認ではない。
- `review_result.decision = ok` は正式承認ではない。
- `approval_status = approved` を意味しない。
- QA passは承認ではない。
- Policy passは承認ではない。
- converterは正式承認しない。
- Clineはcommit / push / merge / PR作成をしない。
- Azure / SaaS / DB / 本番操作をしない。
- 実API呼び出しをしない。
- LLM呼び出しをしない。
- raw prompt / raw response / system prompt / secret / token / `.env` を保存しない。
- Human PMが最終判断する。

## 確認コマンド

`review_result.json` の `next_prompt_inputs.required_checks` を反映し、次Task完了時は以下を確認する。

```powershell
git status --short
pytest -q when feasible
```

補足:

- 文書のみの次Taskであれば pytest は任意とする。
- コード変更が想定される場合は、Human PMが全体pytestなどを具体化する。

## changes.diff 作成

- 次Task用の `changes.diff` 作成方針として、実際に変更した対象ファイルのみを含める。
- 対象ファイルは `next_task_candidate` の内容に応じて Human PM が調整する前提とする。
- allowed files に含まれるファイル以外へ差分範囲を広げる場合は、Human PM確認を前提とする。

## 完了報告に含めるもの

- 変更ファイル一覧
- 実施内容
- 安全境界を守ったこと
- 実行した確認コマンド
- pytestを実行した場合は結果
- `git status --short`
- 最新の `changes.diff`

## 期待するゴール

確定版 `review_result` をもとに、次Cline指示文ドラフトを作成できることを確認する。
