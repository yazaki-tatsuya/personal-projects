# 実行手順ガイド

## セットアップ手順

1. Python 3.10 以上を用意する
2. 仮想環境を有効化する
3. [`requirements.txt`](../requirements.txt) から依存関係をインストールする

```bash
pip install -r requirements.txt
```

## pytest実行方法

以下を実行すると、[`tests/`](../tests) 配下の pytest が実行されます。

```bash
python -m pytest -q
```

対象には、Task ID、Policy Checker、Task Builder、コード修正、PR Draft、Sprint 2 ワークフローが含まれます。

## E2E実行方法

対話式で実行する場合:

```bash
python -m orchestrator.main --work-item-id 12345
```

実装上、[`--work-item-id`](../orchestrator/main.py:11) は受け取りますが、入力元は常に [`examples/sample_work_item.json`](../examples/sample_work_item.json) です。

実行中に [`tools/approval_manager.py`](../tools/approval_manager.py) から以下の選択肢が表示されます。

- `approve`
- `reject`
- `request_changes`
- `deferred`

## approve / reject / request_changes / deferred の違い

### approve

- [`_execute_code_change_flow()`](../orchestrator/workflow.py:198) が実行される
- [`code_change_plan.json`](../artifacts)、[`modified_files.json`](../artifacts)、[`before_logging_utils.py`](../artifacts)、[`after_logging_utils.py`](../artifacts)、[`git_diff.patch`](../artifacts)、[`pr_draft.md`](../artifacts) が生成される
- [`human_summary.md`](../artifacts) にコード修正結果が記載される

### reject

- コード修正フローには進まない
- [`audit_log.jsonl`](../logs) に `code_change_skipped` が残る
- PM が現時点で実装に進めないと判断したケース

### request_changes

- コード修正フローには進まない
- 実装方針や前提整理のやり直しが必要なケースを表す

### deferred

- コード修正フローには進まない
- 実施タイミング保留、情報待ち、後続判断待ちのケースを表す

## 実行後に見るべき成果物

まずは以下の順番で見ると全体を理解しやすいです。

1. [`human_summary.md`](../artifacts)
2. [`pr_draft.md`](../artifacts)
3. [`git_diff.patch`](../artifacts)
4. [`approval_log.json`](../artifacts)
5. [`policy_result.json`](../artifacts)
6. [`logs/{task_id}/audit_log.jsonl`](../logs)

approve の場合は、差分実体として [`before_logging_utils.py`](../artifacts) と [`after_logging_utils.py`](../artifacts) も確認すると理解が早いです。
