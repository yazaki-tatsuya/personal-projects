# Needs Fix / Stop Next Prompt Policy

## 1. この文書の目的

* `decision = needs_fix` / `stop` の場合の next prompt 方針を整理する。
* `ok` パターンとは違い、単純に次Taskへ進まないことを明確にする。
* 今回は実装ではなく方針整理である。
* 次Taskで手動サンプルを作る前提を整える。

## 2. ok パターンとの違い

| decision    | 意味        | next_action            | next prompt の性格 |
| ----------- | --------- | ---------------------- | --------------- |
| `ok`        | 次Taskへ進める | `proceed_to_next_task` | 次Task実行指示       |
| `needs_fix` | 修正が必要     | `create_patch_task`    | 限定修正指示          |
| `stop`      | 停止・調査が必要  | `stop_and_investigate` | 調査・停止指示         |

* `ok` は次へ進む。
* `needs_fix` は次へ進まない。
* `stop` は修正にも進まない。
* すべてHuman PM判断である。

## 3. needs_fix の位置づけ

* `needs_fix` はレビューで限定的な修正が必要と判断した状態である。
* `needs_fix` は失敗ではなく、修正タスク化である。
* Task全体を完全失敗とするものではない。
* 次Taskへは進まず、Patch Taskを作る。
* 修正対象を限定する。
* レビュー指摘箇所だけを直す。
* 追加実装や周辺改善を広げない。
* needs_fix は「次へ進む」ではなく「限定修正」。

## 4. stop の位置づけ

* `stop` は安全上・品質上・スコープ上の懸念により、作業を進めない判断である。
* 次Taskへ進まない。
* Patch Taskにも進まない。
* まず原因調査・影響範囲確認を行う。
* 実装変更は原則行わない。
* 必要に応じてHuman PMへエスカレーションする。
* `stop` は品質・安全・スコープ上の懸念があるため、実装を進めない判断である。
* stop は「修正する」ではなく「調査・停止」。

## 5. decision と next_action の対応

```text
decision = needs_fix -> next_action = create_patch_task
decision = stop -> next_action = stop_and_investigate
```

* `decision` と `next_action` が矛盾している場合は、Human PMに確認する。
* 自動生成する場合も矛盾チェックが必要である。
* 矛盾がある場合、Clineへ貼る前に止める。

## 6. needs_fix の next prompt 方針

`needs_fix` の next prompt は Patch Task 指示文である。

含めるべき内容:

* 前Taskのレビュー結果は `needs_fix`
* 今回は次Taskへ進まない
* 指摘箇所だけを修正する
* 変更対象を限定する
* 追加実装は禁止する
* 修正理由を明記する
* 関連テストまたは全体pytestを実行する
* 修正後に再レビューを受ける

冒頭例:

```markdown
# <Sprint X Task Y Patch>: レビュー指摘事項の軽微補正

前Taskのレビュー結果は `needs_fix` でした。
今回は次Taskへ進まず、レビューで指摘された箇所のみを修正します。
```

補足:

* `needs_fix` では前Taskの成果を一部活かしつつ、未完了部分のみを補正する。
* Patch Taskは、前Taskのやり直しではなく、レビュー指摘に対する限定対応として扱う。

## 7. stop の next prompt 方針

`stop` の next prompt は Investigation Task 指示文である。

含めるべき内容:

* 前Taskのレビュー結果は `stop`
* 今回は実装を進めない
* 原因調査と影響範囲確認のみを行う
* ファイル変更は原則行わない
* 修正・追加実装・自動補正は禁止する
* 調査結果をHuman PMへ報告する
* 必要に応じて次の判断を待つ

冒頭例:

```markdown
# <Sprint X Task Y Investigation>: 停止判断に伴う調査

前Taskのレビュー結果は `stop` でした。
今回は実装を進めず、原因調査と影響範囲確認のみを行います。
```

補足:

* `stop` では、Clineに修正までさせない。
* 調査結果を受けて次の判断を行うのはHuman PMである。

## 8. Patch Task の構成

`needs_fix` 用の next prompt 構成として以下を定義する。

```markdown
# <Sprint / Task Patch 名>

## Human PM確認

## 背景

## レビュー結果

## 修正対象

## 修正してはいけないもの

## 実施内容

## 安全境界

## 確認コマンド

## changes.diff 作成

## 完了報告に含めるもの

## 期待するゴール
```

補足:

* Patch Taskでは、`レビュー結果` と `修正対象` を明確に分離する。
* `修正対象` はレビュー指摘に対応する最小範囲へ絞る。

## 9. Investigation Task の構成

`stop` 用の next prompt 構成として以下を定義する。

```markdown
# <Sprint / Task Investigation 名>

## Human PM確認

## 背景

## 停止判断の理由

## 調査対象

## 変更してはいけないもの

## 実施内容

## 安全境界

## 確認コマンド

## 完了報告に含めるもの

## 期待するゴール
```

* `stop` では原則 `changes.diff 作成` は不要である。
* ただし、調査メモを新規文書として残す場合のみ、Human PM判断で `changes.diff` を作る。

## 10. needs_fix で許可されること

* レビューで指摘された箇所の軽微補正
* 文字化け修正
* 末尾改行修正
* README追記漏れ修正
* 文書の表記ゆれ修正
* 関連テストまたは全体pytest実行
* `changes.diff` 再生成

## 11. needs_fix で禁止すること

* 次Taskへ進むこと
* 追加機能実装
* 周辺改善のついで修正
* 許可されていないファイル変更
* schema変更。ただし明示指示がある場合を除く
* converter / CLI変更。ただし明示指示がある場合を除く
* commit / push / merge / PR作成
* Azure / SaaS / DB / 本番操作
* 実API / LLM呼び出し
* raw prompt / secret / `.env` 保存

## 12. stop で許可されること

* 原因調査
* 影響範囲確認
* diff確認
* git status確認
* テスト結果確認
* 既存ファイルの読み取り
* 調査メモ作成。ただしHuman PMが許可した場合のみ
* Human PMへのエスカレーション

## 13. stop で禁止すること

* 次Taskへ進むこと
* Patch Taskとして修正すること
* 自動修正
* 実装変更
* 新規ファイル作成。ただしHuman PMが明示した調査メモを除く
* schema変更
* converter / CLI変更
* tests変更
* commit / push / merge / PR作成
* Azure / SaaS / DB / 本番操作
* 実API / LLM呼び出し
* raw prompt / secret / `.env` 保存

## 14. Human PM確認欄

`needs_fix` 用:

```markdown
## Human PM確認

- [ ] 前Taskの `review_result.json` を確認した
- [ ] `decision = needs_fix` であることを確認した
- [ ] 修正対象が限定されている
- [ ] 追加実装が禁止されている
- [ ] 確認コマンドが明記されている
- [ ] ClineへPatch Taskとして貼り付けてよい
```

`stop` 用:

```markdown
## Human PM確認

- [ ] 前Taskの `review_result.json` を確認した
- [ ] `decision = stop` であることを確認した
- [ ] 今回は実装を進めない
- [ ] 調査対象が限定されている
- [ ] ファイル変更は原則禁止されている
- [ ] Clineへ調査指示として貼り付けてよい
```

## 15. next_prompt_inputs の扱い

`needs_fix` の場合:

* `previous_task_result` は「未完了 / 修正待ち」として扱う
* `constraints_to_carry_forward` は必ず引き継ぐ
* `allowed_files` は修正対象に限定する
* `forbidden_files` は広めに維持する
* `required_checks` は関連テストまたは全体pytestを含める

`stop` の場合:

* `previous_task_result` は「停止判断」として扱う
* `constraints_to_carry_forward` は最も強く引き継ぐ
* `allowed_files` は原則空または調査メモのみ
* `forbidden_files` は広く指定する
* `required_checks` は調査・確認コマンド中心にする

補足:

* `needs_fix` でも `stop` でも、前Taskの安全境界を弱めてはならない。
* `next_prompt_inputs` はClineの作業範囲を狭めるために使い、広げるために使わない。

## 16. 安全境界

* `needs_fix` / `stop` は正式承認ではない。
* `review_result.decision` は正式承認ではない。
* `approval_status = approved` を意味しない。
* QA passは承認ではない。
* Policy passは承認ではない。
* converterは正式承認しない。
* ClineはHuman PMの判断を代替しない。
* どちらもHuman PMが判断する。
* commit / push / merge / PR作成は禁止。
* Azure / SaaS / DB / 本番操作は禁止。
* 実API / LLM呼び出しは禁止。
* raw prompt / raw response / system prompt / secret / token / `.env` は保存しない。
* Human PMが最終判断する。

## 17. よくある誤解

| 誤解                       | 正しい理解                               |
| ------------------------ | ----------------------------------- |
| `needs_fix` は失敗なので全部やり直す | 指摘箇所だけを限定修正する                       |
| `needs_fix` でも次Taskへ進める  | 次Taskには進まずPatch Taskにする             |
| `stop` ならClineに直してもらえばよい | stopでは修正せず、まず調査する                   |
| `stop` でも変更してよい          | 原則変更しない                             |
| QA passならneeds_fixではない   | QA passでも文書・スコープ・安全面でneeds_fixはあり得る |
| Policy passならstopではない    | Policy passでもスコープ逸脱や品質問題でstopはあり得る  |

## 18. 手動サンプル作成方針

次Taskで手動サンプルを作る場合は、以下の順番が安全である。

1. `needs_fix` サンプルを作る
2. `stop` サンプルを作る
3. `ok` サンプルとの差分を比較する
4. 3パターンが揃ってから生成支援計画へ進む

ただし、実装優先の場合は `needs_fix` / `stop` サンプル作成を軽量化し、生成支援計画へ進む選択肢もある。

## 19. 次Taskへの接続

次Task候補:

```text
Sprint 12 Task 5: needs_fix / stop next_cline_prompt手動サンプル作成
```

別案:

```text
Sprint 12 Task 5: review_resultからnext prompt生成支援の計画
```

## 20. 完了判定

```text
Sprint 12 Task 4では、decision = needs_fix / stop の場合に next_cline_prompt.md をどう構成するかを整理した。
これにより、次Taskで needs_fix / stop の手動サンプル作成、または review_result から next prompt 生成支援計画へ進む前提が整った。
```
