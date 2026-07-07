> 対応英語版: [79_summary_artifact_generator_design.md](./79_summary_artifact_generator_design.md)
>
> この日本語版はHuman PMの理解補助を目的とした補助文書です。
> 原文の設計意味・責任分界・承認境界を置き換えません。

# Summary artifact generator 設計 日本語版

## 概要

この文書は、将来の `governance/artifact_summary_generator.py` がどのような input / output / validation 方針で `artifact_summary.md` を生成するかを日本語で整理した補助文書です。

## 対応英語版

* [Summary Artifact Generator Design](./79_summary_artifact_generator_design.md)

## この文書で理解すること

* generator の responsibility
* input / output
* missing / unknown / forbidden content handling
* Human PM authority boundary

## 対象artifact / generator

* future generator: `governance.artifact_summary_generator`
* 想定出力: `artifact_summary.md`
* 主な入力候補: `runtime.json`, `evidence.json`, `ai_artifact.json`, `qa_result.json`, `policy_decision.json`, `approval.json`, `qa_review_note.md`, `policy_review_note.md`, `pm_review_briefing.md`, `git_diff.patch`, `test_result.txt`

## Human PMが確認すべきポイント

* generator が summary utility の範囲を超えていないか
* missing / unknown evidence が消されていないか
* forbidden content detected が error 扱いになっているか
* QA / Policy / PM briefing の specialist note 不在時に `unknown` が維持されるか

## 承認境界

* `Summary generated is not approval.`
* `Artifact summary is not Formal Approval.`
* `QA pass is not approval.`
* `Policy pass is not approval.`
* `Human PM final authority remains required.`

## 1. generator の役割

* Governance artifact と各 AI note を読む
* `artifact_summary.md` を Human PM readable に構成する
* visibility を高める
* approval は行わない

## 2. error / warning の基本方針

* artifact missing のみなら通常は warning
* parse failure は error
* forbidden content suspicion は error または critical escalation
* unknown は low risk に丸めない

## 3. forbidden / restricted content

* `raw_prompt`, `raw_response`, `system_prompt`, `secret`, `token`, `.env` などは保存しない
* これらが body に含まれるなら output を作らず停止する設計です

## 4. output は approval ではない

* output は Human PM 向け summary artifact です
* `approval.json` を更新せず、`review_result` を確定しません

## 関連ドキュメント

* [Summary AI Artifact Summary Design 日本語版](./76_summary_ai_artifact_summary_design_ja.md)
* [Summary Artifact Template Design 日本語版](./77_summary_artifact_template_design_ja.md)
* [Summary Artifact Manual Sample 日本語版](./78_summary_artifact_manual_sample_ja.md)
* [Artifact Summary Generator Usage Guide](./80_artifact_summary_generator_usage_guide.md)
* [Artifact Summary Generator Usage Guide 日本語版](./80_artifact_summary_generator_usage_guide_ja.md)
* [Artifact Summary Sample Output Review 日本語版](./81_artifact_summary_sample_output_review_ja.md)
* [Summary AI Role Completion Assessment 日本語版](./82_summary_ai_role_completion_assessment_ja.md)
* [Docs 65+ Localization and Link Audit](./91_docs_65_plus_localization_and_link_audit.md)
