> 対応英語版: [72_policy_review_note_generator_design.md](./72_policy_review_note_generator_design.md)
>
> この日本語版はHuman PMの理解補助を目的とした補助文書です。
> 原文の設計意味・責任分界・承認境界を置き換えません。

# Policy review note generator 設計 日本語版

## 概要

この文書は、将来の `Policy review note generator` がどのような入力を読み、どのような方針で `policy_review_note.md` を生成支援するかを、日本語で整理した補助文書です。

## 対応英語版

* [Policy Review Note Generator Design](./72_policy_review_note_generator_design.md)

## この文書で理解すること

* generator の input / output
* forbidden content / restricted content concern の扱い
* warning / error behavior の設計方針
* Human PM authority boundary

## 対象artifact / generator

* 将来 generator: `governance.policy_review_note_generator`
* 想定出力: `policy_review_note.md`
* 主な入力候補: `policy_decision.json`, `approval.json`, `audit_event.jsonl`, `git_diff.patch`, `human_summary.md`, `next_cline_prompt.md`, `next_cline_prompt_draft.md`

## Human PMが確認すべきポイント

* `policy_decision.json` の status 導出が妥当か
* `approval.json` が approval confusion を起こしていないか
* prohibited operation signal がないか
* Azure / SaaS / DB / production signal がないか
* `next_cline_prompt*.md` が存在しても自動投入扱いになっていないか

## 承認境界

* `Policy pass is not approval.`
* `Policy decision candidate is not Formal Approval.`
* `External Executor completed is not approval.`
* `Review ok is not approval.`
* `Human PM final authority remains required.`

補足:

* generator は `policy_review_note.md` を支援生成するが、承認者ではありません。
* forbidden content 疑いは warning ではなく error / escalation 側で扱う前提です。

## 関連ドキュメント

* [Policy AI Review Note Design](./69_policy_ai_review_note_design.md)
* [Policy AI Review Note Design 日本語版](./69_policy_ai_review_note_design_ja.md)
* [Policy Review Note Template Design](./70_policy_review_note_template_design.md)
* [Policy Review Note Template Design 日本語版](./70_policy_review_note_template_design_ja.md)
* [Policy Review Note Manual Sample](./71_policy_review_note_manual_sample.md)
* [Policy Review Note Manual Sample 日本語版](./71_policy_review_note_manual_sample_ja.md)
* [Policy AI Role Completion Assessment](./75_policy_ai_role_completion_assessment.md)
* [Summary AI Role Completion Assessment](./82_summary_ai_role_completion_assessment.md)
* [AI Notes and PM Briefing Connection Design](./83_ai_notes_pm_briefing_connection_design.md)
* [Sprint 14 Human PM Review Flow Understanding Guide](./90_sprint14_human_pm_review_flow_understanding_guide.md)
