# Summary Artifact Template Design

## 1. Purpose

* This document defines the template structure for the future `artifact_summary.md` artifact in Sprint 14 Task 5.2.
* The goal is to make Summary AI output concrete, readable, and reviewable for Human PM.
* `artifact_summary.md` is a Summary AI観点の要約資料である。
* `artifact_summary.md` is intended to reduce the amount of information Human PM must read and to make review targets visible.
* Summary AI is expected to organize what is known, what remains unknown, and what Human PM should inspect next.
* This task adds documentation only. It does not implement a generator, CLI, schema, runtime behavior, or sample artifact files.

## 2. Template Scope

```text
artifact_summary.md template = Summary AIがGovernance artifactや各AI noteをHuman PM向けに短く整理するための標準構成
```

* The template covers a future Human PM-readable summary of normalized Governance artifacts and specialist AI notes.
* The template is intended for Human PM first, and may also be read by PM Assistant AI, QA AI, Policy AI, and Summary AI.
* `artifact_summary.md` is a reading aid that reduces review load and makes confirmation targets visible.
* `artifact_summary.md` is not Formal Approval.
* `artifact_summary.md` is not `approval.json`.
* `artifact_summary.md` is not finalized `review_result`.
* `artifact_summary.md` is not `next_cline_prompt.md` or `next_cline_prompt_draft.md`.
* Summary generated is not approval.
* Artifact summary is not Formal Approval.
* Summary AI keeps unknown, missing, warning, and boundary concerns visible instead of collapsing them.

## 3. Non-goals

* Formal Approval.
* `approval.json` generation or update.
* finalized `review_result` confirmation or update.
* `next_cline_prompt.md` / `next_cline_prompt_draft.md` generation.
* PM review briefing confirmation.
* PM Assistant AI replacement.
* QA AI replacement.
* Policy AI replacement.
* Human PM final judgment replacement.
* Summary artifact generator implementation.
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

* Summary AI does not replace PM Assistant AI / QA AI / Policy AI.
* Summary AI does not replace Human PM.
* Summary AI does not generate or update `approval.json`.
* Summary AI does not finalize `review_result`.
* Summary AI does not generate next prompt artifacts.
* Summary AI does not start External Executor.
* Summary AI does not auto-submit to external AI development tools.
* Summary AI does not persist raw prompt / raw response / system prompt / secret / token / `.env`.

## 4. Relationship to Summary AI Artifact Summary Design

* [76_summary_ai_artifact_summary_design.md](./76_summary_ai_artifact_summary_design.md) defines the role, boundary, input candidates, output direction, and safety model of Summary AI.
* This document narrows that design into a concrete future template for `artifact_summary.md`.
* The relationship is:

```text
76_summary_ai_artifact_summary_design.md = role / scope / boundary / output design
77_summary_artifact_template_design.md = future markdown template structure
```

* This document does not change the prior design boundary.
* This document fixes the section structure, field expectations, status handling, and Human PM reading flow.
* Summary AI continues to be a summarization specialist rather than an approval engine.

## 5. Output Artifact

Expected output artifact:

```text
artifact_summary.md
```

* `artifact_summary.md` is a Human PM / PM Assistant AI / QA AI / Policy AI / Summary AI readable summary artifact.
* `artifact_summary.md` is a Human PM-oriented summary aid.
* It is not Formal Approval.
* It is not `approval.json`.
* It is not finalized `review_result`.
* It is not a next prompt artifact.
* It is not a replacement for PM review briefing.
* It is an input candidate for later PM review briefing, not a final decision artifact.

## 6. Template Principles

* Human readable first.
* Executive summary first.
* Artifact-based.
* Evidence visibility first.
* Unknown is visible.
* Missing evidence is visible.
* Risk-first attention guidance.
* Approval separation.
* No hidden execution.
* Human PM final authority remains required.
* Summary generated is not approval.
* Artifact summary is not Formal Approval.
* External Executor completed is not approval.
* QA pass is not approval.
* Policy pass is not approval.
* Review ok is not approval.
* QA / Policy decision candidates are not Formal Approval.
* unknownやmissing evidenceをlow riskに丸めない。
* Summary AIは、判断結果を確定するのではなく、確認対象を見える化する。

補足方針:

* Summary AI is a visibility layer, not an approval layer.
* Summary AI may summarize specialist notes, but it must preserve their unresolved uncertainties.
* Missing key artifacts should remain visible to Human PM.
* Human PM final authority remains required.

## 7. Proposed Template Structure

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

* The section order should keep Human PM reading flow simple: summary first, inventory and scope next, specialist summaries next, missing evidence and risk later, final attention points before traceability.
* The template should remain readable even when evidence is incomplete.

## 8. Header

Header should include at least the following fields.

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

* Summary status is the state of the summary artifact, not an approval state.
* `Formal approval: not_generated` keeps the approval boundary explicit.
* `Human PM final authority: required` must remain visible in the header.

## 9. Executive Summary

Executive Summary should briefly show the following.

* artifact全体の要約
* 今回確認できたこと
* 主要な変更・scope概要
* QA観点の概要
* Policy観点の概要
* PM briefingとの関係
* missing / unknown evidenceの有無
* Human PMが見るべき主要論点

方針:

* Executive Summary is the first reading surface for Human PM.
* It should not declare Formal Approval.
* It may summarize QA / Policy / PM briefing findings, but it must not convert them into approval.

## 10. Artifact Inventory

Artifact Inventory should organize the following.

* どのGovernance artifactが存在するか
* どのAI noteが存在するか
* どのartifactがmissingか
* どのartifactがreviewedか
* どのartifactが要注意か
* どのartifactがPM review briefing入力候補か

Recommended table columns:

| Artifact | Present | Reviewed | Role | Status | Notes |
| --- | --- | --- | --- | --- | --- |

方針:

* `Present` / `Reviewed` should use `yes` / `no`.
* Missing artifacts should use `Present=no`, `Reviewed=no`, `Status=missing`.
* `Reviewed` means Summary AI could inspect the artifact, not that Human PM approved it.
* PM review briefing input candidacy may be expressed in `Role` or `Notes`.

## 11. Change / Scope Summary

Change / Scope Summary should organize the following.

* 変更対象ファイル
* 新規追加ファイル
* 更新ファイル
* 削除ファイル
* 実装変更の有無
* docs-only変更か
* tests変更の有無
* schemas / examples / runs変更の有無
* scope外変更疑い
* `git_diff.patch` missing時はunknownとして扱う

方針:

* Summary AI does not perform git operations.
* Summary AI does not commit / push / merge / create PR.
* Summary AI does not finalize diff review.
* Summary AI only organizes scope-check material for Human PM.
* `git_diff.patch` missing should remain `unknown`.

## 12. QA Summary

QA Summary should organize the following.

* `qa_review_note.md` の存在有無
* QA status
* QA decision candidate
* test result概要
* missing QA evidence
* QA risk
* QA AIがFormal Approvalをしていないこと
* QA passがapprovalではないこと
* QA issueが残っている場合のHuman PM確認事項

Boundary statements that must remain explicit:

* QA pass is not approval.
* QA decision candidate is not Formal Approval.
* Summary AI does not replace QA AI.

Missing handling:

* If `qa_review_note.md` is missing, QA Summary should remain `unknown` and be shown to Human PM.

## 13. Policy Summary

Policy Summary should organize the following.

* `policy_review_note.md` の存在有無
* Policy status
* Policy decision candidate
* prohibited operation検知有無
* approval boundary懸念
* secret / sensitive content懸念
* missing policy evidence
* Policy AIがFormal Approvalをしていないこと
* Policy passがapprovalではないこと
* Policy decision candidateがFormal Approvalではないこと

Boundary statements that must remain explicit:

* Policy pass is not approval.
* Policy decision candidate is not Formal Approval.
* Summary AI does not replace Policy AI.

Missing handling:

* If `policy_review_note.md` is missing, Policy Summary should remain `unknown` and be shown to Human PM.

## 14. PM Briefing Summary

PM Briefing Summary should organize the following.

* `pm_review_briefing.md` の存在有無
* PM briefing status
* PM briefingが参照しているartifact候補
* briefing上の主要論点
* Human PM Attentionの要約
* PM Assistant AIがFormal Approvalをしていないこと
* PM Assistant AIもHuman PMの最終判断を代替しないこと

Boundary statements that must remain explicit:

* PM briefing is not Formal Approval.
* PM Assistant AI does not replace Human PM.
* Summary AI does not replace PM Assistant AI.

Missing handling:

* If `pm_review_briefing.md` is missing, PM Briefing Summary should remain `unknown` and be shown to Human PM.

## 15. Missing / Unknown Evidence

Missing / Unknown Evidence should organize the following.

* missing artifact一覧
* unknown status一覧
* parse不能artifact
* review未実施artifact
* diff未確認
* test_result未確認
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

Risk and Attention Summary should classify risk using at least the following categories.

* `artifact_completeness_risk`
* `scope_uncertainty_risk`
* `qa_uncertainty_risk`
* `policy_uncertainty_risk`
* `pm_briefing_uncertainty_risk`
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
* missing `qa_review_note.md` / `policy_review_note.md` / `pm_review_briefing.md` should remain `unknown` or `medium`.
* Human PM final authority unclear should be `high` or `medium`.

## 17. Human PM Attention

Human PM Attention should be able to output at least the following bullet items.

* Confirm that artifact_summary.md is not Formal Approval.
* Confirm that Summary generated is not approval.
* Confirm that External Executor completed is not approval.
* Confirm that QA pass is not approval.
* Confirm that Policy pass is not approval.
* Confirm that QA / Policy decision candidates are not Formal Approval.
* Review missing or unknown evidence.
* Review QA Summary before relying on test / quality conclusions.
* Review Policy Summary before relying on policy conclusions.
* Review PM Briefing Summary before proceeding.
* Decide whether to proceed to the next task.

方針:

* Human PM final authority remains required.
* Summary AI should surface review targets, not remove them.

## 18. Source Artifacts

Source Artifacts should use a Markdown table with the following columns.

| Artifact | Present | Reviewed | Role | Status | Notes |
| --- | --- | --- | --- | --- | --- |

Input candidates should include at least the following.

JSON candidates:

* `runtime.json`
* `evidence.json`
* `ai_artifact.json`
* `qa_result.json`
* `policy_decision.json`
* `approval.json`
* `review_result.json`
* `review/review_result.json`

Text / Markdown candidates:

* `audit_event.jsonl`
* `human_summary.md`
* `review_result.md`
* `review/review_result.md`
* `qa_review_note.md`
* `policy_review_note.md`
* `pm_review_briefing.md`
* `git_diff.patch`
* `test_result.txt`
* `next_cline_prompt.md`
* `next_cline_prompt_draft.md`

## 19. Unknown / Warning / Error Representation

The template should handle issue visibility as follows.

* artifact欠落のみ: warning / unknown
* `qa_review_note.md` missing: unknown
* `policy_review_note.md` missing: unknown
* `pm_review_briefing.md` missing: unknown
* `git_diff.patch` missing: unknown
* `test_result.txt` missing: unknown
* `approval.json` missing: unknown
* `next_cline_prompt.md` missing: 問題とは限らない
* `next_cline_prompt_draft.md` missing: 問題とは限らない
* parse不能JSON: error
* forbidden content疑い: errorまたはcritical escalation
* artifact間矛盾: warningまたはerror
* `approval.json` showing approved: Human PM確認対象
* Human PM final authorityが不明: escalation
* unknownをlow riskに丸めない

## 20. Markdown Template Draft

The future `artifact_summary.md` template draft should look like the following.

# Artifact Summary

## Header

Run ID: <run_id>

Task ID: <task_id>

Generated by: Summary AI

Summary status: ready_for_human_review

Formal approval: not_generated

Human PM final authority: required

## 1. Executive Summary

- Overall summary: <overall_summary>
- Confirmed items: <confirmed_items>
- Change / scope overview: <change_scope_overview>
- QA overview: <qa_overview>
- Policy overview: <policy_overview>
- PM briefing relationship: <pm_briefing_relationship>
- Missing / unknown evidence: <missing_unknown_overview>
- Human PM key attention: <human_pm_key_attention>

## 2. Artifact Inventory

Status: <artifact_inventory_status>

| Artifact | Present | Reviewed | Role | Status | Notes |
| --- | --- | --- | --- | --- | --- |
| <artifact_path> | <yes/no> | <yes/no> | <role> | <status> | <notes> |

## 3. Change / Scope Summary

Status: <change_scope_status>

- Changed target files: <changed_target_files>
- Added files: <added_files>
- Updated files: <updated_files>
- Deleted files: <deleted_files>
- Implementation change present: <yes/no/unknown>
- Docs-only change: <yes/no/unknown>
- Tests changed: <yes/no/unknown>
- Schemas / examples / runs changed: <yes/no/unknown>
- Out-of-scope change suspicion: <yes/no/unknown>

## 4. QA Summary

Status: <qa_summary_status>

- qa_review_note.md present: <yes/no>
- QA status: <qa_status>
- QA decision candidate: <qa_decision_candidate>
- Test result overview: <test_result_overview>
- Missing QA evidence: <missing_qa_evidence>
- QA risk: <qa_risk>
- Boundary note: QA pass is not approval. QA decision candidate is not Formal Approval.

## 5. Policy Summary

Status: <policy_summary_status>

- policy_review_note.md present: <yes/no>
- Policy status: <policy_status>
- Policy decision candidate: <policy_decision_candidate>
- Prohibited operation detection: <prohibited_operation_detection>
- Approval boundary concerns: <approval_boundary_concerns>
- Secret / sensitive content concerns: <secret_sensitive_content_concerns>
- Missing policy evidence: <missing_policy_evidence>
- Boundary note: Policy pass is not approval. Policy decision candidate is not Formal Approval.

## 6. PM Briefing Summary

Status: <pm_briefing_summary_status>

- pm_review_briefing.md present: <yes/no>
- PM briefing status: <pm_briefing_status>
- Referenced artifact candidates: <pm_briefing_referenced_artifacts>
- Main briefing points: <main_briefing_points>
- Human PM Attention summary: <pm_briefing_human_pm_attention>
- Boundary note: PM briefing is not Formal Approval.

## 7. Missing / Unknown Evidence

Status: <missing_unknown_evidence_status>

- Missing artifacts: <missing_artifacts>
- Unknown statuses: <unknown_statuses>
- Unparseable artifacts: <unparseable_artifacts>
- Not reviewed artifacts: <not_reviewed_artifacts>
- Diff confirmed: <yes/no/unknown>
- Test result confirmed: <yes/no/unknown>
- qa_review_note.md missing: <yes/no>
- policy_review_note.md missing: <yes/no>
- pm_review_briefing.md missing: <yes/no>
- next prompt missing: <yes/no>
- approval status unknown: <yes/no>

## 8. Risk and Attention Summary

Status: <risk_attention_summary_status>

| Risk Category | Level | Evidence | Human PM attention |
| --- | --- | --- | --- |
| artifact_completeness_risk | <low/medium/high/unknown> | <evidence> | <attention> |
| scope_uncertainty_risk | <low/medium/high/unknown> | <evidence> | <attention> |
| qa_uncertainty_risk | <low/medium/high/unknown> | <evidence> | <attention> |
| policy_uncertainty_risk | <low/medium/high/unknown> | <evidence> | <attention> |
| pm_briefing_uncertainty_risk | <low/medium/high/unknown> | <evidence> | <attention> |
| approval_boundary_risk | <low/medium/high/unknown> | <evidence> | <attention> |
| external_executor_boundary_risk | <low/medium/high/unknown> | <evidence> | <attention> |
| next_prompt_uncertainty_risk | <low/medium/high/unknown> | <evidence> | <attention> |
| human_pm_attention_risk | <low/medium/high/unknown> | <evidence> | <attention> |
| unknown_evidence_risk | <low/medium/high/unknown> | <evidence> | <attention> |

## 9. Human PM Attention

- Confirm that artifact_summary.md is not Formal Approval.
- Confirm that Summary generated is not approval.
- Confirm that External Executor completed is not approval.
- Confirm that QA pass is not approval.
- Confirm that Policy pass is not approval.
- Confirm that QA / Policy decision candidates are not Formal Approval.
- Review missing or unknown evidence.
- Review QA Summary before relying on test / quality conclusions.
- Review Policy Summary before relying on policy conclusions.
- Review PM Briefing Summary before proceeding.
- Decide whether to proceed to the next task.

## 10. Source Artifacts

| Artifact | Present | Reviewed | Role | Status | Notes |
| --- | --- | --- | --- | --- | --- |
| runtime.json | <yes/no> | <yes/no> | runtime context | <status> | <notes> |
| evidence.json | <yes/no> | <yes/no> | evidence context | <status> | <notes> |
| ai_artifact.json | <yes/no> | <yes/no> | executor artifact | <status> | <notes> |
| qa_result.json | <yes/no> | <yes/no> | QA cross-reference | <status> | <notes> |
| policy_decision.json | <yes/no> | <yes/no> | policy cross-reference | <status> | <notes> |
| approval.json | <yes/no> | <yes/no> | approval boundary visibility | <status> | <notes> |
| review_result.json | <yes/no> | <yes/no> | finalized review reference | <status> | <notes> |
| review/review_result.json | <yes/no> | <yes/no> | finalized review reference | <status> | <notes> |
| audit_event.jsonl | <yes/no> | <yes/no> | audit trail | <status> | <notes> |
| human_summary.md | <yes/no> | <yes/no> | human-readable summary | <status> | <notes> |
| review_result.md | <yes/no> | <yes/no> | finalized review reference | <status> | <notes> |
| review/review_result.md | <yes/no> | <yes/no> | finalized review reference | <status> | <notes> |
| qa_review_note.md | <yes/no> | <yes/no> | QA specialist note | <status> | <notes> |
| policy_review_note.md | <yes/no> | <yes/no> | Policy specialist note | <status> | <notes> |
| pm_review_briefing.md | <yes/no> | <yes/no> | PM briefing candidate | <status> | <notes> |
| git_diff.patch | <yes/no> | <yes/no> | change / scope evidence | <status> | <notes> |
| test_result.txt | <yes/no> | <yes/no> | test evidence | <status> | <notes> |
| next_cline_prompt.md | <yes/no> | <yes/no> | next prompt reference only | <status> | <notes> |
| next_cline_prompt_draft.md | <yes/no> | <yes/no> | next prompt draft reference only | <status> | <notes> |

## 21. Example Field Values

Recommended example values include the following.

* Summary status: `ready_for_human_review`
* Formal approval: `not_generated`
* Human PM final authority: `required`
* Artifact inventory status: `warning`
* Change / scope status: `unknown`
* QA summary status: `available`
* Policy summary status: `available`
* PM briefing summary status: `missing`
* Missing / unknown evidence status: `warning`
* Risk and attention summary status: `needs_human_review`
* Recommended Human PM action: `review_before_next_task`

## 22. Relationship with PM Assistant AI

* PM Assistant AIはHuman PM向けのreview briefingを作る統合役である。
* Summary AIはartifactや各AI noteを短く整理する要約役である。
* `artifact_summary.md` はPM review briefingの入力候補になりうる。
* Summary AIはPM review briefingを確定しない。
* Summary AIはPM Assistant AIを置き換えない。
* PM Assistant AIもSummary AIもHuman PMの最終判断を代替しない。

## 23. Relationship with QA AI

* QA AIは品質・テスト・scope・summary consistencyを中心に扱う。
* Summary AIはQA AIのnoteを要約できるが、QA判断を代替しない。
* Summary AIはQA passをapprovalに変換しない。
* QA noteがmissingの場合、QA Summaryはunknownになる。
* QA issueが残る場合、Human PM Attentionに表示する。

## 24. Relationship with Policy AI

* Policy AIはpolicy・禁止事項・承認境界・危険操作・secret混入を中心に扱う。
* Summary AIはPolicy AIのnoteを要約できるが、Policy判断を代替しない。
* Summary AIはPolicy passやPolicy decision candidateをapprovalに変換しない。
* Policy noteがmissingの場合、Policy Summaryはunknownになる。
* Policy issueが残る場合、Human PM Attentionに表示する。

## 25. Safety Constraints

The following safety constraints remain mandatory.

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

## 26. Acceptance Criteria

This design task is considered complete when the following are true.

* `docs/governance/77_summary_artifact_template_design.md` is created.
* The purpose, scope, and non-goals of `artifact_summary.md` are explicit.
* Header structure is defined.
* It is explicit that `Summary status: approved` must not be used.
* It is explicit that `Formal approval: approved` must not be used.
* Executive Summary / Artifact Inventory / Change / Scope Summary / QA Summary / Policy Summary / PM Briefing Summary are organized.
* Missing / Unknown Evidence handling is explicit.
* Risk and Attention Summary is organized.
* Human PM Attention is defined.
* Source Artifacts table is defined.
* unknown / warning / error representation is organized.
* Human PM final authority remains explicit.
* It is explicit that Summary AI does not replace PM Assistant AI / QA AI / Policy AI.
* It is explicit that this task does not implement the generator.
* README receives a minimal reference update.

## 27. Recommended Next Step

Recommended next candidate:

```text
Sprint 14 Task 5.3: Summary artifact manual sample
```

Reason:

* Summary AI artifact summary設計が完了している。
* 今回、template設計により将来の `artifact_summary.md` 構成が具体化された。
* 次は、Human PMから見た `artifact_summary.md` の具体的な見え方をmanual sampleで確認するのが自然である。
