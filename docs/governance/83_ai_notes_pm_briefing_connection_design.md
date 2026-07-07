# AI Notes and PM Briefing Connection Design

## 1. Purpose

* This document defines how the current AI note artifacts and summary artifacts should connect to the Human PM-facing PM briefing in Sprint 14 Task 6.
* The goal is to clarify how `qa_review_note.md`, `policy_review_note.md`, and `artifact_summary.md` should be treated as structured inputs or reference materials for `pm_review_briefing.md`.
* The PM briefing is a Human PM向けの統合ビューである。
* This connection design is for Human PM decision support, not for approval automation.
* PM briefing generated is not approval.
* Summary generated is not approval.
* Artifact summary is not Formal Approval.
* QA pass is not approval.
* Policy pass is not approval.
* QA / Policy decision candidates are not Formal Approval.
* External Executor completed is not approval.
* Review ok is not approval.
* Human PM final authority remains required.

## 2. Design Scope

This document focuses on the connection model between the following current-phase artifacts and roles.

* PM Assistant AI and `pm_review_briefing.md`
* QA AI and `qa_review_note.md`
* Policy AI and `policy_review_note.md`
* Summary AI and `artifact_summary.md`
* Human PM review flow over normalized Governance artifacts

This document covers:

* responsibility boundaries
* input relationship model
* recommended review order
* PM briefing section mapping
* status and candidate normalization
* contradiction handling
* missing / unknown evidence handling
* risk escalation rules
* Human PM attention aggregation
* source artifact traceability
* future PM briefing integration direction

## 3. Non-goals

This task does not do any of the following.

* PM review briefing generator implementation change
* QA review note generator implementation change
* Policy review note generator implementation change
* Summary artifact generator implementation change
* next prompt generator change
* input builder / converter change
* test addition or modification
* schema addition
* examples addition or modification
* runs addition or modification
* sample artifact file addition
* `.tmp` sample artifact creation or retention
* Formal Approval automation
* External Executor automatic control
* External Executor automatic submission
* `approval.json` generation or update
* finalized `review_result` generation or update
* `next_cline_prompt.md` / `next_cline_prompt_draft.md` generation
* real API / LLM calls
* Azure / SaaS / DB / production operations
* commit / push / merge / PR creation

接続整理は承認自動化ではない。
接続整理はExternal Executorの自動制御ではない。
接続整理は実API / LLM呼び出しではない。
接続整理はAzure / SaaS / DB / 本番操作ではない。
接続整理はcommit / push / merge / PR作成ではない。

## 4. Current AI Role Baseline

The following four roles are available and completed for the current phase.

| AI role | Primary artifact | Generator | Completion assessment | Current phase status | Responsibility |
| --- | --- | --- | --- | --- | --- |
| PM Assistant AI | `pm_review_briefing.md` | `governance/pm_review_briefing_generator.py` | `docs/governance/61_pm_assistant_ai_role_completion_assessment.md` | `completed_for_current_phase` | Human PM向けの統合briefing draftを作る |
| QA AI | `qa_review_note.md` | `governance/qa_review_note_generator.py` | [68_qa_ai_role_completion_assessment.md](./68_qa_ai_role_completion_assessment.md) | `completed_for_current_phase` | 品質・テスト・scope・summary consistencyの専門noteを作る |
| Policy AI | `policy_review_note.md` | `governance/policy_review_note_generator.py` | [75_policy_ai_role_completion_assessment.md](./75_policy_ai_role_completion_assessment.md) | `completed_for_current_phase` | policy・禁止事項・承認境界・危険操作・secret混入の専門noteを作る |
| Summary AI | `artifact_summary.md` | `governance/artifact_summary_generator.py` | [82_summary_ai_role_completion_assessment.md](./82_summary_ai_role_completion_assessment.md) | `completed_for_current_phase` | Governance artifactと各AI noteの要約資料を作る |

Current interpretation:

* PM Assistant AI is the integrator.
* QA AI is the quality specialist.
* Policy AI is the policy and boundary specialist.
* Summary AI is the summarization and visibility specialist.
* None of these roles replaces Human PM.

## 5. Target Artifacts

The following artifacts are relevant to the current and future PM briefing connection model.

| Artifact | Producing role | Consumer role | Purpose | Formal approval? | Notes |
| --- | --- | --- | --- | --- | --- |
| `pm_review_briefing.md` | PM Assistant AI | Human PM | Integrated PM briefing draft | no | Human PM向け統合ビュー。Formal Approvalではない |
| `qa_review_note.md` | QA AI | Human PM, PM Assistant AI, Summary AI | QA専門note | no | 品質・テスト・scope・summary consistencyの専門note |
| `policy_review_note.md` | Policy AI | Human PM, PM Assistant AI, Summary AI | Policy専門note | no | policy・禁止事項・承認境界・危険操作・secret混入の専門note |
| `artifact_summary.md` | Summary AI | Human PM, PM Assistant AI | Governance artifactと各AI noteの要約資料 | no | Artifact summary is not Formal Approval |
| `runtime.json` | Governance normalization flow | PM Assistant AI, QA AI, Policy AI, Summary AI | run / task / executor context | no | evidence input |
| `evidence.json` | Governance normalization flow | PM Assistant AI, QA AI, Policy AI, Summary AI | evidence inventory / traceability | no | evidence input |
| `ai_artifact.json` | Governance normalization flow | PM Assistant AI, QA AI, Policy AI, Summary AI | Executor成果物と変更補助情報 | no | evidence input |
| `qa_result.json` | Governance normalization flow | QA AI, PM Assistant AI, Summary AI | QA status candidate source | no | QA status input。QA pass is not approval |
| `policy_decision.json` | Governance normalization flow | Policy AI, PM Assistant AI, Summary AI | policy status candidate source | no | Policy pass is not approval |
| `approval.json` | Human PM governed flow | Human PM, PM Assistant AI, Policy AI, Summary AI | Formal Approval artifact candidate / Human PM controlled | no | AI noteが勝手に生成・更新しない |
| `review_result.json` | Human PM governed flow | Human PM, PM Assistant AI, QA AI, Policy AI, Summary AI | review decision reference when present | no | finalized review reference, not approval by note itself |
| `review/review_result.json` | Human PM governed flow | Human PM, PM Assistant AI, QA AI, Policy AI, Summary AI | compatibility path for review decision reference | no | same interpretation as above |
| `human_summary.md` | Human / governance flow | PM Assistant AI, QA AI, Policy AI, Summary AI | human-readable overall summary | no | can be cross-checked against other evidence |
| `git_diff.patch` | Governance normalization flow | Human PM, PM Assistant AI, QA AI, Policy AI, Summary AI | change / scope evidence | no | missing means scope unknown |
| `test_result.txt` | Governance normalization flow | Human PM, QA AI, PM Assistant AI, Summary AI | raw test evidence | no | missing means test evidence unknown |
| `next_cline_prompt.md` | next prompt flow after Human PM decision | Human PM, Policy AI, PM Assistant AI | future prompt review target only if present | no | not generated in this task |
| `next_cline_prompt_draft.md` | next prompt flow after Human PM decision | Human PM, Policy AI, PM Assistant AI | draft prompt review target only if present | no | not generated in this task |

## 6. Connection Principles

The core connection principles are as follows.

* PM briefingはHuman PMが最終判断するための統合ビューである。
* QA review noteは品質・テスト・scope・summary consistencyの専門noteである。
* Policy review noteはpolicy・禁止事項・承認境界・危険操作・secret混入の専門noteである。
* Artifact summaryはGovernance artifactと各AI noteの要約資料である。
* PM briefingはQA / Policy / Summaryの出力を参照できるが、それらを置き換えない。
* PM briefingはHuman PMの最終判断を代替しない。
* QA AI / Policy AI / Summary AI はPM Assistant AIを置き換えない。
* PM Assistant AIはQA AI / Policy AI / Summary AIを置き換えない。
* QA issueはPM briefing上で隠さない。
* Policy issueはPM briefing上で隠さない。
* missing / unknown evidenceはPM briefing上で隠さない。
* `artifact_summary.md` は全体要約としてPM briefingの入力候補になる。
* PM briefingは`artifact_summary.md`をそのまま承認文に変換しない。
* PM briefingはHuman PM向けに「読む順番」「確認事項」「次判断の材料」を整理する。
* PM briefingはnext promptそのものではない。
* PM briefingはFormal Approvalではない。
* unknownやmissing evidenceをlow riskに丸めない。

## 7. PM Briefing as Integration Surface

PM briefing should act as the integration surface for Human PM.

PM briefing should aggregate:

* Task / run context
* External Executor status
* Changed scope
* QA summary
* Policy summary
* Artifact summary highlights
* Missing / unknown evidence
* Risk and escalation points
* Human PM attention
* Recommended review order
* Next step candidate

PM briefing should not:

* Replace QA review note
* Replace Policy review note
* Replace `artifact_summary.md`
* Generate `approval.json`
* Finalize `review_result`
* Generate `next_cline_prompt.md`
* Auto-submit instructions to External Executor
* Decide without Human PM

Interpretation:

* PM briefing is the integration surface, not the single source of truth.
* The single integrated reading aid must still preserve traceability back to specialist notes and source evidence.

## 8. AI Note Responsibility Boundaries

| Responsibility area | PM Assistant AI | QA AI | Policy AI | Summary AI | Human PM |
| --- | --- | --- | --- | --- | --- |
| Quality / test review | consumes | primary | reference only | summarizes | final reader / judge |
| Policy / prohibited operation review | consumes | reference only | primary | summarizes | final reader / judge |
| Artifact inventory / summary | consumes | reference only | reference only | primary | final reader / judge |
| Integrated PM briefing | primary | consumes indirectly | consumes indirectly | supplies summary input | final reader / judge |
| Formal approval | no | no | no | no | only |
| Next task decision | no | no | no | no | only |
| External Executor control | no | no | no | no | Human PM controlled / future guarded workflow only |
| Commit / push / merge / PR | no | no | no | no | explicit instruction only |
| Azure / SaaS / DB / production operation | out of scope | out of scope | out of scope | out of scope | explicit governance only |

Boundary summary:

* Quality / test review: QA AI primary, PM Assistant AI consumes.
* Policy review: Policy AI primary, PM Assistant AI consumes.
* Artifact summary: Summary AI primary, PM Assistant AI consumes.
* Integrated PM briefing: PM Assistant AI primary.
* Formal approval: Human PM only.
* Next task decision: Human PM only.

## 9. Input Relationship Model

The future PM briefing connection should distinguish direct artifact inputs, specialist-note inputs, and optional future inputs.

### 9.1 Primary input candidates

* `runtime.json`
* `evidence.json`
* `ai_artifact.json`
* `qa_result.json`
* `policy_decision.json`
* `approval.json`
* `human_summary.md`
* `git_diff.patch`
* `test_result.txt`

### 9.2 AI note inputs

* `qa_review_note.md`
* `policy_review_note.md`
* `artifact_summary.md`

### 9.3 Optional / future inputs

* `review_result.json`
* `review/review_result.json`
* `review_result.md`
* `review/review_result.md`
* `next_cline_prompt.md`
* `next_cline_prompt_draft.md`

### 9.4 Missing handling policy for PM briefing connection

PM briefing should treat:

* missing `qa_review_note.md`: QA note status unknown
* missing `policy_review_note.md`: Policy note status unknown
* missing `artifact_summary.md`: Artifact summary status unknown
* missing `git_diff.patch`: scope unknown
* missing `test_result.txt`: test evidence unknown
* missing `approval.json`: approval status unknown
* missing next prompt: not necessarily a problem, but next prompt readiness unknown
* unknown evidence as not low risk

### 9.5 Relationship model summary

1. Base Governance artifacts provide raw structured evidence.
2. Specialist notes interpret evidence in role-specific ways.
3. `artifact_summary.md` provides condensed cross-artifact visibility.
4. `pm_review_briefing.md` should integrate, not overwrite, specialist findings.
5. Human PM remains the final consumer and final authority.

## 10. Recommended Review Order

The recommended review order for Human PM is as follows.

1. Read PM briefing first.
2. Read `artifact_summary.md` to confirm overall artifact inventory, missing items, and unknown evidence.
3. Read `qa_review_note.md` to confirm quality, test, scope, and summary consistency concerns.
4. Read `policy_review_note.md` to confirm policy, prohibited operation, approval-boundary, and dangerous-operation concerns.
5. Read source evidence such as `git_diff.patch`, `test_result.txt`, `qa_result.json`, and `policy_decision.json` when needed.
6. If `approval.json` or `review_result` exists, confirm the approval boundary and whether Human PM evidence is actually present.
7. Decide whether to proceed to the next task, request revision, defer, or reject the next step.

Important notes:

* This order is judgment support, not approval automation.
* Human PM may change the order when needed.
* If high or medium risk exists, Human PM should not rely on PM briefing alone.
* High / medium contradictions should push the review down to the specialist note and source evidence level.

## 11. PM Briefing Section Mapping

| PM briefing section | Source artifact / note | Summary behavior | Escalation behavior | Human PM attention |
| --- | --- | --- | --- | --- |
| Header | `runtime.json`, `evidence.json`, `ai_artifact.json` | show run / task / context conservatively | unknown fields remain visible | confirm context before judgment |
| Executive Summary | all major sources | integrated high-level overview only | unresolved conflict remains visible | do not read as approval |
| Task / Run Context | `runtime.json`, `human_summary.md` | summarize current task context | mismatches remain visible | confirm scope and run identity |
| Change / Scope Summary | `git_diff.patch`, `ai_artifact.json`, `human_summary.md` | describe changed scope conservatively | diff-summary contradiction is escalated | verify docs-only vs implementation change |
| QA Summary | `qa_review_note.md`, `qa_result.json`, `test_result.txt` | summarize QA findings without replacing QA note | unresolved QA issues are escalated | review QA note before relying on quality conclusions |
| Policy Summary | `policy_review_note.md`, `policy_decision.json` | summarize policy findings without replacing Policy note | approval-boundary and prohibited-operation concerns are escalated | review Policy note before relying on policy conclusions |
| Artifact Summary Highlights | `artifact_summary.md` | extract overall inventory / missing / unknown highlights | artifact completeness uncertainty is escalated | review summary before assuming completeness |
| Missing / Unknown Evidence | all artifacts | aggregate missing / unreadable / unknown evidence | key missing evidence remains visible | confirm whether evidence is sufficient |
| Risk Summary | QA / Policy / Summary findings + source evidence | integrate risk view across notes | contradictions and boundary ambiguity are escalated | confirm risk before next step |
| Human PM Attention | QA / Policy / Summary note attention sections + contradiction list | aggregate human attention points | never hide specialist warnings | use as checklist, not as approval |
| Recommended Next Step | PM briefing integration result only | present candidate options only | if high risk or unknown dominates, recommend defer or further review | Human PM decides final next step |
| Source Artifacts | all used notes and source artifacts | preserve traceability | missing / unreadable shown explicitly | enable drill-down review |

## 12. Status and Candidate Normalization

The PM briefing connection should normalize statuses and candidates without converting them into approval.

### 12.1 QA status candidates

* `passed`
* `failed`
* `not_run`
* `unknown`

### 12.2 QA decision candidates

* `qa_ok_candidate`
* `qa_needs_human_review_candidate`
* `qa_blocked_candidate`
* `qa_unknown_candidate`

### 12.3 Policy status candidates

* `ok`
* `needs_human_review`
* `blocked`
* `unknown`

### 12.4 Policy decision candidates

* `policy_ok_candidate`
* `policy_needs_human_review_candidate`
* `policy_blocked_candidate`
* `policy_unknown_candidate`

### 12.5 Summary status candidates

* `ready_for_human_review`
* `warning`
* `error`
* `unknown`

### 12.6 PM briefing status candidates

* `ready_for_human_review`
* `needs_human_review`
* `blocked_by_missing_evidence`
* `unknown`

### 12.7 Required normalization reminders

* status is not approval.
* candidate is not Formal Approval.
* pass is not approval.
* ready_for_human_review is not approval.
* Human PM final authority remains required.

## 13. Conflict and Contradiction Handling

Contradictions across artifacts must remain visible.

Example contradiction patterns:

* QA result passed but QA note reports unresolved issue
* Policy decision ok but Policy note reports approval boundary concern
* Artifact summary reports missing evidence but PM briefing says ready
* `git_diff.patch` indicates implementation change but `human_summary.md` says docs-only
* `approval.json` says approved but Human PM review evidence is missing
* next prompt exists but policy status is blocked
* External Executor completed but tests are missing

Required handling rules:

* 矛盾は隠さない。
* 矛盾はPM briefing上でHuman PM Attentionに出す。
* 矛盾がある場合、lower-risk側に丸めない。
* Policy / approval boundary矛盾はmedium以上。
* Test / QA矛盾はmedium以上。
* Missing evidenceによる矛盾はunknownまたはmedium。
* Formal Approvalに関わる矛盾はHuman PM review required。
* AIは矛盾を自動解決しない。

## 14. Missing / Unknown Evidence Handling

The PM briefing connection must preserve missing and unknown states as readable evidence conditions.

Missing cases to handle explicitly:

* missing QA note
* missing Policy note
* missing `artifact_summary.md`
* missing PM briefing
* missing `git_diff.patch`
* missing `test_result.txt`
* missing `approval.json`
* missing `review_result`
* missing next prompt

Policy:

* missingだけで即errorにしない。
* missingはPM briefingのMissing / Unknown Evidenceに表示する。
* unknownをlow riskに丸めない。
* key note missingはHuman PM Attentionに出す。
* `git_diff.patch` missingはscope unknown。
* `test_result.txt` missingはQA evidence unknown。
* `policy_review_note.md` missingはpolicy review unknown。
* `artifact_summary.md` missingはsummary view unknown。
* PM briefingは、missingの存在自体を統合ビューで見せる。

## 15. Risk Escalation Rules

The connection model should support at least the following risk categories.

* `qa_risk`
* `policy_risk`
* `artifact_summary_risk`
* `pm_briefing_risk`
* `scope_uncertainty_risk`
* `approval_boundary_risk`
* `external_executor_boundary_risk`
* `missing_evidence_risk`
* `contradiction_risk`
* `next_prompt_risk`
* `human_pm_attention_risk`

Risk levels:

* `low`
* `medium`
* `high`
* `unknown`

Required rules:

* unknownをlowに丸めない。
* Policy blockedはhigh。
* Policy needs_human_reviewはmedium以上。
* QA failedはhighまたはmedium。
* QA unknownはunknownまたはmedium。
* Missing key AI noteはunknownまたはmedium。
* Missing `git_diff.patch` is `scope_uncertainty_risk = unknown`.
* Missing `test_result.txt` is `qa_risk = unknown`.
* Approval boundary ambiguityはmedium以上。
* Formal Approval / `approval.json` の矛盾はhighまたはmedium。
* External Executor completed onlyはapprovalではないためmedium以上の確認対象になり得る。
* next prompt exists while policy blockedならhighまたはmedium。
* dangerous operation indicationはhigh。

## 16. Human PM Attention Aggregation

The PM briefing should aggregate at least the following Human PM attention points.

* Confirm that PM briefing is not Formal Approval.
* Confirm that Summary generated is not approval.
* Confirm that Artifact summary is not Formal Approval.
* Confirm that External Executor completed is not approval.
* Confirm that QA pass is not approval.
* Confirm that Policy pass is not approval.
* Confirm that QA / Policy decision candidates are not Formal Approval.
* Review QA review note before relying on quality conclusions.
* Review Policy review note before relying on policy conclusions.
* Review `artifact_summary.md` before relying on artifact completeness.
* Review missing / unknown evidence.
* Review contradictions between notes and source artifacts.
* Decide whether to proceed to the next task.
* Decide whether a next prompt should be drafted, revised, deferred, or rejected.

Interpretation:

* Human PM Attention should be the cross-note aggregation layer.
* It should not silently collapse QA, Policy, and Summary concerns into a single safe-looking sentence.

## 17. Source Artifact Traceability

PM briefing should preserve source traceability for every conclusion category.

Required traceability rules:

* PM briefingは各結論のsource artifactを追跡できるようにすべき。
* QA conclusionのsourceは `qa_review_note.md`, `qa_result.json`, `test_result.txt`。
* Policy conclusionのsourceは `policy_review_note.md`, `policy_decision.json`。
* Summary conclusionのsourceは `artifact_summary.md` とその Source Artifacts section。
* Scope conclusionのsourceは `git_diff.patch`。
* Approval boundaryのsourceは `approval.json`, `policy_decision.json`, `policy_review_note.md`。
* Missing / unknownのsourceはartifact inventory。
* PM briefingはsourceを隠さず、Human PMが必要に応じて辿れるようにする。

## 18. Proposed Future PM Briefing Inputs

The following are proposed future PM briefing input candidates.

### 18.1 Required / primary candidates

* `runtime.json`
* `evidence.json`
* `ai_artifact.json`
* `qa_result.json`
* `policy_decision.json`
* `approval.json`
* `human_summary.md`
* `git_diff.patch`
* `test_result.txt`

### 18.2 AI note candidates

* `qa_review_note.md`
* `policy_review_note.md`
* `artifact_summary.md`

### 18.3 Optional candidates

* `review_result.json`
* `review/review_result.json`
* `review_result.md`
* `review/review_result.md`
* `next_cline_prompt.md`
* `next_cline_prompt_draft.md`

Important note:

* Task 6ではgenerator実装を変更しない。
* ここで整理したinput候補は、将来のPM briefing integration設計・実装の候補である。

## 19. Proposed Future PM Briefing Output Changes

The following PM briefing sections may be added or strengthened in future tasks.

* AI Note Integration Summary
* QA Review Note Summary
* Policy Review Note Summary
* Artifact Summary Highlights
* Missing / Unknown Evidence
* Cross-note Conflict Summary
* Human PM Attention Aggregated
* Source Artifact Traceability
* Next Prompt Readiness
* Final Boundary Reminder

Boundary note:

* 今回のTaskではPM briefing templateやgeneratorを変更しない。
* This document only defines future-facing integration directions.

## 20. Relationship with QA Review Note

* QA review noteは品質・テスト・scope・summary consistencyの専門noteである。
* PM briefingはQA noteの主要論点を要約できる。
* PM briefingはQA noteを置き換えない。
* QA passはapprovalではない。
* QA decision candidateはFormal Approvalではない。
* QA noteがmissingの場合、PM briefingはQA statusをunknownとして表示する。
* QA issueがある場合、PM briefingのHuman PM Attentionに上げる。

## 21. Relationship with Policy Review Note

* Policy review noteはpolicy・禁止事項・承認境界・危険操作・secret混入の専門noteである。
* PM briefingはPolicy noteの主要論点を要約できる。
* PM briefingはPolicy noteを置き換えない。
* Policy passはapprovalではない。
* Policy decision candidateはFormal Approvalではない。
* Policy noteがmissingの場合、PM briefingはPolicy statusをunknownとして表示する。
* Policy issueがある場合、PM briefingのHuman PM Attentionに上げる。
* Policy blockedやapproval boundary懸念は高優先で扱う。

## 22. Relationship with Artifact Summary

* Artifact summaryはGovernance artifactと各AI noteの要約資料である。
* PM briefingはArtifact summaryの主要論点を参照できる。
* PM briefingはArtifact summaryを置き換えない。
* Artifact summary is not Formal Approval.
* Summary generated is not approval.
* `artifact_summary.md` がmissingの場合、PM briefingはartifact completeness viewをunknownとして表示する。
* Artifact summaryのmissing / unknown evidenceはPM briefing上でも隠さない。

## 23. Relationship with Existing PM Review Briefing

* 既存のPM review briefing generatorはHuman PM向けのreview briefingを生成する。
* 現時点ではQA / Policy / Summary noteの統合接続は設計段階である。
* Task 6では接続方針を整理するのみ。
* 将来TaskでPM briefing generatorがAI noteを読む設計・実装を検討できる。
* PM briefingはFormal Approvalではない。
* PM Assistant AIはHuman PMを置き換えない。

## 24. Safety Boundary Confirmation

The following boundaries remain mandatory.

* PM briefing generated is not approval.
* Summary generated is not approval.
* Artifact summary is not Formal Approval.
* External Executor completed is not approval.
* QA pass is not approval.
* Policy pass is not approval.
* Review ok is not approval.
* QA decision candidate is not Formal Approval.
* Policy decision candidate is not Formal Approval.
* Human PM final authority remains required.
* Human PM may adopt, revise, defer, or reject any AI-generated summary, briefing, note, candidate, or next-step suggestion.
* PM briefing connection design does not generate or update `approval.json`.
* PM briefing connection design does not finalize `review_result`.
* PM briefing connection design does not generate `next_cline_prompt.md` / `next_cline_prompt_draft.md`.
* PM briefing connection design does not start External Executor.
* PM briefing connection design does not auto-submit next prompts.
* PM briefing connection design does not perform commit / push / merge / PR.
* PM briefing connection design does not perform Azure / SaaS / DB / production operations.
* PM briefing connection design does not call real API / LLM.
* PM briefing connection design does not store raw prompt / raw response / system prompt / secret / token / `.env`.

## 25. Implementation Implications for Future Tasks

The following are reasonable future task candidates derived from this design.

* Sprint 14 Task 6.2: PM briefing AI note integration template設計
* Sprint 14 Task 6.3: PM briefing AI note integration manual sample
* Sprint 14 Task 6.4: PM briefing generator integration設計
* Sprint 14 Task 6.5: PM briefing generator integration最小実装
* Sprint 14 Task 6.6: integration usage guide / sample run
* Sprint 14 Task 6.7: integrated Human PM review flow assessment

Boundary note:

* ただし、今回Taskではこれらを実装しない。
* 今回は接続整理文書だけである。

## 26. Acceptance Criteria

This design is accepted when all of the following are true.

* `docs/governance/83_ai_notes_pm_briefing_connection_design.md` is created.
* PM Assistant AI / QA AI / Policy AI / Summary AI の現在フェーズ完了状態が整理されている。
* 各AI note / artifactの責任分界が整理されている。
* PM briefingをintegration surfaceとして扱う方針が整理されている。
* QA note / Policy note / `artifact_summary.md` をPM briefingがどう参照するかが整理されている。
* status / candidate normalization方針が整理されている。
* conflict / contradiction handlingが整理されている。
* missing / unknown evidence handlingが整理されている。
* risk escalation rulesが整理されている。
* Human PM Attention aggregation方針が整理されている。
* Source Artifact Traceabilityが整理されている。
* 将来のPM briefing input / output変更候補が整理されている。
* Human PM final authorityが維持されている。
* PM briefing generated / Summary generated / QA pass / Policy pass / candidates がapprovalではないことが明記されている。
* 今回は実装しないことが明確である。

## 27. Recommended Next Step

Recommended next step:

```text
Sprint 14 Task 6.2: PM briefing AI note integration template設計
```

Reason:

* Sprint 14 Task 6で、各AI noteとPM briefingの接続方針を整理した。
* 次は、PM briefing側でQA / Policy / Summary noteをどう表示するかのtemplate設計に進むのが自然である。
* 実装変更の前に、Human PMが読む統合ビューの形を固定化する必要がある。
