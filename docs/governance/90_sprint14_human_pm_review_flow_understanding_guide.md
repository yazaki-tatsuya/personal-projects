# Sprint 14 Human PM Review Flow Understanding Guide

## 1. Purpose

This guide helps a Human PM understand and experience what Sprint 14 / Phase 3 made possible without confusing that progress with approval automation.

This guide is for understanding and hands-on learning, not for new implementation.

The main goals are to help a Human PM:

* understand the Sprint 14 / Phase 3 overall picture
* understand the roles of PM Assistant AI, QA AI, Policy AI, and Summary AI
* understand how to read each artifact
* use `pm_review_briefing.md` as the entry point and trace back to source artifacts
* practice Go / No-Go / revise / defer style Human PM judgment
* understand what is still manual and what Phase 4 should add
* run local CLI commands and inspect existing generator output safely

This guide does not automate approval.

## 2. Who Should Use This Guide

This guide is primarily for:

* Human PMs who need to review Sprint 14 outputs
* PMs or leads who want to understand the Human PM-assisted governance model
* contributors who need a practical reading path across Sprint 14 documents
* reviewers who want to understand how `pm_review_briefing.md` relates to QA / Policy / Summary artifacts

This guide is not primarily a low-level internal implementation design note.
It is a Human PM-facing understanding and hands-on guide.

## 3. What Sprint 14 Completed

Sprint 14 / Phase 3 established the Human PM-assisted integrated review flow around normalized Governance artifacts.

| Area | What became possible | Main artifact / file | Human PM value | Status |
| --- | --- | --- | --- | --- |
| Human PM-assisted AI team role design | Human PM-centered team boundary became explicit across specialist AI roles | `docs/governance/54_human_pm_assisted_ai_team_role_design.md` | Clarifies that Human PM is the final decision-maker and AI roles are specialist assistants | `completed_for_current_phase` |
| PM Assistant AI | Human PM-facing PM briefing draft can be generated from Governance outputs and integrated notes | `pm_review_briefing.md`, `governance/pm_review_briefing_generator.py`, `docs/governance/61_pm_assistant_ai_role_completion_assessment.md` | Gives a cockpit-style integrated entry point for Human PM review | `completed_for_current_phase` |
| QA AI | QA specialist note can summarize test, quality, scope, and evidence concerns | `qa_review_note.md`, `governance/qa_review_note_generator.py`, `docs/governance/68_qa_ai_role_completion_assessment.md` | Makes QA findings readable without turning them into approval | `completed_for_current_phase` |
| Policy AI | Policy specialist note can summarize prohibited operations, approval boundaries, and sensitive-content concerns | `policy_review_note.md`, `governance/policy_review_note_generator.py`, `docs/governance/75_policy_ai_role_completion_assessment.md` | Makes governance and boundary risk visible before Human PM decides | `completed_for_current_phase` |
| Summary AI | Artifact summary can summarize available evidence, notes, missing items, and risks | `artifact_summary.md`, `governance/artifact_summary_generator.py`, `docs/governance/82_summary_ai_role_completion_assessment.md` | Reduces reading load while keeping missing / unknown evidence visible | `completed_for_current_phase` |
| AI notes and PM briefing integration | QA / Policy / Summary notes can be connected into an integrated PM review flow | `docs/governance/83_ai_notes_pm_briefing_connection_design.md`, `docs/governance/84_pm_briefing_ai_note_integration_template_design.md`, `docs/governance/85_pm_briefing_ai_note_integration_manual_sample.md`, `docs/governance/86_pm_briefing_generator_integration_design.md`, `docs/governance/87_pm_briefing_integration_generator_usage_guide.md`, `docs/governance/88_pm_briefing_integration_sample_output_review.md`, `docs/governance/89_integrated_human_pm_review_flow_assessment.md` | Enables `pm_review_briefing.md` to act as a practical entry point into an integrated Human PM review flow | `completed_for_current_phase` |

## 4. What Sprint 14 Did Not Complete

Sprint 14 did **not** complete the following.

* Fully autonomous approval is not implemented.
* Fully autonomous External Executor control is not implemented.
* Autonomous commit / push / merge / PR is not implemented.
* Azure / SaaS / DB / production operation is not implemented.
* Multi-agent orchestration is not yet implemented.
* Agent-to-agent handoff is not yet implemented.
* Automatic retry / escalation is not yet implemented.
* Phase 4 should address these topics.

## 5. Mental Model

The easiest way to understand Sprint 14 is to treat the review flow as a cockpit with specialist staff reports.

* External Executor is the worker / executor.
* QA AI is the quality verification specialist.
* Policy AI is the safety, prohibited-operation, and approval-boundary specialist.
* Summary AI is the artifact inventory and summary specialist.
* PM Assistant AI is the PM-facing integration specialist.
* Human PM is the final decision-maker.
* `pm_review_briefing.md` is the cockpit screen.
* `qa_review_note.md`, `policy_review_note.md`, and `artifact_summary.md` are specialist staff reports.
* `approval.json` is a Human PM controlled artifact and must not be finalized by AI on its own.
* `next_cline_prompt.md` is a next-step candidate, not an automatic execution order.

Important boundary reminders:

* External Executor completed ≠ approval
* QA pass ≠ approval
* Policy pass ≠ approval
* Review ok ≠ approval
* QA decision candidate ≠ Formal Approval
* Policy decision candidate ≠ Formal Approval
* Summary generated ≠ approval
* Artifact summary ≠ Formal Approval
* PM briefing generated ≠ approval
* PM briefing integrated view ≠ approval
* Next prompt readiness ≠ approval
* Human PM is the final decision-maker

## 6. AI Role Map

| Role | Primary question | Primary artifact | Generator | What Human PM should check | What it must not decide |
| --- | --- | --- | --- | --- | --- |
| PM Assistant AI | What is the integrated review picture for the Human PM? | `pm_review_briefing.md` | `governance/pm_review_briefing_generator.py` | Whether the integrated summary is traceable, bounded, and consistent with source artifacts | Formal approval, final go/no-go, automatic next-task execution |
| QA AI | What is the quality / test / scope condition? | `qa_review_note.md` | `governance/qa_review_note_generator.py` | QA findings, missing test evidence, scope uncertainty, QA candidate wording | Formal approval, final Human PM decision, policy decision |
| Policy AI | Is the change within policy and safety boundaries? | `policy_review_note.md` | `governance/policy_review_note_generator.py` | Approval boundary wording, prohibited operations, sensitive-content concerns, blocked / needs_human_review states | Formal approval, final Human PM decision, automatic execution |
| Summary AI | What artifacts and evidence are present, missing, or unknown? | `artifact_summary.md` | `governance/artifact_summary_generator.py` | Completeness, missing / unknown evidence, summarized risks, traceability hints | Formal approval, final Human PM decision, replacing specialist notes |
| Human PM | Should work proceed, be revised, deferred, or rejected? | Human PM-controlled review artifacts and judgment | none | Whether the integrated view matches source evidence and whether boundaries remain safe | Must not delegate final authority away by accident |
| External Executor | What work was completed by the external tool? | normalized Governance artifacts such as `ai_artifact.json`, `git_diff.patch`, `runtime.json` | not part of this guide | Whether completion evidence exists and is normalized correctly | Approval, policy clearance, final go/no-go |

## 7. Artifact Map

| Artifact | Produced by / owned by | Purpose | Human PM reading point | Approval meaning |
| --- | --- | --- | --- | --- |
| `pm_review_briefing.md` | PM Assistant AI | Integrated Human PM review entry point | Start here first for integrated context and reading order | Not Formal Approval |
| `qa_review_note.md` | QA AI | QA specialist note | Read when QA summary, scope, or test evidence needs verification | Not Formal Approval |
| `policy_review_note.md` | Policy AI | Policy and boundary specialist note | Read when approval boundary, prohibited operation, or risk wording matters | Not Formal Approval |
| `artifact_summary.md` | Summary AI | Summary visibility layer across artifacts and notes | Read for missing / unknown evidence and overall completeness | Not Formal Approval |
| `runtime.json` | Governance normalization flow | Run and task context | Confirm executor status, task context, run metadata | Not approval |
| `evidence.json` | Governance normalization flow | Evidence inventory / traceability support | Confirm what evidence exists and where it came from | Not approval |
| `ai_artifact.json` | Governance normalization flow | External Executor output overview | Confirm what the executor claims to have produced | Not approval |
| `qa_result.json` | Governance normalization flow | QA status source | Check base QA status and candidate source | Not approval; QA pass is not approval |
| `policy_decision.json` | Governance normalization flow | Policy status source | Check base Policy status and candidate source | Not approval; Policy pass is not approval |
| `approval.json` | Human PM controlled artifact | Human PM-controlled approval artifact candidate / reference | Read only as Human PM-controlled approval-state evidence | Not automatically approval; AI must not create or update it on its own |
| `human_summary.md` | Human / governance flow | Human-readable summary | Cross-check with integrated summaries and evidence | Not Formal Approval |
| `git_diff.patch` | Governance normalization flow | Change / scope evidence | Use when scope, allowed-file boundaries, or change impact matters | Not approval |
| `test_result.txt` | Governance normalization flow | Raw test evidence | Use when validating QA claims or test completeness | Not approval |
| `review_result.json` | Human PM governed flow | Finalized review reference when present | Check whether prior Human PM review exists | Not approval by itself |
| `next_cline_prompt.md` | next prompt flow | Next-step prompt candidate | Check only after Human PM review if next-step readiness matters | Not approval; not auto-run |
| `next_cline_prompt_draft.md` | next prompt flow | Draft next-step prompt candidate | Check when next prompt still needs revision | Not approval; not auto-run |

## 8. Recommended Reading Path

For a Human PM who wants understanding first, the recommended reading order is:

1. `docs/governance/54_human_pm_assisted_ai_team_role_design.md`
2. [89_integrated_human_pm_review_flow_assessment.md](./89_integrated_human_pm_review_flow_assessment.md)
3. [87_pm_briefing_integration_generator_usage_guide.md](./87_pm_briefing_integration_generator_usage_guide.md)
4. [88_pm_briefing_integration_sample_output_review.md](./88_pm_briefing_integration_sample_output_review.md)
5. [83_ai_notes_pm_briefing_connection_design.md](./83_ai_notes_pm_briefing_connection_design.md)
6. `docs/governance/61_pm_assistant_ai_role_completion_assessment.md`
7. [68_qa_ai_role_completion_assessment.md](./68_qa_ai_role_completion_assessment.md)
8. [75_policy_ai_role_completion_assessment.md](./75_policy_ai_role_completion_assessment.md)
9. [82_summary_ai_role_completion_assessment.md](./82_summary_ai_role_completion_assessment.md)
10. [84_pm_briefing_ai_note_integration_template_design.md](./84_pm_briefing_ai_note_integration_template_design.md)
11. [85_pm_briefing_ai_note_integration_manual_sample.md](./85_pm_briefing_ai_note_integration_manual_sample.md)
12. [86_pm_briefing_generator_integration_design.md](./86_pm_briefing_generator_integration_design.md)
13. generator files and tests only when you need deeper operational detail

## 9. Human PM Review Flow

The practical Human PM review flow is:

1. Read the PM briefing Executive Summary.
2. Look at the AI Note Integration Summary.
3. Check Missing / Unknown Evidence.
4. Check the QA Review Note Summary.
5. Check the Policy Review Note Summary.
6. Check Artifact Summary Highlights.
7. Check Cross-note Conflict Summary.
8. Check Human PM Attention Aggregated.
9. Check Next Prompt Readiness.
10. Use Source Artifact Traceability to return to source artifacts.
11. Confirm the Final Boundary Reminder.
12. Decide whether to proceed to the next task, revise, defer, reject, or request follow-up.

Important interpretation rules:

* This flow is not approval automation.
* Human PM may change the order.
* medium / high / unknown risk requires source artifact review.
* Human PM final authority remains required.

## 10. Hands-on Preparation

Before starting any hands-on review:

1. Move to the repository working directory.
2. Check `git status --short`.
3. Confirm `.venv\Scripts\python.exe` exists.
4. If you use `.tmp`, delete temporary artifacts after the exercise.
5. Do not call real API / LLM services.
6. Do not auto-submit to Cline / Claude Code / Cursor / Codex.
7. Do not commit / push / merge / create PR.
8. Do not operate Azure / SaaS / DB / production.

Recommended commands:

```powershell
git status --short
Test-Path ".venv\Scripts\python.exe"
```

If the second command returns `False`, stop and do not fall back to system Python.

## 11. Hands-on Exercise 1: Read Existing Sprint 14 Documents

Start by reading the main Sprint 14 documents with the following viewpoint.

| File | What to learn | What not to assume |
| --- | --- | --- |
| `docs/governance/54_human_pm_assisted_ai_team_role_design.md` | The role map and authority boundary of Human PM vs AI roles | Do not assume a multi-agent autonomous team already exists |
| [89_integrated_human_pm_review_flow_assessment.md](./89_integrated_human_pm_review_flow_assessment.md) | The integrated review flow and why `pm_review_briefing.md` is the entry point | Do not assume integrated flow means approval automation |
| [87_pm_briefing_integration_generator_usage_guide.md](./87_pm_briefing_integration_generator_usage_guide.md) | How the integrated PM briefing is generated and interpreted locally | Do not assume CLI generation means approval or next-step execution |
| [88_pm_briefing_integration_sample_output_review.md](./88_pm_briefing_integration_sample_output_review.md) | What a usable integrated output looks like and which sections matter most | Do not assume a clean sample means every real run is low risk |

Recommended reading questions:

* Which role creates which artifact?
* Which artifact is the entry point?
* Where are missing / unknown states surfaced?
* Where does Human PM authority remain explicit?

## 12. Hands-on Exercise 2: Inspect Generator Inputs and Outputs

You do not need to modify code for this exercise.
Code reading is optional and is only for understanding current behavior.

### `governance/pm_review_briefing_generator.py`

* Input: required governance JSON and text artifacts such as `runtime.json`, `evidence.json`, `ai_artifact.json`, `qa_result.json`, `policy_decision.json`, `approval.json`, `audit_event.jsonl`, and `human_summary.md`; optional notes and next-prompt artifacts when present
* Output: `pm_review_briefing.md`
* Missing handling: required artifacts missing cause error; missing AI notes / review result / next prompt usually surface as warnings
* Forbidden content: forbidden content detection stops generation
* Approval meaning: output is not approval

### `governance/qa_review_note_generator.py`

* Input: governance artifacts including QA, policy, approval, diff, test result, and summary references when present
* Output: `qa_review_note.md`
* Missing handling: missing artifacts are surfaced as warnings and unknowns where appropriate
* Forbidden content: detection stops generation
* Approval meaning: QA note and QA candidate are not approval

### `governance/policy_review_note_generator.py`

* Input: governance artifacts including policy, approval, diff, test result, next-prompt artifacts, and review references when present
* Output: `policy_review_note.md`
* Missing handling: missing artifacts remain visible as missing / unknown evidence
* Forbidden content: detection stops generation
* Approval meaning: Policy note and Policy candidate are not approval

### `governance/artifact_summary_generator.py`

* Input: governance artifacts plus AI notes and PM briefing text when present
* Output: `artifact_summary.md`
* Missing handling: missing or unknown evidence remains visible and conservative
* Forbidden content: detection stops generation
* Approval meaning: summary output is not approval

Reminder:

* This exercise is for inspection only.
* Do not change implementation.

## 13. Hands-on Exercise 3: Generate or Review PM Briefing Output

Follow the Task 6.6 usage approach to generate or review PM briefing output.

CLI example:

```powershell
& .venv\Scripts\python.exe -m governance.pm_review_briefing_generator --input <governance_output_dir> --output <pm_review_briefing.md>
```

Example shape:

```powershell
& .venv\Scripts\python.exe -m governance.pm_review_briefing_generator `
  --input .tmp\pm_briefing_integration_sample_input `
  --output .tmp\pm_briefing_integration_sample_output\pm_review_briefing.md
```

Important boundary:

* In this understanding-guide task, do not add sample artifacts to the repository.

When reviewing the output, inspect these sections first:

* `AI Note Integration Summary`
* `QA Review Note Summary`
* `Policy Review Note Summary`
* `Artifact Summary Highlights`
* `Missing / Unknown Evidence`
* `Human PM Attention Aggregated`
* `Next Prompt Readiness`
* `Source Artifact Traceability`
* `Final Boundary Reminder`

## 14. Hands-on Exercise 4: Trace Back to Source Artifacts

Practice moving from the PM briefing back to source evidence.

Examples:

* QA conclusion -> `qa_review_note.md`, `qa_result.json`, `test_result.txt`
* Policy conclusion -> `policy_review_note.md`, `policy_decision.json`
* Artifact completeness -> `artifact_summary.md`
* Scope -> `git_diff.patch`
* Approval boundary -> `approval.json`, `policy_decision.json`, `policy_review_note.md`
* Next prompt readiness -> `next_cline_prompt.md`, `next_cline_prompt_draft.md`

Recommended tracing habit:

* If the claim affects go/no-go or risk, trace it.
* If the section shows medium / high / unknown risk, trace it.
* If a section says missing / unknown, confirm whether the source artifact is absent or incomplete.

## 15. Hands-on Exercise 5: Make a Human PM Decision

After reading the integrated output and tracing key claims, practice choosing one of the following Human PM actions:

* proceed to next task
* revise next prompt
* request missing evidence
* ask QA review follow-up
* ask Policy review follow-up
* defer
* reject
* do not proceed because boundary is unclear

Mandatory interpretation reminders:

* Go candidate is not Formal Approval.
* Human PM decides final go/no-go.
* Next prompt readiness is not approval.
* PM briefing is not Formal Approval.

Suggested decision exercise:

1. Write down the top three risks shown in the PM briefing.
2. Identify which source artifacts support those risks.
3. Decide whether evidence is sufficient.
4. Choose one Human PM action.
5. State why your action is not the same thing as automated approval.

## 16. Interpreting Key Sections

### Executive Summary

Use this as the first overview, not as the only source of truth.
It should tell you what changed, what the AI roles found, and what attention is needed.

### AI Note Integration Summary

Use this to quickly compare note presence, status, candidate, risk, and Human PM attention across QA / Policy / Summary / PM briefing.

### QA Review Note Summary

Use this to understand quality, test evidence, and scope consistency quickly.
If risk is not low or if evidence is thin, open `qa_review_note.md` and `test_result.txt`.

### Policy Review Note Summary

Use this to understand approval boundaries, prohibited-operation concerns, and sensitive-content risks.
If blocked or needs_human_review appears, inspect `policy_review_note.md` and `policy_decision.json`.

### Artifact Summary Highlights

Use this to understand completeness and visibility across the artifact set.
It is especially useful for missing / unknown evidence.

### Missing / Unknown Evidence

Treat this as a must-read section.
Missing evidence is not something to ignore, and unknown is not the same as low risk.

### Cross-note Conflict Summary

Use this when QA, Policy, and Summary do not line up cleanly.
This section should surface disagreement or mismatch, not silently resolve it.

### Human PM Attention Aggregated

Treat this as the consolidated reminder list for Human PM judgment.
It is especially useful right before deciding proceed / revise / defer / reject.

### Next Prompt Readiness

Use this to understand whether a next-step prompt candidate appears usable.
This is not approval and not auto-execution readiness.

### Source Artifact Traceability

Use this to move from summary claims back to source evidence.
This is essential whenever risk is medium / high / unknown.

### Final Boundary Reminder

Always read this before concluding the review.
It is the final defense against approval confusion.

## 17. Common Misunderstandings

Common misunderstandings to avoid:

* QA pass means approved ではない
* Policy ok means approved ではない
* PM briefing generated means approved ではない
* Artifact summary means complete and approved ではない
* next prompt exists means run it ではない
* External Executor completed means done and approved ではない
* missing evidence means ignore ではない
* unknown means low risk ではない
* Human PM review can be skipped ではない
* Sprint 14 complete means autonomous team complete ではない

## 18. Decision Checklist

Use this checklist before making a Human PM decision.

* Did I read the PM briefing?
* Did I check Missing / Unknown Evidence?
* Did I inspect QA findings?
* Did I inspect Policy findings?
* Did I check artifact summary completeness?
* Did I check cross-note conflicts?
* Did I trace key claims to source artifacts?
* Did I confirm next prompt readiness is not approval?
* Did I confirm no prohibited operations occurred?
* Did I decide proceed / revise / defer / reject as Human PM?

## 19. Go / No-Go Practice Scenarios

This table is practice guidance, not approval automation.
Human PM final authority remains required.

| Scenario | What Human PM sees | Recommended check | Likely decision | Why |
| --- | --- | --- | --- | --- |
| QA passed, Policy ok, no missing key evidence | Integrated view looks mostly green and traceable | Confirm source artifacts once, especially `qa_result.json`, `policy_decision.json`, and `git_diff.patch` | `proceed_candidate_with_human_review` | Evidence appears sufficient, but Human PM still decides |
| QA passed, Policy needs_human_review | QA looks fine, but policy boundary still needs review | Open `policy_review_note.md` and `policy_decision.json` | `ask_policy_follow_up` | Policy caution must be resolved by Human PM, not hidden by QA pass |
| QA failed | Failing QA signal or missing critical test quality evidence | Open `qa_review_note.md`, `qa_result.json`, `test_result.txt` | `ask_qa_follow_up` | Quality evidence is not yet strong enough |
| Policy blocked | Policy note or policy decision indicates blocked | Open `policy_review_note.md`, `policy_decision.json`, `approval.json` | `no_go_until_resolved` | Policy blocked is a strong boundary warning |
| QA note missing | PM briefing cannot rely on QA specialist note | Check `qa_result.json` and `test_result.txt`; confirm why note is absent | `request_missing_evidence` | Missing specialist note reduces confidence |
| Policy note missing | PM briefing lacks policy specialist note | Check `policy_decision.json` and boundary artifacts | `request_missing_evidence` | Policy visibility is incomplete |
| Artifact summary missing | Completeness and missing/unknown visibility are weaker | Check raw artifact inventory and PM briefing traceability | `source_review_required` | Summary layer is absent, so source review becomes more important |
| `git_diff.patch` missing | Scope visibility is uncertain | Inspect `ai_artifact.json` and any scope references manually | `request_missing_evidence` | Scope unknown should not be treated as safe |
| `test_result.txt` missing | QA may be present but raw test evidence is incomplete | Check `qa_review_note.md` and `qa_result.json` carefully | `request_missing_evidence` | Missing raw evidence weakens QA confidence |
| next prompt missing | No ready next-step prompt candidate exists | Check `next_cline_prompt.md` and `next_cline_prompt_draft.md` presence | `revise_next_prompt` | Next step may still be possible, but readiness is not complete |
| next prompt exists while Policy blocked | There is a next prompt candidate, but policy boundary is still unsafe | Open `policy_review_note.md`, `policy_decision.json`, and next prompt artifact | `no_go_until_resolved` | Next prompt existence must not override policy block |
| External Executor completed but tests missing | Completion exists, but quality evidence is thin | Check `test_result.txt`, `qa_result.json`, and `qa_review_note.md` | `source_review_required` | Completion alone is not enough for safe progression |

## 20. What Is Still Manual

The following still remain manual in the current phase.

* Human PM judgment
* next task selection
* next prompt adoption
* source artifact review
* conflict resolution
* approval decision
* External Executor start
* commit / push / merge / PR
* Azure / SaaS / DB / production operations
* escalation handling

## 21. What Phase 4 Should Add

Phase 4 should add the following design and control topics.

* Multi-agent coordination design
* agent-to-agent handoff
* dependency management
* retry / escalation rules
* guarded workflow orchestration
* role-to-role evidence passing
* conflict escalation protocol
* Human PM intervention points
* safe next prompt handoff
* still no autonomous approval by default
* still no production operation by default

## 22. Completion Criteria for This Understanding Session

You can consider this understanding session complete when you can say the following confidently.

* I can explain each AI role in one sentence.
* I can identify the entry point artifact.
* I can explain why PM briefing is not approval.
* I can explain why QA pass / Policy pass are not approval.
* I can trace a QA conclusion to source artifacts.
* I can trace a Policy conclusion to source artifacts.
* I can identify missing / unknown evidence.
* I can decide proceed / revise / defer / reject as Human PM.
* I can explain what Phase 4 should add.

## 23. Safety Boundary Reminder

The following boundaries remain mandatory.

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
* Understanding guide does not generate or update `approval.json`.
* Understanding guide does not finalize `review_result`.
* Understanding guide does not generate `next_cline_prompt.md` / `next_cline_prompt_draft.md`.
* Understanding guide does not start External Executor.
* Understanding guide does not auto-submit next prompts.
* Understanding guide does not perform commit / push / merge / PR.
* Understanding guide does not perform Azure / SaaS / DB / production operations.
* Understanding guide does not call real API / LLM.
* Understanding guide does not store raw prompt / raw response / system prompt / secret / token / `.env`.

## 24. Recommended Next Step

There are two recommended next-step options.

* If you want to deepen practical understanding first: **Sprint 14 hands-on practice session**
* If you want to move directly into forward design work: **Sprint 15 / Phase 4 Task 1: Multi-agent coordination design**

Decision rule:

* If you want to start development quickly, move to Phase 4 / Sprint 15 Task 1.
* If you want stronger understanding before new design work, do a Sprint 14 hands-on practice session first.
* In both cases, Human PM final authority must remain in place.
