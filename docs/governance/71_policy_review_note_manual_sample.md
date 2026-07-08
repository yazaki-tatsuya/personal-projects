> この文書はHuman PM向けの日本語canonical文書です。
> 以前の英語版はGit履歴で参照可能です。
> 設計意味・責任分界・承認境界は従前から変更していません。

# Policy review note manual sample

## 概要

この文書は、将来の `policy_review_note.md` が Human PM からどのように見えるべきかを読み解くための日本語canonical文書です。

## この文書で理解すること

* manual sample の読み方
* `Policy status` / `Policy decision candidate` / risk の違い
* `blocked` / `needs_human_review` / `ok` の違い
* Human PM がどこを見るか

## 対象artifact / generator

* review 対象: 手動作成された `policy_review_note.md` サンプル
* 位置づけ: generator 実装前の Human PM 向け出力イメージ

## Human PMが確認すべきポイント

* External Executor completed を approval と誤読していないか
* QA pass を approval と誤読していないか
* `policy_needs_human_review_candidate` を final decision と誤解していないか
* `git_diff.patch` missing によって scope evidence が弱いことを理解しているか
* `next_cline_prompt.md` missing から勝手に次アクションを推測していないか

## 承認境界

* `Policy decision candidate is not Formal Approval.`
* `Policy pass is not approval.`
* `External Executor completed is not approval.`
* `QA pass is not approval.`
* `Human PM final authority remains required.`

補足:

* sample は Human PM review aid であり、approval artifact ではありません。
* `needs_human_review` は block と同義ではありません。

## 関連ドキュメント

* [Policy AI Review Note Design](./69_policy_ai_review_note_design.md)
* [Policy Review Note Template Design](./70_policy_review_note_template_design.md)
* [Policy Review Note Generator Design](./72_policy_review_note_generator_design.md)
* [Policy AI Role Completion Assessment](./75_policy_ai_role_completion_assessment.md)
* [Integrated Human PM Review Flow Assessment](./89_integrated_human_pm_review_flow_assessment.md)
