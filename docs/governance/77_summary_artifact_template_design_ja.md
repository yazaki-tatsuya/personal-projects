> 対応英語版: [77_summary_artifact_template_design.md](./77_summary_artifact_template_design.md)
>
> この日本語版はHuman PMの理解補助を目的とした補助文書です。
> 原文の設計意味・責任分界・承認境界を置き換えません。

# Summary artifact template 設計 日本語版

## 概要

この文書は、将来の `artifact_summary.md` template を Human PM 目線で読みやすく整理した補助文書です。

## 対応英語版

* [Summary Artifact Template Design](./77_summary_artifact_template_design.md)

## この文書で理解すること

* `artifact_summary.md` template の章立て
* 各 section で何を確認するか
* `Source Artifacts` / `Missing or Unknown` / `Human PM Attention` の意味
* summary が approval ではないこと

## 対象artifact / generator

* template target: `artifact_summary.md`
* future generator candidate: `governance.artifact_summary_generator`

## Human PMが確認すべきポイント

* Header に `Formal approval: not_generated` があるか
* Executive Summary が承認宣言になっていないか
* specialist note の status が approval と混同されていないか
* `Source Artifacts` に traceability があるか
* `Missing / Unknown Evidence` が visible か

## 承認境界

* `Summary generated is not approval.`
* `Artifact summary is not Formal Approval.`
* `External Executor completed is not approval.`
* `QA / Policy decision candidates are not Formal Approval.`
* `Human PM final authority remains required.`

## 1. template の見方

推奨構成は次の流れです。

1. Header
2. Executive Summary
3. Artifact Inventory
4. Change / Scope Summary
5. QA Summary
6. Policy Summary
7. PM Briefing Summary
8. Missing / Unknown Evidence
9. Risk and Attention Summary
10. Human PM Attention
11. Source Artifacts

## 2. 重要 section

### Source Artifacts

* 何を読んだか
* 何が missing か
* reviewed が approval を意味しないこと

### Missing / Unknown Evidence

* 不足証跡を隠さないための section
* unknown を low risk に丸めない

### Human PM Attention

* 次判断前に Human PM が確認すべき事項を列挙する section

## 3. Header で守るべきこと

* `Summary status: ready_for_human_review`
* `Formal approval: not_generated`
* `Human PM final authority: required`

禁止:

* `Summary status: approved`
* `Formal approval: approved`
* `Human PM final authority: not_required`

## 4. summary は Formal Approval ではない

template 全体は visibility layer であり、決裁 artifact ではありません。

## 関連ドキュメント

* [Summary AI Artifact Summary Design](./76_summary_ai_artifact_summary_design.md)
* [Summary AI Artifact Summary Design 日本語版](./76_summary_ai_artifact_summary_design_ja.md)
* [Summary Artifact Manual Sample 日本語版](./78_summary_artifact_manual_sample_ja.md)
* [Summary Artifact Generator Design 日本語版](./79_summary_artifact_generator_design_ja.md)
* [Artifact Summary Generator Usage Guide 日本語版](./80_artifact_summary_generator_usage_guide_ja.md)
* [Artifact Summary Sample Output Review 日本語版](./81_artifact_summary_sample_output_review_ja.md)
* [Summary AI Role Completion Assessment 日本語版](./82_summary_ai_role_completion_assessment_ja.md)
* [Docs 65+ Localization and Link Audit](./91_docs_65_plus_localization_and_link_audit.md)
