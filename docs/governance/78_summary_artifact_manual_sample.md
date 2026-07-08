> この文書はHuman PM向けの日本語canonical文書です。
> 以前の英語版はGit履歴で参照可能です。
> 設計意味・責任分界・承認境界は従前から変更していません。

# Summary artifact manual sample

## 概要

この文書は、将来の `artifact_summary.md` がどのように見えるかを Human PM 向けに示す manual sample の読み方を整理した補助文書です。

## この文書で理解すること

* manual sample の目的
* `Artifact Inventory` / `Missing evidence` / `Human PM Attention` の見方
* source artifact traceability
* sample が approval ではないこと

## 対象artifact / generator

* sample target: `artifact_summary.md`
* これは generator output ではなく manual sample です

## Human PMが確認すべきポイント

* sample が「見本」であって final decision artifact ではないこと
* missing `pm_review_briefing.md` や `review_result` 系 artifact が visible か
* QA / Policy の candidate が approval に変換されていないか
* `Source Artifacts` の traceability があるか

## 承認境界

* `Summary generated is not approval.`
* `Artifact summary is not Formal Approval.`
* `QA pass is not approval.`
* `Policy pass is not approval.`
* `Human PM final authority remains required.`

## 1. manual sample の役割

* future generator の出力イメージを固定するための見本です。
* Human PM が「どんな要約が来るべきか」を理解するための資料です。

## 2. 読みどころ

* `Artifact Inventory`: present / missing を把握する
* `Missing / Unknown Evidence`: 不足証跡を確認する
* `Risk and Attention Summary`: risk を low に丸めていないか確認する
* `Human PM Attention`: 次判断前の確認事項を把握する

## 3. sample は approval ではない

* manual sample は explanation 用です。
* `approval.json` や finalized `review_result` の代替ではありません。

## 関連ドキュメント

* [Summary Artifact Template Design](./77_summary_artifact_template_design.md)
* [Summary Artifact Generator Design](./79_summary_artifact_generator_design.md)
* [Artifact Summary Generator Usage Guide](./80_artifact_summary_generator_usage_guide.md)
* [Artifact Summary Sample Output Review](./81_artifact_summary_sample_output_review.md)
* [Summary AI Role Completion Assessment](./82_summary_ai_role_completion_assessment.md)
* [Docs 65+ Localization and Link Audit](./91_docs_65_plus_localization_and_link_audit.md)
