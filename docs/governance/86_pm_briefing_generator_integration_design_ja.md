> 対応英語版: [86_pm_briefing_generator_integration_design.md](./86_pm_briefing_generator_integration_design.md)
>
> この日本語版はHuman PMの理解補助を目的とした補助文書です。
> 原文の設計意味・責任分界・承認境界を置き換えません。

# PM briefing generator 統合設計 日本語版

## 概要

この文書は、将来 `governance/pm_review_briefing_generator.py` が AI note を読み込んで統合版 `pm_review_briefing.md` を生成する際の設計方針を説明する日本語補助版です。

## 対応英語版

* [PM Briefing Generator Integration Design](./86_pm_briefing_generator_integration_design.md)

## この文書で理解すること

* generator integration の input / output 設計
* AI note の optional loading 方針
* missing AI note を warning 扱いにする考え方
* forbidden content / restricted content concern
* generator が approval や next prompt を生成しないこと

## 対象artifact / generator

* `governance/pm_review_briefing_generator.py`
* `pm_review_briefing.md`
* `qa_review_note.md`
* `policy_review_note.md`
* `artifact_summary.md`
* `approval.json`
* `next_cline_prompt.md`
* `next_cline_prompt_draft.md`

## Human PMが確認すべきポイント

* AI note が missing でも無理に green 化していないか
* forbidden content を含む入力で停止する設計になっているか
* output が `pm_review_briefing.md` のみに限定されているか
* `PM briefing integrated view is not approval.` が維持されているか

## 承認境界

* `PM briefing generated is not approval.`
* `PM briefing integrated view is not approval.`
* `QA pass is not approval.`
* `Policy pass is not approval.`
* `Next prompt readiness is not approval.`
* `Human PM final authority remains required.`

## 1. input / output の考え方

### 入力候補

既存 Governance artifact に加えて、将来は以下を読む設計です。

* `qa_review_note.md`
* `policy_review_note.md`
* `artifact_summary.md`

### 出力

* `pm_review_briefing.md`

ここで重要なのは、generator の責務が **統合表示の生成** であって、approval artifact や next prompt artifact の生成ではないことです。

## 2. AI note は optional input

英語原文では AI note は「存在すれば読む」対象です。

つまり:

* ある → 統合 section に反映
* ない → warning として表示し、可能なら生成継続

この設計により、missing artifact を隠さず、しかし不要に hard error にもしません。

## 3. Missing / Unknown Evidence の方針

特に重要なのは以下です。

* `qa_review_note.md` missing → QA unknown
* `policy_review_note.md` missing → Policy unknown
* `artifact_summary.md` missing → summary visibility unknown
* `git_diff.patch` missing → scope uncertainty
* `test_result.txt` missing → QA evidence unknown

これらは `Missing / Unknown Evidence` と `Human PM Attention` に反映されます。

## 4. forbidden content handling

generator は入力 artifact に対して forbidden content を検知したら停止する設計です。

例:

* `raw_prompt`
* `raw_response`
* `system_prompt`
* `api_key`
* `secret`
* `.env`

これは説明文中でそれらの語を扱うことと、入力 artifact に実データとして含まれることを区別して考えます。

## 5. generator がやらないこと

以下は設計上明確に禁止されています。

* `approval.json` の生成・更新
* finalized `review_result` の確定
* `next_cline_prompt.md` / `next_cline_prompt_draft.md` の生成
* External Executor の起動
* 実 API / LLM 呼び出し
* commit / push / merge / PR

## 6. traceability と Human PM attention

統合版 PM briefing が便利でも、Human PM が根拠へ戻れないと危険です。そのため generator 設計では以下の section を重視します。

* `Source Artifact Traceability`
* `Human PM Attention Aggregated`
* `Cross-note Conflict Summary`

## 関連ドキュメント

* [AI Notes and PM Briefing Connection Design 日本語版](./83_ai_notes_pm_briefing_connection_design_ja.md)
* [PM Briefing AI Note Integration Template Design 日本語版](./84_pm_briefing_ai_note_integration_template_design_ja.md)
* [PM Briefing AI Note Integration Manual Sample 日本語版](./85_pm_briefing_ai_note_integration_manual_sample_ja.md)
* [PM Briefing Integration Generator Usage Guide 日本語版](./87_pm_briefing_integration_generator_usage_guide_ja.md)
* [PM Briefing Integration Sample Output Review 日本語版](./88_pm_briefing_integration_sample_output_review_ja.md)
* [Integrated Human PM Review Flow Assessment 日本語版](./89_integrated_human_pm_review_flow_assessment_ja.md)
