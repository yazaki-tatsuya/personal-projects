# slack_chatbot_openai_voice

xxxxxxxxxxxxxxxxxx

## 使い方

```bash
# 初回だけ
python -m venv .venv
.venv/Scripts/activate

# 必要なライブラリのインストール
pip install -r requirements.txt
```

## Git履歴についての補足

コミット履歴の先頭に、次のようなコミットがあります。

これは、`.envファイルの登録` コミットの後に、ローカルとGitHub上の履歴を統合した際に自動作成されたマージコミットです。

そのため、Git Graph上では `.envファイルの登録` が上から2番目に見えますが、`.env` の変更は最新の `main` ブランチにも含まれています。

履歴の時系列は以下です。

1. `.envファイルの登録`
2. ローカルとGitHub側の履歴を統合
3. マージコミットが `main` の最新コミットになる

つまり、`.envファイルの登録` が取り消されたり、古い状態に戻ったわけではありません。
