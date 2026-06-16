# Sprint 6 Task 2: Development Agent Connection Diff Plan

## 1. 目的

- Task 1で追加したDevelopment Agent Output Mapperを、今後Development Agentへ安全に接続するための差分計画を整理します。
- 今回は設計・差分整理のみで、実装は行いません。
- 既存のDevelopment Agent出力構造とローカルコード修正フローを壊さない前提を維持します。
- LLM自然文を直接実コード修正へ使わない方針を明確にします。
- 失敗時は既存mock出力へfallbackする方針を整理します。

## 2. 現在の状態

- `agents/development_output_mapper.py` は追加済みです。
- `tests/test_development_output_mapper.py` は追加済みです。
- Mapper単体テストは通過済みです。
- Development Agent本体には未接続です。
- workflowには未接続です。
- 実API呼び出しは未実施です。
- 既存のDevelopment Agent mock出力は維持されています。

## 3. Task 3で変更する候補ファイル

### 変更候補

- `agents/development_agent.py`
- `tests/test_development_agent.py` が存在する場合は更新候補
- 存在しない場合は `tests/test_development_agent.py` の新規追加候補
- 必要に応じて `tests/test_workflow_sprint2.py`

### 原則変更しないファイル

- `orchestrator/workflow.py`
- `agents/development_output_mapper.py`
- `agents/orchestrator_agent.py`
- `agents/orchestrator_output_mapper.py`
- `agents/agent_runtime.py`
- `agents/llm_client.py`
- `tools/code_modifier.py`
- `tools/git_diff_tool.py`
- `tools/pr_draft_generator.py`
- `stores/summary_generator.py`
- `tools/test_runner.py`
- `.env`
- `.env.example`

## 4. Development Agentへの接続方針

- `mode="mock"` では既存Development Agentのmock出力を維持します。
- `mode="llm"` の場合のみ、Development AgentがLLM応答を取得する想定にします。
- LLM成功 + Mapper成功時のみ、Mapper結果を採用します。
- LLM失敗、空応答、Mapper失敗時は既存mock出力へfallbackします。
- fallbackしてもworkflow全体は安全に継続する前提にします。
- 実コード修正は引き続き `tools/code_modifier.py` が担当します。
- Development AgentのLLM出力は「実装方針案」に限定し、実コードへ直接反映しません。

## 5. LLM成功時の採用条件

LLM由来Outputを採用できる条件は以下です。

- AgentRuntimeが `mode="llm"` である
- `LLMResponse.success` が `True`
- `LLMResponse.text` が空でない
- `map_development_llm_output(...)` が成功する
- Mapper結果が既存Development Agent Output構造に合っている
- APIキー、prompt全文、system_prompt全文、raw_text全文を含まない
- 実コード変更を直接指示する危険な内容ではない

## 6. fallback方針

fallbackする条件は以下を想定します。

- `mode="mock"`
- LLM呼び出し失敗
- LLM応答が空
- JSON parse失敗
- Mapper validate失敗
- 必須キー不足
- 型不一致
- 安全でない内容を検出した場合
- 予期しない例外が発生した場合

fallback時の扱いは以下です。

- 既存Development Agent mock出力を使います。
- `actual_execution_mode` は `mock` または `mock_fallback` として判断できるようにします。
- `fallback_used=True` をruntimeに残します。
- `llm_error` は短いSanitized errorにします。
- LLM raw text全文は保存しません。
- evidenceに `development_llm_fallback:sprint6` を付与します。

## 7. runtime設計

Development Agentでも、OrchestratorAgentと同様にruntimeで実行状態を判断できるようにします。

### 含めてよい情報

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

### 含めない情報

- APIキー
- prompt全文
- system_prompt全文
- LLM raw text全文
- `.env` の中身
- 秘密情報

## 8. evidence設計

LLM成功時のevidence候補は以下です。

- `development_llm_mapped:sprint6`
- `work_item:<id>`
- `llm_provider:<provider>`
- `llm_model:<model>`
- `llm_mode:llm`

fallback時のevidence候補は以下です。

- 既存mock evidence
- `development_llm_fallback:sprint6`
- `llm_provider:<provider>`
- `llm_model:<model>`
- `llm_mode:llm`

mock実行時のevidence候補は以下です。

- 既存mock evidenceを維持

以下は含めません。

- APIキー
- prompt全文
- system_prompt全文
- LLM raw text全文

## 9. Human Summary / Audit表示方針

Task 3では表示実装まで行うかどうかを分けて整理します。

- Task 3ではDevelopment Agent本体へのMapper接続に集中します。
- Human Summary / Audit表示拡張はTask 4に分けます。
- ただし、Development Agent Output自体にはruntime/evidenceを含める前提を置きます。
- Audit Logが既存出力を記録する経路がある場合は、自然にruntime/evidenceが残る想定です。
- Human Summary表示は、Orchestrator Agent実行情報とDevelopment Agent実行情報を分けて表示するのが望ましいです。
- APIキー、prompt全文、system_prompt全文、raw_text全文は表示しません。

## 10. 既存コード修正フローとの関係

- Development AgentのLLM出力は実装方針案であり、直接コード修正しません。
- approve後の実コード修正は既存 `tools/code_modifier.py` が担当します。
- `code_change_plan.json` の構造は維持します。
- `modified_files.json` の構造は維持します。
- `git_diff.patch` の生成は既存どおりです。
- `pr_draft.md` の生成は既存どおりです。
- 実PR作成、commit、push、mergeは引き続き対象外です。

## 11. Task 3のテスト観点

自動テストで確認することは以下です。

- mock実行時は既存Development Agent出力が維持される
- `mode=llm` + LLM成功 + Mapper成功時のみLLM由来Outputが採用される
- LLM失敗時はfallback
- LLM空応答時はfallback
- Mapper失敗時はfallback
- fallback時にruntime/evidenceで判断できる
- APIキー、prompt全文、system_prompt全文、raw_text全文が保存されない
- 実APIは呼ばない
- 既存workflowテストが壊れない

## 12. Task 3の完了条件案

- Development AgentへMapperを最小接続する
- `mode=mock` の既存挙動を維持する
- `mode=llm` ではLLM応答取得を試みる
- LLM成功 + Mapper成功時のみLLM由来Outputを採用する
- 失敗時はmock fallbackする
- runtime/evidenceで成功・fallbackを判断できる
- 実API呼び出しなしで自動テストが通る
- `.env` 変更なし
- APIキーやprompt全文を保存しない
- `.venv\Scripts\python.exe -m pytest -q` が通る

## 13. 安全制約

- 今回は実装しません。
- 実API呼び出しは行いません。
- 実APIスモークテストは行いません。
- `.env` は作成・変更しません。
- APIキー実値を記録しません。
- prompt全文 / system_prompt全文 / raw_text全文を記録しません。
- LLM自然文を直接実コード修正へ使いません。
- commit / push / merge は行いません。
- 実Azure DevOps PR作成は行いません。
- Azure / SaaS / DB / 本番操作は行いません。

## 14. 推奨する次アクション

- Task 2でDiff Planを確認します。
- 問題なければTask 3でDevelopment AgentへMapperを最小接続します。
- Task 3ではHuman Summary表示拡張までは行わず、Development Agent Outputへのruntime/evidence付与までに留めます。
- Human Summary / Audit表示拡張はTask 4で扱います。
- 実API呼び出しは、Task 3/4後に手順書を作ってから人間PMが判断します。
