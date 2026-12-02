# Sprint 6: Development Agent Manual LLM Smoke Test Guide

## 1. 目的

- Development Agent単体で、実LLM接続が安全に動作するかを人間PMが手動で確認するための手順です。
- 実行は人間PMの明示承認後に最大1回だけ行います。
- 自動テストや通常workflowでは実APIを呼びません。
- LLM成功 + Mapper成功時のみLLM由来Outputを採用することを確認します。
- 失敗時はmock fallbackすることを確認します。
- APIキー、prompt全文、system_prompt全文、LLM raw text全文を保存しないことを確認します。

## 2. 対象範囲

対象:

- Development Agent単体
- `AgentRuntime(mode="llm")`
- `map_development_llm_output(...)` 経由のLLM Output採用
- runtime / evidence の確認
- Human Summaryは今回の単体手順では必須ではなく、必要なら別途workflow経路で確認します

対象外:

- workflow全体の実API確認
- OrchestratorAgentの再スモーク
- QA AgentのLLM化
- Code Review AgentのLLM化
- 実コード修正のLLM化
- Azure DevOps実接続
- 実PR作成
- commit / push / merge

補足:

- Human Summaryは今回のDevelopment Agent単体手順では必須ではありません。
- Human Summaryが必要な場合は、別途workflow経路で確認します。

## 3. 事前条件

- Sprint 6 Task 3が完了していること
- Sprint 6 Task 4が完了していること
- 自動テストが実APIなしで通っていること
- `.env` にAPIキーを保存しないこと
- APIキーは一時的な環境変数としてのみ設定すること
- 実行後は環境変数を削除すること
- 実行回数は最大1回にすること

## 4. 事前安全確認

APIキー実値は表示しないでください。

```powershell id="xs85gt"
python -c "import os; print('openai_api_key_configured=', bool(os.environ.get('OPENAI_API_KEY'))); print('agent_mode=', os.environ.get('AI_SCRUM_AGENT_MODE'))"
```

以下は禁止です。

```powershell id="qyi83a"
echo $env:OPENAI_API_KEY
Get-Content .env
```

## 5. 環境変数の一時設定

PowerShellでの一時設定例:

```powershell id="9x1zvz"
$env:OPENAI_API_KEY="sk-..."
$env:AI_SCRUM_AGENT_MODE="llm"
```

- 実際のAPIキー値はドキュメント、ログ、チャット、成果物に貼らないでください。
- `.env` には保存しないでください。
- 共有端末では実行しないでください。

## 6. Development Agent単体スモーク実行例

Development Agent単体で、`create_agent_runtime_from_config()` と `DevelopmentAgent(runtime=runtime)` を使って最小限の手動確認を行います。

- 実行は人間PMの明示承認後に最大1回だけにしてください。
- workflow経路ではなく、Development Agent単体に限定してください。
- prompt全文、system_prompt全文、raw_text全文、LLM raw response本文は表示しないでください。

既存実装のシグネチャは `agent.execute(task, work_item)` です。`task` は `build_task(...)` で組み立てます。以下は安全なメタ情報のみを表示する最小例です。

```powershell id="manual-dev-agent-smoke"
python -c "import json; from agents.agent_runtime import create_agent_runtime_from_config; from agents.development_agent import DevelopmentAgent; from orchestrator.task_builder import build_task; work_item = {'id': 999001, 'type': 'Product Backlog Item', 'title': 'Manual Development Agent LLM smoke test', 'description': 'Verify Development Agent single-call LLM connection and safe fallback behavior only.', 'state': 'New', 'tags': ['manual-smoke', 'sprint6'], 'area_path': 'AI Scrum Team', 'iteration_path': 'Sprint 6', 'acceptance_criteria': ['LLM success + mapper success adopts mapped output', 'Failure or mapping issue falls back to mock output', 'Only safe runtime/evidence metadata is printed']}; task = build_task(work_item, 'MANUAL-DEV-LLM-SMOKE-001', created_by='human-pm'); runtime = create_agent_runtime_from_config(); agent = DevelopmentAgent(runtime=runtime); result = agent.execute(task, work_item); outputs = result.get('outputs', {}); plan = outputs.get('implementation_plan', {}); print('status=', result.get('status')); print('summary=', result.get('summary')); print('outputs_keys=', list(outputs.keys())); print('implementation_plan_keys=', list(plan.keys()) if isinstance(plan, dict) else []); print('runtime=', result.get('runtime')); print('evidence=', result.get('evidence'))"
```

出力してよい情報の例:

```text id="u538qu"
status
summary
outputs_keys
implementation_plan_keys
runtime
evidence
```

以下は出力しないでください。

- APIキー
- prompt全文
- system_prompt全文
- raw_text全文
- LLM raw response本文

## 7. 成功時の確認観点

- `status == completed`
- `runtime.agent_runtime_mode == llm`
- `runtime.actual_execution_mode == llm`
- `runtime.llm_success == True`
- `runtime.fallback_used == False`
- `runtime.external_api_called == True`
- `usage.total_tokens` が確認できる
- `finish_reason` が確認できる
- `evidence` に `development_llm_mapped:sprint6` が含まれる
- `outputs.implementation_plan` が存在する
- `target_file_candidates`, `modification_policy`, `non_goals`, `test_strategy`, `risks`, `pm_confirmations`, `next_action` が確認できる
- APIキー / prompt全文 / system_prompt全文 / raw_text全文が出力されていない

## 8. fallback時の確認観点

- `status == completed`
- `runtime.agent_runtime_mode == llm`
- `runtime.actual_execution_mode == mock_fallback`
- `runtime.fallback_used == True`
- `evidence` に `development_llm_fallback:sprint6` が含まれる
- 既存mock output構造が維持される
- `llm_error` は短いSanitized errorである
- LLM raw text全文は出力されていない

## 9. Human Summary / Audit確認について

- Development Agent単体スモークではHuman Summaryは必須ではありません。
- workflow経路で実行する場合は、Human Summaryの `Development Agent実行情報` セクションで確認できます。
- Audit Logは既存方式でDevelopment Agent Outputのruntime/evidenceが残ります。
- ただしTask 5ではworkflow実API確認は実施しません。

## 10. 実行後の片付け

```powershell id="otgsne"
Remove-Item Env:OPENAI_API_KEY -ErrorAction SilentlyContinue
Remove-Item Env:AI_SCRUM_AGENT_MODE -ErrorAction SilentlyContinue
```

その後の確認コマンド:

```powershell id="hbetgg"
python -c "import os; print('openai_api_key_configured=', bool(os.environ.get('OPENAI_API_KEY'))); print('agent_mode=', os.environ.get('AI_SCRUM_AGENT_MODE'))"
```

## 11. Go / No-Go条件

Go条件:

- APIキーを一時環境変数で設定できている
- `.env` に保存していない
- 自動テストが事前に通っている
- 実行回数を最大1回に限定できる
- 出力確認項目が明確
- 実行後の環境変数削除手順を理解している

No-Go条件:

- APIキー実値をチャットやドキュメントに貼っている
- `.env` にAPIキーを保存しようとしている
- 自動テストが失敗している
- workflow全体でいきなり実API確認しようとしている
- 複数Agentを同時にLLM実行しようとしている
- prompt全文やraw text全文をログ出力しようとしている

## 12. 記録する結果

実行後に記録してよい情報:

- 実行日時
- 実行対象
- agent名
- status
- runtimeの安全メタ情報
- evidence
- usage
- finish_reason
- fallback有無
- 短いtext preview

記録してはいけない情報:

- APIキー
- `.env` 内容
- prompt全文
- system_prompt全文
- LLM raw text全文
- LLM raw response本文
- 秘密情報

## 13. 次アクション候補

- 人間PMが手順書を確認する
- 問題なければDevelopment Agent単体の手動LLMスモークを最大1回実行する
- 成功またはfallback結果を別ドキュメントに安全に記録する
- その後、必要に応じてworkflow経路でDevelopment AgentのLLM呼び出しを確認する手順書へ進む
