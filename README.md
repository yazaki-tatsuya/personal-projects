# AI Scrum Team PoC

## 概要

このPoCは、AIスクラムチームの最小実行フローをローカル環境で検証するためのものです。Sprint 1では、Work Itemの読み込みから、タスク生成、モックAgentによる分析、Policy判定、人間承認、監査ログ保存、サマリ生成までをローカルファイルだけで完結させます。

Sprint 2時点では、approve 後のみローカルのサンプルコードを軽微修正し、[`git_diff.patch`](artifacts) と [`pr_draft.md`](artifacts) まで生成できる状態です。

## PM兼メンバー向けの読む順番

最短で全体を理解するには、以下の順で読むのがおすすめです。

1. [`docs/01_overview.md`](docs/01_overview.md)
2. [`docs/02_how_to_run.md`](docs/02_how_to_run.md)
3. [`docs/05_artifact_guide.md`](docs/05_artifact_guide.md)
4. [`docs/04_test_guide.md`](docs/04_test_guide.md)
5. [`docs/03_module_map.md`](docs/03_module_map.md)
6. [`orchestrator/workflow.py`](orchestrator/workflow.py)

関連ドキュメント:

- [`docs/01_overview.md`](docs/01_overview.md)
- [`docs/02_how_to_run.md`](docs/02_how_to_run.md)
- [`docs/03_module_map.md`](docs/03_module_map.md)
- [`docs/04_test_guide.md`](docs/04_test_guide.md)
- [`docs/05_artifact_guide.md`](docs/05_artifact_guide.md)
- [`docs/ai_scrum_team_overview.md`](docs/ai_scrum_team_overview.md): Sprint 1〜4を含むAI Scrum Team全体の現在位置と鳥瞰図
- [`docs/sprint4_runtime_architecture.md`](docs/sprint4_runtime_architecture.md): Sprint 4で追加したRuntime構成と境界線
- [`docs/sprint4_commit_summary.md`](docs/sprint4_commit_summary.md): Sprint 4 Patch 1〜5のコミット整理メモ
- 本物のLLM接続前チェックリストは [`docs/sprint4_2_llm_connection_readiness_checklist.md`](docs/sprint4_2_llm_connection_readiness_checklist.md) を参照してください。
- 実LLM接続前のローカル.env準備手順は [`docs/sprint5_local_env_setup.md`](docs/sprint5_local_env_setup.md) を参照してください。
- 手動LLMスモークテスト手順は [`docs/sprint5_manual_llm_smoke_test.md`](docs/sprint5_manual_llm_smoke_test.md) を参照してください。
- 手動LLMスモークテスト結果は [`docs/sprint5_manual_llm_smoke_test_result.md`](docs/sprint5_manual_llm_smoke_test_result.md) を参照してください。
- Orchestrator Agent経路の手動LLMスモークテスト手順は [`docs/sprint5_orchestrator_agent_manual_llm_smoke_test.md`](docs/sprint5_orchestrator_agent_manual_llm_smoke_test.md) を参照してください。
- OrchestratorAgent手動LLMスモークテスト結果は [`docs/sprint5_orchestrator_agent_manual_llm_smoke_test_result.md`](docs/sprint5_orchestrator_agent_manual_llm_smoke_test_result.md) を参照してください。
- Evidence表現変更後のOrchestratorAgent手動LLMスモークテスト結果は [`docs/sprint5_orchestrator_agent_manual_llm_smoke_test_result_after_evidence_update.md`](docs/sprint5_orchestrator_agent_manual_llm_smoke_test_result_after_evidence_update.md) を参照してください。
- workflow経路の手動LLMスモークテスト手順は [`docs/sprint5_workflow_manual_llm_smoke_test_guide.md`](docs/sprint5_workflow_manual_llm_smoke_test_guide.md) を参照してください。
- workflow経路の手動LLMスモークテスト結果は [`docs/sprint5_workflow_manual_llm_smoke_test_result.md`](docs/sprint5_workflow_manual_llm_smoke_test_result.md) を参照してください。
- TestRunner環境分離後のworkflow LLM smoke結果は [`docs/sprint5_patch5_4_workflow_llm_smoke_test_result_after_env_isolation.md`](docs/sprint5_patch5_4_workflow_llm_smoke_test_result_after_env_isolation.md) を参照してください。
- TestRunner実行時の環境変数分離設計は [`docs/sprint5_patch5_2_test_runner_env_isolation_design.md`](docs/sprint5_patch5_2_test_runner_env_isolation_design.md) を参照してください。
- Orchestrator LLM応答の変換設計は [`docs/sprint5_orchestrator_llm_output_mapping_design.md`](docs/sprint5_orchestrator_llm_output_mapping_design.md) を参照してください。
- Sprint 6 Development Agent LLM Output Mapping Designは [`docs/sprint6_development_agent_llm_output_mapping_design.md`](docs/sprint6_development_agent_llm_output_mapping_design.md) を参照してください。
- Sprint 6 Development Agent Manual LLM Smoke Test Guideは [`docs/sprint6_development_agent_manual_llm_smoke_test.md`](docs/sprint6_development_agent_manual_llm_smoke_test.md) を参照してください。
- Sprint 6 Workflow Development Agent Manual LLM Smoke Test Guideは [`docs/sprint6_workflow_development_agent_manual_llm_smoke_test.md`](docs/sprint6_workflow_development_agent_manual_llm_smoke_test.md) を参照してください。
- Sprint 6 Development Agent Manual LLM Smoke Test Resultは [`docs/sprint6_development_agent_manual_llm_smoke_test_result.md`](docs/sprint6_development_agent_manual_llm_smoke_test_result.md) を参照してください。
- Sprint 6 Task 2 Development Agent接続前Diff Planは [`docs/sprint6_task2_development_agent_connection_diff_plan.md`](docs/sprint6_task2_development_agent_connection_diff_plan.md) を参照してください。
- Sprint 5 Patch 4の最小実装タスク分解は [`docs/sprint5_patch4_minimum_implementation_task_breakdown.md`](docs/sprint5_patch4_minimum_implementation_task_breakdown.md) を参照してください。
- OrchestratorAgentへのMapper接続前の差分案は [`docs/sprint5_patch4_task2_orchestrator_connection_diff_plan.md`](docs/sprint5_patch4_task2_orchestrator_connection_diff_plan.md) を参照してください。
- Sprint 5 Patch 4の到達点整理は [`docs/sprint5_patch4_orchestrator_llm_mapping_summary.md`](docs/sprint5_patch4_orchestrator_llm_mapping_summary.md) を参照してください。
- Sprint 5 Patch 4のCompletion Summaryは [`docs/sprint5_patch4_completion_summary.md`](docs/sprint5_patch4_completion_summary.md) を参照してください。
- Sprint 5のCompletion Summaryは [`docs/sprint5_completion_summary.md`](docs/sprint5_completion_summary.md) を参照してください。
- Sprint 6.5 AI Development Governance Pivot Planning は [`docs/governance/`](docs/governance/) を参照してください。
- Sprint 7 Schema First は [`schemas/governance/`](schemas/governance/), [`examples/governance/`](examples/governance/), [`docs/governance/08_schema_first_design.md`](docs/governance/08_schema_first_design.md) を参照してください。
- `docs/governance/09_sprint7_completion_summary.md` - Sprint 7 Schema First の完了サマリ
- `docs/governance/10_existing_artifact_mapping.md` - 既存AIスクラムチーム成果物と新Governance Schemaの対応表
- `docs/governance/11_runtime_evidence_audit_mapping.md` - Runtime / Evidence / Audit Event への変換方針
- `docs/governance/12_human_summary_qa_policy_mapping.md` - Human Summary / QA / Policy Decision への対応方針
- `docs/governance/13_agent_freeze_adapter_strategy.md` - 既存Agent実装の凍結範囲と将来Adapter化方針
- `docs/governance/14_sprint8_completion_summary.md` - Sprint 8 Existing Asset Mapping / Migration Design の完了サマリ
- `docs/governance/15_sprint9_external_executor_input_sample_design.md` - Sprint 9 外部Executor取り込みPoCの最小入力サンプル設計
- `docs/governance/16_external_executor_mapping_strategy.md` - Sprint 9 外部Executor入力からGovernance出力への写像方針
- `docs/governance/17_external_executor_converter_implementation_plan.md` - Sprint 9 外部Executor取り込みPoCの変換ロジック最小実装計画
- `docs/governance/18_sprint9_completion_summary.md` - Sprint 9 外部Executor取り込みPoCの完了サマリ
- `docs/governance/19_sprint9_understanding_check.md` - Sprint 9完了後の理解確認用サマリ
- `docs/governance/20_sprint10_policy_approval_design.md` - Sprint 10 Policy Decision / Approval追加の設計方針
- `docs/governance/21_sprint10_policy_approval_output_review.md` - Sprint 10 Policy / Approval生成後の出力レビュー
- `docs/governance/22_sprint10_schema_validation_design.md` - Sprint 10 Governance出力schema validation設計
- `docs/governance/23_phase1_mvp_definition_and_roadmap.md` - Phase 1 MVP定義とロードマップ
- `docs/governance/24_phase1_converter_usage_guide.md` - Phase 1 converter実行手順と運用導線
- `docs/governance/25_sprint11_task1_real_cline_import_rehearsal.md` - Sprint 11 実Cline作業結果取り込みリハーサル
- `docs/governance/26_sprint11_governance_output_review_procedure.md` - Sprint 11 Governance出力レビュー手順
- `docs/governance/27_sprint11_next_cline_prompt_from_governance_review.md` - Sprint 11 Governanceレビュー結果から次Cline指示文を作る手順
- `docs/governance/28_phase1_mvp_operating_procedure.md` - Phase 1 MVP運用手順書
- `docs/governance/29_phase1_mvp_completion_assessment.md` - Phase 1 MVP完了判定
- `docs/governance/30_review_result_output_design.md` - review_result出力設計
- `docs/governance/31_review_result_manual_sample.md` - review_result手動サンプル
- `docs/governance/32_review_result_schema_design.md` - review_result schema設計

- `docs/governance/33_review_result_schema_implementation_review.md` - review_result schema実装レビュー
- `docs/governance/34_review_result_converter_output_plan.md` - review_result converter出力追加計画
- `docs/governance/35_review_result_template_specification.md` - review_result template仕様
- `docs/governance/36_include_review_template_usage_guide.md` - --include-review-template 利用ガイド
- `docs/governance/37_review_result_finalization_and_next_prompt_connection.md` - review_result確定支援と次Cline指示文接続
- `docs/governance/38_next_cline_prompt_specification.md` - next_cline_prompt.md仕様設計
- `docs/governance/39_next_cline_prompt_manual_sample.md` - next_cline_prompt.md手動サンプル
- `docs/governance/40_needs_fix_stop_next_prompt_policy.md` - needs_fix / stop パターンのnext prompt方針
- `docs/governance/41_needs_fix_stop_next_cline_prompt_manual_samples.md` - needs_fix / stop next_cline_prompt手動サンプル
- `docs/governance/42_next_prompt_three_pattern_review.md` - next prompt 3パターン比較と生成支援前レビュー
- `docs/governance/43_review_result_to_next_prompt_generation_plan.md` - review_resultからnext prompt生成支援の計画
- `docs/governance/44_next_prompt_generator_detailed_design.md` - next prompt生成支援の詳細設計
- `docs/governance/45_next_prompt_generator_usage_guide.md` - next prompt generator CLI利用ガイド
- `docs/governance/46_next_prompt_run_artifact_integration_decision.md` - next prompt draftの実run手順への組込み判断
- `docs/governance/47_phase2_late_completion_assessment.md` - Phase 2後半 completion assessment
- `docs/governance/48_external_executor_input_creation_support_design.md` - External Executor入力6ファイル作成支援の設計
- `docs/governance/49_external_executor_input_builder_detailed_design.md` - External Executor入力6ファイル作成支援utilityの詳細設計
- `docs/governance/50_external_executor_input_builder_sample_run.md` - External Executor入力6ファイル作成支援utilityのsample run
- `docs/governance/51_external_executor_input_builder_usage_guide.md` - External Executor入力6ファイル作成支援utilityの利用ガイド
- `docs/governance/52_input_builder_to_converter_connection_guide.md` - input builderとconverter実行手順の接続ガイド
- `docs/governance/53_phase2_5_completion_assessment.md` - Phase 2.5 / Sprint 13 の完了評価
- `docs/governance/54_human_pm_assisted_ai_team_role_design.md` - Human PM補助型AIチームの役割設計
- `docs/governance/55_pm_assistant_ai_review_briefing_design.md` - PM補助AIのreview briefing設計
- `docs/governance/56_pm_review_briefing_template_design.md` - PM review briefing template設計
- `docs/governance/57_pm_review_briefing_manual_sample.md` - PM review briefing manual sample
- `docs/governance/58_pm_review_briefing_generator_design.md` - PM review briefing generator設計
- `docs/governance/59_pm_review_briefing_generator_usage_guide.md` - PM review briefing generator CLI usage guide
- `docs/governance/60_pm_review_briefing_sample_output_review.md` - PM review briefing sample output review
- `docs/governance/61_pm_assistant_ai_role_completion_assessment.md` - PM補助AIロール完了評価
- `docs/governance/62_qa_ai_review_note_design.md` - QA AI review note設計
- `docs/governance/63_qa_review_note_template_design.md` - QA review note template設計
- `docs/governance/64_qa_review_note_manual_sample.md` - QA review note manual sample
- `docs/governance/65_qa_review_note_generator_design.md` - QA review note generator設計
- `docs/governance/66_qa_review_note_generator_usage_guide.md` - QA review note generator usage guide
- `docs/governance/67_qa_review_note_sample_output_review.md` - QA review note sample output review
- `docs/governance/68_qa_ai_role_completion_assessment.md` - QA AI role completion assessment
- `docs/governance/69_policy_ai_review_note_design.md` - Policy AI review note設計
- `docs/governance/70_policy_review_note_template_design.md` - Policy review note template設計
- `docs/governance/71_policy_review_note_manual_sample.md` - Policy review note manual sample
- `docs/governance/72_policy_review_note_generator_design.md` - Policy review note generator設計
- `docs/governance/65_qa_review_note_generator_design_ja.md` - QA review note generator design Japanese guide
- `docs/governance/66_qa_review_note_generator_usage_guide_ja.md` - QA review note generator usage guide Japanese guide
- `docs/governance/67_qa_review_note_sample_output_review_ja.md` - QA review note sample output review Japanese guide
- `docs/governance/68_qa_ai_role_completion_assessment_ja.md` - QA AI role completion assessment Japanese guide
- `docs/governance/69_policy_ai_review_note_design_ja.md` - Policy AI review note design Japanese guide
- `docs/governance/70_policy_review_note_template_design_ja.md` - Policy review note template design Japanese guide
- `docs/governance/71_policy_review_note_manual_sample_ja.md` - Policy review note manual sample Japanese guide
- `docs/governance/72_policy_review_note_generator_design_ja.md` - Policy review note generator design Japanese guide
- `docs/governance/91_docs_65_plus_localization_and_link_audit.md` - Docs 65+ localization and link audit
- `docs/governance/92_docs_65_plus_link_normalization_report.md` - Docs 65+ link normalization report
- `docs/governance/94_docs_canonicalization_plan.md` - Docs canonicalization plan
- `docs/governance/73_policy_review_note_generator_usage_guide.md` - Policy review note generator利用ガイド

Docs canonicalization will migrate Japanese content into the existing `.md` files and remove duplicate `_ja.md` files in phased waves.

- `docs/governance/74_policy_review_note_sample_output_review.md` - Policy review note sample output review
- `docs/governance/75_policy_ai_role_completion_assessment.md` - Policy AI role completion assessment
- `docs/governance/76_summary_ai_artifact_summary_design.md` - Summary AI artifact summary設計
- `docs/governance/77_summary_artifact_template_design.md` - Summary artifact template設計
- `docs/governance/78_summary_artifact_manual_sample.md` - Summary artifact manual sample
- `docs/governance/79_summary_artifact_generator_design.md` - Summary artifact generator設計
- `docs/governance/80_artifact_summary_generator_usage_guide.md` - Artifact summary generator利用ガイド
- `docs/governance/81_artifact_summary_sample_output_review.md` - Artifact summary sample output review
- `docs/governance/82_summary_ai_role_completion_assessment.md` - Summary AI role completion assessment
- `docs/governance/73_policy_review_note_generator_usage_guide_ja.md` - Policy review note generator usage guide Japanese guide
- `docs/governance/74_policy_review_note_sample_output_review_ja.md` - Policy review note sample output review Japanese guide
- `docs/governance/75_policy_ai_role_completion_assessment_ja.md` - Policy AI role completion assessment Japanese guide
- `docs/governance/76_summary_ai_artifact_summary_design_ja.md` - Summary AI artifact summary design Japanese guide
- `docs/governance/77_summary_artifact_template_design_ja.md` - Summary artifact template design Japanese guide
- `docs/governance/78_summary_artifact_manual_sample_ja.md` - Summary artifact manual sample Japanese guide
- `docs/governance/79_summary_artifact_generator_design_ja.md` - Summary artifact generator design Japanese guide
- `docs/governance/80_artifact_summary_generator_usage_guide_ja.md` - Artifact summary generator usage guide Japanese guide
- `docs/governance/81_artifact_summary_sample_output_review_ja.md` - Artifact summary sample output review Japanese guide
- `docs/governance/82_summary_ai_role_completion_assessment_ja.md` - Summary AI role completion assessment Japanese guide
- `docs/governance/83_ai_notes_pm_briefing_connection_design.md` - AI notes and PM briefing connection設計
- `docs/governance/84_pm_briefing_ai_note_integration_template_design.md` - PM briefing AI note integration template設計
- `docs/governance/85_pm_briefing_ai_note_integration_manual_sample.md` - PM briefing AI note integration manual sample
- `docs/governance/86_pm_briefing_generator_integration_design.md` - PM briefing generator integration設計
- `docs/governance/87_pm_briefing_integration_generator_usage_guide.md` - PM briefing integration generator usage guide
- `docs/governance/88_pm_briefing_integration_sample_output_review.md` - PM briefing integration sample output review
- `docs/governance/89_integrated_human_pm_review_flow_assessment.md` - Integrated Human PM review flow assessment
- `docs/governance/90_sprint14_human_pm_review_flow_understanding_guide.md` - Sprint 14 Human PM review flow understanding guide
- `docs/governance/83_ai_notes_pm_briefing_connection_design_ja.md` - AI notes and PM briefing connection design Japanese guide
- `docs/governance/84_pm_briefing_ai_note_integration_template_design_ja.md` - PM briefing AI note integration template design Japanese guide
- `docs/governance/85_pm_briefing_ai_note_integration_manual_sample_ja.md` - PM briefing AI note integration manual sample Japanese guide
- `docs/governance/86_pm_briefing_generator_integration_design_ja.md` - PM briefing generator integration design Japanese guide
- `docs/governance/87_pm_briefing_integration_generator_usage_guide_ja.md` - PM briefing integration generator usage guide Japanese guide
- `docs/governance/88_pm_briefing_integration_sample_output_review_ja.md` - PM briefing integration sample output review Japanese guide
- `docs/governance/89_integrated_human_pm_review_flow_assessment_ja.md` - Integrated Human PM review flow assessment Japanese guide
- `docs/governance/90_sprint14_human_pm_review_flow_understanding_guide_ja.md` - Sprint 14 Human PM review flow understanding guide Japanese guide
- `governance/pm_review_briefing_generator.py` - Governance outputsからHuman PM向けの `pm_review_briefing.md` draftを生成する最小utility
- `governance/pm_review_briefing_generator.py` can also integrate `qa_review_note.md`, `policy_review_note.md`, and `artifact_summary.md` into `pm_review_briefing.md` when those artifacts are present.
- governance/qa_review_note_generator.py - Governance artifactから qa_review_note.md を生成するQA review note generator
- governance/policy_review_note_generator.py - Governance artifactから `policy_review_note.md` を生成するPolicy review note generator
- governance/artifact_summary_generator.py - Governance artifactと各AI noteから `artifact_summary.md` を生成するSummary artifact generator

- `governance.pm_review_briefing_generator` - Generate a Human PM `pm_review_briefing.md` draft with `python -m governance.pm_review_briefing_generator --input <governance_output_dir> --output <pm_review_briefing.md>`.

## Sprint 1でやること

- ローカルの[`examples/sample_work_item.json`](examples/sample_work_item.json)を読み込む
- [`TASK-YYYYMMDD-001`](orchestrator/task_id.py)形式のTask IDを採番する
- [`task.json`](artifacts)を生成する
- モックのオーケストレーターAgentでタスク分解を行う
- モックの開発Agentで実装方針案を生成する
- Policy Checkerで承認必須判定を行う
- CLIで人間PMの承認入力を受け付ける
- 監査ログと承認ログをローカル保存する
- 人間向けMarkdownサマリを生成する

## Sprint 1でやらないこと

- コード修正
- Git branch作成
- commit
- Pull Request作成
- Azure DevOps実接続
- Azureリソース操作
- DBやSaaSへの接続

## セットアップ

1. Python 3.10以上を用意する
2. 依存関係をインストールする

```bash
pip install -r requirements.txt
```

Sprint 4 Patch 1では、LLM Adapterの土台として以下の設定例を追加しています。

- [`config/llm.yaml`](config/llm.yaml)
- [`.env.example`](.env.example)

既定の実行モードは `mock` です。`llm` モードは将来差し替え用の土台であり、現時点ではAPIキー未設定時に安全に失敗し、既存のモック実行へフォールバックできる設計です。実APIキーはリポジトリに保存せず、必要になった場合のみローカルの `.env` で管理してください。

## 実行方法

```bash
python -m orchestrator.main --work-item-id 12345
```

Sprint 1では[`--work-item-id`](orchestrator/main.py)を受け取りますが、実際の読み込み元は[`examples/sample_work_item.json`](examples/sample_work_item.json)です。

## 出力される成果物

実行後、[`artifacts/{task_id}/`](artifacts)に以下が出力されます。

- [`work_item_snapshot.json`](artifacts)
- [`task.json`](artifacts)
- [`task_breakdown.agent_output.json`](artifacts)
- [`implementation_plan.agent_output.json`](artifacts)
- [`policy_result.json`](artifacts)
- [`approval_log.json`](artifacts)
- [`human_summary.md`](artifacts)

また、[`logs/{task_id}/audit_log.jsonl`](logs)に監査ログが保存されます。

## ディレクトリ構成

主要構成は以下です。

- [`orchestrator/`](orchestrator)
- [`agents/`](agents)
- [`tools/`](tools)
- [`stores/`](stores)
- [`schemas/`](schemas)
- `schemas/governance/` - Governance出力の最小schema案
- [`config/`](config)
- [`examples/`](examples)
- [`docs/`](docs)
- [`logs/`](logs)
- [`artifacts/`](artifacts)
- [`tests/`](tests)
- `examples/external_executor/minimal_cline_run/` - Sprint 9 外部Executor取り込みPoC向けの最小入力サンプル

- `examples/governance/external_executor_import/` - Sprint 9 外部Executor入力サンプルから手動正規化したGovernance出力サンプル

## Sprint 2で追加予定

- 実LLM連携への差し替え
- Azure DevOps連携
- コード修正フローの実装
- Git/PR連携
- Policyの高度化

上記予定のうち、ローカルコード修正フロー、差分生成、PR本文案生成までは実装済みです。外部接続を伴う処理は引き続き未実装です。
