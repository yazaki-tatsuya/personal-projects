# Repository Reboot Task 0: Repository Inventory and Pilot Extraction Plan

## 1. Purpose and status

- Status: **Task 0 completed for Human PM review**
- Scope: **read-only inventory and extraction planning only**
- This task did **not** delete, move, rename, archive, copy, or modify existing repository assets.
- This task created only:
  - `reboot/repository_inventory_and_pilot_extraction_plan.md`
  - `reboot/pilot_minimum_manifest.yaml`

## 2. Executive conclusion

The current `ai-scrum-team` repository contains two substantially different asset families:

1. **Legacy runtime / orchestration PoC assets** centered on `agents/`, `orchestrator/`, `stores/`, `tools/`, `sample_app/`, and their supporting docs.
2. **Later governance-loop and Human PM support assets** centered on `governance/`, `schemas/governance/`, `examples/governance/`, `examples/external_executor/`, `runs/external_executor/`, and the Phase 1–4 design/usage documents in `docs/governance/`.

For the planned independent minimal repository `usable-agent-team-pilot`, the safest conclusion is:

- **Do not copy the legacy runtime wholesale.**
- **Do not copy the current governance utilities wholesale on day 1 either.**
- Start the new pilot repository as a **manual harness** with a small canonical doc set and five artifact templates.
- Treat nearly all current Python utilities as **EXTRACT_LATER** candidates, to be pulled only when the first real pilot proves the need.
- Treat the majority of historical docs as **ARCHIVE_ONLY**, while using selected documents as **DISTILL_NOW** sources for shorter canonical docs in the new repository.
- Keep `COPY_NOW` extremely small; in this assessment it is recommended to keep it **empty at Task 0**.

## 3. Safety boundary

This task preserved the following boundaries:

- No file deletion
- No file move / rename
- No archive directory creation
- No source copy into another location
- No new repository creation
- No `.gitignore` modification
- No code, test, schema, artifact, log, or existing doc edits
- No cache deletion
- No commit / push / merge / PR / branch / tag
- No network / SaaS / Azure / DB / production operation
- No External Executor start
- No real API / LLM invocation

## 4. Repository baseline metrics

### 4.1 Baseline repository state

- Baseline repository root: `C:/Git/Rainbow/ai-scrum-team`
- Baseline commit: `5a3385b docs: Sprint 15 Task 5 guarded coordination実装計画を追加`
- `.venv\Scripts\python.exe`: `True`
- `docs/governance/106_minimal_guarded_coordination_implementation_plan.md`: `True`
- Tracked working tree at start: **clean**
- Observed untracked files at start: allowed review diff files and backup zip files only

### 4.2 File counts

- Workspace total files excluding `.git/`: **6354**
- Git tracked files: **285**
- Tracked total bytes: **2,258,963**

### 4.3 Top-level tracked file counts

| Top-level path | Tracked files |
|---|---:|
| `(root)` | 5 |
| `agents` | 12 |
| `artifacts` | 1 |
| `config` | 4 |
| `docs` | 144 |
| `examples` | 26 |
| `governance` | 8 |
| `logs` | 1 |
| `orchestrator` | 5 |
| `runs` | 17 |
| `sample_app` | 2 |
| `schemas` | 13 |
| `stores` | 5 |
| `tests` | 32 |
| `tools` | 10 |

### 4.4 Top-level tracked sizes

| Top-level path | Bytes |
|---|---:|
| `(root)` | 28,952 |
| `agents` | 63,141 |
| `artifacts` | 2 |
| `config` | 1,941 |
| `docs` | 1,433,949 |
| `examples` | 42,345 |
| `governance` | 316,077 |
| `logs` | 2 |
| `orchestrator` | 21,884 |
| `runs` | 54,909 |
| `sample_app` | 494 |
| `schemas` | 21,466 |
| `stores` | 24,278 |
| `tests` | 229,119 |
| `tools` | 20,404 |

### 4.5 Language / extension summary

| Extension | Count |
|---|---:|
| `.py` | 73 |
| `.md` | 154 |
| `.json` | 41 |
| `.jsonl` | 4 |
| `.yaml` | 3 |
| `.txt` | 3 |
| `.patch` | 2 |
| `.ini` | 1 |
| `.example` | 1 |
| no extension | 3 |

### 4.6 Format-specific counts

- Python files: **73**
- Python lines: **16,912**
- Markdown files: **154**
- Markdown lines: **34,578**
- JSON files: **41**
- JSONL files: **4**
- YAML files: **3**
- Tests: **32**
- Schema files under `schemas/`: **13**
- Example files under `examples/`: **26**

## 5. Top-level responsibility map

| Path | Current responsibility | Current strategy relation | Dependencies / notes | New pilot need | Recommended classification | Reuse trigger |
|---|---|---|---|---|---|---|
| `agents/` | Legacy scratch AI runtime and agent wrappers | Pre-governance runtime PoC | depends on `config/llm_config.py`, runtime prompt behavior, legacy orchestrator flow | Not needed for manual pilot start | `ARCHIVE_ONLY` | Revisit only if pilot proves role runtime automation is needed beyond markdown/manual harness |
| `orchestrator/` | Legacy end-to-end workflow controller | Pre-governance orchestration path | imports agents, stores, tools | Not needed | `ARCHIVE_ONLY` | Only if pilot later needs executable orchestration instead of manual role handoff |
| `stores/` | Legacy artifact/log persistence and summaries | Supports legacy workflow | coupled to legacy task directories and summary flow | Not needed at pilot start | `ARCHIVE_ONLY` | Revisit if pilot needs file-writer helpers for structured run storage |
| `tools/` | Legacy support tools (approval, code modify, diff, test, policy) | Supports legacy workflow and sample app | coupled to task store / sample app / old flow | Not needed | `ARCHIVE_ONLY` | Revisit only if a specific helper is cheaper to extract than rewrite |
| `governance/` | Governance-loop and Human PM support generators | Most relevant reusable code family | mostly stdlib-only, artifact-bundle oriented, individually testable | Potentially useful, but not day-1 required | `EXTRACT_LATER` by module | Triggered when manual pilot repeatedly needs generated QA/Policy/Summary/PM outputs |
| `schemas/` | Base schemas + governance schemas | Supports governance structure validation | governance schemas paired with tests/examples; top-level older schemas also present | Not needed day 1 | `EXTRACT_LATER` for `schemas/governance/`; root schemas `ARCHIVE_ONLY` | Triggered when manual pilot needs machine validation or interchange stability |
| `examples/` | Mixed legacy examples and governance examples | Historical fixtures and converter samples | governance examples pair with tests; root legacy examples serve old runtime | Mixed | `EXTRACT_LATER` for governance samples, `ARCHIVE_ONLY` for legacy samples | Triggered when extracted module needs fixtures for tests or user examples |
| `tests/` | Mixed legacy runtime tests and governance utility tests | Regression evidence base | governance tests strongly pair with governance modules | Needed only as extraction pairings | Module-paired: governance tests `EXTRACT_LATER`, legacy tests `ARCHIVE_ONLY` | Triggered when extracting a paired module |
| `docs/` | Main historical documentation body | Dominant repository asset family | includes legacy runtime docs, governance phases, human PM review docs, phase 4 design docs | Distillation source only | Mostly `ARCHIVE_ONLY`, selected `DISTILL_NOW` | Triggered when authoring new canonical docs in pilot repo |
| `artifacts/` | Local generated run artifacts from legacy flow | Historical evidence only | ignored local tree except tracked `.gitkeep` | Do not seed pilot | `GENERATED_LOCAL_EXCLUDE` | None for initial pilot |
| `logs/` | Local generated logs | Historical evidence only | ignored local tree except tracked `.gitkeep` | Do not seed pilot | `GENERATED_LOCAL_EXCLUDE` | None for initial pilot |
| `runs/` | Governance/review run samples | Mixed sample/reference storage | includes tracked rehearsal samples useful for docs/tests | Pilot run directory exists in blueprint, but existing contents should not be copied blindly | `GENERATED_LOCAL_EXCLUDE` overall, with some tracked samples serving `DISTILL_NOW` / `EXTRACT_LATER` evidence | Triggered if a specific sample is needed as fixture during module extraction |
| `sample_app/` | Tiny local app used by legacy code-modification flow | Legacy workflow target only | referenced by code modifier and old workflow tests | Not needed | `ARCHIVE_ONLY` | Revisit only if a harmless demo target is explicitly desired |
| `config/` | Legacy runtime / LLM configs | Supports legacy and mock/LLM paths | `llm.yaml`, `config.yaml`, `llm_config.py` | Not needed for manual pilot | Mostly `ARCHIVE_ONLY` | Extract later only if runtime automation is reintroduced |
| `.env.example` | Legacy local environment template | Supports old runtime/LLM setup | tied to old setup guidance | Not needed on day 1 | `ARCHIVE_ONLY` | Recreate narrowly later only if a local env template is explicitly needed |
| `governance/__init__.py` | Legacy governance package initializer/export surface | Supports current package layout | should be regenerated per extraction if needed | Not needed | `ARCHIVE_ONLY` | Create a new minimal initializer only when a governance module is extracted |
| `schemas/*.json` | Root legacy schema contracts | Supports old runtime artifact contracts | separate from `schemas/governance/**` | Not needed | `ARCHIVE_ONLY` | Revisit only if an old runtime contract must be preserved |
| `examples/sample_*.json` | Root legacy runtime samples | Supports old work-item/task/approval/audit examples | separate from governance fixture family | Not needed | `ARCHIVE_ONLY` | Revisit only if legacy runtime docs must be replayed |
| `.gitignore` | Local/generated/cache boundary rules | Useful operational precedent | captures `.venv`, `.pytest_cache`, caches, env, temp | Concept useful, file not copy-worthy as-is | `DISTILL_NOW` | Use when drafting minimal pilot ignore policy |
| `README.md` | Legacy repo entry point | Historical entry path for old architecture | points to legacy runtime and long governance reading path | Do not reuse verbatim | `ARCHIVE_ONLY` | Distill concepts only when writing new README from scratch |
| `requirements.txt` | Current mixed dependency set | Repo-level convenience | contains `pytest`, `PyYAML`, `openai` | Not needed until extraction occurs | `ARCHIVE_ONLY` | Triggered when extracted Python utilities are approved |
| `pytest.ini` | Current repo pytest scope | Repo-level convenience | `pythonpath = .`, `testpaths = tests` | Not needed until extraction occurs | `ARCHIVE_ONLY` | Triggered when extracted Python utilities are approved |

## 6. Tracked / generated / cache separation

### 6.1 Tracked inventory as source of truth

The tracked inventory should remain the authoritative baseline for extraction planning.

- Tracked files: **285**
- Tracked top-level generated placeholders exist only as `.gitkeep`-style anchors in some directories (`artifacts`, `logs`, `runs`).

### 6.2 Generated / local workspace inventory

| Path / pattern | Files | Bytes | Separation result |
|---|---:|---:|---|
| `artifacts/` local generated contents | 268 | 565,586 | `GENERATED_LOCAL_EXCLUDE` |
| `logs/` local generated contents | 27 | 425,880 | `GENERATED_LOCAL_EXCLUDE` |
| `runs/` tracked review/sample contents | 17 | 54,909 | keep in legacy repo; do not seed new pilot by default |
| `.venv/` | 5,675 | 62,487,643 | local environment only; not cache; `GENERATED_LOCAL_EXCLUDE` |
| `.pytest_cache/` | 5 | 34,215 | cache only |
| `__pycache__/` | 2,811 files in 221 dirs | 28,920,455 | cache only |
| `.tmp/` | 8 | local temporary | generated local exclude |
| `*.zip` | 2 | backup/archive convenience | human/local only |
| `changes_*.diff` | 13 | review artifacts | human/local only |

### 6.3 Separation conclusion

- `tracked` / `generated local` / `cache` can be clearly separated.
- No evidence was found that generated local directories need to be copied into the new pilot repository.
- `DELETE_CACHE` is appropriate for caches in a later cleanup task, but not in Task 0.
- `.venv/` is treated as a **local environment**, not as deletable cache.
- Workspace local sub-metrics are observational and may overlap conceptually; for example, `.venv` can itself contain cache-like subdirectories. They should not be blindly summed as independent, non-overlapping asset classes.

## 7. Legacy runtime assessment

### Scope assessed

- `agents/`
- `orchestrator/`
- `stores/`
- `tools/`
- `sample_app/`
- supporting legacy docs in root `docs/`

### Assessment

- The legacy runtime is a coherent historical PoC, not a minimal starting point for the new pilot.
- It encodes an older assumption set: internal orchestration, agent-specific runtime, mock/sample execution, sample-app mutation, and tightly coupled task storage.
- This architecture is **heavier than the current pilot budget allows**.
- It conflicts with the desired pilot constraint of **Human PM + Planner + Builder + Reviewer** with **one execution path** and **zero legacy runtime imports allowed**.

### Conclusion

- Legacy runtime family should remain in the legacy repository as **`ARCHIVE_ONLY`**.
- Reuse should happen only by deliberate, later, narrow extraction if a very specific helper becomes justified.

## 8. Governance utilities assessment

### Overall assessment

The governance utilities are the strongest extraction candidates in the repository, but still **not recommended for immediate copy into the new pilot repo at Task 0**.

Reasons:

- They assume a governance artifact bundle that the new pilot does not yet need on day 1.
- They are individually testable and mostly stdlib-based, which makes them good **later extractions**.
- They represent a second-layer optimization after the manual pilot flow is proven.

### Module-by-module assessment

| Module | Primary responsibility | Direct dependency | Matching test | Needed in current pilot? | Later extraction trigger | Standalone extractability | Recommended classification |
|---|---|---|---|---|---|---|---|
| `governance/external_executor_converter.py` | Convert stored external executor input files into governance outputs | stdlib; operationally expects 6 input files and sample semantics | `tests/test_external_executor_converter.py`, `tests/test_external_executor_converter_cli.py`, `tests/test_external_executor_converter_semantic_consistency.py`, `tests/test_external_executor_import_samples.py` | No for manual pilot day 1 | When pilot begins importing real external executor result bundles | High, but should extract with tests and sample fixtures | `EXTRACT_LATER` |
| `governance/external_executor_input_builder.py` | Draft 6 input files for converter ingress | stdlib; request object and text inputs | `tests/test_external_executor_input_builder.py` | No | When pilot repeatedly creates the same ingress bundle by hand | High | `EXTRACT_LATER` |
| `governance/next_prompt_generator.py` | Generate next Cline prompt draft from finalized review result | stdlib; review_result contract semantics | `tests/test_next_prompt_generator.py`, `tests/test_next_prompt_generator_cli.py` | Not for initial pilot if role prompts are written manually | When Human PM wants deterministic next-task prompt drafting from review artifacts | High | `EXTRACT_LATER` |
| `governance/pm_review_briefing_generator.py` | Generate PM briefing from governance artifact set | stdlib; governance artifact bundle expectations | `tests/test_pm_review_briefing_generator.py`, `tests/test_pm_review_briefing_generator_cli.py` | Not for initial pilot | When Human PM wants integrated briefing from specialist outputs | High | `EXTRACT_LATER` |
| `governance/qa_review_note_generator.py` | Generate QA review note from governance artifacts | stdlib; governance artifact bundle expectations | `tests/test_qa_review_note_generator.py`, `tests/test_qa_review_note_generator_cli.py` | Not for initial pilot | When reviewer artifacts become repetitive enough to automate | High | `EXTRACT_LATER` |
| `governance/policy_review_note_generator.py` | Generate policy/boundary review note from governance artifacts | stdlib; governance artifact bundle expectations | `tests/test_policy_review_note_generator.py`, `tests/test_policy_review_note_generator_cli.py` | Not for initial pilot | When policy review wording needs stable repeatability | High | `EXTRACT_LATER` |
| `governance/artifact_summary_generator.py` | Generate aggregate summary over governance artifacts and AI notes | stdlib; governance artifact bundle expectations | `tests/test_artifact_summary_generator.py`, `tests/test_artifact_summary_generator_cli.py` | Not for initial pilot | When Human PM needs automated integrated summary after manual specialist notes exist | High | `EXTRACT_LATER` |

### Practical recommendation

Use these as a **menu of optional accelerators**, not as mandatory starting infrastructure.

## 9. Schema / examples assessment

### `schemas/governance/`

- Contains 8 governance schemas plus README.
- Strong historical value and good structure for later validation.
- Not required for the first manual pilot if the team starts with markdown artifacts and human review.
- Recommended classification: **`EXTRACT_LATER`**.

### `schemas/*.json` (root legacy schemas)

- Includes legacy contracts such as `agent_output.schema.json`, `approval_log.schema.json`, `audit_log.schema.json`, and `task.schema.json`.
- These align to the older runtime contract family, not the new pilot’s initial five markdown-first artifacts.
- Recommended classification: **`ARCHIVE_ONLY`**.

### `examples/governance/`

- Contains example JSONs and a generated `external_executor_import/` sample bundle.
- Useful for tests, fixtures, and later documentation.
- Not needed in the day-1 pilot repo.
- Recommended classification: **mixed `EXTRACT_LATER` / `ARCHIVE_ONLY`**.

### `examples/external_executor/`

- Contains `minimal_cline_run/` source inputs for converter testing.
- Useful only if converter/input-builder extraction is approved.
- Recommended classification: **`EXTRACT_LATER`**.

### `examples/sample_*.json` (root legacy examples)

- Includes root legacy examples such as sample agent output, approval log, audit log, task, and work item.
- These are useful historical examples for the old runtime path, but should not seed the new pilot repository.
- Recommended classification: **`ARCHIVE_ONLY`**.

### Counterpoint to initial hypothesis

The initial hypothesis that `examples/governance/` might be `EXTRACT_LATER` or `ARCHIVE_ONLY` is validated. It should **not** be copied into the pilot by default.

## 10. Tests assessment

### Legacy runtime tests

Examples:

- `tests/test_workflow_sprint2.py`
- `tests/test_development_agent.py`
- `tests/test_orchestrator_agent.py`
- `tests/test_code_modifier.py`
- `tests/test_policy_checker.py`

Assessment:

- Valuable as legacy regression history.
- Tied to old runtime, sample app, or older repository behavior.
- Not needed in day-1 pilot.
- Recommended classification: **`ARCHIVE_ONLY`**.

### Governance utility tests

Paired extraction-quality tests exist for all seven required governance modules.

Assessment:

- These are precisely the tests that make later extraction feasible.
- They should move only together with the corresponding module and necessary fixtures.
- Recommended classification: **module-paired `EXTRACT_LATER`**.

### Baseline test result

Command executed before editing:

```powershell
& .venv\Scripts\python.exe -m pytest -q
```

Result:

```text
292 passed, 6 skipped in 12.99s
```

Interpretation:

- Current repository is green at Task 0 inventory time.
- No source changes were required.

## 11. Documentation cluster assessment

### Cluster A: Sprint 1–6 / legacy AI runtime docs

- Representative files: `docs/01_overview.md`, `docs/02_how_to_run.md`, `docs/03_module_map.md`, sprint 4–6 docs
- File range: root `docs/` excluding `docs/governance/`
- Canonical value: low for new pilot
- Historical value: high
- Pilot distillation value: low-to-medium only for the principle “Human approves, automation is bounded” and for examples of explicit non-goals
- Copy as-is?: no
- Recommended classification: **`ARCHIVE_ONLY`** with selective principle extraction into `DISTILL_NOW`

### Cluster B: Governance Phase 1

- Representative files: `docs/governance/23_phase1_mvp_definition_and_roadmap.md`, `24_phase1_converter_usage_guide.md`, `25`–`29`
- File range: `docs/governance/15`–`29`
- Canonical value: medium
- Historical value: high
- Pilot distillation value: high for boundaries around external executor results, Human PM judgment, and “not autonomy yet”
- Copy as-is?: no
- Recommended classification: **`DISTILL_NOW` source + `ARCHIVE_ONLY` storage**

### Cluster C: Governance Phase 2

- Representative files: `docs/governance/30`–`47`, especially `37`, `38`, `40`, `44`, `45`, `47`
- Canonical value: medium
- Historical value: high
- Pilot distillation value: high for review result → next prompt principles, stop/needs-fix boundaries, and Human PM checklist concepts
- Copy as-is?: no
- Recommended classification: **`DISTILL_NOW` source + `ARCHIVE_ONLY` storage**

### Cluster D: Governance Phase 2.5

- Representative files: `docs/governance/48`–`53`
- Canonical value: medium
- Historical value: medium-to-high
- Pilot distillation value: medium for ingress discipline and forbidden-content rules
- Copy as-is?: no
- Recommended classification: **`DISTILL_NOW` source for ingress rules, otherwise `ARCHIVE_ONLY`**

### Cluster E: Sprint 14 / Human PM support AI docs

- Representative files: `docs/governance/54_human_pm_assisted_ai_team_role_design.md`, `58`, `65`, `72`, `79`, `86`, `89`, `90`, `101`
- Canonical value: high
- Historical value: high
- Pilot distillation value: **very high** for Human PM authority, role model, integrated review flow, and boundary reminders
- Copy as-is?: no, too long and phase-specific
- Recommended classification: **`DISTILL_NOW` source + `ARCHIVE_ONLY` storage**

### Cluster F: Phase 4-A coordination design docs

- Representative files: `docs/governance/102`–`106`, plus `docs/governance/samples/sprint15_task4/*`
- Canonical value: medium for future architecture, low for day-1 pilot
- Historical value: very high
- Pilot distillation value: medium for handoff, explicit assignment, no hidden execution, Human PM checkpoints
- Copy as-is?: no
- Recommended classification: **`ARCHIVE_ONLY`**, with a few coordination principles used as `DISTILL_NOW` source if pilot later grows beyond 3 roles

### Cluster G: canonicalization / cleanup reports

- Representative files: `docs/governance/91`, `92`, `94`, `95`, `96`, `97`, `101`
- Canonical value: medium
- Historical value: medium
- Pilot distillation value: low-to-medium; useful for “keep docs canonical and avoid duplication” rule
- Copy as-is?: no
- Recommended classification: **mostly `ARCHIVE_ONLY`**, selected rule fragments as `DISTILL_NOW`

### Cluster H: hands-on / usage / sample / completion reports

- Representative files: `docs/governance/50`, `57`, `60`, `64`, `67`, `71`, `78`, `85`, `88`, `98`, `99`, `100`
- Canonical value: low for new repo
- Historical value: medium-to-high
- Pilot distillation value: low, except for lessons learned
- Copy as-is?: no
- Recommended classification: **`ARCHIVE_ONLY`**

## 12. Classification summary

### Recommended high-level classification

- `COPY_NOW`: **none recommended at Task 0**
- `DISTILL_NOW`: selected concepts from governance docs and `.gitignore`
- `EXTRACT_LATER`: specific governance utilities with paired tests and optional schemas/examples
- `ARCHIVE_ONLY`: legacy runtime, old docs, historical reports, root README, sample app, config, older tests
- `GENERATED_LOCAL_EXCLUDE`: artifacts/logs/local runs/temp/backups/review diffs for new pilot initialization
- `DELETE_CACHE`: `__pycache__`, `.pytest_cache` and similar regenerable caches only
- `HUMAN_REVIEW`: only a few decision points where startup strictness vs convenience is a product choice rather than a technical certainty

## 12.1 Classification precedence / overlap rule

Machine-readable precedence is defined in the manifest.

- Rule: **most specific match wins**
- Precedence order:
  1. `explicit_file`
  2. `narrow_glob`
  3. `broad_glob`
- Within the same precedence class, **longer literal prefix wins**
- Tie-breaker only when specificity is still equal: earlier manifest entry
- Conflict policy: **fail closed and require Human PM review**

Implications:

- Explicit file entries override broad globs.
- Narrow globs override broad globs.
- Within the same precedence class, a more specific literal pattern (for example, `tests/test_next_prompt_generator*.py`) overrides a broader one (for example, `tests/test_*.py`).
- Overlap is allowed only when precedence makes the result deterministic.
- Same-specificity conflicting matches should not be silently auto-resolved.

## 13. COPY_NOW candidates

### Recommendation: empty set

No existing file is recommended for direct carry-over into `usable-agent-team-pilot` at Task 0.

The source of truth for this recommendation is the manifest field:

```yaml
copy_now_candidates: []
```

Rationale:

- The new repository should be a **clean minimum**.
- Existing docs are too phase- and history-heavy.
- Existing code assumes more structure than the first pilot budget allows.
- Even useful files like `.gitignore`, schemas, templates, or run samples are better treated as **source material**, not direct copies.

If Human PM insists on at least one `COPY_NOW` candidate, the least risky future candidate would be a **narrowly rewritten** ignore policy, not the current `.gitignore` verbatim.

## 14. DISTILL_NOW source map

These should inform new short canonical docs in `usable-agent-team-pilot`, not be copied verbatim.

| Source | Distill target |
|---|---|
| `docs/governance/23_phase1_mvp_definition_and_roadmap.md` | `docs/vision.md`: pilot purpose, not autonomy, Human PM judgment goal |
| `docs/governance/47_phase2_late_completion_assessment.md` | `docs/pilot_runbook.md`: review result / next action discipline |
| `docs/governance/53_phase2_5_completion_assessment.md` | `docs/pilot_runbook.md`: ingress discipline, draft-first workflow |
| `docs/governance/54_human_pm_assisted_ai_team_role_design.md` | `docs/operating_model.md`: Human PM, Planner, Builder, Reviewer roles |
| `docs/governance/89_integrated_human_pm_review_flow_assessment.md` | `docs/operating_model.md`: integrated review entry point and traceability |
| `docs/governance/101_phase4_readiness_cleanup_report.md` | `PROJECT.md` and `docs/vision.md`: what is completed vs not automated, Human PM final authority |
| `docs/governance/102_multi_agent_coordination_design.md` | `docs/operating_model.md`: explicit handoff, artifact-first, no hidden execution, no automatic external execution |
| `.gitignore` | minimal ignore rules for local env, caches, temp, generated output |

Note:

- The future pilot repo blueprint includes a **new minimal `.gitignore`**.
- The current repo’s `.gitignore` remains a **`DISTILL_NOW` source**, not a `COPY_NOW` candidate.

### Core concepts to distill now

- Human PM final authority
- Explicit approval only
- QA / Policy / Review / Summary outputs are **not approval**
- Artifact-first collaboration
- Explicit handoff and explicit scope
- No raw prompt / raw response / secret storage
- No automatic external execution
- Unknown remains unknown
- Prefer canonical doc updates over accumulating completion docs

## 15. EXTRACT_LATER code-and-test pairs

| Module | Tests to extract together | Additional extraction notes |
|---|---|---|
| `governance/external_executor_converter.py` | `tests/test_external_executor_converter.py`, `tests/test_external_executor_converter_cli.py`, `tests/test_external_executor_converter_semantic_consistency.py`, `tests/test_external_executor_import_samples.py` | likely also needs `examples/external_executor/minimal_cline_run/`, `examples/governance/external_executor_import/`, and possibly `schemas/governance/` samples |
| `governance/external_executor_input_builder.py` | `tests/test_external_executor_input_builder.py` | self-contained; may later justify a very small utility package |
| `governance/next_prompt_generator.py` | `tests/test_next_prompt_generator.py`, `tests/test_next_prompt_generator_cli.py` | depends on finalized `review_result` contract; schema extraction optional but useful |
| `governance/pm_review_briefing_generator.py` | `tests/test_pm_review_briefing_generator.py`, `tests/test_pm_review_briefing_generator_cli.py` | extract only if specialist-note workflow becomes stable |
| `governance/qa_review_note_generator.py` | `tests/test_qa_review_note_generator.py`, `tests/test_qa_review_note_generator_cli.py` | extract when reviewer output becomes repetitive |
| `governance/policy_review_note_generator.py` | `tests/test_policy_review_note_generator.py`, `tests/test_policy_review_note_generator_cli.py` | extract when policy boundary review becomes repetitive |
| `governance/artifact_summary_generator.py` | `tests/test_artifact_summary_generator.py`, `tests/test_artifact_summary_generator_cli.py` | extract after QA/Policy/PM artifacts already exist |

## 16. ARCHIVE_ONLY scope

Recommended `ARCHIVE_ONLY` scope:

- `agents/**`
- `orchestrator/**`
- `stores/**`
- `tools/**`
- `sample_app/**`
- root `README.md`
- most root `docs/**`
- most `docs/governance/**` as historical design / usage / assessment archive
- root legacy schemas in `schemas/*.json`
- `config/**`
- `requirements.txt`
- `pytest.ini`
- `.env.example`
- `governance/__init__.py`
- `schemas/*.json` (root legacy schemas)
- `examples/sample_*.json`
- legacy runtime tests and sample-app-related tests

Interpretation:

- These remain valuable legacy/research assets.
- They should remain searchable in the legacy repo.
- They should not become the new pilot repository’s day-to-day context.

## 17. GENERATED_LOCAL_EXCLUDE scope

Recommended `GENERATED_LOCAL_EXCLUDE` scope for new pilot initialization:

- `artifacts/**`
- `logs/**`
- `runs/**`
- `.venv/**`
- local temporary outputs under `.tmp/**`
- historical local review diff files `changes_*.diff`
- backup zips `*.zip`
- local `.env`

Notes:

- The legacy repo may continue to retain these as evidence or local convenience.
- tracked rehearsal/sample contents under `runs/**` remain useful in the legacy repo, but are not copied by default into the new pilot.
- They should **not** be copied into the new active pilot repository by default.

## 18. DELETE_CACHE scope

Recommended future cleanup-only cache scope:

- `**/__pycache__/`
- `.pytest_cache/`

Important:

- `.venv/` is **not** in `DELETE_CACHE`; it is treated as a local environment.
- Task 0 did **not** delete any of these.

## 19. HUMAN_REVIEW items

| Item | Why Human PM review is needed | Recommendation |
|---|---|---|
| Whether to keep `COPY_NOW` empty | This is a product-startup strictness choice, not a purely technical one | Recommend **empty** `COPY_NOW` for Task 0 |
| Whether governance utilities should enter pilot before first real run | This changes pilot complexity and startup budget | Recommend **manual harness first**, utilities later |
| Whether `runs/` tracked rehearsal samples should seed the pilot | Useful for onboarding, but may pollute minimal context | Recommend **do not seed by default** |
| Whether the new pilot should adopt markdown-only artifacts initially or JSON+markdown from day 1 | Tradeoff between simplicity and structure | Recommend **markdown-first with optional later JSON extraction** |

## 20. New pilot design budget

```yaml
pilot_design_budget:
  human_pm: 1
  ai_roles:
    - Planner
    - Builder
    - Reviewer
  max_ai_roles: 3
  max_canonical_docs: 5
  max_role_prompt_files: 3
  max_artifact_types: 5
  max_execution_paths: 1
  legacy_runtime_imports_allowed: 0
  external_executor_auto_start: false
  automatic_approval: false
```

Assessment:

- Budget is appropriate.
- Current repo materially exceeds this budget.
- The new repo should enforce the budget explicitly rather than “start broad and trim later.”

## 21. New repository blueprint

Task 0 does **not** create this tree. Recommended blueprint:

```text
usable-agent-team-pilot/
├─ .gitignore
├─ README.md
├─ PROJECT.md
├─ docs/
│  ├─ vision.md
│  ├─ operating_model.md
│  └─ pilot_runbook.md
├─ roles/
│  ├─ planner.md
│  ├─ builder.md
│  └─ reviewer.md
├─ templates/
│  ├─ task_request.md
│  ├─ plan.md
│  ├─ builder_result.md
│  ├─ review_result.md
│  └─ human_pm_decision.md
└─ runs/
   └─ .gitkeep
```

No additional runtime, DB, UI, schema suite, or External Executor connector is justified at Task 0.

Notes:

- `.gitignore` is an **operational file**, not one of the five canonical docs.
- Its contents should be created in Task 1 for the new pilot and should minimally exclude local tool settings, cache, secret material, and generated run content.
- The current repo’s `.gitignore` is not copied verbatim.

## 22. Initial five artifact definitions

| Artifact | Purpose |
|---|---|
| `task_request` | Human PM states the target task, scope, constraints, and success condition |
| `plan` | Planner proposes approach, file scope, checks, and open risks |
| `builder_result` | Builder reports what was changed or produced, with evidence |
| `review_result` | Reviewer validates outcome, risks, pass/fail/needs-fix observations |
| `human_pm_decision` | Human PM records proceed / revise / stop / accept decision |

## 23. Documentation operating rule

The new pilot should explicitly adopt this operating rule:

```text
Task result
→ commit message / PR description / run record

New long-term canonical rule
→ update an existing canonical doc
```

Interpretation:

- Do **not** accumulate a new completion-summary markdown for every task.
- Preserve long-term rules in one of the five canonical docs.
- Keep run-by-run evidence in run records, not in canonical docs.

## 24. Pilot candidate comparison

### Candidate 1 — Generic code-change micro task in a small local repo

- Pilot candidate: Human PM + Planner + Builder + Reviewer execute one bounded code/doc change in a small safe repo
- Target artifact / repository: separate small local repository or future `usable-agent-team-pilot` self-hosted task
- Expected value: validate that the minimal team can complete one real request end-to-end with explicit checkpoints
- Planner work: scope task, name target files, propose checks
- Builder work: edit files or create small deliverable
- Reviewer work: verify diff/result against request and checks
- Human PM checkpoint: approve plan, approve final result, decide next step
- Success metric: one run completed in 30–90 minutes with clear artifacts and no authority confusion
- Risk: if target repo is too complex, the pilot budget will be blown immediately
- Recommended rank: **1**

### Candidate 2 — Documentation-only change with objective review criteria

- Pilot candidate: produce or revise a short canonical doc in a safe repository
- Target artifact / repository: markdown docs in a non-production repo
- Expected value: fastest path to exercise Planner/Builder/Reviewer artifacts with low operational risk
- Planner work: define target audience, outline, acceptance checks
- Builder work: write or revise the document
- Reviewer work: check completeness, clarity, and conformance to constraints
- Human PM checkpoint: accept or request revision
- Success metric: accepted document with explicit review notes and minimal overhead
- Risk: lower realism than code change, may under-test Builder capability
- Recommended rank: **2**

### Candidate 3 — Governance utility extraction rehearsal

- Pilot candidate: extract one governance utility and matching tests into a scratch repository after manual pilot rules are in place
- Target artifact / repository: new scratch repo containing one extracted module + tests
- Expected value: proves extraction discipline and minimal dependency control
- Planner work: define extraction scope and dependency list
- Builder work: copy selected module/tests, resolve imports, make them pass
- Reviewer work: verify no extra legacy runtime leaked in
- Human PM checkpoint: approve extraction scope and result
- Success metric: selected tests pass in isolated repo with small dependency set
- Risk: more engineering-heavy than the first pilot; not ideal as the very first run
- Recommended rank: **3**

## 25. Recommended first pilot

**Recommended first pilot: Candidate 1** — a generic bounded real task in a small safe repo, using the new manual harness.

Why:

- highest practical value signal
- preserves the minimal team concept
- validates real user experience instead of only planning artifacts
- avoids prematurely dragging in governance automation or the legacy runtime

If Human PM wants the lowest-risk first dry run, Candidate 2 is the fallback.

## 26. Risks and mitigations

| Risk | Mitigation |
|---|---|
| New pilot inherits too much old architecture | Keep `COPY_NOW` empty and enforce budget explicitly |
| Human PM gets overloaded by long legacy docs | Distill only selected principles into 3 docs + `PROJECT.md` |
| Governance utilities are imported too early | Require demonstrated repetition before extraction |
| “Helpful” schemas and fixtures bloat the new repo | Extract only when a concrete validator/test need is proven |
| Pilot artifacts proliferate into long-lived docs | Use run records for task outcomes and update canonical docs only for durable rules |
| Legacy context confuses new operators | Treat legacy repo as searchable archive, not active context base |

## 27. Human PM decisions required

1. Whether the new repository name should be `usable-agent-team-pilot`.
   - Recommendation: **yes**.
2. Which branch/tag name should later freeze the legacy repository.
   - Recommendation: decide in Task 1 or follow-on governance/release task, not Task 0.
3. Which first pilot target to run.
   - Recommendation: **Candidate 1**.
4. Whether to approve the empty `COPY_NOW` set.
   - Recommendation: **approve empty**.
5. Whether to approve the `DISTILL_NOW` source map.
   - Recommendation: **approve**.
6. Whether to begin with a manual harness.
   - Recommendation: **yes**.
7. Whether the first run timebox should be 30 / 60 / 90 minutes.
   - Recommendation: **60 minutes** as the default first real run.
8. How success metrics should be defined.
   - Recommendation: one completed run, explicit artifacts, reviewer-verifiable outcome, no authority confusion.
9. Whether physical deletion of generated artifacts in the legacy repo should be a separate task.
   - Recommendation: **yes, separate task**.
10. When Phase 4-B Task 1 should resume.
   - Recommendation: only after the pilot demonstrates that stronger coordination contracts are actually needed.

## 28. Repository Reboot Task 1 entry criteria

Task 1 should start only when all of the following are true:

1. Human PM approves the Task 0 inventory and classification.
2. Human PM approves repository name and manual-harness-first strategy.
3. Human PM approves the design budget unchanged or with explicit exceptions.
4. Human PM selects the first pilot candidate.
5. Human PM accepts that the new active repo will be created separately, not under this repo.
6. Human PM accepts `COPY_NOW` = empty or explicitly overrides it.
7. No unresolved A/B findings remain.
8. Task 1 scope is limited to creating the new minimal repo structure and canonical docs/templates only.

## 29. Validation findings

### A findings

None identified.

### B findings

- `F-B-001`: manifest coverage gaps for root legacy files — `resolved_in_task0_plan`
- `F-B-002`: overlapping glob classification precedence was implicit — `resolved_in_task0_plan`
- `F-B-003`: `.venv` was grouped with deletable cache — `resolved_in_task0_plan`
- `F-B-004`: new pilot blueprint omitted minimum `.gitignore` — `resolved_in_task0_plan`

### C findings

- If Human PM later wants stricter extraction economics, a follow-on inventory automation script could be created outside the repo and not committed.
- The repository contains rich historical documentation; later search/index support may help, but it is not required for Task 1.

**No unresolved A/B findings remain in Repository Reboot Task 0.**

## 30. Review conclusion

This repository should now be treated as:

- an actively useful **legacy / research archive**, and
- a **source of selected distillation and later extraction**, not the seed of the next active repo by wholesale reuse.

The recommended next move is **not** to restructure this repository. The recommended next move is to let Human PM approve this inventory, then build `usable-agent-team-pilot` as a **separate, minimal, manual-harness-first repository**.

---

## Acceptance Matrix

| ID | Invariant | Expected evidence | Result |
|---|---|---|---|
| AC-01 | 既存fileを削除していない | git diff / status | pass |
| AC-02 | 既存fileを移動していない | git diff / status | pass |
| AC-03 | READMEを変更していない | git diff | pass |
| AC-04 | 変更はreboot配下2ファイルだけ | git diff | pass |
| AC-05 | tracked / generated / cacheを分離 | inventory | pass |
| AC-06 | 全top-level pathを分類 | manifest coverage | pass |
| AC-07 | docsをcluster単位で分類 | inventory | pass |
| AC-08 | codeとmatching testを対で評価 | extraction map | pass |
| AC-09 | COPY_NOWが最小限 | manifest | pass |
| AC-10 | legacy runtimeを丸ごとcopyしない | manifest | pass |
| AC-11 | canonical docs budgetが5以下 | budget | pass |
| AC-12 | AI roleが3以下 | budget | pass |
| AC-13 | artifact typeが5以下 | budget | pass |
| AC-14 | new repoは別repository候補 | blueprint | pass |
| AC-15 | archive folderへ移動していない | git diff | pass |
| AC-16 | GENERATED_LOCALを新repoへ持ち込まない | manifest | pass |
| AC-17 | Human PM判断項目が明確 | decision list | pass |
| AC-18 | Task 1 entry criteriaがある | inventory | pass |
| AC-19 | baseline pytest結果を記録 | test result | pass |
| AC-20 | commit / push / branch / tag未実施 | report | pass |
| AC-21 | source commitのtracked fileにunmatched pathがない | coverage check | pass |
| AC-22 | 重複matchのclassification precedenceが明示されている | manifest / inventory | pass |
