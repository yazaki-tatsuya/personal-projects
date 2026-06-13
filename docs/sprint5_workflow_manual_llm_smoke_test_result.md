# Sprint 5 Patch 5.1: Workflow Manual LLM Smoke Test Result

## 1. 目的

- workflow経路での手動LLMスモークテスト結果を記録する
- OrchestratorAgentの実API呼び出し、LLM応答Mapper変換、LLM由来Output採用が成功したことを記録する
- workflow内pytestはfailedだったが、環境変数削除後の通常pytestはpassしたことを記録する
- 今回の結果を、成功点と改善候補に分けて整理する
- APIキー、prompt全文、system_prompt全文、LLM raw text全文を含めない

## 2. 実施範囲

今回確認した範囲：

- `orchestrator/workflow.py` 経路
- `AI_SCRUM_AGENT_MODE=llm`
- OrchestratorAgent経路での実API呼び出し
- LLM応答のMapper変換
- `approve` 分岐
- 後続成果物生成
- Human Summary / Audit / Review系成果物生成
- workflow内pytest実行

今回確認していない範囲：

- Development AgentのLLM化
- QA AgentのLLM化
- Code Review AgentのLLM化
- 複数Agentの実API呼び出し
- Azure DevOps実接続
- 実Azure DevOps PR作成
- commit / push / merge
- Azure / SaaS / DB操作
- 本番操作

## 3. 実行コマンドと承認

- 実行コマンド: `python -m orchestrator.main --work-item-id 12345`
- 承認入力: `approve`
- 判断理由: `sprint5 test`
- Task ID: `TASK-20260613-001`
- Artifacts: `artifacts/TASK-20260613-001`
- Audit Log: `logs/TASK-20260613-001/audit_log.jsonl`

## 4. OrchestratorAgent runtime結果

| 項目 | 値 |
| --- | --- |
| agent_runtime_mode | `llm` |
| actual_execution_mode | `llm` |
| llm_provider | `openai` |
| llm_model | `gpt-4.1-mini` |
| llm_success | `True` |
| llm_error | `None` |
| fallback_used | `False` |
| external_api_called | `True` |
| prompt_tokens | `498` |
| completion_tokens | `697` |
| total_tokens | `1195` |
| finish_reason | `stop` |

## 5. Evidence結果

- `work_item:12345`
- `acceptance_criteria:3`
- `llm_mapped:sprint5_patch4`
- `llm_provider:openai`
- `llm_model:gpt-4.1-mini`
- `llm_mode:llm`

- `local_mock:sprint1_5` は含まれていない
- `llm_mapped:sprint5_patch4` により、LLM由来OutputがMapperを通って採用されたことが分かる
- runtimeとevidenceの意味が揃っている

## 6. Human Summary / Audit確認結果

- Human SummaryでOrchestrator Agent実行情報が確認できた
- Runtime mode / Actual execution mode / Provider / Model / LLM success / fallback_used / external_api_called が確認できた
- Usage / Finish reason が安全なメタ情報として確認できた
- Audit Logにもruntime情報が残る
- APIキー、prompt全文、system_prompt全文、LLM raw text全文は確認対象成果物に含まれていない

## 7. workflow内pytest結果

workflow内で生成された `test_result.json` は failed でした。

失敗内容：

```text
FAILED tests/test_llm_client.py::test_create_agent_runtime_from_config_returns_agent_runtime

assert runtime.mode == "mock"
E AssertionError: assert 'llm' == 'mock'
```

推定理由：

- workflow実行時に `AI_SCRUM_AGENT_MODE=llm` を設定していた
- workflow内の TestRunner がpytestを実行した
- pytest実行時にも親プロセスの `AI_SCRUM_AGENT_MODE=llm` が継承された
- その結果、mock前提のテストがllmモードで動き、失敗した

## 8. 環境変数削除後の再確認

実行コマンド：

```powershell
Remove-Item Env:OPENAI_API_KEY -ErrorAction SilentlyContinue
Remove-Item Env:AI_SCRUM_AGENT_MODE -ErrorAction SilentlyContinue
.venv\Scripts\python.exe -m pytest -q
git status --short
```

結果：

```text
68 passed in 0.88s
git status --short: 出力なし
```

解釈：

- コード本体が壊れたわけではない
- workflow内pytest失敗は、LLM smoke用環境変数の影響と考えられる
- 通常状態に戻せば全テストはpassする

## 9. 総合判定

```text
OrchestratorAgentのworkflow経路実API呼び出し: 成功
LLM成功: True
Mapper成功: True
fallback: なし
Evidence表現: 期待どおり
Human Summary / Audit反映: 成功
approve分岐後の成果物生成: 実施済み
workflow内test_result.json: failed
環境変数削除後のpytest: 68 passed
総合判定: workflow LLM smokeは条件付き成功。pytest環境変数継承は改善候補。
```

## 10. 安全確認結果

- APIキー実値は表示・記録していない
- `.env` の中身は表示・記録していない
- prompt全文は記録していない
- system_prompt全文は記録していない
- LLM raw text全文は記録していない
- 実Azure DevOps PR作成は行っていない
- commit / push / merge は行っていない
- Azure / SaaS / DB / 本番操作は行っていない

## 11. 改善候補

### 候補A: TestRunner実行時の環境変数分離

### 候補B: テスト側の前提整理

- `test_create_agent_runtime_from_config_returns_agent_runtime` が環境変数の影響を受ける前提になっている
- テスト側で `monkeypatch.delenv("AI_SCRUM_AGENT_MODE", raising=False)` などを使い、mock前提を明確化する案もある
- ただし、workflow内pytestの安定性を考えるとTestRunner側の分離も検討価値がある

### 候補C: workflow LLM smoke専用の実行モード整理

- OrchestratorAgentだけllm
- TestRunnerはmock環境
- 後続Agentは既存mock
- この分離を明示的に扱うか、次Patch以降で検討する

## 12. 推奨する次アクション

- まずは今回の結果をSprint 5 Patch 5.1として記録し、実装修正には進まない
- 次は `Sprint 5 Patch 5.2: TestRunner実行時の環境変数分離設計` を作成する
- 設計後、最小実装に進むか判断する
- 実API再実行は、TestRunner環境分離後に再度人間PMが明示判断する
