> 対応英語版: [87_pm_briefing_integration_generator_usage_guide.md](./87_pm_briefing_integration_generator_usage_guide.md)
>
> この日本語版はHuman PMの理解補助を目的とした補助文書です。
> 原文の設計意味・責任分界・承認境界を置き換えません。

# PM briefing integration generator 利用ガイド 日本語版

## 概要

この文書は、AI note 統合版 `pm_review_briefing.md` を Human PM がローカル CLI で安全に生成・確認するための usage guide の日本語補助版です。

## 対応英語版

* [PM Briefing Integration Generator Usage Guide](./87_pm_briefing_integration_generator_usage_guide.md)

## この文書で理解すること

* CLI の使い方
* required / optional artifact の違い
* AI note inputs の扱い
* success / warning / error の読み方
* missing / unknown evidence と next prompt readiness の見方

## 対象artifact / generator

* `governance.pm_review_briefing_generator`
* `pm_review_briefing.md`
* `qa_review_note.md`
* `policy_review_note.md`
* `artifact_summary.md`

## Human PMが確認すべきポイント

* 出力が decision aid にとどまっているか
* warning を failure と混同していないか
* missing AI note や next prompt missing が visibility として残るか
* CLI 実行成功を approval と誤解していないか

## 承認境界

* `PM briefing generated is not approval.`
* `PM briefing integrated view is not approval.`
* `Next prompt readiness is not approval.`
* `Human PM final authority remains required.`

## 1. 前提条件

実行前に最低限確認するもの:

* `.venv\Scripts\python.exe` が存在する
* `--input` のディレクトリがある
* required artifact が読める
* output path が未作成である

英語原文どおり、`.venv\Scripts\python.exe` が無い場合は system Python にフォールバックしません。

## 2. required / optional artifact

### Required

* `runtime.json`
* `evidence.json`
* `audit_event.jsonl`
* `ai_artifact.json`
* `qa_result.json`
* `policy_decision.json`
* `approval.json`
* `human_summary.md`

### Optional

* `git_diff.patch`
* `test_result.txt`
* `review_result.json`
* `next_cline_prompt.md`
* `next_cline_prompt_draft.md`
* `qa_review_note.md`
* `policy_review_note.md`
* `artifact_summary.md`

optional が無い場合でも、出力に missing / unknown を残したまま生成継続できる設計がポイントです。

## 3. CLI

```powershell
& .venv\Scripts\python.exe -m governance.pm_review_briefing_generator --input <governance_output_dir> --output <pm_review_briefing.md>
```

この CLI は integrated PM briefing を生成しますが、approval mode ではありません。

## 4. success / warning / error

### success

* exit code `0`
* `pm_review_briefing.md` が作成される
* integrated section が含まれる

### warning

代表例:

* missing `qa_review_note.md`
* missing `policy_review_note.md`
* missing `artifact_summary.md`
* missing next prompt artifacts
* unknown status extraction

warning は Human PM 向け visibility であり、approval signal ではありません。

### error

代表例:

* input directory not found
* required artifact missing
* JSON parse failure
* forbidden content detection
* output file already exists

## 5. missing / unknown evidence

この guide の重要点は、missing / unknown を隠さないことです。

* missing AI note → evidence gap として見せる
* next prompt missing → readiness unknown / not generated として扱う
* unknown evidence → low risk にしない

## 6. safety boundary

generator は以下をしません。

* `approval.json` の生成・更新
* finalized `review_result` の確定
* next prompt の生成
* External Executor 起動
* 実 API / LLM 呼び出し

## 関連ドキュメント

* [PM Briefing Generator Integration Design 日本語版](./86_pm_briefing_generator_integration_design_ja.md)
* [PM Briefing Integration Sample Output Review 日本語版](./88_pm_briefing_integration_sample_output_review_ja.md)
* [Integrated Human PM Review Flow Assessment 日本語版](./89_integrated_human_pm_review_flow_assessment_ja.md)
* [Sprint 14 Human PM Review Flow Understanding Guide 日本語版](./90_sprint14_human_pm_review_flow_understanding_guide_ja.md)
* [Docs 65+ Localization and Link Audit](./91_docs_65_plus_localization_and_link_audit.md)
