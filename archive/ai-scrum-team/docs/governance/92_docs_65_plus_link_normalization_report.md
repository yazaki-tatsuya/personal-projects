# Docs 65+ Link Normalization Report

> この文書はHuman PM向けの日本語canonical文書です。
> 以前の英語版はGit履歴で参照可能です。
> 設計意味・責任分界・承認境界は従前から変更していません。

## 1. Purpose

この report は、Sprint 14 の docs link cleanup と、その後の canonicalization 後に必要となる link normalization の考え方を記録するための文書です。

主目的は以下のとおりです。

* `_ja.md` 併存時代の暫定導線を整理する。
* canonicalization 後は既存 `.md` を主導線にすることを明記する。
* 削除済み `_ja.md` へのリンクを canonical `.md` へ張り替える方針を残す。
* broken internal links = 0 を維持することを確認する。

## 2. Scope

この report の対象範囲は以下です。

* `docs/governance/65_*.md` 〜 `docs/governance/92_*.md`
* `README.md`
* [Docs 65+ Localization and Link Audit](./91_docs_65_plus_localization_and_link_audit.md)
* [Docs Canonicalization Plan](./94_docs_canonicalization_plan.md)
* [Docs Canonicalization Wave 3 Report](./97_docs_canonicalization_wave3_report.md)

## 3. Non-goals

この report 自体では以下を行いません。

* 設計意味の変更
* 承認境界の変更
* 実装変更
* テスト変更
* schema / example / run artifact の変更
* 実API / LLM 呼び出し
* External Executor の起動

## 4. Link Normalization Policy

link normalization policy は以下のとおりです。

* 既存 cross-document reference は、実在が確認できる Markdown 文書だけを相対リンクへ正規化する。
* 同じ `docs/governance` ディレクトリ内は `./filename.md` を使う。
* canonicalization 前の `_ja.md` 導線は暫定措置として扱う。
* canonicalization 後は既存 `.md` が primary path である。
* 削除済み `_ja.md` への Markdown link は canonical `.md` に張り替える。
* generated artifact name は存在しないファイルへ直接リンクしない。
* code block / CLI / JSON / sample output 内のファイル名は原則リンク化しない。

推奨スタイル:

```markdown
[Integrated Human PM Review Flow Assessment](./89_integrated_human_pm_review_flow_assessment.md)
```

## 5. Historical Note

`_ja.md` 併存時代の link normalization は、Human PM が日本語文書へ到達しやすくするための暫定導線でした。

Wave 1〜Wave 3 の canonicalization 後は方針が変わり、以下を採用します。

* 65〜90 は canonical `.md` を参照する。
* 91 / 92 は `.md only / canonical` として運用する。
* 93 は not created のためリンク対象にしない。

## 6. Files Updated in the Historical Cleanup

link cleanup と canonicalization 後の link normalization で重要だったファイルは以下です。

| File | Update type | Notes |
| --- | --- | --- |
| `README.md` | index update | governance docs 一覧を canonical `.md` 中心に整理 |
| `docs/governance/83_ai_notes_pm_briefing_connection_design.md` | canonical link update | related docs を canonical `.md` へ統一 |
| `docs/governance/84_pm_briefing_ai_note_integration_template_design.md` | canonical link update | related docs を canonical `.md` へ統一 |
| `docs/governance/85_pm_briefing_ai_note_integration_manual_sample.md` | canonical link update | related docs を canonical `.md` へ統一 |
| `docs/governance/86_pm_briefing_generator_integration_design.md` | canonical link update | related docs を canonical `.md` へ統一 |
| `docs/governance/87_pm_briefing_integration_generator_usage_guide.md` | canonical link update | related docs を canonical `.md` へ統一 |
| `docs/governance/88_pm_briefing_integration_sample_output_review.md` | canonical link update | related docs を canonical `.md` へ統一 |
| `docs/governance/89_integrated_human_pm_review_flow_assessment.md` | canonical link update | related docs を canonical `.md` へ統一 |
| `docs/governance/90_sprint14_human_pm_review_flow_understanding_guide.md` | canonical link update | related docs を canonical `.md` へ統一 |
| `docs/governance/91_docs_65_plus_localization_and_link_audit.md` | audit refresh | canonicalization state を更新 |
| `docs/governance/92_docs_65_plus_link_normalization_report.md` | canonical refresh | 本文書を日本語 canonical 文書として整備 |
| `docs/governance/94_docs_canonicalization_plan.md` | plan update | Wave 3 実施状況を最小追記 |
| `docs/governance/97_docs_canonicalization_wave3_report.md` | new report | Wave 3 実施結果を記録 |

## 7. Link Validation Result

canonicalization 後の想定結果は以下です。

* `broken_internal_links = 0`
* 削除済み 83〜90 `_ja.md` への参照は 0
* 65〜90 の `_ja.md` 残存は 0

この結果が崩れた場合は、追加変更の前に再監査が必要です。

## 8. Remaining Items

後続 Task に残すものは以下です。

* 98 以降の新規 docs に対する同方針の継続適用
* code block / CLI / JSON / sample output 内の非リンク文字列の必要時見直し
* hands-on practice session での運用導線確認

## 9. Safety Boundary Confirmation

以下の safety boundary は変更しません。

* Link cleanup / documentation migration is not approval.
* PM briefing generated is not approval.
* PM briefing integrated view is not approval.
* Next prompt readiness is not approval.
* External Executor completed is not approval.
* QA pass is not approval.
* Policy pass is not approval.
* Human PM final authority remains required.
* No implementation behavior was changed.
* No runtime behavior was changed.

## 10. Acceptance Criteria

この report は以下を満たすときに有効です。

* canonicalization 後は既存 `.md` が主導線であることが明記されている。
* 削除済み `_ja.md` への Markdown link を canonical `.md` へ張り替える方針が明記されている。
* generated artifact name を存在しないファイルへ直接リンクしない方針が明記されている。
* broken internal links = 0 を維持することが明記されている。
* Human PM authority boundary が明示されている。
* No implementation behavior was changed. が維持されている。

## 11. Canonicalization Follow-up

canonicalization follow-up は以下です。

* [Docs Canonicalization Plan](./94_docs_canonicalization_plan.md)
* [Docs Canonicalization Wave 3 Report](./97_docs_canonicalization_wave3_report.md)

Wave 3 により、83〜90 の `_ja.md` は削除され、91 / 92 は `.md only` のまま日本語canonical文書として整備されました。英語原文は Git history で参照可能です。

## 12. Recommended Next Step

推奨する次の候補は以下です。

1. `Sprint 14 hands-on practice session`
2. `Sprint 15 / Phase 4 Task 1: Multi-agent coordination design`
