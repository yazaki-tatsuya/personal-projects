> この文書はHuman PM向けの日本語canonical文書です。
> 以前の英語版はGit履歴で参照可能です。
> 設計意味・責任分界・承認境界は従前から変更していません。

# Summary AI artifact summary 設計

## 概要

この文書は、Summary AI が `artifact_summary.md` を通じて Governance artifact と各 AI note をどう要約するかを Human PM 向けに整理した補助文書です。

## この文書で理解すること

* Summary AI の役割
* `artifact_summary.md` の位置づけ
* missing / unknown evidence をどう扱うか
* PM Assistant AI / QA AI / Policy AI との関係

## 対象artifact / generator

* output candidate: `artifact_summary.md`
* future generator candidate: `governance.artifact_summary_generator`
* 対象 input 候補: Governance artifact と `qa_review_note.md`, `policy_review_note.md`, `pm_review_briefing.md`

## Human PMが確認すべきポイント

* Summary AI が approval engine になっていないか
* Source Artifacts / Missing or Unknown / Human PM Attention が可視化されているか
* QA / Policy / PM briefing の未確定点が残っているか
* Human PM が次に何を見るべきか示されているか

## 承認境界

* `Summary generated is not approval.` — summary 生成は承認ではありません。
* `Artifact summary is not Formal Approval.` — `artifact_summary.md` は Formal Approval ではありません。
* `QA pass is not approval.`
* `Policy pass is not approval.`
* `Human PM final authority remains required.`

## 1. Summary AI の役割

* Human PM の読む量を減らす
* 何が確認済みか、何が未確認かを短く整理する
* missing / unknown / warning を消さずに見える化する

## 2. output artifact の意味

* `artifact_summary.md` は cross-artifact summary です。
* specialist note を置き換えるものではありません。
* PM review briefing の入力候補になりえますが、PM briefing 自体ではありません。

## 3. missing / unknown の扱い

* 欠落は warning / unknown のまま残します。
* Human PM の review target として明示します。
* low risk に丸めません。

## 4. Human PM authority

* Summary AI は co-pilot 的な整理役です。
* adopt / revise / defer / reject は Human PM が決めます。

## 関連ドキュメント

* [Summary Artifact Template Design](./77_summary_artifact_template_design.md)
* [Summary Artifact Manual Sample](./78_summary_artifact_manual_sample.md)
* [Summary Artifact Generator Design](./79_summary_artifact_generator_design.md)
* [Artifact Summary Generator Usage Guide](./80_artifact_summary_generator_usage_guide.md)
* [Summary AI Role Completion Assessment](./82_summary_ai_role_completion_assessment.md)
* [Docs 65+ Localization and Link Audit](./91_docs_65_plus_localization_and_link_audit.md)
