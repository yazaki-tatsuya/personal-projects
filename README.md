# Workato Recipe 作成ツール

AIで生成・修正した Workato recipe code JSON を事前検証し、**検証用フォルダへ新規レシピとして作成するだけ**の汎用PowerShellツールです。実recipe・APIレスポンス・認証情報は、Git管理対象から分離した `.workato-local/` にのみ保存します。

## 安全方針

- API認証は Bearer token を使用し、トークンをログへ出力しません。
- `.workato-local/` 全体は `.gitignore` の対象です。
- `.env`、recipe code/config、APIレスポンス、差分、個別PoC結果はすべて `.workato-local/` に隔離します。
- 既存レシピに対する `PUT` / `DELETE` は実装していません。
- レシピの start / stop API は実装していません。作成したレシピは起動しません。
- レシピ作成は `POST /api/recipes` のみです。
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
New-Item -ItemType Directory -Path .workato-local -Force
Copy-Item .env.example .workato-local/.env
code .workato-local/.env
```

`.workato-local/.env` に以下を設定します。このファイルと同ディレクトリの全内容はGit管理しません。

## 実行順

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
pwsh -File scripts/06_create_recipe_from_generated_code.ps1 -Name 'AI generated recipe PoC'
```

以下を順に行います。

1. `seed_code.json` と `generated_code.json` をJSONとして読み込み
2. `.workato-local/outputs/generated_code_diff.md` を保存
3. JSON形式・ルート型（文字列、オブジェクト、配列）・差分有無を検証
4. `.workato-local/outputs/generated_code_validation.md` を保存
5. PASSの場合だけ `POST /api/recipes` を実行
6. `.workato-local/outputs/generated_recipe_created.json` を保存

検証がFAILの場合、APIには投入しません。差分は簡易的な行単位比較のため、人によるレビューも行ってください。

## ローカル専用成果物

`.workato-local/outputs/` の生成物は機密情報やレシピ実装を含むため、ディレクトリ全体を `.gitignore` でGit管理対象外にしています。旧 `outputs/` と成果物固有のファイル名も多重にignoreし、誤配置時の事故を防ぎます。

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

`PUT`、`DELETE`、start/stop エンドポイントはコード内にありません。
