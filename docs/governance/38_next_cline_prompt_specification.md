# Next Cline Prompt Specification

## 1. この文書の目的

* 確定版 `review_result.json` から次Cline指示文へ接続するための仕様を定義する。
* `next_cline_prompt.md` の構成を定義する。
* 今回は実装ではなく仕様設計である。
* 次Taskで手動サンプルを作成する前提を整える。

## 2. next_cline_prompt.md の位置づけ

* `next_cline_prompt.md` はClineへ貼り付ける次指示文ドラフトである。
* 自動実行用ファイルではない。
* Human PMが最終確認してから使用する。
* `review_result.json` の `decision` と `next_prompt_inputs` を入力にする。
* Governance Layerの次サイクルを開始するための橋渡し成果物である。
* `next_cline_prompt.md` は、Clineへ貼り付けるための「次指示文ドラフト」である。ただし、自動実行指示ではなく、Human PMが最終確認してから使用する。

## 3. 入力となる成果物

入力として参照する成果物は以下である。

```text
review_result.json
review_result.md
human_summary.md
changes.diff
Cline完了報告
必要に応じてGovernance出力8ファイル
```

特に `review_result.json` からは以下を参照する。

```text
decision
decision_reason
next_action
next_task_candidate
human_notes
next_prompt_inputs.previous_task_result
next_prompt_inputs.constraints_to_carry_forward
next_prompt_inputs.allowed_files
next_prompt_inputs.forbidden_files
next_prompt_inputs.required_checks
```

補足:

* `review_result.json` は構造化された確定版レビュー結果として使う。
* `review_result.md` は人間向け要約として使う。
* `human_summary.md`、`changes.diff`、Cline完了報告は、前Taskの背景・完了内容・差分範囲を補足する。
* 必要に応じてGovernance出力8ファイルを再確認し、`next_cline_prompt.md` に不要な誤解が入らないようにする。

## 4. 出力となる成果物

出力となる成果物は以下である。

```text
next_cline_prompt.md
```

以下を前提とする。

* 初期段階ではHuman PMが手動で作成する。
* 将来は生成支援できる。
* ただしHuman PMの最終確認は必須である。
* `next_cline_prompt.md` 自体は承認記録ではない。
* `next_cline_prompt.md` は作業指示であり、レビュー結果ではない。

## 5. 共通構成

`next_cline_prompt.md` の共通構成は、最低限以下とする。

```markdown
# <Sprint / Task 名>

## 背景

## 前Taskのレビュー結果

## 今回の目的

## 変更対象

## 変更してはいけないもの

## 実施内容

## 安全境界

## 確認コマンド

## changes.diff 作成

## 完了報告に含めるもの

## 期待するゴール
```

共通ルール:

* すべてのdecisionで安全境界を必ず含める。
* 変更対象と禁止対象を必ず明記する。
* 確認コマンドを必ず明記する。
* 完了報告項目を必ず明記する。
* 必要に応じて上部または末尾に Human PM確認欄を追加する。

## 6. decision = ok の場合の構成

`decision = ok` の場合は、次Taskへ進むための指示文になる。

特徴:

* 前Taskは完了扱いである。
* `next_action = proceed_to_next_task` を前提にする。
* `next_task_candidate` を今回Taskとして使う。
* 前Taskの制約を引き継ぐ。
* 変更可能ファイルを限定する。
* 実装・文書化など、次Taskの目的を明確にする。
* `ok` は正式承認ではないことを必要に応じて明記する。

指示文の冒頭例:

```markdown
# <Sprint X Task Y>: <Task名>

前Taskのレビュー結果は `ok` でした。
ただし、これは正式承認ではなく、次Taskへ進めるという作業レビュー結果です。

今回のTaskでは、<next_task_candidate> に進みます。
```

設計上の扱い:

* 前Taskの成果は背景として簡潔に要約する。
* 次Taskの目的、変更対象、禁止事項、確認コマンドを具体化する。
* `review_result.decision = ok` は `approval_status = approved` を意味しないことを、必要に応じて明記する。

## 7. decision = needs_fix の場合の構成

`decision = needs_fix` の場合は、Patch Task指示文になる。

特徴:

* 次Taskへは進まない。
* `next_action = create_patch_task` を前提にする。
* 修正対象を限定する。
* 追加実装は禁止する。
* レビューで指摘された箇所のみ直す。
* 関連テストまたは全体pytestを実行する。
* 修正後に再レビューを受ける。

指示文の冒頭例:

```markdown
# <Sprint X Task Y Patch>: レビュー指摘事項の軽微補正

前Taskのレビュー結果は `needs_fix` でした。
今回は次Taskへ進まず、指摘箇所の修正のみを行います。
```

設計上の扱い:

* `decision_reason`、`human_notes`、`review_result.md` の指摘内容を根拠として修正項目を列挙する。
* スコープ外の追加変更、ついで修正、関連しないリファクタリングは含めない。
* 完了条件に「再レビュー前提」を入れる。

## 8. decision = stop の場合の構成

`decision = stop` の場合は、調査・停止指示文になる。

特徴:

* 実装を進めない。
* `next_action = stop_and_investigate` を前提にする。
* 原因調査と影響範囲確認に限定する。
* ファイル変更は原則行わない。
* 実装・追加生成・自動修正は禁止する。
* 必要に応じてHuman PMへエスカレーションする。

指示文の冒頭例:

```markdown
# <Sprint X Task Y Investigation>: 停止判断に伴う調査

前Taskのレビュー結果は `stop` でした。
今回は実装を進めず、原因調査と影響範囲確認のみを行います。
```

設計上の扱い:

* 調査対象、確認観点、報告事項を中心に構成する。
* 変更作業が必要な場合でも、その場で自動着手せず、Human PM判断へ戻す。
* 原則としてファイル編集を含めない安全側のプロンプトにする。

## 9. next_prompt_inputs から引き継ぐ情報

`next_prompt_inputs` は `next_cline_prompt.md` の中心入力である。

引き継ぎ対象:

* `previous_task_result`
* `constraints_to_carry_forward`
* `allowed_files`
* `forbidden_files`
* `required_checks`

運用ルール:

* 空の場合はHuman PMが補う。
* 自動生成する場合もHuman PMが確認する。
* 禁止事項は弱めず、原則そのまま引き継ぐ。
* `next_prompt_inputs` だけで不足する文脈は、`decision_reason`、`human_notes`、`review_result.md`、`human_summary.md`、Cline完了報告で補う。

## 10. previous_task_result の扱い

* 前Taskで何が完了したかを要約する。
* 次Taskの背景に入れる。
* Clineが前提を誤解しないようにする。
* 成功・保留・停止の状態を明確にする。

例:

```markdown
前Taskでは、review_result templateの利用ガイドを追加し、default実行とoption指定時の違いを文書化しました。
```

補足:

* 現行 `review_result.schema.json` の `next_prompt_inputs.previous_task_result` は `ok` / `needs_fix` / `stop` の構造化値である。
* そのため `next_cline_prompt.md` では、その値をそのまま貼るだけでなく、`decision_reason`、`human_notes`、`review_result.md`、`human_summary.md`、Cline完了報告を使って、人間が分かる短い前Task要約へ展開する。

## 11. constraints_to_carry_forward の扱い

* 次Taskにも必ず引き継ぐ制約を入れる。
* 特に禁止操作・安全境界を明記する。
* commit / push / merge / PR作成禁止を必要に応じて引き継ぐ。
* 実API / LLM / Azure / SaaS / DB / 本番操作禁止を引き継ぐ。
* raw prompt / secret / `.env` を保存しない制約を引き継ぐ。

推奨方針:

* 制約は箇条書きで明示し、曖昧な自然文だけにしない。
* 前Taskで有効だった制約は、不要とHuman PMが明示しない限り維持する。
* 安全に関わる制約は短縮せず、そのまま再掲する。

## 12. allowed_files / forbidden_files の扱い

* `allowed_files` は変更可能ファイル候補である。
* `forbidden_files` は変更禁止ファイル候補である。
* 指示文では、allowed / forbidden を明確に分ける。
* allowedが空の場合は、Human PMが対象を限定する。
* forbiddenは広めに指定して安全側に倒す。

運用ルール:

* `allowed_files` にないものは原則変更不可とする。
* 例外が必要な場合は、Clineが独断で広げず、Human PM確認を前提にする。
* `forbidden_files` はディレクトリ単位で広めに指定してよい。

## 13. required_checks の扱い

* 完了時に実行すべき確認コマンドを記載する。
* 文書のみなら `git status --short` と必要に応じてpytestを記載する。
* コード変更ありなら対象テストと全体pytestを記載する。
* schema変更ありならschema validationを記載する。
* CLI変更ありならCLIテストを記載する。
* 確認結果は完了報告に含める。

本仕様における補足:

* 今回の `next_cline_prompt.md` では、`required_checks` をそのまま確認コマンド欄へ転記することを基本とする。
* ただし、Task内容に応じてHuman PMがコマンドを具体化または追加してよい。

## 14. Human PM確認欄

`next_cline_prompt.md` の末尾または上部に、Human PM確認欄を入れる方針とする。

例:

```markdown
## Human PM確認

- [ ] 前Taskのreview_resultを確認した
- [ ] 今回Taskの目的が明確である
- [ ] 変更対象が限定されている
- [ ] 禁止事項が維持されている
- [ ] 確認コマンドが明記されている
- [ ] Clineへ貼り付けてよい
```

補足:

* このチェックは自動承認ではない。
* Human PMがCline投入前に確認する。
* 将来自動生成する場合もこの確認欄を残す。

## 15. 安全境界

以下を `next_cline_prompt.md` の安全境界として必ず明記する。

* `next_cline_prompt.md` は正式承認ではない。
* `review_result.decision = ok` は正式承認ではない。
* `approval_status = approved` を意味しない。
* QA passは承認ではない。
* Policy passは承認ではない。
* converterは正式承認しない。
* Clineに貼る前にHuman PMが確認する。
* Clineはcommit / push / merge / PR作成をしない。
* Azure / SaaS / DB / 本番操作をしない。
* 実API呼び出しをしない。
* LLM呼び出しをしない。
* raw prompt / raw response / system prompt / secret / token / `.env` を保存しない。
* Human PMが最終判断する。

## 16. よくある誤解

| 誤解                                 | 正しい理解                 |
| ---------------------------------- | --------------------- |
| `decision = ok` なら正式承認済み           | 正式承認ではない              |
| next_cline_prompt.md ができたら自動実行してよい | Human PM確認後に使う        |
| allowed_files にないものも必要なら変えてよい      | 原則変更不可。必要ならHuman PM確認 |
| QA passなら次へ進んでよい                   | Human PMレビューが必要       |
| Policy passなら次へ進んでよい               | Human PMレビューが必要       |
| stopでも原因修正まで進めてよい                  | stopでは調査・影響確認に限定      |

## 17. next_cline_prompt.md のテンプレート案

### 17.1 `ok` 用テンプレート

```markdown
# <Sprint X Task Y>: <Task名>

## 背景
- 前Taskでは <前Task要約> を完了した。

## 前Taskのレビュー結果
- `decision = ok`
- ただし正式承認ではない。

## 今回の目的
- `<next_task_candidate>` を進める。

## 変更対象
- <allowed_files>

## 変更してはいけないもの
- <forbidden_files>

## 安全境界
- <constraints_to_carry_forward>

## 確認コマンド
- <required_checks>
```

### 17.2 `needs_fix` 用テンプレート

```markdown
# <Sprint X Task Y Patch>: レビュー指摘事項の軽微補正

## 背景
- 前Taskは `needs_fix` 判定となった。

## 今回の目的
- 指摘箇所のみを修正する。

## 実施内容
- <修正対象一覧>

## 変更対象
- <allowed_files>

## 変更してはいけないもの
- 追加実装
- スコープ外修正
- <forbidden_files>

## 確認コマンド
- <required_checks>
```

### 17.3 `stop` 用テンプレート

```markdown
# <Sprint X Task Y Investigation>: 停止判断に伴う調査

## 背景
- 前Taskは `stop` 判定となった。

## 今回の目的
- 実装を進めず、原因調査と影響範囲確認のみを行う。

## 実施内容
- <調査項目>

## 変更対象
- 原則なし

## 変更してはいけないもの
- 実装追加
- 自動修正
- <forbidden_files>

## 確認コマンド
- <required_checks>
```

## 18. テスト・検証方針

今回のTaskでは文書追加のみであるため、pytestは必須ではない。

将来実装時の検証候補:

* `decision = ok` のとき次Task用プロンプトになる。
* `decision = needs_fix` のときPatch Task用プロンプトになる。
* `decision = stop` のとき調査用プロンプトになる。
* 禁止事項が必ず含まれる。
* allowed / forbidden files が反映される。
* required_checks が反映される。
* Human PM確認欄が含まれる。

## 19. 次Taskへの接続

次Task候補:

```text
Sprint 12 Task 3: next_cline_prompt.md 手動サンプル作成
```

目的:

* 実際の確定版 `review_result.json` を題材に、`next_cline_prompt.md` の手動サンプルを作る。
* `ok` パターンをまず作成する。
* 必要に応じて `needs_fix` / `stop` パターンは後続で作成する。

## 20. 完了判定

```text
Sprint 12 Task 2では、確定版 review_result から next_cline_prompt.md へ接続するための仕様を整理した。
これにより、次Taskで next_cline_prompt.md の手動サンプル作成へ進む前提が整った。
```
