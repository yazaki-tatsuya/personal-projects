# PM Review Briefing Generator Usage Guide

## 1. この文書の目的

* `governance.pm_review_briefing_generator` のCLI利用方法を説明する。
* `.tmp` 上でのCLI sample run結果を記録する。
* Human PMが `pm_review_briefing.md` draftをどう読むか整理する。
* Python関数直接呼び出しではなく、CLI利用を主導線とする。

## 2. generatorの位置づけ

```text
pm_review_briefing_generator = Governance outputsからHuman PM向けの `pm_review_briefing.md` draftを生成する最小utility
```

* PM補助AI roleの最小実装である。
* Formal Approvalではない。
* finalized review_resultではない。
* next prompt generatorではない。
* Cline自動投入ではない。
* Human PM final authorityを維持する。
* Task 2.7以降は、`python -m governance.pm_review_briefing_generator` からCLI実行できる。

## 3. 利用タイミング

* External Executorの出力をinput builder / converterでGovernance outputs化した後。
* Human PMがfinalized review_resultを確定する前。
* QA / Policy / Approval状態を俯瞰したいとき。
* next promptを作る前。
* patch / proceed / stop / defer の判断材料を整理したいとき。
* CLIで `pm_review_briefing.md` draftを生成してからHuman PMが読むとき。

## 4. 入力artifact

必須8 Governance outputsは以下である。

| Artifact               | Required | Purpose     |
| ---------------------- | -------: | ----------- |
| `runtime.json`         |      yes | runtime情報   |
| `evidence.json`        |      yes | 証跡情報        |
| `audit_event.jsonl`    |      yes | audit event |
| `ai_artifact.json`     |      yes | Executor成果物 |
| `qa_result.json`       |      yes | QA状態        |
| `policy_decision.json` |      yes | policy状態    |
| `approval.json`        |      yes | approval状態  |
| `human_summary.md`     |      yes | 人間向けsummary |

optional artifactは以下である。

| Artifact                            | Required | Purpose            |
| ----------------------------------- | -------: | ------------------ |
| `review/review_result_template.md`  |       no | Human PM review入力欄 |
| `review/review_result.json`         |       no | finalized review判断 |
| `review/review_result.md`           |       no | finalized review判断 |
| `review/next_cline_prompt_draft.md` |       no | next prompt draft  |

## 5. 出力artifact

出力は以下である。

```text
pm_review_briefing.md
```

* Markdown draftである。
* Human PM向け判断材料である。
* Formal Approvalではない。
* finalized review_resultではない。
* next promptではない。
* Human PMが編集・採用・却下できる。
* CLIでは `--output` で `pm_review_briefing.md` の出力先を指定する。

## 6. sample runの前提

今回のCLI sample run前提は以下である。

```text
Run ID: RUN-S14-T2-8-PM-BRIEFING-CLI-SAMPLE
Task: Sprint 14 Task 2.8: PM review briefing generator CLI usage guide update
Phase / Sprint: Phase 3 / Sprint 14
QA: passed
pytest: 227 passed, 6 skipped
Policy: requires_human_review
Approval: not_requested
External Executor: Cline
Execution: CLI
```

* `.tmp` 上のsampleである。
* 実run artifactではない。
* commit対象ではない。
* 実API / LLM呼び出しなし。
* Azure / SaaS / DB / 本番操作なし。

## 7. sample input

sample input directory は以下である。

```text
.tmp/pm_review_briefing_generator_cli_usage_sample/input/
```

配置した8ファイルは以下である。

* `runtime.json` - run_id / task_id / metadata などのruntime情報。
* `evidence.json` - sample runの証跡要約と安全境界。
* `audit_event.jsonl` - sample run準備とGovernance outputs収集の監査イベント。
* `ai_artifact.json` - External Executor成果物の要約。
* `qa_result.json` - QA status と pytest結果。
* `policy_decision.json` - policy状態とHuman PM review必要性。
* `approval.json` - approval状態が `not_requested` であること。
* `human_summary.md` - Human PM向けの短い要約。

## 8. 実行方法

主導線はCLI実行である。

```powershell
& .venv\Scripts\python.exe -m governance.pm_review_briefing_generator `
  --input .tmp\pm_review_briefing_generator_cli_usage_sample\input `
  --output .tmp\pm_review_briefing_generator_cli_usage_sample\output\pm_review_briefing.md
```

CLIの要点:

* `--input` はGovernance outputs directoryである。
* `--output` は生成する `pm_review_briefing.md` の出力pathである。
* `--overwrite` はない。
* `--strict` はない。
* `--json` はない。
* output既存時は失敗する。
* parent directoryは生成される。
* repo rootで実行する。
* 先に `.tmp/pm_review_briefing_generator_cli_usage_sample/input/` に必須8 artifactを置く。

Python関数直接呼び出しは開発者向け補足である。

```powershell
@'
from pathlib import Path
from governance.pm_review_briefing_generator import generate_pm_review_briefing

result = generate_pm_review_briefing(
    input_dir=Path(".tmp/pm_review_briefing_generator_cli_usage_sample/input"),
    output_path=Path(".tmp/pm_review_briefing_generator_cli_usage_sample/output/pm_review_briefing.md"),
)

print("ok:", not result.errors)
print("output_path:", result.output_path)
print("errors:", [f"{e.code}: {e.message}" for e in result.errors])
print("warnings:", [f"{w.code}: {w.message}" for w in result.warnings])
print("content_generated:", result.content is not None)
'@ | & .venv\Scripts\python.exe
```

## 9. sample output確認結果

sample runのCLI実行結果は以下であった。

```text
PM review briefing generated.
Output: .tmp\pm_review_briefing_generator_cli_usage_sample\output\pm_review_briefing.md
Warnings: 2
- review_result_missing: Finalized review_result was not found. Review remains pending until Human PM finalizes it.
- next_prompt_missing: next_cline_prompt_draft.md was not found. Next prompt status remains not_started.
```

確認結果:

* exit code 0で成功した。
* output fileが作成された。
* warningは表示されるが、errorがなければ成功扱いである。
* 出力Markdownに `Briefing status: ready_for_human_review` が含まれる。
* `Briefing status: approved` は含まれない。
* `pm_review_briefing.md` はdraftであり、Formal Approvalではない。

出力Markdownに以下が含まれることを確認した。

* `# PM Review Briefing`
* `Generated by: PM review briefing generator`
* `Briefing status: ready_for_human_review`
* `## 1. Executive Summary`
* `## 5. Risk Summary`
* `## 6. QA / Policy / Approval Highlights`
* `## 7. Decision Options`
* `## 8. Recommended Next Action`
* `## 10. Human PM Checklist`
* `## 11. PM Notes`

## 10. Human PMの読み方

* まずExecutive Summaryを見る。
* 次にCurrent Stateを見る。
* Risk Summaryでhigh / unknownを確認する。
* QA / Policy / Approval Highlightsで安全境界を見る。
* Decision Optionsで選択肢を確認する。
* Recommended Next Actionは採用・却下・修正可能である。
* Human PM Checklistで確認漏れを防ぐ。
* PM NotesにHuman PM判断を残す。

## 11. Recommended Next Actionの扱い

* generatorの推奨はfinal decisionではない。
* `proceed_to_next_task` はHuman PM承認ではない。
* `create_patch_task` は修正Task候補である。
* `stop_and_investigate` は停止・調査候補である。
* `defer_until_human_review` はHuman PM確認待ちである。
* Human PMが最終判断する。

## 12. warning / error / unknown の扱い

* warningはCLIに表示される。
* errorはCLIに表示され、exit code 1になる。
* error時はoutputを作らない。
* optional artifact不足warningは通常ブロッカーではない。
* warningはHuman PMが確認する。
* unknownはlowではない。
* unknownが多い場合はdefer候補である。
* forbidden contentはerrorである。

## 13. 安全境界

* Formal Approvalしない。
* `approval_status: approved` を自動付与しない。
* `policy_decision: pass` を自動確定しない。
* finalized review_resultを作らない。
* next promptを作らない。
* Clineへ自動投入しない。
* commit / push / merge / PR作成しない。
* Azure / SaaS / DB / 本番操作しない。
* 実API / LLM呼び出ししない。
* raw prompt / raw response / system prompt / secret / token / `.env` を保存しない。

## 14. CLIの扱い

* Task 2.7でCLIが追加済みである。
* CLIは `--input` / `--output` のみを持つ最小CLIである。
* `--overwrite` はない。
* output既存時は失敗する。
* warningは表示される。
* error時はexit code 1である。
* CLIはFormal Approvalやreview_result確定をしない。
* CLIはnext promptを作らない。
* CLIはCline自動投入しない。

## 15. `.tmp` 生成物の扱い

* `.tmp/pm_review_briefing_generator_cli_usage_sample/` はsample run用である。
* commit対象ではない。
* `changes.diff` に含めない。
* 必要なら削除可能である。
* 実run artifactとして保存する場合は別途Human PM確認が必要である。

## 16. トラブルシュート

* `PM review briefing generation failed.`
  * CLIはerror時にこのメッセージをstderrへ出す。
* `Errors: <count>`
  * 何件errorがあるか確認する。
* 必須artifact不足
  * 必須8ファイルのいずれかがないとerrorになり、outputを作らない。
* JSON parse error
  * JSONが壊れているとerrorになる。
* output file already exists
  * 現行CLIは上書きしない。既存 `pm_review_briefing.md` を消すか別pathを使う。
* forbidden content detected
  * raw prompt / secret / token / `.env` 相当が含まれるとerrorになる。
* `.venv\Scripts\python.exe` がない
  * そこで止めて報告する。system Pythonで代替しない。
* `Briefing status: approved` が含まれていないことの確認
  * 生成物は `ready_for_human_review` であり、自動approvedではないことをファイル読取で確認する。
* `Select-String` は使わない
  * 過去Taskでハング事象があったため、今回は通常のファイル読取で確認する。

## 17. 次Taskへの接続

* CLI usage guide更新後のsample output review。
* QA AI review note設計。
* Policy AI review note設計。
* Summary AI artifact summary設計。
* Human PM review_resultへの接続。
* 将来の `pm_review_briefing.json` / schema化判断。

## 18. 今回実施しないこと

* generator本体変更。
* CLI仕様変更。
* tests変更。
* schema追加。
* examples変更。
* runs変更。
* converter変更。
* next prompt generator変更。
* input builder変更。
* 実run保存。
* 実API / LLM呼び出し。
* Cline自動投入。
* Formal Approval自動化。
* policy pass自動化。

## 19. 残課題

* generated briefingのレビュー観点。
* 実run保存方針。
* `pm_review_briefing.json` / schema化判断。
* QA AI / Policy AI / Summary AI note統合。
* Human PM UI/UX。
* Phase 4の複数AI協調との接続。

## 20. 完了判定

Sprint 14 Task 2.8では、PM review briefing generator usage guideをTask 2.7で追加されたCLIに合わせて更新した。
これにより、Human PMまたは後続AIが `python -m governance.pm_review_briefing_generator --input ... --output ...` により `pm_review_briefing.md` draftを生成する導線が明確になり、次Taskではsample output review、またはQA AI review note設計へ進む前提が整った。
