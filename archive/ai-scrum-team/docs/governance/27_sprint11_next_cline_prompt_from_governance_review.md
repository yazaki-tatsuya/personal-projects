# Sprint 11 Next Cline Prompt from Governance Review

## 1. この文書の目的

- Governance出力レビュー結果を次のCline指示文に接続する。
- Phase 1 MVPでは、AIに任せるのではなく、人間PMがレビュー結果を踏まえて次指示文を作る。
- OK / 要修正 / 停止ごとに、指示文の型を分ける。
- 次TaskでPhase 1 MVP運用手順書に統合できるようにする。

## 2. 前提となる運用フロー

```text
Clineで作業
  ↓
6入力ファイル化
  ↓
converter CLI実行
  ↓
Governance出力8ファイル生成
  ↓
人間PMレビュー
  ↓
OK / 要修正 / 停止を判定
  ↓
判定に応じた次Cline指示文を作成
```

この文書は、上記フローのうち「人間PMレビュー」後の結果を、次のCline作業へ安全に引き渡すための運用テンプレートを整理するものである。

## 3. 次Cline指示文に反映するGovernanceレビュー項目

| レビュー項目 | 参照ファイル | 次指示文への反映 |
| --- | --- | --- |
| QA | `qa_result.json`, `test_result.txt` | pytest結果、失敗有無、再確認コマンド |
| Policy | `policy_decision.json`, `policy_check_note.md` | policy pass/fail、warnings、禁止操作 |
| Approval | `approval.json`, `human_approval_note.md` | `not_requested` / approved / denied の扱い |
| Audit | `audit_event.jsonl` | 生成イベント、run_id整合性 |
| Summary | `human_summary.md` | 前回Taskの要約、次アクション |
| Diff | `git_diff.patch` | 変更範囲、禁止ファイル、文字化け |
| Evidence | `evidence.json` | 入力根拠の確認 |
| Artifact | `ai_artifact.json` | 変更成果物 |
| Runtime | `runtime.json` | run_id、executor、status |

ポイント:

- 次Cline指示文は、単に「次のTaskをやってください」と書くのではなく、前回レビュー結果の要約を最初に持つ。
- QA / Policy / Approval / Audit / Diff / 文字化け確認は、それぞれ独立して反映する。
- 特に `approval_status = not_requested` を approval 済みと誤読させないよう、文言を固定化する。

## 4. 判定別の次アクション

| 判定 | 次アクション |
| --- | --- |
| OK | 次の予定Taskへ進む |
| 要修正 | 修正対象を限定してPatch Taskを作る |
| 停止 | 作業を止め、原因調査・安全確認・人間判断を優先する |

補足:

- OKは自動承認ではない。
- `approval_status = not_requested` の場合でも、人間PMレビュー済みなら次へ進めることがある。
- 要修正では、変更してよいファイルを極小にする。
- 停止では、新規実装を進めない。

## 5. OKの場合の次Cline指示文テンプレート

```markdown
# <次Task名>

前回TaskのGovernanceレビュー結果はOKです。

## 前回Taskレビュー結果
- QA: <例: pytest green / 178 passed>
- Policy: <例: decision = pass / warningsなし / failuresなし>
- Approval: <例: approval_status = not_requested。自動承認ではなく、人間PMレビュー済みとして次へ進む>
- Audit: <例: policy_evaluated / approval_recorded を確認>
- Diff / Evidence: <例: Task範囲内。文字化けなし、または要注意点あり>
- Human Summary: <例: 作業概要と次アクションが明確>

## 今回の目的

## 変更してよいファイル

## 変更してはいけないファイル

## 実施内容

## 確認コマンド

## 完了報告に含めること

## 禁止事項
- raw prompt / raw response 保存禁止
- secret / token / password / `.env` 保存禁止
- commit / push / merge / PR作成禁止
- 実API / LLM / Azure / SaaS / DB / 本番操作禁止
```

使い方:

- 前回TaskがOKでも、レビュー結果の要点を省略しない。
- 次Taskへ進む際も、変更可能ファイルと禁止ファイルを明示する。
- 「前回TaskはOKだが diff に注意点あり」のような注意付きOKを反映できる構成にする。

## 6. 要修正の場合の次Cline指示文テンプレート

````markdown
# <前回Task名> Patch: <修正内容>

前回TaskのGovernanceレビュー結果は「要修正」です。

## 修正理由
- <例: README文字化け>
- <例: test_resultに実結果と異なる互換用文字列が混入>
- <例: Human Summaryの説明不足>
- <例: warningsの説明不足>

## 修正対象
変更してよいファイルは以下のみです。

```text
<file path>
```

## 変更してはいけないファイル

```text
<file path>
```

## 修正内容

## 確認コマンド

## 完了報告に含めること

## 禁止事項

* 新規実装の追加禁止
* Task範囲外の修正禁止
* raw prompt / secret / token 保存禁止
* commit / push / merge / PR作成禁止
````

使い方:

- Patch Taskでは「前回Taskの続き」ではなく、「どこを直すか」を明確にする。
- 修正対象は最小限に絞る。
- warning や文字化けなど、修正理由を箇条書きで具体化する。

## 7. 停止の場合の次Cline指示文テンプレート

```markdown
# <前回Task名> Stop: 安全確認と原因調査

前回TaskのGovernanceレビュー結果は「停止」です。

## 停止理由
- <例: pytest failed>
- <例: Policy fail>
- <例: secret / token 混入>
- <例: raw prompt保存>
- <例: 承認偽装>
- <例: 禁止操作検出>

## 今回の目的
新規実装は行わず、原因調査と安全確認のみを実施してください。

## 変更してよいファイル
原則なし。必要な場合は明示されたファイルのみ。

## 実施内容
- 原因調査
- 影響範囲確認
- 危険情報の有無確認
- 復旧方針案の作成

## 禁止事項
- 新規実装禁止
- commit / push / merge / PR作成禁止
- 実API / LLM / Azure / SaaS / DB / 本番操作禁止
- secret / tokenをログや文書に再掲禁止

## 完了報告に含めること
- 原因
- 影響範囲
- 復旧案
- 追加で人間判断が必要な点
```

使い方:

- 停止時は、問題の是正より先に安全確認を優先する。
- 新規実装や範囲拡大を防ぐため、変更可能ファイルは原則なしとする。
- denied / policy fail / secret混入のような重大事象では、人間判断前に前進しない。

## 8. QA結果の反映方法

- pytest greenなら次Taskへ進みやすい。
- `failed` が含まれる場合は要修正または停止。
- テスト未実行の場合は原則要修正。
- 実結果と異なる互換用文字列を入れてはいけない。
- 次指示文には実行した確認コマンドと結果を反映する。

反映例:

- OK系: `QA: pytest green / 178 passed を確認`。
- 要修正系: `QA: test_result.txt の記録不足のため再実行して記録すること`。
- 停止系: `QA: pytest failed のため新規実装を止め、失敗原因のみ調査すること`。

## 9. Policy Decision結果の反映方法

- `decision = pass` なら通常は前進可能。
- warningsがある場合は要修正または注意付きOK。
- failuresがある場合は停止。
- raw prompt / secret / token / `.env` / 禁止操作が疑われる場合は停止。
- `not_evaluated` は次Taskの注意点に入れる。

反映例:

- `Policy: decision = pass。not_evaluated があるため、次Taskでも未評価項目を注意点として保持する。`
- `Policy: warningsあり。warning解消または説明追記をPatch Taskで行う。`
- `Policy: fail のため、新規実装禁止で原因調査のみ実施する。`

## 10. Approval状態の反映方法

- `approval_status = not_requested` はPhase 1の通常状態。
- ただし自動承認ではない。
- 人間PMがレビュー済みなら次へ進める場合がある。
- `approved` にするのは明示承認フローができてから。
- `denied` の場合は停止。
- 次指示文には「approval_statusはnot_requestedだが、人間PMレビュー済みとして進める」など明記する。

反映の基本文:

```text
Approval: approval_status = not_requested。自動承認ではないが、人間PMレビュー済みとして今回のTaskへ進む。
```

この1文をテンプレート化しておくと、QA pass や Policy pass を approval 済みと誤解しにくくなる。

## 11. Audit Event結果の反映方法

- `policy_evaluated` / `approval_recorded` があるか確認する。
- run_id一貫性を見る。
- generated_filesに8出力があるか見る。
- Audit不足は要修正。
- run_id不一致は停止候補。

次指示文への反映ポイント:

- 前回Taskレビュー結果に、確認した audit event 名を明記する。
- `run_id` 不一致や欠落がある場合は、原因調査Taskに切り替える。
- completion event の `generated_files` 不足は、生成や記録の不備として修正対象にする。

## 12. Diff / Evidence / Artifact / Runtime確認結果の反映方法

- diffがTask範囲内ならOK。
- 変更禁止ファイルが混入していれば要修正または停止。
- evidence不足は要修正。
- artifactがTask範囲外なら要修正。
- runtimeのexecutor/status/run_id不整合は要修正または停止。
- 次指示文には変更許可ファイル・変更禁止ファイルを明確に書く。

反映の考え方:

- Diffは「何を変えたか」だけでなく、「次に何を変えてよいか」を決める材料にする。
- Evidenceは、次指示文で「この修正理由は何に基づくのか」を説明する根拠に使う。
- Artifactは、成果物がTask範囲内かを確認し、Task逸脱がないかを見る。
- Runtimeは、同じrunに基づくレビューかどうかを保証するために使う。

## 13. 文字化け・入力品質確認結果の反映方法

- READMEやdocs本文の文字化けは要修正または停止。
- diff内文字化けは要確認として扱う。
- Human Summaryが文字化けしている場合はレビュー不能として要修正。
- 次指示文には、文字化けがある場合の修正対象を明示する。
- UTF-8保存、BOM有無、VS Code保存状態への注意を含める。

反映例:

- `文字化け注意: git_diff.patch に一部文字化けが見えたため、今回のTaskでも docs / README の表示確認を行うこと。`
- `修正理由: README文字化けのため、UTF-8で再保存し内容確認を行う。`

## 14. 変更してよいファイル / 変更してはいけないファイルの書き方

良い例:

```markdown
## 変更してよいファイル
- `docs/governance/xx.md`
- `README.md`

## 変更してはいけないファイル
- `governance/`
- `tests/`
- `schemas/`
- `examples/`
```

悪い例:

```markdown
必要に応じて適宜修正してください
```

理由:

- AI開発ツールに曖昧な変更許可を与えない。
- Governance Layerでは変更範囲を明示することが重要。

補足:

- docs-only Taskでも、変更禁止ファイルを必ず書く。
- Patch Taskでは、変更してよいファイルを1〜数ファイルへ限定する。
- 停止Taskでは、原則変更なしと書くことで暴走を防ぐ。

## 15. 確認コマンドの書き方

| ケース | 確認コマンドの書き方 |
| --- | --- |
| コード変更あり | 対象テスト + 全体pytest |
| docsのみ | `git status --short` と必要に応じて全体pytest |
| CLI変更あり | CLI smoke + CLI tests + 全体pytest |
| schema変更あり | JSON構文確認 + schema tests + 全体pytest |
| run出力生成あり | CLI実行 + 出力8ファイル確認 + 全体pytest |

書き方の例:

- コード変更あり: `対象ユニットテスト`, `python -m pytest -q`
- docsのみ: `git status --short`
- CLI変更あり: `python -m governance.external_executor_converter --help`, `python -m pytest tests/test_external_executor_converter_cli.py -q`, `python -m pytest -q`
- schema変更あり: `python -m json.tool <file>`, `python -m pytest tests/test_governance_schemas.py -q`, `python -m pytest -q`
- run出力生成あり: `converter CLI実行`, `出力先確認`, `python -m pytest -q`

次指示文では、対象に応じて必要十分な確認コマンドだけを書く。不要な広範囲実行を毎回要求しない。

## 16. 完了報告に含めるべき内容

- 変更ファイル一覧
- 実施内容
- QA結果
- Policy観点の自己確認
- Approvalを自動付与していないこと
- Audit / Evidence確認
- 文字化け有無
- 制約違反なし
- git status
- changes.diff添付

完了報告で明示したい文言例:

- `approval_status を自動で approved に変更していないことを確認した。`
- `raw prompt / secret / token / .env の保存は行っていない。`
- `Task範囲外のファイル変更はない。`

## 17. Sprint 11 Task 1リハーサル結果を使った例

Sprint 11 Task 1 / 1.1 / 1.2を例にすると、レビュー結果は以下のように整理できる。

- QA: `178 passed`
- Policy: `decision = pass`
- Approval: `not_requested`
- Audit: `policy_evaluated`, `approval_recorded` あり
- Diff: 一部文字化けが見えたため注意点化
- 判定: Task 1.2後にOK

この結果を次Cline指示文へ渡す場合の要点:

- 前回TaskはOK
- 次TaskはGovernance出力レビュー手順作成
- 文字化け確認を明示観点に入れる
- docs / README のみ変更可
- converter / tests / schemas / runs は変更不可

例:

```markdown
# Sprint 11 Task 2: Governance出力レビュー手順作成

前回TaskのGovernanceレビュー結果はOKです。

## 前回Taskレビュー結果
- QA: pytest green / 178 passed
- Policy: decision = pass
- Approval: approval_status = not_requested。自動承認ではなく、人間PMレビュー済みとして次へ進む
- Audit: policy_evaluated / approval_recorded を確認
- Diff / Evidence: Task範囲内。ただし diff に一部文字化けが見えたため次Taskでも確認対象に含める
- Human Summary: 作業概要と次アクションが明確

## 今回の目的
Governance出力8ファイルを人間PMがレビューする手順を docs として整理する。

## 変更してよいファイル
- `docs/governance/26_sprint11_governance_output_review_procedure.md`
- `README.md`

## 変更してはいけないファイル
- `governance/`
- `tests/`
- `schemas/`
- `runs/`

## 確認コマンド
- `git status --short`

## 完了報告に含めること
- 変更ファイル一覧
- 文字化け確認結果
- 制約違反がないこと
```

## 18. まだ自動化しないこと

- 次Cline指示文の完全自動生成
- 人間PMレビューの省略
- Approval自動付与
- stopped状態からの自動復旧
- secret検出時の自動削除
- commit / push / PR作成
- 外部API / LLM / Azure / SaaS / DB / 本番操作

Phase 1 MVPでは、Governance出力はあくまで人間PMの判断材料であり、次指示文の最終作成者は人間PMとする。

## 19. 次Taskへの接続

次Taskは以下が自然である。

```text
Sprint 11 Task 4: Phase 1 MVP運用手順書
```

目的:

- ここまでの入力作成、CLI実行、Governance出力レビュー、次Cline指示文作成を1本の運用手順にまとめる。
- Phase 1 MVPとして繰り返し使える状態にする。

## 20. 完了判定

```text
Sprint 11 Task 3では、Governance出力レビュー結果を、次Cline指示文へ接続するための判定別テンプレートと反映ルールを整理した。
これにより、QA / Policy / Approval / Audit / Diff / 文字化け確認結果を、次のAI作業指示に反映できるようになり、Phase 1 MVPの「Governance出力を次アクションに使う」状態に近づいた。
```
