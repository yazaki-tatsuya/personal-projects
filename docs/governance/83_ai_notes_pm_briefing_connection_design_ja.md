> 対応英語版: [83_ai_notes_pm_briefing_connection_design.md](./83_ai_notes_pm_briefing_connection_design.md)
>
> この日本語版はHuman PMの理解補助を目的とした補助文書です。
> 原文の設計意味・責任分界・承認境界を置き換えません。

# AI notes と PM briefing 接続設計 日本語版

## 概要

この文書は、`qa_review_note.md`、`policy_review_note.md`、`artifact_summary.md` を `pm_review_briefing.md` にどう接続して Human PM の判断補助に使うかを整理した日本語補助版です。

PM briefing は Human PM 向けの **integration surface** ですが、QA / Policy / Summary の specialist note を置き換えるものではありません。

## 対応英語版

* [AI Notes and PM Briefing Connection Design](./83_ai_notes_pm_briefing_connection_design.md)

## この文書で理解すること

* QA / Policy / Summary の AI note を PM briefing にどう接続するか
* PM briefing を Human PM 向け統合ビューとして扱う意味
* source artifact traceability を維持する理由
* missing / unknown evidence を low risk に丸めてはいけない理由
* PM briefing が approval ではないこと

## 対象artifact / generator

* `pm_review_briefing.md`
* `qa_review_note.md`
* `policy_review_note.md`
* `artifact_summary.md`
* `governance/pm_review_briefing_generator.py`
* `governance/qa_review_note_generator.py`
* `governance/policy_review_note_generator.py`
* `governance/artifact_summary_generator.py`

## Human PMが確認すべきポイント

* PM briefing が QA / Policy / Summary note を隠していないか
* `missing` / `unknown` evidence が積極的に可視化されているか
* QA pass や Policy pass が approval と誤読されない構造になっているか
* source artifact へ戻る導線が残っているか
* Human PM final authority が最後まで維持されているか

## 承認境界

* `PM briefing generated is not approval.` — PM briefing が生成されても承認ではありません。
* `PM briefing integrated view is not approval.` — 統合ビュー化されても Formal Approval にはなりません。
* `Summary generated is not approval.`
* `Artifact summary is not Formal Approval.`
* `QA pass is not approval.`
* `Policy pass is not approval.`
* `QA / Policy decision candidates are not Formal Approval.`
* `External Executor completed is not approval.`
* `Human PM final authority remains required.`

## 1. 接続設計の位置づけ

PM briefing は Human PM が最初に読む **統合入口** です。ただし、単一の真実の源泉ではありません。あくまで以下を見やすく並べ直すための補助層です。

* task / run context
* change / scope の概況
* QA 観点の要点
* Policy 観点の要点
* artifact summary の要点
* missing / unknown evidence
* Human PM attention

## 2. PM briefing が置き換えないもの

PM briefing は次を置き換えません。

* `qa_review_note.md`
* `policy_review_note.md`
* `artifact_summary.md`
* Human PM judgment

つまり、PM briefing は「読む順番」と「次に確認すべきもの」を整理する資料であり、specialist note の内容を上書きするものではありません。

## 3. AI note と PM briefing の関係

### QA note

* 品質・テスト・scope・summary consistency の specialist note
* PM briefing は主要論点を要約できる
* unresolved QA issue は PM briefing 上でも隠さない

### Policy note

* policy・禁止事項・approval boundary・dangerous operation・secret handling の specialist note
* PM briefing は要点を抜粋できる
* `needs_human_review` や `blocked` を安全側に丸めない

### Artifact summary

* Governance artifact と各 AI note の visibility layer
* PM briefing の入力候補になる
* ただし `artifact_summary.md` そのものが approval artifact になるわけではない

## 4. missing / unknown evidence の扱い

英語原文の重要点は、**unknown や missing を low risk に丸めない** ことです。

具体例:

* `git_diff.patch` missing → scope unknown
* `test_result.txt` missing → QA evidence unknown
* `policy_review_note.md` missing → policy review unknown
* `artifact_summary.md` missing → summary visibility unknown

これらは「問題なし」に変換せず、そのまま Human PM に見せます。

## 5. contradiction と escalation

代表例:

* QA result は `passed` だが QA note に unresolved issue がある
* Policy decision は `ok` だが Policy note に approval boundary concern がある
* artifact summary は missing evidence を示しているのに PM briefing が ready と見せている

このとき重要なのは、**矛盾を消さない** ことです。矛盾は Human PM Attention に上げ、必要に応じて source artifact まで戻ります。

## 6. source artifact traceability

各結論は元根拠に戻れる必要があります。

* QA conclusion → `qa_review_note.md`, `qa_result.json`, `test_result.txt`
* Policy conclusion → `policy_review_note.md`, `policy_decision.json`
* Summary conclusion → `artifact_summary.md`
* Scope conclusion → `git_diff.patch`
* Approval boundary → `approval.json`, `policy_decision.json`, `policy_review_note.md`

PM briefing integrated view が便利でも、traceability を失うと Human PM が最終判断できません。

## 7. Human PM の最終権限

この接続設計の最重要点は、Human PM が最後の判断者であり続けることです。

* PM briefing は decision support
* QA / Policy / Summary note は specialist support
* approval / next task decision / next prompt adoption は Human PM が決める

したがって、`PM briefing generated is not approval.` と `PM briefing integrated view is not approval.` は必ず維持します。

## 関連ドキュメント

* [Human PM Assisted AI Team Role Design](./54_human_pm_assisted_ai_team_role_design.md)
* [PM Assistant AI Role Completion Assessment](./61_pm_assistant_ai_role_completion_assessment.md)
* [QA AI Role Completion Assessment 日本語版](./68_qa_ai_role_completion_assessment_ja.md)
* [Policy AI Role Completion Assessment 日本語版](./75_policy_ai_role_completion_assessment_ja.md)
* [Summary AI Role Completion Assessment 日本語版](./82_summary_ai_role_completion_assessment_ja.md)
* [PM Briefing AI Note Integration Template Design 日本語版](./84_pm_briefing_ai_note_integration_template_design_ja.md)
* [PM Briefing Generator Integration Design 日本語版](./86_pm_briefing_generator_integration_design_ja.md)
* [Integrated Human PM Review Flow Assessment 日本語版](./89_integrated_human_pm_review_flow_assessment_ja.md)
* [Docs 65+ Localization and Link Audit](./91_docs_65_plus_localization_and_link_audit.md)
