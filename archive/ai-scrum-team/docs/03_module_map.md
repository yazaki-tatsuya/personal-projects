# モジュールマップ

## 主要ファイル一覧

### エントリポイント

- [`orchestrator/main.py`](../orchestrator/main.py)
- [`orchestrator/workflow.py`](../orchestrator/workflow.py)

### Task生成

- [`orchestrator/task_id.py`](../orchestrator/task_id.py)
- [`orchestrator/task_builder.py`](../orchestrator/task_builder.py)

### Agent

- [`agents/orchestrator_agent.py`](../agents/orchestrator_agent.py)
- [`agents/development_agent.py`](../agents/development_agent.py)
- [`agents/agent_runtime.py`](../agents/agent_runtime.py)

### Tools

- [`tools/mock_azure_devops_client.py`](../tools/mock_azure_devops_client.py)
- [`tools/policy_checker.py`](../tools/policy_checker.py)
- [`tools/approval_manager.py`](../tools/approval_manager.py)
- [`tools/code_modifier.py`](../tools/code_modifier.py)
- [`tools/git_diff_tool.py`](../tools/git_diff_tool.py)
- [`tools/pr_draft_generator.py`](../tools/pr_draft_generator.py)

### Stores

- [`stores/task_store.py`](../stores/task_store.py)
- [`stores/audit_logger.py`](../stores/audit_logger.py)
- [`stores/summary_generator.py`](../stores/summary_generator.py)

### サンプル・テスト

- [`examples/sample_work_item.json`](../examples/sample_work_item.json)
- [`sample_app/logging_utils.py`](../sample_app/logging_utils.py)
- [`sample_app/app.py`](../sample_app/app.py)
- [`tests/test_workflow_sprint2.py`](../tests/test_workflow_sprint2.py)

## 各ファイルの責務・入力・出力・関係

| ファイル | 責務 | 主な入力 | 主な出力 | 関係 |
|---|---|---|---|---|
| [`orchestrator/main.py`](../orchestrator/main.py) | CLI起動 | `--work-item-id` | 標準出力 | [`Sprint1Workflow`](../orchestrator/workflow.py:20) を起動 |
| [`orchestrator/workflow.py`](../orchestrator/workflow.py) | 全体制御 | Work Item ID、人間PM入力 | 成果物一式、監査ログ | 全モジュールを束ねる |
| [`orchestrator/task_id.py`](../orchestrator/task_id.py) | Task ID 採番 | artifacts 既存状態 | Task ID | [`workflow.py`](../orchestrator/workflow.py) から使用 |
| [`orchestrator/task_builder.py`](../orchestrator/task_builder.py) | Task JSON 生成 | Work Item、Task ID | [`task.json`](../artifacts) | Agent入力の元データ |
| [`agents/orchestrator_agent.py`](../agents/orchestrator_agent.py) | タスク分解案生成 | Task、Work Item | `task_breakdown.agent_output.json` | Summaryに反映 |
| [`agents/development_agent.py`](../agents/development_agent.py) | 実装方針案生成 | Task、Work Item | `implementation_plan.agent_output.json` | Policy / Summary に反映 |
| [`tools/policy_checker.py`](../tools/policy_checker.py) | 承認必須・禁止操作判定 | Task、実装方針案 | `policy_result.json` | 承認前提を固定化 |
| [`tools/approval_manager.py`](../tools/approval_manager.py) | PM判断入力 | task_id | `approval_log.json` 相当の dict | approve 時のみ後続へ進む |
| [`tools/code_modifier.py`](../tools/code_modifier.py) | ローカルサンプル修正 | task_id | before/after snapshot、計画JSON、変更ファイルJSON | approve 時のみ実行 |
| [`tools/git_diff_tool.py`](../tools/git_diff_tool.py) | 差分生成 | task_dir、snapshot path | [`git_diff.patch`](../artifacts) | git diff または fallback diff |
| [`tools/pr_draft_generator.py`](../tools/pr_draft_generator.py) | PR本文案生成 | task、work_item、差分要約 | [`pr_draft.md`](../artifacts) | PMレビュー材料 |
| [`stores/task_store.py`](../stores/task_store.py) | artifacts保存 | task_dir、dict | JSON ファイル | 各種成果物を保存 |
| [`stores/audit_logger.py`](../stores/audit_logger.py) | 監査イベント保存 | event 情報 | [`audit_log.jsonl`](../logs) | 全工程の追跡 |
| [`stores/summary_generator.py`](../stores/summary_generator.py) | 人間向け要約生成 | 全工程の出力 | [`human_summary.md`](../artifacts) | PM向け読み物 |

## 他モジュールとの関係

- [`Sprint1Workflow`](../orchestrator/workflow.py:20) が中心で、他モジュールを順番に呼び出します
- Agent は JSON 生成役、Store は保存役、Tool は処理役という分担です
- [`SummaryGenerator.generate()`](../stores/summary_generator.py:7) が最終的に PM 向け情報を統合します

## PMが優先的に読むべき順番

1. [`docs/01_overview.md`](./01_overview.md)
2. [`docs/02_how_to_run.md`](./02_how_to_run.md)
3. [`docs/05_artifact_guide.md`](./05_artifact_guide.md)
4. [`orchestrator/workflow.py`](../orchestrator/workflow.py)
5. [`docs/04_test_guide.md`](./04_test_guide.md)
6. [`docs/03_module_map.md`](./03_module_map.md)
