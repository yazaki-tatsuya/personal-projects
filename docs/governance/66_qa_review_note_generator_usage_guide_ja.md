> 対応英語版: [66_qa_review_note_generator_usage_guide.md](./66_qa_review_note_generator_usage_guide.md)
>
> この日本語版はHuman PMの理解補助を目的とした補助文書です。
> 原文の設計意味・責任分界・承認境界を置き換えません。

# QA review note generator 利用ガイド 日本語版

## 概要

この文書は、`governance/qa_review_note_generator.py` の使い方を Human PM と運用者向けに整理した日本語ガイドです。

## 対応英語版

* [QA Review Note Generator Usage Guide](./66_qa_review_note_generator_usage_guide.md)

## この文書で理解すること

* いつ generator を使うか
* input / output の意味
* CLI 実行方法
* success / warning / error の見え方
* missing evidence の扱い
* 出力が approval ではないこと

## 対象artifact / generator

* generator: `governance.qa_review_note_generator`
* 入力: `<governance_output_dir>`
* 出力: `qa_review_note.md`

## Human PMが確認すべきポイント

* QA status が何か
* test evidence が十分か
* coverage が unknown のままか
* `git_diff.patch` 不在なのに docs-only と過信していないか
* `policy_decision.json` が `requires_human_review` のままではないか
* `approval.json` が approval と誤読されていないか

## 承認境界

* `QA pass is not approval.`
* `Test pass is not approval.`
* `QA decision candidate is not Formal Approval.`
* `Human PM final authority remains required.`

補足:

* success 出力は approval ではありません。
* warning が出ても Human PM review は継続して必要です。

## 関連ドキュメント

* [QA Review Note Generator Design](./65_qa_review_note_generator_design.md)
* [QA Review Note Generator Design 日本語ガイド](./65_qa_review_note_generator_design_ja.md)
* [QA Review Note Sample Output Review](./67_qa_review_note_sample_output_review.md)
* [QA Review Note Sample Output Review 日本語版](./67_qa_review_note_sample_output_review_ja.md)
* [QA AI Role Completion Assessment](./68_qa_ai_role_completion_assessment.md)
* [QA AI Role Completion Assessment 日本語版](./68_qa_ai_role_completion_assessment_ja.md)
* [Sprint 14 Human PM Review Flow Understanding Guide](./90_sprint14_human_pm_review_flow_understanding_guide.md)
