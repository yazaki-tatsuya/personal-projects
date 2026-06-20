# Sprint 8 Completion Summary: Existing Asset Mapping / Migration Design

## 1. Sprint 8の目的

- Sprint 7で定義した Governance Schema に対し、既存AIスクラムチームPoC資産をどう載せ替えるか整理する。
- 既存資産を捨てず、Governance Layer の設計資産として再解釈する。
- 外部Executor取り込みPoCへ進む前に、既存成果物・実行文脈・証跡・品質・承認・Policy・Adapter境界を整理する。

Sprint 8は、Schema First で定義した受け皿に対して、既存PoCで蓄積してきた成果物や実行知見をどう移し替えるかを整理するフェーズだった。主眼は、旧来の `agent_output.json` 系成果物をそのまま延命することではなく、どの情報を Runtime / Evidence / Audit Event / QA Result / Policy Decision / Approval / Human Summary に分離して残すべきかを明確にし、Governance Layer MVP の移行設計を固めることにあった。

## 2. Sprint 8で完了した成果物

- `docs/governance/10_existing_artifact_mapping.md`

  - 既存 `agent_output.json` 系成果物と新 Governance Schema の対応表を整理。
  - 旧成果物を変換・分割・併存のどれで扱うかを明確化した。

- `docs/governance/11_runtime_evidence_audit_mapping.md`

  - Runtime / Evidence / Audit Event への情報分離方針を整理。
  - 実行条件、採用根拠、時系列監査イベントの責務境界を定義した。

- `docs/governance/12_human_summary_qa_policy_mapping.md`

  - Human Summary / QA Result / Policy Decision / Approval の責務境界を整理。
  - 人間向け説明、品質判定、統制判断、人間承認を分離して扱う方針を明確化した。

- `docs/governance/13_agent_freeze_adapter_strategy.md`

  - 既存Agent実装の凍結範囲と将来Adapter化方針を整理。
  - Executor / Connector / DevOps / Audit Store / LLM Adapter の境界を定義した。

## 3. Sprint 8で整理したこと

Sprint 8では、主に以下を整理した。

- 既存 `agent_output.json` 系成果物の意味
  - `task_breakdown.agent_output.json` や `implementation_plan.agent_output.json` は、単なる成果物本文ではなく、runtime情報やevidence情報も抱え込んでいることを明確化した。
- 既存成果物と新 Governance Schema の対応関係
  - 旧成果物を `ai_artifact`、`runtime`、`evidence`、`qa_result`、`policy_decision`、`approval`、`audit_event` にどう分割・変換・併存させるかを整理した。
- Runtime / Evidence / Audit Event の責務境界
  - Runtime は「この実行はどういう条件で走ったか」、Evidence は「なぜ採用できるのか」、Audit Event は「いつ何が起きたか」を表す方針を明確化した。
- Human Summary / QA Result / Policy Decision / Approval の責務境界
  - Human Summary は「人間が読む説明」、QA Result は「品質上通してよいか」、Policy Decision は「統制上許可してよいか」、Approval は「人間が承認したか」として分離した。
- QA / Review / Acceptance を広義の quality gate として扱う方針
  - `qa_report.md`、`code_review.md`、`acceptance_check.json`、`test_result.json` を、形式差はあっても `qa_result` 中心に束ねる方針を整理した。
- Policy Decision と Approval を分離して扱う方針
  - 統制判断と人間承認は別物であり、Policy上の allowed が Approval を代替せず、Approval も Policy の自動解除を意味しないことを明確化した。
- Human Summaryは当面Markdownとして維持する方針
  - 読みやすさと説明責任を優先し、Human Summary はすぐにschema化せず Markdown のまま維持することを確認した。
- 既存Agent実装は参照実装・凍結寄りとして扱う方針
  - Orchestrator Agent や Development Agent を今後の主役として高度化し続けるのではなく、外部Executor取り込み時の参照実装として扱う方針を整理した。
- Executor / Connector / DevOps / Audit Store / LLM Adapter の境界
  - どの責務を将来Adapterへ切り出し、どの責務を Governance Schema 側に残すかを整理した。
- Sprint 9ではまずCline実行ログ / git diff / pytest結果をファイルベースで取り込む方針
  - いきなりAPI連携せず、まずは外部Executor結果をファイルベース・サンプルベースで正規化する段階へ進む方針を明確化した。

## 4. 既存AIスクラムチーム資産の扱い

| 既存資産 | 今後の扱い | 理由 |
| ------------------------ | ----------------------------- | --------------------------- |
| Orchestrator Agent | 参照実装・凍結寄り | 自作Agent本体を高度化し続けないため |
| Development Agent | 参照実装・凍結寄り | 既存AI開発ツールを下位Executorとして扱うため |
| LLMClient | LLM Adapterの原型 | LLM呼び出し抽象化の考え方を活かせるため |
| AgentRuntime / Runtime | 継続資産 | 実行文脈の説明責任に必要 |
| Evidence | 継続資産 | 採用根拠・証跡に必要 |
| Mapper | 継続資産 | 非構造出力を安全に扱うため |
| Fallback | 継続資産 | 失敗時に安全側へ倒すため |
| Human Summary | 継続資産 | 人間PM向け説明責任の中心 |
| Audit Log | Audit Eventへ発展 | 監査証跡として必要 |
| QA / Review / Acceptance | QA Resultへ発展 | quality gateとして必要 |
| Policy / Approval | Policy Decision / Approvalへ発展 | 禁止操作・人間承認を扱うため |
| TestRunner環境分離 | 継続資産 | 実API混入防止に必要 |

Sprint 8での整理により、既存AIスクラムチームPoC資産は「残すもの」と「凍結寄りにするもの」が明確になった。既存実装を全面的に廃棄するのではなく、Governance Layer の説明責任・監査性・安全設計に寄与する要素を継続資産として活かし、AIコーディング本体としての高度化は止める、という位置づけである。

## 5. Governance Schemaへの載せ替え方針

| 新 Governance Schema | 主な受け皿 | Sprint 8での方針 |
| ----------------------------- | ---------------- | ------------------------------------------------------- |
| `runtime.schema.json` | 実行文脈 | 実行モード、外部API有無、fallback有無、executor情報を保持 |
| `evidence.schema.json` | 判断・採用根拠 | mapper結果、fallback理由、diff/test参照などを保持 |
| `approval.schema.json` | 人間PM承認 | 承認状態、承認範囲、承認条件を保持 |
| `audit_event.schema.json` | 時系列監査イベント | 1イベント1行のJSONLを想定 |
| `ai_artifact.schema.json` | AI/Executor生成成果物 | task breakdown / implementation plan / diff summary等を保持 |
| `policy_decision.schema.json` | 統制判断 | 禁止操作・許可操作・承認条件を保持 |
| `qa_result.schema.json` | quality gate | test / qa / review / acceptance結果を保持 |

この載せ替え方針の中心は、旧成果物を丸ごと1対1で移すことではなく、責務ごとに分割して正規化することにある。特に `task_breakdown.agent_output.json` や `implementation_plan.agent_output.json` のように、成果物本文・実行文脈・採用根拠が同居していたものは、Governance Layer 側では複数schemaへ分離して扱う前提を固めた。

## 6. Adapter化方針

| Adapter | 対象候補 | Sprint 8での方針 |
| ------------------- | ------------------------------------------------------ | ----------------------------------------------- |
| Executor Adapter | Cline / Claude Code / Cursor / Codex / GitHub Copilot | まずはファイルベースで外部Executor結果を取り込む |
| Connector Adapter | MCP / n8n / Dify / Workato / iPaaS / 社内API | 将来候補として保持し、個人PoCでは依存しない |
| DevOps Adapter | GitHub / GitHub Actions / Azure DevOps | commit/push/merge/実PRは現PoCでは禁止し、将来連携候補にする |
| Audit Store Adapter | JSONL / DB / DWH / SIEM / 監査基盤 | 当面はローカルJSONLで十分、将来差し替え可能にする |
| LLM Adapter | OpenAI / Anthropic / Gemini / Azure OpenAI / Local LLM | 既存LLMClientの考え方を活かしつつ、raw prompt/responseは保存しない |

Sprint 8では、Adapterを実装するのではなく、どこを差し替え可能境界として定義するかを整理した。重要なのは、各Adapterの出力先をツール固有形式にせず、最終的に Runtime / Evidence / AI Artifact / Policy Decision / Approval / QA Result / Audit Event へ正規化する前提を維持することである。

## 7. Sprint 8でまだやっていないこと

- 変換ロジックの実装
- Adapter実装
- 外部Executor連携
- Cline / Claude Code / Cursor / Codex / GitHub Copilot のAPI連携
- GitHub / Azure DevOps との実DevOps連携
- Workato / MCP / iPaaS との実Connector連携
- `jsonschema` による完全validation
- 新repo化判断
- commit / push / merge / 実PR作成
- Azure / SaaS / DB / 本番操作

Sprint 8はあくまで Existing Asset Mapping / Migration Design 段階であり、まだ変換・接続・自動化の段階には進んでいない。ここで優先したのは、外部Executorを取り込む前に責務境界と移行方針を固定することだった。

## 8. Sprint 9への引き継ぎ

Sprint 9では、以下を行う方針として引き継ぐ。

- 外部Executor取り込みPoCを行う。
- 最初の候補は Cline実行ログ / git diff / pytest結果 とする。
- API連携ではなく、まずはファイルベース・サンプルベースで取り込む。
- 取り込んだ結果を以下へ正規化する。

  - `runtime.json`
  - `evidence.json`
  - `audit_event.jsonl`
  - `ai_artifact.json`
  - `qa_result.json`
  - `human_summary.md`

- 外部Executorの「成功」は、そのままGovernance Layer上の承認済みとは見なさない。
- Policy Decision / Approval / QA Result / Evidence / Audit Event を通して、人間PMが判断できる形にする。
- Sprint 9の主張は「自作Agentがコードを書ける」ではなく、「既存AI開発ツールの結果をGovernance Layerに載せられる」である。

Sprint 8の成果により、Sprint 9では「何を作るか」より先に「どう正規化するか」が明確な状態で外部Executor取り込みPoCへ進める。つまり、Cline 等の出力を raw のまま保管して終わるのではなく、Governance Layer の各schemaに沿って説明可能・監査可能な形へ再構成することが次の主題になる。

## 9. テスト結果

```text
pytest全体: 144 passed
```

Sprint 8 Task 5 では実装コードやschema自体は変更していないため、新たな挙動追加は行っていない。完了サマリ文書の作成と README の最小更新を行うタスクとして、既存のテスト実績値を引き続き参照する。

## 10. 完了判定

```text
Sprint 8は、AI Development Governance Layer MVP の Existing Asset Mapping / Migration Design 段階として完了。
既存AIスクラムチームPoC資産を Governance Layer のschema群へ載せ替える方針、
既存Agent実装の凍結範囲、将来Adapter化範囲が整理された。
これにより、Sprint 9で外部Executor結果を取り込み、Runtime / Evidence / Audit / QA / Human Summaryへ正規化するPoCへ進む準備ができた。
```
