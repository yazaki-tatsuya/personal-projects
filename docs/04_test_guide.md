# テストガイド

## 現在のpytest一覧

- [`tests/test_task_id.py`](../tests/test_task_id.py)
- [`tests/test_task_builder.py`](../tests/test_task_builder.py)
- [`tests/test_policy_checker.py`](../tests/test_policy_checker.py)
- [`tests/test_code_modifier.py`](../tests/test_code_modifier.py)
- [`tests/test_pr_draft_generator.py`](../tests/test_pr_draft_generator.py)
- [`tests/test_workflow_sprint2.py`](../tests/test_workflow_sprint2.py)

## 各テストが何を保証しているか

### [`tests/test_task_id.py`](../tests/test_task_id.py)

- Task ID 採番ルールが壊れていないことを保証
- artifacts 配下の採番が継続可能であることを確認

### [`tests/test_task_builder.py`](../tests/test_task_builder.py)

- Work Item から Task JSON が期待どおり構築されることを保証
- 後続 Agent が読む前提フォーマットの維持を確認

### [`tests/test_policy_checker.py`](../tests/test_policy_checker.py)

- 実装着手に承認が必要であることを保証
- 承認時に許可される操作、禁止される操作が保持されていることを確認

### [`tests/test_code_modifier.py`](../tests/test_code_modifier.py)

- [`CodeModifier.apply()`](../tools/code_modifier.py:26) が [`sample_app/logging_utils.py`](../sample_app/logging_utils.py) を期待形式に更新できることを保証
- before / after snapshot が保存されることを確認
- 出力されるログフォーマットが `yyyy-MM-dd HH:mm:ss [LEVEL] message` に合うことを確認

### [`tests/test_pr_draft_generator.py`](../tests/test_pr_draft_generator.py)

- [`pr_draft.md`](../artifacts) が必要セクションを含めて生成されることを保証
- 未実施事項や PM 確認事項が欠落しないことを確認

### [`tests/test_workflow_sprint2.py`](../tests/test_workflow_sprint2.py)

- approve 時のみコード修正フローが動くことを保証
- reject / request_changes / deferred ではコード修正フローに進まないことを保証
- [`git_diff.patch`](../artifacts) が unified diff または git diff として読めることを確認
- commit / push / merge の禁止をソース上で確認

## どのテストが壊れたら何を疑うべきか

| テスト | 疑うべき箇所 |
|---|---|
| [`tests/test_task_id.py`](../tests/test_task_id.py) | [`orchestrator/task_id.py`](../orchestrator/task_id.py) の採番規則、既存ディレクトリ走査 |
| [`tests/test_task_builder.py`](../tests/test_task_builder.py) | [`orchestrator/task_builder.py`](../orchestrator/task_builder.py) の Task JSON 生成仕様 |
| [`tests/test_policy_checker.py`](../tests/test_policy_checker.py) | [`tools/policy_checker.py`](../tools/policy_checker.py) の承認条件・禁止操作定義 |
| [`tests/test_code_modifier.py`](../tests/test_code_modifier.py) | [`tools/code_modifier.py`](../tools/code_modifier.py) の修正内容、snapshot 保存処理 |
| [`tests/test_pr_draft_generator.py`](../tests/test_pr_draft_generator.py) | [`tools/pr_draft_generator.py`](../tools/pr_draft_generator.py) のMarkdown構造 |
| [`tests/test_workflow_sprint2.py`](../tests/test_workflow_sprint2.py) | [`orchestrator/workflow.py`](../orchestrator/workflow.py) の条件分岐、成果物出力、監査ログ連携 |

## Sprint 2で追加されたテストの意味

Sprint 2で追加されたテストは、単体の文字列生成ではなく、「承認された時だけローカル変更が行われる」という運用ルールを守るための回帰防止です。

特に [`tests/test_workflow_sprint2.py`](../tests/test_workflow_sprint2.py) は、PM承認がワークフロー制御の境界になっていることを示す重要テストです。
