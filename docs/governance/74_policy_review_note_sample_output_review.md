> この文書はHuman PM向けの日本語canonical文書です。
> 以前の英語版はGit履歴で参照可能です。
> 設計意味・責任分界・承認境界は従前から変更していません。

# Policy review note sample output review

## 概要

この文書は、`policy_review_note.md` の sample output を Human PM がどう読むかを日本語で整理した補助レビューです。

## この文書で理解すること

* sample output の読み方
* `policy status` / `policy decision candidate` の意味
* warnings / missing evidence / unknown の見方
* `blocked` / `needs_human_review` / `ok` の違い
* sample output が approval ではないこと

## 対象artifact / generator

* sample output: `policy_review_note.md`
* generator: `governance.policy_review_note_generator`

## Human PMが確認すべきポイント

* Header に `Formal approval: not_generated` があるか
* `policy_needs_human_review_candidate` などが candidate のまま維持されているか
* warnings と Source Artifacts に missing evidence が残っているか
* prohibited operation / secret handling / approval boundary の各節が読めるか

## 承認境界

* `Policy pass is not approval.` — pass は approval ではありません。
* `Policy decision candidate is not Formal Approval.` — candidate は最終承認ではありません。
* `QA pass is not approval.` — QA pass も承認ではありません。
* `External Executor completed is not approval.` — 実行完了も承認ではありません。
* `Human PM final authority remains required.`

## 1. sample output の読み方

* sample は Human PM の review case です。
* 出力成功でも warnings が残ることがあります。
* success と approval は別物です。

## 2. 注目すべきセクション

* Header
* Executive Summary
* Policy Status Review
* Prohibited Operation Review
* Approval Boundary Review
* Human PM Attention
* Source Artifacts

## 3. status の見方

* `policy_ok_candidate`: policy 上は進められそうだが、Formal Approval ではない
* `policy_needs_human_review_candidate`: Human PM の確認が必要
* `policy_blocked_candidate`: high risk か prohibited operation 疑いが強い
* `policy_unknown_candidate`: 証跡不足などで判断保留

`blocked` / `needs_human_review` / `ok` は Human PM の review posture を整理するための表現であり、自動承認状態ではありません。

## 4. warnings / missing evidence

* missing artifact は Source Artifacts に visible のまま残すべきです。
* `git_diff.patch` がない場合、repository write evidence は `unknown` になりえます。
* unknown を low risk に丸めないことが重要です。

## 5. sample output は approval ではない

* sample output は Human PM 向け review draft です。
* `policy_review_note.md` は `approval.json` ではありません。
* final decision は Human PM が行います。

## 関連ドキュメント

* [Policy Review Note Generator Usage Guide](./73_policy_review_note_generator_usage_guide.md)
* [Policy AI Role Completion Assessment](./75_policy_ai_role_completion_assessment.md)
* [Integrated Human PM Review Flow Assessment](./89_integrated_human_pm_review_flow_assessment.md)
* [Sprint 14 Human PM Review Flow Understanding Guide](./90_sprint14_human_pm_review_flow_understanding_guide.md)
* [Docs 65+ Localization and Link Audit](./91_docs_65_plus_localization_and_link_audit.md)
