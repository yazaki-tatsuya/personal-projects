# Summary AI Artifact Summary Design

## 1. Purpose

* This document defines the design of the Summary AI artifact summary for Sprint 14 Task 5.
* The goal is to clarify how Summary AI organizes multiple Governance artifacts and AI notes into a Human PM-readable summary.
* Summary AI is a specialist AI that reduces reading volume for Human PM and makes review attention points easier to inspect.
* Summary AI is intended to summarize what happened, what can be confirmed, what remains unconfirmed, and what Human PM should inspect next.
* This task adds documentation only. It does not implement a generator, CLI, schema, runtime behavior, or sample artifact files.

## 2. Scope

```text
Summary AI = Governance artifactや各AI noteをHuman PM向けに短く整理する専門補助AI
```

* Summary AI reads normalized Governance artifacts and, when present, AI-generated review notes.
* Summary AI prepares a future `artifact_summary.md` candidate for Human PM review.
* Summary AI helps Human PM reduce reading load and identify the most important review points.
* Summary AI may also support PM Assistant AI, QA AI, and Policy AI as a readable cross-artifact summary layer.
* Summary AI is limited to summarization and visibility improvement.
* Summary AI keeps unknown, missing, and warning signals visible rather than flattening them.

## 3. Non-goals

* Formal Approval.
* Human PM final judgment replacement.
* `approval.json` generation or update.
* finalized `review_result` confirmation or update.
* `next_cline_prompt.md` / `next_cline_prompt_draft.md` generation.
* PM review briefing confirmation.
* PM Assistant AI replacement.
* QA AI replacement.
* Policy AI replacement.
* Summary AI generator implementation.
* CLI addition.
* schema addition.
* tests addition or modification.
* examples / runs / sample artifact file addition.
* PM review briefing generator modification.
* QA review note generator modification.
* Policy review note generator modification.
* next prompt generator modification.
* input builder / converter modification.
* External Executor launch.
* Cline / Claude Code / Cursor / Codex automatic submission.
* commit / push / merge / PR creation.
* Azure / SaaS / DB / production operations.
* real API / LLM calls.

明記:

* Summary AI is a summarization specialist, not an approver.
* Summary generated is not approval.
* Summary AI does not generate or update `approval.json`.
* Summary AI does not finalize `review_result`.
* Summary AI does not generate next prompt artifacts.
* Summary AI does not start External Executor.
* Summary AI does not auto-submit to external AI development tools.

## 4. Summary AI Role Definition

* Summary AI is a specialist AI that summarizes Governance artifacts and AI notes for Human PM.
* Summary AI is intended to reduce the amount of reading required by Human PM and to organize the points that still require inspection.
* Summary AI focuses on four central questions.

  * what happened
  * what can be confirmed
  * what remains unknown or missing
  * what Human PM should inspect next

* Summary AI is not an approval engine.
* Summary AI is not a replacement for PM Assistant AI.
* Summary AI is not a replacement for QA AI.
* Summary AI is not a replacement for Policy AI.
* Summary AI is not a replacement for Human PM.
* Summary AI only organizes review targets and evidence visibility.
* Summary AI does not convert a candidate into a final decision.

基本方針:

* Summary AIは、Governance artifactや各AI noteをHuman PM向けに要約する専門AIである。
* Summary AIは、Human PMが読む情報量を減らし、確認すべき論点を整理する。
* Summary AIは、PM Assistant AI / QA AI / Policy AI を置き換えない。
* Summary AIはFormal Approvalを行わない。
* Summary generatedはapprovalではない。
* Summary AIは、判断結果を確定するのではなく、確認対象を見える化する。

## 5. Position in the Governance Flow

```text
External Executor output
  -> Governance artifact normalization
  -> specialist notes such as qa_review_note.md / policy_review_note.md / pm_review_briefing.md
  -> Summary AI artifact summary candidate
  -> artifact_summary.md draft
  -> Human PM review
  -> finalized review_result / Formal Approval by Human PM only
```

* External Executor completed does not mean approval.
* QA pass does not mean approval.
* Policy pass does not mean approval.
* Review ok does not mean approval.
* Policy decision candidate does not mean Formal Approval.
* Summary AI sits after artifact normalization and may summarize both normalized artifacts and specialist notes.
* `artifact_summary.md` may become an input candidate for PM review briefing.
* Summary AI does not replace PM Assistant AI as the integrator for Human PM briefing.
* Summary AI does not replace Human PM final review.

役割整理:

* PM Assistant AI:
  * Human PM向けのreview briefingを作る統合役
  * 進行判断の材料を構造化する
* QA AI:
  * 品質・テスト・scope・summary consistencyを見る専門AI
* Policy AI:
  * 禁止事項・承認境界・危険操作・secret混入を見る専門AI
* Summary AI:
  * 複数artifactや各AI noteを短く要約し、Human PMが確認しやすい形に整理する専門AI

重要:

* Summary AIはPM Assistant AIを置き換えない。
* Summary AIの出力は、PM review briefingの入力候補になりうる。
* PM Assistant AIはSummary AIの出力を参照してHuman PM向けbriefingを作れる。
* ただし、PM Assistant AIもSummary AIもHuman PMの最終判断を代替しない。

## 6. Input Artifacts

Summary AI input candidates are as follows.

### 6.1 JSON candidates

| Artifact | Expected use | Missing handling |
| --- | --- | --- |
| `runtime.json` | Run ID, Task ID, runtime context, boundary context | missing / unknown / warning |
| `evidence.json` | Evidence coverage, source artifact overview | missing / unknown / warning |
| `ai_artifact.json` | External Executor output summary, changed file clues | missing / unknown / warning |
| `qa_result.json` | QA status cross-reference | missing / unknown / warning |
| `policy_decision.json` | policy status and boundary cross-reference | missing / unknown / warning |
| `approval.json` | approval boundary visibility only | missing / unknown |
| `review_result.json` | finalized review reference if present | optional / warning if inconsistent |
| `review/review_result.json` | finalized review reference if present | optional / warning if inconsistent |

### 6.2 Text / Markdown candidates

| Artifact | Expected use | Missing handling |
| --- | --- | --- |
| `audit_event.jsonl` | audit trail overview | missing / unknown |
| `human_summary.md` | Human-readable summary reference | missing / unknown / warning |
| `review_result.md` | finalized review reference if present | optional / warning if inconsistent |
| `review/review_result.md` | finalized review reference if present | optional / warning if inconsistent |
| `qa_review_note.md` | QA specialist note summary input | missing = unknown |
| `policy_review_note.md` | Policy specialist note summary input | missing = unknown |
| `pm_review_briefing.md` | PM briefing relationship summary input | missing = unknown |
| `git_diff.patch` | change / scope summary input | missing = unknown |
| `test_result.txt` | test evidence overview input | missing = unknown |
| `next_cline_prompt.md` | review target only if present | missing shown only |
| `next_cline_prompt_draft.md` | review target only if present | missing shown only |

方針:

* These artifacts are input candidates, not mandatory execution triggers.
* Missing artifacts should generally be shown as missing / unknown / warning rather than silently ignored.
* Missing alone should not be rounded down to low risk.
* `qa_review_note.md` missing should be shown as `unknown` in the QA summary.
* `policy_review_note.md` missing should be shown as `unknown` in the Policy summary.
* `pm_review_briefing.md` missing should be shown as `unknown` in the PM Briefing summary.
* Missing `next_cline_prompt.md` or `next_cline_prompt_draft.md` is not automatically a problem, but the absence should be shown.
* Unparseable JSON must be treated as `error`.
* Suspected secret leakage or raw prompt / raw response / system prompt storage must be treated as `error` or critical escalation.
* `next_cline_prompt.md` / `next_cline_prompt_draft.md` are summary targets only when present.
* Summary AI itself must not generate next prompt artifacts.
* raw prompt / raw response / system prompt / secret / token / `.env` は保存しない前提とする。

## 7. Output Artifact

Expected output artifact:

```text
artifact_summary.md
```

* `artifact_summary.md` is a Human PM-oriented summary aid.
* It may also be read by Human PM / PM Assistant AI / QA AI / Policy AI / Summary AI.
* It is not Formal Approval.
* It does not replace finalized `review_result`.
* It does not replace `approval.json`.
* It does not replace `pm_review_briefing.md`.
* It is an input candidate for later PM briefing, not a final decision artifact.

将来候補:

```text
governance/artifact_summary_generator.py
```

* This future generator is only a design note in this document.
* It is not implemented in this task.

## 8. Proposed Output Structure

The future `artifact_summary.md` should use at least the following structure.

```markdown
# Artifact Summary

## Header

## 1. Executive Summary
## 2. Artifact Inventory
## 3. Change / Scope Summary
## 4. QA Summary
## 5. Policy Summary
## 6. PM Briefing Summary
## 7. Missing / Unknown Evidence
## 8. Risk and Attention Summary
## 9. Human PM Attention
## 10. Source Artifacts
```

Header should include the following future fields.

* Run ID
* Task ID
* Generated by: `Summary AI`
* Summary status: `ready_for_human_review`
* Formal approval: `not_generated`
* Human PM final authority: `required`

禁止:

* `Summary status: approved`
* `Formal approval: approved`
* `Human PM final authority: not_required`

方針:

* Header status is the state of the summary artifact, not a decision state.
* `Formal approval: not_generated` keeps the authority boundary explicit.
* `Human PM final authority: required` must remain visible.

## 9. Summary Categories

At minimum, Summary AI should classify summary content into the following categories.

* `artifact_inventory_summary`
* `change_scope_summary`
* `qa_summary`
* `policy_summary`
* `pm_briefing_summary`
* `missing_unknown_evidence_summary`
* `risk_attention_summary`
* `human_pm_attention_summary`
* `source_artifacts_summary`

These categories should remain visible instead of being collapsed into a single yes/no conclusion.

## 10. Artifact Inventory Summary

Summary AI should be able to organize the following.

* which Governance artifacts are present
* which AI notes are present
* which artifacts are missing
* which artifacts were reviewed by the summary process
* which artifacts appear to require attention
* which artifacts can become PM review briefing input candidates

Recommended Source Artifacts table columns:

| Artifact | Present | Reviewed | Role | Status | Notes |
| --- | --- | --- | --- | --- | --- |

方針:

* `Reviewed` means Summary AI could inspect the artifact, not that Human PM has approved it.
* Missing artifacts should remain visible.
* Optional artifact absence should not be hidden.
* Candidate input status for PM briefing should be expressed in notes or role fields.

## 11. Change / Scope Summary

Summary AI should be able to organize the following.

* changed target files
* added files
* updated files
* deleted files
* whether implementation changes exist
* whether the change set appears docs-only
* whether test files changed
* whether `schemas/` / `examples/` / `runs/` changed
* whether there is a possible out-of-scope change
* whether change coverage remains unknown because `git_diff.patch` is missing

方針:

* Summary AI does not perform git operations.
* Summary AI does not commit / push / merge / create PR.
* Summary AI does not finalize diff review.
* Summary AI only organizes scope-check material for Human PM.
* `git_diff.patch` missing should remain `unknown`.

## 12. QA Note Summary

Summary AI should be able to organize the following.

* whether `qa_review_note.md` exists
* QA status
* QA decision candidate
* test result overview
* missing QA evidence
* QA risk
* whether unresolved QA issues remain
* Human PM confirmation points when QA issues remain

Boundary statements that must remain explicit:

* QA AI does not perform Formal Approval.
* QA pass is not approval.
* QA decision candidate is not Formal Approval.

Missing handling:

* If `qa_review_note.md` is missing, QA Summary should remain `unknown` and be shown to Human PM.

## 13. Policy Note Summary

Summary AI should be able to organize the following.

* whether `policy_review_note.md` exists
* Policy status
* Policy decision candidate
* prohibited operation detection signals
* approval boundary concerns
* secret / sensitive content concerns
* missing policy evidence
* unresolved policy issues
* Human PM confirmation points when policy issues remain

Boundary statements that must remain explicit:

* Policy AI does not perform Formal Approval.
* Policy pass is not approval.
* Policy decision candidate is not Formal Approval.

Missing handling:

* If `policy_review_note.md` is missing, Policy Summary should remain `unknown` and be shown to Human PM.

## 14. PM Briefing Relationship

The relationship with PM briefing should be explicit.

* `artifact_summary.md` can become an input candidate for PM review briefing.
* PM Assistant AI can integrate `artifact_summary.md`, `qa_review_note.md`, `policy_review_note.md`, `human_summary.md`, and other Governance artifacts when preparing Human PM briefing.
* Summary AI does not finalize PM review briefing.
* Summary AI does not replace PM Assistant AI.
* PM Assistant AI also does not replace Human PM final judgment.
* A future PM review briefing generator may read `artifact_summary.md`, but that is not implemented in this task.

## 15. Unknown / Missing Evidence Summary

Summary AI should be able to organize the following.

* missing artifact list
* unknown status list
* unparseable artifacts
* artifacts not reviewed
* diff not confirmed
* test result not confirmed
* `qa_review_note.md` missing
* `policy_review_note.md` missing
* `pm_review_briefing.md` missing
* next prompt missing
* approval status unknown

方針:

* unknown should not be rounded down to low risk.
* missing artifacts should be shown as Human PM review targets.
* missing next prompt artifacts are not automatically a problem, but should still be shown.
* parse failure should be escalated as `error`.

## 16. Risk and Attention Summary

Summary AI should be able to classify risk using at least the following categories.

* `artifact_completeness_risk`
* `scope_uncertainty_risk`
* `qa_uncertainty_risk`
* `policy_uncertainty_risk`
* `approval_boundary_risk`
* `external_executor_boundary_risk`
* `next_prompt_uncertainty_risk`
* `human_pm_attention_risk`
* `unknown_evidence_risk`

Recommended risk levels:

```text
low
medium
high
unknown
```

Risk policy:

* unknown should not be rounded down to low.
* missing key artifacts should remain `unknown` or `medium`.
* approval boundary ambiguity should be `medium` or higher.
* missing `qa_review_note.md` or `policy_review_note.md` should remain `unknown` or `medium`.
* unclear Human PM final authority should be `medium` or `high`.

## 17. Human PM Authority Boundary

The following statements must remain explicit.

* Summary generated is not approval.
* Artifact summary is not Formal Approval.
* External Executor completed is not approval.
* QA pass is not approval.
* Policy pass is not approval.
* Review ok is not approval.
* QA decision candidate is not Formal Approval.
* Policy decision candidate is not Formal Approval.
* Human PM final authority remains required.
* Human PM may adopt, revise, defer, or reject any AI-generated summary or candidate.
* Summary AI does not generate or update `approval.json`.
* Summary AI does not start External Executor.
* Summary AI does not auto-submit next prompts.

補足:

* Human PMが最終判断者である。
* Human PM final authority remains required.
* Summary AI does not confirm approval status on behalf of Human PM.

## 18. Relationship with PM Assistant AI

* PM Assistant AI is the integrator that prepares Human PM-facing review briefing.
* Summary AI is the summarizer that shortens and organizes artifact and note content.
* `artifact_summary.md` can become an input candidate for PM review briefing.
* Summary AI does not finalize PM review briefing.
* Summary AI does not replace PM Assistant AI.
* PM Assistant AI and Summary AI both remain assistants under Human PM final authority.

## 19. Relationship with QA AI

* QA AI focuses on quality, tests, scope, and summary consistency.
* Summary AI may summarize `qa_review_note.md`, but it does not replace QA judgment.
* Summary AI does not convert QA pass into approval.
* If QA note is missing, QA Summary remains `unknown`.
* If QA issues remain, they should be shown in Human PM Attention.

## 20. Relationship with Policy AI

* Policy AI focuses on policy boundaries, prohibited operations, approval boundaries, dangerous operations, and secret or sensitive content suspicion.
* Summary AI may summarize `policy_review_note.md`, but it does not replace Policy judgment.
* Summary AI does not convert Policy pass or Policy decision candidate into approval.
* If Policy note is missing, Policy Summary remains `unknown`.
* If Policy issues remain, they should be shown in Human PM Attention.

## 21. Relationship with Future Multi-Agent Coordination

* In a future phase, PM Assistant AI / QA AI / Policy AI / Summary AI may divide roles while jointly supporting Human PM.
* Summary AI is expected to connect multiple AI notes into a shorter Human PM-readable layer.
* If AI outputs disagree, Summary AI should escalate the disagreement to Human PM.
* Summary AI must not automatically resolve disagreement between AI roles.
* Summary AI must preserve Human PM final authority.

## 22. Warning / Unknown / Error Handling

The future design should handle issues as follows.

* artifact missing only: warning / unknown
* `qa_review_note.md` missing: unknown
* `policy_review_note.md` missing: unknown
* `pm_review_briefing.md` missing: unknown
* `git_diff.patch` missing: unknown
* `test_result.txt` missing: unknown
* `approval.json` missing: unknown
* `next_cline_prompt.md` missing: not automatically a problem
* unparseable JSON: error
* forbidden content suspicion: error or critical escalation
* contradictions between artifacts: warning or error
* `approval.json` showing approved: Human PM confirmation target
* Human PM final authority unclear: escalation
* unknown should not be rounded down to low risk

## 23. Safety Constraints

The following safety constraints remain mandatory.

* do not perform real API / LLM calls
* do not start External Executor
* do not auto-submit to Cline / Claude Code / Cursor / Codex
* do not commit / push / merge / create PR
* do not perform Azure / SaaS / DB / production operations
* do not store raw prompt / raw response / system prompt / secret / token / `.env`
* do not generate Formal Approval
* do not generate or update `approval.json`
* do not finalize `review_result`
* do not generate `next_cline_prompt.md` / `next_cline_prompt_draft.md`
* preserve Human PM final authority

## 24. Future Generator Design Notes

For a future artifact summary generator, the following components should be considered.

* input artifact reader
* AI note reader
* artifact inventory builder
* change / scope summarizer
* QA note summarizer
* Policy note summarizer
* PM briefing summarizer
* missing / unknown evidence collector
* risk and attention summary builder
* source artifacts table renderer
* `artifact_summary.md` renderer
* CLI entrypoint

Potential future CLI:

```powershell
& .venv\Scripts\python.exe -m governance.artifact_summary_generator --input <governance_output_dir> --output <artifact_summary.md>
```

明記:

* This CLI is a future design candidate only.
* It is not implemented in this task.

## 25. Acceptance Criteria

This design task is considered complete when the following are true.

* `docs/governance/76_summary_ai_artifact_summary_design.md` is created.
* Summary AI purpose, scope, and non-goals are explicit.
* It is explicit that Summary AI does not replace PM Assistant AI / QA AI / Policy AI.
* Input artifact candidates are organized.
* Output artifact candidate `artifact_summary.md` is defined.
* Proposed Output Structure is defined.
* Artifact Inventory / Change Scope / QA / Policy / PM Briefing summary are organized.
* handling of unknown / missing evidence is explicit.
* Risk and Attention Summary is organized.
* Human PM final authority remains explicit.
* It is explicit that summary generated is not approval.
* future generator design considerations are organized.
* it is explicit that this task does not implement the generator.

## 26. Recommended Next Step

Recommended next candidate:

```text
Sprint 14 Task 5.2: Summary artifact template設計
```

Reason:

* This task defines the role and boundary of Summary AI artifact summary.
* The next natural step is to concretize the future `artifact_summary.md` template.
* After template design, the flow can progress to manual sample, generator design, and then minimal implementation.
