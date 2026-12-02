# Next Prompt Three Pattern Review

## 1. この文書の目的

* `ok` / `needs_fix` / `stop` の3パターンを比較する。
* next prompt生成支援に進む前のレビューを行う。
* 実装ではなく、文書レビューである。
* Human PMが安全に判断できる状態にする。

## 2. レビュー対象

```text
ok sample:
runs/external_executor/RUN-S11-T1-TASK11-CLI-REHEARSAL/review/next_cline_prompt.md

needs_fix sample:
docs/governance/samples/next_cline_prompt_needs_fix_sample.md

stop sample:
docs/governance/samples/next_cline_prompt_stop_sample.md
```

関連仕様:

```text
docs/governance/38_next_cline_prompt_specification.md
docs/governance/40_needs_fix_stop_next_prompt_policy.md
```

今回のレビューでは、上記サンプルと関連仕様を横並びで確認し、次Taskで `review_result` から next prompt 生成支援の計画へ進める状態かを判断する。

## 3. 3パターンの全体比較

| 観点 | ok | needs_fix | stop |
| --- | --- | --- | --- |
| 主目的 | 次Taskへ進む | 指摘箇所を直す | 調査する |
| 作業種別 | Next Task | Patch Task | Investigation Task |
| 次Taskへ進むか | 進む | 進まない | 進まない |
| 修正するか | Task内容次第 | 指摘箇所のみ | 原則しない |
| ファイル変更 | 次Task範囲で可 | 修正対象のみ可 | 原則不可 |
| changes.diff | 必要 | 必要 | 原則不要 |
| pytest | Task内容次第 | 関連/全体推奨 | 原則不要、確認中心 |
| Human PM判断 | 必須 | 必須 | 必須 |

この比較から、3パターンは単なる文面差分ではなく、目的・作業種別・変更可否・確認方法が明確に分離されていることを確認できる。

## 4. decision と next_action の整合性

```text
decision = ok -> next_action = proceed_to_next_task
decision = needs_fix -> next_action = create_patch_task
decision = stop -> next_action = stop_and_investigate
```

* 上記の組み合わせ以外はHuman PM確認が必要。
* 生成支援を行う場合、まずこの整合性を確認する。
* 整合性が崩れている場合、next promptを生成しない。

この対応関係は、テンプレート選択と安全境界の出し分けの前提になる。

## 5. ok パターンのレビュー

* `ok` sampleは次Task実行指示として妥当である。
* 前Task完了扱いで次に進む。
* ただし正式承認ではない。
* `approval_status = approved` を意味しない。
* 変更対象は次Task候補に応じて限定する必要がある。
* Human PM確認欄は維持する。

補足:

* `ok` は「作業レビュー上、次Taskへ進める」という意味であり、Human PMによる最終承認を代替しない。
* 生成支援する場合でも、`next_task_candidate` をそのまま実装命令に変換するのではなく、Human PMが範囲を確定できる状態で提示する必要がある。

## 6. needs_fix パターンのレビュー

* `needs_fix` sampleはPatch Task指示として妥当である。
* 次Taskへ進まない。
* 指摘箇所だけを直す構成になっている。
* 追加実装・周辺改善を禁止している。
* `changes.diff` 再生成と再レビューが前提になっている。
* Human PM確認欄は維持する。

補足:

* `needs_fix` はTask全体の失敗ではなく、レビュー指摘に対する限定修正である。
* 生成支援では、`decision_reason` と `human_notes` から修正対象を狭く抽出し、勝手に作業範囲を広げないことが重要である。

## 7. stop パターンのレビュー

* `stop` sampleはInvestigation Task指示として妥当である。
* 次Taskへ進まない。
* Patch Taskにも進まない。
* 修正せず調査する構成になっている。
* ファイル変更は原則禁止になっている。
* `changes.diff` 作成は原則不要である。
* Human PM確認欄は維持する。

補足:

* `stop` は最も強い安全側の判断であり、生成支援時にも `needs_fix` 的な軽微修正へ丸めてはならない。
* 調査メモの作成可否も Human PM 判断に残す必要がある。

## 8. Human PM確認欄の比較

* 3パターンすべてにHuman PM確認欄が必要である。
* `ok`: Clineへ次Taskとして貼り付けてよいかを確認する。
* `needs_fix`: Patch Taskとして貼り付けてよいかを確認する。
* `stop`: 調査指示として貼り付けてよいかを確認する。
* この確認欄は正式承認ではない。
* 自動生成する場合もHuman PM確認欄は削除しない。

比較観点:

* `ok` では「次Taskへ進めるか」を確認する。
* `needs_fix` では「修正対象が限定されているか」「追加実装禁止が明示されているか」を確認する。
* `stop` では「実装を進めないこと」「ファイル変更が原則禁止であること」を確認する。

## 9. 安全境界の比較

3パターン共通で維持すべき安全境界:

* 正式承認ではない
* `approval_status = approved` を意味しない
* QA passは承認ではない
* Policy passは承認ではない
* converterは正式承認しない
* commit / push / merge / PR作成禁止
* Azure / SaaS / DB / 本番操作禁止
* 実API / LLM呼び出し禁止
* raw prompt / raw response / system prompt / secret / token / `.env` 保存禁止
* Human PMが最終判断する

追加比較:

* `needs_fix` では「追加実装禁止」を強く出す。
* `stop` では「実装変更禁止」「自動修正禁止」を最も強く出す。

結論として、安全境界の基礎部分は3パターンで一貫しており、差分は作業種別に応じた追加制約の強さとして整理できる。

## 10. allowed_files / forbidden_files の比較

* `ok`: 次Task候補に応じて allowed_files を設定する。
* `needs_fix`: 修正対象のみに allowed_files を限定する。
* `stop`: allowed_files は原則空、またはHuman PMが許可した調査メモのみとする。
* forbidden_files は3パターン共通で広めに維持する。
* 生成支援では allowed_files が空の場合に勝手に補完しない。
* Human PM追記欄を残す。

レビュー観点:

* `ok` は比較的柔軟だが、それでも次Task範囲に限定する必要がある。
* `needs_fix` は差分を最小化するため、allowed_files を最も明示的に絞る必要がある。
* `stop` は変更を前提にしないため、allowed_files を空に保つ運用が安全である。

## 11. required_checks の比較

* `ok`: Task内容次第。文書のみなら `git status --short` と任意pytest。
* `needs_fix`: 関連テストまたは全体pytestを推奨。
* `stop`: `git status --short`, `git diff --stat`, `git diff --name-only` など確認中心。
* 生成支援では required_checks を弱めない。
* 空の場合はHuman PMが補う。

レビュー観点:

* `ok` は次Taskの性質に応じて Human PM が具体化する余地がある。
* `needs_fix` は再レビュー前提のため、確認コマンドを弱くしないことが重要である。
* `stop` はテスト実行よりも状態確認・影響範囲確認を優先する。

## 12. changes.diff の扱い

* `ok`: 通常は必要。
* `needs_fix`: 必要。修正内容を再レビューするため。
* `stop`: 原則不要。調査メモ作成時のみHuman PM判断とする。
* 生成支援では `stop` に自動で `changes.diff 作成` を入れない。

レビュー観点:

* `changes.diff` は変更追跡のための成果物であり、変更を伴わない `stop` では必須化しない方が一貫している。
* 一方で `needs_fix` は再レビュー対象を明確にするため、`changes.diff` 再生成を前提にするのが妥当である。

## 13. 生成支援に使える入力項目

`review_result.json` から生成支援に使える入力として、以下を整理する。

* `decision`
* `decision_reason`
* `next_action`
* `next_task_candidate`
* `human_notes`
* `next_prompt_inputs.previous_task_result`
* `next_prompt_inputs.constraints_to_carry_forward`
* `next_prompt_inputs.allowed_files`
* `next_prompt_inputs.forbidden_files`
* `next_prompt_inputs.required_checks`

補足:

* これらは生成支援の入力であり、自動承認の根拠ではない。
* 欠けている場合はHuman PMが補う。
* 不整合がある場合は生成を止める。

レビュー結論:

* 主要入力項目は揃っており、次Taskで生成支援の責務範囲を設計する材料として十分である。
* ただし、値が空の場合の補完責任は Human PM に残す必要がある。

## 14. 生成支援前に固定すべきルール

* `decision` と `next_action` の対応チェック
* `decision` 別テンプレート選択
* Human PM確認欄の必須化
* 安全境界の必須化
* allowed / forbidden files の明示
* required_checks の明示
* `stop` では原則ファイル変更不可
* `needs_fix` では追加実装禁止
* `ok` でも正式承認ではない

これらは、生成支援を始める前に固定すべき最小ルールセットである。特に、テンプレート選択と安全境界の必須挿入は、生成支援が危険側へずれることを防ぐ基本条件になる。

## 15. 生成支援で自動化してよいこと

* `decision` に応じたテンプレート選択
* `review_result` の主要値転記
* `next_prompt_inputs` の転記
* Human PM確認欄の挿入
* 安全境界の挿入
* 確認コマンド欄の下書き
* 完了報告欄の下書き

これらは、Human PMの判断を代替せずに、ドラフト作成を補助する範囲として妥当である。

## 16. 生成支援で自動化してはいけないこと

* Human PM判断の代替
* Formal Approval付与
* `approval_status = approved` の自動付与
* allowed_files の勝手な拡張
* forbidden_files の削除
* required_checks の弱体化
* `stop` をPatch Task化すること
* `needs_fix` を次Task化すること
* commit / push / merge / PR作成
* Azure / SaaS / DB / 本番操作
* 実API / LLM呼び出し

この境界を越えると、生成支援ではなく意思決定の自動化や実行自動化になってしまうため、次Taskでも明確に分離すべきである。

## 17. 不足・補強ポイント

現時点で生成支援へ進む前に注意すべき点:

* 実在の `needs_fix` / `stop` review_result サンプルはまだない
* 現在の `needs_fix` / `stop` は docs 配下の例示用サンプル
* `allowed_files` が空の場合のHuman PM補完ルールが必要
* `next_task_candidate` が null の場合の扱いが必要
* `stop` の調査メモ作成可否の扱いが必要
* 生成された prompt の保存場所を決める必要がある
* 生成支援を converter に入れるか、別utilityにするかは未決定

補足:

* 今回のレビューで、3パターンの骨格は十分である一方、生成支援実装前に運用上の未確定点を設計する必要があることが明確になった。

## 18. Go / No-Go 判定

```text
判定: Go with planning
```

意味:

* いきなり実装ではなく、次Taskで生成支援の計画に進む。
* 3パターンの方針とサンプルは十分に揃った。
* ただし、実装前に生成支援の責務範囲・保存場所・入力・出力を設計する。

## 19. 次Taskへの接続

次Task候補:

```text
Sprint 12 Task 7: review_resultからnext prompt生成支援の計画
```

目的:

* `review_result.json` から `next_cline_prompt.md` を作る支援機能の責務範囲を整理する
* converterに入れるか、別utilityにするか検討する
* 自動生成ではなく、Human PM確認前提のdraft生成支援とする
* Phase 3の人間PM補助型AIチームに進む前の実用化導線にする

## 20. 完了判定

```text
Sprint 12 Task 6では、ok / needs_fix / stop の3パターンの next prompt サンプルを比較し、生成支援に進む前のレビューを行った。
結論として、いきなり実装ではなく、次Taskで review_result から next prompt 生成支援の計画へ進む前提が整った。
```
