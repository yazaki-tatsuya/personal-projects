# Sprint 14 Operational Hands-on Lab

> Status: この文書は Sprint 14 時点の experimental operational lab を記録した履歴資料であり、当時の Human PM review UX gap を露出させるための任意の参考資料です。
> 現在も操作理解には利用できますが、Phase 4 readiness の canonical baseline ではなく、完全自動の PM cockpit や一気通貫 UX が完成したことを意味しません。
> Phase 4 readiness の正式な参照先は [101_phase4_readiness_cleanup_report.md](./101_phase4_readiness_cleanup_report.md) であり、既存の責任分界・承認境界は変更しません。

> この文書は Human PM 向けの日本語 canonical 文書です。
> 目的は、pytest pass を見ることではなく、Human PM が input / output / judgment / next prompt drafting を一連で体験することです。
> 設計意味・責任分界・承認境界は既存文書から変更していません。

## 1. 目的

この Lab の目的は、Human PM が以下を一気通貫で体験することです。

```text
サンプル入力を見る
→ QA / Policy / Artifact Summary / PM briefing の出力を見る
→ 何が判断材料で、何が approval ではないかを読む
→ Proceed / Hold / Rework required を判断する
→ 次に Cline へ渡す指示文を作る
→ 現時点の UX gap を記録する
```

この Lab は、Sprint 14 時点での Operational review UX を Human PM 視点で確認するためのものです。Formal Approval の代替ではありません。

## 2. このLabで体験するUX

この Lab で辿る全体像は次のとおりです。

```text
Input / completion report
→ QA review note
→ Policy review note
→ Artifact Summary
→ PM briefing integrated view
→ Human PM judgment
→ Next Cline prompt
```

重要:

* どこかが現時点で CLI として一気通貫で動かない場合、その事実を誤魔化さず `UX gap` として記録します。
* Operational hands-on lab は、approval を自動化するためのものではありません。

## 3. 前提

この Lab は以下を前提にします。

* repository root で作業する
* `.venv\Scripts\python.exe` を使う
* `.venv\Scripts\python.exe` が無ければ停止する
* system Python では代替しない
* 実 API / LLM / External Executor / 本番操作は行わない
* Human PM final authority remains required.

作業開始前に、必ず以下を実行してください。

```powershell
git status --short
Test-Path ".venv\Scripts\python.exe"
```

停止条件:

* `.venv\Scripts\python.exe` が `False` の場合は停止する
* 以下の tracked changes が未コミットで残っていたら停止する
  * `M README.md`
  * `M docs/governance/97_docs_canonicalization_wave3_report.md`
  * `M docs/governance/98_sprint14_hands_on_practice_session.md`

停止時の報告文:

> 前回 Hands-on Operational Walkthrough Update の変更が未コミットのため、Operational Hands-on Lab は開始していません。まず前回Taskをcommitしてください。

## 4. 使う文書・生成物・テスト

この Lab では、以下を主に参照します。

### Usage guide

* [QA review note generator 利用ガイド](./66_qa_review_note_generator_usage_guide.md)
* [Policy review note generator 利用ガイド](./73_policy_review_note_generator_usage_guide.md)
* [Artifact summary generator 利用ガイド](./80_artifact_summary_generator_usage_guide.md)
* [PM briefing integration generator 利用ガイド](./87_pm_briefing_integration_generator_usage_guide.md)

### Sample output review

* [QA review note sample output review](./67_qa_review_note_sample_output_review.md)
* [Policy review note sample output review](./74_policy_review_note_sample_output_review.md)
* [Artifact summary sample output review](./81_artifact_summary_sample_output_review.md)
* [PM briefing integration サンプル出力レビュー](./88_pm_briefing_integration_sample_output_review.md)

### Review flow / understanding

* [Integrated Human PM Review Flow Assessment](./89_integrated_human_pm_review_flow_assessment.md)
* [Sprint 14 Human PM Review Flow Understanding Guide](./90_sprint14_human_pm_review_flow_understanding_guide.md)

### CLI tests

* `tests/test_qa_review_note_generator_cli.py`
* `tests/test_policy_review_note_generator_cli.py`
* `tests/test_artifact_summary_generator_cli.py`
* `tests/test_pm_review_briefing_generator_cli.py`

### 実装参照

* `governance/qa_review_note_generator.py`
* `governance/policy_review_note_generator.py`
* `governance/artifact_summary_generator.py`
* `governance/pm_review_briefing_generator.py`

### 参照できる sample input

* `examples/governance/external_executor_import/`

### 確認済みの実行導線

usage guide / CLI tests / 実装から、以下は確認済みです。

* QA review note generator

  ```powershell
  & .venv\Scripts\python.exe -m governance.qa_review_note_generator --input <governance_output_dir> --output <qa_review_note.md>
  ```

  * 出力: `qa_review_note.md`
  * 出力形式: Markdown

* Policy review note generator

  ```powershell
  & .venv\Scripts\python.exe -m governance.policy_review_note_generator --input <governance_output_dir> --output <policy_review_note.md>
  ```

  * 出力: `policy_review_note.md`
  * 出力形式: Markdown

* Artifact summary generator

  ```powershell
  & .venv\Scripts\python.exe -m governance.artifact_summary_generator --input <governance_output_dir> --output <artifact_summary.md>
  ```

  * 出力: `artifact_summary.md`
  * 出力形式: Markdown

* PM briefing integration generator

  ```powershell
  & .venv\Scripts\python.exe -m governance.pm_review_briefing_generator --input <governance_output_dir> --output <pm_review_briefing.md>
  ```

  * 出力: `pm_review_briefing.md`
  * 出力形式: Markdown

補足:

* 4 generator とも、CLI tests と実装で `--input` / `--output` 形が確認できます。
* 4 generator とも、既存 output file がある場合は overwrite しません。
* `qa_review_note.md` / `policy_review_note.md` / `artifact_summary.md` は `pm_review_briefing.md` の optional input として扱われます。
* `pm_review_briefing_generator` は required artifact が不足すると fail します。
* `.tmp\sprint14_pm_lab` への出力 path 自体は安全に使えますが、入力ディレクトリの中身が forbidden content 検知に触れる場合は生成が止まります。

## 5. 使わないもの / 実行しないもの

この Lab では以下を行いません。

* 実装変更
* tests / schemas / examples / runs の変更
* 実 API / LLM 呼び出し
* External Executor 起動
* Cline への自動投入
* Phase 4 本格設計
* Multi-agent coordination design の詳細化
* `_ja.md` 再作成
* commit / push / merge / PR 作成
* production operation

## 6. Lab workspace の作り方

最初に typing-level で以下を実行します。

```powershell
git status --short
Test-Path ".venv\Scripts\python.exe"
New-Item -ItemType Directory -Force .tmp\sprint14_pm_lab
```

` .tmp\sprint14_pm_lab` はローカル練習用 workspace です。コミットしません。

### 推奨 workspace の使い方

* `.tmp\sprint14_pm_lab\` を練習メモ / 一時出力 / 比較用 path として使う
* 入力・出力の安全確認ができるまで、既存 run artifact や repository 管理対象 path には書き込まない
* 既存 output がある場合、generator は overwrite しないため、毎回別 path に出すか cleanup してから再実行する

### cleanup 例

```powershell
Remove-Item -Recurse -Force .tmp\sprint14_pm_lab
```

### 現時点での実地確認メモ

* `examples/governance/external_executor_import/` は sample input として存在します。
* ただし、この sample input をそのまま generator に渡すと forbidden content 検知により fail するケースを確認しています。
* したがって、現時点の一番安全な walkthrough は sample output review 文書を開いて読む導線です。
* sanitized な local practice input を Human PM が自前で準備できる場合のみ、`.tmp\sprint14_pm_lab` への生成練習を行います。

## 7. Lab 0: 全体像を掴む

まず、以下の 3 つを確認します。

1. [Sprint 14 Human PM Review Flow Understanding Guide](./90_sprint14_human_pm_review_flow_understanding_guide.md)
2. [Integrated Human PM Review Flow Assessment](./89_integrated_human_pm_review_flow_assessment.md)
3. この文書の `2. このLabで体験するUX`

この段階では、次の点だけ押さえれば十分です。

* `pm_review_briefing.md` は入口であって approval artifact ではない
* QA / Policy / Summary は specialist layer であり、統合 view に吸収されても source に戻れる必要がある
* Human PM judgment は、出力物を読んだ後に人間が書くものである
* Next Cline prompt は judgment の結果として作るものであり、approval ではない

## 8. Lab 1: Happy path — evidenceが揃っているケースを読む

### Input

Happy path として、以下の 2 系統のうち安全な方を選びます。

1. **推奨**: sample output review 文書を input 代替として使う
2. **任意**: Human PM が別途 sanitized な local practice input を持っている場合のみ `.tmp\sprint14_pm_lab` に生成する

現時点では、repository 同梱の `examples/governance/external_executor_import/` をそのまま end-to-end input に使う導線は安定導線ではありません。

### Execute or Inspect

推奨の inspect 導線:

* [QA review note sample output review](./67_qa_review_note_sample_output_review.md)
* [Policy review note sample output review](./74_policy_review_note_sample_output_review.md)
* [Artifact summary sample output review](./81_artifact_summary_sample_output_review.md)
* [PM briefing integration サンプル出力レビュー](./88_pm_briefing_integration_sample_output_review.md)

任意の execute 導線:

```powershell
& .venv\Scripts\python.exe -m governance.qa_review_note_generator --input <sanitized_governance_output_dir> --output .tmp\sprint14_pm_lab\qa_review_note.md
& .venv\Scripts\python.exe -m governance.policy_review_note_generator --input <sanitized_governance_output_dir> --output .tmp\sprint14_pm_lab\policy_review_note.md
& .venv\Scripts\python.exe -m governance.artifact_summary_generator --input <sanitized_governance_output_dir> --output .tmp\sprint14_pm_lab\artifact_summary.md
& .venv\Scripts\python.exe -m governance.pm_review_briefing_generator --input <sanitized_governance_output_dir> --output .tmp\sprint14_pm_lab\pm_review_briefing.md
```

### Output to open

* sample output review を使う場合
  * `67_qa_review_note_sample_output_review.md`
  * `74_policy_review_note_sample_output_review.md`
  * `81_artifact_summary_sample_output_review.md`
  * `88_pm_briefing_integration_sample_output_review.md`
* generate できた場合
  * `.tmp\sprint14_pm_lab\qa_review_note.md`
  * `.tmp\sprint14_pm_lab\policy_review_note.md`
  * `.tmp\sprint14_pm_lab\artifact_summary.md`
  * `.tmp\sprint14_pm_lab\pm_review_briefing.md`

### What to read

* evidence が揃っている前提で、status / warnings / missing evidence / next action がどう見えるか
* `pass` / `ok` / `ready` が approval と分離されているか
* integrated view から source に戻れるか

### Human PM judgment

Proceed の例:

* 判断例: `Proceed`
* 理由: evidence が揃っており、remaining risks が可視化され、次アクションが narrow scope に保たれている
* ただし `Proceed` は自動 approval ではありません。

明示すべき boundary:

* Proceed is not automatic approval.
* QA pass is not approval.
* Policy pass is not approval.
* Human PM final authority remains required.

### Draft next Cline prompt

```markdown
# Next Cline Prompt Draft

Task: 既存 evidence と review note を踏まえ、次の小さな安全作業だけを行ってください。
Background: QA / Policy / Artifact Summary / PM briefing を Human PM が確認済みです。
Scope: 残っている小修正または文書追記のみ。
Allowed files: 今回 Human PM が明示した対象ファイルのみ。
Forbidden files: governance/, tests/, schemas/, examples/, runs/ など Human PM が禁止した領域。
Non-goals: 実API / LLM 呼び出し、External Executor 起動、本番操作。
Stop conditions: evidence が不足していると分かった場合は停止すること。
Validation commands: Human PM が明示した pytest / link check のみ。
Completion report must include: 変更ファイル、根拠、テスト結果、残リスク、approval boundary。
Approval boundary: この作業完了は approval ではありません。Human PM final authority remains required.
```

### UX gap note

* Happy path を sample output review で読む導線は安全だが、同梱 sample input から one-shot 生成する導線は現時点で弱い
* sample input と generated output の橋渡しが Human PM にとってまだ分かりにくい

## 9. Lab 2: QA / Policy / Artifact Summary / PM briefing の出力を順に読む

### Input

* QA review note
* Policy review note
* Artifact Summary
* PM briefing integrated view

この Lab は pytest ではなく、**出力ファイルを開いて読む** ことが前提です。

### Execute or Inspect

以下を順に開きます。

1. QA: [QA review note sample output review](./67_qa_review_note_sample_output_review.md)
2. Policy: [Policy review note sample output review](./74_policy_review_note_sample_output_review.md)
3. Summary: [Artifact summary sample output review](./81_artifact_summary_sample_output_review.md)
4. PM briefing: [PM briefing integration サンプル出力レビュー](./88_pm_briefing_integration_sample_output_review.md)

生成済みの local output がある場合は、同名の `.md` を直接開いてよいです。

### Output to open

* `qa_review_note.md` 相当
* `policy_review_note.md` 相当
* `artifact_summary.md` 相当
* `pm_review_briefing.md` 相当

### What to read

#### QA review note

* `status`
* `test result`
* `affected files`
* `missing evidence`
* `QA pass is not approval`

#### Policy review note

* `policy status`
* `prohibited operations`
* `scope risk`
* `evidence`
* `Policy pass is not approval`

#### Artifact Summary

* summarized artifacts
* missing artifacts
* raw prompt / raw response を保存しない境界
* `Artifact summary generated is not Formal Approval`

#### PM briefing integrated view

* QA / Policy / Summary の統合
* remaining risks
* recommended next action
* `PM briefing integrated view is not approval`

### Human PM judgment

この Lab の目的は、各 layer の役割を Human PM の言葉で言い分けられることです。

* QA は品質観点の整理
* Policy は禁止操作・承認境界・scope risk の整理
* Summary は completeness / missing / unknown の visibility layer
* PM briefing は統合 view

どれも approval ではありません。

### Draft next Cline prompt

```markdown
Task: QA / Policy / Summary / PM briefing を読んだ結果、未解消の evidence gap だけを埋めてください。
Background: Human PM は統合 view を確認済みですが、approval はまだ行っていません。
Scope: missing evidence の補完または wording 修正のみ。
Allowed files: Human PM が明示した対象ファイルのみ。
Forbidden files: approval artifact / production-related file / 非対象領域。
Validation commands: Human PM が明示した最小コマンドのみ。
Completion report must include: どの output を読めば次に判断できるか。
Approval boundary: QA pass / Policy pass / Artifact summary / PM briefing は approval ではありません。
```

### UX gap note

* `何を見るべきか` は sample output review に分散しており、1 画面で比較しにくい
* output file を直接開く導線より、文書 review 導線の方が現時点では強い

## 10. Lab 3: Evidence missing — Hold判断を書く

### Input

evidence missing の例:

* diff がない
* tests がない
* affected files が追えない
* source artifact との traceability が弱い

### Execute or Inspect

以下を読み、missing / unknown を探します。

* [QA review note sample output review](./67_qa_review_note_sample_output_review.md)
* [Policy review note sample output review](./74_policy_review_note_sample_output_review.md)
* [Artifact summary sample output review](./81_artifact_summary_sample_output_review.md)
* [PM briefing integration サンプル出力レビュー](./88_pm_briefing_integration_sample_output_review.md)

### Output to open

* `qa_review_note.md` の missing evidence 部分
* `policy_review_note.md` の warnings / Source Artifacts
* `artifact_summary.md` の `Missing / Unknown Evidence`
* `pm_review_briefing.md` の `Missing / Unknown Evidence`

### What to read

* evidence が無いことを warning のまま visible にしているか
* unknown を low risk に丸めていないか
* brief summary だけで判断しようとしていないか

### Human PM judgment

Hold の記入例:

* 判断例: `Hold`
* 理由: diff / tests / affected files / traceability のいずれかが不足しており、判断根拠が不十分
* 重要: Hold は rejection ではなく、evidence completion 要求です

### Draft next Cline prompt

```markdown
Task: Human PM judgment は Hold です。判断に必要な evidence を追加提示してください。
Background: 現状の review note / summary / briefing では traceability が不足しています。
Scope: 以下の evidence 補完のみ。
- git diff
- test result
- affected files list
- conclusion と source artifact の対応関係
Allowed files: 今回の evidence 整理に必要な対象のみ。
Forbidden files: 新規の実装変更、対象外 docs 再構成、実API / LLM 呼び出し、External Executor 起動。
Stop conditions: 追加 evidence が提示できない場合はそれ以上進めず停止すること。
Completion report must include: どの evidence が追加され、どの output を Human PM が開けばよいか。
Approval boundary: evidence 追加後も approval は Human PM が行います。
```

### UX gap note

* missing evidence の発見はできても、`では何を追加要求すべきか` が文書横断で少し組み立てにくい

## 11. Lab 4: Scope risk — Rework required判断を書く

### Input

scope risk の例:

* 実装対象外ファイルの変更
* 禁止操作の示唆
* README の大幅再構成
* boundary confusion を招く書き方

### Execute or Inspect

以下の観点で output を読む想定で進めます。

* Policy review の prohibited operation / boundary review
* Artifact Summary の scope / inventory / attention
* PM briefing の remaining risks / recommended next action

### Output to open

* `policy_review_note.md` 相当の prohibited operation / approval boundary sections
* `artifact_summary.md` 相当の scope summary
* `pm_review_briefing.md` 相当の risk / action sections

### What to read

* 対象外ファイル変更が visible か
* prohibited operation が warning ではなく stop-level concern になっているか
* Human PM の意図より scope が広がっていないか

### Human PM judgment

Rework required の記入例:

* 判断例: `Rework required`
* 理由: scope outside change または禁止操作リスクがあり、このまま proceed できない
* 差し戻し時は、何を戻し、何を禁止し、何を再検証するかを明記する

### Draft next Cline prompt

```markdown
Task: Human PM judgment は Rework required です。差し戻し内容に従って作業をやり直してください。
Background: 今回の変更には scope risk または禁止操作リスクがあります。
Scope: 指摘した対象のみ修正し、追加の横展開はしないこと。
Allowed files: Human PM が再許可したファイルのみ。
Forbidden files:
- 対象外ファイル
- README の大幅再構成
- governance/, tests/, schemas/, examples/, runs/ など今回禁止した領域
- 実API / LLM 呼び出し
- External Executor 起動
Non-goals: 新規機能追加、設計拡張、production operation。
Stop conditions: 再度 prohibited operation の疑いが出たら停止すること。
Validation commands: Human PM が指定した差分確認・pytest・link check のみ。
Completion report must include:
- 差し戻し指摘への対応一覧
- 対象外変更が消えていること
- 再検証結果
- 残るリスク
Approval boundary: Rework 完了は approval ではありません。
```

### UX gap note

* scope risk を見つけるための source traceability はあるが、`どこからどこまでが scope outside か` を Human PM が別途言語化する負荷はまだ高い

## 12. Lab 5: Next prompt readiness — 次Cline指示文を作る

### Input

この Lab では、QA / Policy / Summary / PM briefing を読んだ後の Human PM 判断を前提にします。

### Execute or Inspect

次 Cline prompt を作る前に、必ず以下を確認します。

* scope
* non-goals
* stop conditions
* allowed files
* forbidden files
* tests
* completion report requirements
* approval boundary

`next prompt readiness` は approval ではありません。

### Output to open

* `pm_review_briefing.md` 相当の `Next Prompt Readiness`
* `artifact_summary.md` 相当の missing / unknown
* `policy_review_note.md` 相当の boundary / prohibited operation

### What to read

* prompt を書くための前提が揃っているか
* 曖昧な scope が残っていないか
* forbidden files が抜けていないか
* Human PM が stop conditions を自分の言葉で書けるか

### Human PM judgment

この Lab の合格条件は、Human PM が「次の作業依頼を安全に狭く書ける」ことです。

* next prompt readiness は approval ではない
* draft できることと、実行許可が出たことは別である

### Draft next Cline prompt

以下のミニテンプレートを使って、実際に 1 本書きます。

```markdown
# Next Cline Prompt Draft

Task:
Background:
Scope:
Allowed files:
Forbidden files:
Non-goals:
Stop conditions:
Validation commands:
Completion report must include:
Approval boundary:
```

記入のコツ:

* `Task` は 1 つに絞る
* `Scope` は広げない
* `Allowed files` と `Forbidden files` を両方書く
* `Validation commands` は人が確認できる最小限にする
* `Approval boundary` に「approval ではない」を必ず残す

### UX gap note

* 次 Cline prompt に必要な材料は揃うが、現時点では各 output から prompt 要素を自動抽出する一本化導線は弱い
* Human PM が自力で `judgment → prompt` 変換する負荷がまだある

## 13. Lab 6: PM briefingから次アクションを決める

### Input

`pm_review_briefing.md` の integrated view を読んだ前提で進めます。

### Execute or Inspect

以下を確認します。

* recommended next action
* remaining risks
* missing / unknown evidence
* next prompt readiness
* source artifact traceability

### Output to open

* `pm_review_briefing.md` 相当
* 必要に応じて `qa_review_note.md` / `policy_review_note.md` / `artifact_summary.md`

### What to read

4 択で次アクションを決めます。

* `Proceed`
* `Hold`
* `Rework required`
* `Ask for clarification`

どの evidence が判断を支えているかも明記します。

### Human PM judgment

例:

* `Proceed`: evidence が十分で、次作業が narrow scope で書ける
* `Hold`: evidence が不足している
* `Rework required`: scope risk / prohibited operation / boundary confusion がある
* `Ask for clarification`: task intent や success criteria 自体が曖昧

### Draft next Cline prompt

```markdown
Task: Human PM judgment に従い、次のアクションだけを実施してください。
Background: PM briefing integrated view を読み、残リスクを確認済みです。
Scope: 今回の judgment に対応する最小範囲のみ。
Allowed files: Human PM 指定の対象のみ。
Forbidden files: 非対象領域、実API / LLM、External Executor、本番操作。
Stop conditions: judgment を支えた evidence が崩れる場合は停止すること。
Validation commands: Human PM が指定した確認コマンドのみ。
Completion report must include: 判断を支えた evidence への参照。
Approval boundary: PM briefing integrated view は approval ではありません。Human PM final authority remains required.
```

### UX gap note

* `recommended next action` はあるが、Human PM の 4 択 decision を直接記録する専用操作面はまだない

## 14. Human PM Judgment template

以下をそのまま使って記録します。

```markdown
# Human PM Judgment

Decision: Proceed / Hold / Rework required / Ask for clarification
Reason:
Evidence checked:
Outputs opened:
Risks:
Missing information:
Next action:
Approval boundary:
- This judgment is not automatic approval.
- Human PM final authority remains required.
```

推奨:

* `Evidence checked` には opened file と source artifact の両方を書く
* `Outputs opened` には実際に見た `.md` または review doc を列挙する
* `Reason` は 1 行で済ませず、判断材料との対応を残す

## 15. Next Cline Prompt template

本当に次に Cline へ渡せる形式のテンプレートです。

```markdown
# Next Cline Prompt Draft

Task:
Background:
Scope:
Allowed files:
Forbidden files:
Non-goals:
Stop conditions:
Validation commands:
Completion report must include:
Approval boundary:
- This prompt is not automatic approval.
- No API / LLM call.
- No External Executor launch.
- No production operation.
- Human PM final authority remains required.
```

補足:

* `Background` には読んだ output と Human PM judgment を入れる
* `Scope` を狭く保つ
* `Completion report must include` に、次に Human PM が何を読むべきかを書く

## 16. UX Observation Log

以下をそのまま記録欄として使います。

```markdown
# UX Observation Log

- 入力が分かりやすかったか:
- どのコマンドが怖かったか:
- どの出力ファイルを開くべきか分かったか:
- QA / Policy / Summary / PM briefing の違いを説明できるか:
- 判断に必要な情報は足りたか:
- 次Cline指示文を書ける感覚があったか:
- Phase 4前に改善したいUX:
```

## 17. 現時点のUX gap記録欄

以下の観点で記録してください。

* CLI が分かりにくい
* sample input が見つけづらい
* output path が分かりにくい
* QA / Policy / Summary / PM briefing の接続が見えにくい
* 次 Cline 指示文への変換が難しい
* approval boundary が読み取りづらい
* 一気通貫で動かす導線が足りない

この repository で現時点で記録しておきたい UX gap 例:

* `examples/governance/external_executor_import/` は存在するが、そのまま end-to-end generator input としては安定して使いにくい
* local で sanitized practice input を簡単に作る公式導線がまだ弱い
* sample output review 文書はあるが、実生成 output との往復導線がまだ細い
* Human PM judgment から next prompt への変換は、まだ手作業感が強い

## 18. Phase 4へ進む前のreadiness確認

以下を満たせるか確認します。

* Human PM が一連の出力を読める
* Hold / Rework required を書ける
* 次 Cline 指示文を書ける
* UX gap を説明できる
* Phase 4 Task 1 は design only で開始する
* autonomous execution / real API / external system operation / production operation はまだ禁止する

## 19. Acceptance Criteria

この Lab の acceptance criteria は以下です。

* pytest pass を見るだけではない
* input / output / judgment / next prompt の流れがある
* Happy path / evidence missing / scope risk / next prompt readiness のラボがある
* 生成物または sample output を開く手順がある
* UX gap を記録できる
* Human PM final authority が維持される
* 実 API / LLM / External Executor / production operation を行わない

## 20. Safety Boundary Confirmation

以下を明示的に確認します。

* Operational hands-on lab completion is not Formal Approval.
* QA pass is not approval.
* Policy pass is not approval.
* Artifact summary generated is not Formal Approval.
* PM briefing generated is not approval.
* PM briefing integrated view is not approval.
* Next prompt readiness is not approval.
* Human PM final authority remains required.
* No implementation behavior was changed.
* No runtime behavior was changed.
* No API / LLM call was executed.
* No External Executor was launched.
* No production operation was performed.

## 21. Recommended Next Step

まず進む候補:

```text
Sprint 14 operational hands-on execution by Human PM
```

その次の候補:

```text
Sprint 15 / Phase 4 Task 1: Multi-agent coordination design
```

順序:

* 先に Human PM が hands-on を実施して UX gap を把握する
* その後に Phase 4 の design only task へ進む

## PM Review Hands-on Runbook Follow-up

この文書は、end-to-end Human PM review UX lab の全体像を扱います。

実際に横に置いて、この順番で操作するための手順書は以下を参照してください。

- [Sprint 14 PM Review Hands-on Runbook](./100_sprint14_pm_review_hands_on_runbook.md)

この runbook の完了も Formal Approval ではありません。
Human PM final authority remains required.
