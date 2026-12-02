# Sprint 6: Workflow Development Agent Manual LLM Smoke Test Guide

## 1. 目的

- workflow経路でDevelopment Agentの実LLM呼び出しが安全に動作するかを確認するための手順を整理します。
- 実行は人間PMの明示承認後にのみ行います。
- workflow経路ではOrchestratorAgentとDevelopment Agentの両方がLLMを呼ぶ可能性があります。
- そのため、実API呼び出しは最大2回発生する可能性があります。
- TestRunnerのpytest subprocessではLLM関連環境変数を渡さない前提を維持します。
- APIキー、prompt全文、system_prompt全文、LLM raw text全文、LLM raw response本文を保存しないことを確認します。

## 2. 対象範囲

対象:

- workflow経路
- OrchestratorAgentのruntime確認
- Development Agentのruntime確認
- Human Summaryの `Orchestrator Agent実行情報`
- Human Summaryの `Development Agent実行情報`
- Audit Logの既存 `agent_executed` ログ確認
- TestRunner環境分離が維持されることの確認

対象外:

- QA AgentのLLM化
- Code Review AgentのLLM化
- 実コード修正のLLM化
- Azure DevOps実接続
- 実PR作成
- commit / push / merge
- 本番操作

## 3. 事前条件

- Sprint 5でOrchestratorAgentのworkflow LLM smokeが成功済みです。
- Sprint 6でDevelopment Agent単体LLM smokeが成功済みです。
- Sprint 6 Task 4でHuman SummaryにDevelopment Agent実行情報が表示されます。
- TestRunnerはpytest subprocessへ `OPENAI_API_KEY` / `AI_SCRUM_AGENT_MODE` を渡しません。
- 自動テストが実APIなしで通っています。
- `.env` にAPIキーを保存しません。
- APIキーは一時環境変数としてのみ設定します。
- 実行後は環境変数を削除します。

## 4. 実API呼び出し回数の考え方

- `AI_SCRUM_AGENT_MODE=llm` でworkflowを実行すると、OrchestratorAgentが実LLMを呼ぶ可能性があります。
- 同じworkflow内でDevelopment Agentも実LLMを呼ぶ可能性があります。
- したがって、workflow smokeでは最大2回の実API呼び出しが発生する可能性があります。
- QA Agent / Code Review Agent はまだLLM化していないため、今回の実API呼び出し対象ではありません。
- TestRunnerのpytest subprocessは環境分離されているため、pytest実行中に実APIが呼ばれない想定です。

## 5. 事前安全確認

APIキー実値は表示しないでください。

```powershell
python -c "import os; print('openai_api_key_configured=', bool(os.environ.get('OPENAI_API_KEY'))); print('agent_mode=', os.environ.get('AI_SCRUM_AGENT_MODE'))"
```

以下は禁止です。

```powershell
echo $env:OPENAI_API_KEY
Get-Content .env
```

## 6. 環境変数の一時設定

PowerShellでの一時設定例:

```powershell
$env:OPENAI_API_KEY="sk-..."
$env:AI_SCRUM_AGENT_MODE="llm"
```

- 実際のAPIキー値はドキュメント、ログ、チャット、成果物に貼りません。
- `.env` には保存しません。
- 共有端末では実行しません。

## 7. workflow実行例

workflow経路での実行コマンド例は以下です。

```powershell
python -m orchestrator.main --work-item-id 12345
```

approve入力が必要な場合:

- `approve` を選択します。
- 理由は短く安全な文言にします。
- 例: `sprint6 workflow development llm smoke`

補足:

- 実行は人間PMの明示承認後に最大1回だけ行います。
- 今回のTask 6では手順書作成のみを行い、実API呼び出し、workflow実行、実APIスモークテスト実施は行いません。

## 8. 確認する成果物

workflow実行後は、以下の成果物を確認します。

- `artifacts/<TASK_ID>/task_breakdown.agent_output.json`
- `artifacts/<TASK_ID>/implementation_plan.agent_output.json`
- `artifacts/<TASK_ID>/human_summary.md`
- `artifacts/<TASK_ID>/test_result.json`
- `logs/<TASK_ID>/audit_log.jsonl`

`TASK_ID` は実行時に表示された値を使用します。

## 9. Orchestrator Agent確認観点

`task_breakdown.agent_output.json` またはHuman Summaryから、以下を確認します。

- `runtime.agent_runtime_mode`
- `runtime.actual_execution_mode`
- `runtime.llm_success`
- `runtime.fallback_used`
- `runtime.external_api_called`
- `usage`
- `finish_reason`
- `evidence`

成功時の期待例:

- `actual_execution_mode == "llm"`
- `llm_success == true`
- `fallback_used == false`
- `external_api_called == true`
- `evidence` に `llm_mapped:sprint5_patch4` が含まれる

fallback時も安全側として扱えます。

- `actual_execution_mode == "mock_fallback"` の場合でも、安全制御が働いた結果として記録対象にできます。
- workflow全体が安全に継続または終了できていれば、次の改善判断材料として扱えます。

## 10. Development Agent確認観点

`implementation_plan.agent_output.json` またはHuman Summaryから、以下を確認します。

- `runtime.agent_runtime_mode`
- `runtime.actual_execution_mode`
- `runtime.llm_success`
- `runtime.fallback_used`
- `runtime.external_api_called`
- `usage`
- `finish_reason`
- `evidence`

成功時の期待例:

- `actual_execution_mode == "llm"`
- `llm_success == true`
- `fallback_used == false`
- `external_api_called == true`
- `evidence` に `development_llm_mapped:sprint6` が含まれる
- `outputs.implementation_plan` が既存構造を維持している

fallback時の期待例:

- `actual_execution_mode == "mock_fallback"`
- `fallback_used == true`
- `evidence` に `development_llm_fallback:sprint6` が含まれる
- workflow全体は安全に継続する

## 11. Human Summary確認観点

`human_summary.md` で以下を確認します。

- `Orchestrator Agent実行情報`
- `Development Agent実行情報`
- 両者が別セクションで表示されている
- Development Agentの `actual_execution_mode`, `llm_success`, `fallback_used`, `external_api_called`, `usage`, `finish_reason` が確認できる
- APIキー、prompt全文、system_prompt全文、LLM raw text全文が出ていない

## 12. TestRunner確認観点

`test_result.json` で以下を確認します。

- `pytest -q` が成功している
- TestRunner実行時にLLM関連環境変数がsubprocessに渡らない設計が維持されている
- `tests/test_llm_client.py` などが環境変数影響で失敗しない
- 実API確認後も、環境変数削除後の通常pytestが通る

## 13. Audit Log確認観点

`logs/<TASK_ID>/audit_log.jsonl` で以下を確認します。

- OrchestratorAgentの `agent_executed` ログにruntime/evidenceが残る
- DevelopmentAgentの `agent_executed` ログにruntime/evidenceが残る
- 保存方式は既存のまま
- APIキー、prompt全文、system_prompt全文、LLM raw text全文は残さない

## 14. 実行後の片付け

```powershell
Remove-Item Env:OPENAI_API_KEY -ErrorAction SilentlyContinue
Remove-Item Env:AI_SCRUM_AGENT_MODE -ErrorAction SilentlyContinue
```

削除確認:

```powershell
python -c "import os; print('openai_api_key_configured=', bool(os.environ.get('OPENAI_API_KEY'))); print('agent_mode=', os.environ.get('AI_SCRUM_AGENT_MODE'))"
```

期待値:

```text
openai_api_key_configured= False
agent_mode= None
```

## 15. Go / No-Go条件

Go条件:

- APIキーを一時環境変数で設定できている
- `.env` に保存していない
- 実API呼び出しが最大2回発生する可能性を理解している
- 自動テストが事前に通っている
- 出力確認項目が明確
- 実行後の環境変数削除手順を理解している

No-Go条件:

- APIキー実値をチャットやドキュメントに貼っている
- `.env` にAPIキーを保存しようとしている
- 自動テストが失敗している
- 複数回workflow smokeを実行しようとしている
- QA Agent / Code Review Agentも同時にLLM化しようとしている
- prompt全文やraw text全文をログ出力しようとしている

## 16. 記録する結果

実行後に記録してよい:

- 実行日時
- TASK_ID
- 実行対象
- Orchestrator Agent runtime安全メタ情報
- Development Agent runtime安全メタ情報
- evidence
- usage
- finish_reason
- fallback有無
- test_result status
- 短いsummary preview

記録してはいけない:

- APIキー
- `.env` 内容
- prompt全文
- system_prompt全文
- LLM raw text全文
- LLM raw response本文
- 秘密情報

## 17. 今回のTask 6で実施しないこと

- 実API呼び出し
- workflow実行
- Python実装変更
- `.env` 変更
- 実API結果記録
- QA AgentのLLM化
- Code Review AgentのLLM化
- 実PR作成
- commit / push / merge

## 18. 次アクション候補

- 人間PMが手順書を確認する
- 問題なければworkflow経路のDevelopment Agent LLM smokeを最大1回実行する
- 実行後、結果を別ドキュメントに安全に記録する
- workflow smoke成功後にSprint 6 Completion Summaryへ進むか、QA/Code Review AgentのLLM化設計へ進むか判断する
