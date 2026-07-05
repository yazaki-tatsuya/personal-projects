# PM Briefing Integration Generator Usage Guide

## 1. Purpose

* This document explains how to use the integrated PM briefing generator flow for Sprint 14 Task 6.6.
* The goal is to show how Human PM can generate an integrated `pm_review_briefing.md` that references `qa_review_note.md`, `policy_review_note.md`, and `artifact_summary.md` when those artifacts are present.
* This guide documents CLI usage, expected success / warning / error behavior, sample run procedure, cleanup procedure, and Human PM review expectations.
* PM briefing generated is not approval.
* PM briefing integrated view is not approval.
* Human PM final authority remains required.

## 2. Scope

```text
This guide covers local CLI usage of governance.pm_review_briefing_generator with AI note inputs present.
```

Included in scope:

* local CLI execution
* integrated PM briefing generation from a governance output directory
* AI note input handling for `qa_review_note.md`, `policy_review_note.md`, and `artifact_summary.md`
* success / warning / error interpretation
* missing / unknown evidence interpretation
* next prompt readiness interpretation
* Human PM review flow
* `.tmp` sample run procedure and cleanup

Out of scope:

* generator implementation changes
* CLI option changes
* approval automation
* finalized `review_result` confirmation
* next prompt generation
* External Executor launch or control
* real API / LLM calls
* Azure / SaaS / DB / production operations
* commit / push / merge / PR creation

## 3. Non-goals

* This guide does not change `governance/pm_review_briefing_generator.py`.
* This guide does not change `governance/qa_review_note_generator.py`.
* This guide does not change `governance/policy_review_note_generator.py`.
* This guide does not change `governance/artifact_summary_generator.py`.
* This guide does not add tests, schemas, examples, or runs.
* This guide does not generate or update `approval.json`.
* This guide does not finalize `review_result`.
* This guide does not generate `next_cline_prompt.md` or `next_cline_prompt_draft.md`.
* This guide does not start External Executor.
* This guide does not submit instructions to Cline / Claude Code / Cursor / Codex.

## 4. Preconditions

Before running the integrated PM briefing generator, confirm the following.

* `.venv\Scripts\python.exe` exists.
* The input directory exists.
* Required governance artifacts are present and readable.
* Optional AI notes are present if integrated note visibility is desired.
* Input artifacts do not contain forbidden content patterns such as raw prompt content or sensitive credential-like material.
* The output path does not already exist.
* The command is run locally from the repository root.

Recommended pre-check:

```powershell
Test-Path ".venv\Scripts\python.exe"
```

If the result is `False`, stop and do not fall back to system Python.

## 5. Input Directory

The generator reads one governance output directory specified by `--input`.

Expected pattern:

```text
<governance_output_dir>/
  runtime.json
  evidence.json
  audit_event.jsonl
  ai_artifact.json
  qa_result.json
  policy_decision.json
  approval.json
  human_summary.md
  git_diff.patch
  test_result.txt
  qa_review_note.md
  policy_review_note.md
  artifact_summary.md
```

The integrated flow still works when some optional artifacts are missing, but Human PM should treat related conclusions conservatively.

## 6. Required / Optional Artifacts

### 6.1 Required artifacts

The current generator requires the following artifacts to load successfully.

| Artifact | Required | Purpose |
| --- | --- | --- |
| `runtime.json` | yes | run / task / executor context |
| `evidence.json` | yes | evidence inventory / traceability |
| `audit_event.jsonl` | yes | audit trail |
| `ai_artifact.json` | yes | External Executor output overview |
| `qa_result.json` | yes | base QA status source |
| `policy_decision.json` | yes | base Policy status source |
| `approval.json` | yes | Human PM controlled approval status source |
| `human_summary.md` | yes | human-readable summary |

### 6.2 Optional artifacts

The following artifacts are optional in the current integrated usage flow.

| Artifact | Required | Purpose |
| --- | --- | --- |
| `git_diff.patch` | no | change / scope evidence |
| `test_result.txt` | no | raw test evidence |
| `review/review_result_template.md` | no | review template reference |
| `review/review_result.json` | no | finalized review reference when present |
| `review/review_result.md` | no | finalized review reference when present |
| `review/next_cline_prompt_draft.md` | no | compatibility next prompt draft reference |
| `next_cline_prompt.md` | no | optional next prompt candidate |
| `next_cline_prompt_draft.md` | no | optional draft prompt candidate |

## 7. AI Note Inputs

The integrated generator can read the following AI note artifacts when present.

| AI note artifact | Producing role | Usage in integrated PM briefing |
| --- | --- | --- |
| `qa_review_note.md` | QA AI | renders QA Review Note Summary and AI Note Integration Summary |
| `policy_review_note.md` | Policy AI | renders Policy Review Note Summary and AI Note Integration Summary |
| `artifact_summary.md` | Summary AI | renders Artifact Summary Highlights and AI Note Integration Summary |

Important interpretation rules:

* The PM briefing can reference these notes, but does not replace them.
* Missing AI note artifacts are usually warnings, not immediate hard errors.
* Missing AI notes must remain visible in integrated output.
* Unknown evidence is not treated as low risk.

## 8. Output Artifact

The output artifact is:

```text
pm_review_briefing.md
```

The integrated output is a Human PM decision aid.

* It is a markdown draft.
* It is not Formal Approval.
* It is not finalized `review_result`.
* It is not `approval.json`.
* It is not `next_cline_prompt.md`.
* Human PM may adopt, revise, defer, or reject it.

## 9. CLI Usage

Use the generator through the local virtual environment.

```powershell
& .venv\Scripts\python.exe -m governance.pm_review_briefing_generator --input <governance_output_dir> --output <pm_review_briefing.md>
```

Sample shape:

```powershell
& .venv\Scripts\python.exe -m governance.pm_review_briefing_generator `
  --input .tmp\pm_briefing_integration_sample_input `
  --output .tmp\pm_briefing_integration_sample_output\pm_review_briefing.md
```

CLI notes:

* `--input` points to the governance output directory.
* `--output` points to the generated `pm_review_briefing.md` path.
* There is no `--overwrite` option.
* There is no approval mode.
* Parent output directories may be created, but an existing output file is not overwritten.

## 10. Success Behavior

When generation succeeds:

* exit code is `0`
* `pm_review_briefing.md` is created
* stdout includes:
  * `PM review briefing generated.`
  * `Output: <path>`
  * `Warnings: <count>`
* output contains integrated sections when AI note inputs are present

Integrated section expectations include:

* `## AI Note Integration Summary`
* `## QA Review Note Summary`
* `## Policy Review Note Summary`
* `## Artifact Summary Highlights`
* `## Missing / Unknown Evidence`
* `## Cross-note Conflict Summary`
* `## Human PM Attention Aggregated`
* `## Next Prompt Readiness`
* `## Source Artifact Traceability`
* `## Final Boundary Reminder`

## 11. Warning Behavior

Warnings do not automatically mean failure.

Typical warning cases:

* missing `review_result`
* missing `qa_review_note.md`
* missing `policy_review_note.md`
* missing `artifact_summary.md`
* missing next prompt artifacts
* unknown status extraction

Expected warning interpretation:

* generation may still succeed
* warnings should remain visible to Human PM
* related conclusions should be treated as incomplete, missing, or unknown
* warnings do not become approval signals

## 12. Error Behavior

Errors stop generation.

Typical error cases:

* input directory not found
* missing required artifact
* unreadable required text artifact
* JSON parse failure on required artifact
* forbidden content detection
* output file already exists

Expected error behavior:

* exit code is `1`
* stderr includes:
  * `PM review briefing generation failed.`
  * `Errors: <count>`
* output file is not written

## 13. Missing / Unknown Evidence Handling

The integrated generator keeps missing / unknown conditions visible.

Rules:

* missing `qa_review_note.md` should remain visible as QA evidence gap
* missing `policy_review_note.md` should remain visible as Policy evidence gap
* missing `artifact_summary.md` should remain visible as summary evidence gap
* missing next prompt artifacts should remain visible as next prompt readiness unknown or not generated
* unknown evidence is not treated as low risk
* missing AI notes should not be silently normalized away

Human PM implication:

* missing or unknown evidence should trigger conservative review
* Human PM should read source artifacts directly when integrated confidence is limited

## 14. Forbidden Content Handling

The generator validates loaded artifacts against forbidden content patterns.

Examples of forbidden or suspicious patterns include:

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

Expected behavior:

* detection is treated as error
* generation stops before writing output
* Human PM should inspect the offending artifact rather than rely on the integrated summary

## 15. Next Prompt Readiness Handling

The integrated PM briefing includes a `Next Prompt Readiness` section.

Interpretation rules:

* next prompt readiness is not approval
* presence of a next prompt artifact does not mean it should be used
* missing next prompt artifacts are not automatically a problem
* policy status can downgrade readiness
* QA status can downgrade readiness
* Human PM decides whether to draft, revise, defer, reject, or use a next prompt candidate

Typical statuses include:

* `ready_for_human_review`
* `needs_revision`
* `blocked`
* `not_generated`

## 16. Human PM Review Flow

Recommended Human PM flow:

1. Run the integrated generator.
2. Read `pm_review_briefing.md` first.
3. Confirm warning and missing / unknown evidence visibility.
4. Read `qa_review_note.md` before relying on quality conclusions.
5. Read `policy_review_note.md` before relying on policy conclusions.
6. Read `artifact_summary.md` before relying on artifact completeness claims.
7. Check source evidence such as `git_diff.patch`, `test_result.txt`, `qa_result.json`, and `policy_decision.json` when needed.
8. Decide whether to proceed, revise, defer, or reject the next step.

## 17. Recommended Review Order

The integrated PM briefing is designed to be read in the following order.

1. Executive Summary
2. AI Note Integration Summary
3. QA Review Note Summary
4. Policy Review Note Summary
5. Artifact Summary Highlights
6. Missing / Unknown Evidence
7. Cross-note Conflict Summary
8. Human PM Attention Aggregated
9. Next Prompt Readiness
10. Source Artifact Traceability
11. Final Boundary Reminder

This is judgment support only, not approval automation.

## 18. Source Artifact Traceability

The integrated PM briefing should allow Human PM to trace each major conclusion back to source evidence.

Expected traceability examples:

* QA conclusion -> `qa_review_note.md`, `qa_result.json`, `test_result.txt`
* Policy conclusion -> `policy_review_note.md`, `policy_decision.json`
* Artifact completeness -> `artifact_summary.md`
* Scope conclusion -> `git_diff.patch`
* Approval boundary -> `approval.json`, `policy_decision.json`, `policy_review_note.md`
* Next prompt readiness -> `next_cline_prompt.md`, `next_cline_prompt_draft.md` when present

## 19. Safety Boundary Confirmation

The following safety boundaries remain mandatory.

* PM briefing generated is not approval.
* PM briefing integrated view is not approval.
* Summary generated is not approval.
* Artifact summary is not Formal Approval.
* QA pass is not approval.
* Policy pass is not approval.
* QA decision candidate is not Formal Approval.
* Policy decision candidate is not Formal Approval.
* Next prompt readiness is not approval.
* Human PM final authority remains required.
* unknown evidence is not treated as low risk.
* generatorは `approval.json` を生成・更新しない。
* generatorは `review_result` をfinalizeしない。
* generatorは `next_cline_prompt.md` / `next_cline_prompt_draft.md` を生成しない。
* generatorはExternal Executorを起動しない。
* generatorは実API / LLMを呼び出さない。
* generatorはcommit / push / merge / PR作成をしない。
* generatorはAzure / SaaS / DB / 本番操作をしない。

## 20. Sample Run Procedure

Recommended sample run procedure:

1. Create `.tmp\pm_briefing_integration_sample_input`.
2. Place required governance artifacts into the input directory.
3. Place optional AI notes into the input directory.
4. Intentionally do not create `next_cline_prompt.md` or `next_cline_prompt_draft.md`.
5. Run the CLI command.
6. Confirm exit code, stdout, and output file creation.
7. Review the generated integrated sections.
8. Use the result to document a sample output review.

Sample command:

```powershell
& .venv\Scripts\python.exe -m governance.pm_review_briefing_generator --input .tmp\pm_briefing_integration_sample_input --output .tmp\pm_briefing_integration_sample_output\pm_review_briefing.md
```

## 21. Sample Run Cleanup

After documenting the sample result:

* delete `.tmp\pm_briefing_integration_sample_input`
* delete `.tmp\pm_briefing_integration_sample_output`
* confirm both paths are removed before completion

Recommended confirmation:

```powershell
Test-Path ".tmp\pm_briefing_integration_sample_input"
Test-Path ".tmp\pm_briefing_integration_sample_output"
```

Expected results:

* `False`
* `False`

## 22. Troubleshooting

### 22.1 `input_dir_not_found`

* Confirm the `--input` directory exists.
* Confirm the command is run from the repository root.

### 22.2 `missing_required_artifact`

* Confirm all required files are present.
* Remember that `audit_event.jsonl` is required by the current generator.

### 22.3 JSON parse error

* Re-open the relevant JSON artifact.
* Confirm valid UTF-8 and valid JSON syntax.

### 22.4 forbidden content detected

* Remove forbidden raw prompt or credential-like content.
* Re-run only after the artifact set is clean.

### 22.5 output file already exists

* Remove or rename the old output file.
* Re-run the command with a fresh output path.

### 22.6 missing next prompt warnings

* This is not automatically a failure.
* Treat it as readiness visibility for Human PM.

## 23. Acceptance Criteria

This usage guide is acceptable when the following are true.

* CLI usage is documented.
* required and optional artifacts are documented.
* AI note inputs are documented.
* success / warning / error behavior is documented.
* missing / unknown evidence behavior is documented.
* forbidden content behavior is documented.
* next prompt readiness behavior is documented.
* Human PM review flow is documented.
* safety boundaries are explicit.
* sample run procedure and cleanup procedure are documented.

## 24. Recommended Next Step

Recommended next step:

```text
Sprint 14 Task 6.7: integrated Human PM review flow assessment
```

Reason:

* Task 6.6 establishes how to run and inspect the integrated PM briefing locally.
* The next natural step is to assess the full Human PM review flow over integrated PM briefing, QA note, Policy note, and artifact summary together.
