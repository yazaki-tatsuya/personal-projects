# AI Scrum Team PoC

## 概要

このPoCは、AIスクラムチームの最小実行フローをローカル環境で検証するためのものです。Sprint 1では、Work Itemの読み込みから、タスク生成、モックAgentによる分析、Policy判定、人間承認、監査ログ保存、サマリ生成までをローカルファイルだけで完結させます。

## Sprint 1でやること

- ローカルの[`examples/sample_work_item.json`](examples/sample_work_item.json)を読み込む
- [`TASK-YYYYMMDD-001`](orchestrator/task_id.py)形式のTask IDを採番する
- [`task.json`](artifacts)を生成する
- モックのオーケストレーターAgentでタスク分解を行う
- モックの開発Agentで実装方針案を生成する
- Policy Checkerで承認必須判定を行う
- CLIで人間PMの承認入力を受け付ける
- 監査ログと承認ログをローカル保存する
- 人間向けMarkdownサマリを生成する

## Sprint 1でやらないこと

- コード修正
- Git branch作成
- commit
- Pull Request作成
- Azure DevOps実接続
- Azureリソース操作
- DBやSaaSへの接続

## セットアップ

1. Python 3.10以上を用意する
2. 依存関係をインストールする

```bash
pip install -r requirements.txt
```

## 実行方法

```bash
python -m orchestrator.main --work-item-id 12345
```

Sprint 1では[`--work-item-id`](orchestrator/main.py:14)を受け取りますが、実際の読み込み元は[`examples/sample_work_item.json`](examples/sample_work_item.json)です。

## 出力される成果物

実行後、[`artifacts/{task_id}/`](artifacts)に以下が出力されます。

- [`work_item_snapshot.json`](artifacts)
- [`task.json`](artifacts)
- [`task_breakdown.agent_output.json`](artifacts)
- [`implementation_plan.agent_output.json`](artifacts)
- [`policy_result.json`](artifacts)
- [`approval_log.json`](artifacts)
- [`human_summary.md`](artifacts)

また、[`logs/{task_id}/audit_log.jsonl`](logs)に監査ログが保存されます。

## ディレクトリ構成

主要構成は以下です。

- [`orchestrator/`](orchestrator)
- [`agents/`](agents)
- [`tools/`](tools)
- [`stores/`](stores)
- [`schemas/`](schemas)
- [`config/`](config)
- [`examples/`](examples)
- [`docs/`](docs)
- [`logs/`](logs)
- [`artifacts/`](artifacts)
- [`tests/`](tests)

## Sprint 2で追加予定

- 実LLM連携への差し替え
- Azure DevOps連携
- コード修正フローの実装
- Git/PR連携
- Policyの高度化
