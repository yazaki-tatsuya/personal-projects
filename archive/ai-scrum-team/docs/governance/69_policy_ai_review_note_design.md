> この文書はHuman PM向けの日本語canonical文書です。
> 以前の英語版はGit履歴で参照可能です。
> 設計意味・責任分界・承認境界は従前から変更していません。

# Policy AI review note 設計

## 概要

この文書は、Policy AI が Human PM 向けに `policy_review_note.md` を準備するための設計意図を整理した日本語canonical文書です。

## この文書で理解すること

* Policy AI が何を review するか
* policy / prohibited operation / approval boundary をどう扱うか
* `policy_review_note.md` の位置づけ
* Human PM の確認ポイント

## 対象artifact / generator

* 将来の出力: `policy_review_note.md`
* 入力候補: `policy_decision.json`, `approval.json`, `audit_event.jsonl`, `git_diff.patch`, `human_summary.md`

## Human PMが確認すべきポイント

* `approval.json` や `policy_decision.json` が approval と誤読されていないか
* prohibited operation の痕跡がないか
* restricted credential content concern が上がっていないか
* `.env` / secret / token / raw prompt 系の混入疑いがないか
* External Executor completed を authority claim として扱っていないか

## 承認境界

* `Policy pass is not approval.`
* `Policy decision candidate is not Formal Approval.`
* `Human PM final authority remains required.`

補足:

* Policy AI は policy-oriented decision material を整理するだけで、承認者ではありません。
* `policy_review_note.md` は review support material です。

## 関連ドキュメント

* [Human PM Assisted AI Team Role Design](./54_human_pm_assisted_ai_team_role_design.md)
* [QA AI Role Completion Assessment](./68_qa_ai_role_completion_assessment.md)
* [Policy Review Note Template Design](./70_policy_review_note_template_design.md)
* [Policy Review Note Manual Sample](./71_policy_review_note_manual_sample.md)
* [Policy Review Note Generator Design](./72_policy_review_note_generator_design.md)
* [AI Notes and PM Briefing Connection Design](./83_ai_notes_pm_briefing_connection_design.md)
