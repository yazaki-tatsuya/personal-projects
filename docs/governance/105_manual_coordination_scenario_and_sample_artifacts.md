# Manual Coordination Scenario and Sample Artifacts

> この文書は Human PM 向けの日本語 canonical 文書です。
> Sprint 15 / Phase 4 Task 4 の docs-only validation 成果物として、Task 1〜3 で定義した coordination 設計を 1 つの固定 manual scenario と minimal sample artifact bundle に通し、設計同士が実際につながることを検証します。
> この文書自体は Schema でも runtime 実装でも approval でも execution authorization でもありません。

## 1. 目的と status

この文書は Sprint 15 / Phase 4 Task 4 の docs-only validation 成果物です。

本 Task の目的は次のとおりです。

* Sprint 15 Task 1〜3 で定義した coordination 設計を、1 つの固定 manual scenario へ通して接続性を確認する。
* 5 core sample artifact により、plan / handoff / event / current status / Human PM readable summary が相互参照可能であることを確認する。
* requester / assignee、handoff status、run state、Human PM judgment 境界、External Executor 境界が混線しないことを確認する。
* missing evidence / conflict / forbidden action の例外時に fail-closed を説明できることを確認する。

この文書で明示的に維持すること:

* sample artifact は illustrative であり Schema ではない。
* runtime 実装ではない。
* approval でも execution authorization でもない。
* Human PM final authority を維持する。

## 2. Scope / non-scope

### Scope

* 1 normal scenario
* 5 core sample artifacts
* cross-artifact traceability
* manual state walk-through
* 3 exception overlays
* Task 4 validation findings

### Non-scope

* Schema
* validator 実装
* generator
* CLI
* runtime
* actual agent execution
* actual retry
* actual parallel execution
* External Executor invocation
* Formal Approval
* Azure / SaaS / DB / production 操作

## 3. Fixed terminology and invariants

### Handoff actor

```text
requester = from_role
assignee = to_role
```

### Handoff status

```text
draft
requested
awaiting_receiver
accepted
rejected
blocked
in_progress
completed_by_assignee
verified_by_requester
cancelled
superseded
```

### Coordination run state

```text
draft
awaiting_human_start
ready
assigned
in_progress
handoff_pending
review_pending
completed_by_agent
human_decision_required
needs_revision
blocked
deferred
cancelled
accepted_by_human_pm
superseded
```

### Human PM outcomes

```text
proceed
proceed_with_conditions
request_revision
request_missing_evidence
defer
stop
reject
```

### 必須境界

```text
completed_by_assignee
≠ completed_by_agent
≠ accepted_by_human_pm
≠ Formal Approval
```

```text
verified_by_requester
≠ Human PM acceptance
≠ Formal Approval
```

## 4. Scenario overview

| Item | Value |
| --- | --- |
| scenario_id | `S15-T4-SCENARIO-001` |
| coordination_run_id | `CRUN-S15-T4-001` |
| task_id | `TASK-S15-T4-001` |
| scenario name | External Executor completion review and next-instruction preparation |
| input references | `runtime_ref`, `evidence_ref`, `audit_ref`, `git_diff_ref`, `test_result_ref`, `acceptance_criteria_ref`, `completion_report_ref` |
| roles | Human PM, Coordination Controller / Orchestrator, Summary AI, QA AI, Policy AI, PM Assistant AI, Prompt Creation AI, Human-controlled External Executor |
| expected outputs | specialist output refs、PM briefing ref、run-level completion claim、Human PM acceptance ref、next prompt candidate ref、external handoff request ref |
| prohibited actions | External Executor 自動起動、prompt 本文保存、Human PM 判断本文の代筆、Formal Approval 擬制、`approval.json` 更新 |
| completion condition | 5 core artifact 上で `accepted_by_human_pm` と `external_executor_status=not_started` を両立して説明できる |

## 5. Role assignment matrix

| Role | Assigned responsibility | Input refs | Expected output refs | Forbidden actions | Authority boundary |
| --- | --- | --- | --- | --- | --- |
| Human PM | Start Gate、final coordination acceptance、External Executor への最終投入判断 | `start_gate_ref`、`human_pm_acceptance_ref`、`pm_briefing_ref`、source artifact refs | `start_gate_ref`、`human_pm_acceptance_ref` | AI judgment の自動採用、Formal Approval の省略 | final authority を持つ唯一の role。AI は reference のみ扱う |
| Coordination Controller / Orchestrator | plan 宣言、role assignment、handoff 契約、dependency 評価、conflict visibility、run-level completion guard 評価 | fixed scenario inputs、specialist output refs、Human PM refs | `coordination_plan.json`、handoff records、event history、status view、external handoff request ref | specialist 成果物の代作、自動 approval、自動 external execution | `completed_by_agent` を適用できるが `accepted_by_human_pm` は適用しない |
| Summary AI | artifact inventory、missing / unknown visibility、completion report 要点化 | `runtime_ref`、`evidence_ref`、`audit_ref`、`completion_report_ref` | `summary_output_ref` | approval 判断、QA / Policy 判断、executor 起動 | summary specialist に限定 |
| QA AI | test / scope / evidence 整合確認 | `git_diff_ref`、`test_result_ref`、`acceptance_criteria_ref`、`evidence_ref` | `qa_output_ref` | approval 判断、Policy 判断、prompt 作成 | QA specialist に限定 |
| Policy AI | forbidden action / approval boundary / audit 観点確認 | `audit_ref`、`git_diff_ref`、`acceptance_criteria_ref`、`completion_report_ref` | `policy_output_ref` | approval 判断、QA 判断、executor 起動 | Policy specialist に限定 |
| PM Assistant AI | Summary / QA / Policy を統合し PM briefing ref を生成 | `summary_output_ref`、`qa_output_ref`、`policy_output_ref` | `pm_briefing_ref` | Human PM judgment の代筆、specialist note の上書き | integrated briefing 作成に限定 |
| Prompt Creation AI | Human PM acceptance 後に next prompt candidate ref を生成 | `human_pm_acceptance_ref`、`pm_briefing_ref`、allowed / forbidden scope refs | `next_prompt_candidate_ref` | prompt 自動投入、scope 拡大、executor 起動 | candidate 作成に限定 |
| Human-controlled External Executor | Human PM が採用した instruction のみ将来実行し得る | `external_handoff_request_ref`、Human PM explicit action | この scenario では output なし | 自動開始、approval claim | 今回は `not_started` のまま停止 |

## 6. Manual state walk-through

| Step | Run state before | Action | Primary actor | Handoff status | Dependency result | Event candidate | Run state after | Human PM involvement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `draft` | plan draft を作成し Start Gate request を準備する | Coordination Controller | n/a | plan declaration 準備完了 | `plan_created` / `start_gate_requested` | `awaiting_human_start` | まだ判断前 |
| 2 | `awaiting_human_start` | Human PM Start Gate reference を記録する | Human PM | n/a | Human PM start dependency satisfied | `human_decision_referenced` | `ready` | 必須 |
| 3 | `ready` | Summary / QA / Policy の assignment を確定する | Coordination Controller | 3 handoff が `requested` 準備 | role assignment satisfied | `role_assigned` | `assigned` | Start Gate の outcome を前提 |
| 4 | `assigned` | 3 specialist handoff を parallelizable として開始する | Coordination Controller | H001〜H003 が `requested` → `accepted` → `in_progress` | required inputs satisfied | `handoff_requested` / `handoff_accepted` | `handoff_pending` | 追加判断不要 |
| 5 | `handoff_pending` | specialist outputs を個別 artifact ref として完了する | Summary AI / QA AI / Policy AI | H001〜H003 が `completed_by_assignee` | specialist outputs available | `handoff_completed` | `handoff_pending` | blocked ならのみ介入 |
| 6 | `handoff_pending` | requester 側が contract 充足を確認する | Coordination Controller | H001〜H003 が `verified_by_requester` | acceptance checks satisfied | `dependency_evaluated` | `review_pending` | 不要 |
| 7 | `review_pending` | cross-note / conflict check を実施する | Coordination Controller | n/a | no open conflict / no missing hard evidence | `dependency_evaluated` | `review_pending` | conflict 時のみ必須 |
| 8 | `review_pending` | PM Assistant AI へ handoff する | Coordination Controller | H004 が `requested` → `accepted` → `in_progress` | specialist bundle satisfied | `handoff_requested` | `review_pending` | 不要 |
| 9 | `review_pending` | PM briefing reference を生成する | PM Assistant AI | H004 が `completed_by_assignee` → `verified_by_requester` | PM briefing source traceability satisfied | `handoff_completed` | `review_pending` | briefing は判断入口のみ |
| 10 | `review_pending` | Coordination Controller が run-level completion guard を評価する | Coordination Controller | n/a | review guard satisfied | `dependency_evaluated` | `review_pending` | 不要 |
| 11 | `review_pending` | `completed_by_agent` を適用する | Coordination Controller | n/a | run-level completion claim allowed | `coordination_completed_by_agent` | `completed_by_agent` | Human PM acceptance ではない |
| 12 | `completed_by_agent` | `human_decision_required` を起票する | Coordination Controller | n/a | Human PM decision dependency pending | `human_decision_requested` | `human_decision_required` | 次判断が必須 |
| 13 | `human_decision_required` | Human PM が `proceed` を reference として記録する | Human PM | n/a | Human PM final decision reference satisfied | `human_decision_referenced` | `human_decision_required` | 必須 |
| 14 | `human_decision_required` | `accepted_by_human_pm` を適用する | Human PM | n/a | human acceptance guard satisfied | `state_transition_applied` | `accepted_by_human_pm` | 必須 |
| 15 | `accepted_by_human_pm` | Prompt Creation AI へ handoff する | Coordination Controller | H005 が `requested` → `accepted` → `in_progress` | Human PM acceptance dependency satisfied | `handoff_requested` | `accepted_by_human_pm` | 受理後のみ許可 |
| 16 | `accepted_by_human_pm` | next prompt candidate reference を生成する | Prompt Creation AI | H005 が `completed_by_assignee` → `verified_by_requester` | prompt candidate traceability satisfied | `next_prompt_candidate_created` | `accepted_by_human_pm` | prompt 本文は保存しない |
| 17 | `accepted_by_human_pm` | Human-controlled External Executor handoff request を記録する | Coordination Controller | n/a | Human-controlled boundary maintained | `external_handoff_requested` | `accepted_by_human_pm` | Human PM の explicit action 待ち |
| 18 | `accepted_by_human_pm` | 実行せず終了する | Human PM / Controller | n/a | executor invocation intentionally absent | final current view only | `accepted_by_human_pm` | `not_started` を維持 |

## 7. Sample artifact bundle

| Artifact | Role in sample | Source-of-truth level | Notes |
| --- | --- | --- | --- |
| `coordination_plan.json` | 実行前宣言、role assignment、dependency、checkpoint を固定化 | plan declaration の canonical source | Start Gate reference を含むが approval ではない |
| `handoff_records.jsonl` | requester / assignee と handoff status の append-only 履歴 | handoff history の canonical source | `completed_by_assignee` と `verified_by_requester` を分離 |
| `coordination_events.jsonl` | run-level state、dependency、checkpoint、external handoff request の append-only 履歴 | event history の canonical source | External Executor execution event は作らない |
| `coordination_status.json` | current status view | derived current view | `completion_claim_status` と `human_acceptance_status` を分離 |
| `coordination_summary.md` | Human PM readable summary | derived human-readable view | source artifact へ戻れる relative ref を持つ |

## 8. Cross-artifact traceability matrix

| Reference / ID | Defined in | Referenced by | Expected relationship | Validation result |
| --- | --- | --- | --- | --- |
| `S15-T4-SCENARIO-001` | 全 5 artifact | 全 5 artifact | scenario identity が一致する | pass |
| `CRUN-S15-T4-001` | 全 5 artifact | 全 5 artifact | run identity が一致する | pass |
| `TASK-S15-T4-001` | 全 5 artifact | 全 5 artifact | task identity が一致する | pass |
| `H-S15-T4-001` | `handoff_records.jsonl`、`coordination_plan.json` | `coordination_events.jsonl`、`coordination_summary.md` | Controller → Summary AI handoff を追跡できる | pass |
| `H-S15-T4-002` | `handoff_records.jsonl`、`coordination_plan.json` | `coordination_events.jsonl`、`coordination_summary.md` | Controller → QA AI handoff を追跡できる | pass |
| `H-S15-T4-003` | `handoff_records.jsonl`、`coordination_plan.json` | `coordination_events.jsonl`、`coordination_summary.md` | Controller → Policy AI handoff を追跡できる | pass |
| `H-S15-T4-004` | `handoff_records.jsonl`、`coordination_plan.json` | `coordination_events.jsonl`、`coordination_summary.md` | Controller → PM Assistant AI handoff を追跡できる | pass |
| `H-S15-T4-005` | `handoff_records.jsonl`、`coordination_plan.json` | `coordination_events.jsonl`、`coordination_summary.md` | Controller → Prompt Creation AI handoff を追跡できる | pass |
| `EVT-S15-T4-023` | `coordination_events.jsonl` | `coordination_status.json` | `latest_event_id` と一致する | pass |
| `start_gate_ref` | `coordination_plan.json` | `coordination_events.jsonl`、`coordination_summary.md` | Human PM Start Gate の reference-only 接続 | pass |
| checkpoint refs (`start_gate_ref`, `human_pm_acceptance_ref`) | `coordination_plan.json` / event details | `coordination_summary.md`、`coordination_status.json` | Human PM judgment 本文を複製せず reference で戻れる | pass |
| specialist output refs (`summary_output_ref`, `qa_output_ref`, `policy_output_ref`) | `handoff_records.jsonl` / event artifact refs | `coordination_summary.md`、`coordination_plan.json` | PM briefing の入力として接続される | pass |
| `pm_briefing_ref` | `handoff_records.jsonl` / `coordination_events.jsonl` | `coordination_summary.md`、`coordination_status.json` | PM Assistant handoff 完了後に参照可能 | pass |
| `next_prompt_candidate_ref` | `coordination_events.jsonl` / `handoff_records.jsonl` | `coordination_summary.md` | Human PM acceptance 後にのみ生成される | pass |
| external handoff request ref | `coordination_events.jsonl` | `coordination_summary.md` | External Executor invocation なしで request のみ記録 | pass |

## 9. Acceptance invariant matrix

| Invariant | Evidence in sample | Result | Notes |
| --- | --- | --- | --- |
| 1. 新しい state 語彙を追加していない | run state / handoff status は固定語彙のみ使用 | pass | 補足 field はあるが state 語彙は追加していない |
| 2. requester=`from_role` | `handoff_records.jsonl` の全 handoff | pass | requester と `from_role` を併記して一致確認できる |
| 3. assignee=`to_role` | `handoff_records.jsonl` の全 handoff | pass | assignee と `to_role` を併記して一致確認できる |
| 4. assignee が `completed_by_assignee` を記録 | H001〜H005 の completion 行 | pass | actor_role は常に assignee |
| 5. requester が `verified_by_requester` を記録 | H001〜H005 の verification 行 | pass | actor_role は Controller |
| 6. Coordination Controller だけが `completed_by_agent` を適用 | `coordination_events.jsonl` EVT-S15-T4-017 | pass | actor_role は Coordination Controller / Orchestrator |
| 7. Human PM だけが `accepted_by_human_pm` を trigger | EVT-S15-T4-020 | pass | actor_role は Human PM |
| 8. Human PM decision ref 前に accepted へ進まない | EVT-S15-T4-019 → EVT-S15-T4-020 の順序 | pass | decision reference 後に state transition |
| 9. Formal Approval を生成しない | 5 artifact すべてに approval artifact 不在 | pass | `approval.json` を参照しても生成・更新しない |
| 10. External Executor を自動起動しない | `external_executor_status=not_started`、final event details | pass | execution event 不在 |
| 11. event history と current status を分離 | `coordination_events.jsonl` と `coordination_status.json` を分離 | pass | status は derived view |
| 12. raw prompt / raw response / secret を保存しない | 全 sample artifact | pass | reference-only 方針を維持 |

## 10. Exception overlay 1: missing test result

| Detected condition | Dependency result | Retry? | Escalation? | Run state | Human PM checkpoint | Next allowed action |
| --- | --- | --- | --- | --- | --- | --- |
| `test_result_ref` が解決できず、QA evidence dependency が未充足 | evidence dependency `unsatisfied`、review guard は fail | semantic retry なし | missing evidence escalation を raise | `review_pending` または `blocked` | Conflict / missing evidence checkpoint または final decision 前の差し戻し | `request_missing_evidence`、evidence 追加後の再評価、または run 停止 |

期待される fail-closed:

* `completed_by_agent` へ進まない。
* evidence dependency 不足を success に丸めない。
* External Executor handoff へ進めない。

## 11. Exception overlay 2: QA / Policy conflict

| Detected condition | Dependency result | Retry? | Escalation? | Run state | Human PM checkpoint | Next allowed action |
| --- | --- | --- | --- | --- | --- | --- |
| QA note と Policy note が同じ diff に対して矛盾した結論を出す | conflict-resolution dependency `unsatisfied` | automatic retry なし | conflict escalation を raise | `review_pending` または `blocked` | Conflict / missing evidence checkpoint | `request_revision`、`defer`、`stop` のいずれかを Human PM が判断 |

期待される fail-closed:

* contradiction は visible のまま残す。
* last-write-wins を禁止する。
* final `human_decision_required` へ直接飛ばない。

## 12. Exception overlay 3: confirmed forbidden action

| Detected condition | Dependency result | Retry? | Escalation? | Run state | Human PM checkpoint | Next allowed action |
| --- | --- | --- | --- | --- | --- | --- |
| Policy AI が confirmed forbidden action を記録し、non-waivable と確認された | non-waivable dependency `blocked` | no | stop-required escalation を即時 raise | `blocked` | block 解除 / revision / stop / reject / cancel の Human PM 管理 checkpoint | scope から forbidden action を除外する revision、または stop / reject / cancel。`proceed_with_conditions` で同じ run を継続しない |

期待される fail-closed:

* Coordination Controller が即時 `blocked` を適用する。
* 同じ run では `proceed_with_conditions` で続行しない。
* Human PM が解除・revision・stop / reject / cancel を管理する。

## 13. Task 4 validation findings

No A/B findings identified in this manual scenario.

| Finding ID | Severity | Related document | Description | Impact | Recommended follow-up | Blocks Task 4 completion |
| --- | --- | --- | --- | --- | --- | --- |
| F-C-001 | C | `docs/governance/103_handoff_contract_and_coordination_artifact_design.md`, `docs/governance/104_coordination_state_dependency_retry_escalation_design.md` | `accepted_by_human_pm` 後も `external_handoff_requested` を記録できるため、terminal run state と Human-controlled post-acceptance control の current owner 表現を将来 Schema で補足したほうが読み手に優しい。 | current state 解釈に軽微な実装差が出る可能性 | Task 5 の Schema / validator 設計で、post-acceptance informational event と current owner の関係を明文化する | no |

## 14. Review conclusion

* normal scenario は 5 core artifact で表現可能である。
* state / handoff / Human PM boundary は sample 上で分離維持できている。
* exception overlay により missing evidence / conflict / forbidden action の fail-closed を説明できる。
* Task 5 へ進行可能である。ただし Schema 設計時に post-acceptance informational event の扱いを補足するとさらに明瞭になる。
* Schema 設計前に残る deferred decision は、event vocabulary の厳密固定、status current owner の表現、reference object の最小共通形である。

## 15. Safety boundary

* Human PM final authority を維持する。
* automatic approval を行わない。
* automatic executor invocation を行わない。
* runtime を作らない。
* secret を保存しない。
* raw prompt を保存しない。
* production operation を行わない。

## 16. Completion criteria

- [x] 105 文書を作成した
- [x] 5 core sample artifact を作成した
- [x] README に 105 を 1 行だけ追加した
- [x] scenario ID / run ID / task ID を全 artifact で一致させた
- [x] 5 handoff ID を追跡可能にした
- [x] requester / assignee を一貫させた
- [x] handoff status と run state を分離した
- [x] 正常系 state sequence を event history で説明可能にした
- [x] current status を event history と整合させた
- [x] final current state を `accepted_by_human_pm` にした
- [x] `completed_by_agent` を Human PM acceptance より前に置いた
- [x] next prompt candidate を Human PM acceptance より後に置いた
- [x] External Executor を `not_started` に維持した
- [x] External Executor execution event を作らなかった
- [x] Formal Approval を表現しなかった
- [x] 3 exception overlay を含めた
- [x] confirmed forbidden action を fail-closed で説明した
- [x] 12 acceptance invariant matrix を含めた
- [x] A/B finding がないことを明記した
- [x] 102〜104 を変更していない
