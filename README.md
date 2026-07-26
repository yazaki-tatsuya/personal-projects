# Workato Recipe 作成ツール

AIで生成・修正した Workato recipe code JSON を事前検証し、検証用フォルダへ新規レシピとして作成します。追加のPUT更新PoCは、**手順7（スクリプト06）で作成した停止中の検証用レシピだけ**を対象にします。実recipe・APIレスポンスはGitルートの `.workato-local/outputs/`、認証設定は推奨配置の `.workato-local/.env` に保存し、いずれもGit管理対象から分離します。

- [Backlog](docs/backlog.md)
- [Skill](skills/workato-recipe-ai-foundation/SKILL.md)
- [Harness contract](docs/harness_contract.md)
- [Local overview](docs/local_overview.html)

## 安全方針

- API認証は Bearer token を使用し、トークンをログへ出力しません。
- `.workato-local/` 全体は `.gitignore` の対象です。
- `.env` の推奨配置は `.workato-local/.env` です。互換性のためGitルート直下の `.env` も利用できますが、両方に存在する場合は設定の取り違えを防ぐためAPI通信前に停止します。
- recipe code/config、APIレスポンス、差分、個別PoC結果は既定で `.workato-local/outputs/` に隔離します。
- `PUT` は `/api/recipes/{数値ID}` に限定し、手順7で作成結果を保存した検証用レシピだけに使用します。本番レシピ更新は対象外です。
- `DELETE` / `PATCH` は実装していません。
- レシピの start / stop API は実装していません。作成したレシピは起動しません。
- レシピの接続、trigger reset、強制実行を行うAPIは実装していません。
- 新規レシピ作成は `POST /api/recipes` のみです。
- `generated_code.json` は、差分と事前検証結果を保存して PASS になった場合だけ投入します。
- 作成結果ファイルが既にある場合は、意図しない重複作成を防ぐため停止します。

> [!WARNING]
> `WORKATO_PARENT_FOLDER_ID` には、本番運用領域ではなく、PoCで新規作成が許可された親フォルダを指定してください。

## 前提

- Windows
- PowerShell 7 (`pwsh`)
- Workato API Client Token
- 対象環境で Projects / Folders / Recipes API を利用できる権限

## セットアップ

PowerShell 7でリポジトリルートから実行します。

```powershell
New-Item -ItemType Directory -Path .workato-local/outputs -Force
code .workato-local/.env
```

推奨配置である `.workato-local/.env` に以下を設定します。互換配置としてGitルート直下の `.env` も参照できます。探索順はGitルート直下、次に `.workato-local/.env` ですが、両方が存在する場合は曖昧な設定を選ばず停止します。どちらも存在しない場合もAPI通信前に停止します。`.env` と `.workato-local/` はGit管理しません。各スクリプトは `git rev-parse --show-toplevel` でGitルートを検出します。

成果物ディレクトリはスクリプトが自動作成しません。存在しない場合はAPI通信前に停止します。

## 実行順

### 基本操作（推奨）

利用者向け入口は `scripts/workato-ai.ps1` です。日常的な状態確認、差分準備、安全な適用は次の3コマンドに集約します。

```powershell
pwsh scripts/workato-ai.ps1 status
pwsh scripts/workato-ai.ps1 prepare-basic
pwsh scripts/workato-ai.ps1 apply-basic
```

- `status` はローカル設定・主要成果物の存在だけを表示し、内容の読み取りやAPI通信は行いません。
- `prepare-basic` は既存の07を呼び出し、差分とvalidationを生成します。API通信は行いません。
- `apply-basic` はAPI通信を伴うことを警告し、明示確認後にだけ既存の08を呼び出します。

> [!IMPORTANT]
> 今後の変更も「prepareでレビュー可能な差分を生成し、共通applyで安全にPUTする」形へ寄せます。Phaseごとに新しいPUTスクリプトを増やしません。

### 詳細手順（internal building blocks）

以下の01〜08は、既存の成功済み動作と安全ガードを担う内部部品兼詳細手順です。削除せず維持しますが、利用者が通常すべての番号を覚える必要はありません。

### 1. API認証確認

```powershell
pwsh -File scripts/01_check_auth.ps1
```

`GET /api/users/me` を呼び出します。レスポンスやトークンはファイルへ保存しません。

### 2. プロジェクト一覧取得

```powershell
pwsh -File scripts/02_list_projects.ps1
```

`.workato-local/outputs/projects.json` を作成します。

### 3. 検証用フォルダ作成

```powershell
pwsh -File scripts/03_create_sandbox_folder.ps1
```

任意の名前を指定する場合:

```powershell
pwsh -File scripts/03_create_sandbox_folder.ps1 -Name 'Recipe code validation sandbox'
```

`POST /api/folders` を呼び出し、`.workato-local/outputs/sandbox_folder.json` を作成します。

### 4. Seedレシピからcode/config取得

```powershell
pwsh -File scripts/04_export_seed_recipe.ps1
```

既存レシピを `GET /api/recipes/:id` で**読み取るだけ**です。

- `.workato-local/outputs/seed_recipe_detail.json`
- `.workato-local/outputs/seed_code.json`
- `.workato-local/outputs/seed_config.json`

### 5. 同じcode/configで新規レシピ作成

```powershell
pwsh -File scripts/05_create_recipe_from_seed.ps1
```

任意の名前を指定する場合:

```powershell
pwsh -File scripts/05_create_recipe_from_seed.ps1 -Name 'Seed clone PoC'
```

`POST /api/recipes` で検証用フォルダに新規作成し、`.workato-local/outputs/seed_recipe_created.json` を保存します。既存レシピは更新せず、新規レシピも起動しません。

Create recipe APIの仕様に従い、`name` / `folder_id` / `code` / `config` はトップレベルの `recipe` オブジェクト内に配置します。`code` と `config` は、JSONオブジェクトまたは配列の場合に圧縮JSON文字列へ変換し、既に文字列の場合はそのまま送信します。

### 6. AIでcodeを軽微修正

まずSeedをコピーします。

```powershell
Copy-Item .workato-local/outputs/seed_code.json .workato-local/outputs/generated_code.json
code .workato-local/outputs/generated_code.json
```

VS Code / Clineで `.workato-local/outputs/generated_code.json` を軽微修正してください。業務影響のない検証用説明、入力サンプル、停止状態で確認可能なステップ設定など、対象recipe codeの構造に適合した変更を行います。

> [!IMPORTANT]
> Workato recipe codeの構造はコネクタやレシピによって異なります。スクリプトが未知のフィールドを自動追加すると不正なcodeになる可能性があるため、この工程は意図的にレビュー可能な手動/AI編集としています。

### 7. 差分・validation保存後に新規レシピ作成

```powershell
pwsh -File scripts/06_create_recipe_from_generated_code.ps1
```

任意の名前を指定する場合:

```powershell
pwsh -File scripts/06_create_recipe_from_generated_code.ps1 -Name 'AI_GENERATED_UPLOAD_TEST_my-poc'
```

更新PoCの安全ガードに使用するため、名前を指定する場合も必ず `AI_GENERATED_UPLOAD_TEST_` で始めてください。既定名もこのprefixで始まります。

以下を順に行います。

1. `seed_code.json` と `generated_code.json` をJSONとして読み込み
2. `.workato-local/outputs/generated_code_diff.md` を保存
3. JSON形式・ルート型（文字列、オブジェクト、配列）・差分有無を検証
4. `.workato-local/outputs/generated_code_validation.md` を保存
5. PASSの場合だけ `POST /api/recipes` を実行
6. `.workato-local/outputs/generated_recipe_created.json` を保存

検証がFAILの場合、APIには投入しません。差分は簡易的な行単位比較のため、人によるレビューも行ってください。

### 8. 06で作成した検証用レシピのcomment限定PUT更新PoC

共通CLIを使う場合は、必ず次の順で実行します。

```powershell
pwsh scripts/workato-ai.ps1 prepare-basic
pwsh scripts/workato-ai.ps1 apply-basic
```

内部部品を直接確認・実行する詳細手順は次のとおりです。

```powershell
pwsh -File scripts/07_prepare_update_code.ps1
pwsh -File scripts/08_update_generated_recipe.ps1
```

1. `07_prepare_update_code.ps1` が `generated_code.json` の `$.block[0].comment` を「APIトークンよりアクセストークンを取得（PoC検証用コピー）」から「APIトークンよりアクセストークンを取得（PoC検証用PUT更新）」へ変更します。
2. trigger、step数・順序、connector/provider、datapillを含む全input、およびconnection/configを含むその他すべての値が不変であることを検証します。
3. PASSの場合だけ `update_code.json` を作成します。差分と検証結果は `update_code_diff.md`、`update_code_validation.md` に保存します。
4. `08_update_generated_recipe.ps1` は `generated_recipe_created.json` の作成結果からだけIDを取得し、更新前の詳細をGETして `update_target_before.json` に保存します。手入力IDや環境変数のrecipe IDは使用しません。
5. 対象名が `AI_GENERATED_UPLOAD_TEST_` で始まり、`running=false` で、07の検証がPASSの場合だけ `PUT /api/recipes/{id}` を実行します。稼働中でも停止操作は行わず中止します。
6. PUT結果を `update_recipe_result.json`、更新後のGET結果を `update_target_after.json` に保存します。

> [!CAUTION]
> PUT更新対象は06で作成した検証用レシピのみです。本番レシピ、Seedレシピ、05で作成したレシピは更新対象外です。name / folder_id / config、connection、trigger、step構成は変更しません。

## ローカル専用成果物

`.workato-local/outputs/` の生成物は機密情報やレシピ実装を含むため、ディレクトリ全体を `.gitignore` でGit管理対象外にしています。旧 `outputs/` と成果物固有のファイル名も多重にignoreし、誤配置時の事故を防ぎます。

`WORKATO_OUTPUT_DIR` を指定しない限り、04〜08を含む全スクリプトの入力・出力先はGitルート配下の `.workato-local/outputs/` です。08は同ディレクトリの `generated_recipe_created.json`、`update_code.json`、`update_code_validation.md` を入力とし、`update_target_before.json`、`update_recipe_result.json`、`update_target_after.json` を出力します。

| ファイル | 内容 |
|---|---|
| `projects.json` | プロジェクト一覧 |
| `sandbox_folder.json` | 検証用フォルダ作成結果 |
| `seed_recipe_detail.json` | Seedレシピ詳細 |
| `seed_code.json` | Seed recipe code |
| `seed_config.json` | Seed recipe config |
| `seed_recipe_created.json` | Seed複製の新規作成結果 |
| `generated_code.json` | AI生成/修正したrecipe code |
| `generated_code_diff.md` | Seedとの差分 |
| `generated_code_validation.md` | API投入前の検証結果 |
| `generated_recipe_created.json` | 生成コードによる新規作成結果 |
| `update_code.json` | commentだけを変更し、事前検証にPASSした更新用recipe code |
| `update_code_diff.md` | 更新用codeの許可された差分 |
| `update_code_validation.md` | PUT投入前の厳格な検証結果 |
| `update_target_before.json` | PUT更新前の対象レシピ詳細 |
| `update_recipe_result.json` | PUT更新結果 |
| `update_target_after.json` | PUT更新後の対象レシピ詳細 |

## 再実行時の注意

フォルダ・レシピの重複作成を防ぐため、次の結果ファイルが存在する場合、対応スクリプトは停止します。

- `sandbox_folder.json`
- `seed_recipe_created.json`
- `generated_recipe_created.json`

再実行する際は、Workato UIで前回作成物と対象フォルダを確認したうえで、結果ファイルを別名で退避してください。スクリプトから削除APIは呼び出しません。

## Gitへ登録する前の確認

Gitには汎用ツールと公開可能な説明だけを登録します。実データは登録しません。詳細は [`docs/security.md`](docs/security.md) を参照してください。

```powershell
git init
git config core.hooksPath .githooks
git add .
pwsh -File scripts/00_git_safety_check.ps1 -StagedOnly
git status --short --ignored
git diff --cached --stat
```

コミット前に、ステージ済み一覧へ `.workato-local/`、`outputs/`、`.env`（`.env.example` を除く）、recipe code/config、APIレスポンス、個別PoC結果が含まれていないことを目視確認してください。pre-commitフックも同じ安全チェックを自動実行します。

> [!CAUTION]
> `.gitignore` は、既に追跡済みのファイルを自動では追跡解除しません。誤ってステージした場合は `git restore --staged <path>` を実行してください。リモートへpush済みの場合は認証情報の失効・再発行と履歴除去が必要です。

## API操作一覧

| Method | Path | 用途 |
|---|---|---|
| GET | `/api/users/me` | 認証確認 |
| GET | `/api/projects` | プロジェクト一覧 |
| POST | `/api/folders` | 検証用フォルダ新規作成 |
| GET | `/api/recipes/:id` | Seedレシピ読み取り |
| POST | `/api/recipes` | レシピ新規作成 |
| PUT | `/api/recipes/{数値ID}` | 06で作成した停止中の検証用レシピのcomment限定更新 |

`PUT` は共通関数と08の両方で `/api/recipes/{数値ID}` だけに制限します。`DELETE` / `PATCH` や、start / stop / connect / reset trigger / force run の各操作は実装していません。
