# Sprint 14 PM Review Hands-on Runbook

> Status: この文書は Sprint 14 時点の PM review hands-on runbook を残す historical document です。
> 現在も任意の参考手順として利用できますが、Phase 4 readiness の canonical Phase 4 entry point はこの文書ではなく [101_phase4_readiness_cleanup_report.md](./101_phase4_readiness_cleanup_report.md) です。
> この Runbook の存在は、完全自動の PM cockpit や一気通貫 UX の完成を意味せず、既存の責任分界・承認境界も変更しません。

この文書は、Human PM が 30〜45 分で Sprint 14 の PM review 操作を順番どおりに体験するための Runbook です。
説明資料ではなく、**横に置いてこの順番で操作する手順書**として使ってください。

## 1. このRunbookのゴール

この Runbook のゴールは、30〜45 分で Human PM として以下を一通り体験することです。

- 作業前安全確認
- 今回レビューする入力の読み取り
- QA review note の確認
- Policy review note の確認
- Artifact Summary の確認
- PM briefing integrated view の確認
- Human PM Judgment の記入
- 次に Cline へ渡す指示文の下書き
- UX gap の記録

重要:

- 目的は `pytest passed` を見ることではありません。
- 目的は、**入力・出力・判断・次 Cline 指示文までつなげて理解すること**です。
- この Runbook の完了は Formal Approval ではありません。
- Human PM final authority remains required.

## 2. 所要時間と進め方

- 想定時間: 30〜45 分
- 1 Step ずつ進めてください。
- 迷ったら無理に進めず、Step 8 の UX gap に書いてください。
- `.venv` がない場合、不明な実装差分がある場合、禁止操作の可能性がある場合は停止してください。
- 実 API / LLM 呼び出し、External Executor 起動、本番操作は行いません。

### このRunbookで使う確認済み導線

この Runbook では、usage guide / CLI test / 実装から確認できた導線だけを使います。

- 確認済み CLI 形
  - `governance.qa_review_note_generator`
  - `governance.policy_review_note_generator`
  - `governance.artifact_summary_generator`
  - `governance.pm_review_briefing_generator`
- 確認済み出力ファイル名
  - `qa_review_note.md`
  - `policy_review_note.md`
  - `artifact_summary.md`
  - `pm_review_briefing.md`
- 確認済み sample output review 文書
  - `docs/governance/67_qa_review_note_sample_output_review.md`
  - `docs/governance/74_policy_review_note_sample_output_review.md`
  - `docs/governance/81_artifact_summary_sample_output_review.md`
  - `docs/governance/88_pm_briefing_integration_sample_output_review.md`
- 確認済み sample input 候補
  - `examples/governance/external_executor_import/` は存在します。
  - ただし、99 lab と generator 実装の確認結果として、この sample input は forbidden content 検知で end-to-end 実行が止まる可能性があります。
  - そのため、この Runbook の安全な既定導線は **sample output review を開いて読む方法**です。

## 3. Step 0: 作業前安全確認

### 目的

Human PM review を始める前に、環境と差分の安全性を確認し、前回作業の残り差分が混ざっていない状態で始めることです。

### やること

1. repository root にいることを確認します。
2. 未コミット差分がないかを確認します。
3. `.venv\Scripts\python.exe` が使えることを確認します。
4. 前回 Operational Hands-on Lab の docs 差分が tracked changes として残っていないことを確認します。

### 打つコマンド / 開くファイル

```powershell
git status --short
Test-Path ".venv\Scripts\python.exe"
```

### 期待結果

- `git status --short` に不明な変更がない
- `.venv\Scripts\python.exe` が `True`
- 前回の対象差分が tracked changes として残っていない

### 確認ポイント

- 不明な実装差分がないか
- 以前の作業途中の docs 差分が混ざっていないか
- system Python で代替しないこと
- 未追跡の `changes.diff` / `changes_Sprint14_*.diff` だけなら継続可能であること

### ここで理解すること

Human PM review 前に、まず環境と差分の安全性を確認する必要があります。レビューの品質は、入力の安全性と作業文脈の明確さに依存します。

### 次に進む条件

- `.venv` が存在する
- 不明な実装差分がない
- 変更がある場合は自分が意図した docs-only 変更である

## 4. Step 1: 今回レビューする入力の全体像を確認する

### 目的

generator 出力を読む前に、今回レビュー対象の入力・差分・証跡の全体像を理解することです。

### やること

1. 作業ツリーの変更状況を確認します。
2. 差分の量と対象ファイルの傾向を把握します。
3. 今回レビュー入力として、completion report / changed files / diff / test results / evidence / missing evidence / scope / non-goals を読む観点を持ちます。
4. sample input をそのまま使えるか、それとも sample output review を読むべきかを判断します。

### 打つコマンド / 開くファイル

```powershell
git status --short
git --no-pager diff --stat
```

開く候補:

- 直前の Cline 完了報告
- `changes.diff`（存在する場合のみ。作業対象外）
- `docs/governance/99_sprint14_operational_hands_on_lab.md`
- `examples/governance/external_executor_import/`

UX gap:

- repository 同梱 sample input の `examples/governance/external_executor_import/` は存在しますが、99 lab の確認結果では forbidden content 検知によりそのまま end-to-end 実行が安定導線ではありません。
- そのため、sample input を断定的な既定入力として扱わず、**代替として直前の Cline 完了報告と `changes.diff` を入力として読む**、または sample output review を読む導線を採用します。

### 期待結果

- 何が変わったかを自分の言葉で言える
- どのファイル群がレビュー対象かを説明できる
- test 結果や evidence の有無を確認できる
- scope 外操作の疑いがあるかどうかを見分けられる

### 確認ポイント

- 何が変わったか
- どのファイルが対象か
- test 結果があるか
- evidence が足りているか
- scope 外操作がないか
- missing evidence を無視していないか

### ここで理解すること

Human PM は、完了報告だけでなく evidence を見ます。入力を理解しないまま QA / Policy 出力を読んでも、Proceed / Hold / Rework required の判断はできません。

### 次に進む条件

- 入力として何を読むかを決めた
- sample input が安定導線でない場合、sample output review を代替導線として選べた
- changed files / diff / test result / evidence の観点を把握した

## 5. Step 2: QA review note を確認する

### 目的

QA review note が何を根拠に quality 観点の判断材料を出しているかを理解することです。

### やること

1. まず sample output review を読むか、sanitized input がある場合のみ generator を実行するかを選びます。
2. 実行する場合は、既存出力を上書きしないこと、forbidden content があると停止することを前提にします。
3. `qa_review_note.md` または sample output review を開き、status / decision candidate / missing evidence を確認します。
4. `QA pass is not approval.` を明確に確認します。

### 打つコマンド / 開くファイル

safe 実行形（sanitized input がある場合のみ）:

```powershell
& .venv\Scripts\python.exe -m governance.qa_review_note_generator --input <governance_output_dir> --output .tmp\sprint14_pm_lab\qa_review_note.md
```

既定の安全導線として開くファイル:

- `docs/governance/67_qa_review_note_sample_output_review.md`
- `.tmp\sprint14_pm_lab\qa_review_note.md`（生成できた場合のみ）

CLI が安全に実行できる条件:

- `.venv\Scripts\python.exe` が存在する
- `--input` に sanitized な governance artifact directory がある
- 出力先 `qa_review_note.md` が未作成である
- forbidden content が含まれていない

UX gap:

- 同梱 sample input をそのまま実行入力に使う安定導線は確認できていません。
- 代わりに、sample output review を読みながら「QA が何を根拠に candidate を出すか」を確認してください。

### 期待結果

- QA status / decision candidate / test result / affected files / missing evidence を追える
- QA が approval ではなく quality 観点の判断材料だと説明できる

### 確認ポイント

- QA status / decision candidate
- test result
- affected files
- missing evidence
- review note が何を根拠にしているか
- `QA pass is not approval`

### ここで理解すること

QA は品質観点の判断材料であり、Formal Approval ではありません。tests passed は重要な signal ですが、それだけで Human PM judgment にはなりません。

### 次に進む条件

- QA 出力または sample review で、何を確認しているか説明できる
- QA pass と approval の違いを説明できる

## 6. Step 3: Policy review note を確認する

### 目的

Policy review note が、安全性・禁止操作・scope 境界の観点から何を確認しているかを理解することです。

### やること

1. sample output review を読むか、sanitized input がある場合のみ generator を実行します。
2. prohibited operations / forbidden content / secret / token / raw prompt / raw response の観点を確認します。
3. `policy status` と `policy decision candidate` を approval と混同しないように読みます。
4. `Policy pass is not approval.` を明確に確認します。

### 打つコマンド / 開くファイル

safe 実行形（sanitized input がある場合のみ）:

```powershell
& .venv\Scripts\python.exe -m governance.policy_review_note_generator --input <governance_output_dir> --output .tmp\sprint14_pm_lab\policy_review_note.md
```

既定の安全導線として開くファイル:

- `docs/governance/74_policy_review_note_sample_output_review.md`
- `.tmp\sprint14_pm_lab\policy_review_note.md`（生成できた場合のみ）

CLI が安全に実行できる条件:

- `.venv\Scripts\python.exe` が存在する
- `--input` に governance artifact directory がある
- 出力先 `policy_review_note.md` が未作成である
- forbidden content が検知されない

UX gap:

- same sample input をそのまま安定実行できることは確認できていません。
- 代わりに sample output review から、Header / Executive Summary / Prohibited Operation Review / Approval Boundary Review を開いて読みます。

### 期待結果

- policy status / prohibited operations / scope risk / evidence / missing evidence を追える
- Policy の pass が承認ではないことを説明できる

### 確認ポイント

- policy status
- prohibited operations
- scope risk
- secret / token / raw prompt / raw response
- evidence
- `Policy pass is not approval`

### ここで理解すること

Policy は安全性・禁止操作・scope 観点の判断材料です。Policy pass でも Formal Approval ではなく、Human PM による最終判断は残ります。

### 次に進む条件

- Policy 出力または sample review で、どこを見れば risk を把握できるか説明できる
- Policy pass と approval の違いを説明できる

## 7. Step 4: Artifact Summary を確認する

### 目的

Artifact Summary が、複数 artifact の読み負担を下げる要約であって、判断そのものではないことを理解することです。

### やること

1. sample output review を読むか、sanitized input がある場合のみ generator を実行します。
2. `Artifact Inventory`、`Change / Scope Summary`、`Missing / Unknown Evidence`、`Human PM Attention` を確認します。
3. QA / Policy / PM briefing が missing の場合も隠さず見えるかを確認します。
4. `Artifact summary generated is not Formal Approval.` を確認します。

### 打つコマンド / 開くファイル

safe 実行形（sanitized input がある場合のみ）:

```powershell
& .venv\Scripts\python.exe -m governance.artifact_summary_generator --input <governance_output_dir> --output .tmp\sprint14_pm_lab\artifact_summary.md
```

既定の安全導線として開くファイル:

- `docs/governance/81_artifact_summary_sample_output_review.md`
- `.tmp\sprint14_pm_lab\artifact_summary.md`（生成できた場合のみ）

CLI が安全に実行できる条件:

- `.venv\Scripts\python.exe` が存在する
- `--input` に governance artifact directory がある
- 出力先 `artifact_summary.md` が未作成である
- forbidden content が含まれていない

### 期待結果

- どの artifact を要約しているか説明できる
- missing artifacts / unknown evidence を見落とさずに読める
- summary が判断を代替していないと説明できる

### 確認ポイント

- どの artifact を要約しているか
- missing artifacts
- raw prompt / raw response が保存されていないこと
- summary が判断を代替していないこと
- `Artifact summary generated is not Formal Approval`

### ここで理解すること

Summary は読む負担を下げる補助ですが、PM 判断を代替しません。要約が読みやすくても、Human PM は source artifact や missing evidence に戻る必要があります。

### 次に進む条件

- Summary の役割が「読む負担を下げること」であり「承認すること」ではないと説明できる
- missing artifacts / unknown evidence を確認できた

## 8. Step 5: PM briefing integrated view を確認する

### 目的

PM briefing integrated view が specialist outputs を統合した cockpit view であり、承認ではないことを理解することです。

### やること

1. sample output review を読むか、sanitized input がある場合のみ generator を実行します。
2. `AI Note Integration Summary`、`QA Review Note Summary`、`Policy Review Note Summary`、`Artifact Summary Highlights`、`Missing / Unknown Evidence`、`Next Prompt Readiness` を確認します。
3. integrated view が source traceability をつぶしていないかを見ます。
4. `PM briefing integrated view is not approval.` を確認します。

### 打つコマンド / 開くファイル

safe 実行形（sanitized input がある場合のみ）:

```powershell
& .venv\Scripts\python.exe -m governance.pm_review_briefing_generator --input <governance_output_dir> --output .tmp\sprint14_pm_lab\pm_review_briefing.md
```

既定の安全導線として開くファイル:

- `docs/governance/88_pm_briefing_integration_sample_output_review.md`
- `.tmp\sprint14_pm_lab\pm_review_briefing.md`（生成できた場合のみ）

CLI が安全に実行できる条件:

- `.venv\Scripts\python.exe` が存在する
- `runtime.json` / `evidence.json` / `ai_artifact.json` / `qa_result.json` / `policy_decision.json` / `approval.json` / `audit_event.jsonl` / `human_summary.md` が揃っている
- 出力先 `pm_review_briefing.md` が未作成である
- forbidden content が検知されない

UX gap:

- PM briefing generator は required artifact 不足で fail します。
- 安定した sample input をこの repository 内で既定導線として断定できないため、まず sample output review から読む方法を標準とします。

### 期待結果

- QA / Policy / Summary がどう統合されているか説明できる
- remaining risks と recommended next action を読み取れる
- integrated view が approval ではないと説明できる

### 確認ポイント

- QA / Policy / Summary がどう統合されているか
- remaining risks
- recommended next action
- Human PM required
- `PM briefing integrated view is not approval`

### ここで理解すること

PM briefing は cockpit view であり、判断材料を統合します。しかし承認そのものではなく、Human PM final authority を置き換えません。

### 次に進む条件

- integrated view の役割と限界を説明できる
- PM briefing が approval ではないと説明できる

## 9. Step 6: Human PM Judgment を書く

### 目的

確認した入力と review outputs を、Human PM の意思決定文に変換することです。

### やること

1. Step 1〜5 で見た evidence と missing evidence を振り返ります。
2. `Proceed / Hold / Rework required / Ask for clarification` のどれかを選びます。
3. 理由、確認済み evidence、残リスク、足りない情報、次 action を短く書きます。
4. judgment 自体が自動承認ではないことを明記します。

### 打つコマンド / 開くファイル

開くファイル:

- Step 1〜5 で開いた sample output review または生成済み `.md`
- 自分のメモ用ファイルまたは作業ノート

### 期待結果

- Human PM としての判断を 1 件書ける
- Proceed / Hold / Rework required / Ask for clarification の違いを説明できる

### 確認ポイント

- Proceed にする条件
- Hold にする条件
- Rework required にする条件
- Ask for clarification にする条件
- evidence 不足を見落としていないか

### ここで理解すること

Human PM の仕事は、AI 出力を読んで次の意思決定に変換することです。review note や briefing を読むだけではなく、最終的に判断文として残す必要があります。

### 記入欄

```markdown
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

### 次に進む条件

- Judgment を 1 件書いた
- なぜその判断にしたかを evidence と結びつけて説明できる

## 10. Step 7: 次Cline指示文を書く

### 目的

Human PM Judgment を、次に Cline へ渡せる具体的な指示文に変換することです。

### やること

1. Step 6 の判断結果を見ながら、Task / Scope / Allowed files / Forbidden files / Stop conditions を整理します。
2. evidence 不足があれば、追加提出の要求を明記します。
3. scope risk があれば、差し戻し条件を明記します。
4. validation commands と completion report の必須項目を明記します。

### 打つコマンド / 開くファイル

開くファイル:

- Step 6 の Judgment メモ
- `docs/governance/99_sprint14_operational_hands_on_lab.md`
- 必要に応じて `changes.diff` や直前の完了報告

### 期待結果

- 次に Cline に渡せる prompt draft を 1 本書ける
- judgment 結果が次指示文に反映されている

### 確認ポイント

- 判断結果が次指示文に反映されているか
- evidence 不足なら evidence 追加要求があるか
- scope risk なら差し戻し条件があるか
- stop conditions があるか
- forbidden files が明記されているか

### ここで理解すること

PM review の出口は「承認」だけではありません。**次に AI へ何をさせるかを明確にすること**が Human PM の実操作です。

### 記入欄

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
- Generated notes / briefings are not Formal Approval.
- Human PM final authority remains required.
```

### 次に進む条件

- Next Cline Prompt Draft を 1 本書いた
- stop conditions / forbidden files / validation commands を含めた

## 11. Step 8: UX gap を記録する

### 目的

今回の hands-on で迷った点や怖かった点を、Phase 4 前の設計入力として残すことです。

### やること

1. どこで迷ったかを思い出します。
2. 入力、出力、コマンド、判断、次 prompt 作成のどこが分かりにくかったかを書きます。
3. 特に、sample input の不安定さや、どのファイルを開けばよいか分かりづらい点を記録します。
4. 改善してほしい UX を短く箇条書きにします。

### 打つコマンド / 開くファイル

開くファイル:

- 自分のメモ用ファイルまたは作業ノート
- Step 1〜7 で使った文書

### 期待結果

- UX gap を 1 件以上書ける
- どこが手順化不足か、どこが入力不足かを説明できる

### 確認ポイント

- 入力が分かりやすかったか
- どの出力ファイルを開くべきか分かったか
- QA / Policy / Summary / PM briefing の違いを説明できるか
- どのコマンドが怖かったか
- どこで迷ったか
- 判断に必要な情報は足りたか
- 次 Cline 指示文を書ける感覚があったか

### ここで理解すること

UX gap は失敗ではなく、Phase 4 設計の重要な入力です。迷いを残すこと自体が、この Runbook の成果物です。

### 記入欄

```markdown
- 入力が分かりやすかったか:
- どの出力ファイルを開くべきか分かったか:
- QA / Policy / Summary / PM briefing の違いを説明できるか:
- どのコマンドが怖かったか:
- どこで迷ったか:
- 判断に必要な情報は足りたか:
- 次Cline指示文を書ける感覚があったか:
- Phase 4前に改善したいUX:
```

### 次に進む条件

- UX gap を 1 件以上書いた
- 改善したい UX を 1 件以上言語化した

## 12. Step 9: Phase 4へ進めるかを確認する

### 目的

Runbook 実施後に、Phase 4 へ進む前提理解が揃っているかを確認することです。

### やること

1. QA / Policy / Summary / PM briefing の違いを口頭またはメモで説明します。
2. PM briefing が approval ではないことを説明します。
3. Proceed / Hold / Rework required の判断を書けることを確認します。
4. 次 Cline 指示文を書けることを確認します。
5. UX gap を説明できることを確認します。
6. Phase 4 は design only で始める制約を再確認します。

### 打つコマンド / 開くファイル

開くファイル:

- この Runbook 全体
- Step 6 の Judgment
- Step 7 の Next Cline Prompt Draft
- Step 8 の UX gap メモ

### 期待結果

- Human PM として最低限の review 操作の流れを説明できる
- Phase 4 を design only で始める制約を説明できる

### 確認ポイント

- QA / Policy / Summary / PM briefing の違いを説明できる
- PM briefing が approval ではないと説明できる
- Proceed / Hold / Rework required を書ける
- 次 Cline 指示文を書ける
- UX gap を説明できる
- Phase 4 Task 1 は design only で開始する
- autonomous execution / real API / external system operation / production operation はまだ禁止する

### ここで理解すること

Runbook を完了しただけでは次フェーズに自動移行しません。理解・判断・制約説明までできて初めて、Human PM として次の design-only task を安全に開始できます。

### 次に進む条件

- runbook を最後まで実施した
- Human PM Judgment を書いた
- Next Cline Prompt Draft を書いた
- UX gap を書いた
- Phase 4 を design only で始める制約を説明できる

## 13. Completion Checklist

- [ ] Step 0 の安全確認を実施した
- [ ] 入力 / completion report / diff / test result を確認した
- [ ] QA review note または sample output review を読んだ
- [ ] Policy review note または sample output review を読んだ
- [ ] Artifact Summary または sample output review を読んだ
- [ ] PM briefing integrated view または sample output review を読んだ
- [ ] Human PM Judgment を書いた
- [ ] Next Cline Prompt Draft を書いた
- [ ] UX gap を書いた
- [ ] Formal Approval ではない境界を確認した

## 14. Troubleshooting

### `.venv` がない

- 停止してください。
- system Python で代替しないでください。
- Step 0 の条件を満たしてから再開してください。

### generator が入力不足で失敗する

- `pm_review_briefing_generator` は required artifact 不足で fail します。
- required artifact が揃っていない場合は、sample output review を読む導線に切り替えてください。
- UX gap に「required artifact が揃わないと操作手順を完走しづらい」と記録してください。

### sample input が forbidden content で止まる

- これは隠すべき失敗ではなく、安全境界が働いた結果です。
- そのまま突破しようとせず、sample output review を読む導線に切り替えてください。
- どの入力が使いづらかったかを UX gap に書いてください。

### output file が作成されない

- 既存出力ファイルがあると overwrite されません。
- output path を変えるか、別の空 path を使って再試行してください。
- それでも難しい場合は sample output review を先に読んでください。

### どのファイルを開けばよいか分からない

- まず以下の 4 つから始めてください。
  - `docs/governance/67_qa_review_note_sample_output_review.md`
  - `docs/governance/74_policy_review_note_sample_output_review.md`
  - `docs/governance/81_artifact_summary_sample_output_review.md`
  - `docs/governance/88_pm_briefing_integration_sample_output_review.md`
- 次に Step 6 の Judgment と Step 7 の Prompt Draft を書いてください。

### QA pass / Policy pass を approval と誤解しそうになる

- Step 2〜5 の承認境界をもう一度読み直してください。
- `pass` / `ok` / `generated` / `integrated` は Formal Approval ではありません。
- Human PM final authority remains required.

### CLI が怖い場合は sample output review を読むところから始める

- この Runbook の既定導線は sample output review を使う方法です。
- 実行できる sanitized input が確認できるまでは、無理に generator を回さなくて構いません。

## 15. Safety Boundary Confirmation

- Hands-on runbook completion is not Formal Approval.
- QA pass is not approval.
- Policy pass is not approval.
- Artifact summary generated is not Formal Approval.
- PM briefing generated is not approval.
- PM briefing integrated view is not approval.
- Next prompt readiness is not approval.
- Human PM final authority remains required.
- No implementation behavior was changed.
- No runtime behavior was changed.
- No API / LLM call was executed.
- No External Executor was launched.
- No production operation was performed.

## 16. Recommended Next Step

まず進む候補:

```text
Sprint 14 operational hands-on execution by Human PM
```

その次の候補:

```text
Sprint 15 / Phase 4 Task 1: Multi-agent coordination design
```

順序の注意:

- 先にこの Runbook を実施し、UX gap を把握してください。
- その後に、Phase 4 を **design only** で開始してください。
