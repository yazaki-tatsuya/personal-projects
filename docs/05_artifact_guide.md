# 成果物ガイド

## artifacts/{task_id}/ 配下の成果物一覧

approve の場合、主に以下が生成されます。

- [`work_item_snapshot.json`](../artifacts)
- [`task.json`](../artifacts)
- [`task_breakdown.agent_output.json`](../artifacts)
- [`implementation_plan.agent_output.json`](../artifacts)
- [`policy_result.json`](../artifacts)
- [`approval_log.json`](../artifacts)
- [`code_change_plan.json`](../artifacts)
- [`modified_files.json`](../artifacts)
- [`before_logging_utils.py`](../artifacts)
- [`after_logging_utils.py`](../artifacts)
- [`git_diff.patch`](../artifacts)
- [`pr_draft.md`](../artifacts)
- [`human_summary.md`](../artifacts)

非 approve の場合は、コード修正系成果物は作られず、[`human_summary.md`](../artifacts) と [`audit_log.jsonl`](../logs) から skip を確認します。

## git_diff.patch の見方

[`git_diff.patch`](../artifacts) は、通常は `git diff` の出力です。空だった場合でも [`before_logging_utils.py`](../artifacts) と [`after_logging_utils.py`](../artifacts) を元に unified diff が生成されます。

見るポイント:

- `---` と `+++` で比較元・比較先を確認
- `@@` で変更ブロック位置を確認
- `-` 行が修正前
- `+` 行が修正後

今回のPoCでは、[`sample_app/logging_utils.py`](../sample_app/logging_utils.py) のログ形式変更が中心です。

## pr_draft.md の見方

[`pr_draft.md`](../artifacts) は、人間PMが後続で実PRを作る前提で内容確認するための下書きです。

確認ポイント:

- 概要に Task ID と Work Item が明記されているか
- 変更ファイルが期待どおり少数に限定されているか
- テスト観点が受け入れ条件に対応しているか
- 未実施事項に `commit`、`push`、`merge`、Azure/SaaS/DB未操作 が明記されているか

## human_summary.md の見方

[`human_summary.md`](../artifacts) は、PM が最初に読むべき総合サマリです。

特に重要な章:

- Policy 判定
- 人間PMの承認結果
- PM判断サマリ
- コード修正結果
- 人間PMレビュー観点
- 今回まだ実施していないこと

迷ったら、まず [`human_summary.md`](../artifacts) を読み、その後に [`git_diff.patch`](../artifacts) と [`pr_draft.md`](../artifacts) を読むと効率的です。

## audit_log.jsonl の見方

[`logs/{task_id}/audit_log.jsonl`](../logs) は1行1イベントの JSON Lines 形式です。

主な確認項目:

- `event_type`: 何が起きたか
- `actor`: 誰が実行したか
- `action`: 具体的な操作
- `result`: success / warning / failure
- `error`: エラー有無
- `related_artifacts`: 関連成果物パス

Sprint 2時点では以下のイベントが特に重要です。

- `approval_recorded`
- `code_change_planned`
- `code_modified`
- `git_diff_generated`
- `pr_draft_generated`
- `code_change_skipped`

## PMレビュー時の確認観点

PM兼メンバーとしては、以下を順番に見るのが実務的です。

1. [`human_summary.md`](../artifacts) で全体判断
2. [`policy_result.json`](../artifacts) で許可・禁止操作を確認
3. [`approval_log.json`](../artifacts) で人間判断の記録を確認
4. [`git_diff.patch`](../artifacts) で変更が軽微か確認
5. [`pr_draft.md`](../artifacts) で対外説明文が妥当か確認
6. [`audit_log.jsonl`](../logs) で実行証跡を確認

重点観点:

- 変更内容は受け入れ条件に合っているか
- 変更範囲が過剰でないか
- approve 以外ではコード修正が動いていないか
- commit / push / merge / 実PR作成が行われていないか
- 残リスクが PM 判断に足る粒度で書かれているか
