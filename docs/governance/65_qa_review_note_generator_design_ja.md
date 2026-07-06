> 対応英語版: [65_qa_review_note_generator_design.md](./65_qa_review_note_generator_design.md)
>
> この日本語版はHuman PMの理解補助を目的とした補助文書です。
> 原文の設計意味・責任分界・承認境界を置き換えません。

# QA review note generator 設計 日本語ガイド

## 概要

この文書は、`qa_review_note.md` を生成するための `QA review note generator` 設計を Human PM 向けに日本語で整理した補助文書です。

## 対応英語版

* [QA Review Note Generator Design](./65_qa_review_note_generator_design.md)

## この文書で理解すること

* `qa_review_note.md` の位置づけ
* generator の入力候補と出力構造
* QA AI が何を確認し、何を確認しないか
* warning / unknown / error の扱い
* Human PM の承認境界

## 対象artifact / generator

* generator: `governance.qa_review_note_generator`
* 主な出力: `qa_review_note.md`
* 主な入力候補: `qa_result.json`, `test_result.txt`, `git_diff.patch`, `human_summary.md`, `policy_decision.json`, `approval.json`

## Human PMが確認すべきポイント

* QA status と test evidence が整合しているか
* `git_diff.patch` 不在時に scope を過信していないか
* `human_summary.md` と artifact が矛盾していないか
* missing evidence や `unknown` が隠されていないか
* QA decision candidate を approval と誤読していないか

## 承認境界

* `QA pass is not approval.`
* `test pass is not approval.`
* `QA decision candidate is not Formal Approval.`
* `Human PM final authority remains required.`

補足:

* QA review note generator は QA 観点の整理を補助するが、Formal Approval は行いません。
* `qa_review_note.md` は Human PM が最終判断する前の review support material です。
* generator は `review_result` を確定せず、`approval_status: approved` を自動付与せず、`next_cline_prompt.md` も自動生成しません。

## 関連ドキュメント

* [Human PM Assisted AI Team Role Design](./54_human_pm_assisted_ai_team_role_design.md)
* [PM Assistant AI Role Completion Assessment](./61_pm_assistant_ai_role_completion_assessment.md)
* [QA Review Note Generator Usage Guide](./66_qa_review_note_generator_usage_guide.md)
* [QA Review Note Generator Usage Guide 日本語版](./66_qa_review_note_generator_usage_guide_ja.md)
* [QA Review Note Sample Output Review](./67_qa_review_note_sample_output_review.md)
* [QA Review Note Sample Output Review 日本語版](./67_qa_review_note_sample_output_review_ja.md)
* [QA AI Role Completion Assessment](./68_qa_ai_role_completion_assessment.md)
* [QA AI Role Completion Assessment 日本語版](./68_qa_ai_role_completion_assessment_ja.md)
* [AI Notes and PM Briefing Connection Design](./83_ai_notes_pm_briefing_connection_design.md)
* [Integrated Human PM Review Flow Assessment](./89_integrated_human_pm_review_flow_assessment.md)
