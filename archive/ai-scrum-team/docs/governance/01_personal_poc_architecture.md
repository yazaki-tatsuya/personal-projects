# Sprint 6.5: Personal PoC Architecture

## 1. 目的

- 個人PoCとして、Workato等のエンタープライズ製品に依存せずにAI Development Governance Layerを検証する。
- Cline / Claude Code / Codex / GitHub / GitHub Actions / ローカルGit / JSON / Markdown / Pythonを前提にする。
- 実行ツール自体を作るのではなく、実行結果を承認・証跡・QA・監査に載せる中立レイヤーを検証する。

## 2. 個人PoC版の最小構成

個人PoCでは、AIによる開発実行そのものは既存ツール側に寄せ、自作部分はその実行結果を統制可能な形式へ整える薄いレイヤーに限定する。中心となるのは、承認状態、Policy判定、Runtime / Evidence / Audit Log / Human Summary / QA結果を共通成果物として残すことである。

```mermaid
flowchart TB
    H[Human PM<br/>最終判断・承認・差戻し]

    G[Python 自作 Governance Layer<br/>Approval State<br/>Policy<br/>Runtime / Evidence<br/>Audit Log<br/>Human Summary<br/>QA / Acceptance Check<br/>Artifact Schema]

    A[Executor Adapter Interface<br/>Cline Adapter<br/>Claude Code Adapter<br/>Codex Adapter<br/>Cursor Adapter<br/>Copilot Adapter]

    X[AI開発実行ツール<br/>Cline / Claude Code / Cursor / Codex / GitHub Copilot<br/>コード調査・実装・テスト・差分生成]

    C[Connector Adapter Interface<br/>MCP Server Adapter<br/>GitHub Adapter<br/>Local File Adapter]

    M[MCPサーバー群<br/>GitHub / Filesystem / Slack / Jira相当<br/>個人PoCでは必要なものだけ]

    D[DevOps / Repo<br/>Local Git<br/>GitHub<br/>GitHub Actions<br/>Branch / PR / CI]

    O[Governance Artifacts<br/>JSON / Markdown<br/>runtime.json<br/>evidence.json<br/>audit_log.jsonl<br/>human_summary.md<br/>qa_report.md]

    H -->|依頼・承認| G
    G -->|許可された実行指示| A
    A --> X
    X -->|差分・実行結果| D
    X -->|必要な外部接続| C
    C --> M
    D -->|CI結果・PR状態| G
    G --> O
    O -->|判断材料| H
```

### 最小構成の考え方

- **Human PM** は最終判断者であり、完全自動化を避けるための統制点とする。
- **Governance Layer** は中立レイヤーとして、特定のAIコーディングツールやSaaSに依存しない形式で実行結果を受け取る。
- **Executor Adapter Interface** は Cline / Claude Code / Codex など各実行ツールの差分を吸収する。
- **Connector Adapter Interface** は MCP Server や GitHub、ローカルファイルなどへの接続を抽象化する。
- **Governance Artifacts** は JSON / Markdown を基本とし、個人PoCでも人間がレビューしやすく、将来DB系へ移行しやすい形を保つ。

## 3. 個人PoCで検証できること

### AI実行ツールをGovernance Layerの下位Executorとして扱えるか

- AI開発実行ツールを、Governance Layerから見れば「結果を返す実行器」として扱えるかを確認する。
- 中核はツールの内部実装ではなく、実行要求と実行結果の受け渡しを共通化できるかどうかにある。

### Cline / Claude Code / Codexの結果を共通スキーマに取り込めるか

- ツールごとに異なる出力形式を、そのまま上位に漏らさず共通の Runtime / Evidence / Artifact へ正規化できるかを検証する。
- これにより、将来 Cursor や GitHub Copilot Agent などへ拡張しやすくなる。

### 人間PM承認を状態として残せるか

- approve / reject / rework / exception approval のような判断を状態遷移として残せるかを確認する。
- 実行可否だけでなく、誰が・いつ・何を根拠に判断したかを証跡化できることを重視する。

### Runtime / Evidence / Audit Log / Human Summaryを標準化できるか

- 実行に関するメタ情報、参照根拠、監査イベント、人間向け要約を分離しつつ相互参照可能にできるかを確認する。
- これらは将来のEnterprise版でも残すべき中核資産と位置づける。

### QA / Acceptance Checkを工程ゲートとして扱えるか

- テスト実行結果や受け入れ観点を単なるログではなく、次工程に進めるかどうかの判断材料として扱えるかを検証する。
- 人間承認と組み合わせて、最低限の開発統制プロセスを構成できるかを確認する。

### GitHub Actionsの結果を証跡に取り込めるか

- 個人PoCの範囲では、CI結果やテスト通過状況を外部実行結果として Evidence / Audit に写像できるかを対象とする。
- 実運用向けの高度な承認フローではなく、「CI結果を統制成果物へ取り込めるか」を見る。

### 危険操作をPolicyで禁止・承認制にできるか

- 危険操作を明示的な Policy で制御し、無条件実行を避けられるかを検証する。
- 例として、commit / push / merge / 本番操作 / 外部SaaS更新などを承認制または禁止対象として扱う。

## 4. 個人PoCで実施しないこと

- Workato実接続
- Azure DevOps実接続
- 社内SaaS連携
- 企業向け認証認可
- 本番昇格
- 実PR自動作成
- commit / push / merge自動実行

## 5. このドキュメントの位置づけ

この個人PoC版アーキテクチャは、AIスクラムチームPoCを「AIが全部実行する仕組み」から「既存AI実行ツールを統制する薄いGovernance Layer」へ再定義するための出発点である。Sprint 6.5では実装を増やすのではなく、今後何を自作し、何を既存ツールへ委ねるかを明確にすることを優先する。
