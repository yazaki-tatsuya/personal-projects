# Sprint 5 Patch 4: Orchestrator LLM Mapping Summary

## 1. 目的

- Sprint 5 Patch 4で、Orchestrator Agentに対するLLM応答マッピングの最小実装が完了したことを整理します。
- LLM raw textをそのまま成果物へ混ぜず、MapperでJSON parse / validate / normalizeする構成にしたことを明確化します。
- 失敗時は既存mock出力へfallbackする安全側の構成を維持していることを整理します。
- workflow全体のLLM化や他AgentのLLM化はまだ未実施であることを明記します。

## 2. Patch 4で完了したこと

### Task 1: Orchestrator Output Mapper追加

- `agents/orchestrator_output_mapper.py` を追加
- LLM raw textのJSON parse / validate / normalizeを実装
- `OrchestratorOutputMappingError` を追加
- Mapper単体テストを追加
- 外部API呼び出しなし

### Task 2: 接続前Diff Plan追加

- `docs/sprint5_patch4_task2_orchestrator_connection_diff_plan.md` を追加
- OrchestratorAgentへの接続方針、fallback方針、runtime情報、テスト観点を整理

### Task 3: OrchestratorAgentへMapper最小接続

- `agents/orchestrator_agent.py` にMapper接続を追加
- `mode="mock"` では既存挙動を維持
- `mode="llm"` の場合のみLLM応答を1回取得
- LLM成功 + Mapper成功時のみMapper結果を採用
- LLM失敗 / 空応答 / Mapper失敗時はmock fallback
- 自動テストでは実APIを呼ばない

### Task 4: Human Summary / Audit表示確認

- `stores/summary_generator.py` を最小拡張
- Usage / Finish reason 表示を追加
- Sanitized error 表示を調整
- Human Summary / Auditでruntime情報が判断できることを確認
- APIキー / prompt全文 / system_prompt全文 / raw_text全文が出ないことを確認

## 3. 現在できること

- Orchestrator Agentは、`mode="llm"` の場合にLLM応答を受け取り、MapperでAgent Output構造へ変換できる
- LLM応答が正常JSONであれば、`summary` や `outputs.task_breakdown` にLLM由来の内容を反映できる
- LLM失敗時やMapper失敗時は、既存mock出力へfallbackできる
- Human Summaryでruntime情報、fallback有無、usage、finish_reasonを確認できる
- Audit Logにもruntime情報が残る
- 自動テストでは実APIを呼ばずに検証できる

## 4. まだ実施していないこと

- workflow全体での実API呼び出し検証
- 実APIを使ったOrchestrator Agent経路のE2E確認
- Development AgentのLLM化
- QA AgentのLLM化
- Code Review AgentのLLM化
- 複数AgentのLLM連携
- Azure DevOps実接続
- 実Azure DevOps PR作成
- commit / push / merge
- Azure / SaaS / DB操作
- 本番操作

## 5. 安全制約

- 自動テストでは実APIを呼ばない
- 実API呼び出しは人間PMの明示承認後に限定する
- APIキーは `.env` またはローカル環境変数にのみ置く
- APIキー実値はドキュメント・ログ・成果物に残さない
- prompt全文 / system_prompt全文 / LLM raw text全文は保存しない
- LLM応答はMapperで検証してから採用する
- 少しでも不正・不完全であればmock fallbackする
- `orchestrator/workflow.py` の変更は慎重に扱う

## 6. Runtime / Summary / Auditで判断できる情報

Human Summary / Auditで確認できる情報：

- `agent_runtime_mode`
- `actual_execution_mode`
- `llm_provider`
- `llm_model`
- `llm_success`
- `fallback_used`
- `external_api_called`
- `usage`
- `finish_reason`
- `Sanitized error`

表示・保存しない情報：

- APIキー
- prompt全文
- system_prompt全文
- LLM raw text全文
- `.env` の中身
- 秘密情報

## 7. テスト結果

最新のテスト結果を以下に記載します。

```text
.venv\Scripts\python.exe -m pytest -q
68 passed
```

## 8. 次に進む場合の候補

### 候補A: 実APIを使ったOrchestrator Agent経路の手動スモークテスト

- `LLMClient.generate_text()` 単体ではなく、Orchestrator Agent経路で1回だけ確認する
- 人間PMの明示承認後に手動で実施
- workflow全体ではなく、Orchestrator Agent単体に限定する
- prompt / system_prompt / raw_text全文を保存しない
- 実行回数は1回のみ

### 候補B: Orchestrator Agent経路の手動スモークテスト手順書作成

- 先に手順書だけ作成する
- 実APIはまだ呼ばない
- Go / No-Go条件を整理する

### 候補C: fallback設計の微調整

- `fallback_to_mock` の扱いを厳密化するか検討
- ただし現時点では安全側にfallbackする挙動を維持

## 9. 推奨する次アクション

- すぐにworkflow全体のLLM化へ進まない
- 次は、実APIを使ったOrchestrator Agent経路の確認に進む前に、手順書を作成する
- 推奨次アクションは `Sprint 5 Patch 4 Task 6: Orchestrator Agent経路の手動LLMスモークテスト手順書作成`
- 実API呼び出しはその次の判断とする
