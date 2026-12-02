# Next Prompt Run Artifact Integration Decision

## 1. この文書の目的

* `next prompt generator` の生成物を実run手順にどう組み込むかを判断する。
* `.tmp` 出力と `runs/.../review/` 配下の成果物を区別する。
* Human PM確認前後の成果物を分ける。
* 今回は運用判断文書であり、実装変更ではない。

## 2. 現在の到達点

* `review_result.json` から `next_cline_prompt_draft.md` を生成できる。
* 最小CLIがある。
* usage guide がある。
* 初期運用では `.tmp/` に出力する。
* 実run配下にはまだ保存しない。
* Human PM確認後にClineへ貼る流れは整理済みである。

## 3. .tmp 出力の位置づけ

* `.tmp/` は確認用の一時出力先である。
* commit対象ではない。
* `changes.diff` に含めない。
* draft品質確認に使う。
* 必要に応じて削除してよい。

## 4. run artifact の位置づけ

* `runs/.../review/` 配下はrunに紐づくレビュー成果物置き場である。
* 保存されたものは後から監査・追跡対象になり得る。
* Human PM確認前の自動生成物を安易に置くべきではない。
* run artifact化するには保存条件を満たす必要がある。

## 5. next_cline_prompt_draft.md の役割

* Human PM確認前の生成支援draftである。
* 自動生成物である。
* Formal Approvalではない。
* Cline投入前にHuman PMが確認・編集する。
* 初期運用では `.tmp/` に置く。

## 6. next_cline_prompt.md の役割

* Human PM確認後にClineへ貼るための確定指示文候補である。
* 自動生成そのものではなく、Human PM確認済みの運用成果物である。
* Formal Approvalではない。
* `approval_status = approved` を意味しない。
* 実run配下に保存するなら、こちらを優先する。

## 7. draft から確定指示文候補への昇格条件

draftを `next_cline_prompt.md` として扱う条件は以下である。

* Human PMが `review_result.json` を確認済みである。
* draftのdecisionが `review_result.decision` と一致している。
* `decision` / `next_action` が整合している。
* Human PM確認欄を確認済みである。
* `allowed_files` が妥当である。
* `forbidden_files` が維持されている。
* `required_checks` が弱くなっていない。
* 安全境界が維持されている。
* `approval_status = approved` を意味する表現がない。
* `needs_fix` が次Task化されていない。
* `stop` がPatch Task化されていない。
* 必要に応じてHuman PMが編集済みである。

## 8. 保存場所の判断

推奨:

```text
.tmp/next_prompt_generator/<RUN_ID>/next_cline_prompt_draft.md
```

Human PM確認後に保存する場合の候補:

```text
runs/external_executor/<RUN_ID>/review/next_cline_prompt.md
```

補足:

* 初期は `.tmp/` 生成を基本とする。
* Human PM確認後に必要なら `runs/.../review/next_cline_prompt.md` として保存する。
* `next_cline_prompt_draft.md` をrun artifactとして保存するかは慎重に扱う。

## 9. 命名方針

* draft: `next_cline_prompt_draft.md`
* Human PM確認後: `next_cline_prompt.md`
* docs配下sample: sample / guide 用でありrun artifactではない。
* 同じrun内に複数候補が出る場合は、将来 suffix や timestamp 方針が必要である。

## 10. 上書き方針

* 初期運用では既存の `runs/.../review/next_cline_prompt.md` を自動上書きしない。
* 上書きする場合はHuman PMの明示判断が必要である。
* `.tmp/` は再生成してよい。
* run artifactは監査対象になり得るため慎重に扱う。
* 将来 `--overwrite` を実装する場合もdefaultは上書き不可が望ましい。

## 11. Human PM確認手順

- [ ] 確定版 `review_result.json` を確認した
- [ ] draftのdecisionがreview_resultと一致している
- [ ] `decision` / `next_action` が整合している
- [ ] Human PM確認欄を確認した
- [ ] allowed_filesが妥当である
- [ ] forbidden_filesが維持されている
- [ ] required_checksが弱くなっていない
- [ ] 安全境界が維持されている
- [ ] Formal Approvalと誤解される表現がない
- [ ] Clineへ貼る前に必要な編集を行った
- [ ] 実run配下へ保存する必要性を確認した

## 12. decision別の保存判断

| decision    | draft生成 | run artifact保存判断 |
| ----------- | ------- | ------------------------------- |
| `ok`        | 可       | Human PM確認後、次Task指示として保存可       |
| `needs_fix` | 可       | Patch Task指示として保存可              |
| `stop`      | 可       | 原則、調査指示としてのみ保存可。安易な修正指示として保存しない |

## 13. ok の場合

* 次Taskへ進むための指示文候補である。
* Human PM確認後に `next_cline_prompt.md` として保存してよい。
* ただしFormal Approvalではない。
* 変更対象が広すぎないことを確認する。
* required_checksを確認する。

## 14. needs_fix の場合

* Patch Task指示文候補である。
* 次Taskへ進まない。
* 指摘箇所のみ修正する。
* 追加実装禁止が維持されていることを確認する。
* Human PM確認後に保存してよい。
* 再レビュー前提であることを明記する。

## 15. stop の場合

* Investigation Task指示文候補である。
* 次Taskへ進まない。
* Patch Taskにも進まない。
* 実装変更・自動修正禁止が維持されていることを確認する。
* 保存する場合は調査指示としてのみ扱う。
* 原則として `changes.diff 作成` セクションを含めない。

## 16. 生成物を保存してよい場合

* Human PM確認済みである。
* decision整合性確認済みである。
* 安全境界確認済みである。
* allowed / forbidden / required_checks確認済みである。
* 必要に応じてHuman PMが編集済みである。
* Clineへ貼る予定がある。
* runに紐づく次指示文として後から追跡したい場合である。

## 17. 生成物を保存してはいけない場合

* warningを未確認である。
* errorが出ている。
* Human PM未確認である。
* decisionと内容が不一致である。
* `needs_fix` が次Task化されている。
* `stop` がPatch Task化されている。
* forbidden_filesが削られている。
* required_checksが弱くなっている。
* Formal Approvalと誤解される表現がある。
* 一時確認だけで保存不要な場合である。

## 18. 実run手順への組込み案

```text
1. Cline作業完了
2. Governance入力6ファイルを作成
3. converter CLIでGovernance出力を作成
4. Human PMがGovernance出力をレビュー
5. Human PMがreview_result.json / review_result.md を確定
6. next prompt generatorで.tmpにdraft生成
7. Human PMがdraftを確認・編集
8. 必要ならruns/.../review/next_cline_prompt.mdとして保存
9. Clineへ貼る
10. Cline完了後、次runとして再びGovernance出力化
```

## 19. 今回の推奨判断

```text
推奨: 初期運用では .tmp 生成を基本とし、Human PM確認後に必要な場合のみ runs/.../review/next_cline_prompt.md として保存する。
```

理由:

* 自動生成draftをそのままrun artifactにしないため。
* Human PM確認前後の責務境界を保つため。
* 監査対象になり得るrun artifactを不用意に増やさないため。
* 実用化しつつ安全性を保てるため。

## 20. 今回実装しないこと

* `governance/next_prompt_generator.py` の変更
* CLI変更
* tests変更
* schema変更
* converter統合
* `--run-dir`
* `--overwrite`
* 実run配下への自動保存
* `next_cline_prompt.md` の自動生成
* Cline自動投入
* Formal Approval自動化

今回のTaskは、next prompt generator生成物を実run手順へどう組み込むかの運用判断文書作成である。
governance/next_prompt_generator.py の実装変更、CLI変更、tests変更、schema変更、converter変更は行わない。

## 21. Phase 2後半完了への接続

* review_resultからnext prompt draftを作るCLIとusage guideは整備済みである。
* 今回、run artifact化の判断基準を整理した。
* これにより Phase 2後半は概ね完了扱い可能である。
* ただし completion assessment を次Taskで行う。
* Phase 3では、PM補助AI / 実装AI / QA AI / Policy AI / Summary AI の役割分担へ進む。

## 22. 次Taskへの接続

次Task候補:

```text
Sprint 12 Task 13: Phase 2後半 completion assessment
```

目的:

* Sprint 12後半の到達点を整理する。
* 次Cline指示文支援が実用化に足るか評価する。
* Phase 3へ進む条件を整理する。
* 残課題を次Sprintへ引き継ぐ。

## 23. 残課題

* 実在の `needs_fix` / `stop` review_result サンプル整備
* Human PM確認後の保存操作を手動にするかCLI支援するか
* `--run-dir` / `--overwrite` の扱い
* run artifact保存時のtimestamp / versioning
* `next_cline_prompt_draft.md` を保存するかどうか
* 複数Executor対応
* Phase 3の複数AIチーム運用との接続

## 24. 完了判定

```text
Sprint 12 Task 12では、next prompt generator の生成物を実run手順へどう組み込むかを判断した。
結論として、初期運用では .tmp 生成を基本とし、Human PM確認後に必要な場合のみ runs/.../review/next_cline_prompt.md として保存する方針とした。
これにより、Phase 2後半 completion assessment へ進む前提が整った。
```
