# PM Briefing Generator Integration Design

## 1. Purpose

* This document defines the future integration design for extending `governance/pm_review_briefing_generator.py` so that it can read AI note artifacts and generate an integrated `pm_review_briefing.md` for Human PM.
* The PM review briefing generatorはHuman PM向けの統合ビューを生成する。
* The future integrated generator should be able to read `qa_review_note.md`, `policy_review_note.md`, and `artifact_summary.md` as input candidates.
* PM briefing does not replace `qa_review_note.md`, `policy_review_note.md`, or `artifact_summary.md`.
* PM briefing does not replace Human PM final judgment.
* PM briefing generated is not approval.
* PM briefing integrated view is not approval.
* Summary generated is not approval.
* Artifact summary is not Formal Approval.
* QA pass is not approval.
* Policy pass is not approval.
* QA / Policy decision candidates are not Formal Approval.
* External Executor completed is not approval.
* Review ok is not approval.
* Next prompt readiness is not approval.
* Human PM final authority remains required.
* This task is design only and does not change implementation behavior.

## 2. Design Scope

```text
This task defines the future integration design of PM review briefing generator only.
```

今回の設計対象:

* `governance/pm_review_briefing_generator.py` のAI note統合拡張案
* 統合版 `pm_review_briefing.md` の生成設計
* 入力候補としての `qa_review_note.md`
* 入力候補としての `policy_review_note.md`
* 入力候補としての `artifact_summary.md`
* 欠落時・unknown時・矛盾時の表示方針
* Human PM Attention集約方針
* Source Artifact Traceability出力方針

今回のTaskで行わないこと:

* 実装しない。
* CLIを変更しない。
* テストを追加しない。
* schemaを追加しない。
* examplesを追加しない。
* runsを追加しない。
* sample artifactを追加しない。
* PM briefing templateを実際には変更しない。
* generatorの既存挙動を変更しない。

## 3. Non-goals

* PM review briefing generator implementation change in this task.
* QA review note generator implementation change.
* Policy review note generator implementation change.
* Summary artifact generator implementation change.
* CLI addition or CLI behavior change in this task.
* tests addition or modification.
* schema addition.
* examples addition or modification.
* runs addition or modification.
* sample artifact file addition.
* `approval.json` generation or update.
* finalized `review_result` confirmation or update.
* `next_cline_prompt.md` / `next_cline_prompt_draft.md` generation.
* approval automation.
* External Executor automatic control.
* External Executor automatic submission.
* real API / LLM calls.
* Azure / SaaS / DB / production operations.
* commit / push / merge / PR creation.

明記:

* integration設計は承認自動化ではない。
* integration設計はExternal Executorの自動制御ではない。
* integration設計は実API / LLM呼び出しではない。
* integration設計はAzure / SaaS / DB / 本番操作ではない。
* integration設計はcommit / push / merge / PR作成ではない。

## 4. Relationship to AI Notes and PM Briefing Connection Design

* `docs/governance/83_ai_notes_pm_briefing_connection_design.md` defines the connection model, responsibility boundaries, status normalization, contradiction handling, and Human PM review flow direction.
* This document narrows that connection design into a future generator-integration design for `governance/pm_review_briefing_generator.py`.
* The relationship is:

```text
83_ai_notes_pm_briefing_connection_design.md = connection / boundary / integration surface design
86_pm_briefing_generator_integration_design.md = future generator-side loading / validation / rendering integration design
```

* This document preserves the prior boundary that PM briefing is an integration surface, not an approval executor.
* This document does not weaken Human PM authority.

## 5. Relationship to Integration Template and Manual Sample

* `docs/governance/84_pm_briefing_ai_note_integration_template_design.md` defines the future integrated `pm_review_briefing.md` display structure.
* `docs/governance/85_pm_briefing_ai_note_integration_manual_sample.md` shows the Human PM-facing appearance of that integrated view.
* This document explains how a future generator would load artifacts and populate those sections safely.
* The relationship is:

```text
84_pm_briefing_ai_note_integration_template_design.md = target integrated markdown structure
85_pm_briefing_ai_note_integration_manual_sample.md = Human PM-facing sample expectation
86_pm_briefing_generator_integration_design.md = future generator-side loading / validation / builder design
```

* This task does not change the template or regenerate the manual sample.

## 6. Existing PM Review Briefing Generator Baseline

既存 `governance/pm_review_briefing_generator.py` のbaselineは以下である。

* 現在の役割:
  * Governance outputsを読み、Human PM向けの `pm_review_briefing.md` draftを生成する最小utility。
  * Human PM reviewのための判断材料を整理する。
* 現在の入力artifact候補:
  * required JSON: `runtime.json`, `evidence.json`, `ai_artifact.json`, `qa_result.json`, `policy_decision.json`, `approval.json`
  * required text: `audit_event.jsonl`, `human_summary.md`
  * optional: `review/review_result_template.md`, `review/review_result.json`, `review/review_result.md`, `review/next_cline_prompt_draft.md`
* 現在の出力artifact:
  * `pm_review_briefing.md`
* 現在のCLI:

```powershell
& .venv\Scripts\python.exe -m governance.pm_review_briefing_generator --input <governance_output_dir> --output <pm_review_briefing.md>
```

* current success / warning / error behavior:
  * required artifact missing or unreadable JSON: error
  * forbidden content detected: error
  * review result missing: warning
  * next prompt draft missing: warning
  * unknown status extraction: warning
* existing output non-overwrite policy:
  * output fileが存在する場合は上書きせずerrorにする。
* existing Human PM boundary:
  * `Briefing status: ready_for_human_review`
  * Human PM final authority is preserved.
  * Formal Approval is not generated.
  * `approval.json` is not generated or updated.
  * next prompt is not generated.
  * PM Assistant AI does not replace Human PM.

将来統合に向けた差分設計としては、既存baselineを壊さずにAI note読取と統合section追加を行う方向を採る。

## 7. Integration Responsibility

将来のPM briefing generator integrationの責務:

できること:

* 既存Governance artifactを読む。
* `qa_review_note.md` を読む。
* `policy_review_note.md` を読む。
* `artifact_summary.md` を読む。
* AI Note Integration Summaryを生成する。
* QA Review Note Summaryを生成する。
* Policy Review Note Summaryを生成する。
* Artifact Summary Highlightsを生成する。
* Missing / Unknown Evidenceを集約する。
* Cross-note Conflict Summaryを生成する。
* Risk Summaryを生成する。
* Human PM Attention Aggregatedを生成する。
* Recommended Review Orderを出力する。
* Next Prompt Readinessを表示する。
* Source Artifact Traceabilityを表示する。

できないこと:

* QA判断を上書きする。
* Policy判断を上書きする。
* Summary AI出力をapprovalに変換する。
* Formal Approvalを生成する。
* `approval.json` を生成・更新する。
* finalized `review_result` を確定する。
* `next_cline_prompt.md` / `next_cline_prompt_draft.md` を生成する。
* External Executorを起動する。
* 実API / LLM呼び出しを行う。
* commit / push / merge / PR作成を行う。
* Azure / SaaS / DB / 本番操作を行う。

## 8. Input Directory

将来CLIでは、既存PM briefing generatorと同じく、`--input` にGovernance artifactの格納ディレクトリを指定する設計とする。

想定CLI:

```powershell
& .venv\Scripts\python.exe -m governance.pm_review_briefing_generator --input <governance_output_dir> --output <pm_review_briefing.md>
```

方針:

* 既存CLI名を変えない。
* 既存の `--input` / `--output` を維持する。
* 将来optionとして `--include-ai-notes` のような拡張候補はあり得るが、今回の推奨は「既定で存在するAI noteを読む」方針である。
* input directoryが存在しない場合はerrorにする。
* silent fallbackはしない。

## 9. Input Artifacts

将来の入力候補は以下とする。

### 9.1 Existing Governance JSON candidates

* `runtime.json`
* `evidence.json`
* `ai_artifact.json`
* `qa_result.json`
* `policy_decision.json`
* `approval.json`
* `review_result.json`
* `review/review_result.json`

### 9.2 Existing Text / Markdown candidates

* `audit_event.jsonl`
* `human_summary.md`
* `review_result.md`
* `review/review_result.md`
* `git_diff.patch`
* `test_result.txt`
* `next_cline_prompt.md`
* `next_cline_prompt_draft.md`

### 9.3 New AI note candidates

* `qa_review_note.md`
* `policy_review_note.md`
* `artifact_summary.md`

注意:

* `qa_review_note.md` / `policy_review_note.md` / `artifact_summary.md` は存在する場合に統合表示する。
* 欠落しても即errorにしない。
* 欠落はPM briefingの Missing / Unknown Evidence と Human PM Attention に表示する。
* `next_cline_prompt.md` / `next_cline_prompt_draft.md` は存在する場合にreadiness表示するだけで、PM briefing generator自身が生成しない。
* `approval.json` はHuman PM controlled artifactであり、PM briefing generatorは生成・更新しない。

## 10. Output Artifact

出力artifactは既存と同じ以下とする。

* `pm_review_briefing.md`

将来の統合版PM briefingは、以下のsectionを含む候補として整理する。

* `# PM Review Briefing`
* `## Header`
* `## 1. Executive Summary`
* `## 2. Task / Run Context`
* `## 3. AI Note Integration Summary`
* `## 4. Change / Scope Summary`
* `## 5. QA Review Note Summary`
* `## 6. Policy Review Note Summary`
* `## 7. Artifact Summary Highlights`
* `## 8. Missing / Unknown Evidence`
* `## 9. Cross-note Conflict Summary`
* `## 10. Risk Summary`
* `## 11. Human PM Attention Aggregated`
* `## 12. Recommended Review Order`
* `## 13. Next Prompt Readiness`
* `## 14. Source Artifact Traceability`
* `## 15. Final Boundary Reminder`

上書き方針:

* 既存output fileがある場合は、既存generatorと同じく上書きせずerrorにする方針を維持する。

## 11. CLI Compatibility

CLI compatibility方針は以下である。

* 既存CLIを壊さない。
* 既存の `--input` / `--output` を維持する。
* AI noteがない既存runでも生成できる。
* AI noteがある場合は統合sectionに反映する。
* missing AI noteはwarningとして表示し、可能な範囲で生成継続する。
* error時はoutput fileを作らない。
* success時はoutput fileを作る。
* stdout / stderrの既存形式と互換性を保つ。

想定CLI:

```powershell
& .venv\Scripts\python.exe -m governance.pm_review_briefing_generator --input <governance_output_dir> --output <pm_review_briefing.md>
```

成功時:

* exit code `0`
* `PM review briefing generated.`
* `Output: <path>`
* `Warnings: <count>`

失敗時:

* exit code `1`
* `PM review briefing generation failed.`
* `Errors: <count>`

## 12. Loading Strategy

将来のloading方針:

* JSON artifactはUTF-8で読み込み、JSON parseする。
* Text / Markdown artifactはUTF-8で読み込む。
* Windows / PowerShell環境でも文字化けしにくいよう、ファイル入出力はUTF-8を前提にする。
* `review/review_result.json` と `review_result.json` のような互換パスを扱えるようにする。
* `review/review_result.md` と `review_result.md` も同様に扱う。
* AI noteはMarkdownとして読み、必要なstatus / candidate / summaryを抽出する。
* AI noteがmissingの場合は `present=False`, `status=missing` または `unknown` として扱う。
* 同種artifactが複数存在する場合は、優先順位か両方表示の方針を明示する。

推奨:

* review_result系は両方表示し、矛盾時はwarningまたはerrorにする。
* AI note本文から抽出できる範囲だけを使い、根拠のない補完をしない。
* raw prompt / raw response / system prompt / secret / token / `.env` は保存しない。

## 13. Validation Strategy

将来のvalidation方針:

* input directory missing: error
* output file already exists: error
* JSON parse failure: error
* forbidden content detected: error
* AI note missing only: warning
* key evidence missing:
  * `qa_review_note.md` missing: warning / QA note unknown
  * `policy_review_note.md` missing: warning / Policy note unknown
  * `artifact_summary.md` missing: warning / artifact summary unknown
  * `git_diff.patch` missing: scope unknown warning
  * `test_result.txt` missing: QA evidence unknown warning
  * `approval.json` missing: approval status unknown warning
* `next_cline_prompt.md` missing: issueではない可能性があるがnext prompt readiness unknownとして表示
* artifact間矛盾: warningまたはerror
* Human PM final authority不明: escalation
* unknownをlow riskに丸めない

解釈:

* missing alone should usually not stop generation.
* unreadable or unsafe evidence should stop generation.
* contradictions should remain visible instead of silently normalized away.

## 14. Forbidden Content Handling

入力artifact本文に以下が含まれる場合は、errorとして生成を停止する設計とする。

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

補足:

* 生成される `pm_review_briefing.md` の説明文で「raw prompt / raw response」という一般概念を扱うことは許容する。
* 検知対象は入力artifact本文とする。
* available artifacts上の検査であり、完全なsecret非存在保証ではない。
* forbidden content検知時はoutput fileを作らない。

## 15. Missing / Unknown Evidence Handling

以下を明記する。

* AI note欠落のみでは停止しない。
* 欠落は warning / missing / unknown として Human PMに見せる。
* unknownをlow riskに丸めない。
* `qa_review_note.md` missingはQA Review Note Summaryをunknownにする。
* `policy_review_note.md` missingはPolicy Review Note Summaryをunknownにする。
* `artifact_summary.md` missingはArtifact Summary Highlightsをunknownにする。
* `git_diff.patch` missingはChange / Scope Summaryをunknownに寄せる。
* `test_result.txt` missingはQA evidenceをunknownに寄せる。
* `approval.json` missingはapproval status unknownとしてHuman PM Attentionに出す。
* `next_cline_prompt.md` missingは問題とは限らないがNext Prompt Readinessに表示する。
* missing / unknown evidenceはHuman PM AttentionとRisk Summaryに反映する。

## 16. AI Note Integration Builder

将来実装するbuilderは以下を整理できる設計とする。

* QA noteの存在・status・candidate・main finding・risk
* Policy noteの存在・status・candidate・main finding・risk
* Artifact summaryの存在・status・main finding・risk
* PM briefing自身のstatus
* 各noteがapproval artifactではないこと
* 各noteがPM briefingに置き換えられないこと
* Human PM attention

Markdown表の列候補:

* AI note / artifact
* Producing role
* Present
* Status
* Candidate
* Main finding
* Risk
* Human PM attention

## 17. QA Review Note Summary Builder

将来のbuilderは少なくとも以下を整理する。

* QA note presence
* QA status
* QA decision candidate
* Test result summary
* Scope / consistency concerns
* Open QA issues
* QA risk
* Source artifacts
* Human PM attention

必須boundary:

* QA pass is not approval.
* QA decision candidate is not Formal Approval.
* PM briefing does not replace QA review note.

## 18. Policy Review Note Summary Builder

将来のbuilderは少なくとも以下を整理する。

* Policy note presence
* Policy status
* Policy decision candidate
* Prohibited operation review
* Approval boundary concern
* Secret / sensitive content concern
* Infrastructure / SaaS / DB / production operation concern
* Commit / push / merge / PR concern
* Open policy issues
* Policy risk
* Source artifacts
* Human PM attention

必須boundary:

* Policy pass is not approval.
* Policy decision candidate is not Formal Approval.
* PM briefing does not replace Policy review note.

## 19. Artifact Summary Highlights Builder

将来のbuilderは少なくとも以下を整理する。

* Artifact summary presence
* Artifact inventory status
* Change / scope summary highlight
* Missing / unknown evidence highlight
* Risk and attention highlight
* Source artifacts status
* Human PM attention

必須boundary:

* Artifact summary is not Formal Approval.
* Summary generated is not approval.
* PM briefing does not replace artifact_summary.md.

## 20. Cross-note Conflict Detector

以下のような矛盾・注意関係を検知・表示できる設計とする。

* QA result passed but QA note reports unresolved issue
* Policy decision ok but Policy note reports approval boundary concern
* Artifact summary reports missing evidence but PM briefing says ready
* git_diff.patch indicates implementation change but human_summary says docs-only
* approval.json says approved but Human PM review evidence missing
* next prompt exists but policy status is blocked
* External Executor completed but tests missing
* QA note missing but PM briefing claims QA passed without source
* Policy needs_human_review while QA passed

方針:

* 矛盾は隠さない。
* 矛盾を低リスク側に丸めない。
* Human PM Attentionに上げる。
* AIは矛盾を自動解決しない。
* Formal Approvalに関わる矛盾はHuman PM review required。
* QA passedとPolicy needs_human_reviewは必ずしも矛盾ではなく、役割差として説明できる。

## 21. Risk Summary Builder

以下のrisk categoryを扱う。

* `qa_risk`
* `policy_risk`
* `artifact_summary_risk`
* `pm_briefing_risk`
* `scope_uncertainty_risk`
* `approval_boundary_risk`
* `external_executor_boundary_risk`
* `missing_evidence_risk`
* `contradiction_risk`
* `next_prompt_risk`
* `human_pm_attention_risk`

risk level:

* `low`
* `medium`
* `high`
* `unknown`

ルール:

* unknownをlowに丸めない。
* Policy blockedはhigh。
* Policy needs_human_reviewはmedium以上。
* QA failedはhighまたはmedium。
* QA unknownはunknownまたはmedium。
* Missing key AI noteはunknownまたはmedium。
* Missing git diffはscope_uncertainty_risk unknown。
* Missing test resultはqa_risk unknown。
* Approval boundary ambiguityはmedium以上。
* Formal Approval / approval.jsonの矛盾はhighまたはmedium。
* External Executor completed onlyはapprovalではないためmedium以上の確認対象になり得る。
* Next prompt exists while policy blockedならhighまたはmedium。
* Dangerous operation indicationはhigh。

## 22. Human PM Attention Aggregator

最低限、以下を出力できる設計とする。

* Confirm that PM briefing is not Formal Approval.
* Confirm that PM briefing generated is not approval.
* Confirm that PM briefing integrated view is not approval.
* Confirm that Summary generated is not approval.
* Confirm that Artifact summary is not Formal Approval.
* Confirm that External Executor completed is not approval.
* Confirm that QA pass is not approval.
* Confirm that Policy pass is not approval.
* Confirm that QA / Policy decision candidates are not Formal Approval.
* Review QA review note before relying on quality conclusions.
* Review Policy review note before relying on policy conclusions.
* Review artifact_summary.md before relying on artifact completeness.
* Review missing / unknown evidence.
* Review cross-note conflicts.
* Decide whether to proceed to the next task.
* Decide whether a next prompt should be drafted, revised, deferred, or rejected.

## 23. Source Artifact Traceability Renderer

Source Artifact Traceabilityには、Human PMが根拠に戻れるように、表でsourceを整理する設計とする。

列候補:

* Claim / section
* Source artifact
* Source role
* Present
* Confidence
* Notes

最低限、以下を含める。

* QA conclusion: `qa_review_note.md`, `qa_result.json`, `test_result.txt`
* Policy conclusion: `policy_review_note.md`, `policy_decision.json`
* Artifact completeness: `artifact_summary.md`
* Scope conclusion: `git_diff.patch`
* Approval boundary: `approval.json`, `policy_decision.json`, `policy_review_note.md`
* Missing / unknown: artifact inventory
* Next prompt readiness: `next_cline_prompt.md`, `next_cline_prompt_draft.md`

## 24. Next Prompt Readiness Builder

以下を表示できる設計とする。

* next prompt present?
* next prompt draft present?
* next prompt readiness status
* policy status impact
* QA status impact
* missing evidence impact
* Human PM decision required

方針:

* next prompt exists does not mean it should be used.
* next prompt missing is not necessarily a problem.
* next prompt readiness is not approval.
* Policy blocked or high risk should prevent automatic next prompt use.
* Policy needs_human_review should prevent automatic next prompt use.
* Human PM decides whether to draft, revise, defer, reject, or use next prompt.
* PM briefing generator does not generate next prompt.

## 25. Markdown Rendering Strategy

将来の統合版 `pm_review_briefing.md` は、Task 6.2 / 6.3と整合するように以下の構成候補を採る。

* `# PM Review Briefing`
* `## Header`
* `## 1. Executive Summary`
* `## 2. Task / Run Context`
* `## 3. AI Note Integration Summary`
* `## 4. Change / Scope Summary`
* `## 5. QA Review Note Summary`
* `## 6. Policy Review Note Summary`
* `## 7. Artifact Summary Highlights`
* `## 8. Missing / Unknown Evidence`
* `## 9. Cross-note Conflict Summary`
* `## 10. Risk Summary`
* `## 11. Human PM Attention Aggregated`
* `## 12. Recommended Review Order`
* `## 13. Next Prompt Readiness`
* `## 14. Source Artifact Traceability`
* `## 15. Final Boundary Reminder`

Headerには以下を含める設計とする。

* Run ID
* Task ID
* Generated by: `PM Assistant AI`
* Briefing status: `ready_for_human_review`
* Integrated notes
* Formal approval: `not_generated`
* Human PM final authority: `required`

禁止:

* `Briefing status: approved`
* `Formal approval: approved`
* `Human PM final authority: not_required`

## 26. Error / Warning Model

将来のvalidation issue構造は、少なくとも以下を持つ設計とする。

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
  * `ai_note_missing`
  * `qa_note_missing`
  * `policy_note_missing`
  * `artifact_summary_missing`
  * `git_diff_missing`
  * `test_result_missing`
  * `approval_status_unknown`
  * `next_prompt_readiness_unknown`
  * `contradictory_artifacts`
  * `cross_note_conflict`
  * `human_pm_boundary_unknown`
* message
* artifact
* evidence

方針:

* errorの場合は原則として生成停止。
* warningの場合は生成継続し、Human PMに見せる。

## 27. Proposed Public Functions

以下は将来実装する場合の関数案であり、今回は実装しない。

* `load_pm_briefing_inputs(input_dir: Path)`
* `load_ai_note_inputs(input_dir: Path)`
* `validate_pm_briefing_integration_inputs(artifacts)`
* `build_ai_note_integration_summary(artifacts)`
* `build_qa_review_note_summary(artifacts)`
* `build_policy_review_note_summary(artifacts)`
* `build_artifact_summary_highlights(artifacts)`
* `build_missing_unknown_evidence_summary(artifacts)`
* `detect_cross_note_conflicts(artifacts, summaries)`
* `build_integrated_risk_summary(artifacts, summaries, conflicts)`
* `build_human_pm_attention_aggregated(artifacts, summaries, conflicts)`
* `build_recommended_review_order(artifacts, summaries)`
* `build_next_prompt_readiness(artifacts, summaries)`
* `render_source_artifact_traceability(artifacts, summaries)`
* `render_integrated_pm_review_briefing(artifacts, summaries, warnings=None)`
* `generate_integrated_pm_review_briefing(input_dir: Path, output_path: Path)`
* `build_arg_parser()`
* `main(argv: list[str] | None = None) -> int`

## 28. Proposed Dataclasses

以下は将来実装する場合のdataclass案であり、今回は実装しない。

* `ArtifactRecord`
* `ValidationIssue`
* `ValidationResult`
* `AINoteIntegrationSummary`
* `QAReviewNoteSummary`
* `PolicyReviewNoteSummary`
* `ArtifactSummaryHighlights`
* `CrossNoteConflict`
* `CrossNoteConflictSummary`
* `IntegratedRiskSummary`
* `HumanPMAttentionAggregated`
* `RecommendedReviewOrder`
* `NextPromptReadiness`
* `SourceArtifactTraceability`
* `PMBriefingIntegrationGenerationResult`

追加候補:

* `IntegratedPMBriefingInputs`
* `BriefingSection`

## 29. Test Design Notes

今回はテストを追加しない。
ただし、将来実装時のテスト観点は以下とする。

### 29.1 正常系

* QA / Policy / Artifact Summary noteがある場合、統合sectionが出力される。
* `AI Note Integration Summary` が含まれる。
* `Human PM final authority: required` が含まれる。
* `Formal approval: not_generated` が含まれる。

### 29.2 Missing AI notes

* `qa_review_note.md` missingでQA note statusがunknownになる。
* `policy_review_note.md` missingでPolicy note statusがunknownになる。
* `artifact_summary.md` missingでArtifact Summary Highlightsがunknownになる。
* missingはwarningであり、即errorではない。

### 29.3 Approval boundary

* PM briefing generated is not approval.
* PM briefing integrated view is not approval.
* QA pass is not approval.
* Policy pass is not approval.
* decision candidate is not Formal Approval.
* approved header文字列が出ない。

### 29.4 Cross-note conflicts

* QA passed but Policy needs_human_reviewを役割差として扱う。
* Policy blocked and next prompt existsの場合はriskを上げる。
* git_diff.patchとhuman_summaryのscope矛盾を表示する。
* approval.jsonとpolicy noteの矛盾を表示する。

### 29.5 Next prompt readiness

* next prompt missingをnot_generated / unknownとして表示する。
* next prompt existsでもapproval扱いしない。
* policy blockedならreadinessをblockedに寄せる。

### 29.6 Error

* input directory missing
* output already exists
* JSON parse failure
* forbidden content detected

### 29.7 CLI compatibility

* 既存CLI形式でsuccess exit 0
* error時exit 1
* stdout / stderrが既存形式と互換

## 30. Migration / Compatibility Strategy

以下を整理する。

* 既存PM review briefing generatorのCLIを壊さない。
* 既存入力artifactだけでも従来相当のPM briefingを生成できる。
* AI noteが存在する場合に統合sectionを追加・強化する。
* AI noteが欠落してもwarningとして表示し、可能な範囲で生成継続する。
* 将来実装時は既存テストを維持し、新しい統合テストを追加する。
* 既存のPM briefing templateを破壊せず、integration templateとして段階的に拡張する。
* 大きな一括変更ではなく、最小差分で進める。

## 31. Safety Constraints

以下を必ず維持する。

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
* PM briefing generator integrationはQA / Policy / Summary noteを置き換えない。
* PM briefing generator integrationはHuman PM判断を代替しない。

## 32. Acceptance Criteria

この設計は以下を満たすとき受け入れ可能とする。

* `docs/governance/86_pm_briefing_generator_integration_design.md` が作成されている。
* PM briefing generator integrationの目的・スコープ・非目的が明確である。
* 既存PM review briefing generator baselineが整理されている。
* 入力artifact候補とAI note候補が整理されている。
* 出力artifact `pm_review_briefing.md` の統合構成が定義されている。
* CLI互換方針が定義されている。
* Loading / Validation / Forbidden Content / Missing Unknown の方針が整理されている。
* AI Note Integration / QA / Policy / Artifact Summary builderが整理されている。
* Cross-note Conflict / Risk / Human PM Attention / Source Traceability / Next Prompt Readinessが整理されている。
* Proposed public functionsとdataclassesが整理されている。
* 将来のテスト観点が整理されている。
* Migration / Compatibility Strategyが整理されている。
* PM briefing generatedはapprovalではないことが明記されている。
* PM briefing integrated viewはapprovalではないことが明記されている。
* Human PM final authorityが維持されている。
* 今回は実装しないことが明確である。
* READMEに最小限の参照が追加されている。
* 変更対象外のファイルが変更されていない。
* 関連テストと全体pytestが実行されている。

## 33. Recommended Next Step

Recommended next candidate:

* Sprint 14 Task 6.5: PM briefing generator integration最小実装

Reason:

* Sprint 14 Task 6で各AI noteとPM briefingの接続方針を整理した。
* Task 6.2で統合版PM briefing templateを定義した。
* Task 6.3でmanual sampleによりHuman PMからの見え方を確認した。
* 今回Task 6.4でPM briefing generator integration設計を行った。
* 次は最小実装に進み、PM briefing generatorがQA / Policy / Summary noteを実際に読み取れるようにするのが自然である。
