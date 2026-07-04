# QA Review Note Generator Usage Guide

## 1. Purpose

* Help a Human PM understand how to use `governance/qa_review_note_generator.py`.
* Explain which governance artifacts can be used as inputs.
* Explain how missing artifacts appear in the generated note.
* Show the CLI command and expected success, warning, and error behavior.
* Reconfirm that `qa_review_note.md` is not Formal Approval.
* Show how the output can connect to PM review briefing.

## 2. When to Use This Generator

* After External Executor output has been normalized into governance artifacts.
* Before Human PM finalizes any review result.
* When QA-specific findings, warnings, and unknown items should be organized first.
* Before or alongside PM review briefing preparation.
* When QA pass, test pass, policy status, and approval status must be kept separate from approval.

## 3. Position in the Governance Flow

```text
External Executor output
  -> Governance artifacts
  -> qa_review_note_generator
  -> qa_review_note.md
  -> PM review briefing input candidate
  -> Human PM review
  -> finalized review_result / Formal Approval decision by Human PM
```

* `qa_review_note.md` is a QA-focused review note draft.
* It is not Formal Approval.
* It is not a finalized `review_result`.
* Human PM final authority remains required.

## 4. Required Command

Use the CLI entry point below.

```powershell
& .venv\Scripts\python.exe -m governance.qa_review_note_generator --input <governance_output_dir> --output <qa_review_note.md>
```

* `--input` points to the governance output directory.
* `--output` points to the generated `qa_review_note.md` file.
* If `.venv\Scripts\python.exe` does not exist, stop. Do not substitute system Python.
* Run from the repository root.

## 5. Input Directory

The generator reads one governance output directory.

```text
<governance_output_dir>/
```

That directory may contain JSON and text artifacts.

* Not every candidate artifact must exist.
* Missing artifacts are usually warnings.
* Unreadable JSON or forbidden content is an error.

## 6. Input Artifact Candidates

JSON candidates:

* `runtime.json`
* `evidence.json`
* `ai_artifact.json`
* `qa_result.json`
* `policy_decision.json`
* `approval.json`
* `review_result.json`
* `review/review_result.json`

Text candidates:

* `audit_event.jsonl`
* `human_summary.md`
* `review_result.md`
* `review/review_result.md`
* `git_diff.patch`
* `test_result.txt`

Input policy:

* `qa_result.json` is the main QA status candidate.
* `test_result.txt` is a raw test evidence candidate.
* `git_diff.patch` helps with artifact scope review and coverage interpretation.
* `human_summary.md` helps with summary consistency review.
* `policy_decision.json` and `approval.json` help keep governance boundaries visible.
* Missing artifacts appear in `Source Artifacts` as present / missing / unreadable.

## 7. Output Artifact

The output is:

```text
qa_review_note.md
```

* It is a Markdown draft.
* It is a QA-focused governance artifact for Human PM review.
* It is not Formal Approval.
* QA decision candidate is not Formal Approval.
* Human PM may adopt, revise, defer, or reject the candidate.

## 8. Example Command

```powershell
& .venv\Scripts\python.exe -m governance.qa_review_note_generator --input .tmp\qa_review_note_sample_input --output .tmp\qa_review_note_sample_output.md
```

* `.tmp` is only an example temporary location.
* Do not treat `.tmp` sample output as a committed repository artifact.
* If the output file already exists, the current generator does not overwrite it.

## 9. Expected Success Output

Expected stdout format:

```text
QA review note generated.
Output: <path>
Warnings: <count>
```

Important points:

* Warnings do not make the run fail by themselves.
* Warning cases still return exit code `0`.
* Warnings stay visible on stdout.

Example:

```text
QA review note generated.
Output: .tmp\qa_review_note_sample_output.md
Warnings: 6
```

## 10. Expected Warning Output

Warnings are printed together with a successful run.

Example:

```text
QA review note generated.
Output: .tmp\qa_review_note_sample_output.md
Warnings: 6
- artifact_missing: Governance artifact is missing: review_result.json
- artifact_missing: Governance artifact is missing: review/review_result.json
- artifact_missing: Governance artifact is missing: review_result.md
- artifact_missing: Governance artifact is missing: review/review_result.md
- artifact_missing: Governance artifact is missing: git_diff.patch
- git_diff_missing: git_diff.patch was not found. Artifact scope and coverage remain unknown.
```

Interpretation:

* Artifact absence alone is usually a warning.
* Missing artifacts are still surfaced in the note.
* Warning items should remain visible in Human PM Attention and Escalation Points.

## 11. Expected Error Output

The following are errors:

* `--input` directory does not exist
* A JSON artifact cannot be parsed
* The output file already exists
* Forbidden content is detected
* Raw prompt / raw response / system prompt / secret / token / `.env` contamination is suspected

Expected stderr format:

```text
QA review note generation failed.
Errors: <count>
- <error_code>: <message>
```

Important points:

* On error, the output file is not created.
* On error, the CLI returns exit code `1`.
* Forbidden content is an error, not a warning.

## 12. Missing Artifact Handling

* Missing artifacts are usually warnings.
* Missing artifacts are shown in `Source Artifacts`.
* If `test_result.txt` is missing, test evidence remains missing / unknown.
* If `git_diff.patch` is missing, artifact scope and coverage remain unknown.
* If `human_summary.md` is missing, summary consistency remains unknown.
* Missing `review_result.json` or `review_result.md` can still be a warning if Human PM finalization has not happened yet.

## 13. Unknown / Warning / Error Policy

* Unknown must not be rounded down to low risk.
* Unknown items should rise into Human PM Attention and Escalation Points.
* Coverage unknown is a Human PM review target.
* Warnings stay visible in successful runs.
* Parse failures and forbidden content stop generation as errors.
* QA pass and test pass do not erase unknown or warning items.

## 14. Forbidden Content Policy

The generator treats the following as error-level content:

* raw prompt
* raw response
* system prompt
* secret
* token
* `.env`

Policy:

* Do not store raw prompt / raw response / system prompt / secret / token / `.env`.
* If suspicious content is found, the generator stops without writing output.
* Safety boundary takes priority over convenience.

## 15. Human PM Review Points

Human PM should review at least the following:

* What the QA status is.
* Whether test evidence is sufficient.
* Whether coverage is unknown.
* Whether scope is being over-assumed when `git_diff.patch` is missing.
* Whether `human_summary.md` is semantically trustworthy enough.
* Whether policy remains `requires_human_review`.
* Whether approval remains `not_requested`.
* Whether the QA decision candidate is being confused with approval.

These boundary statements must remain true:

* QA pass is not approval.
* Test pass is not approval.
* QA decision candidate is not Formal Approval.
* Human PM final authority remains required.
* Human PM may adopt, revise, defer, or reject the candidate.

## 16. Relationship with PM Review Briefing

* `qa_review_note.md` can be used as an input candidate for PM review briefing.
* It organizes QA findings, unknown items, warnings, and escalation points first.
* It does not directly replace PM review briefing.
* Human PM remains the final decision maker.

Connection image:

```text
qa_review_note.md
  -> organize QA status / risk / escalation / Human PM attention
  -> feed PM review briefing
  -> Human PM makes the final decision
```

## 17. What This Generator Does Not Do

This generator does not:

* Generate Formal Approval
* Finalize `review_result`
* Generate `next_cline_prompt.md` or `next_cline_prompt_draft.md`
* Directly generate PM review briefing
* Launch an External Executor
* Auto-submit anything to Cline or similar tools
* Create commits / push / merge / PRs
* Call real APIs or LLMs
* Perform Azure / SaaS / DB / production operations

## 18. Troubleshooting

* `.venv\Scripts\python.exe` is missing
  * Stop there. Do not use system Python.
* `QA review note generation failed.`
  * Check the error count and error codes.
* `input_dir does not exist`
  * Recheck the `--input` path.
* `json_parse_failed`
  * Fix the broken JSON before rerunning.
* `output_already_exists`
  * The current CLI does not overwrite output. Remove the file or use a different path.
* Forbidden content detected
  * Remove raw prompt / raw response / system prompt / secret / token / `.env`-like content.
* Many warnings remain
  * The note can still be generated, but Human PM review remains active.

## 19. Acceptance Checklist

* The CLI command can generate `qa_review_note.md`.
* Success output includes `QA review note generated.`.
* Warning count is displayed.
* Warning cases still use exit code `0`.
* Error cases do not create the output file.
* Missing artifacts are visible as warnings.
* Unknown is not treated as low risk.
* `qa_review_note.md` is clearly not Formal Approval.
* Human PM final authority remains required.
* The PM review briefing connection is understandable.

## 20. Next Step

* Human PM reads the generated `qa_review_note.md`.
* QA findings can be carried into PM review briefing if needed.
* Human PM decides whether to adopt, revise, defer, or reject the candidate.
* Follow-up candidates include Sprint 14 Task 3.7: QA AI role completion assessment, or Sprint 14 Task 4: Policy AI review note design.
