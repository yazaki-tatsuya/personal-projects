# Sprint 7 Completion Summary: Schema First

## 1. Sprint 7の目的

- AI Development Governance Layer の中心となる成果物スキーマを先に定義する。
- Runtime / Evidence / Approval / Audit Event / AI Artifact / Policy Decision / QA Result を共通形式で扱う。
- 外部Executor取り込み前に、受け皿となるJSON構造を固める。
- 完全な実装より先に、成果物契約を明確化する。

## 2. 完了した成果物

Sprint 7では、Schema First 方針に基づき、Governance Layer の受け皿となるスキーマ・サンプル・テスト・設計文書を揃えた。

### 2.1 Governance Schema

- `schemas/governance/runtime.schema.json`
- `schemas/governance/evidence.schema.json`
- `schemas/governance/approval.schema.json`
- `schemas/governance/audit_event.schema.json`
- `schemas/governance/ai_artifact.schema.json`
- `schemas/governance/policy_decision.schema.json`
- `schemas/governance/qa_result.schema.json`

これにより、AI Development Governance Layer で扱う主要成果物を、実行基盤や接続先に依存しない共通フォーマットとして先に定義できた。

### 2.2 Example JSON

- `examples/governance/runtime.example.json`
- `examples/governance/evidence.example.json`
- `examples/governance/approval.example.json`
- `examples/governance/audit_event.example.json`
- `examples/governance/ai_artifact.example.json`
- `examples/governance/policy_decision.example.json`
- `examples/governance/qa_result.example.json`

各schemaに対応する example JSON を用意したことで、将来のAdapter実装や既存成果物の移行時に、期待されるデータ形を具体例として参照できる状態になった。

### 2.3 Schema Validation Test

- `tests/test_governance_schemas.py`

このテストにより、Governance Schema と example JSON の最低限の品質を、追加依存なしで継続確認できる状態になった。

### 2.4 Design Document

- `docs/governance/08_schema_first_design.md`

設計文書では、Schema First を採用する理由、Governance Layer における7種類の成果物の役割、個人PoCから将来のEnterprise連携までを見据えた抽象化方針を整理した。

## 3. Sprint 7で確認できたこと

- schema / example JSON が自動テスト対象になった。
- 期待する7種類のschema / exampleが揃っていることを確認できる。
- schemaの基本メタ項目を確認できる。
- exampleがschemaのトップレベルrequired項目を満たすことを確認できる。
- 禁止キーを再帰的に検査できる。
- `jsonschema` パッケージなしで、追加依存を増やさずに最低限の品質確認ができる。
- `execution_mode` / `actual_execution_mode` の enum に `llm` / `mock_fallback` を含め、Sprint 5〜6の実績値と整合した。

特に、Sprint 7 Task 2 で追加した `tests/test_governance_schemas.py` により、スキーマ群とサンプル群が継続的に壊れていないかを pytest で確認できる基盤が整った。

## 4. Sprint 7でまだやっていないこと

- `jsonschema` による完全なJSON Schema validationは未実施。
- 外部Executor結果の取り込みは未実施。
- Cline / Claude Code / Cursor / Codex / GitHub Copilot などとの実連携は未実施。
- 既存 `agent_output.json` 系成果物との詳細対応表は未作成。
- Adapter実装は未実施。
- Workato / Azure DevOps / GitHub Enterprise などの企業向け連携は未実施。

Sprint 7はあくまで Schema First 段階であり、実行連携や移行実装よりも先に、Governance Layer の成果物契約を安定化させることを優先した。

## 5. 既存AIスクラムチーム資産との関係

- 既存Agent実装は当面「参照実装・凍結寄り」として扱う。
- 自作Development Agentを賢くしていく方向はいったん止める。
- ただし、Runtime / Evidence / Human Summary / Audit Log / Mapper / Fallback / Approval / QA成果物は Governance Layer の重要資産として残る。
- Sprint 8では、既存 `agent_output.json` 系成果物を新しい Governance Schema にどう対応させるかを整理する。

この整理により、既存PoCを全面廃棄するのではなく、価値のある成果物や知見を Governance Layer 側へ載せ替えていく方針が明確になった。

## 6. Sprint 8への引き継ぎ

Sprint 8では、次の内容を中心に整理する。

- 既存AIスクラムチーム成果物と新Governance Schemaの対応表を作る。
- Runtime / Evidence / Audit Eventへの変換方針を明確にする。
- Human Summaryの新schema対応方針を整理する。
- 既存Orchestrator / Development Agentを凍結する範囲を整理する。
- 将来Adapter化する範囲を整理する。

Sprint 7でスキーマの受け皿が定義できたため、Sprint 8では「何をどう移すか」を具体化するフェーズに進める。

## 7. テスト結果

```text
tests/test_governance_schemas.py: 51 passed
pytest全体: 144 passed
```

## 8. 完了判定

```text
Sprint 7は、AI Development Governance Layer MVP のSchema First段階として完了。
Governance Schema / Example JSON / Validation Test が揃い、
Sprint 8で既存資産との対応表・移行設計へ進む準備ができた。
```
