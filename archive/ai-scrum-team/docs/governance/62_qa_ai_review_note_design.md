# QA AI Review Note Design

## 1. この文書の目的

* QA AI review noteの設計を行う。
* QA AIがHuman PMとPM補助AIへ渡すQA観点の判断材料を整理する。
* QA AIが何を確認し、何を判断しないかを明確にする。
* 今回は設計であり実装ではない。

## 2. QA AIロールの位置づけ

```text
QA AI = test結果、QA結果、diff、summaryを読み、品質観点のreview noteを作る専門補助AI
```

* PM補助AIの専門補助。
* Human PMの判断材料を補強する。
* test pass / QA pass をapprovalに変換しない。
* PM補助AIよりもQA観点に特化する。
* Human PM final authorityを維持する。
* QA AIはHuman PMの代替ではない。

## 3. QA AIの責務

* test結果を確認する。
* `qa_result.json` を確認する。
* diffまたは変更artifactの範囲を確認する。
* Human Summaryと変更内容の整合を確認する。
* failed / skipped / not_run / unknownを見える化する。
* QA riskを分類する。
* QA観点のEscalation Pointsを整理する。
* `qa_review_note.md` draftを作る。
* PM補助AIが参照しやすい形に要約する。

## 4. QA AIが代替しないもの

* Human PM判断。
* Formal Approval。
* finalized review_result。
* PM review briefing確定。
* Policy判断。
* next prompt作成。
* Cline自動投入。
* commit / push / merge / PR作成。
* Azure / SaaS / DB / 本番操作。
* 実API / LLM呼び出し。

また、以下も明確に禁止境界として扱う。

* QA AIはHuman PMの代替ではない。
* QA AIはFormal Approvalを行わない。
* QA AIはfinalized `review_result.json/md` を確定しない。
* QA AIはPM briefingを確定しない。
* QA AIはnext promptを自動生成・自動投入しない。
* QA AIはClineへ自動投入しない。
* QA AIはcommit / push / merge / PR作成を行わない。
* QA AIはAzure / SaaS / DB / 本番操作を行わない。
* QA AIは実API / LLM呼び出しを行わない。
* QA AIは `approval_status: approved` を自動付与しない。
* QA AIは `policy_decision: pass` を自動確定しない。
* QA passはapprovalではない。
* test passはapprovalではない。
* raw prompt / raw response / system prompt / secret / token / `.env` を保存しない。
* Human PM final authorityを維持する。

## 5. QA AIが読む入力artifact

| Artifact                          | 必須/任意 | 用途                   |
| --------------------------------- | ----- | -------------------- |
| `qa_result.json`                  | 必須    | QA状態                 |
| `test_result.txt`                 | 任意    | 生のtest出力             |
| `human_summary.md`                | 必須    | 人間向けsummary          |
| `ai_artifact.json`                | 必須    | External Executor成果物 |
| `evidence.json`                   | 必須    | 証跡・入力ファイル            |
| `runtime.json`                    | 任意    | 実行環境・executor情報      |
| `policy_decision.json`            | 任意    | policy観点との境界確認       |
| `approval.json`                   | 任意    | approval混同確認         |
| `git_diff.patch`                  | 任意    | 差分内容                 |
| `executor_run.md`                 | 任意    | Executor実行報告         |
| `pm_review_briefing.md`           | 任意    | PM補助AI briefing      |
| finalized `review_result.json/md` | 任意    | Human PM確定後の参照       |

* 最小設計では `qa_result.json` / `human_summary.md` / `ai_artifact.json` / `evidence.json` を重要入力とする。
* `test_result.txt` がない場合は `qa_result.json` を主に使う。
* `git_diff.patch` がない場合は変更範囲をunknownにする。

## 6. QA AIが出す出力artifact

初期候補:

```text
qa_review_note.md
```

将来候補:

```text
qa_review_note.json
```

* 初期はMarkdownでよい。
* Human PM / PM補助AI向けのQA観点note。
* Formal Approvalではない。
* finalized review_resultではない。
* next promptではない。
* PM briefingに統合される可能性がある。

## 7. qa_review_note.md の位置づけ

```text
qa_review_note.md = QA AIが作る、品質観点のreview note draft
```

* QA観点の専門note。
* PM補助AI briefingの入力候補。
* Human PMが採用・却下・修正できる。
* QA passをapprovalにはしない。
* QA AIは最終判断をしない。

## 8. review観点

| 観点                    | 確認内容                                          |
| --------------------- | --------------------------------------------- |
| Test status           | passed / failed / skipped / not_run / unknown |
| Failure details       | failed testの有無                                |
| Skipped tests         | skippedが想定内か                                  |
| Coverage by scope     | 変更範囲に対してtestが妥当か                              |
| Artifact completeness | 必要artifactが揃っているか                             |
| Summary consistency   | human_summaryと変更内容が整合するか                      |
| Regression risk       | 既存挙動への影響                                      |
| Output quality        | 生成artifactの読みやすさ                              |
| Safety boundary       | QA passとapprovalを混同していないか                     |

## 9. test結果の扱い

* passedは良い兆候だがapprovalではない。
* failedはneeds_fix候補。
* not_runはunknownまたはmedium risk。
* skippedは内容次第でlow / medium / unknown。
* test outputが読めない場合はunknown。
* test結果だけでPM判断を確定しない。

## 10. qa_result.json の扱い

* `qa_result.json` をQA状態の主入力とする。
* status / result / summary / tests / skipped / failed など候補keyを想定する。
* schemaが固定でない場合はunknownを許容する。
* unknownをlow扱いしない。
* QA resultとtest_result.txtが矛盾する場合はescalation。

## 11. diff / artifact変更の扱い

* diffがあれば変更範囲を確認する。
* docs-only / tests-only / implementation / schema / run artifact / generated artifact などを分類する。
* scope外ファイル変更がある場合はescalation。
* `.tmp` / generated file混入は注意。
* `.env` / secret / token混入疑いは即escalation。
* diffがない場合は変更範囲unknown。

## 12. human_summary.md との整合確認

* Human Summaryが変更内容と一致しているか確認する。
* summaryが「docs-only」と言っているのに実装変更があればescalation。
* summaryがtest passedと言うのにqa_resultがfailedならescalation。
* summaryにFormal Approval済みと書かれていないか確認する。
* summaryが過剰に断定していないか確認する。

## 13. warning / error / unknown の扱い

Error候補:

* required QA artifact不足
* qa_result parse failure
* test failed
* forbidden content疑い
* summary / diff不一致
* approval混同

Warning候補:

* skipped tests
* test_result.txt不足
* diff不足
* optional artifact不足
* unknown status
* coverage不明
* generated artifact混入疑い

Unknown方針:

* unknownはlow扱いしない。
* unknownはPM補助AI briefingへ渡す。
* unknownが多い場合はdeferまたはneeds_fix候補。

## 14. QA decision候補

QA AIが出せる候補:

```text
qa_ok_candidate
qa_needs_fix_candidate
qa_blocked_candidate
qa_unknown_candidate
```

意味:

* `qa_ok_candidate`: QA観点では大きな懸念がない
* `qa_needs_fix_candidate`: 修正確認が必要
* `qa_blocked_candidate`: QA観点で進行停止候補
* `qa_unknown_candidate`: 判断に必要な情報不足

* これはFormal Approvalではない。
* Human PMが最終判断する。
* PM補助AIのRecommended Next Actionに影響し得る。

## 15. Risk分類

Risk Category:

```text
test_risk
coverage_risk
regression_risk
artifact_quality_risk
summary_consistency_risk
scope_risk
unknown_risk
```

Risk Level:

```text
low
medium
high
unknown
```

方針:

* failed testはtest_risk high
* not_runはtest_risk unknownまたはmedium
* diffなしはcoverage_risk unknown
* docs-onlyでtest passedならregression_risk low寄り
* implementation変更でtest不足ならregression_risk medium以上
* summary不一致はsummary_consistency_risk high
* unknownをlow扱いしない

## 16. Escalation条件

* test failed
* test not_run
* skippedが説明不能
* qa_resultとtest_result.txt不一致
* summaryとdiff不一致
* scope外ファイル変更
* implementation変更なのにtest不足
* `.tmp` / generated file混入
* `.env` / secret / token混入疑い
* approval済みのような記載
* policy passとQA passの混同
* artifact不足
* unknownが多すぎる

## 17. PM補助AI briefingへの接続

* `qa_review_note.md` は `pm_review_briefing.md` の入力候補になる。
* PM補助AIはQA AI noteをQA / Risk / Escalationに反映する。
* QA AI noteのdecision候補はPM補助AIのRecommended Next Actionに影響し得る。
* ただしPM補助AIもHuman PM判断を代替しない。
* 将来、PM review briefing generatorがQA noteをoptional artifactとして読む可能性がある。

## 18. finalized review_result との境界

| Artifact                          | 作成者      | 役割                   |
| --------------------------------- | -------- | -------------------- |
| `qa_review_note.md`               | QA AI    | QA観点の専門note          |
| `pm_review_briefing.md`           | PM補助AI   | Human PM向け統合briefing |
| finalized `review_result.json/md` | Human PM | 最終review判断           |

* QA noteはreview_resultではない。
* QA noteはreview_resultの材料。
* Human PMがreview_resultを確定する。

## 19. next prompt との境界

* QA AIはnext promptを作らない。
* QA AI noteはnext promptの直接入力ではなく、review_resultやPM briefingを介する。
* next prompt generatorはfinalized review_result後に動く。
* QA AIはClineへ直接指示しない。

## 20. 禁止事項

* Formal Approval。
* approval_status approved自動付与。
* policy_decision pass自動確定。
* review_result確定。
* next prompt作成。
* Cline自動投入。
* commit / push / merge / PR作成。
* Azure / SaaS / DB / 本番操作。
* 実API / LLM呼び出し。
* raw prompt / raw response / system prompt / secret / token / `.env` 保存。
* QA passをapprovalとして扱うこと。
* test passをapprovalとして扱うこと。

## 21. template設計への示唆

`qa_review_note.md` template候補:

```markdown
# QA Review Note

## Header

## 1. Executive Summary

## 2. QA Status

## 3. Test Evidence

## 4. Artifact Scope Review

## 5. Summary Consistency Review

## 6. Risk Summary

## 7. Escalation Points

## 8. QA Decision Candidate

## 9. Human PM Attention

## 10. Source Artifacts
```

## 22. manual sampleへの接続

* 次にmanual sampleを作る前にtemplateを固定する。
* sampleではpassed / failed / unknownの代表パターンを扱うとよい。
* 最初はpassedだがwarningありのケースが現実的。
* failed caseは後続sampleで扱う。

## 23. generator設計への接続

* generator化する場合はMarkdown出力から始める。
* `qa_result.json` を主入力にする。
* `test_result.txt` があれば補強する。
* diffがなければcoverage unknownにする。
* required artifact不足はerror。
* optional不足はwarning。
* Human PM final authorityを維持する。

## 24. 今回実施しないこと

* QA AI実装。
* QA review note template実装。
* QA review note generator実装。
* CLI追加。
* schema追加。
* tests追加。
* examples変更。
* runs変更。
* PM review briefing generator変更。
* 実run保存。
* 実API / LLM呼び出し。
* Cline自動投入。
* Formal Approval自動化。

今回のTaskは QA AI review note設計文書作成である。
QA AI実装、generator実装、CLI追加、schema追加、tests追加、examples変更、runs変更は行わない。

## 25. 残課題

* QA review note template設計。
* QA review note manual sample。
* QA review note generator設計。
* QA review note generator実装判断。
* PM briefing generatorとの統合方針。
* QA decision candidateの粒度調整。
* test coverage判定ロジック。
* diff分類ロジック。
* failed / skipped / unknown pattern設計。

## 26. 完了判定

```text
Sprint 14 Task 3では、QA AI review noteの位置づけ、責務、入力artifact、出力artifact、review観点、risk分類、escalation条件、PM補助AI briefingへの接続を整理した。
これにより、次TaskではQA review note template設計またはmanual sampleへ進む前提が整った。
```
