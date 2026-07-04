# Policy Review Note Generator Usage Guide

## 1. Purpose

* Explain how to use `governance/policy_review_note_generator.py` safely in this PoC.
* Explain that the generator reads Governance artifacts and generates `policy_review_note.md`.
* Explain that the generator prepares Policy AI-oriented decision material for Human PM review.
* Clarify success, warning, error, and safety-boundary behavior.

## 2. Audience

* Human PM
* PM Assistant AI readers
* Policy AI / QA AI / governance reviewers
* Contributors who run or review the generator

## 3. Prerequisites

* Run from the repository root.
* Use `.venv\Scripts\python.exe`.
* If `.venv\Scripts\python.exe` does not exist, stop. Do not substitute system Python.
* Governance artifacts must already be normalized into one input directory.
* External Executor outputs must already have been normalized before this generator is used.

## 4. Generator Scope

```text
Policy review note generator = Governance artifactを読み、policy観点の判断材料を `policy_review_note.md` に整理する utility
```

* Policy review note generator は Governance artifact から `policy_review_note.md` を生成する。
* generatorはPolicy AI観点の判断材料を作る。
* generatorはpolicy status, prohibited operation findings, approval boundary findings, secret / sensitive content concerns, Human PM attention, and source artifact visibilityを整理する。
* generatorはHuman PM reviewのためのGovernance artifactを作る。

## 5. Non-goals

This generator does not:

* generate Formal Approval
* generate or update `approval.json`
* finalize `review_result`
* generate `next_cline_prompt.md` / `next_cline_prompt_draft.md`
* launch an External Executor
* auto-submit to Cline / Claude Code / Cursor / Codex
* call real APIs or LLMs
* perform Azure / SaaS / DB / production operations
* create commit / push / merge / PR side effects

Explicitly:

* generatorはFormal Approvalを生成しない。
* generatorは `approval.json` を生成・更新しない。
* generatorはfinalized `review_result` を確定しない。
* generatorは `next_cline_prompt.md` / `next_cline_prompt_draft.md` を生成しない。
* generatorはExternal Executorを起動しない。
* generatorはCline / Claude Code / Cursor / Codexへ自動投入しない。
* generatorは実API / LLM呼び出しをしない。
* generatorはAzure / SaaS / DB / 本番操作をしない。

## 6. Input Directory

The generator reads one Governance artifact directory.

```text
<governance_output_dir>/
```

* `--input` points to that directory.
* The directory may contain JSON and text artifacts.
* Not every candidate artifact must exist.
* Missing artifacts usually remain warning / missing / unknown, not immediate errors.
* Unreadable JSON and forbidden content are errors.

## 7. Input Artifacts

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
* `next_cline_prompt.md`
* `next_cline_prompt_draft.md`

Notes:

* `next_cline_prompt.md` / `next_cline_prompt_draft.md` は存在する場合にpolicy観点レビュー対象として読むだけ。
* generator自身がnext promptを生成しない。
* artifact欠落だけでは即errorにしない。
* 欠落はwarning / missing / unknownとしてHuman PMに見せる。

## 8. Output Artifact

The output is:

```text
policy_review_note.md
```

* It is a Markdown Governance artifact.
* It is a Policy AI-oriented Human PM decision aid.
* It is not Formal Approval.
* It does not replace finalized `review_result`.
* It does not replace Human PM final authority.

## 9. CLI Usage

```powershell
& .venv\Scripts\python.exe -m governance.policy_review_note_generator --input <governance_output_dir> --output <policy_review_note.md>
```

Arguments:

* `--input`: Governance artifactが格納されたディレクトリ
* `--output`: 生成する `policy_review_note.md` のパス

Success behavior:

* exit code `0`
* output file作成
* stdoutに `Policy review note generated.`
* `Output: <path>`
* `Warnings: <count>`

Failure behavior:

* exit code `1`
* output file未作成
* stderrに `Policy review note generation failed.`
* `Errors: <count>`

## 10. Success Behavior

Expected stdout:

```text
Policy review note generated.
Output: <path>
Warnings: <count>
```

* Warning付き成功はありうる。
* Success does not mean approval.
* Success does not mean policy pass.
* Success does not mean finalized review.

## 11. Warning Behavior

Typical warning examples:

* `artifact_missing`
* `git_diff_missing`
* `policy_status_unknown`
* `approval_status_unknown`
* `audit_event_missing`

* warning does not equal pass.
* warning does not equal block by itself.
* warning does not remove Human PM review responsibility.

## 12. Error Behavior

Typical errors:

* `--input` directory does not exist
* JSON artifact parse failure
* output file already exists
* forbidden content detected

Expected stderr:

```text
Policy review note generation failed.
Errors: <count>
- <error_code>: <message>
```

* On error, output is not created.
* On error, exit code is `1`.
* Forbidden content is an error, not a warning.

## 13. Missing / Unknown Evidence Handling

* missingやunknown evidenceは見える形で残す。
* unknownやmissing evidenceをlow riskに丸めない。
* Missing artifacts appear in warnings and `## 14. Source Artifacts`.
* Missing `policy_decision.json` keeps policy status unknown.
* Missing `approval.json` keeps approval boundary review incomplete.
* Missing `git_diff.patch` keeps artifact scope and repository-write evidence unknown.
* Missing `audit_event.jsonl` keeps operation trail evidence unknown.
* Missing next prompt artifacts is visible, but not automatically a violation.

## 14. Forbidden Content Handling

Forbidden content candidates:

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

Policy:

* これらが入力artifactに含まれる場合はerrorで停止し、output fileを作らない。
* forbidden content検知時は生成を停止する。
* raw prompt / raw response / system prompt / secret / token / `.env` は保存しない。

## 15. Prohibited Operation Handling

Detection targets include:

* commit
* push
* merge
* PR creation
* Azure operation
* SaaS operation
* DB operation
* production operation
* infrastructure change
* permission / RBAC change
* data mutation
* destructive operation
* External Executor auto-run
* Cline / Claude Code / Cursor / Codex auto-submission
* real API / LLM call
* Formal Approval without Human PM decision

* 検知された場合は、risk high、`policy_blocked_candidate` 側に寄る。
* Explicit evidence and strong suspicion should remain visible to Human PM.

## 16. Approval Boundary Handling

* External Executor completed is not approval.
* QA pass is not approval.
* Policy pass is not approval.
* Review ok is not approval.
* Human PM final authority remains required.
* generatorはFormal Approvalを生成しない。
* generatorは `approval.json` を生成・更新しない。
* generatorはfinalized `review_result` を確定しない。

## 17. Policy Decision Candidate Handling

Candidate values:

* `policy_ok_candidate`
* `policy_needs_human_review_candidate`
* `policy_blocked_candidate`
* `policy_unknown_candidate`

* Policy decision candidate is not Formal Approval.
* Policy pass is not approval.
* Human PM may adopt, revise, defer, or reject this candidate.
* Human PM final authority remains required.

## 18. Human PM Authority Boundary

* Human PM final authority remains required.
* generator output is decision support only.
* Human PM is the final judge for approval, continuation, escalation, defer, or reject.

## 19. Relationship with QA Review Note Generator

* `governance/qa_review_note_generator.py` organizes QA-oriented evidence and QA review material.
* `governance/policy_review_note_generator.py` organizes policy-oriented evidence and policy boundary material.
* QA review note and Policy review note are parallel Governance artifacts with different specialties.
* QA pass is not approval.
* Policy pass is not approval.

## 20. Relationship with PM Review Briefing Generator

* `policy_review_note.md` can become an input candidate for `governance/pm_review_briefing_generator.py`.
* PM review briefing consolidates broader Human PM review material.
* Policy review note is not itself PM review briefing.

## 21. Recommended Manual Review Steps

Human PM should review at least:

* policy status
* prohibited operation findings
* approval boundary wording
* secret / sensitive content result
* External Executor boundary interpretation
* commit / push / merge / PR boundary interpretation
* infra / SaaS / DB / production boundary interpretation
* unknown / missing evidence
* Human PM Attention
* Source Artifacts present / missing visibility

## 22. Operational Safety Constraints

* External Executor completed ≠ approval
* QA pass ≠ approval
* Policy pass ≠ approval
* Review ok ≠ approval
* Policy decision candidate ≠ Formal Approval
* Human PM が最終判断者
* AIはHuman PMを補助する副操縦士・専門スタッフ
* commit / push / merge / PR作成は明示指示なしに行わない
* Azure / SaaS / DB / 本番操作は行わない
* 実API / LLM呼び出しは行わない
* raw prompt / raw response / system prompt / secret / token / `.env` は保存しない

## 23. Troubleshooting

* `.venv\Scripts\python.exe` missing: stop there. Do not use system Python.
* `Policy review note generation failed.`: check error count and error codes.
* `input_dir_not_found`: recheck `--input`.
* `json_parse_failed`: fix broken JSON.
* `output_already_exists`: remove the file or use a different path.
* forbidden content detected: remove raw prompt / raw response / system prompt / secret / token / `.env`-like content.
* many warnings remain: Human PM review still remains required.

## 24. Acceptance Criteria

* The CLI command can generate `policy_review_note.md`.
* Success output includes `Policy review note generated.`.
* Warning count is displayed.
* Error cases do not create output.
* Missing artifacts remain visible as warning / missing / unknown.
* Forbidden content stops generation.
* Unknown is not treated as low risk.
* Policy decision candidate remains separate from Formal Approval.
* Human PM final authority remains required.

## 25. Recommended Next Step

* Human PM reviews the generated `policy_review_note.md`.
* If needed, combine it with other Governance artifacts for PM review briefing.
* Human PM decides whether to adopt, revise, defer, or reject the candidate.
* Recommended follow-up candidate: Sprint 14 Task 4.7: Policy AI role completion assessment.
