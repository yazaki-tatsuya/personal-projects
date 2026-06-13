# Sprint 5: Completion Summary

## 1. 目的

- Sprint 5全体の到達点を整理する
- 実LLM接続を安全に進めるための準備、実装、手動確認、結果記録を総括する
- `LLMClient.generate_text()` 単体、`OrchestratorAgent` 単体、`orchestrator/workflow.py` 経路の順に段階的に実API確認したことを整理する
- workflow経路でOrchestratorAgentが実LLMを呼び、Mapper経由でLLM由来Outputを採用できたことを整理する
- まだDevelopment / QA / Code Review AgentはLLM化していないことを明確にする
- まだAzure DevOps実接続、実Azure DevOps PR作成、commit / push / mergeは行っていないことを明確にする

## 2. Sprint 5の全体像

Sprint 5では、実LLM接続を一気にworkflow全体へ広げるのではなく、安全制約を確認しながら段階的に確認範囲を広げた。

1. 実LLM接続前の `.env` / `.gitignore` / 安全確認
2. `LLMClient.generate_text()` の最小実API接続
3. LLMClient単体の手動スモークテスト
4. OrchestratorAgentでLLM応答を扱うためのMapper設計
5. Orchestrator Output Mapper追加
6. OrchestratorAgentへのMapper接続
7. Human Summary / Auditへのruntime情報表示
8. OrchestratorAgent単体の手動LLMスモークテスト
9. Evidence表現整理
10. workflow経路の手動LLMスモークテスト手順書作成
11. workflow経路の手動LLMスモークテスト実行
12. TestRunner環境分離設計・実装・修正
13. TestRunner環境分離後のworkflow LLM smoke成功記録

## 3. 主な完了事項

### 3.1 LLMClientの実API最小接続

- `LLMClient.generate_text()` が `mode="llm"` かつ `OPENAI_API_KEY` 設定時のみOpenAI SDKを呼ぶ
- API未設定時は実APIを呼ばず `success=False`
- 例外は外へ投げず `LLMResponse(success=False, error=...)`
- raw_responseには安全なメタ情報のみ格納
- APIキー / prompt全文 / system_prompt全文は保存しない

### 3.2 実LLM接続前の安全準備

- `.env` は `.gitignore` 対象
- `.env.example` は実キーなし
- `tools/env_safety_checker.py` により接続前安全状態を確認できる
- `safe_to_attempt_llm_connection` を厳格化済み

### 3.3 Orchestrator Output Mapper

- `agents/orchestrator_output_mapper.py` を追加
- LLM raw textをJSON parse / validate / normalize
- 不正・不完全な出力は例外化し、fallback可能
- LLM自然文をそのまま主要成果物へ混ぜ込まない構成

### 3.4 OrchestratorAgentへのMapper接続

- `mode="mock"` では既存挙動維持
- `mode="llm"` の場合のみLLM応答を取得
- LLM成功 + Mapper成功時のみLLM由来Outputを採用
- LLM失敗 / 空応答 / Mapper失敗時はmock fallback
- runtime / evidenceで実行状態を判断可能

### 3.5 Human Summary / Audit表示

- Human SummaryにOrchestrator Agent実行情報を表示
- Runtime mode / Actual execution mode / Provider / Model / LLM success / fallback_used / external_api_called を確認可能
- Usage / Finish reasonも安全な範囲で表示
- Sanitized errorを表示
- APIキー / prompt全文 / system_prompt全文 / raw_text全文は表示しない

### 3.6 Evidence表現整理

- LLM成功時に `local_mock:sprint1_5` が残らないよう修正
- LLM成功時は `llm_mapped:sprint5_patch4` を付与
- fallback時は `llm_fallback:sprint5_patch4` を付与
- mock実行時は既存mock evidenceを維持

### 3.7 workflow経路のLLM smoke成功

- workflow経路でOrchestratorAgentが実LLMを呼べることを確認
- LLM成功、Mapper成功、fallbackなしを確認
- `task_breakdown.agent_output.json` にruntime/evidenceが保存されることを確認
- Human Summaryにruntime情報が表示されることを確認
- approve分岐後の成果物生成を確認

### 3.8 TestRunner環境分離

- workflow本体は `AI_SCRUM_AGENT_MODE=llm` で動かす
- TestRunnerが起動するpytest subprocessには `AI_SCRUM_AGENT_MODE` と `OPENAI_API_KEY` を渡さない
- 親プロセスの環境変数は変更しない
- workflow本体のLLM実行とworkflow内pytestの安定性を両立
- TestRunner環境分離後、workflow内pytestが `68 passed` となることを確認

## 4. 手動実API確認済みの範囲

### 確認済み

- `LLMClient.generate_text()` 単体
- `OrchestratorAgent` 単体
- Evidence更新後の `OrchestratorAgent` 単体
- `orchestrator/workflow.py` 経路でのOrchestratorAgent実LLM呼び出し
- TestRunner環境分離後のworkflow LLM smoke

### 未確認

- Development Agentの実LLM呼び出し
- QA Agentの実LLM呼び出し
- Code Review Agentの実LLM呼び出し
- 複数Agentが同一workflowで実APIを呼ぶ構成
- Azure DevOps実接続
- 実Azure DevOps PR作成
- 本番環境での実行

## 5. 最新のworkflow LLM smoke結果

以下を安全な範囲で記録する。

```text
command:
python -m orchestrator.main --work-item-id 12345

approval:
approve

approval reason:
sprint5 patch5.4 retest after env deletion isolation

Task ID:
TASK-20260613-003

runtime.agent_runtime_mode=llm
runtime.actual_execution_mode=llm
runtime.llm_provider=openai
runtime.llm_model=gpt-4.1-mini
runtime.llm_success=True
runtime.llm_error=None
runtime.fallback_used=False
runtime.external_api_called=True
runtime.usage.prompt_tokens=498
runtime.usage.completion_tokens=707
runtime.usage.total_tokens=1205
runtime.finish_reason=stop

evidence:
- work_item:12345
- acceptance_criteria:3
- llm_mapped:sprint5_patch4
- llm_provider:openai
- llm_model:gpt-4.1-mini
- llm_mode:llm

test_result:
68 passed in 1.01s
```

- APIキー実値は記録していない
- prompt全文は記録していない
- system_prompt全文は記録していない
- LLM raw text全文は記録していない

## 6. 最新テスト結果

```text
.venv\Scripts\python.exe -m pytest -q
68 passed
```

Patch 5.4結果記録時点では以下を確認済みです。

```text
68 passed in 0.88s
```

## 7. 安全制約

- 実API呼び出しは人間PMの明示承認後に限定
- 自動テストでは実APIを呼ばない
- workflow内pytest subprocessには `AI_SCRUM_AGENT_MODE` / `OPENAI_API_KEY` を渡さない
- APIキー実値はドキュメント・ログ・成果物に残さない
- prompt全文 / system_prompt全文 / LLM raw text全文は保存しない
- LLM応答はMapperで検証してから採用する
- 不正・不完全なLLM応答はfallbackする
- `commit` / `push` / `merge` / 実Azure DevOps PR作成はしない
- Azure / SaaS / DB / 本番操作はしない

## 8. まだ実施していないこと

- Development AgentのLLM化
- QA AgentのLLM化
- Code Review AgentのLLM化
- 複数Agentの実API呼び出し
- LLMによる実コード修正案の直接採用
- Azure DevOps実接続
- 実Azure DevOps PR作成
- commit / push / merge
- Azure / SaaS / DB操作
- 本番操作

## 9. 成果物・ドキュメント一覧

Sprint 5で追加・更新した主要ドキュメントは以下。

- `docs/sprint5_local_env_setup.md`
- `docs/sprint5_manual_llm_smoke_test.md`
- `docs/sprint5_manual_llm_smoke_test_result.md`
- `docs/sprint5_orchestrator_llm_output_mapping_design.md`
- `docs/sprint5_patch4_minimum_implementation_task_breakdown.md`
- `docs/sprint5_patch4_orchestrator_llm_mapping_summary.md`
- `docs/sprint5_orchestrator_agent_manual_llm_smoke_test.md`
- `docs/sprint5_orchestrator_agent_manual_llm_smoke_test_result.md`
- `docs/sprint5_orchestrator_agent_manual_llm_smoke_test_result_after_evidence_update.md`
- `docs/sprint5_patch4_completion_summary.md`
- `docs/sprint5_workflow_manual_llm_smoke_test_guide.md`
- `docs/sprint5_workflow_manual_llm_smoke_test_result.md`
- `docs/sprint5_patch5_2_test_runner_env_isolation_design.md`
- `docs/sprint5_patch5_4_workflow_llm_smoke_test_result_after_env_isolation.md`
- `docs/sprint5_completion_summary.md`

## 10. Sprint 5の総合判定

```text
Sprint 5総合判定: 完了扱いOK

理由:
- LLMClient単体の実API接続に成功
- OrchestratorAgent単体の実API接続に成功
- OrchestratorAgentのLLM応答をMapperでAgent Outputへ安全に変換できた
- workflow経路でOrchestratorAgentの実API呼び出しに成功
- Human Summary / Auditでruntime情報を確認できた
- TestRunner環境分離によりworkflow内pytestもpassした
- APIキーやprompt全文、LLM raw text全文を成果物に残さない制約を維持
```

## 11. 次に進む場合の候補

### 候補A: Sprint 6でDevelopment AgentのLLM化設計

- すぐ実装せず、まず設計から入る
- 実コード修正にLLM自然文を直接混ぜ込まない
- LLM出力を安全な構造へMapper変換する
- fallback可能にする
- 既存のローカルコード修正フローを壊さない

### 候補B: fallback_to_mockの意味づけ整理

- 現状は安全側fallbackが中心
- `fallback_to_mock=false` の意味がやや曖昧
- 別Patchで整理可能

### 候補C: Sprint 5成果物の理解用資料作成

- ユーザー理解用のPowerPointや鳥瞰図を作成する
- Sprint 4版との差分比較に使える形にする
- OrchestratorAgent / Mapper / Runtime / TestRunner環境分離の関係を図解する

## 12. 推奨する次アクション

- Sprint 5はここで完了扱いにできる
- 次はすぐSprint 6実装に進むより、まずSprint 5の理解資料を作るか、Sprint 6設計に入るかを人間PMが判断する
- 技術的には、次の自然な候補は `Sprint 6: Development Agent LLM Output Mapping Design`
- ただし、理解・説明用にはSprint 5版のPowerPoint作成も有用
