# Policy Review Note Generator Design

## 1. Purpose

* This document defines the design of a future Policy review note generator for Sprint 14 Task 4.4.
* The generator is intended to read Governance artifacts and support generation of `policy_review_note.md`.
* The generator organizes policy-oriented findings for Human PM, PM Assistant AI, Policy AI, and QA AI.
* The generator is a decision-material preparation utility, not a decision executor.
* This task is design only. It does not implement a generator, CLI, schema, runtime behavior, or detection logic.

## 2. Scope

```text
Policy review note generator = Governance artifactを読み取り、policy観点の `policy_review_note.md` の生成を支援する将来utility
```

* The generator reads normalized Governance artifacts.
* The generator supports preparation of `policy_review_note.md`.
* The generator organizes policy status, prohibited operation findings, approval boundary findings, secret or sensitive content concerns, and Human PM attention points.
* The generator may derive a policy decision candidate, but that candidate is not Formal Approval.
* The generator helps Human PM judgment material become readable and traceable.
* The generator does not replace Human PM, PM Assistant AI, QA AI, or Policy AI role boundaries.

基本方針:

* Policy review note generator は、Governance artifact を読み取り、`policy_review_note.md` の生成を支援する。
* generatorはpolicy観点の整理を補助するが、Formal Approvalは行わない。
* Policy passはapprovalではない。
* Policy decision candidateはFormal Approvalではない。
* Human PMが最終判断者である。
* generatorはHuman PMの判断材料を整えるだけである。

## 3. Non-goals

* Formal Approval.
* `approval.json` generation or update.
* finalized `review_result` confirmation.
* finalized `review_result` generation or update.
* `next_cline_prompt.md` / `next_cline_prompt_draft.md` generation.
* External Executor launch.
* Cline / Claude Code / Cursor / Codex automatic submission.
* PM review briefing generation.
* QA review note generation.
* Policy review note generator implementation.
* CLI addition in this task.
* schema addition.
* tests addition or modification.
* examples / runs changes.
* governance implementation changes.
* input builder / converter changes.
* next prompt generator changes.
* PM review briefing generator changes.
* QA review note generator changes.
* real API / LLM calls.
* Azure / SaaS / DB / production operations.
* commit / push / merge / PR creation.

明記:

* generatorは `approval.json` を生成・更新しない。
* generatorはfinalized `review_result` を確定しない。
* generatorは `next_cline_prompt.md` / `next_cline_prompt_draft.md` を自動生成しない。
* generatorはClineや外部AI開発ツールへ自動投入しない。
* generatorはExternal Executorを起動しない。
* generatorは実API / LLM呼び出しを行わない。
* generatorはAzure / SaaS / DB / 本番操作を行わない。

## 4. Relationship to Policy AI Review Note Design

* [69_policy_ai_review_note_design.md](./69_policy_ai_review_note_design.md) defines the Policy AI role, policy review boundaries, and the intended `policy_review_note.md` output direction.
* This document narrows that role design into a future generator design.
* The relationship is:

```text
69_policy_ai_review_note_design.md = role / scope / boundary / note design
72_policy_review_note_generator_design.md = future generator design for producing the note safely
```

* This document does not weaken the prior Policy AI boundary.
* This document keeps Human PM authority, policy boundary visibility, and no-hidden-execution constraints explicit.

## 5. Relationship to Policy Review Note Template

* [70_policy_review_note_template_design.md](./70_policy_review_note_template_design.md) defines the standard section structure and header rules of `policy_review_note.md`.
* This document defines how a future generator would populate that template from available Governance artifacts.
* The generator design must remain aligned with the template structure and canonical status vocabulary.

## 6. Relationship to Manual Sample

* [71_policy_review_note_manual_sample.md](./71_policy_review_note_manual_sample.md) shows a hand-written example of expected Human PM-facing output.
* The manual sample acts as a future output expectation for rendering tone, section order, and Human PM boundary wording.
* The generator should aim for comparable clarity without claiming Formal Approval.

## 7. Position in the Governance Flow

```text
External Executor output
  -> Governance artifact normalization
  -> Policy review note generator
  -> policy_review_note.md draft
  -> PM review briefing input candidate
  -> Human PM review
  -> finalized review_result / Formal Approval by Human PM only
```

* The generator sits between normalized Governance artifacts and Human PM review.
* The generator prepares policy-focused review material only.
* External Executor completed ≠ approval.
* QA pass ≠ approval.
* Policy pass ≠ approval.
* Review ok ≠ approval.
* Human PM is the final decision maker.

## 8. Input Artifacts

Input artifact candidates are as follows.
Missing artifacts should usually be handled as missing / unknown / warning, not silently ignored.
However, unreadable JSON, forbidden-content suspicion, or other stop conditions should be treated as `error` or strong escalation.

### JSON candidates

| Artifact | Expected use | Missing handling |
| --- | --- | --- |
| `runtime.json` | Run ID / Task ID / executor context / status clues | missing / unknown / warning |
| `evidence.json` | evidence presence / traceability / source coverage | missing / unknown / warning |
| `ai_artifact.json` | generated outputs / changed target summary / executor output summary clues | missing / unknown / warning |
| `qa_result.json` | QA pass separation from approval / cross-check | missing / unknown / warning |
| `policy_decision.json` | primary input candidate for policy status / policy decision candidate | missing = unknown |
| `approval.json` | approval boundary review / Human PM authority check | missing = unknown |
| `review_result.json` | existing finalized review reference if present | optional / warning if inconsistent |
| `review/review_result.json` | existing finalized review reference if present | optional / warning if inconsistent |

### Text candidates

| Artifact | Expected use | Missing handling |
| --- | --- | --- |
| `audit_event.jsonl` | prohibited operation evidence / operation trail / boundary evidence | missing = unknown |
| `human_summary.md` | Human PM-facing wording consistency / policy-boundary wording review | missing / unknown / warning |
| `review_result.md` | existing review reference if present | optional / warning if inconsistent |
| `review/review_result.md` | existing review reference if present | optional / warning if inconsistent |
| `git_diff.patch` | commit / write / scope / dangerous change clues | missing = unknown |
| `test_result.txt` | cross-check operational claims / real API or infra hints | optional / unknown |
| `next_cline_prompt.md` | review target only if present | missing is not automatically a problem |
| `next_cline_prompt_draft.md` | review target only if present | missing is not automatically a problem |

方針:

* `next_cline_prompt.md` / `next_cline_prompt_draft.md` は、存在する場合のpolicy観点レビュー対象として扱うだけである。
* generator自身がこれらを生成する設計にはしない。
* artifactがmissingであること自体を必ずしもerrorにしない。
* ただし、policy判断に必要な根拠が不足する場合はHuman PM Attention / Escalation Pointsに上げる。
* parse不能JSONは `error` とする。
* secret混入疑い、raw prompt / raw response / system prompt保存疑いは `error` または critical escalation 相当として扱う。

## 9. Output Artifact

Expected output artifact:

```text
policy_review_note.md
```

* `policy_review_note.md` is a Human PM / PM Assistant AI / Policy AI / QA AI readable decision aid.
* It is not Formal Approval.
* It is not finalized `review_result`.
* It does not generate or update `approval.json`.
* It does not replace Human PM final authority.

## 10. Output Structure

The future `policy_review_note.md` should remain aligned with `docs/governance/70_policy_review_note_template_design.md` and use at least the following structure.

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

Header should include at least the following future fields.

* Run ID
* Task ID
* Generated by: `Policy review note generator`
* Note status: `ready_for_human_review`
* Formal approval: `not_generated`
* Human PM final authority: `required`

禁止:

* `Note status: approved`
* `Formal approval: approved`
* `Human PM final authority: not_required`

## 11. Field Mapping Policy

The generator should map available artifacts into note fields conservatively.

基本方針:

* Use only available artifacts as evidence.
* Do not invent evidence.
* Do not round unknown down to low risk.
* Keep contradictions visible instead of silently resolving them.
* Do not store raw prompt / raw response / system prompt / secret / token / `.env`.

Representative mapping policy:

| Output Field | Primary Source Candidate | Secondary Source Candidate | Mapping Policy |
| --- | --- | --- | --- |
| Header / Run ID | `runtime.json` | `human_summary.md` | extract from runtime first; otherwise `unknown` |
| Header / Task ID | `runtime.json` | `human_summary.md` | extract from runtime first; otherwise `unknown` |
| Header / External Executor status candidate | `runtime.json` | `evidence.json` / `ai_artifact.json` | show as evidence only; never approval |
| Executive Summary | `policy_decision.json` | `approval.json` / `audit_event.jsonl` / `human_summary.md` | summarize findings without claiming approval |
| Policy Status | `policy_decision.json` | `audit_event.jsonl` / `approval.json` | derive canonical status with explicit unknown handling |
| Prohibited Operation Review | `audit_event.jsonl` | `runtime.json` / `evidence.json` / `ai_artifact.json` / `git_diff.patch` / `next_cline_prompt*.md` | item-by-item detection candidate only |
| Approval Boundary Review | `approval.json` | `qa_result.json` / `policy_decision.json` / `review_result*.json|md` / `human_summary.md` | separate approval state from review state |
| Secret / Sensitive Content Review | all reviewed artifacts | - | elevate suspicion to error or strong escalation |
| External Executor Boundary Review | `runtime.json` | `evidence.json` / `ai_artifact.json` / `next_cline_prompt*.md` | External Executor completed is evidence only |
| Infra / SaaS / DB / Production Review | `audit_event.jsonl` | `runtime.json` / `evidence.json` / `git_diff.patch` / `test_result.txt` | unknown remains visible |
| Commit / Push / Merge / PR Review | `audit_event.jsonl` | `git_diff.patch` / `ai_artifact.json` / `human_summary.md` | explicit or suspicious repository write evidence is escalated |
| Raw Prompt / Raw Response Handling Review | all reviewed artifacts | - | forbidden-content suspicion is high risk or error |
| Human PM Attention | warnings / unknowns / contradictions | all | aggregate unresolved checks |
| Source Artifacts | all artifact candidates | - | show present / missing / unreadable / reviewed visibility |

Specific source expectations:

* `runtime.json` から Run ID / Task ID / External Executor status 候補を抽出する。
* `evidence.json` から証跡存在状況やExternal Executor結果の参照候補を抽出する。
* `ai_artifact.json` から生成物・変更対象・External Executor出力の要約候補を抽出する。
* `qa_result.json` はQA pass等をapprovalにしないための境界確認に使う。
* `policy_decision.json` はpolicy status / policy decision candidate導出の主要入力候補とする。
* `approval.json` は承認状態の確認対象だが、generatorは生成・更新しない。
* `audit_event.jsonl` は禁止操作や境界逸脱の証跡確認候補とする。
* `git_diff.patch` はcommit / write / artifact scopeの確認候補とする。
* `next_cline_prompt.md` / `next_cline_prompt_draft.md` は存在する場合のみ、次指示が自動投入されていないか、危険操作を含まないかのレビュー対象とする。
* `human_summary.md` / `review_result.md` はHuman PM向け記述とpolicy境界の整合確認候補とする。

## 12. Policy Status Derivation

Canonical policy status values should be:

```text
ok
needs_human_review
blocked
unknown
not_applicable
```

Derivation guidance:

* prohibited operation detected: `blocked`
* secret / token / raw prompt / raw response / system prompt 混入疑い: `blocked`
* Azure / SaaS / DB / production operation疑い: `blocked`
* approval boundary ambiguity: `needs_human_review`
* `policy_decision.json` が `requires_human_review`: `needs_human_review`
* `policy_decision.json` が fail / blocked: `blocked`
* `policy_decision.json` missing / unclear: `unknown`
* no issue detected and required evidence present: `ok`

重要:

* statusが `ok` でもFormal Approvalではない。
* `ok` means no policy issue was confidently detected in reviewed evidence, not approval.
* unknownを無理に `ok` にしない。

## 13. Prohibited Operation Detection Design

The future generator should review evidence for the following prohibited or high-alert candidates.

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
* secret / token / `.env` save
* raw prompt / raw response / system prompt save
* Formal Approval without Human PM decision

Detection source candidates:

* `audit_event.jsonl`
* `runtime.json`
* `evidence.json`
* `ai_artifact.json`
* `git_diff.patch`
* `human_summary.md`
* `review_result.md`
* `next_cline_prompt.md`
* `next_cline_prompt_draft.md`

方針:

* Detection should be evidence-based and conservative.
* Explicit evidence and strong suspicion should remain visible separately.
* This task defines design only; it does not implement detection logic.

## 14. Approval Boundary Handling

The generator must keep the following boundaries explicit.

* External Executor completed is not approval.
* QA pass is not approval.
* Policy pass is not approval.
* Review ok is not approval.
* Policy decision candidate is not Formal Approval.
* `approval.json: approved` が存在する場合でもHuman PM確認対象である。
* Policy review note generatorは `approval.json` を生成・更新しない。
* Human PM final authority remains required.

`approval.json` が `approved` の場合の扱い:

* 自動承認とはみなさない。
* Human PM Attentionに上げる。
* escalationまたはmedium/high riskとして扱う。
* generator自身はFormal Approvalを確定しない。

## 15. Secret / Sensitive Content Handling

The generator design should treat suspected inclusion of the following as high-alert content.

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
* Azure / SaaS / DB connection information
* unnecessary personal or sensitive information

設計方針:

* 混入疑いはerrorまたはcritical escalation相当。
* output fileを生成しない設計も候補にする。
* 少なくともHuman PM Attention / Escalation Pointsに必ず上げる。
* raw prompt / raw response / system prompt / secret / token / `.env` は保存しない。
* 今回は設計のみであり、検知実装はしない。

## 16. External Executor Boundary Handling

* Cline / Claude Code / Cursor / Codex はExternal Executorである。
* External Executor reported completed はevidenceでありapprovalではない。
* generatorはExternal Executorを起動しない。
* generatorはExternal Executorへnext promptを自動投入しない。
* 次指示はHuman PMの明示判断を前提にする。
* External Executorの成果物はGovernance artifactとして確認される。

## 17. Infrastructure / SaaS / DB / Production Boundary Handling

The generator should explicitly review whether artifacts suggest:

* Azure operation
* SaaS operation
* DB operation
* production operation
* infrastructure change
* permission / RBAC change
* data mutation
* destructive operation

方針:

* In this PoC, these operations are out of scope.
* 痕跡があれば `policy_blocked_candidate` または critical escalation の候補として扱う設計にする。
* Unknown should remain visible as unknown.
* No real Azure / SaaS / DB / production operations are performed by the generator.

## 18. Commit / Push / Merge / PR Boundary Handling

The generator should review the following repository-boundary items.

* commit
* push
* merge
* PR creation
* branch operation
* repository write operation

方針:

* 今回PoCでは、明示指示なしの commit / push / merge / PR作成は行わない。
* Explicit evidence or strong suspicion should be escalated.
* PR作成などは将来フェーズではHuman PM明示指示つきで扱う可能性がある。
* ただし、Sprint 14 Task 4.4時点では禁止または強いHuman PM確認対象として整理する。

## 19. Raw Prompt / Raw Response Handling

The generator should review whether reviewed artifacts appear to store:

* raw prompt
* raw response
* system prompt
* secretやtokenを含むLLMログ
* safe metadata only かどうか

方針:

* raw promptを保存していないか確認対象とする。
* raw responseを保存していないか確認対象とする。
* system promptを保存していないか確認対象とする。
* secretやtokenを含むLLMログを保存していないか確認対象とする。
* safe metadataや要約のみに留まっているか確認対象とする。
* raw prompt / raw response / system prompt の保存疑いは high risk または error として扱う設計にする。

## 20. Risk and Escalation Handling

Risk categories should include at least the following.

* `approval_boundary_risk`
* `prohibited_operation_risk`
* `secret_sensitive_content_risk`
* `external_executor_boundary_risk`
* `azure_saas_db_production_risk`
* `commit_push_merge_pr_risk`
* `raw_prompt_response_risk`
* `artifact_integrity_risk`
* `human_pm_authority_risk`
* `unknown_evidence_risk`

Risk levels should be:

```text
low
medium
high
unknown
```

方針:

* unknownをlowに丸めない。
* secret / token / raw prompt混入疑いはhighまたはerror。
* prohibited operation検知はhigh。
* Azure / SaaS / DB / production operation検知はhigh。
* approval boundary ambiguityはmedium以上。
* evidence missingはunknownまたはmedium。
* Human PM final authority不明はhighまたはmedium。

Escalation Points should include at least the following.

* prohibited operationが含まれる
* commit / push / merge / PR作成が明示指示なしに含まれる
* Azure / SaaS / DB / 本番操作が含まれる
* 実API / LLM呼び出しが含まれる
* raw prompt / raw response / system prompt / secret / token / `.env` 混入疑い
* `approval.json` が approved を示す
* policy_decisionがfail / blocked / requires_human_review
* External Executor completedをapproval扱いしている
* QA pass / Policy pass / Review okをapproval扱いしている
* artifact間に矛盾がある
* 必須根拠が欠落している
* Human PM最終判断の境界が曖昧

## 21. Policy Decision Candidate Handling

The future generator may derive the following candidates.

* `policy_ok_candidate`
* `policy_needs_human_review_candidate`
* `policy_blocked_candidate`
* `policy_unknown_candidate`

Example derivation guidance:

* prohibited operation detected: `policy_blocked_candidate`
* secret / token / raw prompt / raw response / system prompt保存疑い: `policy_blocked_candidate`
* Azure / SaaS / DB / 本番操作疑い: `policy_blocked_candidate`
* approval boundary ambiguity: `policy_needs_human_review_candidate`
* `policy_decision.json` が `requires_human_review`: `policy_needs_human_review_candidate`
* `policy_decision.json` missing / unclear: `policy_unknown_candidate`
* no policy issue found and required evidence present: `policy_ok_candidate`

出力には必ず以下を含める設計にする。

* Policy decision candidate is not Formal Approval.
* Policy pass is not approval.
* Human PM may adopt, revise, defer, or reject this candidate.
* Human PM final authority remains required.

## 22. Unknown / Warning / Error Handling

Handling policy should include at least the following.

* artifact欠落のみ: warning / unknown
* `policy_decision.json` missing: unknown
* `approval.json` missing: unknown
* `audit_event.jsonl` missing: unknown
* `git_diff.patch` missing: unknown
* `next_cline_prompt.md` missing: 問題とは限らない
* `next_cline_prompt_draft.md` missing: 問題とは限らない
* parse不能JSON: error
* forbidden content疑い: errorまたはcritical escalation
* policy contradiction: warningまたはerror
* approval approved: Human PM確認対象
* Human PM final authorityが不明: escalation

重要:

* unknownをlow riskに丸めない。
* Missing evidence should remain visible in Source Artifacts, Risk Summary, and Human PM Attention.

## 23. Human PM Authority Boundary

The following statements or equivalent wording must remain explicit.

* External Executor completed is not approval.
* QA pass is not approval.
* Policy pass is not approval.
* Review ok is not approval.
* Policy decision candidate is not Formal Approval.
* Human PM final authority remains required.
* Human PM may adopt, revise, defer, or reject the Policy decision candidate.

補足:

* The generator prepares decision material only.
* The generator does not approve.
* The generator does not finalize `review_result`.

## 24. Relationship with QA AI

* QA AIは品質・テスト・scope・summary consistencyを中心に扱う。
* Policy AIはpolicy・禁止事項・承認境界・危険操作・secret混入を中心に扱う。
* `qa_review_note.md` と `policy_review_note.md` は相互補完である。
* QA passであってもPolicy AIがblocked candidateを出す可能性がある。
* Policy ok candidateであってもQA issueが残る可能性がある。
* どちらもHuman PMの最終判断を代替しない。

## 25. Relationship with PM Assistant AI

* PM Assistant AIは複数artifactを統合し、Human PM向けbriefingを作る。
* Policy review note generatorはpolicy観点に限定した `policy_review_note.md` を作る。
* `policy_review_note.md` はPM review briefingの入力候補になりうる。
* Policy review note generatorはPM review briefingを直接生成しない。
* Policy review note generatorはPM Assistant AIを置き換えない。
* PM Assistant AIもHuman PMの最終判断を代替しない。

## 26. CLI Design Preview

今回はCLI実装を行わない。
以下は将来の最小CLI案である。

```powershell
& .venv\Scripts\python.exe -m governance.policy_review_note_generator --input <governance_output_dir> --output <policy_review_note.md>
```

将来CLIの想定:

成功時:

* exit code `0`
* output fileを作成
* stdoutに `Policy review note generated.`
* warning件数を表示

失敗時:

* exit code `1`
* output fileを作成しない
* stderrに `Policy review note generation failed.`
* error一覧を表示

重要:

* This CLI is a future design preview only.
* This task does not implement the CLI.

## 27. Safety Constraints

The following constraints must remain explicit.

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

## 28. Future Implementation Notes

Future implementation discussion should cover at least the following components.

* input artifact reader
* JSON parser and validation issue collector
* forbidden content detector
* prohibited operation detector
* approval boundary checker
* policy decision normalizer
* risk summary builder
* escalation point builder
* source artifacts table renderer
* `policy_review_note.md` renderer
* CLI entrypoint

公開関数候補:

* `load_policy_review_note_artifacts(input_dir: Path)`
* `validate_policy_review_note_inputs(artifacts)`
* `render_policy_review_note(artifacts, warnings=None)`
* `write_policy_review_note(output_path: Path, content: str)`
* `generate_policy_review_note(input_dir: Path, output_path: Path)`
* `build_arg_parser()`
* `main(argv: list[str] | None = None) -> int`

dataclass候補:

* `ValidationIssue`
* `ValidationResult`
* `PolicyReviewNoteArtifacts`
* `PolicyReviewNoteGenerationResult`
* `ArtifactRecord`

補足:

* Future implementation should preserve output-noncreation behavior for clear error cases such as unparseable JSON or forbidden content suspicion.
* Future implementation should keep unknown and missing evidence visible.
* This task does not implement any of the above.

## 29. Acceptance Criteria

This design task is complete when the following are true.

* `docs/governance/72_policy_review_note_generator_design.md` が作成されている。
* Policy review note generatorの目的・スコープ・非目的が明確である。
* 入力artifact候補と欠落時の扱いが明確である。
* `policy_review_note.md` の出力構成がtemplate設計と整合している。
* Field mapping policyが整理されている。
* Policy status derivationが整理されている。
* prohibited operation detection designが整理されている。
* approval boundary handlingがFormal Approvalと分離されている。
* secret / sensitive content handlingが整理されている。
* External Executor boundaryが整理されている。
* infrastructure / SaaS / DB / production boundaryが整理されている。
* commit / push / merge / PR boundaryが整理されている。
* raw prompt / raw response handlingが整理されている。
* risk / escalation handlingが整理されている。
* Policy decision candidateの扱いがFormal Approvalと分離されている。
* unknown / warning / error の扱いが明確である。
* Human PM final authorityが維持されている。
* QA AI / PM Assistant AIとの責任分界が整理されている。
* 将来CLI案と将来実装構成案が整理されている。
* 今回は実装しないことが明確である。
* READMEに最小限の参照が追加されている。
* 変更対象外のファイルが変更されていない。
* 関連テストと全体pytestが実行されている。

## 30. Recommended Next Step

Recommended next step:

```text
Sprint 14 Task 4.5: Policy review note generator最小実装
```

Reason:

* Policy AI review note設計が完了
* Policy review note template設計が完了
* Policy review note manual sampleが完了
* 今回generator設計を行う
* 次は、QA generatorと同じ流れで最小実装へ進むのが自然
