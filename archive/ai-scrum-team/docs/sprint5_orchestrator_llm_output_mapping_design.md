# Sprint 5: Orchestrator LLM Output Mapping Design

## 1. 目的

- Orchestrator Agentで実LLMを使う前に、LLM応答を既存Agent Output構造へ安全に変換する設計を整理します。
- LLM自然文をそのまま主要成果物へ混ぜ込みません。
- 既存の `task_breakdown.agent_output.json` の構造を維持します。
- JSONパース失敗や不完全出力時にはfallbackする前提を置きます。
- 今回は実装ではなく設計です。

## 2. 現在の前提

- `LLMClient.generate_text()` 単体の実APIスモークテストは成功済みです。
- Orchestrator Agentには `AgentRuntime` が注入可能です。
- Runtime情報はHuman Summary / Auditで見える化済みです。
- ただし、workflow全体からの実API呼び出しはまだ未実施です。
- Orchestrator Agentの本格LLM化はまだ未実施です。
- 既存のAgent Output構造は維持する必要があります。

## 3. 維持すべきAgent Output構造

Orchestrator AgentがLLMを利用する場合でも、保存先のAgent Outputは次の構造を維持します。

```json
{
  "task_id": "...",
  "agent": {
    "name": "...",
    "role": "...",
    "version": "..."
  },
  "status": "completed",
  "summary": "...",
  "outputs": {},
  "risks": [],
  "evidence": [],
  "runtime": {},
  "created_at": "..."
}
```

- `task_id`: 対象タスクを一意に識別するIDです。
- `agent`: どのAgentが出力したかを示すメタ情報です。
- `status`: 実行結果の状態です。通常は `completed` を想定します。
- `summary`: 人間が最初に読むための短い要約です。
- `outputs`: Orchestrator Agent固有の構造化データを入れる領域です。
- `risks`: リスクや未確定事項を配列で保持します。
- `evidence`: 根拠や参照情報を配列で保持します。
- `runtime`: 実行モード、fallback、LLM利用有無などの実行メタデータです。
- `created_at`: 生成時刻です。

## 4. Orchestrator Agentの期待出力

Orchestrator Agentが担う役割として、最低限以下を構造化する方針を取ります。

- タスク分解結果
- 実行順序
- 前提条件
- リスク
- 人間PMが確認すべき点
- 次に進む条件
- まだ実施しないこと

`outputs` には、たとえば次のような構造を置く候補があります。

```json
{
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
  "human_review_points": [],
  "out_of_scope": []
}
```

これは設計案であり、今回実装しません。

## 5. LLMへの依頼形式

LLMに対しては、自由文ではなく、できるだけJSON形式で返すよう依頼する方針を取ります。

ただし、以下を前提とします。

- LLMが必ず正しいJSONを返すとは限りません。
- JSON parse失敗を前提にします。
- 必須キー不足を前提にします。
- 想定外キーが含まれる可能性を前提にします。
- そのため、validator / normalizer / fallback が必要です。

## 6. 変換パイプライン案

以下の流れで、LLM応答を安全にAgent Outputへ変換する想定です。

```mermaid
flowchart TD
  PROMPT[Prompt生成] --> LLM[LLMClient.generate_text]
  LLM --> RAW[LLM raw text]
  RAW --> PARSE[JSON parse]
  PARSE --> VALIDATE[必須キー検証]
  VALIDATE --> NORMALIZE[Agent Output構造へ正規化]
  NORMALIZE --> SAVE[task_breakdown.agent_output.json]
  PARSE -->|失敗| FALLBACK[Mock fallback]
  VALIDATE -->|失敗| FALLBACK
  FALLBACK --> SAVE
```

このパイプラインでは、LLMの生テキストをそのまま保存先へ流さず、parse / validate / normalize を必ず挟みます。

## 7. fallback方針

### fallbackするケース

- API呼び出し失敗
- timeout
- JSON parse失敗
- 必須キー不足
- LLM応答が空
- LLM応答が長すぎる
- 安全制約に反する内容が含まれる
- `fallback_to_mock=true`

### fallback時の扱い

- 既存mock出力を使います。
- `fallback_used=true` を記録します。
- `llm_success=false` を記録します。
- `llm_error` にサニタイズ済み理由を入れます。
- APIキーやprompt全文は保存しません。
- Human Summary / Auditにfallbackしたことを出します。

## 8. Audit / Human Summaryに残す情報

### 残してよい情報

- provider
- model
- mode
- external_api_called
- usage
- finish_reason
- fallback_used
- sanitized error
- actual_execution_mode

### 残してはいけない情報

- APIキー
- prompt全文
- system_prompt全文
- `.env` の中身
- 秘密情報
- 必要以上のLLM生応答全文

## 9. 人間PMの確認ポイント

- LLM応答が既存Agent Output構造に収まっているか
- タスク分解が過剰でないか
- まだ実施しない操作が混ざっていないか
- commit / push / merge / 実PR作成に進んでいないか
- fallback時の扱いが分かるか
- Audit / Human Summaryで判断できるか

## 10. Sprint 5 Patch 4候補

次に実装へ進む場合は、以下を最小候補とします。

### Patch 4候補

- Orchestrator Agentのみ対象
- 実LLM呼び出しは最大1回
- LLM応答はJSONとして要求
- JSON parse / validate / normalize を最小実装
- 失敗時はmock fallback
- Agent Output構造は維持
- Human Summary / Auditへruntime情報を残す

## 11. まだ実施しないこと

- Development AgentのLLM化
- QA AgentのLLM化
- Code Review AgentのLLM化
- workflow全体からの複数LLM呼び出し
- 実Azure DevOps PR作成
- commit / push / merge
- Azure / SaaS / DB操作
- 本番操作
