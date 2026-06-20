# Sprint 6.5: Workato Positioning

## 1. 位置づけ

- Workato / Workato One / Enterprise MCPは、現時点の個人PoCの必須部品ではない。
- 将来のConnector / iPaaS / Enterprise MCP Adapter候補として扱う。
- Workatoありきではなく、Workatoなしでも成立する構成にする。

このPoCで重視するのは、AI開発の実行結果を統制・承認・証跡・監査に載せる中立レイヤーであり、特定のiPaaS製品を前提条件にしないことである。Workatoは有力候補ではあるが、採用可否に関わらず成立する設計を先に固める。

## 2. Workatoなしで成立させる理由

- 個人PoCで使えない前提のため
- Workato固有設計に引っ張られないため
- Governance Layerの中核はWorkatoではなく、成果物スキーマ・承認・証跡・QA・監査であるため

### 補足

個人PoCでは、Cline / Claude Code / Cursor / Codex / GitHub Copilot、ローカルGit、GitHub、GitHub Actions、MCPサーバー、Python / FastAPI、JSON / Markdown など、現実的に試せる構成を優先する。ここで先に検証すべきなのは、Workato連携の巧拙ではなく、外部ツールから得られる結果をどのような共通スキーマで保持し、どのような承認・監査プロセスに載せるかである。

## 3. Workatoが将来置き換える領域

将来 Workato が使える状況になった場合でも、すべてを Workato に寄せるのではなく、主に接続・自動化・業務連携の層で活用するのが自然である。想定される置き換え領域は以下のとおり。

- MCP Server Adapterの一部
- SaaS Connector群
- 業務アプリ操作フロー
- Slack / Jira / ServiceNow / Salesforce等の連携
- 業務ワークフロー自動化
- SaaS操作の監査ログ収集

### 具体的なイメージ

- Slack 通知や承認依頼、Jira / ServiceNow のチケット更新、Salesforce や社内SaaSへの連携などは Workato 側に寄せやすい。
- MCP Server Adapter で個別に吸収していたSaaS接続の一部は、Workato Adapter に集約できる可能性がある。
- ただし、その結果をどのような Evidence / Audit Event / Approval State に正規化するかは、自作 Governance Layer 側で維持する。

## 4. Workatoが入っても残る自作部分

- AI開発成果物スキーマ
- Runtime / Evidence
- Approval State
- Policy
- QA / Acceptance Check
- Human Summary
- Audit Event Schema
- Executor Adapter Interface
- Connector Adapter Interface
- DevOps Adapter Interface
- Workato Adapterから受け取った結果の正規化

### なぜ残すのか

- Workatoは接続や業務自動化の有力実装であっても、AI開発の統制モデルそのものではないため。
- 承認状態や危険操作のポリシー、Evidenceの構造、Human Summaryの形式は、特定製品へ埋め込むより自作レイヤーで保持した方が移植性が高いため。
- Workatoから返るイベントや実行結果も、そのまま採用せず、共通スキーマへ正規化して初めて監査・説明責任に使いやすくなるため。

## 5. 判断

- Workatoは使えるなら有力なConnector実装候補
- ただし、Governance Layerの中核ではない
- 個人PoCではWorkatoなしで進める
- 将来接続できるようにConnector Adapter Interfaceを設計する

## 6. まとめ

Sprint 6.5 時点の判断として、Workato は「今すぐ前提化するもの」ではなく、「将来のエンタープライズ接続を強化する有力候補」である。よって個人PoCは Workato 非依存で進め、その上で将来 Workato / Workato One / Enterprise MCP を差し込めるよう、Connector Adapter Interface と共通スキーマを先に固める方針が妥当である。
