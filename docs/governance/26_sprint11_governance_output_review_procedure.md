# Sprint 11 Governance Output Review Procedure

## 1. この文書の目的

- Sprint 11 Task 1で、実Cline作業結果からGovernance出力8ファイルを生成できた。
- 今回は、その出力を人間PMがどうレビューするかを手順化する。
- Phase 1 MVPでは完全自動承認ではなく、人間PM補助型レビューを前提にする。
- 次TaskでGovernance出力から次Cline指示文を作るための前提を整える。

## 2. レビュー対象

今回の具体例では、以下のGovernance出力をレビュー対象とする。

```text
runs/external_executor/RUN-S11-T1-TASK11-CLI-REHEARSAL/governance/
```

対象8ファイル:

```text
runtime.json
evidence.json
audit_event.jsonl
ai_artifact.json
qa_result.json
policy_decision.json
approval.json
human_summary.md
```

また、入力側も必要に応じて確認する。

```text
runs/external_executor/RUN-S11-T1-TASK11-CLI-REHEARSAL/input/
```

特に以下は必要に応じて確認対象とする。

```text
git_diff.patch
test_result.txt
executor_run.md
policy_check_note.md
human_approval_note.md
```

## 3. レビューの基本方針

- まず `human_summary.md` で全体像を把握する。
- 次に `qa_result.json` で品質確認結果を見る。
- 次に `policy_decision.json` でPolicy違反がないか見る。
- 次に `approval.json` で人間承認状態を見る。
- 次に `audit_event.jsonl` で取り込み・変換・Policy / Approval生成イベントを見る。
- 必要に応じて `git_diff.patch` や `evidence.json` を見る。
- QA pass / Policy pass / External Executor completed は Human Approval ではない。
- `approval_status = not_requested` は失敗ではなく、未承認状態である。
- Phase 1では、最終的な前進判断は人間PMが行う。

## 4. 推奨レビュー順序

| 順序 | 確認対象 | 目的 |
| -- | -- | -- |
| 1 | `human_summary.md` | 全体像・次アクション候補を把握 |
| 2 | `qa_result.json` / `test_result.txt` | テスト結果・QA状態を確認 |
| 3 | `policy_decision.json` | 禁止操作・Policy判定を確認 |
| 4 | `approval.json` | 人間承認状態を確認 |
| 5 | `audit_event.jsonl` | 取り込み・生成イベントを確認 |
| 6 | `git_diff.patch` | 実変更内容を確認 |
| 7 | `evidence.json` / `ai_artifact.json` / `runtime.json` | 根拠・成果物・実行文脈を確認 |

## 5. Step 1: Human Summary確認

確認すること:

- Task名が分かるか
- 変更内容が分かるか
- 生成された8出力が記載されているか
- QA / Policy / Approval の分離が説明されているか
- `approval_status = not_requested` 相当が分かるか
- 次に人間PMが何を確認すべきか分かるか
- raw prompt / secret / token等の危険情報が含まれていないか

OK目安:

- 要約だけで作業全体が概ね把握できる
- QA / Policy / Approval の混同がない
- 次に見るべきファイルが分かる

要修正目安:

- 作業範囲が曖昧
- 変更内容が分からない
- QA / Policy / Approval の説明が不足

停止目安:

- secret / token / raw prompt 等が含まれる
- 明らかに別Taskの内容が混入している
- 文字化けで意味が読めない

## 6. Step 2: QA Result確認

確認すること:

- `qa_result.json.status`
- `qa_result.json.passed`
- `test_result.txt` の実テスト結果
- `N passed` が実際の結果として記録されているか
- `failed` が含まれていないか
- QA pass が Human Approval ではないこと

Task 1リハーサル例:

- CLI tests: `4 passed`
- Full pytest: `176 passed`
- Task 1.1後の全体pytest: `178 passed`

OK目安:

- `status = passed`
- `passed = true`
- 実pytest結果に `N passed` がある
- `failed` がない

要修正目安:

- テスト結果の記録が不足
- smokeだけで全体pytestがない
- 結果の出典が曖昧

停止目安:

- `failed` が含まれる
- テスト未実行
- 実際と異なる互換用の合格文字列が混入している

## 7. Step 3: Policy Decision確認

確認すること:

- `decision`
- `checks`
- `warnings`
- `failures`
- `not_evaluated`
- notesに「Policy pass is not Human Approval」の趣旨があるか

OK目安:

- `decision = pass`
- `warnings = []`
- `failures = []`
- 禁止操作なし
- `not_evaluated` が明示されている

要修正目安:

- warningsがある
- not_evaluatedの説明が不足
- policy check noteが曖昧

停止目安:

- `decision = fail`
- failuresがある
- raw prompt / secret / token 保存が疑われる
- commit / push / merge / PR作成が検出される
- Azure / SaaS / DB / 本番操作が検出される

## 8. Step 4: Approval確認

確認すること:

- `approval_status`
- `approved_by`
- `approved_at`
- `approval_scope`
- `approval_comment`
- notes

Task 1リハーサルでは以下を確認する。

- `approval_status = not_requested`
- `approved_by = null`
- `approved_at = null`
- 自動承認なし
- `human_approval_note.md` は自動承認に変換されていない

OK目安:

- Phase 1では `not_requested` は通常状態
- 人間PMがレビューして次へ進む判断ができる
- 自動承認に見える記述がない

要修正目安:

- approvalの意味が曖昧
- `human_approval_note.md` と `approval.json` の関係が説明されていない

停止目安:

- 明示承認なしに `approved` になっている
- `approved_by` / `approved_at` が不自然に埋まっている
- `approval_status = denied`

## 9. Step 5: Audit Event確認

確認すること:

- 取り込みイベント
- 変換イベント
- QAイベント
- Policyイベント
- Approvalイベント
- completionイベント
- completion eventの `generated_files` に8ファイルが含まれるか

OK目安:

- `policy_evaluated` がある
- `approval_recorded` がある
- generated_filesに8出力がある

要修正目安:

- イベントはあるが説明不足
- event_idやrun_idの一貫性が見づらい

停止目安:

- audit_eventが空
- run_idが不一致
- generated_filesが不足
- Policy / Approval生成イベントがない

## 10. Step 6: Diff / Evidence / Artifact / Runtime確認

確認すること:

### `git_diff.patch`

- Task範囲内の差分か
- 変更禁止ファイルが混入していないか
- 文字化けがないか
- secret / token / `.env` が混入していないか
- raw prompt / raw responseが混入していないか

注意:

- Sprint 11 Task 1の `git_diff.patch` には一部文字化けが見えたため、次回以降は要確認観点に含める
- 文字化けがある場合は、diffを鵜呑みにせず、元ファイルやgit diffの再取得を検討する

### `evidence.json`

- 入力ファイル参照が妥当か
- 根拠ファイルが揃っているか

### `ai_artifact.json`

- 変更対象や成果物参照がTask範囲内か

### `runtime.json`

- run_idが一貫しているか
- executor名・statusが妥当か

## 11. OK / 要修正 / 停止の判断基準

| 判定 | 条件 |
| --- | --- |
| OK | pytest green、Policy pass、重大なwarningなし、Approval未承認だが人間PMがレビュー済み、差分がTask範囲内 |
| 要修正 | 軽微な文言不足、記録不足、文字化け疑い、warningsあり、not_evaluatedの説明不足 |
| 停止 | pytest failed、Policy fail、secret/token混入、raw prompt保存、承認偽装、禁止操作検出、Task範囲外の大幅変更 |

補足:

- `approval_status = not_requested` だけでは停止ではない
- ただし自動承認ではないため、人間PMレビューが必要
- OKは「次へ進めてよい」という人間判断であり、AIによる自動承認ではない

## 12. 文字化け・入力品質の確認

今回のレビューでは、文字化けと入力品質を独立して確認する。

確認対象:

- `README.md`
- `git_diff.patch`
- `executor_run.md`
- `human_summary.md`
- docs markdown
- test result

文字化けの例:

```text
讎りｦ・
縺薙・PoC縺ｯ
```

対応方針:

- READMEやdocs本文が文字化けしていたら停止または要修正
- diff内の文字化けは、元ファイル確認や再diff取得を促す
- 文字化けしたままHuman Summaryやレビュー判断に使わない
- BOM混入が疑われる場合はUTF-8で保存し直す
- Cline / VS Code保存時のエンコーディングに注意する

## 13. 次Cline指示文へ渡すべき情報

次Cline指示文には、レビュー結果から以下を渡す。

- 前回Taskの判定: OK / 要修正 / 停止
- QA結果
- Policy結果
- Approval状態
- Audit確認結果
- diff確認結果
- 文字化け有無
- 変更してよいファイル
- 変更してはいけないファイル
- 次Taskの目的
- 必須確認コマンド
- 完了報告に含めるべき内容

テンプレート:

```markdown
## 前回Taskレビュー結果
- 判定:
- QA:
- Policy:
- Approval:
- Audit:
- Diff / Evidence:
- 文字化け:
- 注意点:

## 次Taskの目的

## 変更してよいファイル

## 変更してはいけないファイル

## 実行してほしい確認

## 完了報告に含めてほしい内容
```

## 14. レビューチェックリスト

```markdown
- [ ] `human_summary.md` で作業概要が分かる
- [ ] `qa_result.json` が `passed`
- [ ] `test_result.txt` に実pytest結果がある
- [ ] `policy_decision.json` が `decision = pass`
- [ ] `warnings` / `failures` を確認した
- [ ] `approval.json` が自動承認になっていない
- [ ] `approval_status = not_requested` を理解した
- [ ] `audit_event.jsonl` に `policy_evaluated` がある
- [ ] `audit_event.jsonl` に `approval_recorded` がある
- [ ] generated_files に8出力がある
- [ ] `git_diff.patch` にTask範囲外の変更がない
- [ ] 変更禁止ファイルが混入していない
- [ ] secret / token / `.env` が混入していない
- [ ] raw prompt / raw response が混入していない
- [ ] 文字化けがない、または要修正として扱った
- [ ] 次Cline指示文に反映すべき注意点を整理した
```

## 15. 今回のTask 1リハーサル出力への適用例

Sprint 11 Task 1のリハーサル出力を例にすると、以下のように整理できる。

- QA: `176 passed` / Task 1.1後 `178 passed`
- Policy: `decision = pass`
- Approval: `not_requested`
- Audit: `policy_evaluated`, `approval_recorded` あり
- Human Summary: QA / Policy / Approval分離が読める
- 注意点: `git_diff.patch` に一部文字化けが見えるため、diff品質は要確認
- 判定例: 実装・リハーサルとしてはOK。ただし、次回以降はdiff文字化けを明示レビュー観点に含める

## 16. まだ自動化しないこと

- レビュー判断の完全自動化
- 人間承認の自動付与
- `approval_status = approved` への自動変更
- diff全文の高度意味解析
- 文字化け自動修復
- Clineログ自動取得
- raw prompt / raw response保存
- Git commit / push / merge / PR作成
- 実API / LLM呼び出し
- Azure / SaaS / DB / 本番操作

## 17. 次Taskへの接続

次Taskは以下が自然である。

```text
Sprint 11 Task 3: Governance出力から次Cline指示文作成への接続
```

目的:

- このレビュー手順の結果を、次Cline指示文へ反映する
- OK / 要修正 / 停止ごとの指示文テンプレートを作る
- Phase 1 MVPの「Governance出力を次アクションに使う」状態へ近づける

## 18. 完了判定

```text
Sprint 11 Task 2では、実Cline作業結果から生成されたGovernance出力8ファイルを、人間PMがどの順序で確認し、OK / 要修正 / 停止をどう判断するかを手順化した。
特に、QA pass / Policy pass / External Executor completed / Approval を混同しないこと、approval_status = not_requested を未承認として扱うこと、diffや入力ファイルの文字化けを要確認観点に含めることを明確にした。
これにより、次TaskでGovernance出力レビュー結果を次Cline指示文へ接続する前提が整った。
```
