# Sprint 10 Policy / Approval Design

## 1. Sprint 10でPolicy / Approvalを扱う理由

- Sprint 9では、外部Executor結果をGovernance Layerに載せる入口を、ローカル・ファイルベースPoCとして作成した。
- ただし、まだPolicy判断と人間承認は、独立した出力として明示的に分離されていない。
- Governance Layerの差別化は、単なる変換ではなく、QA / Policy / Approval / Audit を分けて説明可能にする点にある。
- そのため、Sprint 10では `policy_decision.json` / `approval.json` の追加方針を先に整理し、後続Taskで安全に実装できる前提を固める。

## 2. Sprint 9までの到達点

- 外部Executor入力6ファイルを定義した。
- Governance出力6ファイルを定義した。
- converterで6出力を生成できるようになった。
- pytestでサンプル、converter、意味的整合性を確認できるようになった。
- ただし、Policy Decision / Approval はまだ独立出力として存在しない。

## 3. 現在のGovernance出力と責務

| 出力 | 現在の責務 |
| --- | --- |
| `runtime.json` | 実行文脈・Executor情報・実行状態を表す |
| `evidence.json` | 入力ファイルや確認根拠への参照を表す |
| `audit_event.jsonl` | 取り込み・変換・確認のイベントを時系列で表す |
| `ai_artifact.json` | 外部Executorが作成・変更した成果物の参照を表す |
| `qa_result.json` | pytest等の品質確認結果を表す |
| `human_summary.md` | 人間PM向けの説明要約を表す |

現在は、Policy DecisionとApprovalが独立した出力としては存在しておらず、`policy_check_note.md` や `human_approval_note.md` の内容は主に Evidence / Human Summary 側で参照・要約される形に留まっている。

## 4. 追加したい出力

| 追加出力 | 目的 |
| --- | --- |
| `policy_decision.json` | ルール・制約・禁止事項に照らした判定結果を表す |
| `approval.json` | 人間承認の状態・承認者・承認範囲・承認日時などを表す |

ただし、今回のTaskでは実ファイル追加やconverter変更は行わない。ここでは設計方針のみを整理する。

## 5. `policy_decision.json` の責務

`policy_decision.json` は、Governance Layer上のPolicy判定結果を表すための出力である。最低限、以下を扱う。

- Governance Layer上のPolicy判定結果
- 禁止操作がなかったか
- 外部API、LLM、workflow、commit、push、merge、PR作成などが行われていないか
- raw prompt / raw response / secret / token 等が保存されていないか
- 判定ステータス
  - `pass`
  - `warning`
  - `fail`
  - `not_evaluated`
- 判断根拠
- 未評価項目

`policy_decision.json` は、あくまでGovernance Layerのルール・制約・禁止事項に照らした判定結果であり、人間承認そのものではない。Policy Decisionが `pass` でも、人間が次へ進めると認めたことにはならない。

## 6. `approval.json` の責務

`approval.json` は、人間PMまたは承認者による承認状態を表すための出力である。最低限、以下を扱う。

- 人間PMまたは承認者による承認状態
- 承認ステータス
  - `approved`
  - `rejected`
  - `pending`
  - `not_requested`
- 承認者
- 承認範囲
- 承認日時
- 承認コメント
- 次へ進めてよい範囲

`approval.json` は人間による判断を表すものであり、Policy判定でもQA結果でもない。ApprovalはQAやPolicyを参照してよいが、それ自体は独立した意思決定記録として扱う必要がある。

## 7. QA / Policy / Approval の違い

| 観点 | QA | Policy | Approval |
| --- | --- | --- | --- |
| 主な問い | テスト・品質確認は通ったか | ルール・禁止事項に反していないか | 人間が次へ進めると認めたか |
| 主な出力 | `qa_result.json` | `policy_decision.json` | `approval.json` |
| 判断主体 | テスト結果 / QA観点 | Governance Layerのルール | 人間PM / 承認者 |
| 例 | `168 passed` | `commit_created=false` | `approved_by=<human>` |
| 注意点 | QA合格は承認ではない | Policy passは承認ではない | ApprovalはQA/Policyを参照するが同一ではない |

この分離により、「品質上は通っているが承認待ち」「Policy上は問題ないがQA未確認」「人間承認済みだが追加QAが必要」といった状態を曖昧にせず説明できる。

## 8. 外部Executor成功表示との境界

- 外部Executorの `completed` は、外部Executor側の処理完了を意味する。
- `completed` は QA合格ではない。
- `completed` は Policy passではない。
- `completed` は Human Approvalではない。
- Governance Layerでは、外部Executor成功を入力情報として扱い、QA / Policy / Approval は別出力で評価する。

この境界を明示する理由は、外部Executorの自己申告的な成功表示を、そのまま統制上の許可や人間判断へ昇格させないためである。Governance Layerは、外部Executorの成功表示を受け取っても、別責務として再評価する立場を維持する。

## 9. 最小データ項目案

### `policy_decision.json` 案

```json
{
  "run_id": "external-executor-run-001",
  "decision": "pass",
  "evaluated_by": "governance_layer",
  "checks": [
    {
      "check_id": "no_external_api_call",
      "status": "pass",
      "evidence": "external_api_called=false"
    }
  ],
  "warnings": [],
  "failures": [],
  "not_evaluated": []
}
```

### `approval.json` 案

```json
{
  "run_id": "external-executor-run-001",
  "approval_status": "not_requested",
  "approved_by": null,
  "approved_at": null,
  "approval_scope": null,
  "approval_comment": "External executor completion is not treated as human approval."
}
```

注意:

- これは案であり、今回のTaskではファイル作成しない。
- 実装時には既存サンプルの `run_id` と整合させる。

## 10. converterへの追加方針

Sprint 10で実装する場合、converterは以下を追加する。

- 現在の6出力に加え、`policy_decision.json` と `approval.json` を生成する。
- `policy_decision.json` は metadata flags と禁止キー検査結果から最小生成する。
- `approval.json` は、初期状態では `not_requested` または `pending` とする。
- 外部Executorの `completed` を `approved` に変換しない。
- `human_approval_note.md` が存在しても、自動的に `approved` にはしない。
- 明示的な人間承認情報がない限り、承認済み扱いにしない。

実装初期は、高度な推論よりも「metadata上の既知flag」「禁止操作flag」「禁止キー検査」「明示的な承認状態の有無」といった、説明可能で安定した項目から最小生成するのが望ましい。

## 11. テスト方針

今後追加すべきテストは以下である。

- `policy_decision.json` / `approval.json` が生成されること
- JSONとして読めること
- `run_id` が既存出力と一致すること
- Policy DecisionがQAやApprovalと混同されていないこと
- Approval初期状態が `approved` にならないこと
- 外部Executor `completed` が `approved` に変換されないこと
- 禁止操作フラグが `true` の場合はPolicyが `fail` になる、またはconverterがfailすること
- Human SummaryにPolicy / Approvalの分離が説明されること
- audit_eventにPolicy / Approval生成イベントが記録されること

加えて、手動正規化サンプルと自動生成結果の意味的整合性テストでも、QA / Policy / Approval の責務境界が崩れていないことを確認できる形にするのが望ましい。

## 12. 今回はまだ実施しないこと

- `policy_decision.json` の実ファイル作成
- `approval.json` の実ファイル作成
- converter変更
- テスト追加
- schema追加
- `jsonschema` 導入
- CLI実装
- Adapter実装
- 外部Executor連携
- 実API呼び出し
- LLM呼び出し
- workflow統合
- 実承認ワークフロー実装

## 13. Sprint 10の推奨実装順序

1. Policy / Approval設計方針整理
2. 手動正規化サンプルに `policy_decision.json` / `approval.json` を追加
3. サンプル整合性テストを追加
4. converterで2出力生成を追加
5. converter単体テストを追加
6. Human Summary / Audit Event への反映を確認
7. Sprint 10完了サマリ作成

## 14. 完了判定

```text
Sprint 10 Task 1では、Policy Decision / Approvalを追加する目的、責務、QAや外部Executor成功表示との境界、最小データ項目案、converter追加方針、テスト方針を整理した。
これにより、次Task以降で安全に `policy_decision.json` / `approval.json` を追加するための設計前提ができた。
```
