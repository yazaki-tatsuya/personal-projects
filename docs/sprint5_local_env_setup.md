# Sprint 5: ローカル.env準備手順

## 1. 目的

- 実LLM API接続前に、APIキーを安全にローカル管理するための手順です。
- Sprint 5 Patch 2 で `LLMClient.generate_text()` に最小実API接続を追加しました。
- ただし、実APIスモークテストは人間PMの明示承認後に手動で1回だけ行ってください。

## 2. .env.example と .env の違い

- `.env.example` はテンプレートです。
- `.env` はローカル専用です。
- `.env` はGit管理しません。
- APIキー実値は `.env` のみに置きます。

## 3. .gitignore確認

`.gitignore` には `.env` と `.env.*` をGit管理対象外にし、`.env.example` だけをテンプレートとして追跡する設定を入れます。これにより、ローカルのAPIキー設定が誤ってコミットされることを防ぎます。

## 4. ローカルでの.env作成手順

PowerShell では次のようにテンプレートをコピーします。

```powershell
Copy-Item .env.example .env
```

その後、`.env` 内の `OPENAI_API_KEY=` にローカルで管理している実値を設定してください。

このドキュメント内にAPIキー例やダミーキーは書きません。

## 5. 安全確認

`tools/env_safety_checker.py` の `check_env_safety()` では、実API接続前の最低限の安全確認を行えます。

- `.env.example` が存在すること
- `.env.example` に `OPENAI_API_KEY=` が含まれること
- `.gitignore` が存在すること
- `.gitignore` に `.env` 除外設定があること
- `.gitignore` に `!.env.example` があること
- `.env` が存在するかどうかだけを確認し、中身は読み取らないこと
- `OPENAI_API_KEY` が環境変数として設定されているかどうかを boolean で確認すること

これらをすべて満たした場合のみ、`safe_to_attempt_llm_connection=True` と判定します。

また、Sprint 5 Patch 2 の最小実装では、APIキー実値や prompt / system_prompt の全文をログ・成果物・レスポンスメタデータへ出さない運用を前提とします。

## 6. まだ実施しないこと

- 実API接続
- 実Azure DevOps PR作成
- commit / push / merge
- Azure / SaaS / DB操作
- 本番操作
