# Sprint 5 Patch 4 Task 2: Orchestrator Connection Diff Plan

## 1. 目的

- `orchestrator_output_mapper.py` を `OrchestratorAgent` に接続する前の差分案を整理します。
- 実装前に変更箇所、変更しない箇所、fallback方針、テスト観点を固定します。
- `orchestrator/workflow.py` は原則変更しない前提を維持します。
- 今回は実装ではなく差分案整理のみを行います。

## 2. 現在の到達点

- `LLMClient.generate_text()` 単体の実APIスモークテストは成功済みです。
- `orchestrator_output_mapper.py` は単体で追加済みです。
- Mapper単体テストは成功済みです。
- `OrchestratorAgent` 本体にはまだ接続していません。
- workflow全体からの実API呼び出しはまだ未実施です。
- Development / QA / Code Review AgentはまだLLM化していません。

## 3. Task 3で変更する候補ファイル

### 実装候補

- `agents/orchestrator_agent.py`

### テスト候補

- `tests/test_orchestrator_agent.py`

### 原則変更しないファイル

- `agents/agent_runtime.py`
- `orchestrator/workflow.py`
- `agents/llm_client.py`
- `agents/orchestrator_output_mapper.py`
- Development / QA / Code Review Agent関連
- Azure DevOps関連

Mapper本体はTask 1で実装済みのため、Task 3では原則変更しない方針とします。

## 4. OrchestratorAgentの接続方針

- `mode="mock"` の場合は既存挙動を完全維持します。
- `mode="llm"` の場合のみ、`AgentRuntime` 経由でLLM応答を取得します。
- LLM呼び出しは最大1回に限定します。
- LLM応答が成功し、かつMapperで正常変換できた場合のみ、Mapper結果を採用します。
- LLM失敗時は既存mock出力へfallbackします。
- Mapper失敗時も既存mock出力へfallbackします。
- fallback時はruntime情報で `fallback_used=true` が分かるようにします。

## 5. 想定する処理フロー

```mermaid
flowchart TD
  START[OrchestratorAgent.run] --> MODE{runtime mode}
  MODE -->|mock| MOCK[既存mock出力]
  MODE -->|llm| PROMPT[Orchestrator用prompt生成]
  PROMPT --> LLM[AgentRuntime / LLMClient.generate_text]
  LLM --> SUCCESS{LLMResponse.success}
  SUCCESS -->|false| FALLBACK[既存mock出力へfallback]
  SUCCESS -->|true| MAP[orchestrator_output_mapper]
  MAP --> MAPOK{mapping success}
  MAPOK -->|true| OUT[Mapped Agent Output]
  MAPOK -->|false| FALLBACK
  MOCK --> SAVE[task_breakdown.agent_output.json]
  FALLBACK --> SAVE
  OUT --> SAVE
```

## 6. Prompt方針

Task 3で実装する場合のprompt方針は以下です。

- LLMにはJSONのみ返すよう依頼します。
- markdownコードブロックは不要と伝えます。
- 既存Agent Outputそのものではなく、Mapperが受け取る中間JSONを返させます。
- 返却させる項目は以下に限定します。
  - `summary`
  - `task_breakdown`
  - `assumptions`
  - `risks`
  - `human_review_points`
  - `out_of_scope`
  - `next_conditions`
- prompt全文はログ・成果物・runtimeに保存しません。
- system_prompt全文も保存しません。
- APIキーは扱いません。

## 7. fallback方針

fallbackするケースは以下を想定します。

- `mode="mock"`
- `LLMResponse.success=false`
- `LLMResponse.text` が空
- JSON parse失敗
- 必須キー不足
- Mapper例外
- timeout
- API error
- `fallback_to_mock=true`

fallback時の扱いは以下です。

- 既存mock出力を利用します。
- `runtime.fallback_used=true` とします。
- `runtime.llm_success=false` とします。
- `runtime.llm_error` はサニタイズ済み短文のみを保持します。
- `runtime.actual_execution_mode` は `mock_fallback` などで識別できるようにします。
- APIキー / prompt全文 / system_prompt全文 / raw_text全文は保存しません。

## 8. Runtime情報の扱い

Task 3で維持・確認すべきruntime情報は以下です。

### 残してよい情報

- `agent_runtime_mode`
- `actual_execution_mode`
- `llm_provider`
- `llm_model`
- `llm_success`
- `llm_error`
- `fallback_used`
- `external_api_called`
- `usage`
- `finish_reason`

### 残してはいけない情報

- APIキー
- prompt全文
- system_prompt全文
- `.env` の中身
- LLM raw text全文
- 秘密情報

## 9. テスト観点

Task 3で追加・更新するテスト観点は以下です。

- `mode="mock"` では既存mock出力が維持される
- `mode="llm"` かつmock LLM client成功時、Mapper結果が採用される
- LLM呼び出し回数が1回である
- `LLMResponse.success=false` の場合、mock fallbackする
- Mapper失敗時、mock fallbackする
- fallback時に `fallback_used=true` が分かる
- APIキー / prompt全文 / system_prompt全文 / raw_text全文がruntimeや成果物に保存されない
- 既存 `task_breakdown.agent_output.json` の必須構造が維持される
- 既存workflowテストが壊れない
- 自動テストで実APIを呼ばない

## 10. Task 3の完了条件案

- `OrchestratorAgent` のみがMapper接続対象である
- `mode="mock"` の既存挙動が維持される
- `mode="llm"` でmock LLM clientを使ったテストが通る
- 実APIを自動テストで呼ばない
- LLM成功時にMapper結果がAgent Output構造で返る
- LLM失敗時にmock fallbackする
- Mapper失敗時にmock fallbackする
- runtime情報でfallback有無が判断できる
- APIキー / prompt全文 / system_prompt全文 / raw_text全文を保存しない
- `orchestrator/workflow.py` を変更しない
- pytestが通る
- 実APIスモークテストは再実行しない
- commit / push / merge / 実PR作成は行わない

## 11. Task 3実装時の注意事項

- 実装範囲を `OrchestratorAgent` のみに限定します。
- `orchestrator/workflow.py` は原則変更しません。
- `AgentRuntime` の大改修をしません。
- 既存mock出力をfallbackとして必ず残します。
- LLM応答全文を安易に保存しません。
- API呼び出し回数を増やしません。
- Development / QA / Code Review Agentへ広げません。
- 失敗時に止まるより、安全にmock fallbackすることを優先します。
