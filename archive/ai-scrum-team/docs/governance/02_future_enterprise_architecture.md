# Sprint 6.5: Future Enterprise Architecture

## 1. 目的

- 個人PoCで作ったGovernance Layerを、将来的にエンタープライズ製品へ差し替え可能にする。
- Workato / Azure DevOps / GitHub Enterprise / ServiceNow / 社内SaaS等を後から接続できる構造にする。
- 自作部分を特定ツールに依存させない。

## 2. 将来拡張版の構成

将来構成では、個人PoCで定義した薄いGovernance Layerを維持しつつ、その下にある実行系・接続系・DevOps系・監査保存系・LLM系をAdapter経由で差し替えられるようにする。これにより、個人向けツールからエンタープライズ向け製品へ段階的に移行しても、上位の統制モデルを保ちやすくする。

```mermaid
flowchart TB
    H[Human PM / PO / Reviewer<br/>承認・例外判断・監査確認]

    G[自作 AI Development Governance Layer<br/>Tool非依存の中立レイヤー<br/>Artifact Schema / Runtime / Evidence<br/>Approval / Policy / Audit / QA]

    EA[Executor Adapter Interface<br/>AI開発実行ツール差し替え口]
    CA[Connector Adapter Interface<br/>業務アプリ・MCP・iPaaS差し替え口]
    DA[DevOps Adapter Interface<br/>GitHub / Azure DevOps差し替え口]
    AS[Audit Store Adapter Interface<br/>JSON / DB / DWH / 監査基盤差し替え口]
    LA[LLM Adapter Interface<br/>OpenAI / Anthropic / Gemini / Local LLM差し替え口]

    EX[AI Executor候補<br/>Cline / Claude Code / Cursor<br/>Codex / GitHub Copilot Agent / 社内標準AIツール]

    CON[Connector候補<br/>MCP Servers / n8n / Dify<br/>Workato Enterprise MCP / 社内API / ServiceNow]

    DEV[DevOps候補<br/>GitHub / GitHub Actions<br/>Azure DevOps / GitHub Enterprise]

    AUD[Audit Store候補<br/>JSON / Markdown<br/>DB / DWH / SIEM / 監査基盤]

    LLM[LLM候補<br/>OpenAI / Anthropic / Gemini / Local LLM]

    H --> G
    G --> EA --> EX
    G --> CA --> CON
    G --> DA --> DEV
    G --> AS --> AUD
    G --> LA --> LLM
    EX --> DEV
    CON --> DEV
    DEV --> G
    AUD --> H
```

## 3. 差し替えポイント

個人PoCからEnterprise構成へ移る際は、下位の実装を差し替えても上位の統制モデルが維持されることが重要である。差し替えるべき対象と、自作で残す抽象は以下のとおり整理できる。

| 差し替え対象 | 個人PoC | 将来候補 | 残すべき自作抽象 |
| --- | --- | --- | --- |
| AI Executor | Cline / Claude Code | GitHub Copilot Agent / 社内標準AIツール | Executor Adapter Interface |
| Connector | MCP Server / GitHub API | Workato Enterprise MCP / ServiceNow / 社内API | Connector Adapter Interface |
| DevOps | GitHub Actions | Azure DevOps / GitHub Enterprise | DevOps Adapter Interface |
| Audit Store | JSON / Markdown | DB / DWH / 監査基盤 | Audit Event Schema |
| LLM | OpenAI | Anthropic / Gemini / Local LLM | LLM Adapter Interface |

### 差し替え方針の要点

- **Executor** は AIツールの流行や社内標準の変更に影響を受けやすいため、最も差し替え前提で設計する。
- **Connector** は Workato や ServiceNow のような業務基盤に寄せたくなるが、上位の統制ロジックを汚染しないためAdapter越しに扱う。
- **DevOps** は GitHub 固定にせず、Azure DevOps や GitHub Enterprise を後から接続できるよう境界を明確化する。
- **Audit Store** は個人PoCではファイル中心でも、将来は検索性・保持性の高い基盤へ移行できるようスキーマ主導にする。
- **LLM** はプロバイダを固定せず、使用量・モデル名・終了理由・外部API呼び出し有無などのメタデータだけを共通扱いする。

## 4. 将来も残すべき自作部分

以下は、接続先や実行ツールが変わっても中核として残すべき自作部分である。

- Artifact Schema
- Runtime Schema
- Evidence Schema
- Approval State Model
- Policy Model
- Audit Event Schema
- Human Summary Format
- QA / Acceptance Check Format
- Mapperの考え方
- Fallback Semantics
- Adapter Interface

### なぜ残すのか

- **Artifact / Runtime / Evidence / Audit** は、説明責任と再現性を支える共通言語になるため。
- **Approval / Policy** は、企業環境へ広げるほど重要性が増す統制ルールであり、ツール固有化すべきではないため。
- **Human Summary / QA Format** は、人間が短時間でレビューし、承認や差戻しを判断するための実務上の接点になるため。
- **Mapper / Fallback / Adapter** は、外部ツールの不安定さや多様性を吸収し、中立レイヤーを保つ設計原則だからである。

## 5. まとめ

Future Enterprise Architecture の狙いは、今すぐエンタープライズ製品へ寄せることではなく、個人PoCの段階から「後で差し替えられる境界」を明確にしておくことである。Workato、Azure DevOps、GitHub Enterprise、ServiceNow、社内SaaSなどは将来の有力候補だが、Governance Layerの価値はそれらの採用有無ではなく、共通スキーマと統制モデルを維持できる点にある。
