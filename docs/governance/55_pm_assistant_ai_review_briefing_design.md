# PM Assistant AI Review Briefing Design

## 1. この文書の目的

* PM補助AIがHuman PMへ返すreview briefingを設計する。
* PM補助AIが読むartifactと出すartifactを整理する。
* Human PMが短時間で判断できるbriefing形式を定義する。
* 今回は設計であり実装ではない。

## 2. Phase 3におけるPM補助AIの位置づけ

```text
Phase 3 = 人間PM補助型AIチーム
PM補助AI = Human PMの判断材料を統合する副操縦士
```

* Human PMが機長である。
* PM補助AIは副操縦士である。
* QA AI / Policy AI / Summary AI / Prompt作成AI の出力を統合する役割を持つ。
* 最終判断はHuman PMに残す。
* PM補助AIは自律実行しない。
* PM補助AIはHuman PMの代替ではない。

## 3. PM補助AIの基本責務

* 全体状況の整理
* Sprint / Phase進捗の整理
* Human PM判断材料の統合
* QA / Policy / Approval / Summary の要点統合
* 次アクション候補の提示
* risk summary の作成
* decision checklist の作成
* エスカレーション要否の整理
* AI間の出力不一致の指摘

## 4. PM補助AIが代替しないもの

* Human PMの最終判断
* Formal Approval
* `approval_status: approved`
* `policy_decision: pass`
* QA passの確定
* Clineへの自動投入
* commit / push / merge / PR作成
* Azure / SaaS / DB / 本番操作
* 実API / LLM呼び出し
* secret管理
* Human PMの責任

補足:

* PM補助AIはHuman PMの代替ではない。
* PM補助AIは最終判断をしない。
* PM補助AIはFormal Approvalを行わない。
* PM補助AIは `approval_status: approved` を自動付与しない。
* PM補助AIは `policy_decision: pass` を自動確定しない。
* PM補助AIはcommit / push / merge / PR作成を行わない。
* PM補助AIはAzure / SaaS / DB / 本番操作を行わない。
* PM補助AIは実API / LLM呼び出しを勝手に行わない。
* PM補助AIはCline自動投入を行わない。
* raw prompt / raw response / system prompt / secret / token / `.env` を保存しない。
* PM補助AIは判断材料を整理し、Human PMへ推奨・注意点・選択肢を返す。
* Human PMへのエスカレーション条件を明確にする。

## 5. review briefing の目的

* Human PMが短時間で判断できるようにする。
* 複数artifactを横断して要点を整理する。
* 判断が必要な点を明確にする。
* ok / needs_fix / stop の候補を整理する。
* 次Taskへ進むべきか、patchに戻すべきか、stopすべきかを判断しやすくする。
* ただし最終判断はしない。

## 6. review briefing の入力artifact

| Artifact                          | 用途                |
| --------------------------------- | ----------------- |
| `human_summary.md`                | 全体概要の把握           |
| `qa_result.json`                  | QA状態の把握           |
| `policy_decision.json`            | policy状態の把握       |
| `approval.json`                   | approval状態の確認     |
| `audit_event.jsonl`               | 実行記録確認            |
| `evidence.json`                   | 入力・証跡確認           |
| `ai_artifact.json`                | Executor成果物の把握    |
| `runtime.json`                    | 実行環境・executor情報確認 |
| `review_result_template.md`       | Human PM review材料 |
| finalized `review_result.json/md` | 既存判断がある場合の参照      |
| `next_cline_prompt_draft.md`      | 次指示文候補の確認         |
| phase / sprint docs               | ロードマップ上の位置確認      |

## 7. review briefing の出力artifact

推奨出力名候補:

```text
pm_review_briefing.md
```

将来JSON化する場合の候補:

```text
pm_review_briefing.json
```

* 初期はmarkdownが自然である。
* Human PMが読みやすいことを優先する。
* JSON schema化は後続で検討する。
* finalized review_resultとは別物である。
* Formal Approvalではない。

## 8. review briefing の推奨構成

```markdown
# PM Review Briefing

## 1. Executive Summary
## 2. Current State
## 3. Key Findings
## 4. Risk Summary
## 5. QA / Policy / Approval Highlights
## 6. Decision Options
## 7. Recommended Next Action
## 8. Escalation Points
## 9. Human PM Checklist
## 10. Source Artifacts
```

## 9. Executive Summary

* 3〜5行程度で全体像をまとめる。
* Human PMが最初に読む。
* 現在の状態を明記する。
* 最大のリスクを明記する。
* 次に判断すべきことを明記する。
* PM補助AIの推奨は含めてもよいが、最終判断ではないと明記する。

## 10. Current State

* `run_id`
* task title
* phase / sprint
* current step
* input files status
* governance outputs status
* review_result status
* next prompt status

状態例:

```text
input_ready
governance_output_ready
review_pending
needs_fix_candidate
stop_candidate
ready_for_next_prompt
```

## 11. Key Findings

* PM補助AIがartifact横断で見つけた重要点を整理する。
* 変更内容を整理する。
* QA結果を整理する。
* policy状態を整理する。
* approval状態を整理する。
* diffとsummaryの整合を確認する。
* 次Task候補を整理する。
* ただし断定しすぎず、根拠artifactを示す。

## 12. Risk Summary

risk category例:

```text
qa_risk
policy_risk
approval_risk
scope_risk
artifact_quality_risk
prompt_risk
operational_risk
```

risk level例:

```text
low
medium
high
unknown
```

* riskごとに根拠artifactを示す。
* `unknown` は無理に `low` 扱いしない。
* `high` または `unknown` がある場合はHuman PM確認を促す。

## 13. QA / Policy / Approval の要点

QA:

* `passed` / `failed` / `skipped` / `not_run`
* `failed` がある場合は `needs_fix` 候補
* QA passはapprovalではない

Policy:

* `pass` / `warn` / `fail` / `unknown`
* `warn` / `fail` は `stop` または `needs_fix` 候補
* policy passはapprovalではない

Approval:

* `not_requested` / `approved` / `denied` / `unknown`
* `approved` が自動で出ている場合は異常扱い
* approvalはHuman PMのみ

## 14. Decision Options

選択肢:

```text
ok
needs_fix
stop
defer
```

各選択肢について整理する内容:

* どういう場合に選ぶか
* 判断根拠
* 次に進む先
* Human PM確認事項

## 15. Recommended Next Action

PM補助AIは推奨できるが、最終判断しない。

候補:

```text
proceed_to_next_task
create_patch_task
stop_and_investigate
defer_until_human_review
```

* recommendation confidenceを持たせてもよい。
* confidenceが低い場合はHuman PM確認を強める。
* recommended actionはHuman PMが採用・却下・修正できる。

## 16. Escalation Points

* test failed
* test not_run
* policy warning / fail
* approval_status approved
* forbidden content疑い
* `.env` / secret / token混入疑い
* diffに対象外ファイル混入
* `.tmp/` や generated file混入
* summaryとdiffの不一致
* scope逸脱
* next promptがscopeを広げている
* artifact不足
* AI間の判断不一致

## 17. Human PM Checklist

```markdown
- [ ] Executive Summaryを読んだ
- [ ] QA状態を確認した
- [ ] Policy状態を確認した
- [ ] Approval状態が自動approvedでないことを確認した
- [ ] Risk Summaryを確認した
- [ ] Decision Optionsを確認した
- [ ] Recommended Next Actionを採用するか判断した
- [ ] 必要なエスカレーションがないか確認した
- [ ] Formal Approvalとreview判断を混同していない
- [ ] 次Taskへ進むか、patchに戻すか、stopするかを判断した
```

## 18. PM補助AIの判断可能範囲

* 状況整理
* リスク整理
* 推奨アクション提示
* decision option提示
* escalation候補提示
* artifact不足の指摘
* AI間出力不一致の指摘

補足:

* `ok` / `needs_fix` / `stop` の最終確定はしない。
* Formal Approvalはしない。
* Clineへ投入しない。

## 19. PM補助AIの禁止事項

* Formal Approval
* `approval_status: approved` 自動設定
* `policy_decision: pass` 自動確定
* review_result finalized化
* Cline自動投入
* commit / push / merge / PR作成
* Azure / SaaS / DB / 本番操作
* 実API / LLM呼び出し
* raw prompt / raw response / system prompt / secret / token / `.env` 保存
* task scope無断拡大
* Human PM判断の置換

## 20. 他AIロールとの関係

* QA AIはQA観点のreview noteを出す。
* Policy AIはpolicy観点のreview noteを出す。
* Summary AIはartifact summaryを出す。
* Prompt作成AIはnext prompt draftを出す。
* PM補助AIはそれらを統合してHuman PM briefingを作る。
* PM補助AIは他AIの結論を無批判に採用しない。
* 不一致はHuman PMへ戻す。

## 21. 既存Governance loopとの接続

```text
converter creates Governance outputs
↓
QA AI / Policy AI / Summary AI review relevant artifacts
↓
PM補助AI integrates findings into pm_review_briefing.md
↓
Human PM reviews briefing
↓
Human PM finalizes review_result
↓
Prompt作成AI drafts next prompt
↓
Human PM approves prompt
```

* PM補助AIはconverterやnext prompt generatorを置き換えない。
* finalized review_result作成はHuman PMが行う。
* PM補助AIはreview_resultの材料を整理する。

## 22. 最小実装に向けた候補

後続Task候補:

```text
Sprint 14 Task 2.1: PM review briefing template設計
Sprint 14 Task 2.2: PM review briefing manual sample
Sprint 14 Task 2.3: PM review briefing schema検討
Sprint 14 Task 2.4: PM review briefing generator設計
```

ただし、いきなり実装せず、まずtemplateとmanual sampleから始めるのが安全である。

## 23. 今回実施しないこと

* PM補助AI実装
* `pm_review_briefing.md` 自動生成
* JSON schema追加
* converter変更
* next prompt generator変更
* CLI追加
* tests追加
* examples変更
* runs変更
* 実run rehearsal
* 実API / LLM呼び出し
* Cline自動投入
* Formal Approval自動化
* policy pass自動化

## 24. 残課題

* PM briefing templateの固定
* PM briefing manual sample
* QA AI / Policy AI / Summary AI の出力形式との接続
* PM briefingをreview_resultへどう反映するか
* confidenceやrisk levelの表現
* schema化するか
* generator化するか
* Human PMのUI/UX

## 25. 完了判定

```text
Sprint 14 Task 2では、PM補助AIがHuman PMへ返すreview briefingの目的、入力artifact、出力artifact、推奨構成、判断可能範囲、禁止事項、エスカレーション条件を整理した。
これにより、次TaskではPM review briefing template設計またはmanual sampleへ進む前提が整った。
```
