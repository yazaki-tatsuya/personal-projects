# Human PM Assisted AI Team Role Design

## 1. この文書の目的

* Phase 3開始点としてHuman PM補助型AIチームの役割を設計する。
* 複数AIが何を読み、何を出し、どこでHuman PMへ戻すかを整理する。
* まだ実装ではなく設計である。
* Phase 4の複数AIエージェント協調へ進む前段である。

## 2. Phase 3 の位置づけ

```text
Phase 3 = 人間PM補助型AIチーム
```

* Phase 1ではGovernance出力MVPを作った。
* Phase 2ではreview_result / next prompt支援を整えた。
* Phase 2.5ではinput builderにより入口側の手作業を減らした。
* Phase 3では、Human PMの判断を補助するAIロールを分ける。
* Phase 3は自律型AIチームではない。
* Phase 3はHuman PMを中心に置いた補助型チームである。

## 3. 目指すチーム像

```text
機長はHuman PM。AIは副操縦士・専門スタッフとして補助する。
```

* Human PMがvision / priority / final decisionを持つ。
* AIはartifactを読み、要約・点検・指示文化を支援する。
* AIは勝手に実行しない。
* AIはHuman PMに判断材料を返す。
* AIを増やすほど重要になるのは性能ではなく管制設計である。

## 4. 基本原則

* Human PM final authority
* Explicit approval only
* Artifact-based collaboration
* Least authority
* No hidden execution
* No raw prompt / secret storage
* Escalation by default
* QA pass is not approval
* Policy pass is not approval
* Review ok is not approval
* Human readable first

補足:

* Human PMが最終責任者である。
* AIは補助役であり、Human PMを置き換えない。
* AIはFormal Approvalを行わない。
* AIは `approval_status: approved` を自動付与しない。
* AIは `policy_decision: pass` を自動確定しない。
* AIはcommit / push / merge / PR作成を行わない。
* AIはAzure / SaaS / DB / 本番操作を行わない。
* AIは実API / LLM呼び出しを勝手に行わない。
* AIはCline自動投入を行わない。
* raw prompt / raw response / system prompt / secret / token / `.env` を保存しない。
* AIごとの権限境界を明確にする。
* エスカレーション条件を明確にする。

## 5. Human PM の役割

責務:

* 最終判断
* 優先順位決定
* 作業着手可否判断
* converter実行可否判断
* Governance出力レビュー
* Formal Approval
* エスカレーション判断
* 次Task選定

読めるartifact例:

* Cline完了報告
* `changes.diff`
* input 6 files
* Governance outputs
* `review_result_template.md`
* finalized `review_result.json/md`
* `next_cline_prompt_draft.md`
* `next_cline_prompt.md`

出すartifact例:

* Human decision
* finalized review_result
* approved next prompt
* stop / needs_fix / ok 判断

注意事項:

* AI出力を無確認で承認しない。
* QA pass / policy pass / review ok をFormal Approvalと混同しない。

## 6. PM補助AI の役割

責務:

* 全体状況の整理
* Sprint / Phase進捗の整理
* 次Task候補の整理
* Human PM判断材料の統合
* 各AI出力の突き合わせ
* エスカレーション要否の整理

読むartifact:

* Governance outputs
* `human_summary.md`
* `review_result_template.md`
* finalized `review_result.json/md`
* `next_cline_prompt_draft.md`
* Phase / Sprint docs

出すartifact:

* PM briefing
* next action recommendation
* risk summary
* decision checklist

判断可能範囲:

* 推奨はできる。
* 最終判断はしない。

## 7. QA AI の役割

責務:

* `test_result.txt` / `qa_result.json` の確認
* passed / failed / skipped / not_run の整理
* テスト不足の指摘
* diffとテスト結果の整合確認
* regression risk の整理

読むartifact:

* `git_diff.patch`
* `test_result.txt`
* `qa_result.json`
* `human_summary.md`
* relevant test docs

出すartifact:

* QA review note
* test risk summary
* missing test checklist
* needs_fix recommendation

判断可能範囲:

* QA観点で needs_fix 推奨はできる。
* QA passをFormal Approvalにはしない。

## 8. Policy AI の役割

責務:

* `policy_check_note.md` / `policy_decision.json` の確認
* 禁止操作の有無確認
* secret / token / `.env` 混入確認
* raw prompt / raw response / system prompt保存の有無確認
* approval混同リスクの指摘
* stop条件の整理

読むartifact:

* `policy_check_note.md`
* `policy_decision.json`
* `approval.json`
* `audit_event.jsonl`
* `git_diff.patch`
* `human_summary.md`

出すartifact:

* Policy review note
* policy risk summary
* stop / needs_fix recommendation
* forbidden content finding

判断可能範囲:

* stop推奨はできる。
* policy pass確定はしない。
* approvalはしない。

## 9. Summary AI の役割

責務:

* Cline完了報告の要約
* `executor_run.md` draft整理
* `human_summary.md` の読みやすさ確認
* 複数artifactの要点統合
* Human PM向け短縮版作成

読むartifact:

* Cline完了報告
* `executor_run.md`
* `human_summary.md`
* `evidence.json`
* `ai_artifact.json`
* `runtime.json`

出すartifact:

* concise summary
* artifact summary
* PM-readable brief
* change overview

判断可能範囲:

* 要約と構造化に留める。
* ok / needs_fix / stop の最終判断はしない。

## 10. Prompt作成AI の役割

責務:

* finalized `review_result` から次Cline指示文draftを作る
* `next_prompt_inputs` を反映する
* allowed_files / forbidden_files / checks を指示文に反映する
* needs_fix / stop / ok に応じた指示文を作る
* Human PMが貼り付ける前の候補を作る

読むartifact:

* finalized `review_result.json`
* `next_cline_prompt_draft.md`
* previous task context
* Governance outputs

出すartifact:

* `next_cline_prompt_draft.md`
* prompt checklist
* instruction risk note

判断可能範囲:

* 指示文候補を作る。
* Clineへ自動投入しない。
* task scopeを勝手に広げない。

## 11. 各AIが読むartifact

| AI Role    | 主に読むartifact                                                                           |
| ---------- | -------------------------------------------------------------------------------------- |
| PM補助AI     | `human_summary.md`, `review_result_template.md`, finalized `review_result`, phase docs |
| QA AI      | `git_diff.patch`, `test_result.txt`, `qa_result.json`                                  |
| Policy AI  | `policy_check_note.md`, `policy_decision.json`, `approval.json`, `audit_event.jsonl`   |
| Summary AI | Cline完了報告, `executor_run.md`, `human_summary.md`, `evidence.json`                      |
| Prompt作成AI | finalized `review_result.json`, `next_prompt_inputs`, `next_cline_prompt_draft.md`     |

## 12. 各AIが出すartifact

| AI Role    | 出すartifact                                                            |
| ---------- | --------------------------------------------------------------------- |
| PM補助AI     | PM briefing, next action recommendation, risk summary                 |
| QA AI      | QA review note, test risk summary, missing test checklist             |
| Policy AI  | policy review note, forbidden content finding, stop recommendation    |
| Summary AI | concise summary, artifact summary, PM-readable brief                  |
| Prompt作成AI | `next_cline_prompt_draft.md`, prompt checklist, instruction risk note |

## 13. AIごとの判断可能範囲

* PM補助AI: 推奨・整理まで
* QA AI: QA観点のneeds_fix推奨まで
* Policy AI: policy観点のstop/needs_fix推奨まで
* Summary AI: 要約・構造化まで
* Prompt作成AI: 指示文draft作成まで
* 全AI共通: Formal Approval不可、実行不可、最終判断不可

## 14. AIごとの禁止事項

全AI共通の禁止:

* Formal Approval
* `approval_status: approved` 自動設定
* `policy_decision: pass` 自動確定
* commit / push / merge / PR作成
* Azure / SaaS / DB / 本番操作
* 実API / LLM呼び出し
* Cline自動投入
* raw prompt / raw response / system prompt / secret / token / `.env` の保存
* task scopeの無断拡大
* Human PM判断の置換

## 15. Human PMへのエスカレーション条件

* test failed
* test not_run
* policy warning / fail
* approval_status が approved になっている
* forbidden content疑い
* `.env` / secret / token 混入疑い
* diffに対象外ファイル混入
* `.tmp/` や generated file 混入
* Cline完了報告とdiffの不一致
* task scope逸脱
* next promptがscopeを広げている
* AI間の判断が不一致
* Human PM判断が必要な曖昧さがある

## 16. AI間の情報連携

* 原則artifact経由で連携する。
* AI同士の暗黙メモリに依存しない。
* 共有するのは要約・review note・risk noteなど。
* raw prompt / secretは共有しない。
* 各AIの出力はHuman PMが読める形式にする。
* 衝突した判断はHuman PMに戻す。

## 17. 既存Governance loopとの接続

```text
External Executor completes
↓
input builder creates 6 input drafts
↓
Human PM checks inputs
↓
converter creates Governance outputs
↓
AI roles review relevant artifacts
↓
Human PM finalizes review_result
↓
Prompt作成AI drafts next prompt
↓
Human PM approves prompt
↓
External Executor receives next instruction
```

* AI rolesは既存artifactを読む。
* 既存converterやnext prompt generatorを置き換えない。
* Human PMの確認ポイントを増やすのではなく、判断材料を整理する。

## 18. Phase 4への接続

* Phase 3ではAIロールを設計する。
* Phase 4では複数Executor / 複数AIエージェント協調へ進む。
* Claude Code / Codex / Gemini / Gemma などを役割に応じて使い分ける可能性がある。
* ただし先に役割・権限・artifact境界を固める。
* AIを増やすほど重要になるのは性能ではなく管制設計である。

## 19. 最小実装に向けた候補

後続Task候補:

```text
Sprint 14 Task 2: PM補助AIのreview briefing設計
Sprint 14 Task 3: QA AI review note設計
Sprint 14 Task 4: Policy AI review note設計
Sprint 14 Task 5: Summary AI artifact summary設計
Sprint 14 Task 6: Prompt作成AIとの接続整理
```

Task 2ではまずPM補助AIから始めるのが自然である。理由は、Human PMが最初に必要とするのは複数artifactと複数AI出力を束ねるreview briefingであり、そこが他ロール設計の受け皿になるためである。

## 20. 今回実施しないこと

* AIロールの実装
* 新しいCLI追加
* converter変更
* next prompt generator変更
* schema変更
* tests変更
* examples変更
* runs変更
* 実run rehearsal
* 実API / LLM呼び出し
* Cline自動投入
* Formal Approval自動化
* policy pass自動化
* 複数Executor連携

## 21. 残課題

* 各AI role artifactの具体フォーマット
* PM briefingのテンプレート
* QA review noteのテンプレート
* Policy review noteのテンプレート
* Summary artifactのテンプレート
* Prompt作成AIとの接続
* review_resultへの統合方法
* エスカレーションログ
* AI間の衝突解決ルール
* 実運用UI/UX

## 22. 完了判定

```text
Sprint 14 Task 1では、Phase 3の開始点として、Human PMを中心にした補助型AIチームの役割、入力artifact、出力artifact、判断可能範囲、禁止事項、エスカレーション条件を整理した。
これにより、次TaskではPM補助AIのreview briefing設計へ進む前提が整った。
```
