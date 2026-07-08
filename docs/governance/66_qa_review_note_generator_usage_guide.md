> この文書はHuman PM向けの日本語canonical文書です。
> 以前の英語版はGit履歴で参照可能です。
> 設計意味・責任分界・承認境界は従前から変更していません。

# QA review note generator 利用ガイド

## 概要

この文書は、`governance/qa_review_note_generator.py` の使い方を Human PM と運用者向けに整理した日本語canonical文書です。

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
* [QA Review Note Sample Output Review](./67_qa_review_note_sample_output_review.md)
* [QA AI Role Completion Assessment](./68_qa_ai_role_completion_assessment.md)
* [Sprint 14 Human PM Review Flow Understanding Guide](./90_sprint14_human_pm_review_flow_understanding_guide.md)
