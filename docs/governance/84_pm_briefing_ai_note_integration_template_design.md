# PM Briefing AI Note Integration Template Design

## 1. Purpose

* This document defines the future integrated template structure for `pm_review_briefing.md` in Sprint 14 Task 6.2.
* The goal is to fix how PM briefing should present integrated visibility over `qa_review_note.md`, `policy_review_note.md`, and `artifact_summary.md` for Human PM review.
* PM briefingはHuman PM向けの統合ビューである。
* The integrated PM briefing is a Human PM decision aid, not an approval artifact.
* PM briefing generated is not approval.
* PM briefing integrated view is not approval.
* Summary generated is not approval.
* Artifact summary is not Formal Approval.
* QA pass is not approval.
* Policy pass is not approval.
* QA / Policy decision candidates are not Formal Approval.
* External Executor completed is not approval.
* Review ok is not approval.
* Human PM final authority remains required.

## 2. Template Scope

```text
This task defines the display structure of a future integrated pm_review_briefing.md only.
```

Included in scope:

* QA review note summary
* Policy review note summary
* Artifact summary highlights
* Missing / Unknown Evidence
* Cross-note Conflict Summary
* Risk Summary
* Human PM Attention Aggregated
* Source Artifact Traceability
* Recommended Review Order
* Next Prompt Readiness
* Final Boundary Reminder

Out of scope:

* PM review briefing generator implementation change
* QA / Policy / Summary generator implementation change
* `approval.json` generation or update
* finalized `review_result` confirmation
* `next_cline_prompt.md` / `next_cline_prompt_draft.md` generation
* External Executor launch
* commit / push / merge / PR creation
* Azure / SaaS / DB / production operations
* real API / LLM calls

## 3. Non-goals

* This task does not implement generator integration.
* This task does not change `governance/pm_review_briefing_generator.py`.
* This task does not change `governance/qa_review_note_generator.py`.
* This task does not change `governance/policy_review_note_generator.py`.
* This task does not change `governance/artifact_summary_generator.py`.
* This task does not add tests, CLI options, schemas, examples, runs, or sample artifacts.
* This task does not automate approval.
* This task does not control External Executors.
* This task does not call real API / LLM.
* This task does not operate Azure / SaaS / DB / production.
* This task does not commit / push / merge / create PR.

明記:

* 統合template設計は承認自動化ではない。
* 統合template設計はExternal Executorの自動制御ではない。
* 統合template設計は実API / LLM呼び出しではない。
* 統合template設計はAzure / SaaS / DB / 本番操作ではない。
* 統合template設計はcommit / push / merge / PR作成ではない。

## 4. Relationship to AI Notes and PM Briefing Connection Design

* `docs/governance/83_ai_notes_pm_briefing_connection_design.md` defines the connection model, responsibility boundaries, status normalization, contradiction handling, missing evidence handling, and future integration direction.
* This document narrows that connection design into a future integrated markdown template structure for `pm_review_briefing.md`.
* The relationship is:

```text
83_ai_notes_pm_briefing_connection_design.md = connection / boundary / input relationship design
84_pm_briefing_ai_note_integration_template_design.md = future integrated PM briefing display structure
```

* This document is an extension candidate for the existing PM briefing template.
* It does not replace or invalidate the current PM briefing template or generator.
* It fixes how integrated Human PM-facing display should look before future implementation work begins.

## 5. Integrated PM Briefing Role

* The integrated PM briefing is the Human PM-facing integration surface.
* It may reference `qa_review_note.md`, `policy_review_note.md`, and `artifact_summary.md`.
* It does not replace `qa_review_note.md`, `policy_review_note.md`, or `artifact_summary.md`.
* It does not replace Human PM judgment.
* It organizes what Human PM should read first, what remains missing or unknown, where contradictions exist, and what boundaries must remain explicit.
* It is a co-pilot artifact for Human PM, not a final decision artifact.

## 6. Source AI Notes

The future integrated PM briefing should organize source artifacts as follows.

| Source artifact | Producing role | Primary purpose | Consumed by PM briefing? | Replaced by PM briefing? | Approval artifact? | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| `qa_review_note.md` | QA AI | QA専門note | yes | no | no | QA review input candidate; QA pass is not approval |
| `policy_review_note.md` | Policy AI | Policy専門note | yes | no | no | Policy review input candidate; Policy pass is not approval |
| `artifact_summary.md` | Summary AI | Governance artifactと各AI noteの要約資料 | yes | no | no | Summary generated is not approval |
| `pm_review_briefing.md` | PM Assistant AI | Human PM向け統合briefing | output target | no | no | integration surface, not Formal Approval |
| `qa_result.json` | Governance normalization flow | QA status candidate source | yes | no | no | source evidence for QA conclusion |
| `policy_decision.json` | Governance normalization flow | Policy status candidate source | yes | no | no | source evidence for policy conclusion |
| `approval.json` | Human PM governed flow | Human PM controlled approval artifact candidate | reference only | no | no | PM briefing must not generate or update it |
| `git_diff.patch` | Governance normalization flow | change / scope evidence | yes | no | no | missing means scope uncertainty |
| `test_result.txt` | Governance normalization flow | raw test evidence | yes | no | no | missing means QA evidence uncertainty |
| `human_summary.md` | Human / governance flow | human-readable overall summary | yes | no | no | should be cross-checked with diff and notes |
| `next_cline_prompt.md` | next prompt flow | optional next prompt candidate | optional | no | no | PM briefing must not generate it in this template |
| `next_cline_prompt_draft.md` | next prompt flow | optional draft prompt candidate | optional | no | no | optional readiness reference only |
| `review_result.json` | Human PM governed flow | finalized review reference when present | optional | no | no | not created here |
| `review/review_result.json` | Human PM governed flow | compatibility review reference when present | optional | no | no | same interpretation as above |

## 7. Template Principles

* Human readable first.
* Executive summary first.
* Integrated but traceable.
* Specialist-note preserving.
* Risk-first.
* Missing evidence visible.
* Unknown visible.
* Contradictions visible.
* Approval separation explicit.
* Human PM final authority explicit.
* No hidden execution.

Mandatory principles:

* PM briefingはHuman PM向けの統合ビューである。
* 統合版PM briefingは`qa_review_note.md` / `policy_review_note.md` / `artifact_summary.md`を参照できる。
* PM briefingは`qa_review_note.md` / `policy_review_note.md` / `artifact_summary.md`を置き換えない。
* PM briefingはHuman PMの最終判断を代替しない。
* unknownやmissing evidenceをlow riskに丸めない。
* candidateをFormal Approvalに変換しない。
* ready_for_human_reviewをapprovalに変換しない。

## 8. Proposed Integrated PM Briefing Structure

The future integrated `pm_review_briefing.md` should use at least the following structure.

* `# PM Review Briefing`
* `## Header`
* `## 1. Executive Summary`
* `## 2. Task / Run Context`
* `## 3. AI Note Integration Summary`
* `## 4. Change / Scope Summary`
* `## 5. QA Review Note Summary`
* `## 6. Policy Review Note Summary`
* `## 7. Artifact Summary Highlights`
* `## 8. Missing / Unknown Evidence`
* `## 9. Cross-note Conflict Summary`
* `## 10. Risk Summary`
* `## 11. Human PM Attention Aggregated`
* `## 12. Recommended Review Order`
* `## 13. Next Prompt Readiness`
* `## 14. Source Artifact Traceability`
* `## 15. Final Boundary Reminder`

This is an extension candidate from the existing PM briefing template, not a destructive replacement.

## 9. Header

Header should include at least the following fields.

* Run ID
* Task ID
* Generated by: `PM Assistant AI`
* Briefing status: `ready_for_human_review`
* Integrated notes: `qa_review_note.md, policy_review_note.md, artifact_summary.md`
* Formal approval: `not_generated`
* Human PM final authority: `required`

禁止:

* `Briefing status: approved`
* `Formal approval: approved`
* `Human PM final authority: not_required`

## 10. Executive Summary

Executive Summary should briefly show the following for Human PM.

* Task / run context
* External Executor status
* change / scope status
* QA note status and main finding
* Policy note status and main finding
* Artifact summary status and main finding
* missing / unknown evidence
* cross-note conflicts
* overall risk
* recommended Human PM action
* PM briefing generated is not approval
* Human PM final authority remains required

## 11. AI Note Integration Summary

This section should summarize note-level status in a compact table.

Recommended columns:

* AI note / artifact
* Producing role
* Present
* Status
* Candidate
* Main finding
* Risk
* Human PM attention

Minimum rows:

* `qa_review_note.md`
* `policy_review_note.md`
* `artifact_summary.md`
* `pm_review_briefing.md`

Normalization rules:

* missing noteは `Present=no`, `Status=missing` または `unknown` として見せる。
* QA passやPolicy okをapproval扱いしない。
* candidateはFormal Approvalではない。
* `artifact_summary.md` はFormal Approvalではない。

## 12. QA Review Note Summary

This section should display at least the following.

* QA note presence
* QA status
* QA decision candidate
* Test result summary
* Scope / consistency concerns
* Open QA issues
* QA risk
* Source artifacts
* Human PM attention

Boundary statements that must remain explicit:

* QA pass is not approval.
* QA decision candidate is not Formal Approval.
* PM briefing does not replace QA review note.

## 13. Policy Review Note Summary

This section should display at least the following.

* Policy note presence
* Policy status
* Policy decision candidate
* Prohibited operation review
* Approval boundary concern
* Secret / sensitive content concern
* Infrastructure / SaaS / DB / production operation concern
* Commit / push / merge / PR concern
* Open policy issues
* Policy risk
* Source artifacts
* Human PM attention

Boundary statements that must remain explicit:

* Policy pass is not approval.
* Policy decision candidate is not Formal Approval.
* PM briefing does not replace Policy review note.

## 14. Artifact Summary Highlights

This section should display at least the following.

* Artifact summary presence
* Artifact inventory status
* Change / scope summary highlight
* Missing / unknown evidence highlight
* Risk and attention highlight
* Source artifacts status
* Human PM attention

Boundary statements that must remain explicit:

* Artifact summary is not Formal Approval.
* Summary generated is not approval.
* PM briefing does not replace `artifact_summary.md`.

## 15. Missing / Unknown Evidence

This section should show at least the following states when relevant.

* missing QA note
* missing Policy note
* missing `artifact_summary.md`
* missing `git_diff.patch`
* missing `test_result.txt`
* missing `approval.json`
* missing review result
* missing next prompt
* unknown QA status
* unknown Policy status
* unknown Summary status
* unknown approval status
* unknown next prompt readiness

Handling policy:

* missingだけで即errorにしない。
* missing / unknownはHuman PMに見せる。
* unknownをlow riskに丸めない。
* key note missingはHuman PM Attentionに出す。

## 16. Cross-note Conflict Summary

This section should be able to surface contradictions such as the following.

* QA result passed but QA note reports unresolved issue
* Policy decision ok but Policy note reports approval boundary concern
* Artifact summary reports missing evidence but PM briefing says ready
* `git_diff.patch` indicates implementation change but `human_summary.md` says docs-only
* `approval.json` says approved but Human PM review evidence missing
* next prompt exists but policy status is blocked
* External Executor completed but tests missing
* QA note missing but PM briefing claims QA passed without source

Rules:

* 矛盾は隠さない。
* 矛盾を低リスク側に丸めない。
* Human PM Attentionに上げる。
* AIは矛盾を自動解決しない。
* Formal Approvalに関わる矛盾はHuman PM review required。

## 17. Risk Summary

The integrated template should support at least the following risk categories.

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
* Missing `git_diff.patch` は `scope_uncertainty_risk=unknown`。
* Missing `test_result.txt` は `qa_risk=unknown`。
* Approval boundary ambiguityはmedium以上。
* Formal Approval / `approval.json` の矛盾はhighまたはmedium。
* Dangerous operation indicationはhigh。

## 18. Human PM Attention Aggregated

This section should aggregate at least the following Human PM checks.

* Confirm that PM briefing is not Formal Approval.
* Confirm that PM briefing generated is not approval.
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
* Review cross-note conflicts.
* Decide whether to proceed to the next task.
* Decide whether a next prompt should be drafted, revised, deferred, or rejected.

## 19. Source Artifact Traceability

The integrated PM briefing should preserve drill-down traceability for key claims.

Recommended columns:

* Claim / section
* Source artifact
* Source role
* Present
* Confidence
* Notes

Minimum traceability mapping:

* QA conclusion: `qa_review_note.md`, `qa_result.json`, `test_result.txt`
* Policy conclusion: `policy_review_note.md`, `policy_decision.json`
* Artifact completeness: `artifact_summary.md`
* Scope conclusion: `git_diff.patch`
* Approval boundary: `approval.json`, `policy_decision.json`, `policy_review_note.md`
* Missing / unknown: artifact inventory
* Next prompt readiness: `next_cline_prompt.md`, `next_cline_prompt_draft.md`

## 20. Recommended Review Order

The template should include the following recommended order.

1. Read PM briefing Executive Summary.
2. Check AI Note Integration Summary.
3. Review Artifact Summary Highlights for missing / unknown evidence.
4. Review QA Review Note Summary and source QA note if risk is medium or higher.
5. Review Policy Review Note Summary and source Policy note if risk is medium or higher.
6. Review Cross-note Conflict Summary.
7. Review Source Artifact Traceability for key claims.
8. Confirm Human PM Attention Aggregated.
9. Decide whether next task / next prompt can proceed.

Mandatory notes:

* Recommended review order is not approval automation.
* Human PM may change the order.
* High / medium risk requires source artifact review.

## 21. Next Prompt Readiness

This section should display at least the following.

* next prompt present?
* next prompt draft present?
* next prompt readiness status
* policy status impact
* QA status impact
* missing evidence impact
* Human PM decision required

Rules:

* next prompt exists does not mean it should be used.
* next prompt missing is not necessarily a problem.
* next prompt readiness is not approval.
* Policy blocked or high risk should prevent automatic next prompt use.
* Human PM decides whether to draft, revise, defer, reject, or use next prompt.

## 22. Status and Candidate Representation

The integrated template should normalize the following values.

QA status candidates:

* `passed`
* `failed`
* `not_run`
* `unknown`

QA decision candidates:

* `qa_ok_candidate`
* `qa_needs_human_review_candidate`
* `qa_blocked_candidate`
* `qa_unknown_candidate`

Policy status candidates:

* `ok`
* `needs_human_review`
* `blocked`
* `unknown`

Policy decision candidates:

* `policy_ok_candidate`
* `policy_needs_human_review_candidate`
* `policy_blocked_candidate`
* `policy_unknown_candidate`

Summary status candidates:

* `ready_for_human_review`
* `warning`
* `error`
* `unknown`

PM briefing status candidates:

* `ready_for_human_review`
* `needs_human_review`
* `blocked_by_missing_evidence`
* `unknown`

Next prompt readiness candidates:

* `ready_for_human_review`
* `needs_revision`
* `blocked`
* `not_generated`
* `unknown`

Mandatory reminders:

* status is not approval.
* candidate is not Formal Approval.
* pass is not approval.
* ready_for_human_review is not approval.
* next prompt readiness is not approval.
* Human PM final authority remains required.

## 23. Boundary Reminder

The integrated PM briefing must end with a boundary reminder that keeps the approval line explicit.

It should include at least the following statements.

* PM briefing generated is not approval.
* PM briefing integrated view is not approval.
* Summary generated is not approval.
* Artifact summary is not Formal Approval.
* External Executor completed is not approval.
* QA pass is not approval.
* Policy pass is not approval.
* Review ok is not approval.
* QA decision candidate is not Formal Approval.
* Policy decision candidate is not Formal Approval.
* Next prompt readiness is not approval.
* Human PM final authority remains required.
* Human PM may adopt, revise, defer, or reject any AI-generated summary, briefing, note, candidate, or next-step suggestion.

## 24. Markdown Template Draft

# PM Review Briefing

## Header

- Run ID: <run_id>
- Task ID: <task_id>
- Generated by: PM Assistant AI
- Briefing status: <ready_for_human_review | needs_human_review | blocked_by_missing_evidence | unknown>
- Integrated notes: <qa_review_note.md, policy_review_note.md, artifact_summary.md>
- Formal approval: not_generated
- Human PM final authority: required

## 1. Executive Summary

- Task / run context: <summary>
- External Executor status: <completed / unknown / other observed state>
- Change / scope status: <summary>
- QA note status and main finding: <summary>
- Policy note status and main finding: <summary>
- Artifact summary status and main finding: <summary>
- Missing / unknown evidence: <summary>
- Cross-note conflicts: <summary>
- Overall risk: <low | medium | high | unknown>
- Recommended Human PM action: <action>
- Boundary note: PM briefing generated is not approval.
- Boundary note: Human PM final authority remains required.

## 2. Task / Run Context

- Run ID: <run_id>
- Task ID: <task_id>
- Sprint / phase: <sprint_phase>
- External Executor context: <context>
- Change scope summary: <scope_summary>
- Docs-only / implementation-change signal: <yes | no | unknown>

## 3. AI Note Integration Summary

| AI note / artifact | Producing role | Present | Status | Candidate | Main finding | Risk | Human PM attention |
| --- | --- | --- | --- | --- | --- | --- | --- |
| qa_review_note.md | QA AI | <yes/no> | <status> | <candidate> | <finding> | <risk> | <attention> |
| policy_review_note.md | Policy AI | <yes/no> | <status> | <candidate> | <finding> | <risk> | <attention> |
| artifact_summary.md | Summary AI | <yes/no> | <status> | <not_applicable> | <finding> | <risk> | <attention> |
| pm_review_briefing.md | PM Assistant AI | yes | <status> | <not_applicable> | <finding> | <risk> | <attention> |

## 4. Change / Scope Summary

- Change / scope status: <status>
- Main changed artifacts: <artifacts>
- Docs-only indication: <yes/no/unknown>
- Implementation-change indication: <yes/no/unknown>
- Scope concern: <yes/no/unknown>
- Source artifact: git_diff.patch

## 5. QA Review Note Summary

- QA note presence: <available | missing>
- QA note status: <available | missing | unknown>
- QA status: <passed | failed | not_run | unknown>
- QA decision candidate: <qa_ok_candidate | qa_needs_human_review_candidate | qa_blocked_candidate | qa_unknown_candidate>
- Test result summary: <summary>
- Scope / consistency concerns: <summary>
- Open QA issues: <summary>
- QA risk: <low | medium | high | unknown>
- Source artifacts: <qa_review_note.md, qa_result.json, test_result.txt>
- Human PM attention: <attention>
- Boundary note: QA pass is not approval.
- Boundary note: QA decision candidate is not Formal Approval.
- Boundary note: PM briefing does not replace QA review note.

## 6. Policy Review Note Summary

- Policy note presence: <available | missing>
- Policy note status: <available | missing | unknown>
- Policy status: <ok | needs_human_review | blocked | unknown>
- Policy decision candidate: <policy_ok_candidate | policy_needs_human_review_candidate | policy_blocked_candidate | policy_unknown_candidate>
- Prohibited operation review: <summary>
- Approval boundary concern: <summary>
- Secret / sensitive content concern: <summary>
- Infrastructure / SaaS / DB / production operation concern: <summary>
- Commit / push / merge / PR concern: <summary>
- Open policy issues: <summary>
- Policy risk: <low | medium | high | unknown>
- Source artifacts: <policy_review_note.md, policy_decision.json>
- Human PM attention: <attention>
- Boundary note: Policy pass is not approval.
- Boundary note: Policy decision candidate is not Formal Approval.
- Boundary note: PM briefing does not replace Policy review note.

## 7. Artifact Summary Highlights

- Artifact summary presence: <available | missing>
- Artifact summary status: <ready_for_human_review | warning | error | unknown>
- Artifact inventory status: <status>
- Change / scope summary highlight: <summary>
- Missing / unknown evidence highlight: <summary>
- Risk and attention highlight: <summary>
- Source artifacts status: <summary>
- Human PM attention: <attention>
- Boundary note: Artifact summary is not Formal Approval.
- Boundary note: Summary generated is not approval.
- Boundary note: PM briefing does not replace artifact_summary.md.

## 8. Missing / Unknown Evidence

- missing QA note: <yes/no>
- missing Policy note: <yes/no>
- missing artifact_summary.md: <yes/no>
- missing git_diff.patch: <yes/no>
- missing test_result.txt: <yes/no>
- missing approval.json: <yes/no>
- missing review_result: <yes/no>
- missing next prompt: <yes/no>
- unknown QA status: <yes/no>
- unknown Policy status: <yes/no>
- unknown Summary status: <yes/no>
- unknown approval status: <yes/no>
- unknown next prompt readiness: <yes/no>

## 9. Cross-note Conflict Summary

| Conflict | Present | Source artifacts | Risk | Human PM attention |
| --- | --- | --- | --- | --- |
| QA result passed but QA note reports unresolved issue | <yes/no/unknown> | <sources> | <risk> | <attention> |
| Policy decision ok but Policy note reports approval boundary concern | <yes/no/unknown> | <sources> | <risk> | <attention> |
| Artifact summary reports missing evidence but PM briefing says ready | <yes/no/unknown> | <sources> | <risk> | <attention> |
| git_diff.patch indicates implementation change but human_summary says docs-only | <yes/no/unknown> | <sources> | <risk> | <attention> |
| approval.json says approved but Human PM review evidence missing | <yes/no/unknown> | <sources> | <risk> | <attention> |
| next prompt exists but policy status is blocked | <yes/no/unknown> | <sources> | <risk> | <attention> |
| External Executor completed but tests missing | <yes/no/unknown> | <sources> | <risk> | <attention> |
| QA note missing but PM briefing claims QA passed without source | <yes/no/unknown> | <sources> | <risk> | <attention> |

## 10. Risk Summary

| Risk Category | Level | Evidence | Recommended Handling |
| --- | --- | --- | --- |
| qa_risk | <level> | <evidence> | <handling> |
| policy_risk | <level> | <evidence> | <handling> |
| artifact_summary_risk | <level> | <evidence> | <handling> |
| pm_briefing_risk | <level> | <evidence> | <handling> |
| scope_uncertainty_risk | <level> | <evidence> | <handling> |
| approval_boundary_risk | <level> | <evidence> | <handling> |
| external_executor_boundary_risk | <level> | <evidence> | <handling> |
| missing_evidence_risk | <level> | <evidence> | <handling> |
| contradiction_risk | <level> | <evidence> | <handling> |
| next_prompt_risk | <level> | <evidence> | <handling> |
| human_pm_attention_risk | <level> | <evidence> | <handling> |

## 11. Human PM Attention Aggregated

- Confirm that PM briefing is not Formal Approval.
- Confirm that PM briefing generated is not approval.
- Confirm that Summary generated is not approval.
- Confirm that Artifact summary is not Formal Approval.
- Confirm that External Executor completed is not approval.
- Confirm that QA pass is not approval.
- Confirm that Policy pass is not approval.
- Confirm that QA / Policy decision candidates are not Formal Approval.
- Review QA review note before relying on quality conclusions.
- Review Policy review note before relying on policy conclusions.
- Review artifact_summary.md before relying on artifact completeness.
- Review missing / unknown evidence.
- Review cross-note conflicts.
- Decide whether to proceed to the next task.
- Decide whether a next prompt should be drafted, revised, deferred, or rejected.

## 12. Recommended Review Order

1. Read PM briefing Executive Summary.
2. Check AI Note Integration Summary.
3. Review Artifact Summary Highlights for missing / unknown evidence.
4. Review QA Review Note Summary and source QA note if risk is medium or higher.
5. Review Policy Review Note Summary and source Policy note if risk is medium or higher.
6. Review Cross-note Conflict Summary.
7. Review Source Artifact Traceability for key claims.
8. Confirm Human PM Attention Aggregated.
9. Decide whether next task / next prompt can proceed.

## 13. Next Prompt Readiness

- next prompt present?: <yes/no>
- next prompt draft present?: <yes/no>
- next prompt readiness status: <ready_for_human_review | needs_revision | blocked | not_generated | unknown>
- policy status impact: <impact>
- QA status impact: <impact>
- missing evidence impact: <impact>
- Human PM decision required: yes
- Boundary note: next prompt readiness is not approval.

## 14. Source Artifact Traceability

| Claim / section | Source artifact | Source role | Present | Confidence | Notes |
| --- | --- | --- | --- | --- | --- |
| QA conclusion | qa_review_note.md | QA AI | <yes/no> | <confidence> | <notes> |
| QA conclusion | qa_result.json | Governance normalization flow | <yes/no> | <confidence> | <notes> |
| QA conclusion | test_result.txt | Governance normalization flow | <yes/no> | <confidence> | <notes> |
| Policy conclusion | policy_review_note.md | Policy AI | <yes/no> | <confidence> | <notes> |
| Policy conclusion | policy_decision.json | Governance normalization flow | <yes/no> | <confidence> | <notes> |
| Artifact completeness | artifact_summary.md | Summary AI | <yes/no> | <confidence> | <notes> |
| Scope conclusion | git_diff.patch | Governance normalization flow | <yes/no> | <confidence> | <notes> |
| Approval boundary | approval.json | Human PM governed flow | <yes/no> | <confidence> | <notes> |
| Approval boundary | policy_decision.json | Governance normalization flow | <yes/no> | <confidence> | <notes> |
| Approval boundary | policy_review_note.md | Policy AI | <yes/no> | <confidence> | <notes> |
| Missing / unknown | artifact inventory | Integrated PM briefing | <yes/no> | <confidence> | <notes> |
| Next prompt readiness | next_cline_prompt.md | next prompt flow | <yes/no> | <confidence> | <notes> |
| Next prompt readiness | next_cline_prompt_draft.md | next prompt flow | <yes/no> | <confidence> | <notes> |

## 15. Final Boundary Reminder

- PM briefing generated is not approval.
- PM briefing integrated view is not approval.
- Summary generated is not approval.
- Artifact summary is not Formal Approval.
- External Executor completed is not approval.
- QA pass is not approval.
- Policy pass is not approval.
- Review ok is not approval.
- QA decision candidate is not Formal Approval.
- Policy decision candidate is not Formal Approval.
- Next prompt readiness is not approval.
- Human PM final authority remains required.
- Human PM may adopt, revise, defer, or reject any AI-generated summary, briefing, note, candidate, or next-step suggestion.

## 25. Example Field Values

Recommended example values:

* Briefing status: `ready_for_human_review`
* Integrated notes: `qa_review_note.md, policy_review_note.md, artifact_summary.md`
* Formal approval: `not_generated`
* Human PM final authority: `required`
* QA note status: `available`
* QA status: `passed`
* QA decision candidate: `qa_ok_candidate`
* Policy note status: `available`
* Policy status: `needs_human_review`
* Policy decision candidate: `policy_needs_human_review_candidate`
* Artifact summary status: `ready_for_human_review`
* PM briefing risk: `medium`
* Missing / unknown evidence status: `warning`
* Next prompt readiness: `needs_revision`
* Recommended Human PM action: `review_ai_notes_before_next_prompt`

## 26. Relationship with Existing PM Review Briefing Template

* This integrated template is an extension candidate for `docs/governance/56_pm_review_briefing_template_design.md`.
* It does not break the existing template.
* It adds a future integrated view over QA / Policy / Summary artifacts before generator integration work begins.
* It keeps the existing PM briefing concept as a Human PM-readable briefing draft.
* 今回は実装変更しない。

## 27. Relationship with QA Review Note Template

* `qa_review_note.md` is the specialist note for quality, tests, scope, and summary consistency.
* PM briefing should summarize key QA findings for Human PM.
* PM briefing does not replace `qa_review_note.md`.
* QA pass is not approval.
* QA decision candidate is not Formal Approval.

## 28. Relationship with Policy Review Note Template

* `policy_review_note.md` is the specialist note for policy, prohibited operations, approval boundary, dangerous operations, and secret handling.
* PM briefing should summarize key Policy findings for Human PM.
* PM briefing does not replace `policy_review_note.md`.
* Policy pass is not approval.
* Policy decision candidate is not Formal Approval.

## 29. Relationship with Artifact Summary Template

* `artifact_summary.md` is the summary material over Governance artifacts and specialist AI notes.
* PM briefing should consume the major highlights from `artifact_summary.md`.
* PM briefing does not replace `artifact_summary.md`.
* Artifact summary is not Formal Approval.
* Summary generated is not approval.

## 30. Safety Constraints

The following constraints remain mandatory.

* 実API / LLM呼び出しをしない。
* External Executorを起動しない。
* Cline / Claude Code / Cursor / Codexへ自動投入しない。
* commit / push / merge / PR作成をしない。
* Azure / SaaS / DB / 本番操作をしない。
* raw prompt / raw response / system prompt / secret / token / `.env` を保存しない。
* Formal Approvalを生成しない。
* `approval.json` を生成・更新しない。
* finalized `review_result` を確定しない。
* `next_cline_prompt.md` / `next_cline_prompt_draft.md` を生成しない。
* Human PM final authorityを維持する。
* PM briefing templateはQA / Policy / Summary noteを置き換えない。

## 31. Acceptance Criteria

This design is acceptable when the following are true.

* `docs/governance/84_pm_briefing_ai_note_integration_template_design.md` is created.
* The purpose, scope, and non-goals of the PM briefing AI note integration template are clear.
* The integrated PM briefing structure is defined.
* The reference policy for `qa_review_note.md`, `policy_review_note.md`, and `artifact_summary.md` is organized.
* AI Note Integration Summary is defined.
* QA / Policy / Artifact Summary sections are defined.
* Missing / Unknown Evidence, Cross-note Conflict Summary, and Risk Summary are defined.
* Human PM Attention Aggregated is defined.
* Source Artifact Traceability is defined.
* Recommended Review Order and Next Prompt Readiness are defined.
* Boundary Reminder is defined.
* Markdown Template Draft is included.
* It explicitly says PM briefing generated / Summary generated / QA pass / Policy pass / candidates are not approval.
* Human PM final authority is maintained.
* It is explicit that this task does not implement integration.

## 32. Recommended Next Step

Recommended next candidate:

* Sprint 14 Task 6.3: PM briefing AI note integration manual sample

Reason:

* Sprint 14 Task 6整理で各AI noteとPM briefingの接続方針を整理済みである。
* 今回Task 6.2で統合版PM briefing templateを定義した。
* 次はmanual sampleでHuman PMから見た統合版PM briefingの実物イメージを確認するのが自然である。
* 実装変更の前に、統合ビューの読みやすさと責任分界を確認する必要がある。
