# Sprint 5 Patch 4: Orchestrator Agent Manual LLM Smoke Test Guide

## 1. 目的

- `LLMClient.generate_text()` 単体ではなく、`OrchestratorAgent` 経路で実LLM応答を確認するための手順を整理します。
- 実行は人間PMの明示承認後に手動で1回だけ行います。
- workflow全体ではなく、`OrchestratorAgent` 単体に限定します。
- APIキーやprompt全文を保存しません。
- LLM応答が不完全な場合はmock fallbackすることを確認します。

## 2. 現在の前提

- `LLMClient.generate_text()` 単体の手動LLMスモークテストは成功済みです。
- `orchestrator_output_mapper.py` は実装済みです。
- `OrchestratorAgent` にはMapperが最小接続済みです。
- Human Summary / Auditではruntime情報が判断可能です。
- ただし、OrchestratorAgent経路での実API確認はまだ未実施です。
- workflow全体からの実API呼び出しもまだ未実施です。

## 3. 実施範囲

今回確認する範囲：

- `OrchestratorAgent` 単体
- `mode="llm"`
- 実API呼び出しは最大1回
- LLM応答をMapperでAgent Output構造へ変換
- fallback時のruntime情報

今回確認しない範囲：

- workflow全体
- Development Agent
- QA Agent
- Code Review Agent
- Azure DevOps連携
- 実PR作成
- commit / push / merge
- 本番操作

## 4. 事前安全確認

まずローカルの自動テストが通ることを確認します。

```powershell
.venv\Scripts\python.exe -m pytest -q
```

`.env` がGit管理対象になっていないことを確認します。

```powershell
git check-ignore -v .env
git status --short
```

禁止事項：APIキーや `.env` の中身を表示するコマンドは使いません。

```powershell
Get-Content .env
echo $env:OPENAI_API_KEY
```

上記のようなコマンドは、値の露出につながるため禁止です。

## 5. 環境変数の準備

- APIキーはローカル環境変数または `.env` にのみ設定します。
- APIキー実値はドキュメント・ログ・チャットに貼りません。
- `AI_SCRUM_AGENT_MODE=llm` を手動で設定する場合も、実行後に戻します。
- スモークテスト後は環境変数を削除します。

PowerShell例：

```powershell
$env:AI_SCRUM_AGENT_MODE = "llm"
```

APIキーの設定は必要ですが、この手順書には実値を含むコマンドを書きません。APIキー例やダミーキーも記載しません。

## 6. OrchestratorAgent単体スモークテスト方法

workflow全体ではなく、Pythonから `OrchestratorAgent` を直接呼びます。

方針：

- 実行は1回のみ
- promptは短くする
- 実API呼び出しはOrchestratorAgent経路で最大1回
- 生成物を必要以上に保存しない
- APIキー / prompt全文 / system_prompt全文 / raw_text全文を出力しない

既存実装では `OrchestratorAgent` の呼び出しは `run(...)` ではなく `execute(task, work_item)` です。`task` は `build_task(...)` で作成できます。以下は最小例です。

```python
import json
from pathlib import Path

from agents.agent_runtime import create_agent_runtime_from_config
from agents.orchestrator_agent import OrchestratorAgent
from orchestrator.task_builder import build_task

work_item = json.loads(Path("examples/sample_work_item.json").read_text(encoding="utf-8"))
work_item["title"] = "Manual LLM smoke test"
work_item["description"] = "Create a short, safe task breakdown for connection verification only."
task = build_task(work_item, "MANUAL-LLM-SMOKE-001")

runtime = create_agent_runtime_from_config()
agent = OrchestratorAgent(runtime=runtime)

result = agent.execute(task, work_item)

print("status=", result.get("status"))
print("summary=", result.get("summary"))
print("outputs_keys=", list(result.get("outputs", {}).keys()))
print("runtime=", result.get("runtime"))
print("evidence=", result.get("evidence"))
```

実行時の注意：

- `runtime` 全体を確認しても、APIキー / prompt全文 / system_prompt全文 / raw_text全文は表示・保存しない前提で扱います。
- `summary` は短文確認に留め、LLMの全文記録やチャット転記は行いません。
- 追加のデバッグ出力やファイル保存は行いません。

## 7. 成功時の確認観点

- [ ] `status` が `completed`
- [ ] `summary` が空でない
- [ ] `outputs.task_breakdown` が存在する
- [ ] `runtime.agent_runtime_mode` が `llm`
- [ ] `runtime.llm_success` が `True`
- [ ] `runtime.fallback_used` が `False`
- [ ] `runtime.external_api_called` が `True`
- [ ] `usage` が取得できる場合は確認できる
- [ ] `finish_reason` が取得できる場合は確認できる
- [ ] APIキーが表示されていない
- [ ] prompt全文が表示・保存されていない
- [ ] system_prompt全文が表示・保存されていない
- [ ] raw_text全文が表示・保存されていない

## 8. fallback時の確認観点

LLM応答がJSON形式を守らない場合やMapper失敗時は、fallbackも想定内です。

- [ ] `status` が `completed`
- [ ] 既存mock出力へfallbackしている
- [ ] `runtime.fallback_used` が `True`
- [ ] `runtime.llm_success` が `False`
- [ ] `runtime.actual_execution_mode` でfallbackが分かる
- [ ] `runtime.llm_error` または `Sanitized error` が短文で表示される
- [ ] APIキーが表示されていない
- [ ] prompt全文が表示・保存されていない
- [ ] system_prompt全文が表示・保存されていない
- [ ] LLM raw text全文が表示・保存されていない

fallbackは失敗ではなく、安全制御が働いた結果として扱います。

## 9. Human Summary / Audit確認

`OrchestratorAgent` 単体をPythonから直接呼ぶだけでは、通常のworkflow実行時と同じ `human_summary.md` / Audit Log 保存までは自動では行われません。そのため、この手順で最初に確認できる中心は `result["runtime"]` と `evidence` です。

ただし、既存実装のHuman Summary / Auditでは、以下を確認できる方針です。

- runtime情報がHuman Summaryに表示される
- fallback有無が分かる
- `external_api_called` が分かる
- `usage` / `finish_reason` が見える
- Sanitized error が短文で見える
- APIキー / prompt全文 / system_prompt全文 / raw_text全文が表示されない
- Audit Logにもruntime情報が残る

今回のTask 6では、上記の表示仕様を踏まえた手順整理までを対象とし、workflow全体での実API確認は実施しません。

## 10. 実施後の片付け

PowerShellの環境変数を削除します。

```powershell
Remove-Item Env:OPENAI_API_KEY -ErrorAction SilentlyContinue
Remove-Item Env:AI_SCRUM_AGENT_MODE -ErrorAction SilentlyContinue
```

`.env` を残す場合でもGit管理されていないことを確認します。

```powershell
git status --short
```

`.env` が表示された場合は止めて、Git管理状態を是正してから先へ進みます。

## 11. Go / No-Go条件

### Go条件

- pytestが通っている
- `.env` がGit管理対象になっていない
- APIキーを表示するコマンドを使わない
- 人間PMが明示承認している
- 実行回数を1回に限定できる
- OrchestratorAgent単体に限定できる
- workflow全体を実行しない

### No-Go条件

- `.env` がGit管理対象になっている
- APIキーを表示するコマンドを使おうとしている
- workflow全体で実APIを呼ぼうとしている
- prompt全文やraw_text全文を保存しようとしている
- 人間PMの明示承認がない
- 実行回数を制御できない

## 12. まだ実施しないこと

- workflow全体からの実API呼び出し
- Development AgentのLLM化
- QA AgentのLLM化
- Code Review AgentのLLM化
- Azure DevOps実接続
- 実Azure DevOps PR作成
- commit / push / merge
- Azure / SaaS / DB操作
- 本番操作

## 13. 次に進む場合の候補

### 候補A

- 人間PM承認後、OrchestratorAgent単体の手動LLMスモークテストを1回だけ実施

### 候補B

- OrchestratorAgent単体の手動スモークテスト結果を安全に記録するドキュメントを作成

### 候補C

- fallback_to_mockの扱いを厳密化するか検討
