# Sprint 5 Patch 5: Workflow Manual LLM Smoke Test Guide

## 1. 目的

- workflow経路で実LLMを使う場合の手動スモークテスト手順を整理します。
- 実行は人間PMの明示承認後に手動で1回だけ行います。
- 実API呼び出し対象はOrchestratorAgent経路に限定します。
- Development / QA / Code Review AgentのLLM化は行いません。
- APIキー、prompt全文、system_prompt全文、LLM raw text全文を保存しません。
- workflow成果物、Human Summary、Audit Logでruntime情報を確認できるようにします。

## 2. 現在の前提

- `LLMClient.generate_text()` 単体の手動LLMスモークテストは成功済みです。
- `OrchestratorAgent` 単体の手動LLMスモークテストは成功済みです。
- Evidence表現更新後、`llm_mapped:sprint5_patch4` が付与されることも確認済みです。
- Human Summary / Auditでruntime情報が判断可能です。
- ただし、workflow全体からの実API呼び出しはまだ未実施です。
- Development / QA / Code Review AgentはまだLLM化していません。

## 3. 実施範囲

今回の手動スモークテストで確認する範囲：

- `orchestrator/workflow.py` 経路
- `AI_SCRUM_AGENT_MODE=llm`
- OrchestratorAgent経路での実API呼び出し最大1回
- LLM応答のMapper変換
- fallback有無
- `task_breakdown.agent_output.json`
- `human_summary.md`
- Audit Log
- Approval Log
- approve時の後続成果物生成

今回の手動スモークテストで確認しない範囲：

- Development AgentのLLM化
- QA AgentのLLM化
- Code Review AgentのLLM化
- 複数Agentの実API呼び出し
- Azure DevOps実接続
- 実Azure DevOps PR作成
- commit / push / merge
- Azure / SaaS / DB操作
- 本番操作

## 4. Go / No-Go条件

### Go条件

- pytestが通っている
- `.env` がGit管理対象になっていない
- APIキーを表示するコマンドを使わない
- 人間PMが明示承認している
- 実行回数を1回に限定できる
- workflow実行後の成果物を確認できる
- 実API呼び出しはOrchestratorAgent経路のみであることを理解している
- commit / push / merge / 実Azure DevOps PR作成に進まない

### No-Go条件

- `.env` がGit管理対象になっている
- APIキーを表示するコマンドを使おうとしている
- prompt全文やraw_text全文を保存しようとしている
- 人間PMの明示承認がない
- 実行回数を制御できない
- Development / QA / Code Review AgentまでLLM化しようとしている
- workflow結果を確認する時間がない

## 5. 事前安全確認

まずローカルの自動テストが通ることを確認します。

```powershell
.venv\Scripts\python.exe -m pytest -q
git check-ignore -v .env
git status --short
```

APIキーや `.env` の中身を表示する以下のようなコマンドは禁止です。

```powershell
Get-Content .env
echo $env:OPENAI_API_KEY
```

APIキー設定有無は、booleanだけで確認します。

```powershell
python -c "import os; print('openai_api_key_configured=', bool(os.environ.get('OPENAI_API_KEY'))); print('agent_mode=', os.environ.get('AI_SCRUM_AGENT_MODE'))"
```

## 6. 環境変数の準備

- APIキーはローカル環境変数または `.env` にのみ設定します。
- APIキー実値はドキュメント・ログ・チャットに貼りません。
- `AI_SCRUM_AGENT_MODE=llm` を手動で設定します。
- スモークテスト後は環境変数を削除します。

PowerShell例：

```powershell
$env:AI_SCRUM_AGENT_MODE = "llm"
```

APIキー設定コマンドは、この手順書には書きません。APIキー実値を含めず、APIキー例やダミーキーも記載しません。

## 7. workflow手動スモークテスト方法

既存のworkflow実行手順に従い、最小構成で手動実行します。

方針：

- 実行は1回のみ
- sample work itemを使う
- approvalは必要最小限の分岐に限定する
- まずは `approve` で実行する場合の確認観点を使う
- commit / push / merge / 実PR作成は行わない
- 実API呼び出しはOrchestratorAgent経路の最大1回のみ

既存ドキュメント上のworkflow実行コマンドは以下です。

```powershell
python -m orchestrator.main --work-item-id 12345
```

実装上、入力元は [`examples/sample_work_item.json`](../examples/sample_work_item.json) です。

実行時の進め方：

1. 人間PMの明示承認後にのみ開始する
2. `AI_SCRUM_AGENT_MODE=llm` を設定する
3. 既存workflow実行コマンドを1回だけ実行する
4. approval入力では、まず `approve` を選び、approve時の成果物生成を確認する
5. 実行完了後、成果物・Human Summary・Audit Log・Approval Logを確認する
6. commit / push / merge / 実Azure DevOps PR作成には進まない

補足：

- `approve / reject / request_changes / deferred` の分岐自体はworkflowに既存実装済みです。
- 今回の手順書では、最初の確認対象を `approve` に寄せますが、Approval Log上では他の分岐名が判断できることも確認対象に含めます。
- Development / QA / Code Review AgentはLLM化しないため、実API呼び出しはOrchestratorAgent経路のみを前提にします。

## 8. 確認対象成果物

workflow実行後は、以下の成果物を確認します。

- `task_breakdown.agent_output.json`: OrchestratorAgent出力、runtime、evidence、Mapper変換結果を確認する
- `human_summary.md`: 人間向けサマリにruntime情報と安全な表示が反映されることを確認する
- Audit Log: runtime情報、fallback有無、外部API呼び出し有無、安全な監査記録を確認する
- Approval Log: 人間PMの判断と分岐名が記録されていることを確認する
- `implementation_plan.agent_output.json`: Development Agentの既存mock成果物が通常どおり生成されることを確認する
- `code_change_plan.json`: approve時にコード修正計画が通常どおり生成されることを確認する
- `modified_files.json`: approve時に変更対象ファイル一覧が生成されることを確認する
- `git_diff.patch`: approve時に差分成果物が生成されることを確認する
- `pr_draft.md`: approve時にPR下書きが生成されることを確認する
- `qa_report.md`: approve時にQAレポートが生成されることを確認する
- `code_review.md`: approve時にコードレビュー成果物が生成されることを確認する
- `acceptance_check.json`: approve時に受け入れ確認結果が生成されることを確認する
- `test_result.json`: approve時にテスト結果が生成されることを確認する
- `review_summary.md`: approve時にReview Summaryが生成されることを確認する

## 9. task_breakdown.agent_output.json の確認観点

- [ ] `status` が `completed`
- [ ] `summary` が空でない
- [ ] `outputs.task_breakdown` が存在する
- [ ] `runtime.agent_runtime_mode` が `llm`
- [ ] `runtime.actual_execution_mode` が `llm` または `mock_fallback`
- [ ] `runtime.llm_success` が確認できる
- [ ] `runtime.fallback_used` が確認できる
- [ ] `runtime.external_api_called` が確認できる
- [ ] `usage` が取得できる場合は確認できる
- [ ] `finish_reason` が取得できる場合は確認できる
- [ ] `evidence` に `llm_mapped:sprint5_patch4` または `llm_fallback:sprint5_patch4` が含まれる
- [ ] APIキーが表示されていない
- [ ] prompt全文が表示・保存されていない
- [ ] system_prompt全文が表示・保存されていない
- [ ] raw_text全文が表示・保存されていない

## 10. Human Summary の確認観点

- [ ] Orchestrator Agent実行情報が表示される
- [ ] Runtime modeが分かる
- [ ] Actual execution modeが分かる
- [ ] LLM provider / modelが分かる
- [ ] LLM successが分かる
- [ ] fallback_usedが分かる
- [ ] external_api_calledが分かる
- [ ] usage / finish_reasonがある場合は表示される
- [ ] Sanitized errorがある場合は短文で表示される
- [ ] APIキーが表示されていない
- [ ] prompt全文が表示されていない
- [ ] system_prompt全文が表示されていない
- [ ] raw_text全文が表示されていない

## 11. Audit / Approval Log の確認観点

Audit Log：

- runtime情報が含まれる
- fallback有無が分かる
- external_api_calledが分かる
- usage / finish_reasonがある場合は安全な範囲で残る
- APIキー、prompt全文、system_prompt全文、raw_text全文が残らない

Approval Log：

- 人間PMの判断が残る
- approve / reject / request_changes / deferred が分かる
- 実PR作成やcommit / push / mergeは行われていない

## 12. 成功時の判定

成功と見なせる状態：

- workflowが完了する
- OrchestratorAgent runtime が `llm` または安全な `mock_fallback` として判断できる
- 実API呼び出しがOrchestratorAgent経路に限定されている
- 後続成果物が既存どおり生成される
- Human Summary / Auditで判断できる
- APIキー / prompt全文 / system_prompt全文 / raw_text全文が出ない

## 13. fallback時の扱い

- fallbackは失敗ではなく、安全制御が働いた結果として扱います。
- `runtime.fallback_used=true` であれば、mock fallbackとして判断します。
- `llm_error` はSanitized errorとして短文で確認します。
- fallback時もworkflowが安全に完了していれば、スモークテストとしては一定成功とみなせます。
- fallback理由は次Patchで改善候補にできます。

## 14. 実施後の片付け

PowerShellの環境変数を削除します。

```powershell
Remove-Item Env:OPENAI_API_KEY -ErrorAction SilentlyContinue
Remove-Item Env:AI_SCRUM_AGENT_MODE -ErrorAction SilentlyContinue
```

`.env` を残す場合でもGit管理されていないことを確認します。

```powershell
git status --short
```

`.env` が表示された場合は止めます。

## 15. まだ実施しないこと

- workflow経路の実APIスモークテストの実行
- Development AgentのLLM化
- QA AgentのLLM化
- Code Review AgentのLLM化
- 複数Agentの実API呼び出し
- Azure DevOps実接続
- 実Azure DevOps PR作成
- commit / push / merge
- Azure / SaaS / DB操作
- 本番操作

## 16. 次に進む場合の候補

### 候補A

- 人間PM承認後、workflow経路の手動LLMスモークテストを1回だけ実施

### 候補B

- workflow経路の手動スモークテスト結果を安全に記録するドキュメントを作成

### 候補C

- fallback_to_mockの扱いを厳密化するか検討

## 17. 推奨する次アクション

- 今回は手順書作成で止めます。
- 次に進む場合は、人間PMが明示的にGo判断します。
- Go判断後も実行は1回のみです。
- 実行後は結果記録ドキュメントを作成します。
