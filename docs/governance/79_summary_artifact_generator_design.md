# Summary Artifact Generator Design

## 1. Purpose

* This document defines the design of the future Summary artifact generator for Sprint 14 Task 5.4.
* The generator is intended to read Governance artifacts and specialist AI notes, then generate `artifact_summary.md`.
* The generator prepares a Summary AI-oriented summary artifact that reduces Human PM reading volume and makes confirmation targets visible.
* The generator is a visibility and summarization utility, not an approval utility.
* This task adds documentation only. It does not implement the generator, CLI, schema, tests, sample artifacts, or runtime behavior.

## 2. Design Scope

```text
Summary artifact generator = Governance artifactや各AI noteを読み取り、将来 `artifact_summary.md` を生成するSummary AI向けgenerator
```

今回の設計対象:

* future module: `governance/artifact_summary_generator.py`
* future CLI: `python -m governance.artifact_summary_generator`
* future output artifact: `artifact_summary.md`

このgeneratorの基本方針:

* Summary artifact generatorは、Governance artifactや各AI noteを読み取り、`artifact_summary.md` を生成する将来generatorである。
* generatorはSummary AI観点の要約資料を作る。
* generatorはHuman PMが読む情報量を減らし、確認対象を見える化する。
* generatorはPM Assistant AI / QA AI / Policy AIを置き換えない。
* generatorはFormal Approvalを生成しない。
* generatorは `approval.json` を生成・更新しない。
* generatorはfinalized `review_result` を確定しない。
* generatorは `next_cline_prompt.md` / `next_cline_prompt_draft.md` を生成しない。
* generatorはExternal Executorを起動しない。
* generatorはCline / Claude Code / Cursor / Codexへ自動投入しない。
* generatorは実API / LLM呼び出しをしない。
* generatorはAzure / SaaS / DB / 本番操作をしない。
* generatorはcommit / push / merge / PR作成をしない。
* generatorはraw prompt / raw response / system prompt / secret / token / `.env` を保存しない。
* Summary generated is not approval.
* Artifact summary is not Formal Approval.
* Human PM final authority remains required.
* unknownやmissing evidenceをlow riskに丸めない。
* Summary AIは判断結果を確定するのではなく、確認対象を見える化する。

今回のTaskで行わないこと:

* 実装しない。
* CLIを追加しない。
* テストを追加しない。
* schemaを追加しない。
* examplesを追加しない。
* runsを追加しない。
* sample artifactを追加しない。

## 3. Non-goals

* Summary artifact generator implementation.
* CLI addition in this task.
* tests addition or modification.
* schema addition.
* examples / runs / sample artifact file addition.
* `approval.json` generation or update.
* finalized `review_result` confirmation or update.
* `next_cline_prompt.md` / `next_cline_prompt_draft.md` generation.
* PM review briefing generation.
* PM Assistant AI replacement.
* QA AI replacement.
* Policy AI replacement.
* Human PM final judgment replacement.
* External Executor launch.
* Cline / Claude Code / Cursor / Codex automatic submission.
* real API / LLM calls.
* Azure / SaaS / DB / production operations.
* commit / push / merge / PR creation.
* PM review briefing generator modification.
* QA review note generator modification.
* Policy review note generator modification.
* next prompt generator modification.
* input builder / converter modification.

## 4. Relationship to Summary AI Design

* [76_summary_ai_artifact_summary_design.md](./76_summary_ai_artifact_summary_design.md) defines the Summary AI role, scope, safety boundary, input direction, output direction, and Human PM relationship.
* This document narrows that role design into a future generator design.
* The relationship is:

```text
76_summary_ai_artifact_summary_design.md = role / scope / boundary / output design
79_summary_artifact_generator_design.md = future generator design for producing artifact_summary.md safely
```

* This document does not weaken the Summary AI boundary.
* This document keeps Human PM authority, approval separation, and no-hidden-execution constraints explicit.

## 5. Relationship to Summary Artifact Template

* [77_summary_artifact_template_design.md](./77_summary_artifact_template_design.md) defines the standard markdown structure of `artifact_summary.md`.
* This document defines how a future generator would populate that template from available artifacts.
* The generator design must stay aligned with the template structure, section order, and boundary wording.

## 6. Relationship to Summary Artifact Manual Sample

* [78_summary_artifact_manual_sample.md](./78_summary_artifact_manual_sample.md) shows a hand-written example of how `artifact_summary.md` should look for Human PM.
* The manual sample acts as a rendering expectation for tone, section order, missing/unknown visibility, and approval-boundary wording.
* The future generator should aim for comparable clarity without claiming approval or final judgment.

## 7. Generator Responsibility

The future generator should be responsible for the following.

* Load available Governance artifacts from an input directory.
* Load available specialist AI notes when present.
* Validate readable inputs conservatively.
* Detect parse failure and forbidden content stop conditions.
* Build an artifact inventory.
* Build change / scope summary from available evidence.
* Build QA summary from available QA evidence and QA note.
* Build Policy summary from available Policy evidence and Policy note.
* Build PM briefing summary from available PM briefing evidence.
* Build missing / unknown evidence summary.
* Build risk and attention summary.
* Build Human PM attention points.
* Render a Human PM-readable `artifact_summary.md`.

The future generator should not do the following.

* It should not produce Formal Approval.
* It should not finalize `review_result`.
* It should not generate or update `approval.json`.
* It should not generate next prompt artifacts.
* It should not replace PM Assistant AI / QA AI / Policy AI.
* It should not replace Human PM.

## 8. Input Directory

The future CLI should accept an input directory that contains Governance artifacts.

Planned CLI form:

```powershell
& .venv\Scripts\python.exe -m governance.artifact_summary_generator --input <governance_output_dir> --output <artifact_summary.md>
```

Input directory policy:

* `--input` points to the Governance artifact directory.
* The directory must exist.
* If the input directory does not exist, generation should fail with `error`.
* The generator should not silently fall back to another directory.

## 9. Input Artifacts

The future generator should treat the following as input candidates.

### 9.1 JSON candidates

| Artifact | Expected use | Missing handling |
| --- | --- | --- |
| `runtime.json` | Run ID / Task ID / runtime context | missing / unknown / warning |
| `evidence.json` | source evidence overview / traceability | missing / unknown / warning |
| `ai_artifact.json` | External Executor output summary / changed artifact clues | missing / unknown / warning |
| `qa_result.json` | QA status cross-reference | missing / unknown / warning |
| `policy_decision.json` | Policy status cross-reference | missing / unknown / warning |
| `approval.json` | approval boundary visibility only | missing = approval status unknown warning |
| `review_result.json` | finalized review reference if present | optional / warning if inconsistent |
| `review/review_result.json` | finalized review reference if present | optional / warning if inconsistent |

### 9.2 Text / Markdown candidates

| Artifact | Expected use | Missing handling |
| --- | --- | --- |
| `audit_event.jsonl` | audit trail overview | missing / unknown |
| `human_summary.md` | human-readable summary cross-check | missing / unknown / warning |
| `review_result.md` | finalized review reference if present | optional / warning if inconsistent |
| `review/review_result.md` | finalized review reference if present | optional / warning if inconsistent |
| `qa_review_note.md` | QA specialist note summary input | missing = unknown |
| `policy_review_note.md` | Policy specialist note summary input | missing = unknown |
| `pm_review_briefing.md` | PM briefing summary input | missing = unknown |
| `git_diff.patch` | change / scope summary input | missing = scope unknown warning |
| `test_result.txt` | test evidence summary input | missing = test evidence unknown warning |
| `next_cline_prompt.md` | review target only if present | missing shown only |
| `next_cline_prompt_draft.md` | review target only if present | missing shown only |

Important handling notes:

* `next_cline_prompt.md` / `next_cline_prompt_draft.md` are read only when present as summary targets.
* Summary artifact generator自身はnext promptを生成しない。
* `qa_review_note.md` / `policy_review_note.md` / `pm_review_briefing.md` がない場合は、missing / unknownとしてHuman PMに見せる設計にする。
* artifact欠落だけでは即errorにしない設計にする。
* parse不能JSONやforbidden content疑いはerrorまたはcritical escalationにする。

## 10. Output Artifact

Expected output artifact:

```text
artifact_summary.md
```

Output interpretation:

* `artifact_summary.md` is a Human PM / PM Assistant AI / QA AI / Policy AI / Summary AI readable summary artifact.
* It is a Summary AI-oriented summary aid.
* It is not Formal Approval.
* It does not replace finalized `review_result`.
* It does not replace `approval.json`.
* It does not replace `pm_review_briefing.md`.
* It may become an input candidate for later PM review briefing.

Overwrite policy:

* If the output file already exists, the generator should fail with `error` rather than overwrite it.
* This should stay aligned with the non-overwrite policy used by existing PM / QA / Policy generators.

## 11. CLI Design

Planned future command:

```powershell
& .venv\Scripts\python.exe -m governance.artifact_summary_generator --input <governance_output_dir> --output <artifact_summary.md>
```

Arguments:

* `--input`: Governance artifact directory.
* `--output`: output path of `artifact_summary.md`.

Success behavior:

* exit code `0`
* output file is created
* stdout shows information such as:
  * `Artifact summary generated.`
  * `Output: <path>`
  * `Warnings: <count>`

Failure behavior:

* exit code `1`
* output file is not created
* stderr shows information such as:
  * `Artifact summary generation failed.`
  * `Errors: <count>`

This is a future CLI design only. It is not implemented in this task.

## 12. Loading Strategy

The future generator should load artifacts conservatively.

* JSON artifacts should be read as UTF-8 and parsed as JSON.
* Text / Markdown artifacts should be read as UTF-8.
* To reduce mojibake risk in Windows / PowerShell environments, file input/output should assume UTF-8.
* Missing artifacts should be recorded as `ArtifactRecord(present=False, reviewed=False, status="missing")`.
* Present artifacts should be recorded as `present=True` and `reviewed=yes` when fully read.
* If only partial inspection is possible, `reviewed=partial` may be used as a future design option.
* Compatibility paths such as `review/review_result.json` and `review_result.json` should both be supported.
* Compatibility paths such as `review/review_result.md` and `review_result.md` should both be supported.
* When same-type artifacts exist in multiple locations, the generator should define either a precedence rule or dual-display rule rather than silently discard one.

Recommended compatibility handling:

* For finalized review references, prefer displaying both locations when both exist.
* If both exist and disagree, keep the contradiction visible as warning or error.
* Do not auto-merge contradictory review evidence.
* raw prompt / raw response / system prompt / secret / token / `.env` は保存しない。

## 13. Validation Strategy

The future generator should validate inputs and output conditions with a conservative model.

* input directory missing: error
* output file already exists: error
* JSON parse failure: error
* forbidden content detected: error
* artifact missing only: warning
* `qa_review_note.md` missing: warning / unknown
* `policy_review_note.md` missing: warning / unknown
* `pm_review_briefing.md` missing: warning / unknown
* `git_diff.patch` missing: scope unknown warning
* `test_result.txt` missing: test evidence unknown warning
* `approval.json` missing: approval status unknown warning
* `next_cline_prompt.md` missing: visible as missing, but not automatically a problem
* artifact間矛盾: warningまたはerror
* Human PM final authority不明: escalation
* unknownをlow riskに丸めない

Validation interpretation:

* Missing alone should usually not stop generation.
* Unreadable or unsafe evidence should stop generation.
* Contradictory evidence should remain visible rather than silently resolved.

## 14. Forbidden Content Handling

If the content of any available input artifact includes the following, the future generator should stop with `error`.

* `raw_prompt`
* `raw_response`
* `system_prompt`
* `api_key`
* `access_token`
* `refresh_token`
* `password`
* `secret`
* `OPENAI_API_KEY`
* `AZURE_OPENAI_API_KEY`
* `.env`

Additional policy notes:

* Detecting the general explanatory phrase “raw prompt / raw response” in the generated summary explanation is allowed.
* Detection targets are the input artifact bodies.
* This is a best-effort inspection on available artifacts, not a complete proof that no secret exists anywhere.
* If forbidden content is detected, the generator should not create the output file.

## 15. Missing / Unknown Evidence Handling

The future generator should treat missing and unknown evidence explicitly.

* artifact欠落のみでは停止しない。
* 欠落は warning / missing / unknown として Human PMに見せる。
* unknownをlow riskに丸めない。
* `qa_review_note.md` missingはQA Summaryをunknownにする。
* `policy_review_note.md` missingはPolicy Summaryをunknownにする。
* `pm_review_briefing.md` missingはPM Briefing Summaryをunknownにする。
* `git_diff.patch` missingはChange / Scope Summaryをunknownに寄せる。
* `test_result.txt` missingはQA evidenceをunknownに寄せる。
* `approval.json` missingはapproval status unknownとしてHuman PM Attentionに出す。
* `next_cline_prompt.md` missingは問題とは限らないが表示する。
* missing / unknown evidenceはHuman PM AttentionとRisk Summaryに反映する。

## 16. Artifact Inventory Builder

The future generator should include a builder that can organize the artifact inventory.

It should show at least the following.

* どのGovernance artifactが存在するか
* どのAI noteが存在するか
* どのartifactがmissingか
* どのartifactがreviewedか
* どのartifactが要注意か
* どのartifactがPM review briefing入力候補か

Recommended Source Artifacts / Artifact Inventory columns:

| Artifact | Present | Reviewed | Role | Status | Notes |
| --- | --- | --- | --- | --- | --- |

Display policy:

* `Present` / `Reviewed` should primarily use `yes` / `no`.
* `partial` may be used as a future option when only a subset could be reviewed safely.
* Missing artifacts should use `Present=no`, `Reviewed=no`, `Status=missing`.
* Present artifacts should use `Present=yes`.
* parse error / forbidden content / contradiction should remain visible in `Status` or `Notes`.

## 17. Change / Scope Summarizer

The future generator should summarize scope evidence from available artifacts.

It should organize at least the following.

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

Required boundary wording:

* Summary AI does not perform git operations.
* Summary AI does not commit, push, merge, or create PRs.
* Summary AI summarizes scope evidence only.
* Scope summary is not approval.

Additional policy:

* Even when a diff exists, Summary AI should not approve the diff.
* If scope cannot be derived confidently, keep it `unknown`.

## 18. QA Summary Builder

The future generator should build a QA summary that can organize the following.

* `qa_review_note.md` の存在有無
* QA status
* QA decision candidate
* test result概要
* missing QA evidence
* QA risk
* QA AIがFormal Approvalをしていないこと
* QA passがapprovalではないこと
* QA issueが残っている場合のHuman PM確認事項

Required handling:

* If `qa_review_note.md` is missing, QA Summary should be shown as `unknown` to Human PM.

Required boundary wording:

* QA pass is not approval.
* QA decision candidate is not Formal Approval.
* Summary AI does not replace QA AI.

## 19. Policy Summary Builder

The future generator should build a Policy summary that can organize the following.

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

Required handling:

* If `policy_review_note.md` is missing, Policy Summary should be shown as `unknown` to Human PM.

Required boundary wording:

* Policy pass is not approval.
* Policy decision candidate is not Formal Approval.
* Summary AI does not replace Policy AI.

## 20. PM Briefing Summary Builder

The future generator should build a PM briefing summary that can organize the following.

* `pm_review_briefing.md` の存在有無
* PM briefing status
* PM briefingが参照しているartifact候補
* briefing上の主要論点
* Human PM Attentionの要約
* PM Assistant AIがFormal Approvalをしていないこと
* PM Assistant AIもHuman PMの最終判断を代替しないこと

Required handling:

* If `pm_review_briefing.md` is missing, PM Briefing Summary should be shown as `unknown` to Human PM.

Required boundary wording:

* PM briefing is not Formal Approval.
* PM Assistant AI does not replace Human PM.
* Summary AI does not replace PM Assistant AI.

## 21. Risk and Attention Summary Builder

The future generator should organize risk categories such as the following.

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

Risk levels should use the following.

* `low`
* `medium`
* `high`
* `unknown`

Risk policy:

* unknownをlowに丸めない
* missing key artifactはunknownまたはmedium
* approval boundary ambiguityはmedium以上
* qa_review_note / policy_review_note / pm_review_briefing missingはunknownまたはmedium
* Human PM final authority不明はhighまたはmedium
* forbidden content疑いはerror、またはcritical escalation
* contradictory artifact evidenceはwarningまたはerror

## 22. Human PM Attention Builder

The future generator should be able to output at least the following Human PM attention items.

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

## 23. Source Artifacts Renderer

The future generator should render Source Artifacts as a markdown table covering each input candidate.

Columns:

| Artifact | Present | Reviewed | Role | Status | Notes |
| --- | --- | --- | --- | --- | --- |

Rendering policy:

* Missing artifacts should be shown as `Present=no`, `Reviewed=no`, `Status=missing`.
* Present artifacts should be shown as `Present=yes`.
* When possible, present artifacts should use `Reviewed=yes`.
* `Reviewed=partial` may be used when only partial safe inspection occurred.
* parse error / forbidden content / contradiction should remain visible in `Status` or `Notes`.

## 24. Markdown Rendering Strategy

The future `artifact_summary.md` should use the following structure.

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

Header should include at least the following fields.

* Run ID
* Task ID
* Generated by: `Summary AI`
* Summary status: `ready_for_human_review`
* Formal approval: `not_generated`
* Human PM final authority: `required`

Forbidden header values:

* `Summary status: approved`
* `Formal approval: approved`
* `Human PM final authority: not_required`

Rendering policy:

* Output file should be UTF-8.
* Output file should use LF line endings.
* Output file should include a trailing newline.
* Summary status is the state of the summary artifact, not an approval state.

## 25. Error / Warning Model

The future generator should define a validation issue model with fields such as the following.

* severity:
  * `error`
  * `warning`
  * `info`
* code:
  * `input_directory_missing`
  * `output_already_exists`
  * `json_parse_failed`
  * `forbidden_content_detected`
  * `artifact_missing`
  * `key_note_missing`
  * `git_diff_missing`
  * `test_result_missing`
  * `approval_status_unknown`
  * `contradictory_artifacts`
  * `human_pm_boundary_unknown`
* message
* artifact
* evidence

Severity policy:

* `error` should normally stop generation.
* `warning` should allow generation to continue and remain visible to Human PM.
* `info` may be used for non-risk status notes.

## 26. Proposed Public Functions

The following names are future implementation candidates only. They are not implemented in this task.

* `load_artifact_summary_inputs(input_dir: Path)`
* `validate_artifact_summary_inputs(artifacts)`
* `build_artifact_inventory_summary(artifacts)`
* `build_change_scope_summary(artifacts)`
* `build_qa_summary(artifacts)`
* `build_policy_summary(artifacts)`
* `build_pm_briefing_summary(artifacts)`
* `build_missing_unknown_evidence_summary(artifacts)`
* `build_risk_attention_summary(artifacts, summaries)`
* `build_human_pm_attention(artifacts, summaries)`
* `render_artifact_summary(artifacts, summaries, warnings=None)`
* `write_artifact_summary(output_path: Path, content: str)`
* `generate_artifact_summary(input_dir: Path, output_path: Path)`
* `build_arg_parser()`
* `main(argv: list[str] | None = None) -> int`

## 27. Proposed Dataclasses

The following dataclasses are future implementation candidates only. They are not implemented in this task.

* `ArtifactRecord`
* `ValidationIssue`
* `ValidationResult`
* `ArtifactSummaryInputs`
* `ArtifactInventorySummary`
* `ChangeScopeSummary`
* `QASummary`
* `PolicySummary`
* `PMBriefingSummary`
* `MissingUnknownEvidenceSummary`
* `RiskAttentionSummary`
* `HumanPMAttention`
* `ArtifactSummaryGenerationResult`

Possible extension candidates:

* `SourceArtifactRecord`
* `SummarySection`

## 28. Test Design Notes

This task does not add tests.
However, the future implementation should be tested with at least the following coverage.

### 28.1 Normal cases

* Minimal artifact set can generate `artifact_summary.md`.
* Output contains `# Artifact Summary`.
* Output contains `Human PM final authority: required`.
* Output contains `Formal approval: not_generated`.

### 28.2 Missing artifact cases

* `qa_review_note.md` missing makes QA Summary `unknown`.
* `policy_review_note.md` missing makes Policy Summary `unknown`.
* `pm_review_briefing.md` missing makes PM Briefing Summary `unknown`.
* missing remains warning, not immediate error.

### 28.3 Approval boundary cases

* Summary generated is not approval.
* QA pass is not approval.
* Policy pass is not approval.
* decision candidate is not Formal Approval.
* approved header strings do not appear.

### 28.4 Error cases

* input directory missing.
* output already exists.
* JSON parse failure.
* forbidden content detected.

### 28.5 Scope summary cases

* docs-only changes can be summarized.
* implementation-change suspicion can be shown.
* `git_diff.patch` missing can be shown as `unknown`.

### 28.6 Risk handling cases

* unknown is not rounded down to low.
* approval boundary ambiguity is `medium` or higher.
* key note missing is `unknown` or `medium`.

### 28.7 CLI cases

* `python -m governance.artifact_summary_generator` can run.
* success exit code is `0`.
* error exit code is `1`.
* stdout / stderr behavior matches expectations.

## 29. Safety Constraints

The future generator must keep the following constraints explicit.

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
* Summary AI / Summary artifact generator は PM Assistant AI / QA AI / Policy AI を置き換えない。

## 30. Acceptance Criteria

This design task is complete when the following are true.

* `docs/governance/79_summary_artifact_generator_design.md` is created.
* The purpose, scope, and non-goals of the Summary artifact generator are clear.
* Input artifact candidates are organized.
* Output artifact `artifact_summary.md` is defined.
* A future CLI design is defined.
* Loading / Validation / Forbidden Content / Missing Unknown policies are organized.
* Artifact Inventory / Change Scope / QA / Policy / PM Briefing summary builders are organized.
* Risk and Attention / Human PM Attention / Source Artifacts renderer are organized.
* Proposed public functions and dataclasses are organized.
* Future test coverage notes are organized.
* Summary generated is not approval is explicitly stated.
* Artifact summary is not Formal Approval is explicitly stated.
* Human PM final authority remains required.
* It is explicit that this task does not implement the generator.
* README receives a minimal reference update.
* No files outside the allowed change set are modified.
* Existing related tests and full pytest are executed for regression confirmation.

## 31. Recommended Next Step

Recommended next step:

* Sprint 14 Task 5.5: Summary artifact generator最小実装

Reasoning:

* Task 5 completed the Summary AI artifact summary design.
* Task 5.2 completed the template design.
* Task 5.3 validated the Human PM-facing shape through a manual sample.
* Task 5.4 now defines the generator design.
* The natural next step is to implement the minimum local generator that can actually produce `artifact_summary.md` safely.
