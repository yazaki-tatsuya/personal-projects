# Sprint 4.2: LLM接続前チェックリスト

## 1. 目的

- 本ドキュメントは、**本物のLLM API接続に進む前の安全確認**を整理するためのチェックリストです。
- まだこの段階では、`LLMClient.generate_text()` に実API接続を実装することは目的ではありません。
- 人間PMが、次Sprintで実API接続へ進んでよいかを判断するための材料として使います。

## 2. 現在の到達点

Sprint 4.1時点で、将来の実LLM接続に向けた差し替え境界はすでに一定程度整理されています。

- `agents/llm_client.py` に `LLMClient` が存在する
- `agents/llm_response.py` に `LLMResponse` が存在する
- `agents/agent_runtime.py` に `AgentRuntime` が存在する
- `config/llm.yaml` が存在する
- `config/llm_config.py` に `load_llm_config()` が存在する
- `agents/agent_runtime.py` に `create_agent_runtime_from_config()` が存在する
- Runtime注入は `OrchestratorAgent` にだけ行われている
- Runtime情報が Human Summary / Audit で確認できる構造になっている
- `runtime.external_api_called=false` が明示される

補足:

- `mock` モードでは固定レスポンスを返し、外部APIは呼ばれません。
- `llm` モードは将来の実接続用の入口ですが、Sprint 4.1時点ではまだ実API呼び出し未実装です。
- `fallback_to_mock` により、安全失敗時に既存PoCを止めずに mock 相当の挙動へ戻せる前提が整っています。

## 3. 実API接続前のチェックリスト

### 3.1 秘密情報管理

- [ ] `.env` はローカルのみで管理する
- [ ] `.env` はGit管理対象外である
- [ ] `.env.example` には空のキー例だけを書く
- [ ] APIキー実値をコード・README・docs・ログ・成果物に出さない
- [ ] `OPENAI_API_KEY` の存在確認だけを行い、値そのものは出力しない

### 3.2 実API呼び出し範囲

- [ ] 最初はOrchestrator Agentのみを対象にする
- [ ] Development / QA / Code Review Agentはまだ対象外にする
- [ ] 1回の実行で呼び出すLLM回数を制限する
- [ ] タイムアウトを設定する
- [ ] 失敗時にworkflow全体を落とさない

### 3.3 出力形式

- [ ] LLM応答は既存のAgent Output構造に変換する
- [ ] `task_id`, `agent`, `status`, `summary`, `outputs`, `risks`, `evidence`, `created_at` を維持する
- [ ] `runtime` 情報を維持する
- [ ] LLM自然文をそのまま主要成果物に混ぜ込まない
- [ ] JSONパース失敗時はfallbackする

### 3.4 監査ログ

- [ ] `external_api_called=true` を記録できる
- [ ] provider / model / mode を記録できる
- [ ] prompt全文を保存するか、要約のみ保存するか方針を決める
- [ ] APIキーや秘密情報は監査ログに出さない
- [ ] エラー時の情報を記録する
- [ ] fallback_used を記録する

### 3.5 安全制約

- [ ] 実API接続を入れてもcommit / push / mergeはしない
- [ ] 実Azure DevOps PR作成はしない
- [ ] Azure / SaaS / DB操作はしない
- [ ] 本番環境操作はしない
- [ ] 人間PM承認前にコード修正へ進まない

### 3.6 コスト・利用量

- [ ] モデル名を明示する
- [ ] 1実行あたりのLLM呼び出し回数を明示する
- [ ] promptサイズが大きくなりすぎないようにする
- [ ] token使用量を将来的に記録できる余地を残す
- [ ] まずは小さいPBIのみで試す

## 4. Sprint 5に進むためのGo / No-Go条件

### Go条件

- `.env` と `.gitignore` の扱いが明確
- APIキーを成果物に出さない設計が確認済み
- Orchestrator Agentだけを対象にするスコープが明確
- `fallback_to_mock` が機能する
- `pytest` が通る
- 既存E2Eが壊れていない
- 人間PMが実API接続を明示承認している

### No-Go条件

- APIキー管理が曖昧
- `.env` がGit管理される恐れがある
- LLM応答の構造化方針が未定
- fallback方針が未定
- 実API接続と同時にGit操作やPR作成まで進めようとしている
- テストが不安定
- 人間PMが承認していない

## 5. Sprint 5候補

### Sprint 5 Patch 1候補

- `.env` の読み込み方針整理
- `.gitignore` に `.env` が含まれているか確認
- `LLMClient.generate_text()` に実API接続を入れる前の準備

### Sprint 5 Patch 2候補

- `LLMClient.generate_text()` に実API接続を最小実装
- 対象はOrchestrator Agentのみ
- 失敗時はfallback
- 実API呼び出し回数は1回に限定

### Sprint 5 Patch 3候補

- 実API呼び出し結果をAgent Outputに変換
- Human Summary / Auditに外部API呼び出し情報を表示
- token使用量やレスポンスメタ情報の保存を検討

## 6. Mermaid図

```mermaid
flowchart TD
  NOW[現在\nmock / llm safe failure / fallback] --> CHECK[接続前チェックリスト]
  CHECK --> APPROVAL[Human PM承認]
  APPROVAL --> LLM[LLMClient.generate_text 実API接続]
  LLM --> ORCH[Orchestrator Agentのみ]
  ORCH --> OUTPUT[既存Agent Output構造へ変換]
  OUTPUT --> AUDIT[Human Summary / Audit Log]
  LLM --> FALLBACK[失敗時 fallback_to_mock]
  FALLBACK --> OUTPUT
```
