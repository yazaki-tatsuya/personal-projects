# Sprint 5: 手動LLMスモークテスト手順

## 1. 目的

- `LLMClient.generate_text()` の実API接続が、最小範囲で動作するか確認します。
- 実行は人間PMの明示承認後に手動で1回だけ行います。
- 自動テストや通常workflowでは実APIを呼びません。
- APIキー値、prompt全文、system_prompt全文をログ・成果物・レスポンスメタデータへ出しません。

## 2. 前提条件

- Sprint 5 Patch 2まで完了していること。
- `.env.example` が存在すること。
- `.gitignore` に `.env`, `.env.*`, `!.env.example` が設定されていること。
- `.env` はローカル専用でGit管理しないこと。
- `OPENAI_API_KEY` はローカル環境変数または `.env` にのみ設定すること。
- APIキー実値はドキュメント内に書かないこと。

## 3. 事前安全確認

まず、既存テストが通ることを確認します。

```powershell
.venv\Scripts\python.exe -m pytest -q
```

必要に応じて、`tools/env_safety_checker.py` の `check_env_safety()` を使って安全確認を行います。たとえば Python を起動して、次のように boolean 判定だけを確認します。

```python
from tools.env_safety_checker import check_env_safety

result = check_env_safety(".")
print(result["safe_to_attempt_llm_connection"])
print(result["issues"])
```

`.env` の中身や APIキー実値を表示するコマンドは使用しません。以下は NG です。

```powershell
Get-Content .env
echo $env:OPENAI_API_KEY
```

## 4. .env 作成手順

必要な場合のみ、`.env.example` から `.env` を作成します。

```powershell
Copy-Item .env.example .env
```

その後、`.env` の `OPENAI_API_KEY=` にローカルで管理している実値を設定してください。

このドキュメントには、APIキー例・ダミーキー・実キーを一切書きません。

## 5. 手動スモークテスト方法

- 実APIスモークテストは `LLMClient.generate_text()` 単体で行います。
- 実行回数は1回のみとします。
- prompt は短い文だけを使用します。
- system_prompt も短くします。
- 成功時も出力内容を必要以上にログへ保存しません。
- APIキー値は絶対に表示しません。
- 失敗時も APIキー値を表示しません。

Python を起動して、以下を順に入力します。

```python
from agents.llm_client import LLMClient

client = LLMClient(mode="llm")
res = client.generate_text(
    prompt="Return one short sentence confirming the connection.",
    system_prompt="You are a concise test assistant."
)

print(res.success)
print(res.provider)
print(res.model)
print(res.mode)
print(res.raw_response)
print(res.text[:200])
```

`res.raw_response` を確認するときは、APIキー、prompt全文、system_prompt全文が含まれていないことを確認してください。

## 6. 確認観点

- [ ] `res.success` が `True` である
- [ ] `res.mode` が `llm` である
- [ ] `res.raw_response.external_api_called` が `True` である
- [ ] `res.raw_response` にAPIキー値が含まれない
- [ ] `res.raw_response` にprompt全文が含まれない
- [ ] `res.raw_response` にsystem_prompt全文が含まれない
- [ ] `usage` が取得できる場合は確認できる
- [ ] 失敗時も例外で落ちず、`success=False` と `error` で返る

## 7. 実施後の片付け

- `.env` はローカルに残す場合もGit管理しません。
- 不要になったら `.env` を削除してかまいません。
- `git status --short` で `.env` が出ていないことを確認します。
- APIキーを貼ったログやスクリーンショットを残しません。

## 8. まだ実施しないこと

- workflow全体からの実API呼び出し
- Orchestrator Agentの本格LLM化
- Development / QA / Code Review AgentのLLM化
- 実Azure DevOps PR作成
- commit / push / merge の自動実行
- Azure / SaaS / DB操作
- 本番操作

## 9. Go / No-Go

### Go条件

- pytestが通っている
- `.env` がGit管理されていない
- `env_safety_checker` が安全状態を示す
- 人間PMが実APIスモークテストを明示承認している
- 実行回数は1回のみ
- APIキーやprompt全文をログに出さない確認ができている

### No-Go条件

- `.env` がGit管理される恐れがある
- APIキーを表示するコマンドを実行しようとしている
- prompt全文やsystem_prompt全文を成果物へ保存しようとしている
- 自動テストやworkflowから実APIを呼ぼうとしている
- 人間PMが明示承認していない
