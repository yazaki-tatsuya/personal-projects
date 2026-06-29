# PM Review Briefing Generator Design

## 1. この文書の目的

* `pm_review_briefing.md` generatorの設計を行う。
* 入力artifactからPM補助AI向けbriefing draftを生成する方針を整理する。
* Human PMが短時間で判断できるdraft生成を支援する。
* 今回は設計であり実装ではない。

## 2. generatorの位置づけ

```text
pm_review_briefing generator = Governance outputsを読み、Human PM向けbriefing draftを作る支援utility
```

* PM補助AI roleの一部である。
* generator は `pm_review_briefing.md` のdraft生成支援である。
* Formal Approvalではない。
* finalized review_resultではない。
* review_result_templateの代替ではない。
* next prompt generatorではない。
* Human PMがreview_resultを確定する前に読む補助資料を作る。
* Human PMが採用・却下・修正できるdraftにする。

## 3. generatorの責務

* Governance outputsを読み込む。
* optional artifactの有無を確認する。
* Source Artifacts表を作る。
* Current Stateを推定する。
* Key Findingsを抽出する。
* Risk Summaryを作る。
* QA / Policy / Approval highlightsを作る。
* Decision Optionsを提示する。
* Recommended Next Action候補を提示する。
* Escalation Pointsを整理する。
* Human PM Checklistを付与する。
* PM Notes空欄を付与する。
* `pm_review_briefing.md` draftを書く。

## 4. generatorが代替しないもの

* Human PM判断
* Formal Approval
* finalized review_result
* next prompt
* QA AI / Policy AI / Summary AI の詳細review
* Cline自動投入
* commit / push / merge / PR作成
* Azure / SaaS / DB / 本番操作
* 実API / LLM呼び出し
* secret管理

補足:

* generator はFormal Approvalを行わない。
* generator はfinalized `review_result.json/md` を作らない。
* generator はnext promptを作らない。
* generator は `approval_status: approved` を自動付与しない。
* generator は `policy_decision: pass` を自動確定しない。
* generator はClineへ自動投入しない。
* generator はcommit / push / merge / PR作成を行わない。
* generator はAzure / SaaS / DB / 本番操作を行わない。
* generator は実API / LLM呼び出しを勝手に行わない。
* raw prompt / raw response / system prompt / secret / token / `.env` を保存しない。

## 5. 入力artifact

| Artifact                          | 必須/任意 | 用途                |
| --------------------------------- | ----- | ----------------- |
| `human_summary.md`                | 必須    | 全体概要              |
| `qa_result.json`                  | 必須    | QA状態              |
| `policy_decision.json`            | 必須    | policy状態          |
| `approval.json`                   | 必須    | approval状態        |
| `audit_event.jsonl`               | 必須    | audit確認           |
| `evidence.json`                   | 必須    | 証跡確認              |
| `ai_artifact.json`                | 必須    | Executor成果物       |
| `runtime.json`                    | 必須    | runtime情報         |
| `review_result_template.md`       | 任意    | Human PM review材料 |
| finalized `review_result.json/md` | 任意    | 既存判断参照            |
| `next_cline_prompt_draft.md`      | 任意    | 次指示文候補確認          |
| QA AI review note                 | 任意    | QA詳細              |
| Policy AI review note             | 任意    | policy詳細          |
| Summary AI artifact summary       | 任意    | 要約                |
| phase / sprint docs               | 任意    | ロードマップ位置確認        |

## 6. 出力artifact

初期出力:

```text
pm_review_briefing.md
```

将来候補:

```text
pm_review_briefing.json
```

* 初期実装ではMarkdownのみが自然である。
* JSON化・schema化は後続で検討する。
* 出力はdraftである。
* Human PMが編集・採用・却下できる。

## 7. 推奨生成フロー

```text
1. input directoryを受け取る
2. 必須artifactの存在を確認する
3. JSON artifactを読み込む
4. markdown / jsonl artifactを読み込む
5. forbidden contentを簡易検査する
6. Source Artifacts表を作る
7. Current Stateを推定する
8. QA / Policy / Approval highlightsを抽出する
9. Risk Summaryを組み立てる
10. Key Findingsを作る
11. Escalation Pointsを作る
12. Decision Optionsを生成する
13. Recommended Next Action候補を作る
14. Human PM ChecklistとPM Notesを付与する
15. pm_review_briefing.mdを書き出す
16. warnings / errorsを返す
```

## 8. データ抽出方針

* JSON artifactは構造化して読む。
* markdown artifactは必要最小限の要約として扱う。
* jsonlは行単位で読む。
* 読めないartifactはerrorまたはwarningにする。
* optional artifact不足はwarningまたはSource Artifactsに反映する。
* unknownを無理に補完しない。
* raw promptやsecretは保存しない。

## 9. Current State生成方針

推定項目:

```markdown
- Input status:
- Governance output status:
- QA status:
- Policy status:
- Approval status:
- Review status:
- Next prompt status:
```

状態候補:

```text
input_ready
governance_output_ready
review_pending
review_in_progress
needs_fix_candidate
stop_candidate
ready_for_next_prompt
unknown
```

補足:

* 必須Governance outputsが揃えば `governance_output_ready` とみなす。
* finalized review_resultがなければ `review_pending` とする。
* next prompt draftがなければ `not_started` 相当の状態説明を付ける。
* QA failedなら `needs_fix_candidate` を優先候補にする。
* policy failやforbidden contentなら `stop_candidate` を優先候補にする。
* unknownは推測で埋めず、そのまま残す。

## 10. Source Artifacts生成方針

出力表:

```markdown
| Artifact | Present | Reviewed | Notes |
|---|---:|---:|---|
```

* 必須artifactがない場合はerrorにする。
* 任意artifactがない場合はwarningまたはnotesに反映する。
* reviewedはgeneratorが読めたかどうかを示す。
* Human PM review済みという意味ではない。

## 11. Key Findings生成方針

* QA状態
* policy状態
* approval状態
* artifact不足
* forbidden content疑い
* scope risk
* next prompt状態
* diff / summary整合が見られる場合は反映する。
* 根拠artifactを必ず示す。
* 根拠がない断定はしない。

## 12. Risk Summary生成方針

Risk Category候補:

```text
qa_risk
policy_risk
approval_risk
scope_risk
artifact_quality_risk
prompt_risk
operational_risk
unknown_risk
```

Risk Level候補:

```text
low
medium
high
unknown
```

方針:

* failed testがあればqa_risk highとする。
* not_runならqa_risk unknownまたはmediumとする。
* policy warnならpolicy_risk mediumとする。
* policy failならpolicy_risk highとする。
* approval approvedが自動で出ていればapproval_risk highとする。
* next prompt未作成ならprompt_risk unknownとする。
* artifact不足があればartifact_quality_risk highまたはunknownとする。
* unknownをlow扱いしない。
* high / unknown risk はHuman PM確認へ戻す。

## 13. QA / Policy / Approval Highlights生成方針

QA:

* `qa_result.json` からstatusを読む。
* passed / failed / not_run / unknown を扱う。
* QA pass is not approval を固定文として入れる。

Policy:

* `policy_decision.json` からstatusを読む。
* pass / warn / fail / unknown を扱う。
* policy pass is not approval を固定文として入れる。

Approval:

* `approval.json` からstatusを読む。
* not_requested / approved / denied / unknown を扱う。
* approvedが自動で出ている場合は異常扱いにする。
* approval is Human PM only を固定文として入れる。

## 14. Decision Options生成方針

固定で以下を出す。

```text
ok
needs_fix
stop
defer
```

* optionsは常に出す。
* generatorは選択肢を整理するだけである。
* Human PMが最終選択する。
* riskやescalationに応じて各optionの注意点を変える。

## 15. Recommended Next Action生成方針

候補:

```text
proceed_to_next_task
create_patch_task
stop_and_investigate
defer_until_human_review
```

方針:

* QA passedかつpolicy/approvalが安全側なら `proceed_to_next_task` candidateとする。
* QA failedなら `create_patch_task` candidateとする。
* policy fail / forbidden contentなら `stop_and_investigate` candidateとする。
* unknownが多い場合は `defer_until_human_review` candidateとする。
* ただしfinal decisionではない。
* confidenceを付ける場合は `low / medium / high / unknown` を使う。
* high confidenceでもHuman PM確認が必要である。

## 16. Escalation Points生成方針

固定候補:

* test failed
* test not_run
* policy warning / fail
* approval_status approved
* forbidden content疑い
* `.env` / secret / token混入疑い
* diffに対象外ファイル混入
* `.tmp` や generated file混入
* summaryとdiffの不一致
* scope逸脱
* next promptがscopeを広げている
* artifact不足
* AI間の判断不一致

補足:

* Presentは yes/no/unknown/not_applicable を使う。
* unknownはHuman PM確認へ戻す。
* escalationが1つでもyes/highならrecommended actionを慎重にする。

## 17. Human PM Checklist生成方針

Task 2.2のチェックリストを固定で出す。

```markdown
- [ ] Executive Summaryを読んだ
- [ ] Current Stateを確認した
- [ ] Source Artifactsの不足を確認した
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

## 18. PM Notes生成方針

* Human PM記入欄として空欄で出す。
* generatorは勝手にPM decisionを埋めない。
* finalized review_resultへ転記される可能性がある。
* PM decision / PM reason / Next task instruction / Follow-up note を空欄で置く。

## 19. warning / error / unknown の扱い

Error候補:

* 必須artifact不足
* JSON parse failure
* output path既存ファイル
* forbidden content検出
* approval_status approvedの異常検出をerrorにするかwarningにするかは設計判断として保留してよい

Warning候補:

* optional artifact不足
* unknown risk
* next prompt未作成
* finalized review_result未作成
* low confidence recommendation
* markdown artifact読み取り不完全

Unknown方針:

* unknownをlowにしない。
* unknownはRisk SummaryとEscalation Pointsに出す。
* unknownが多い場合は `defer_until_human_review` candidateにする。

## 20. validation方針

* required artifact存在確認
* JSON parse確認
* known enum確認
* forbidden content確認
* output file既存チェック
* generated markdownが必須セクションを含むこと
* approval / policy / review の混同表現がないこと
* `approved` をbriefing statusに使わないこと
* raw prompt / secretを含まないこと

## 21. forbidden content対策

検出候補:

```text
raw_prompt
raw_response
system_prompt
api_key
access_token
refresh_token
secret
password
.env
OPENAI_API_KEY
AZURE_OPENAI_API_KEY
```

* key-value風の検出を優先する。
* 通常の説明文に出る禁止語は誤検出しすぎない。
* 検出時は生成停止またはHuman PM確認へ戻す。
* raw prompt / secretはbriefingに転記しない。

## 22. finalized review_result との境界

| Artifact                          | 作成者                | 役割                  |
| --------------------------------- | ------------------ | ------------------- |
| `pm_review_briefing.md`           | generator / PM補助AI | Human PM向け判断材料draft |
| finalized `review_result.json/md` | Human PM           | 最終review判断の記録       |

* briefingはreview_resultの材料である。
* briefingはreview_resultではない。
* generatorはreview_resultを確定しない。

## 23. next prompt generator との境界

| Utility                      | 入力                             | 出力                           |
| ---------------------------- | ------------------------------ | ---------------------------- |
| PM review briefing generator | Governance outputs             | `pm_review_briefing.md`      |
| next prompt generator        | finalized `review_result.json` | `next_cline_prompt_draft.md` |

* briefing generatorはnext promptを作らない。
* next prompt generatorはHuman PM確定後に動く。
* briefingのRecommended Next Actionはnext_prompt_inputsの参考にはなるが、直接Cline指示文ではない。

## 24. 関数構成候補

候補:

```text
load_governance_artifacts(input_dir)
validate_pm_briefing_inputs(artifacts)
extract_current_state(artifacts)
build_source_artifacts_table(artifacts)
build_key_findings(artifacts)
build_risk_summary(artifacts)
build_qpa_highlights(artifacts)
build_decision_options(context)
build_recommended_next_action(context)
build_escalation_points(context)
build_human_pm_checklist()
render_pm_review_briefing(context)
write_pm_review_briefing(output_path, content)
generate_pm_review_briefing(input_dir, output_path)
```

## 25. CLI候補

将来候補:

```powershell
.venv\Scripts\python.exe -m governance.pm_review_briefing_generator `
  --input .tmp\governance_output\RUN-ID `
  --output .tmp\pm_review_briefing\RUN-ID\pm_review_briefing.md
```

* 初期は `.tmp` 出力とする。
* 実run保存はHuman PM確認後にする。
* `--overwrite` は初期実装では不要である。
* `--strict` は後続検討とする。
* `--include-source-artifacts` などは後続検討とする。

## 26. テスト候補

* 必須artifactが揃うとbriefing draftを生成できる。
* 必須artifact不足でerror。
* JSON parse failureでerror。
* QA failedならrecommended actionがcreate_patch_task candidate。
* policy failならstop_and_investigate candidate。
* unknownが多い場合はdefer_until_human_review candidate。
* approval_status approvedを異常として扱う。
* forbidden contentを検出する。
* output既存ファイルを上書きしない。
* markdownに必須セクションが含まれる。
* briefing statusにapprovedを使わない。
* raw prompt / secretを出力しない。

## 27. 最小実装スコープ候補

最小実装でやること:

* 必須8 Governance outputsを読む。
* `pm_review_briefing.md` をMarkdownで出す。
* Source Artifacts / Current State / QA Policy Approval / Risk Summary / Decision Options / Checklistを出す。
* warning / errorを返す。
* output既存ファイルを上書きしない。

最小実装でやらないこと:

* JSON schema
* finalized review_result作成
* next prompt作成
* 実run保存
* Cline自動投入
* 実API / LLM呼び出し
* QA AI / Policy AI / Summary AI note統合

## 28. 今回実施しないこと

* generator実装
* CLI追加
* tests追加
* schema追加
* `pm_review_briefing.md` 実ファイル生成
* examples変更
* runs変更
* converter変更
* next prompt generator変更
* 実run rehearsal
* 実API / LLM呼び出し
* Cline自動投入
* Formal Approval自動化
* policy pass自動化

## 29. 残課題

* generator実装判断
* schema化判断
* PM briefing JSON化判断
* QA AI / Policy AI / Summary AI note統合
* risk level / confidence調整
* forbidden content検出精度
* run artifact保存方針
* Human PM UI/UX
* Phase 4の複数AI協調との接続

## 30. 完了判定

```text
Sprint 14 Task 2.4では、PM review briefing generatorの責務、入力artifact、出力artifact、生成フロー、risk/unknown/validation方針、関数構成候補、CLI候補、テスト候補、最小実装スコープを整理した。
これにより、次TaskではPM review briefing generatorの最小実装、またはQA AI review note設計へ進む前提が整った。
```
