# AI Scrum Team PoC 概要

## このPoCの目的

このPoCは、ローカル環境だけでAI Scrum Teamの最小業務フローを検証し、[`examples/sample_work_item.json`](../examples/sample_work_item.json) を起点に、タスク生成、AIによる分析、人間承認、成果物保存までを一連で確認することを目的としています。

特に、[`orchestrator/workflow.py`](../orchestrator/workflow.py) を中心に「AIが提案し、人間PMが判断し、承認後のみ安全なローカル修正を行う」流れを再現する構成になっています。

## 現在できること

- [`examples/sample_work_item.json`](../examples/sample_work_item.json) を読み込んで作業対象PBIを固定入力として扱う
- [`orchestrator/task_id.py`](../orchestrator/task_id.py) で Task ID を採番する
- [`orchestrator/task_builder.py`](../orchestrator/task_builder.py) で [`task.json`](../artifacts) を生成する
- [`agents/orchestrator_agent.py`](../agents/orchestrator_agent.py) でタスク分解案を生成する
- [`agents/development_agent.py`](../agents/development_agent.py) で実装方針案を生成する
- [`tools/policy_checker.py`](../tools/policy_checker.py) で承認必須・許可操作・禁止操作を判定する
- [`tools/approval_manager.py`](../tools/approval_manager.py) で approve / reject / request_changes / deferred をCLI入力で受け付ける
- approve 時のみ [`tools/code_modifier.py`](../tools/code_modifier.py) が [`sample_app/logging_utils.py`](../sample_app/logging_utils.py) を軽微修正する
- [`tools/git_diff_tool.py`](../tools/git_diff_tool.py) で `git diff`、または snapshot fallback により [`git_diff.patch`](../artifacts) を生成する
- [`tools/pr_draft_generator.py`](../tools/pr_draft_generator.py) で [`pr_draft.md`](../artifacts) を生成する
- [`stores/summary_generator.py`](../stores/summary_generator.py) で [`human_summary.md`](../artifacts) を生成する
- [`stores/audit_logger.py`](../stores/audit_logger.py) で [`audit_log.jsonl`](../logs) を保存する

## まだできないこと

- Azure DevOps 実接続
- 実際の Pull Request 作成
- commit
- push
- merge
- ブランチ運用の自動化
- 実LLM 連携
- Azure / SaaS / DB 操作
- 権限変更や本番反映

## Sprint 1 / 1.5 / 2で何が増えたか

### Sprint 1

- Work Item 読み込み
- Task ID 採番
- Task 生成
- タスク分解
- 実装方針案生成
- Policy 判定
- 人間承認入力
- 監査ログ保存
- Human Summary 生成

### Sprint 1.5

- [`stores/summary_generator.py`](../stores/summary_generator.py) を通じて、Human Summary と Agent 出力の粒度を PM 判断向けに改善
- タスク分解、影響範囲、確認事項、リスクの見やすさを向上

### Sprint 2

- approve 時のみローカルコード修正フローを追加
- [`sample_app/app.py`](../sample_app/app.py) と [`sample_app/logging_utils.py`](../sample_app/logging_utils.py) を追加
- [`code_change_plan.json`](../artifacts)、[`modified_files.json`](../artifacts)、[`git_diff.patch`](../artifacts)、[`pr_draft.md`](../artifacts) を出力
- before / after snapshot により差分が必ずレビュー可能
- 監査ログに `code_change_planned` などのイベントを追加
- [`human_summary.md`](../artifacts) にコード修正結果、PMレビュー観点、未実施事項を追加

## 全体フローの要約

1. [`orchestrator/main.py`](../orchestrator/main.py) から [`Sprint1Workflow.run()`](../orchestrator/workflow.py:39) を起動
2. [`tools/mock_azure_devops_client.py`](../tools/mock_azure_devops_client.py) がサンプル Work Item を読み込む
3. [`orchestrator/task_id.py`](../orchestrator/task_id.py) が Task ID を採番
4. [`orchestrator/task_builder.py`](../orchestrator/task_builder.py) が Task JSON を生成
5. [`agents/orchestrator_agent.py`](../agents/orchestrator_agent.py) がタスク分解を作成
6. [`agents/development_agent.py`](../agents/development_agent.py) が実装方針案を作成
7. [`tools/policy_checker.py`](../tools/policy_checker.py) が承認必須と禁止操作を判定
8. [`tools/approval_manager.py`](../tools/approval_manager.py) が人間PMの判断を受け付ける
9. approve の場合のみ [`_execute_code_change_flow()`](../orchestrator/workflow.py:198) がローカル修正・差分生成・PR本文案生成を実行
10. [`stores/summary_generator.py`](../stores/summary_generator.py) が PM 向け要約を生成
11. [`stores/audit_logger.py`](../stores/audit_logger.py) が各イベントを [`audit_log.jsonl`](../logs) に蓄積
