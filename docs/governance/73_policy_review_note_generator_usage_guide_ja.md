> 対応英語版: [73_policy_review_note_generator_usage_guide.md](./73_policy_review_note_generator_usage_guide.md)
>
> この日本語版はHuman PMの理解補助を目的とした補助文書です。
> 原文の設計意味・責任分界・承認境界を置き換えません。

# Policy review note generator 利用ガイド 日本語版

## 概要

この文書は、`governance/policy_review_note_generator.py` を安全に利用し、`policy_review_note.md` を Human PM 向けの判断材料として読むための補助ガイドです。

## 対応英語版

* [Policy Review Note Generator Usage Guide](./73_policy_review_note_generator_usage_guide.md)

## この文書で理解すること

* `policy_review_note.md` の入力と出力
* CLI 利用方法
* success / warning / error の見方
* missing evidence と forbidden content の扱い
* Human PM の承認境界

## 対象artifact / generator

* generator: `governance.policy_review_note_generator`
* 出力: `policy_review_note.md`
* 主な入力候補: `runtime.json`, `evidence.json`, `ai_artifact.json`, `qa_result.json`, `policy_decision.json`, `approval.json`, `audit_event.jsonl`, `human_summary.md`, `git_diff.patch`, `test_result.txt`

## Human PMが確認すべきポイント

* `policy status` と `policy decision candidate` が approval と混同されていないか
* warning / missing / unknown が隠されていないか
* prohibited operation や restricted credential content concern がないか
* `forbidden content` 検知時に停止すべきケースを warning 扱いしていないか
* `next_cline_prompt.md` が存在しても自動投入や自動承認を含意していないか

## 承認境界

* `Policy pass is not approval.` — Policy pass は approval ではありません。
* `Policy decision candidate is not Formal Approval.` — candidate は Human PM の最終承認を置き換えません。
* `External Executor completed is not approval.` — 実行完了は承認ではありません。
* `Human PM final authority remains required.` — Human PM の最終判断は必須です。

補足:

* generator の success は「`policy_review_note.md` を作れた」ことだけを示します。
* output は Human PM 向け decision aid であり、Formal Approval ではありません。
* generator は `approval.json` を生成・更新せず、`review_result` も確定しません。

## 1. 使い方の要点

* 実行は repository root で行います。
* `.venv\Scripts\python.exe` を使います。
* `.venv\Scripts\python.exe` がなければ停止し、system Python では代替しません。
* 入力は正規化済みの Governance artifact directory です。

## 2. CLI

```powershell
& .venv\Scripts\python.exe -m governance.policy_review_note_generator --input <governance_output_dir> --output <policy_review_note.md>
```

* `--input`: Governance artifact directory
* `--output`: 生成する `policy_review_note.md`

## 3. Success / Warning / Error

### Success

* exit code `0`
* `Policy review note generated.` が表示される
* warning 件数が表示される場合がある

### Warning

* `artifact_missing`
* `git_diff_missing`
* `policy_status_unknown`
* `approval_status_unknown`

warning は pass や approval を意味しません。warning があっても Human PM review は必要です。

### Error

* input directory がない
* JSON parse failure
* output file already exists
* forbidden content detected

`forbidden content` は warning ではなく error です。`raw_prompt`, `raw_response`, `system_prompt`, `secret`, `token`, `.env` などは保存しません。

## 4. Missing / Unknown Evidence

* missing / unknown evidence は見える形で残します。
* 欠落を low risk に丸めません。
* `git_diff.patch` や `audit_event.jsonl` がない場合、証跡不足として Human PM が再確認すべきです。

## 5. Human PM final authority

* generator は Policy AI 向け材料整理 utility です。
* Human PM が adopt / revise / defer / reject を決めます。
* output は approval でも final review でもありません。

## 関連ドキュメント

* [Policy Review Note Generator Design](./72_policy_review_note_generator_design.md)
* [Policy Review Note Generator Design 日本語版](./72_policy_review_note_generator_design_ja.md)
* [Policy Review Note Sample Output Review](./74_policy_review_note_sample_output_review.md)
* [Policy Review Note Sample Output Review 日本語版](./74_policy_review_note_sample_output_review_ja.md)
* [Policy AI Role Completion Assessment](./75_policy_ai_role_completion_assessment.md)
* [Policy AI Role Completion Assessment 日本語版](./75_policy_ai_role_completion_assessment_ja.md)
* [Summary AI Role Completion Assessment](./82_summary_ai_role_completion_assessment.md)
* [Docs 65+ Localization and Link Audit](./91_docs_65_plus_localization_and_link_audit.md)
