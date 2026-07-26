# Git登録時のセキュリティ方針

## 追跡するもの

- `scripts/`: 汎用PowerShellツール
- `README.md`: 利用手順
- `.env.example`: 値を持たない設定テンプレート
- `docs/security.md`: 本方針
- `docs/poc_result_template.md`: 機密情報・環境固有値を持たない汎用PoC結果テンプレート
- `.githooks/`: コミット前チェック

## 追跡しないもの

次の情報はすべて `.workato-local/` に保存し、Gitへ登録しません。

- APIトークンを含む `.env`
- Workato APIレスポンス
- recipe code / config
- プロジェクト、フォルダ、レシピのID
- 生成コード、差分、validation結果
- 個別PoCの実施結果

`docs/poc_result.md` は個別PoCのローカル証跡としてGitへ登録しません。リポジトリへ登録するPoC文書は、実値を含まない `docs/poc_result_template.md` のみとします。

旧 `outputs/` や誤配置されやすい成果物名も `.gitignore` で個別に拒否します。

## 初回設定

```powershell
git init
git config core.hooksPath .githooks
pwsh -File scripts/00_git_safety_check.ps1
```

コミット前フックはステージ済みファイルに対し、次を検査します。

- 公開を明示的に許可したパスだけであること（許可リスト方式）
- ローカル専用・成果物ファイル名に一致しないこと（禁止リスト方式）
- 代表的な秘密情報・recipe datapillパターンを含まないこと
- 作業ツリーではなく、実際にコミットされるGit index内の内容が安全であること

フックは補助防御であり、`git status` と `git diff --cached` の目視確認も必須です。新しい公開ファイル種別を追加する場合は、`scripts/00_git_safety_check.ps1` の許可リストをレビューして明示的に更新してください。

## 外部共有用zip

外部共有用zipは、現在のコミットに含まれる追跡済みファイルだけを出力する `git archive` で作成します。

```powershell
git archive --format=zip --output=workato-recipe-ai-foundation.zip HEAD
```

この方法では `.workato-local`、`.env`、`docs/poc_result.md`、未追跡成果物を含めません。Git ignoreは通常のzip作成には適用されないため、エクスプローラーでリポジトリ全体を直接zip化しないでください。

## 誤ってステージした場合

まだコミットしていない場合:

```powershell
git restore --staged <ファイルパス>
```

一度でもリモートへpushした秘密情報は、ファイル削除だけでは保護できません。該当トークン・認証情報を直ちに失効・再発行し、リポジトリ履歴の除去を管理者と実施してください。
