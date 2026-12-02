# Sprint 4 Commit Summary

## 1. 目的

このドキュメントは、Sprint 4 Patch 1〜5 の変更を**後から人間が追いやすい単位で整理するためのメモ**です。

Sprint 4では、新機能の完成よりも先に、将来の実LLM接続へ進むための Runtime 境界を安全に追加しました。

特に以下を明確にすることを目的としています。

- 各Patchがどの責務を追加したか
- どのファイルが変更対象だったか
- どこまでが実装済みか
- 何をあえて未実装のまま残しているか
- どのコミット粒度で整理すると読みやすいか

## 2. Sprint 4 Patch 1〜5の概要

### Patch 1: LLM Adapterの土台を追加

- `LLMResponse` を追加
- `LLMClient` を追加
- `AgentRuntime` の基本形を追加
- `config/llm.yaml` と `.env.example` を追加
- README に最小説明を追加
- mock / llm の初期挙動をテスト追加

### Patch 2: AgentRuntimeにLLM設定読み込みを接続

- `LLMConfig` を追加
- `config/llm.yaml` 読み込みを実装
- 環境変数で `default_mode` / `model` を上書き可能にした
- `create_agent_runtime_from_config()` を追加

### Patch 3: OrchestratorAgentをAgentRuntime対応に拡張

- `OrchestratorAgent` が Runtime 注入を受け取れるようにした
- 既存の出力契約を壊さずに Runtime 対応を追加
- mock runtime / llm fallback runtime のテストを追加

### Patch 4: workflowにOrchestrator runtime注入を追加

- workflow 側で `create_agent_runtime_from_config()` を呼ぶようにした
- 例外時は `MockAgentRuntime()` に戻す安全経路を追加
- Orchestrator Agent にだけ Runtime を注入する構成にした

### Patch 5: Orchestrator runtime情報をサマリに表示

- Human Summary に Runtime 実行情報を表示
- Audit からも Runtime 情報を追える状態を確認
- `external_api_called=false` を含む安全制約の可視化を強化

## 3. 各Patchの変更ファイル

### Patch 1

- `.env.example`
- `README.md`
- `agents/agent_runtime.py`
- `agents/llm_client.py`
- `agents/llm_response.py`
- `config/llm.yaml`
- `tests/test_llm_client.py`

### Patch 2

- `agents/agent_runtime.py`
- `config/llm_config.py`
- `tests/test_llm_client.py`
- `tests/test_llm_config.py`

### Patch 3

- `agents/orchestrator_agent.py`
- `tests/test_orchestrator_agent.py`

### Patch 4

- `orchestrator/workflow.py`
- `tests/test_workflow_sprint2.py`

### Patch 5

- `agents/agent_runtime.py`
- `stores/summary_generator.py`
- `tests/test_orchestrator_agent.py`
- `tests/test_task_builder.py`
- `tests/test_workflow_sprint2.py`

## 4. 各Patchの目的

### Patch 1 の目的

LLM接続の“本体”ではなく、**差し替え可能な入口**を先に作ること。

### Patch 2 の目的

Runtime構築をハードコードではなく、**設定ファイル + 環境変数ベース**へ寄せること。

### Patch 3 の目的

最初の実適用先として、**Orchestrator Agent を Runtime 対応にすること**。

### Patch 4 の目的

workflowから設定由来Runtimeを注入し、**実行経路として Runtime を通すこと**。

### Patch 5 の目的

mock / llm / fallback の違いを Human Summary / Audit で見えるようにし、**人間が後追いできる状態にすること**。

## 5. テスト結果

Sprint 4では、主に以下の観点をテストで確認しています。

- `LLMResponse` の属性契約
- `LLMClient(mock)` が固定応答を返すこと
- `LLMClient(llm)` が API キー未設定でもクラッシュしないこと
- `AgentRuntime(llm)` が fallback_to_mock=true で安全にフォールバックすること
- `load_llm_config()` が YAML と環境変数を正しく扱うこと
- `create_agent_runtime_from_config()` が設定から Runtime を生成できること
- `OrchestratorAgent` が従来契約を保ったまま Runtime 対応できること
- workflow が Runtime 注入ありでも既存成果物契約を維持すること
- Human Summary に Runtime 情報が表示されること
- Audit Log に Runtime 情報が残ること

今回の Sprint 4.1 では機能追加を行わず、最終確認として以下を実行します。

```powershell
.venv\Scripts\python.exe -m pytest -q
```

## 6. 安全制約として守ったこと

Sprint 4では、以下を守ったまま Runtime 基盤を追加しています。

- 実API接続を行わない
- APIキー未設定でも安全に失敗する
- fallback により既存PoCを止めない
- Orchestrator Agent以外へは一気に広げない
- 実Azure DevOps PR作成を行わない
- commit / push / merge を自動化しない
- Azure / SaaS / DB / 外部サービスを操作しない
- APIキーや秘密情報をリポジトリへ含めない

## 7. コミットメッセージ案

### Sprint 4全体をまとめる場合

```text
Sprint 4: AgentRuntimeとLLM Adapterの土台を追加
```

### Patch単位で分ける場合

```text
Sprint 4 Patch 1: LLM Adapterの土台を追加
Sprint 4 Patch 2: AgentRuntimeにLLM設定読み込みを接続
Sprint 4 Patch 3: OrchestratorAgentをAgentRuntime対応に拡張
Sprint 4 Patch 4: workflowにOrchestrator runtime注入を追加
Sprint 4 Patch 5: Orchestrator runtime情報をサマリに表示
```

## 8. 修正概要案

### 全体概要案

Sprint 4では、AI Scrum Team PoC に AgentRuntime / LLM Adapter の差し替え境界を追加した。`config/llm.yaml` と環境変数から Runtime を構築できるようにし、Orchestrator Agent に設定由来 Runtime を注入した。さらに、mock / llm / fallback の実行状態を Human Summary と Audit Log で追跡できるようにした。一方で、実API接続、実Azure DevOps PR作成、commit / push / merge は引き続き未実装とし、安全制約を維持した。

### Patch別要約案

- Patch 1: LLM呼び出しを差し替え可能にする最小構成を追加
- Patch 2: Runtime を設定ファイル / 環境変数から組み立てるよう整理
- Patch 3: Orchestrator Agent を Runtime 対応へ拡張
- Patch 4: workflow から Runtime を注入する経路を追加
- Patch 5: Runtime 実行情報を Human Summary / Audit で可視化

## 9. どこまでが実装済みで、どこからが未実装か

### 実装済み

- Runtime抽象化の導入
- LLM設定ファイルと環境変数上書き
- Orchestrator Agent への Runtime 注入
- mock / llm / fallback 状態の成果物への表示
- API未接続でも安全にテスト可能な経路

### 未実装

- 実LLMプロバイダ呼び出し
- 実Azure DevOps接続
- 実PR作成
- commit / push / merge
- 全Agentへの Runtime 展開
- 本番運用向けの秘密情報管理自動化
