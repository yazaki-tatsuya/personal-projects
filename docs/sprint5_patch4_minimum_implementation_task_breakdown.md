# Sprint 5 Patch 4: Minimum Implementation Task Breakdown

## 1. 目的

- Sprint 5 Patch 4で実装する範囲を事前に固定します。
- Orchestrator Agentのみを対象に、実LLM応答を既存Agent Output構造へ安全に変換する最小実装へ進む前提を整理します。
- 実API呼び出しは最大1回に限定する前提を明確化します。
- 失敗時は必ずmock fallbackできるようにする安全制約を固定します。
- 既存の `task_breakdown.agent_output.json` 構造を壊さないことを前提にします。
- 今回のPatch 3.1では実装せず、タスク分解のみ行います。

## 2. Patch 4の実装ゴール

Patch 4で目指す最小ゴールは以下です。

- `OrchestratorAgent` のみを対象にします。
- `AgentRuntime` 経由でLLM応答を取得します。
- LLM応答にはJSON形式を要求します。
- LLM応答を parse / validate / normalize して既存Agent Output構造へ入れます。
- parse失敗・必須キー不足・API失敗時はmock fallbackします。
- fallback時は `runtime.fallback_used=true` として見える化します。
- Human Summary / Auditでruntime情報が判断できる状態を維持します。

## 3. Patch 4で触る候補ファイル

### 実装候補

- `agents/orchestrator_agent.py`
- `agents/agent_runtime.py`
- 新規候補: `agents/orchestrator_output_mapper.py`

### テスト候補

- `tests/test_orchestrator_agent.py`
- 新規候補: `tests/test_orchestrator_output_mapper.py`
- 必要に応じて `tests/test_workflow_sprint2.py`

### ドキュメント候補

- `docs/sprint5_orchestrator_llm_output_mapping_design.md`
- `README.md`

Patch 4でも `orchestrator/workflow.py` は原則触らない方針とします。もしworkflow変更の必要性が出た場合は、Patch 4へ混在させず、別Patchへ分離する方針とします。

## 4. Patch 4で触らないファイル・領域

Patch 4では以下を対象外とします。

- Development Agent
- QA Agent
- Code Review Agent
- Review Summary Generator
- Acceptance Checker
- Test Runner
- Git diff / PR draft関連
- Azure DevOps連携
- 本番環境設定
- `.env`
- workflow全体の実API呼び出し制御

## 5. 実装タスク分解

### Task 1: Orchestrator用Output Mapperの追加

- LLM raw textを受け取る
- JSON parseを試みる
- 必須フィールドを確認する
- 既存Agent Output構造へnormalizeする
- 失敗時はfallback理由を返せるようにする

### Task 2: OrchestratorAgentへのMapper接続

- `mode="llm"` の場合のみLLM応答を利用する
- `mode="mock"` の場合は既存挙動を維持する
- LLM失敗時は既存mock出力へfallbackする
- API呼び出し回数は1回に限定する

### Task 3: Runtime情報の維持

以下がHuman Summary / Auditで判断できる状態を維持します。

- `llm_success`
- `llm_error`
- `fallback_used`
- `external_api_called`
- `usage`
- `finish_reason`
- `actual_execution_mode`

### Task 4: 単体テスト追加

以下のテスト観点を整理します。

- 正常なJSON応答をAgent Outputへ変換できる
- JSON parse失敗時にfallbackする
- 必須キー不足時にfallbackする
- `mode="mock"` では実LLM経路を使わない
- `mode="llm"` かつmock LLM clientで1回だけ呼ばれる
- APIキーやprompt全文をraw_responseへ保存しない
- 既存E2Eテストが壊れない

## 6. LLMに要求するJSONの最小案

Patch 4でLLMに要求するJSONの最小案は以下です。

```json
{
  "summary": "...",
  "task_breakdown": [
    {
      "step": 1,
      "title": "...",
      "description": "...",
      "owner": "AI Scrum Team",
      "requires_human_approval": false
    }
  ],
  "assumptions": [],
  "risks": [],
  "human_review_points": [],
  "out_of_scope": [],
  "next_conditions": []
}
```

これはPatch 4の最小案であり、LLMがこの形式を必ず守るとは限りません。そのため、validator / fallback前提で扱う方針を明記します。

## 7. 正規化後のAgent Output最小案

既存Agent Output構造に合わせ、正規化後は以下のような形にする方針とします。

```json
{
  "task_id": "...",
  "agent": {
    "name": "Orchestrator Agent",
    "role": "...",
    "version": "..."
  },
  "status": "completed",
  "summary": "...",
  "outputs": {
    "task_breakdown": [],
    "assumptions": [],
    "human_review_points": [],
    "out_of_scope": []
  },
  "risks": [],
  "evidence": [],
  "runtime": {},
  "created_at": "..."
}
```

## 8. fallback設計

fallback条件は以下を想定します。

- API呼び出し失敗
- timeout
- `LLMResponse.success=false`
- LLM応答が空
- JSON parse失敗
- 必須キー不足
- 型不一致
- 安全制約違反
- `fallback_to_mock=true`

fallback時の結果は以下とします。

- 既存mock出力を利用する
- `fallback_used=true`
- `llm_success=false`
- `actual_execution_mode=mock_fallback` などの明示
- `llm_error` はサニタイズ済み理由のみ
- APIキー / prompt全文 / system_prompt全文は保存しない

## 9. テスト実行方針

Patch 4実装後に必要なテストは以下を想定します。

- `pytest -q`
- `tests/test_orchestrator_output_mapper.py`
- `tests/test_orchestrator_agent.py`
- 既存workflow系テスト
- 実APIを自動テストで呼ばないこと
- mock client注入でLLM成功・失敗を再現すること

## 10. Patch 4の完了条件案

- Orchestrator AgentのみLLM応答変換に対応
- mode=mockの既存挙動が維持される
- mode=llmでもmock client注入テストで実APIなしに検証できる
- LLM応答が正常JSONならAgent Output構造へ変換される
- JSON parse失敗時はfallbackする
- 必須キー不足時はfallbackする
- APIエラー時はfallbackする
- Human Summary / Auditにruntime情報が残る
- APIキー / prompt全文 / system_prompt全文を保存しない
- pytestが通る
- 実APIスモークテストは再実行しない
- commit / push / merge / 実PR作成は行わない

## 11. Patch 4実装時の注意事項

- 実LLMの自然文をそのまま成果物へ混ぜない
- LLM応答全文を安易にログ保存しない
- API呼び出し回数を増やさない
- LLM化対象をOrchestrator Agentに限定する
- Development / QA / Code Review Agentへ広げない
- workflow変更が必要になった場合は別Patchとして切り出す
- 失敗時に安全にmock fallbackできることを最優先にする
