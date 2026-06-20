# Sprint 6.5: Adapter Interface Strategy

## 1. 目的

- 特定ツールに依存しないため、実行層・接続層・DevOps層・監査保存層・LLM層をAdapter化する。
- 自作Governance Layerは、Adapter越しに入力・出力・証跡を受け取る。
- 各Adapterは、ツール固有の結果を共通スキーマに正規化する。

Sprint 6.5 のピボットでは、「自作ツールを賢くする」ことよりも、「既存ツールの実行結果を安全に統制レイヤーへ取り込む」ことが重要になる。そのため、境界線としての Adapter Interface を先に明確化しておく必要がある。

## 2. Adapterの種類

### Executor Adapter

#### 対象

- Cline
- Claude Code
- Cursor
- Codex
- GitHub Copilot Agent
- Devin
- 社内標準AIツール

#### 責務

- AI開発実行ツールにタスクを渡す
- 実行結果、差分、コマンド結果、テスト結果、セッション要約を受け取る
- Governance Layerの共通Runtime / Evidence / Artifact形式へ正規化する

#### 補足

Executor Adapter は、どのAI開発ツールを使うかによって最も揺れやすい層である。したがって Governance Layer はツールごとの会話APIや内部イベント形式を知らず、最終的に必要な差分、実行結果、利用モデル、外部接続有無、fallback有無などだけを受け取る設計が望ましい。

### Connector Adapter

#### 対象

- MCP Server
- GitHub API
- Slack
- Jira
- n8n
- Dify
- Workato
- 社内API

#### 責務

- 業務アプリや外部ツールへの接続を抽象化する
- ツール呼び出し結果をEvidence / Audit Eventに変換する
- 危険操作はPolicyに従って承認制にする

#### 補足

Connector Adapter は、SaaSや社内APIとのやりとりを Governance Layer から切り離す役割を持つ。読み取り系と更新系を区別し、更新系や破壊的操作は必ず Policy 判定と承認フローを通すことが重要である。

### DevOps Adapter

#### 対象

- Local Git
- GitHub
- GitHub Actions
- Azure DevOps
- GitHub Enterprise

#### 責務

- Git差分
- Branch
- PR
- CI結果
- 承認状態
- deployment gate
- review status
  を取り込む

#### 補足

DevOps Adapter は、コード変更やCI/CDの状態を統制レイヤーへ取り込む窓口である。個人PoCでは Local Git / GitHub / GitHub Actions を主対象としつつ、将来的に Azure DevOps や GitHub Enterprise へ置き換えられるよう境界を一定に保つ。

### Audit Store Adapter

#### 対象

- JSON / Markdown
- SQLite / Postgres
- DWH
- SIEM
- 監査基盤

#### 責務

- Audit Eventを保存する
- 後から検索・説明できる形式にする

#### 補足

個人PoCではファイル保存でも十分だが、将来は検索性、保持期間、相関分析、監査証跡の抽出が求められる。したがって保存先より先に、何を Audit Event として残すかを共通化することが先決である。

### LLM Adapter

#### 対象

- OpenAI
- Anthropic
- Gemini
- Local LLM

#### 責務

- LLM呼び出しを抽象化する
- usage / model / provider / finish_reason / external_api_calledを記録する
- raw textやprompt全文を保存しない方針を維持する

#### 補足

LLM Adapter は、どのモデルを使ったかを記録しつつ、過剰な内容保存を避けるための境界でもある。監査に必要なのはプロンプト全文や生レスポンス本文ではなく、どのモデルをどの用途で呼び出し、どのような終了状態だったかというメタ情報である。

## 3. Adapter設計原則

- Adapterはツール固有処理を閉じ込める
- Governance Layerは特定ツールのAPI詳細を知らない
- Adapter出力は共通スキーマに正規化する
- 危険操作はPolicy判定を通す
- 実行結果はAudit Eventに変換する
- raw prompt / raw LLM text / APIキーは保存しない

## 4. 設計原則の解説

### Adapterはツール固有処理を閉じ込める

各製品のAPI仕様やイベント形式は変わりやすいため、その差分を Adapter 内に閉じ込める。これにより上位の Governance Layer は、ツール追加や差し替えの影響を受けにくくなる。

### Governance Layerは特定ツールのAPI詳細を知らない

Governance Layer の責務は、統制・承認・証跡・監査であって、各外部ツールのSDK利用詳細ではない。API依存が上位へ漏れると、PoC全体が製品固有設計へ引っ張られやすくなる。

### Adapter出力は共通スキーマに正規化する

AI Executor、MCP、GitHub Actions、将来のWorkatoやAzure DevOpsから返るデータは形式が異なる。そのため、Runtime / Evidence / Audit Event / Approval State / QA Report などの共通スキーマへ正規化することが前提になる。

### 危険操作はPolicy判定を通す

外部更新、権限変更、PR作成、デプロイ、SaaS更新のような操作は、単に実行結果を受け取るだけでなく、事前に Policy と承認フローを通す必要がある。Adapter は便利な実行経路ではあるが、統制をバイパスしてはならない。

### 実行結果はAudit Eventに変換する

どの Adapter から来た結果であっても、最終的には監査可能なイベントへ変換する。これにより、あとから「何が起きたか」「誰が承認したか」「どこで失敗したか」を横断的に説明しやすくなる。

### raw prompt / raw LLM text / APIキーは保存しない

プロンプト全文や生レスポンス本文、APIキーなどは漏えいリスクや過剰保存の問題を招きやすい。Sprint 6.5 の方針では、監査に必要な最小限のメタ情報を残し、機密性の高い原文は保存対象にしない。

## 5. まとめ

Adapter Interface Strategy は、AI Development Governance Layer を特定ツールの付属物にしないための基礎設計である。Executor / Connector / DevOps / Audit Store / LLM の各境界を明示し、結果を共通スキーマへ正規化することで、個人PoCから将来のEnterprise構成へ段階的に移行しやすくする。
