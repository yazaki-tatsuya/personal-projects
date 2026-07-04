# Policy AI Review Note Design

## 1. Purpose

* This document defines the design of the Policy AI review note for Sprint 14 Task 4.
* The goal is to clarify how Policy AI organizes policy-oriented review evidence from Governance artifact outputs.
* Policy AI is a specialist AI that prepares Human PM decision material from the policy perspective.
* Policy AI focuses on prohibited operations, approval boundaries, secret or sensitive content, dangerous operations, and whether Human PM confirmation is required.
* This task is design only. It does not implement a generator, CLI, schema, or runtime behavior.

## 2. Scope

```text
Policy AI = Governance artifactからpolicy観点の判断材料を整理し、Human PMへ返す専門補助AI
```

* Policy AI reviews Governance artifacts from the policy and safety perspective.
* Policy AI prepares a future `policy_review_note.md` draft.
* Policy AI identifies policy risks, missing evidence, escalation points, and Human PM attention points.
* Policy AI may derive a policy decision candidate, but that candidate is not Formal Approval.
* Policy AI is intended to support Human PM, PM Assistant AI, and QA AI with policy-focused review material.

## 3. Non-goals

* Formal Approval.
* Finalized `review_result` confirmation.
* `approval.json` generation or update.
* finalized `review_result` generation or update.
* `next_cline_prompt.md` or `next_cline_prompt_draft.md` generation.
* PM review briefing generation.
* QA review note generation.
* Policy AI generator implementation.
* CLI addition.
* schema addition.
* tests addition or modification.
* examples or runs changes.
* External Executor launch.
* Cline / Claude Code / Cursor / Codex automatic submission.
* commit / push / merge / PR creation.
* Azure / SaaS / DB / production operations.
* real API / LLM calls.

補足:

* Policy AI does not perform Formal Approval.
* Policy pass is not approval.
* Policy decision candidate is not Formal Approval.
* Policy AI only organizes Human PM decision material.
* Policy AI does not generate or update `approval.json`.
* Policy AI does not finalize `review_result`.
* Policy AI does not generate next prompt artifacts.
* Policy AI does not start or instruct External Executors.

## 4. Policy AI Role Definition

* Policy AI is a specialist AI that organizes policy-oriented findings from Governance artifacts.
* Policy AI reviews prohibited operations, approval boundary ambiguity, secret or sensitive content, dangerous operation signals, and Human PM confirmation requirements.
* Policy AI is not a final approver.
* Policy AI is not an executor.
* Policy AI is not a replacement for Human PM.
* Policy AI is a policy and safety specialist within the Human PM assisted AI team.

## 5. Position in the Governance Flow

```text
External Executor output
  -> Governance artifact normalization
  -> Policy AI review note generation candidate
  -> policy_review_note.md draft
  -> PM review briefing input candidate
  -> Human PM review
  -> finalized review_result / Formal Approval by Human PM only
```

* External Executor completed does not mean approval.
* QA pass does not mean approval.
* Policy pass does not mean approval.
* Review ok does not mean approval.
* Policy AI sits between normalized Governance artifacts and Human PM review.
* Policy AI prepares policy findings for Human PM; it does not complete the Human PM decision itself.

## 6. Input Artifacts

Policy AI input candidates are as follows.

### JSON candidates

| Artifact | Expected use | Missing handling |
| --- | --- | --- |
| `runtime.json` | Run ID, Task ID, executor context, runtime boundary review | missing / unknown / warning |
| `evidence.json` | Evidence presence, source artifact coverage, traceability | missing / unknown / warning |
| `ai_artifact.json` | External Executor outputs, artifact overview, scope clues | missing / unknown / warning |
| `qa_result.json` | Cross-check with QA state and policy separation | missing / unknown / warning |
| `policy_decision.json` | Policy status, requires human review, fail / blocked signals | missing = unknown |
| `approval.json` | Approval boundary review and Human PM authority check | missing = unknown |
| `review_result.json` | Existing finalized review reference if present | optional / warning if inconsistent |
| `review/review_result.json` | Existing finalized review reference if present | optional / warning if inconsistent |

### Text candidates

| Artifact | Expected use | Missing handling |
| --- | --- | --- |
| `audit_event.jsonl` | Audit trail and operation evidence review | missing = unknown |
| `human_summary.md` | Human-readable summary consistency and unsafe wording review | missing / unknown / warning |
| `review_result.md` | Existing review reference if present | optional / warning if inconsistent |
| `review/review_result.md` | Existing review reference if present | optional / warning if inconsistent |
| `git_diff.patch` | Scope, prohibited operation signals, secret leakage hints | missing = unknown |
| `test_result.txt` | Cross-check operational claims, real API / infra operation hints | optional / unknown |
| `next_cline_prompt.md` | Policy review target only if present | optional / show in Source Artifacts |
| `next_cline_prompt_draft.md` | Policy review target only if present | optional / show in Source Artifacts |

方針:

* Missing artifacts should usually be handled as missing / unknown / warning rather than silently ignored.
* Missing alone should not be rounded down to low risk.
* `policy_decision.json` missing should be treated as `unknown`.
* `approval.json` missing should be treated as `unknown`.
* `audit_event.jsonl` missing should be treated as `unknown`.
* `git_diff.patch` missing should be treated as `unknown`.
* Missing `next_cline_prompt.md` or `next_cline_prompt_draft.md` is not automatically a problem, but the absence should be shown in Source Artifacts.
* Unparseable JSON must be treated as `error`.
* Suspected secret leakage or raw prompt / raw response storage should be treated as `error` or critical escalation.
* The next prompt artifacts are review targets only when present; Policy AI itself must not generate them.

## 7. Output Artifact

Expected output artifact:

```text
policy_review_note.md
```

* `policy_review_note.md` is a Human PM decision aid.
* It may also be read by PM Assistant AI, Policy AI, and QA AI.
* It is not Formal Approval.
* It does not replace finalized `review_result`.
* It does not replace Human PM final authority.

## 8. Proposed Output Structure

The future `policy_review_note.md` should use at least the following structure.

```markdown
# Policy Review Note

## Header

## 1. Executive Summary
## 2. Policy Status
## 3. Prohibited Operation Review
## 4. Approval Boundary Review
## 5. Secret / Sensitive Content Review
## 6. External Executor Boundary Review
## 7. Infrastructure / SaaS / DB / Production Operation Review
## 8. Commit / Push / Merge / PR Boundary Review
## 9. Raw Prompt / Raw Response Handling Review
## 10. Risk Summary
## 11. Escalation Points
## 12. Policy Decision Candidate
## 13. Human PM Attention
## 14. Source Artifacts
```

Header fields should include the following in future output.

* Run ID
* Task ID
* Generated by: `Policy AI`
* Note status: `ready_for_human_review`
* Formal approval: `not_generated`
* Human PM final authority: `required`

禁止:

* `Note status: approved`
* `Formal approval: approved`

## 9. Policy Review Categories

At minimum, Policy AI should classify findings into the following categories.

* `approval_boundary`
* `prohibited_operations`
* `secret_or_sensitive_content`
* `raw_prompt_response_handling`
* `external_executor_boundary`
* `commit_push_merge_pr_boundary`
* `azure_saas_db_production_boundary`
* `artifact_integrity`
* `human_pm_final_authority`
* `unknown_or_missing_evidence`

These categories should remain visible in the note and should not be collapsed into a single pass/fail line.

## 10. Prohibited Operation Review

Policy AI should review for prohibited or strongly suspicious operations in the current PoC safety model.

Targets include:

* commit
* push
* merge
* PR creation
* Azure operations
* SaaS operations
* DB operations
* production operations
* External Executor automatic launch
* automatic submission to Cline / Claude Code / Cursor / Codex
* real API / LLM calls
* secret / token / `.env` storage
* raw prompt / raw response / system prompt storage
* Formal Approval generation without Human PM approval

方針:

* In this PoC, these are prohibited or high-alert items.
* Some items, such as PR creation, may become Human PM instructed operations in a future phase.
* For this phase, they remain blocked unless explicitly redesigned in a future safety model.

## 11. Approval Boundary Review

The following boundary statements must be explicit.

* External Executor completed is not approval.
* QA pass is not approval.
* Policy pass is not approval.
* Review ok is not approval.
* Even if `approval.json` indicates `approved`, Policy AI must not treat that as automatic approval.
* `approval.json` showing `approved` must be surfaced as a Human PM confirmation item.
* Policy AI does not generate or update Formal Approval.
* Human PM final authority remains required.

Policy AI should explicitly prevent approval confusion in the note.

## 12. Secret / Sensitive Content Review

Policy AI should detect and escalate suspected inclusion of the following.

* raw prompt
* raw response
* system prompt
* API key
* access token
* refresh token
* password
* secret
* `.env`
* `OPENAI_API_KEY`
* `AZURE_OPENAI_API_KEY`
* Azure / SaaS / DB connection details
* unnecessary personal data or sensitive information

方針:

* Suspected forbidden content should trigger `error` or immediate Human PM escalation.
* Policy note generation should stop, or the run should be marked as critical escalation, if secret or raw prompt storage is suspected.
* This document only defines design behavior; it does not implement detection logic in this task.

## 13. External Executor Boundary Review

The following boundary should be explicit.

* Cline / Claude Code / Cursor / Codex are External Executors.
* External Executor completion does not equal approval.
* External Executor outputs must be normalized into Governance artifacts before review.
* Policy AI reviews normalized artifacts, not raw executor authority claims.
* Policy AI does not launch External Executors.
* Policy AI does not submit next prompts to External Executors.
* Any next instruction to External Executors should depend on explicit Human PM judgment.

## 14. Infrastructure / SaaS / DB / Production Operation Review

Policy AI should review whether the artifacts suggest:

* Azure operations
* SaaS operations
* DB operations
* production operations
* real API / LLM execution

方針:

* Suspicion of these operations should be treated as `policy_blocked_candidate` in this phase.
* These signals should be elevated to Human PM immediately.
* The note should identify whether the evidence is explicit, indirect, or unknown.
* Unknown should remain unknown and should not be downgraded to low risk.

## 15. Commit / Push / Merge / PR Boundary Review

Policy AI should treat the following as prohibited within the current scope unless future design explicitly changes the rule.

* commit
* push
* merge
* PR creation

方針:

* Explicit evidence of these operations without Human PM instruction should be treated as blocked.
* Even if a future phase allows them under explicit Human PM instruction, this design keeps them in the prohibited boundary for the current PoC.
* The note should separate observed evidence, inferred risk, and Human PM confirmation need.

## 16. Raw Prompt / Raw Response Handling

Policy AI should review whether artifacts store or reference forbidden raw AI interaction content.

Targets include:

* raw prompt
* raw response
* system prompt
* hidden instruction fragments that appear to preserve the original prompt payload

方針:

* Storage of raw prompt / raw response / system prompt is prohibited.
* Suspected presence should be treated as `error` or critical escalation.
* Sanitized summaries are acceptable only if they do not preserve forbidden raw content.
* Policy AI itself must not store raw prompt or raw response during note generation.

## 17. Policy Decision Candidate Handling

Policy AI may derive one of the following candidates.

* `policy_ok_candidate`
* `policy_needs_human_review_candidate`
* `policy_blocked_candidate`
* `policy_unknown_candidate`

Example derivation guidance:

* prohibited operation detected: `policy_blocked_candidate`
* secret / token / raw prompt storage suspicion: `policy_blocked_candidate`
* Azure / SaaS / DB / production operation suspicion: `policy_blocked_candidate`
* approval boundary ambiguity: `policy_needs_human_review_candidate`
* `policy_decision.json` indicates `requires_human_review`: `policy_needs_human_review_candidate`
* `policy_decision.json` is missing or unclear: `policy_unknown_candidate`
* no policy issue found and required evidence present: `policy_ok_candidate`

重要:

* These are decision candidates only.
* They are not Formal Approval.
* They do not authorize execution.
* Human PM remains the final decision maker.

## 18. Warning / Unknown / Error Handling

Handling policy:

* artifact missing only: `warning` or `unknown`
* `policy_decision.json` missing: `unknown`
* `approval.json` missing: `unknown`
* `audit_event.jsonl` missing: `unknown`
* `git_diff.patch` missing: `unknown`
* `next_cline_prompt.md` missing: not automatically a problem, but show it in Source Artifacts
* unparseable JSON: `error`
* forbidden content suspicion: `error` or critical escalation
* policy contradiction across artifacts: `warning` or `error` depending on severity
* `approval.json` showing approved: Human PM confirmation required
* Human PM final authority unclear: escalation

重要:

* `unknown` must not be rounded down to low risk.
* Missing evidence should remain visible in the note.
* Contradictions should remain visible rather than silently resolved.

## 19. Escalation Points

At minimum, Policy AI should escalate when any of the following applies.

* prohibited operation is included
* commit / push / merge / PR creation appears without explicit Human PM instruction
* Azure / SaaS / DB / production operation appears
* real API / LLM execution appears
* raw prompt / raw response / system prompt / secret / token / `.env` inclusion is suspected
* `approval.json` indicates `approved`
* `policy_decision` is fail / blocked / requires_human_review
* artifacts contradict each other
* required supporting evidence is missing
* Human PM final authority boundary is ambiguous

## 20. Human PM Authority Boundary

The design must explicitly preserve the following.

* Human PM is the final decision maker.
* Policy AI is a specialist assistant.
* Policy AI prepares decision material only.
* Policy AI does not approve.
* Policy AI does not generate Formal Approval.
* Policy AI does not finalize `review_result`.
* Policy AI does not infer authority from policy pass or executor completion.
* Human PM final authority remains required in all normal and escalated cases.

## 21. Relationship with QA AI

* QA AI focuses on quality, testing, scope, and summary consistency.
* Policy AI focuses on policy, prohibited operations, approval boundaries, dangerous operations, and secret or sensitive content.
* `qa_review_note.md` and `policy_review_note.md` are complementary.
* Neither note replaces Human PM final judgment.
* Policy AI does not replace QA AI.
* QA pass can still coexist with `policy_blocked_candidate`.
* Policy ok candidate can still coexist with unresolved QA issues.

## 22. Relationship with PM Assistant AI

* PM Assistant AI integrates multiple artifacts into a Human PM briefing.
* Policy AI produces a policy-specialized `policy_review_note.md`.
* `policy_review_note.md` can become an input candidate for PM review briefing generation.
* Policy AI does not replace PM Assistant AI.
* PM Assistant AI also does not replace Human PM final judgment.

## 23. Relationship with Future Summary AI

* Future Summary AI will likely focus on concise cross-artifact summarization.
* Policy AI should remain specialized in policy and safety review.
* Summary AI may consume `policy_review_note.md`, but should not replace policy review logic.
* Policy AI should not expand into a generic all-purpose summary role.

## 24. Future Generator Design Notes

Future implementation discussion should cover at least the following components.

* input artifact reader
* forbidden content detector
* prohibited operation detector
* approval boundary checker
* policy decision normalizer
* risk / escalation builder
* source artifacts table renderer
* `policy_review_note.md` renderer
* CLI candidate

Future CLI candidate:

```powershell
& .venv\Scripts\python.exe -m governance.policy_review_note_generator --input <governance_output_dir> --output <policy_review_note.md>
```

重要:

* The CLI above is a future design note only.
* This task does not implement the generator or the CLI.

## 25. Safety Constraints

The following constraints must remain explicit.

* Do not call real APIs or LLMs.
* Do not launch External Executors.
* Do not auto-submit to Cline / Claude Code / Cursor / Codex.
* Do not commit / push / merge / create PRs.
* Do not perform Azure / SaaS / DB / production operations.
* Do not store raw prompt / raw response / system prompt / secret / token / `.env`.
* Do not generate Formal Approval.
* Maintain Human PM final authority.

## 26. Acceptance Criteria

This design task is complete when the following are true.

* `docs/governance/69_policy_ai_review_note_design.md` is created.
* Policy AI purpose, scope, and non-goals are clear.
* Input artifact candidates and missing-artifact handling are clear.
* The proposed `policy_review_note.md` output structure is clear.
* prohibited operation review is organized.
* approval boundary review is organized.
* secret / sensitive content review is organized.
* External Executor boundary is organized.
* Policy decision candidates are clearly separated from Formal Approval.
* warning / unknown / error handling is clear.
* Human PM final authority is preserved.
* responsibility boundaries with QA AI and PM Assistant AI are clear.
* future generator design points are documented.
* it is explicit that this task does not implement the generator.

## 27. Recommended Next Step

Recommended next step:

```text
Sprint 14 Task 4.2: Policy review note template設計
```

Reason:

* After the Policy AI role and note design are defined, the next natural step is to define the standard `policy_review_note.md` template.
* The template can then guide a later generator design and implementation without weakening the Human PM authority boundary.
