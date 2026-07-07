> 対応英語版: [80_artifact_summary_generator_usage_guide.md](./80_artifact_summary_generator_usage_guide.md)
>
> この日本語版はHuman PMの理解補助を目的とした補助文書です。
> 原文の設計意味・責任分界・承認境界を置き換えません。

# Artifact summary generator 利用ガイド 日本語版

## 概要

この文書は、`governance/artifact_summary_generator.py` を安全に使い、`artifact_summary.md` を Human PM review material として読むための補助ガイドです。

## 対応英語版

* [Artifact Summary Generator Usage Guide](./80_artifact_summary_generator_usage_guide.md)

## この文書で理解すること

* CLI 利用方法
* input / output の意味
* success / warning / error の読み方
* cleanup や forbidden content の扱い
* summary が approval ではないこと

## 対象artifact / generator

* generator: `governance.artifact_summary_generator`
* 出力: `artifact_summary.md`
* 入力候補: Governance artifact と `qa_review_note.md`, `policy_review_note.md`, `pm_review_briefing.md`

## Human PMが確認すべきポイント

* `artifact_summary.md` が Header から非承認境界を示しているか
* warnings に missing / unknown が残っているか
* QA / Policy / PM Briefing summary が approval 扱いになっていないか
* cleanup や sample artifact 一時生成の文脈が本番 artifact 残置を含意していないか

## 承認境界

* `Summary generated is not approval.`
* `Artifact summary is not Formal Approval.`
* `QA pass is not approval.`
* `Policy pass is not approval.`
* `Human PM final authority remains required.`

## 1. 前提

* repository root で実行する
* `.venv\Scripts\python.exe` を使う
* `.venv\Scripts\python.exe` がなければ停止する

## 2. CLI

```powershell
& .venv\Scripts\python.exe -m governance.artifact_summary_generator --input <governance_output_dir> --output <artifact_summary.md>
```

* `--input`: Governance artifact directory
* `--output`: 生成する `artifact_summary.md`

## 3. Success / Warning / Error

### Success

* exit code `0`
* `Artifact summary generated.`
* `Warnings: <count>`

### Warning

* `artifact_missing`
* `key_note_missing`
* `git_diff_missing`
* `test_result_missing`
* `approval_status_unknown`

warning は approval でも pass でもありません。

### Error

* input directory missing
* JSON parse failure
* output file already exists
* forbidden content detected

## 4. cleanup / safety

* sample artifact は恒久保存しません。
* `raw prompt / raw response / system prompt / secret / token / .env` は保存しません。

## 5. Human PM authority

* generator output は decision support only です。
* Human PM が continuation / escalation / defer / reject を判断します。

## 関連ドキュメント

* [Summary Artifact Generator Design](./79_summary_artifact_generator_design.md)
* [Summary Artifact Generator Design 日本語版](./79_summary_artifact_generator_design_ja.md)
* [Artifact Summary Sample Output Review](./81_artifact_summary_sample_output_review.md)
* [Artifact Summary Sample Output Review 日本語版](./81_artifact_summary_sample_output_review_ja.md)
* [Summary AI Role Completion Assessment](./82_summary_ai_role_completion_assessment.md)
* [Summary AI Role Completion Assessment 日本語版](./82_summary_ai_role_completion_assessment_ja.md)
* [Docs 65+ Localization and Link Audit](./91_docs_65_plus_localization_and_link_audit.md)
