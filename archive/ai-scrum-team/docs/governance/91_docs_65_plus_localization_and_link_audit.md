# Docs 65+ Localization and Link Audit

> この文書はHuman PM向けの日本語canonical文書です。
> 以前の英語版はGit履歴で参照可能です。
> 設計意味・責任分界・承認境界は従前から変更していません。

## 1. Purpose

この文書は、`docs/governance/65_*.md` 以降の文書群について、localization、link audit、canonicalization の実施状況を Human PM が追跡できるように整理した監査・方針文書です。

主目的は以下のとおりです。

* 65以降の governance docs 棚卸しを明文化する。
* 各 wave の canonicalization 状態を一元的に確認できるようにする。
* README と関連文書の導線が canonical `.md` に収束していることを記録する。
* Human PM final authority remains required. を継続的に確認する。

## 2. Scope

この監査文書の対象範囲は以下です。

* `docs/governance/65_*.md` 〜 `docs/governance/92_*.md`
* [Docs Canonicalization Plan](./94_docs_canonicalization_plan.md)
* [Docs Canonicalization Wave 1 Report](./95_docs_canonicalization_wave1_report.md)
* [Docs Canonicalization Wave 2 Report](./96_docs_canonicalization_wave2_report.md)
* [Docs Canonicalization Wave 3 Report](./97_docs_canonicalization_wave3_report.md)
* `README.md` における governance docs 導線

## 3. Non-goals

この監査文書自体では以下を行いません。

* 設計意味・責任分界・承認境界の変更
* 実装変更
* `tests/` 変更
* `schemas/` 変更
* `examples/` 変更
* `runs/` 変更
* 実API / LLM 呼び出し
* External Executor の起動
* commit / push / merge / PR 作成
* 93 の新規作成

## 4. Current Inventory

65以降の canonicalization 棚卸し結果は以下のとおりです。

| No. | Canonical file | Japanese companion file | Status | Wave / note | Notes |
| --- | --- | --- | --- | --- | --- |
| 65 | `65_qa_review_note_generator_design.md` | なし | `canonicalized_in_wave_1` | Wave 1 | QA generator design |
| 66 | `66_qa_review_note_generator_usage_guide.md` | なし | `canonicalized_in_wave_1` | Wave 1 | QA usage guide |
| 67 | `67_qa_review_note_sample_output_review.md` | なし | `canonicalized_in_wave_1` | Wave 1 | QA sample review |
| 68 | `68_qa_ai_role_completion_assessment.md` | なし | `canonicalized_in_wave_1` | Wave 1 | QA role assessment |
| 69 | `69_policy_ai_review_note_design.md` | なし | `canonicalized_in_wave_1` | Wave 1 | Policy AI note design |
| 70 | `70_policy_review_note_template_design.md` | なし | `canonicalized_in_wave_1` | Wave 1 | Policy template design |
| 71 | `71_policy_review_note_manual_sample.md` | なし | `canonicalized_in_wave_1` | Wave 1 | Policy manual sample |
| 72 | `72_policy_review_note_generator_design.md` | なし | `canonicalized_in_wave_1` | Wave 1 | Policy generator design |
| 73 | `73_policy_review_note_generator_usage_guide.md` | なし | `canonicalized_in_wave_2` | Wave 2 | Policy usage guide |
| 74 | `74_policy_review_note_sample_output_review.md` | なし | `canonicalized_in_wave_2` | Wave 2 | Policy sample review |
| 75 | `75_policy_ai_role_completion_assessment.md` | なし | `canonicalized_in_wave_2` | Wave 2 | Policy role assessment |
| 76 | `76_summary_ai_artifact_summary_design.md` | なし | `canonicalized_in_wave_2` | Wave 2 | Summary design |
| 77 | `77_summary_artifact_template_design.md` | なし | `canonicalized_in_wave_2` | Wave 2 | Summary template |
| 78 | `78_summary_artifact_manual_sample.md` | なし | `canonicalized_in_wave_2` | Wave 2 | Summary manual sample |
| 79 | `79_summary_artifact_generator_design.md` | なし | `canonicalized_in_wave_2` | Wave 2 | Summary generator design |
| 80 | `80_artifact_summary_generator_usage_guide.md` | なし | `canonicalized_in_wave_2` | Wave 2 | Summary usage guide |
| 81 | `81_artifact_summary_sample_output_review.md` | なし | `canonicalized_in_wave_2` | Wave 2 | Summary sample review |
| 82 | `82_summary_ai_role_completion_assessment.md` | なし | `canonicalized_in_wave_2` | Wave 2 | Summary role assessment |
| 83 | `83_ai_notes_pm_briefing_connection_design.md` | なし | `canonicalized_in_wave_3` | Wave 3 | AI notes connection |
| 84 | `84_pm_briefing_ai_note_integration_template_design.md` | なし | `canonicalized_in_wave_3` | Wave 3 | PM integration template |
| 85 | `85_pm_briefing_ai_note_integration_manual_sample.md` | なし | `canonicalized_in_wave_3` | Wave 3 | PM integration sample |
| 86 | `86_pm_briefing_generator_integration_design.md` | なし | `canonicalized_in_wave_3` | Wave 3 | PM integration design |
| 87 | `87_pm_briefing_integration_generator_usage_guide.md` | なし | `canonicalized_in_wave_3` | Wave 3 | PM integration usage |
| 88 | `88_pm_briefing_integration_sample_output_review.md` | なし | `canonicalized_in_wave_3` | Wave 3 | PM integration review |
| 89 | `89_integrated_human_pm_review_flow_assessment.md` | なし | `canonicalized_in_wave_3` | Wave 3 | Integrated review flow |
| 90 | `90_sprint14_human_pm_review_flow_understanding_guide.md` | なし | `canonicalized_in_wave_3` | Wave 3 | Sprint 14 understanding guide |
| 91 | `91_docs_65_plus_localization_and_link_audit.md` | `.md only` | `canonical_md_only` | Wave 3 | This document |
| 92 | `92_docs_65_plus_link_normalization_report.md` | `.md only` | `canonical_md_only` | Wave 3 | Link normalization report |
| 93 | not created | not applicable | `not_created` | n/a | not applicable |
| 95 | `95_docs_canonicalization_wave1_report.md` | `.md only` | `wave_report` | Wave 1 | Wave 1 report |
| 96 | `96_docs_canonicalization_wave2_report.md` | `.md only` | `wave_report` | Wave 2 | Wave 2 report |
| 97 | `97_docs_canonicalization_wave3_report.md` | `.md only` | `wave_report` | Wave 3 | Wave 3 report |

## 5. Localization and Canonicalization Policy

現在の方針は以下のとおりです。

* existing `.md` filename remains canonical
* content language becomes Japanese
* `_ja.md` files are removed after migration
* English original is preserved by Git history
* README points to canonical `.md`
* internal links point to canonical `.md`
* migration is phased, not big-bang

Wave 3 完了時点で、65〜90 における `_ja.md` 併存状態は解消済みです。

## 6. Link Policy

リンク整備の基本方針は以下のとおりです。

* Markdown リンクは原則として相対リンクを使う。
* 同じ `docs/governance` 配下の文書へは `./filename.md` 形式を使う。
* canonicalization 後は `_ja.md` ではなく canonical `.md` を主導線にする。
* code block / CLI / JSON / sample output 内のファイル名は原則リンク化しない。
* 存在確認できる Markdown 文書のみリンクする。

## 7. Wave Summary

各 wave の状態は以下のとおりです。

* Wave 1: 65〜72 を [Docs Canonicalization Wave 1 Report](./95_docs_canonicalization_wave1_report.md) として完了
* Wave 2: 73〜82 を [Docs Canonicalization Wave 2 Report](./96_docs_canonicalization_wave2_report.md) として完了
* Wave 3: 83〜90 を canonical `.md` へ移行し、91 / 92 を日本語 canonical `.md` として整備。結果は [Docs Canonicalization Wave 3 Report](./97_docs_canonicalization_wave3_report.md)

## 8. Link Audit Findings

Wave 1〜Wave 3 を通じて確認できた点は以下のとおりです。

* 旧 `_ja.md` 導線は Human PM の理解補助として有効だったが、長期的には重複管理を増やしていた。
* canonicalization 後は README と関連 docs の導線を `.md` へ一本化できる。
* `_ja.md` を削除したあとは、残存リンクを canonical `.md` へ張り替える必要がある。
* broken internal links を 0 に維持することが継続条件である。

## 9. README Update Policy

README 更新は最小限とし、既存の governance docs 一覧の書式に合わせます。

Wave 3 完了後の README 方針は以下です。

* 83〜92 は canonical `.md` のみを掲載する。
* 83〜90 の `_ja.md` 参照は削除する。
* 97 を governance docs 一覧へ追加する。
* 65〜82 の canonicalized entries に再変更は加えない。

## 10. Deferred Items

後続 Task に回す対象は以下です。

* code block / CLI / JSON / sample output 内で仕様上そのまま残すファイル名参照の精査
* 98 以降を含む将来 docs の canonicalization
* Sprint 14 hands-on practice session
* Sprint 15 / Phase 4 の multi-agent coordination design

## 11. Safety Boundary Confirmation

以下の safety boundary を維持します。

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

## 12. Acceptance Criteria

この監査文書は以下を満たすときに有効です。

* 65〜90 の canonicalization 状態が明記されている。
* 65〜72 は `canonicalized_in_wave_1` と記録されている。
* 73〜82 は `canonicalized_in_wave_2` と記録されている。
* 83〜90 は `canonicalized_in_wave_3` と記録されている。
* 91 / 92 は `.md only / canonical` と明記されている。
* 93 は not created / not applicable と明記されている。
* 95 / 96 / 97 が各 wave report として明記されている。
* 65〜90 の `_ja.md` 併存状態が解消済みである。
* Human PM final authority remains required. が維持されている。

## 13. Canonicalization Follow-up

canonicalization plan は以下です。

* [Docs Canonicalization Plan](./94_docs_canonicalization_plan.md)

Wave 3 完了により、83〜90 の `_ja.md` は削除され、91 / 92 も日本語canonical文書として `.md` に統一されました。英語原文は Git history で参照可能です。

## 14. Recommended Next Step

次の候補は以下です。

1. `Sprint 14 hands-on practice session`
2. `Sprint 15 / Phase 4 Task 1: Multi-agent coordination design`

補足:

* 65〜72 は Wave 1 で移行済みです。
* 73〜82 は Wave 2 で移行済みです。
* 83〜90 は Wave 3 で移行済みです。
* 91 / 92 は `.md only / canonical` です。
* 93 は存在しません。
