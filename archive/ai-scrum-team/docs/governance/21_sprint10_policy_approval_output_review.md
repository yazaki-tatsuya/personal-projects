# Sprint 10 Policy / Approval Output Review

## 1. この文書の目的

- Sprint 10 Task 5で、converter生成出力は6ファイル構成から8ファイル構成へ拡張された。
- `policy_decision.json` / `approval.json` が追加されたことで、Governance Layerが単なる変換器ではなく、QA / Policy / Approval を分けて説明できる構成に一歩近づいた。
- この文書では、追加された2出力の意味と、QA / Policy / Approval の境界を整理する。

## 2. Sprint 10 Task 5後の到達点

- converterが8ファイルを生成できるようになった。
- `policy_decision.json` を生成できるようになった。
- `approval.json` を生成できるようになった。
- `audit_event.jsonl` にPolicy / Approval生成イベントが追加された。
- `human_summary.md` にPolicy / Approvalの説明が追加された。
- converter関連テストと全体pytestがgreenになった。

テスト結果:

```text
全体pytest: 172 passed
```

Sprint 9では外部Executor取り込みPoCとして6出力を扱っていたが、Sprint 10 Task 5後はPolicy DecisionとApprovalが独立ファイルとして追加され、Governance Layer上での責務分離が出力構造として明示された。

## 3. 8ファイル構成の全体像

| 出力ファイル                 | 役割                                         |
| ---------------------- | ------------------------------------------ |
| `runtime.json`         | 実行文脈・Executor情報・実行状態を表す                    |
| `evidence.json`        | 入力ファイルや確認根拠への参照を表す                         |
| `audit_event.jsonl`    | 取り込み・変換・確認・Policy / Approval生成のイベントを時系列で表す |
| `ai_artifact.json`     | 外部Executorが作成・変更した成果物の参照を表す                |
| `qa_result.json`       | pytest等の品質確認結果を表す                          |
| `policy_decision.json` | ルール・禁止事項に照らしたPolicy判定を表す                   |
| `approval.json`        | 人間承認の状態を表す                                 |
| `human_summary.md`     | 人間PM向けの説明要約を表す                             |

- 8ファイルはそれぞれ責務が異なる。
- QA / Policy / Approval を1つにまとめないことが重要である。
- External Executor completed は、これらの出力の入力情報であり、承認結果ではない。

Sprint 10 Task 5後の構成では、外部Executorの状態、品質確認、Policy判定、人間承認、監査記録、人間向け説明が別ファイルとして並ぶため、どの判断がどこで行われたかを説明しやすくなった。

## 4. `policy_decision.json` の意味

`policy_decision.json` は、Policy観点の判定結果を表す。

主な内容:

- `run_id`
- `decision`
- `evaluated_by`
- `decision_scope`
- `source_inputs`
- `checks`
- `warnings`
- `failures`
- `not_evaluated`
- `notes`

今回の最小実装では、既存のmetadata flagsや禁止キー検査を前提に `decision = "pass"` としている。

ただし、ここでの `pass` は統制上の最小条件を満たしているという意味に限られる。これは人間承認でも、QA合格でもない。

- Policy pass は Human Approval ではない。
- Policy pass は QA pass でもない。
- Policy Decision は人間承認ではなく、ルール・制約観点の判断である。
- `not_evaluated` により、まだ完全評価していない領域も明示している。

実サンプルでも、`full_diff_semantic_review` / `schema_validation` / `real_executor_log_integrity` などが `not_evaluated` に残されており、Policy判定が万能ではなく、評価済み範囲と未評価範囲を分けて記録する姿勢が表現されている。

## 5. `approval.json` の意味

`approval.json` は、人間承認状態を表す。

主な内容:

- `run_id`
- `approval_status`
- `approved_by`
- `approved_at`
- `approval_scope`
- `approval_comment`
- `references`
- `notes`

今回の最小実装では、`approval_status = "not_requested"` としている。

- 明示的な人間承認がない限り `approved` にしない。
- `human_approval_note.md` が存在しても自動承認扱いにしない。
- QA pass / Policy pass / External Executor completed は Human Approval ではない。
- ApprovalはQAやPolicyを参照するが、同一ではない。

つまり `approval.json` は、何かが成功したことを示す自動判定ファイルではなく、人間が承認したかどうかを別責務で保持する記録である。今回の状態は、未依頼・未承認を明示するための `not_requested` であり、これによって「まだ人間判断は行われていない」ことが曖昧にならない。

## 6. QA / Policy / Approval の分離

| 観点    | QA               | Policy                    | Approval                          |
| ----- | ---------------- | ------------------------- | --------------------------------- |
| 主な問い  | テスト・品質確認は通ったか    | ルール・禁止事項に反していないか          | 人間が次へ進めると認めたか                     |
| 主な出力  | `qa_result.json` | `policy_decision.json`    | `approval.json`                   |
| 判断主体  | pytest等の品質確認     | Governance LayerのPolicy観点 | 人間PM / 承認者                        |
| 今回の状態 | `144 passed` を保持 | `decision = pass`         | `approval_status = not_requested` |
| 注意点   | QA passは承認ではない   | Policy passは承認ではない        | 承認は明示的に記録される必要がある                 |

```text
Governance Layerでは、QA / Policy / Approval を分けることで、AI開発ツールの実行成功をそのまま人間判断にすり替えない。
```

Sprint 10で重要なのは、「外部Executorが completed だった」「pytestが通った」「Policyで禁止事項違反が見つからなかった」を、それぞれ別の問いとして保持できるようにした点である。これにより、品質上は良いが未承認、Policy上は問題ないがQA未完了、といった状態を混同せずに扱える。

## 7. Human Summaryでの表現

converter生成の `human_summary.md` では、9章構成を維持しつつ、以下が追記された。

- `policy_decision.json`
- `approval.json`
- Policy Decision はPolicy観点の判定であること
- Approval は人間承認状態であること
- Policy pass は Human Approval ではないこと
- QA pass は Human Approval ではないこと
- External Executor completed は Human Approval ではないこと
- `approval_status` は `not_requested`
- `human_approval_note.md` は自動承認に変換しないこと

人間PMが見るべきポイント:

- pytestが通っているか
- Policy passの範囲は何か
- `not_evaluated` は何か
- Approvalが未依頼・未承認であること
- 次に人間が判断すべきことは何か

`human_summary.md` の役割は、JSONファイル群の意味をPMが短時間で理解できるように翻訳することにある。そのため、Sprint 10 Task 5後は、単にファイル一覧を説明するだけでなく、「Policy passでも未承認」「QA passでも未承認」「completedでも未承認」という境界説明が要点として加わっている。

## 8. Audit Eventでの表現

converter生成の `audit_event.jsonl` では、既存イベントに加えて以下が追加された。

- `policy_evaluated`
- `approval_recorded`

それぞれの役割:

- `policy_evaluated`: `policy_decision.json` を生成したイベント
- `approval_recorded`: `approval.json` を生成したイベント

また、completionイベントの `generated_files` は8ファイル構成へ更新された。

注意点として以下を押さえる必要がある。

- `approval_recorded` は承認済みを意味しない。
- `approval_recorded` は、承認状態を記録したことを意味する。
- 今回の承認状態は `not_requested`。

つまり監査イベント上でも、「承認があった」のではなく「承認状態ファイルが生成・記録された」と読む必要がある。Sprint 10では、この差をイベント名とmetadataで追えるようになったことが重要である。

## 9. テストで確認できていること

### `tests/test_external_executor_import_samples.py`

- 手動正規化サンプルが8ファイル構成であることを確認
- `policy_decision.json` / `approval.json` の最小意味を確認
- Human Summary / Audit Event のPolicy / Approval表現を確認

このテストは、手動で固定した期待値サンプルが崩れていないことを確認する役割を持つ。8ファイルの存在、JSON / JSONLとしての読み込み、Policy / Approvalの基本意味、Human Summaryの説明文、Audit Event内のPolicy / Approvalイベントが確認対象である。

### `tests/test_external_executor_converter.py`

- converterが8ファイルを生成できることを確認
- `policy_decision.json` / `approval.json` の生成と内容を確認
- 既存のfail系テストも維持

ここでは、成功系だけでなく、必須入力不足、forbidden key混入、禁止flagが `True` の場合、保護対象の手動サンプルディレクトリ上書き防止など、従来の安全側失敗条件も維持されている。

### `tests/test_external_executor_converter_semantic_consistency.py`

- 手動サンプルとconverter生成出力が8ファイル構成で意味的に整合することを確認
- Policy / Approval の主要意味が双方で一致することを確認
- forbidden key検査対象にPolicy / Approvalを含めている

このテストにより、手動サンプルと自動生成結果の間で、「Policy pass は承認ではない」「Approvalは `not_requested`」「External Executor completed を承認扱いしない」といった中核意味が揃っていることを確認できる。

## 10. まだ確認していないこと

- schema完全validation
- `jsonschema` 導入
- CLI化
- 実Clineログ取り込み
- Claude Code / Cursor / Codex / GitHub Copilot連携
- 実API呼び出し
- LLM呼び出し
- workflow統合
- 実承認ワークフロー
- 人間承認の入力UI
- approval statusを `approved` にする正式手順
- policy decisionのwarning / failケース
- secret scanの高度化
- diff全文の意味解析

Sprint 10 Task 6はレビュー文書作成であり、上記の未確認事項を解消するTaskではない。したがって、この文書の価値は「今どこまで説明できるか」と「どこから先はまだ未確認か」を切り分けることにある。

## 11. 次Task以降の候補

| 候補                    | 目的                  | 優先度の考え方               |
| --------------------- | ------------------- | --------------------- |
| schema validation設計   | 8ファイル出力の構造品質を固める    | 出力の信頼性を高めるなら優先        |
| `jsonschema` 導入判断     | validation実装の土台を決める | 厳密検証へ進むなら優先           |
| converter CLI化        | 手元で実行しやすくする         | 利用体験を改善するなら優先         |
| warning / failケース追加   | Policyの実効性を高める      | Governanceらしさを強めるなら優先 |
| secret/raw prompt検査強化 | 安全性を高める             | セキュリティ観点を強めるなら優先      |
| Sprint 10中間サマリ        | ここまでの到達点を整理する       | 理解と共有を優先するなら候補        |

推奨としては、次に `schema validation設計` か `warning / failケース追加` のどちらかに進むのがよい。前者は8ファイル出力の構造信頼性を固める方向であり、後者はPolicy Decisionをより実効的な統制判定へ近づける方向である。

## 12. 完了判定

```text
Sprint 10 Task 6では、Task 5で追加されたPolicy Decision / Approval生成後の8ファイル出力構成を整理し、QA / Policy / Approval の責務分離、Human Summaryでの説明、Audit Eventでの記録、テストで確認できている範囲を明確化した。
これにより、次Task以降で schema validation や Policy warning/fail ケース追加へ進むための前提が整理された。
```
