# Docs Canonicalization Plan

## 1. 目的

この plan の目的は、`docs/governance/65`〜`92` の英語版 `.md` と日本語版 `_ja.md` の二重管理を解消するための canonicalization 方針を、実移行前に明文化することである。

主目的は以下のとおり。

* docs 65〜92 の英語版 `.md` と日本語版 `_ja.md` の二重管理を解消する。
* Human PM が読むべき文書を迷わないようにする。
* README と関連リンクをシンプルにする。
* 長期保守性を上げる。

## 2. 背景

背景は以下のとおり。

* Docs Localization Task 1〜3 で 65〜90 の `_ja.md` が追加された。
* Link Cleanup Task でリンク導線が整備された。
* Link Cleanup Task 2 は方針転換により破棄された。
* その結果、理解補助としては有効だが、同じ番号に英語版と日本語版が併存する状態の整理が必要になった。

今回の plan は、Link Cleanup Task 2 の未確定変更を採用せず、より長期保守性の高い canonicalization 方針へ切り替えるための整理文書である。

## 3. 現在の課題

現在の課題は以下のとおり。

* 同じ番号に2文書ある。
* README が肥大化する。
* リンク先が英語版と日本語版に分散する。
* 片方だけ更新されるリスクがある。
* Human PM がどちらを正として読むか分かりにくい。

## 4. Canonicalization 方針

採用する canonicalization policy は以下のとおり。

* existing `.md` filename remains canonical
* content language becomes Japanese
* `_ja.md` files are removed after migration
* English original is preserved by Git history
* README points to canonical `.md`
* internal links point to canonical `.md`
* `_ja.md` links are removed or redirected to `.md`
* migration is phased, not big-bang

補足:

* canonical / master として残すのは既存の `.md` filename である。
* Human PM 向けの正本は、将来的に `.md` の日本語本文となる。
* `_ja.md` は移行完了後に削除対象とするが、今回の Task では削除しない。

## 5. 採用する最終形

最終的に採用する document shape の例は以下のとおり。

現状:

```text
65_qa_review_note_generator_design.md      # English (historical shape before canonicalization)
```

移行後:

```text
65_qa_review_note_generator_design.md      # Japanese canonical document
```

この最終形では、Human PM は既存 `.md` を読めばよく、README や内部リンクも canonical `.md` に一本化される。

## 6. 採用しない方針

今回採用しない方針は以下のとおり。

* 英語版 `.md` の削除のみ
* 英語版を別フォルダへ退避
* `_ja.md` を canonical として残す
* 65〜92 または 65〜93 を一括で全移行する big-bang migration
* README を大幅再構成すること
* Git history 以外に英語版コピーを大量保持すること

これらは、リンク導線の複雑化、レビュー差分の肥大化、保守負荷の増大、または canonical path の不統一を招くため採用しない。

## 7. 移行対象範囲

今回の確認結果では、65〜90 は `.md` と `_ja.md` の両方が存在し、91〜92 は `.md` のみが存在した。`93_repo_file_artifact_reference_linkification_report.md` は現時点では存在しない。

対象範囲は以下のとおり。

* `docs/governance/65`〜`92`
* もし `93_repo_file_artifact_reference_linkification_report.md` が存在しない場合、93は対象外として扱う
* もし将来93が作成される場合は、その時点で同じcanonical方針を適用する

段階は以下のとおり。

* Wave 1: 65〜72
* Wave 2: 73〜82
* Wave 3: 83〜92
* Optional: 54〜64など、既に日本語中心だがリンクUXの改善対象となる docs

## 8. 移行順序

推奨する移行順序は以下のとおり。

1. Plan作成
2. Wave 1として65〜72を試験移行
3. リンク検査
4. README重複削除
5. pytest回帰確認
6. Human PM review
7. 問題なければWave 2 / Wave 3へ展開

この順序により、一括 migration ではなく small-batch review を維持できる。

## 9. 65〜72 試験移行の方針

次 Task 候補は以下のとおり。

```text
Sprint 14 Docs Canonicalization Wave 1: migrate docs 65-72 to Japanese canonical md
```

Wave 1 でやること:

* 65〜72の既存 `.md` を日本語版内容へ置き換える
* 65〜72の `_ja.md` を削除する
* READMEから 65〜72 `_ja.md` 参照を削除する
* READMEは canonical `.md` のみを残す
* 65〜72内外の `_ja.md` リンクを `.md` へ更新する
* broken internal links を0にする
* pytestを実行する
* changes.diffを作成する

Wave 1 でやらないこと:

* 73以降の移行
* 実装変更
* schema変更
* examples / runs変更
* artifact生成
* 英語原文の別コピー作成

## 10. リンク更新方針

リンク更新方針は以下のとおり。

* `_ja.md` へのリンクは、移行後 canonical `.md` へ張り替える
* 実在しない生成artifact名へはリンクしない
* code block / CLI / JSON / sample output 内は原則変更しない
* 同じ `docs/governance` 配下では `./filename.md`
* repo fileへのリンクは相対パスで存在確認する
* broken internal links must be 0

## 11. README更新方針

README 更新方針は以下のとおり。

* READMEでは canonical `.md` のみを主導線とする
* `_ja.md` の一覧は段階的に削除する
* 移行中の混在状態は必要最小限にする
* READMEの大幅再構成は別Taskにする

今回の Task では、README には plan 文書への参照と canonicalization の一文のみを最小追記する。

## 12. Git history による英語原文保持

英語原文保持の考え方は以下のとおり。

* 英語版を現在のファイルとして残さなくても、Git historyで参照できる
* 移行commitのメッセージで「英語原文はGit historyで保持」と明記する
* 重要な場合は tag や commit hash を後続で記録することも検討可能
* ただし今回Planではtag作成はしない

## 13. リスクと軽減策

想定リスクと軽減策は以下のとおり。

* リンク切れリスク
  * Wave分割
  * broken internal links検査
* README重複リスク
  * README の重複削除を各 Wave の作業に含める
* 英語原文参照性低下リスク
  * Git history を保持し、移行commit messageで方針を明記する
* 一括移行による大差分リスク
  * まず65〜72で試験
  * Wave分割で段階展開する
* Human PMが差分レビューしにくくなるリスク
  * pytest回帰
  * changes.diff確認
  * Human PM review を各 Wave の完了条件に含める

## 14. Acceptance Criteria

この plan は以下を満たすとき受け入れ可能とする。

* canonicalization planが作成されている
* `.md` canonical / `_ja.md` removal 方針が明記されている
* Wave 1 / 2 / 3 の移行順序が明記されている
* 65〜72試験移行の次Taskが定義されている
* 今回は実移行・削除をしていない
* Link Cleanup Task 2 の未確定変更は破棄されている
* Human PM final authorityを維持している

## 15. Safety Boundary Confirmation

以下の safety boundary を維持する。

* Canonicalization planning is not approval.
* Documentation migration is not Formal Approval.
* Human PM final authority remains required.
* No implementation behavior was changed.
* No runtime behavior was changed.
* No API / LLM call was executed.
* No External Executor was launched.
* No production operation was performed.

加えて、本 plan の作成自体は承認行為ではなく、External Executor completed ≠ approval など既存の承認境界を変更しない。

## 16. Wave 1 Execution Status

Wave 1 was executed after this plan as:

* [Docs Canonicalization Wave 1 Report](./95_docs_canonicalization_wave1_report.md)

Wave 1 migrated docs 65-72 to Japanese canonical `.md` files and removed the corresponding `_ja.md` files. Wave 2 migrated docs 73-82 to Japanese canonical `.md` files and removed the corresponding `_ja.md` files.

## 16.1 Wave 3 Execution Status

Wave 3 was executed after Wave 2 as:

* [Docs Canonicalization Wave 3 Report](./97_docs_canonicalization_wave3_report.md)

Wave 3 migrated docs 83-90 to Japanese canonical `.md` files, removed the corresponding `_ja.md` files, and converted docs 91-92 into Japanese canonical `.md` documents.

## 17. Recommended Next Step

推奨する次 Task は以下のとおり。

```text
Sprint 14 hands-on practice session
Sprint 15 / Phase 4 Task 1: Multi-agent coordination design
```
