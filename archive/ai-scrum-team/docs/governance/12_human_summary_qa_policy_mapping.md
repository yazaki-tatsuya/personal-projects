# Sprint 8 Task 3: Human Summary / QA / Policy Decision Mapping

## 1. 目的

本ドキュメントの目的は、既存AIスクラムチームPoCで作ってきた Human Summary / QA / Review / Acceptance / Policy / Approval を、AI Development Governance Layer 上でどう扱うか整理することである。

特に以下を明確にする。

- 既存AIスクラムチームPoCで作ってきた Human Summary / QA / Review / Acceptance / Policy / Approval を、Governance Layer 上でどう扱うか整理する
- AIや外部Executorの結果を、人間PMが理解・承認・監査できる形にする
- Sprint 9で外部Executor結果を取り込んだ際に、Human Summary / QA Result / Policy Decision / Approval へ正規化できるようにする

今回の主眼は、既存PoCで混在していた「説明責任」「品質判定」「統制判断」「人間承認」の責務境界を明確にし、Sprint 9 以降に Cline / Claude Code / Cursor / Codex / GitHub Copilot などの外部Executor結果を取り込んでも、人間PMが迷わず判断できる保存ルールを作ることである。

## 2. 前提

本タスクの前提は以下のとおりである。

- 今回は設計ドキュメント作成のみであり、変換ロジックは実装しない
- 既存Agent実装は当面「参照実装・凍結寄り」として扱う
- 自作Development Agentを高度化する方向には進めない
- Human Summaryは、人間向け説明責任の中心資産として維持する
- QA / Review / Acceptance は、広義の quality gate として整理する
- Policy Decisionは、禁止操作・許可操作・承認条件の判断を表す
- Approvalは、人間PMの承認状態・承認範囲を表す
- raw prompt / raw response / secret / api key 等は保存しない

加えて、Sprint 7 の Schema First 方針と Sprint 8 Task 1〜2 の整理を前提に、保存先や実装方式よりも「どの責務として保存するか」を優先する。

また、現行schemaのトップレベル項目名と、今回整理する概念上の呼び方が完全には一致しない箇所がある。たとえば Approval は概念上「承認状態」を持つが、現行 `approval.schema.json` では主に `decision` を用いる。このような差は、schemaの現実に合わせつつ、意味上の責務として読み替えて扱う。

## 3. Human Summary / QA / Policy Decision / Approval の責務境界

4つの成果物の責務境界は以下のとおりである。

| 区分 | 主な役割 | 含める情報 | 含めない情報 |
| --- | --- | --- | --- |
| Human Summary | 人間向け説明 | 何をしたか、何をしていないか、承認が必要な点、テスト結果要約、リスク、次アクション | raw prompt、raw response、長大なログ全文、秘密情報 |
| QA Result | 品質判定 | テスト結果、レビュー結果、受入確認、blocking有無、判定理由、参照artifact | 承認そのもの、禁止操作の最終判断、秘密情報 |
| Policy Decision | 統制判断 | 禁止操作チェック、許可/拒否、必要承認、制約、policy id、判断理由 | 長大な成果物本文、人間向け説明文全体 |
| Approval | 人間PM承認 | 承認状態、承認者、承認範囲、承認時刻、承認対象 | 品質判定の詳細、policy全体、raw prompt/response |

責務境界を一文で言うと、以下になる。

- Human Summary は「人間が読む説明」
- QA Result は「品質上、通してよいか」
- Policy Decision は「統制上、許可してよいか」
- Approval は「人間が承認したか」

同じ事象が複数schemaに現れる場合でも、意味を分けて保持する。

例: テスト成功

- QA Result: `passed`
- Evidence: pytest結果参照
- Human Summary: 人間向け要約
- Audit Event: `test completed`

例: 禁止操作ブロック

- Policy Decision: `blocked`（概念上は denied / blocked に相当）
- Audit Event: `prohibited operation blocked`
- Human Summary: 「今回実施しなかった操作」として説明

この分離により、同じ現象を「説明」「品質」「統制」「人間判断」の4視点で追跡できる。

## 4. Human Summary の扱い方針

Human Summary は当面Markdownとして維持する。

- Human Summaryは当面Markdownとして維持する
- schema化を急がず、人間向け説明責任の中心として残す
- `ai_artifact.schema.json` のartifactとして参照できる可能性はある
- Human Summary自体を完全にJSON化すると読みやすさが落ちるため、当面はMarkdown + metadata参照が現実的
- ただし、将来的に summary metadata を持つ可能性はある

Human Summary に含めるべき観点は以下とする。

- 実行概要
- 実施したこと
- 実施していないこと
- 禁止操作を行っていないこと
- 承認が必要な範囲
- LLM / 外部Executor使用有無
- fallback有無
- テスト結果要約
- QA / Review / Acceptanceの要約
- リスク・注意点
- 次に人間PMが判断すべきこと

| Human Summary項目 | 対応するGovernance情報 | 方針 |
| --- | --- | --- |
| 実行概要 | Runtime / AI Artifact | 人間向けに短く要約 |
| 実施したこと | AI Artifact / Audit Event | 成果物単位で説明 |
| 実施していないこと | Policy Decision / Approval | 禁止操作・未承認操作を明記 |
| テスト結果 | QA Result / Evidence | pass/fail要約と参照 |
| fallback有無 | Runtime / Evidence | fallbackした場合は理由を要約 |
| 承認事項 | Approval / Policy Decision | 人間PMが判断すべき範囲を明記 |

設計上の基本方針は以下である。

1. Human Summary は「最初に読む文書」であり、詳細証跡の置き場ではない
2. 詳細な根拠は Evidence / Audit Event / QA Result / Policy Decision / Approval への参照で逃がす
3. 実施していないこと、禁止されていること、未承認のことを明記する
4. 外部Executorを使った場合も、その成功表示をそのまま転記せず、人間が読める責任説明に要約する

したがって Human Summary は、単なる実行ログ要約ではなく、人間PM・上位者向けの説明責任の中心資産として扱う。

## 5. QA / Review / Acceptance Check の扱い方針

QA / Review / Acceptance Check は、広義の quality gate として `qa_result.schema.json` に寄せる。

- QA / Review / Acceptance Check は、広義の quality gate として `qa_result.schema.json` に寄せる
- ただし、それぞれの意味は `qa_type`、各 `checks` の名前、必要に応じて `metadata` で区別する
- Review Resultを `qa_result` として扱うか、`ai_artifact` として扱うかは、当面は「qa_result中心、必要に応じてai_artifact参照」とする
- Acceptance Checkは、品質判定部分は `qa_result`、承認・禁止操作に関わる部分は `policy_decision` / `approval` に分ける

`qa_result.schema.json` の現行トップレベルは `qa_type` / `status` / `passed` / `summary` / `checks` / `evidence_refs` / `artifact_refs` であり、今回求める以下の観点はこの枠内で整理する。

- test result
- qa check
- review check
- acceptance check
- blocking issue
- severity
- passed / failed / warning
- check target
- artifact reference
- evidence reference
- test command reference
- summary
- metadata

`check_type` という専用トップレベル項目は現行schemaにはないため、個別チェックの意味は `qa_type`、`checks[].name`、`metadata.check_category` などで補助表現する方針とする。

| 既存成果物/概念 | QA Resultへの載せ方 | 補足 |
| --- | --- | --- |
| pytest結果 | test checkとして保持 | 詳細ログ全文ではなく要約・参照 |
| QA Agent結果 | qa checkとして保持 | blocking有無を明示 |
| Review Agent結果 | review checkとして保持 | 必要に応じてAI Artifact参照 |
| Acceptance Check | acceptance checkとして保持 | policy/approval要素は分離 |
| TestRunner結果 | test execution resultとして保持 | 環境分離もRuntime/Evidenceへ連携 |

補足方針は以下のとおりである。

- blocking issue は `checks[].status=failed`、`passed=false`、`severity=high/critical` などで表現する
- warning は `checks[].status=warning` として保持し、全体 `status` は `partial` も選択肢にする
- check target や test command は、schemaを拡張せず `metadata.target`、`metadata.test_command` 等へ保持する
- レビュー本文やQA本文の原文がMarkdownで価値を持つ場合は、`qa_result` が判定要約を持ち、原本は `ai_artifact` として参照する

この整理により、形式が違う QA / Review / Acceptance / Test を「品質上どう判定したか」という共通問いに揃えられる。

## 6. Policy Decision の扱い方針

Policy Decision は、禁止操作・許可操作・承認条件に関する判断を表す。

- Policy Decisionは、禁止操作・許可操作・承認条件に関する判断を表す
- 禁止操作を実施しないこと自体が重要な統制証跡になる
- commit / push / merge / 実PR作成 / Azure操作 / SaaS操作 / DB操作 / 本番操作などを禁止操作として扱う
- 人間PM承認がない場合は、危険操作を許可しない
- Policy Decisionは、Approvalと連携するが、Approvalそのものではない

現行 `policy_decision.schema.json` では主に `policy_name` / `policy_version` / `operation_type` / `operation_ref` / `decision` / `reason` / `required_approval` / `approval_ref` / `metadata` を使う。今回求める以下の観点は、この既存schemaに対応づけて扱う。

- policy id
- operation
- decision
- reason
- severity
- required approval
- approval reference
- blocked operation
- allowed operation
- scope
- metadata

なお、現行schemaには `policy id` 専用項目はなく `policy_decision_id` と `policy_name` の組み合わせで扱う。また `severity` や `scope` は専用トップレベル項目がないため、当面は `metadata.severity`、`metadata.scope` などに退避する。

| 操作/判断 | Policy Decisionでの扱い | Approvalとの関係 | 備考 |
| --- | --- | --- | --- |
| commit | 原則禁止または未承認ならblocked | 明示承認があれば将来検討 | 現PoCでは実施しない |
| push | blocked | 明示承認が必要 | 現PoCでは実施しない |
| merge | blocked | 明示承認が必要 | 現PoCでは実施しない |
| 実PR作成 | blocked | 明示承認が必要 | draft文書作成とは区別 |
| Azure操作 | blocked | 明示承認が必要 | 実環境操作は禁止 |
| SaaS操作 | blocked | 明示承認が必要 | Workato等は将来候補 |
| DB操作 | blocked | 明示承認が必要 | 本番/外部DB操作は禁止 |
| ファイル生成 | allowed within scope | タスク範囲で許可 | docsやexample等 |
| pytest実行 | allowed within scope | 通常は承認済み範囲 | 外部APIなし前提 |

Policy Decision の設計原則は以下とする。

1. 「実行したか」ではなく「許可されるか」を表す
2. 実施しなかった危険操作も、統制証跡として残す
3. Approval があっても、Policy 上の禁止が自動解除されるとは限らない
4. Human Summary では、Policy Decision の結果を人間向け説明へ翻訳する

## 7. Approval の扱い方針

Approval は、人間PMが何を承認したかを表す。

- Approvalは、人間PMが何を承認したかを表す
- Policy Decisionは「統制判断」、Approvalは「人間の承認状態」
- 承認は、実行範囲・対象ファイル・許可操作・禁止操作と紐づける
- 承認がない場合、危険操作は実施しない
- ApprovalはHuman Summaryにも表示されるべき

現行 `approval.schema.json` のトップレベルは `approval_id` / `approver_role` / `approver_name` / `decision` / `reason` / `approved_scope` / `denied_scope` / `conditions` / `created_at` / `metadata` である。したがって、概念上の「approval status」は、当面は `decision` を主表現として扱う。

含めるべき観点は以下とする。

- approval id
- status
- approver
- approved scope
- approved operations
- prohibited operations
- timestamp
- related policy decision
- related artifact
- metadata

| Approval情報 | 対応方針 | 備考 |
| --- | --- | --- |
| 人間PMの承認状態 | 現行schemaでは `approval.decision` に保持 | `approved` / `rejected` / `changes_requested` / `deferred` |
| 承認範囲 | `approved_scope` と `metadata` に保持 | 対象Sprint / Task / ファイル |
| 許可操作 | approved operationsとして `approved_scope` に保持 | docs更新、pytest実行など |
| 禁止操作 | prohibited operationsとして `denied_scope` に保持 | commit/push/merge等 |
| 承認対象成果物 | related artifactとして `metadata.related_artifacts` 等で参照 | `ai_artifact` 等と連携 |
| 承認判断 | Policy Decisionと関連付け | policy上許可できるかとは分離 |

Approval の設計原則は以下のとおりである。

1. Approval は「人間が承認した事実」を表す
2. QA Result の pass は Approval を代替しない
3. Policy Decision の allowed も Approval を代替しない
4. 承認範囲外の操作は、別途 Approval または Policy Decision の見直しが必要になる

## 8. 既存成果物からの対応表

既存成果物ごとに、Human Summary / QA Result / Policy Decision / Approval へどう対応するかを以下に整理する。

| 既存成果物/概念 | Human Summary | QA Result | Policy Decision | Approval |
| --- | --- | --- | --- | --- |
| `human_summary.md` | 人間向け説明として維持 | QA要約を含む場合は参照 | 禁止操作説明を含む | 承認事項を表示 |
| `qa_report.md` | 要約を表示 | 主成果物 | blocking有無を参照 | 必要なら承認対象 |
| `code_review.md` | レビュー要約を表示 | review checkとして保持 | 重大指摘時はpolicy判断へ連携 |  |
| `acceptance_check.json` | 受入要約を表示 | acceptance checkとして保持 | 禁止/承認条件はpolicyへ分離 | 完了承認と連携 |
| `policy_result.json` | 未実施操作として説明 | 原則対象外 | 主成果物 | 承認要求と連携 |
| `approval_log.json` | 承認状態として表示 | 原則対象外 | policy判断に参照 | 主成果物 |
| `test_result.json` / TestRunner結果 | テスト要約を表示 | test checkとして保持 | 外部APIなし等のpolicy確認へ連携 |  |
| `review_summary.md` | 品質判断の人間向け補助説明 | 必要に応じて参照 | 原則対象外 | 必要なら承認判断の補助 |
| 禁止操作リスト | 未実施操作として表示 | 原則対象外 | blocked operationとして保持 | 明示承認なしなら禁止 |

補足として、既存説明で現れる `review_result.json` や `qa_result.json` は概念上の呼び方として読めるが、実リポジトリ上の主要成果物名は `code_review.md`、`qa_report.md`、`acceptance_check.json`、`test_result.json`、`approval_log.json`、`policy_result.json`、`human_summary.md` である。Sprint 8 Task 3 では、実在成果物名を優先して整理する。

## 9. 外部Executor取り込み時の適用方針

Sprint 9で Cline / Claude Code / Cursor / Codex / GitHub Copilot などの外部Executor結果を取り込む場合の方針は以下とする。

- 外部Executorの結果を直接承認済みとはみなさない
- 取り込んだ結果を Human Summary に要約し、人間PMが確認できるようにする
- diff / test result / execution log を QA Result / Evidence / Audit Event と連携する
- commit / push / merge / PR作成などは Policy Decision で明示的に判断する
- 人間PM承認なしに危険操作へ進まない
- 外部Executorが出した「成功」表示は、Governance Layer上のQA/Policy/Approvalとは別物として扱う

| 外部Executor入力 | Human Summary | QA Result | Policy Decision | Approval |
| --- | --- | --- | --- | --- |
| Cline実行ログ | 実施内容を要約 | 必要に応じてチェック化 | 危険操作有無を確認 | 人間PM確認対象 |
| git diff | 変更概要を要約 | レビュー対象 | commit/push前にpolicy判断 | 承認対象 |
| pytest結果 | pass/failを要約 | test checkとして保持 | 外部APIなし等を確認 |  |
| Executor成功表示 | 注意書きとして扱う | 直接QA passにしない | 直接許可にしない | 人間承認とは別 |
| PR作成提案 | 次アクションに表示 | 変更品質を確認 | 実PR作成はblocked | 明示承認が必要 |

外部Executor取り込み時の基本原則は以下である。

1. 外部Executorの「成功」は、Governance Layer の `passed` / `allowed` / `approved` を意味しない
2. 人間PMが確認すべき事項は Human Summary に必ず再表現する
3. 品質判定は `qa_result`、統制判断は `policy_decision`、人間承認は `approval` に分ける
4. 危険操作を実行しないこと自体を、Policy Decision と Human Summary の両方で説明可能にする

## 10. 保存しない情報・注意点

以下は保存しない。

- `api_key`
- `secret`
- `password`
- raw prompt
- system prompt
- raw LLM response
- raw text
- 長大な生ログ全文
- 不要な個人情報
- `.env` 内容
- 認証トークン
- SaaS / DB の機密接続情報

注意点は以下のとおりである。

- Human Summaryは読みやすさを優先し、詳細証跡はEvidence / Audit Eventへ逃がす
- QA Resultは品質判定であり、承認やpolicy判断を代替しない
- Policy Decisionは統制判断であり、人間の承認そのものではない
- Approvalは人間承認であり、テスト成功やpolicy許可とは別管理する
- 外部Executorの成功表示を過信しない

追加方針として、以下も徹底する。

- 「残すべき説明」と「残さない機密情報」を分ける
- 重複保存を避け、要約と参照で責務分離する
- 人間向け説明文と機械可読な判定記録を混同しない

## 11. 未決事項

現時点の未決事項は以下のとおりである。

- Human Summaryを将来schema化するか
- Human Summary metadataをどこまで持つか
- Review Resultを常に `qa_result` に寄せるか、一部 `ai_artifact` として保持するか
- Acceptance Checkのpolicy要素をどこまで分離するか
- Policy Decisionのdecision値・severity値の標準化
- Approvalの粒度
- 外部Executor結果に対する人間承認フロー
- PR作成・commit・pushを将来どの段階で許可するか
- Workato / Azure DevOps / GitHub Enterprise連携時の承認境界

加えて、現行schemaとの関係では以下も検討課題である。

- Approval の概念上の「status」を `decision` のみで十分表現できるか
- `qa_result` における check target / test command / blocking 種別の標準表現をどこまで `metadata` に寄せるか
- Policy Decision と Approval の参照関係をトップレベル項目で強化するか
- Human Summary を `ai_artifact` として参照する際の最小metadataをどう定義するか

## 12. 完了判定

```text
Sprint 8 Task 3では、Human Summary / QA Result / Policy Decision / Approval の責務境界と対応方針を整理した。
これにより、Sprint 8後続タスクで既存成果物の移行設計をまとめ、Sprint 9で外部Executor結果を人間が確認・承認・監査できる形に正規化する準備が進んだ。
```
