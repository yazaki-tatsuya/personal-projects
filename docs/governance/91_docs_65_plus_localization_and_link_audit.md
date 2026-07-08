# Docs 65+ Localization and Link Audit

## 1. Purpose

* この文書は、`docs/governance/65_*.md` 以降の文書群について、Task 1 / Task 2 を通じた日本語化方針とリンク監査方針を整理するための監査・方針文書である。

主目的は以下のとおり。

* 65以降のドキュメント棚卸しを明文化する。
* 英語中心の文書に対し、Human PM の理解補助用 `_ja.md` を追加する方針を定義する。
* 既存英語版を残したまま、関連参照を可能な範囲で Markdown リンク化する方針を示す。
* 65〜72 を Task 1、73〜82 を Task 2、83〜90 を Task 3 の対象として整理し、Sprint 14 Docs Link Cleanup Task をリンク正規化の最小後続作業として記録する。

## 2. Scope

この監査文書が扱う Task 1 / Task 2 / Task 3 のスコープは以下である。

* `docs/governance/65_*.md` 〜 `docs/governance/90_*.md` の棚卸し
* 65〜72 に対応する日本語版 `_ja.md` の新規追加
* 73〜82 に対応する日本語版 `_ja.md` の新規追加
* 83〜90 に対応する日本語版 `_ja.md` の新規追加
* 日本語版における関連ドキュメント参照の Markdown リンク化
* `README.md` への最小限の参照追加
* 今後のリンク監査方針の整理
* Sprint 14 Docs Link Cleanup Task による既存 docs のリンク正規化記録

## 3. Non-goals

この Task では以下を行わない。

* 既存英語版 `docs/governance/65_*.md` 〜 `docs/governance/90_*.md` の上書き翻訳
* 73以降の日本語版一括作成
* `governance/` 実装変更
* `tests/` 変更
* `schemas/` 変更
* `examples/` 変更
* `runs/` 変更
* 実API / LLM呼び出し
* External Executor の起動
* Cline / Claude Code / Cursor / Codex への自動投入
* commit / push / merge / PR作成
* Azure / SaaS / DB / 本番操作

## 4. Current Inventory

65以降の現行ドキュメント棚卸し結果は以下のとおり。

| No. | Existing English file | Japanese file | Status | Task grouping | Notes |
| --- | --- | --- | --- | --- | --- |
| 65 | `65_qa_review_note_generator_design.md` | Wave 1 で canonical `.md` へ統合済み | `canonicalized_in_wave_1` | Wave 1 | QA generator design |
| 66 | `66_qa_review_note_generator_usage_guide.md` | Wave 1 で canonical `.md` へ統合済み | `canonicalized_in_wave_1` | Wave 1 | QA usage guide |
| 67 | `67_qa_review_note_sample_output_review.md` | Wave 1 で canonical `.md` へ統合済み | `canonicalized_in_wave_1` | Wave 1 | QA sample review |
| 68 | `68_qa_ai_role_completion_assessment.md` | Wave 1 で canonical `.md` へ統合済み | `canonicalized_in_wave_1` | Wave 1 | QA role assessment |
| 69 | `69_policy_ai_review_note_design.md` | Wave 1 で canonical `.md` へ統合済み | `canonicalized_in_wave_1` | Wave 1 | Policy AI note design |
| 70 | `70_policy_review_note_template_design.md` | Wave 1 で canonical `.md` へ統合済み | `canonicalized_in_wave_1` | Wave 1 | Policy template design |
| 71 | `71_policy_review_note_manual_sample.md` | Wave 1 で canonical `.md` へ統合済み | `canonicalized_in_wave_1` | Wave 1 | Policy manual sample |
| 72 | `72_policy_review_note_generator_design.md` | Wave 1 で canonical `.md` へ統合済み | `canonicalized_in_wave_1` | Wave 1 | Policy generator design |
| 73 | `73_policy_review_note_generator_usage_guide.md` | Wave 2 で canonical `.md` へ統合済み | `canonicalized_in_wave_2` | Wave 2 | Policy usage guide |
| 74 | `74_policy_review_note_sample_output_review.md` | Wave 2 で canonical `.md` へ統合済み | `canonicalized_in_wave_2` | Wave 2 | Policy sample review |
| 75 | `75_policy_ai_role_completion_assessment.md` | Wave 2 で canonical `.md` へ統合済み | `canonicalized_in_wave_2` | Wave 2 | Policy role assessment |
| 76 | `76_summary_ai_artifact_summary_design.md` | Wave 2 で canonical `.md` へ統合済み | `canonicalized_in_wave_2` | Wave 2 | Summary design |
| 77 | `77_summary_artifact_template_design.md` | Wave 2 で canonical `.md` へ統合済み | `canonicalized_in_wave_2` | Wave 2 | Summary template |
| 78 | `78_summary_artifact_manual_sample.md` | Wave 2 で canonical `.md` へ統合済み | `canonicalized_in_wave_2` | Wave 2 | Summary manual sample |
| 79 | `79_summary_artifact_generator_design.md` | Wave 2 で canonical `.md` へ統合済み | `canonicalized_in_wave_2` | Wave 2 | Summary generator design |
| 80 | `80_artifact_summary_generator_usage_guide.md` | Wave 2 で canonical `.md` へ統合済み | `canonicalized_in_wave_2` | Wave 2 | Summary usage guide |
| 81 | `81_artifact_summary_sample_output_review.md` | Wave 2 で canonical `.md` へ統合済み | `canonicalized_in_wave_2` | Wave 2 | Summary sample review |
| 82 | `82_summary_ai_role_completion_assessment.md` | Wave 2 で canonical `.md` へ統合済み | `canonicalized_in_wave_2` | Wave 2 | Summary role assessment |
| 83 | `83_ai_notes_pm_briefing_connection_design.md` | `83_ai_notes_pm_briefing_connection_design_ja.md` | `ja_added_in_task_3` | Task 3 | AI notes connection |
| 84 | `84_pm_briefing_ai_note_integration_template_design.md` | `84_pm_briefing_ai_note_integration_template_design_ja.md` | `ja_added_in_task_3` | Task 3 | PM integration template |
| 85 | `85_pm_briefing_ai_note_integration_manual_sample.md` | `85_pm_briefing_ai_note_integration_manual_sample_ja.md` | `ja_added_in_task_3` | Task 3 | PM integration sample |
| 86 | `86_pm_briefing_generator_integration_design.md` | `86_pm_briefing_generator_integration_design_ja.md` | `ja_added_in_task_3` | Task 3 | PM integration design |
| 87 | `87_pm_briefing_integration_generator_usage_guide.md` | `87_pm_briefing_integration_generator_usage_guide_ja.md` | `ja_added_in_task_3` | Task 3 | PM integration usage |
| 88 | `88_pm_briefing_integration_sample_output_review.md` | `88_pm_briefing_integration_sample_output_review_ja.md` | `ja_added_in_task_3` | Task 3 | PM integration review |
| 89 | `89_integrated_human_pm_review_flow_assessment.md` | `89_integrated_human_pm_review_flow_assessment_ja.md` | `ja_added_in_task_3` | Task 3 | Integrated review flow |
| 90 | `90_sprint14_human_pm_review_flow_understanding_guide.md` | `90_sprint14_human_pm_review_flow_understanding_guide_ja.md` | `ja_added_in_task_3` | Task 3 | Sprint 14 understanding guide |

## 5. Localization Policy

Task 1 / Task 2 を通じた日本語化方針は以下のとおり。

* 65以降は英語中心のドキュメントが多いため、日本語理解用の `_ja.md` を追加する。
* 既存英語版は残す。
* 日本語版は翻訳だけでなく、Human PM が理解しやすいように必要最小限の補足を許容する。
* ただし、設計意味・責任分界・承認境界・policy boundary は変更しない。
* `External Executor completed ≠ approval` などの境界文は、日本語補足を加えても意味を変えない。
* Human PM の最終判断権を維持する。Human PM final authority remains required.

## 6. Link Policy

リンク整備の基本方針は以下のとおり。

* Markdown リンクは原則として相対リンクを使う。
* 同じ `docs/governance` 配下の文書へは `./xx_filename.md` 形式を推奨する。
* 日本語版から対応英語版への導線を冒頭で明示する。
* 日本語版の「関連ドキュメント」では、存在確認できる文書のみリンクする。
* code block / CLI / JSON / sample output 内のファイル名は原則リンク化しない。
* 存在確認できる同一ディレクトリ内 Markdown 文書のみを相対 Markdown リンクへ正規化する。
* Sprint 14 Docs Link Cleanup Task では、65〜90 の既存 English / Japanese docs と 91 / README の明らかな関連文書参照のみを最小修正する。

## 7. Target Files for Task 1

Task 1 で日本語化対象とするのは以下の8ファイルである。

* [65_qa_review_note_generator_design.md](./65_qa_review_note_generator_design.md)
* [66_qa_review_note_generator_usage_guide.md](./66_qa_review_note_generator_usage_guide.md)
* [67_qa_review_note_sample_output_review.md](./67_qa_review_note_sample_output_review.md)
* [68_qa_ai_role_completion_assessment.md](./68_qa_ai_role_completion_assessment.md)
* [69_policy_ai_review_note_design.md](./69_policy_ai_review_note_design.md)
* [70_policy_review_note_template_design.md](./70_policy_review_note_template_design.md)
* [71_policy_review_note_manual_sample.md](./71_policy_review_note_manual_sample.md)
* [72_policy_review_note_generator_design.md](./72_policy_review_note_generator_design.md)

Task 1 完了後、Task 2 では 73〜82 を追加対象とした。

## 7.1 Target Files for Task 2

Task 2 で日本語化対象としたのは以下の10ファイルである。

* [73_policy_review_note_generator_usage_guide.md](./73_policy_review_note_generator_usage_guide.md)
* [74_policy_review_note_sample_output_review.md](./74_policy_review_note_sample_output_review.md)
* [75_policy_ai_role_completion_assessment.md](./75_policy_ai_role_completion_assessment.md)
* [76_summary_ai_artifact_summary_design.md](./76_summary_ai_artifact_summary_design.md)
* [77_summary_artifact_template_design.md](./77_summary_artifact_template_design.md)
* [78_summary_artifact_manual_sample.md](./78_summary_artifact_manual_sample.md)
* [79_summary_artifact_generator_design.md](./79_summary_artifact_generator_design.md)
* [80_artifact_summary_generator_usage_guide.md](./80_artifact_summary_generator_usage_guide.md)
* [81_artifact_summary_sample_output_review.md](./81_artifact_summary_sample_output_review.md)
* [82_summary_ai_role_completion_assessment.md](./82_summary_ai_role_completion_assessment.md)

## 7.2 Target Files for Task 3

Task 3 で日本語化対象としたのは以下の8ファイルである。

* [83_ai_notes_pm_briefing_connection_design.md](./83_ai_notes_pm_briefing_connection_design.md)
* [84_pm_briefing_ai_note_integration_template_design.md](./84_pm_briefing_ai_note_integration_template_design.md)
* [85_pm_briefing_ai_note_integration_manual_sample.md](./85_pm_briefing_ai_note_integration_manual_sample.md)
* [86_pm_briefing_generator_integration_design.md](./86_pm_briefing_generator_integration_design.md)
* [87_pm_briefing_integration_generator_usage_guide.md](./87_pm_briefing_integration_generator_usage_guide.md)
* [88_pm_briefing_integration_sample_output_review.md](./88_pm_briefing_integration_sample_output_review.md)
* [89_integrated_human_pm_review_flow_assessment.md](./89_integrated_human_pm_review_flow_assessment.md)
* [90_sprint14_human_pm_review_flow_understanding_guide.md](./90_sprint14_human_pm_review_flow_understanding_guide.md)

## 8. Files Deferred to Later Tasks

後続 Task に回す対象は以下である。

* code block / CLI / JSON / sample output 内で仕様上そのまま残すファイル名参照の精査
* 65〜90 以外の governance docs への横断的なリンク監査
* 必要に応じた英語版どうしの追加リンク補修

Task 1 では 73以降は棚卸し・候補整理までとし、Task 2 で 73〜82、Task 3 で 83〜90 を追加済みとした。Sprint 14 Docs Link Cleanup Task では 65〜90 と 91 / README の最小リンク正規化を実施し、残件は後続 Task に分離する。

## 9. Link Audit Findings

Task 1 の対象である 65〜72 を確認した結果、以下の傾向が見られた。

* 関連ドキュメント参照がプレーンテキストやコード記法で書かれている箇所がある。
* `docs/governance/xx_*.md` 形式の参照が、そのままではクリックしにくい箇所がある。
* 日本語導線が未整備のため、Human PM が読み始める起点が分かりにくい。
* 設計上の境界文は十分に明示されている一方、関連文書への移動性は改善余地がある。

Task 1〜3 では既存英語版を変更せず、日本語版側でリンクを整備した。Sprint 14 Docs Link Cleanup Task では、既存英語版を含む 65〜90 の明らかな関連文書参照のみを最小範囲で Markdown リンクへ正規化した。

## 9.1 Sprint 14 Docs Link Cleanup Task Status

Sprint 14 Docs Link Cleanup Task: existing docs link normalization の実施状態は以下のとおり。

* Status: `completed_for_current_task`
* Target range: `docs/governance/65_*.md` 〜 `docs/governance/90_*.md`、対応 `_ja.md`、`91_docs_65_plus_localization_and_link_audit.md`、`README.md`
* Change type: 既存 docs の明らかな関連文書参照をクリック可能な相対 Markdown リンクへ正規化
* Non-goal confirmation: 内容翻訳、設計変更、承認境界変更、generator / test / schema / example / run の変更は行わない

## 10. Recommended Link Style

推奨するリンクスタイルは以下のとおり。

```markdown
[QA AI Role Completion Assessment](./68_qa_ai_role_completion_assessment.md)
```

補足:

* タイトルは可読性重視で自然な表示名にする。
* ファイル名、artifact名、status名、candidate名、CLI コマンド、関数名、クラス名は英語を維持する。
* リンクテキストは Human PM が遷移先の意味を判断しやすい表現にする。

## 11. README Update Policy

README 更新は最小限とし、既存の governance docs 一覧の書式に合わせる。

今回追加する参照は以下の種類に限定する。

* [91_docs_65_plus_localization_and_link_audit.md](./91_docs_65_plus_localization_and_link_audit.md)
* [92_docs_65_plus_link_normalization_report.md](./92_docs_65_plus_link_normalization_report.md)
* 65〜72 の `_ja.md` 8件
* 73〜82 の `_ja.md` 10件
* 83〜90 の `_ja.md` 8件

README の大幅再構成や、既存一覧の意味変更は行わない。

## 12. Safety Boundary Confirmation

この Task でも以下の安全境界を維持する。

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
* Human PM が最終判断者である
* Human PM final authority remains required.
* 今回は実装・テスト・schema・examples・runsを変更しない

## 13. Acceptance Criteria

この監査文書は、Task 1 / Task 2 の進行に対して以下を満たしたときに有効とする。

* `docs/governance/91_docs_65_plus_localization_and_link_audit.md` が作成されている。
* 65以降の棚卸し結果が表で整理されている。
* 65〜72 の `_ja.md` が追加されている。
* 日本語版の冒頭に対応英語版リンクと境界注記がある。
* 日本語版内の関連参照が可能な範囲で Markdown リンク化されている。
* README に監査文書と日本語版への最小参照が追加されている。
* 73〜82 が Task 2 で追加済みとして明記されている。
* 83〜90 が Task 3 で追加済みとして明記されている。
* Sprint 14 Docs Link Cleanup Task による既存 docs のリンク正規化状況が追記されている。
* Human PM final authority が維持されている。

## Canonicalization Follow-up

A follow-up canonicalization plan was added:

* [Docs Canonicalization Plan](./94_docs_canonicalization_plan.md)

The plan proposes using the existing `.md` filenames as canonical Japanese documents and removing `_ja.md` files in phased migration waves. Wave 1 migrated docs 65-72 to canonical `.md` files. It also records that Link Cleanup Task 2 was abandoned and its uncommitted changes were 破棄 before canonicalization planning. Wave 2 migrated docs 73-82 to canonical `.md` files. Docs 83-90 remain in `_ja.md` coexistence and are Wave 3 candidates. Docs 91/92 exist only as `.md`, and doc 93 is still absent.

## 14. Recommended Next Step

次の候補は以下のとおりである。

1. `Sprint 14 Docs Canonicalization Wave 3: migrate docs 83-92 to Japanese canonical md`
2. `Sprint 14 hands-on practice session`
3. `Sprint 15 / Phase 4 Task 1: Multi-agent coordination design`

推奨順序:

* 65〜72 は Wave 1 で Japanese canonical `.md` へ移行済み。
* 73〜82 は Wave 2 で Japanese canonical `.md` へ移行済み。
* 83〜90 はまだ `_ja.md` 併存状態であり、Wave 3 候補である。
* 91 / 92 は `.md` のみで、93 は現時点で存在しない。
* 次候補は Wave 3、または hands-on practice session、その後に Phase 4 の multi-agent coordination design に進む。
