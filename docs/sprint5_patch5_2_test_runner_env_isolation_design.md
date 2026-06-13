# Sprint 5 Patch 5.2: TestRunner Environment Isolation Design

## 1. 目的

- workflow LLM smokeで発生したpytest失敗の原因を整理する
- `AI_SCRUM_AGENT_MODE=llm` がworkflow内pytestへ継承された影響を整理する
- TestRunner実行時に、LLM smoke用環境変数をどう扱うべきか設計する
- まだ実装修正は行わない
- 次Patchで最小実装する場合の方針を決める

## 2. 背景

- Sprint 5 Patch 5でworkflow経路の手動LLMスモークテスト手順書を作成した
- 人間PMの明示判断でworkflow経路の手動LLMスモークを1回実施した
- OrchestratorAgentはworkflow経路で実API呼び出しに成功した
- LLM応答はMapperを通ってAgent Output構造へ変換された
- `task_breakdown.agent_output.json` では `actual_execution_mode=llm` / `llm_success=True` / `fallback_used=False` / `llm_mapped:sprint5_patch4` が確認できた
- 一方で、workflow内の `test_result.json` はfailedだった
- 環境変数削除後に通常pytestを再実行すると `68 passed` に戻った

## 3. 発生した問題

workflow内pytestで以下の失敗が発生した。

```text
FAILED tests/test_llm_client.py::test_create_agent_runtime_from_config_returns_agent_runtime

assert runtime.mode == "mock"
E AssertionError: assert 'llm' == 'mock'
```

推定原因：

- workflow実行時に `AI_SCRUM_AGENT_MODE=llm` を設定していた
- workflow内の `TestRunner` がpytestを実行した
- pytest実行プロセスに親プロセスの `AI_SCRUM_AGENT_MODE=llm` が継承された
- その結果、mock前提のテストがllmモードで実行され失敗した

## 4. 問題の本質

- workflowをLLM smokeとして実行すること自体は成功した
- 問題は、workflow本体の実行モードと、workflow内pytestの実行モードが同じ環境変数を共有してしまったこと
- OrchestratorAgentは `llm` で動かしたい
- しかし、TestRunnerが実行するpytestは通常の回帰テストとして安定して動くべき
- そのため、TestRunner実行時だけ環境変数を分離する設計が必要

## 5. 設計案A: TestRunner側でpytest実行環境を分離する

概要：

メリット：

- workflowが `llm` でも、pytestは安定してmock前提で実行できる
- 実APIを意図せずテストから呼ぶリスクを下げられる
- workflow smokeの再現性が高まる
- TestRunnerの責務として「テスト実行環境を安全にする」と整理できる

デメリット・注意点：

- TestRunnerに環境分離の責務が増える
- 既存の環境変数依存テストがある場合は影響を確認する必要がある
- どの環境変数を削除・上書きするかを慎重に決める必要がある

## 6. 設計案B: テスト側で環境変数前提を明示する

概要：

- `tests/test_llm_client.py` など、mock前提のテストで `monkeypatch.delenv("AI_SCRUM_AGENT_MODE", raising=False)` や `monkeypatch.setenv("AI_SCRUM_AGENT_MODE", "mock")` を使う
- 各テストが自分の前提環境を明示する

メリット：

- テスト単体の前提が明確になる
- 環境変数に依存するテストの意図が読みやすくなる
- TestRunnerの実装変更を避けられる可能性がある

デメリット・注意点：

- 全テストの環境変数影響を個別に管理する必要がある
- 将来テストが増えるたびに漏れが起きる可能性がある
- workflow内pytest全体の安全性をTestRunner側で保証するわけではない
- `OPENAI_API_KEY` がテストプロセスに渡る可能性は残る

## 7. 設計案C: TestRunner側とテスト側の併用

概要：

- TestRunnerではpytestプロセスにLLM smoke用環境変数を渡さない
- 重要なテストでは、必要に応じて個別に `monkeypatch` で前提を明示する
- 基本はTestRunner側で安全なデフォルトを作る

メリット：

- workflow内pytestの安全性をTestRunner側で担保できる
- テスト単体の読みやすさも維持できる
- 実API誤呼び出しリスクを下げやすい

デメリット・注意点：

- 実装箇所が2系統になり得る
- 最初の実装では過剰にならないよう、最小変更に限定する必要がある

## 8. 推奨方針

推奨は **設計案Aを最小実装し、必要に応じて案Bを補助的に使う** こと。

理由：

- 今回の失敗はworkflow内pytest全体に対する環境変数継承問題である
- そのため、TestRunner側でpytest実行環境を安全化するのが根本対策に近い
- テスト側だけで直すと、将来別テストで同じ問題が起きる可能性がある
- TestRunnerは「workflow内で安全にテストを実行する」責務を持つと考えられる
- ただし、テスト側でもmock前提が強い箇所は、必要最小限で明示してよい

## 9. 次Patchでの最小実装方針

次Patchで実装する場合の方針を整理する。

変更候補：

- `tools/test_runner.py`
- `tests/test_test_runner.py`
- 必要最小限で `tests/test_llm_client.py`

実装方針：

- `TestRunner` がpytestを実行する際、pytest subprocess用のenvを明示的に作る
- `AI_SCRUM_AGENT_MODE` はpytest実行時に `mock` にする、または削除する
- `OPENAI_API_KEY` はpytest実行プロセスに渡さない
- 既存の戻り値形式、`test_result.json` の構造は変えない
- `subprocess.run()` の呼び出しは既存方針を維持する
- 実API呼び出しは行わない
- 自動テストで、親環境に `AI_SCRUM_AGENT_MODE=llm` があっても、pytest実行envでは安全化されることを確認する

判断ポイント：

- `AI_SCRUM_AGENT_MODE` を削除するか、`mock` に固定するか
- 明示性を優先するなら `mock` 固定
- 余計な上書きを避けるなら削除
- 今回のテスト失敗は `runtime.mode == "mock"` を期待しているため、最小実装では `mock` 固定の方が分かりやすい

推奨：

## 10. 安全制約

- 実API呼び出しは行わない
- 実APIスモークテストは再実行しない
- `.env` は作成・変更しない
- APIキー実値を記録しない
- prompt全文 / system_prompt全文 / raw_text全文を記録しない
- commit / push / merge は行わない
- 実Azure DevOps PR作成は行わない
- Azure / SaaS / DB / 本番操作は行わない

## 11. 次Patchの完了条件案

- 親環境に `AI_SCRUM_AGENT_MODE=llm` があっても、TestRunnerが実行するpytestはmock前提で動く
- pytest subprocessに `OPENAI_API_KEY` が渡らない
- 親プロセスの環境変数は変更されない
- 既存 `test_result.json` の構造は維持される
- 通常pytestが `68 passed` で通る
- 実API呼び出しなし
- `.env` 変更なし
- APIキー / prompt全文 / system_prompt全文 / raw_text全文なし

## 12. まだ実施しないこと

- TestRunner環境分離の実装
- workflow LLM smokeの再実行
- Development AgentのLLM化
- QA AgentのLLM化
- Code Review AgentのLLM化
- 複数Agentの実API呼び出し
- Azure DevOps実接続
- 実Azure DevOps PR作成
- commit / push / merge
- Azure / SaaS / DB操作
- 本番操作

## 13. 推奨する次アクション

- Sprint 5 Patch 5.2では設計で止める
- 次は `Sprint 5 Patch 5.3: TestRunner実行時の環境変数分離の最小実装` に進む
- 実装後、まず通常pytestで確認する
- その後、必要であれば人間PM判断でworkflow LLM smokeを1回だけ再実行する
