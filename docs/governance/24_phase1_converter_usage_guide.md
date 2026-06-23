# Phase 1 Converter Usage Guide

## 1. この文書の目的

- Phase 1 MVPに向けて、converterを実開発作業に組み込むための手順を整理する。
- Cline作業結果をGovernance Layerへ取り込む流れを明確にする。
- CLI実装前でも、人間が手順に沿って利用できる状態を目指す。
- 次Taskで最小CLI実装へ進むための入力と確認観点を固定する。

## 2. Phase 1での利用イメージ

Phase 1では、以下の人間PM補助型フローを想定する。

```text
Clineで実装・修正を行う
  ↓
Clineの完了報告・diff・test結果・承認メモ等を最小入力ファイルとして保存する
  ↓
converterを実行する
  ↓
Governance出力8ファイルを生成する
  ↓
human_summary / qa_result / policy_decision / approval / audit_event を確認する
  ↓
次へ進むか、修正するか、止めるかを判断する
  ↓
次Cline指示文へ反映する
```

この流れは完全自動化ではない。Phase 1では、人間PMが入力を整え、converterの結果を確認し、次アクションを判断する補助型運用を前提とする。

## 3. Cline作業後に保存する入力ファイル

Phase 1で扱う最小入力ファイルは以下の6ファイルである。

| 入力ファイル | 役割 |
| --- | --- |
| `executor_metadata.json` | 実行ID、Executor名、完了状態、禁止操作フラグなど |
| `executor_run.md` | Clineの作業完了報告を人間向けに整理したもの |
| `git_diff.patch` | Cline作業による差分 |
| `test_result.txt` | pytest等の確認結果 |
| `human_approval_note.md` | 人間承認メモ。ただし存在しても自動承認にはしない |
| `policy_check_note.md` | 禁止操作や安全確認の補足メモ |

運用上の注意:

- raw prompt / raw response / system prompt は保存しない。
- API key / secret / token / password / `.env` は保存しない。
- Clineの会話全文ではなく、必要な作業結果だけ保存する。
- `human_approval_note.md` は承認メモであり、`approval_status = approved` へ自動変換しない。

## 4. 入力ディレクトリ構成

最小サンプルとしては、既存の以下のような構成を想定できる。

```text
examples/external_executor/minimal_cline_run/
  executor_metadata.json
  executor_run.md
  git_diff.patch
  test_result.txt
  human_approval_note.md
  policy_check_note.md
```

実運用では、run_idごとに分けると追跡しやすい。

```text
runs/external_executor/RUN-YYYYMMDD-001/input/
  executor_metadata.json
  executor_run.md
  git_diff.patch
  test_result.txt
  human_approval_note.md
  policy_check_note.md
```

ただし、今回Taskでは `runs/` ディレクトリを作成しない。ここでは将来運用の例示としてのみ示す。

## 5. converter実行の想定手順

Sprint 10 Task 11で、最小CLIとして python -m governance.external_executor_converter を追加した。

- --input で外部Executor入力ディレクトリを指定できる。
- --output でGovernance出力先ディレクトリを指定できる。
- defaultでは既存8出力のみを生成する。
- `--include-review-template` 指定時のみ `review/review_result_template.md` を追加生成する。
- CLIは既存の convert_external_executor_run() を呼ぶ薄いラッパーである。
- Clineログの自動取得や承認自動化はまだ行わない。
- templateはHuman PMレビュー材料であり、確定版review_resultではない。
- `review_result.json` / `review_result.md` はHuman PMレビュー後に作成する。

最小CLIの実行例:

```powershell
python -m governance.external_executor_converter --input examples/external_executor/minimal_cline_run --output .tmp/governance_output
```

template付き実行例:

```powershell
python -m governance.external_executor_converter --input examples/external_executor/minimal_cline_run --output .tmp/governance_output --include-review-template
```

CLI化後の実行イメージ:

```powershell
python -m governance.external_executor_converter --input runs/external_executor/RUN-YYYYMMDD-001/input --output runs/external_executor/RUN-YYYYMMDD-001/governance
```

Phase 1では、まず「どの入力を置き、どこへ出力し、何を確認するか」を固定したうえで、この最小CLIを実利用導線として使う。

## 6. 生成されるGovernance出力8ファイル

converterにより、以下の8ファイルを生成する想定である。

| 出力ファイル | 確認目的 |
| --- | --- |
| `runtime.json` | 実行文脈、Executor、完了状態を確認 |
| `evidence.json` | 入力ファイルや根拠参照を確認 |
| `audit_event.jsonl` | 取り込み・変換・Policy / Approval生成イベントを確認 |
| `ai_artifact.json` | 変更対象や成果物参照を確認 |
| `qa_result.json` | テスト結果やQA確認状態を確認 |
| `policy_decision.json` | 禁止操作やPolicy判定を確認 |
| `approval.json` | 人間承認状態を確認 |
| `human_summary.md` | 人間PM向けの要約を確認 |

補足:

- default互換性は維持される。
- optionを指定しなければ既存挙動は変わらない。
- `--include-review-template` 指定時のみ、上記8ファイルに加えて `review/review_result_template.md` を生成できる。
- `review_result_template.md` はHuman PMレビュー材料であり、確定版 `review_result.json` / `review_result.md` ではない。

## 7. 人間PMが確認する順序

人間PMは、以下の順序で確認することを推奨する。

1. `human_summary.md`
2. `qa_result.json`
3. `policy_decision.json`
4. `approval.json`
5. `audit_event.jsonl`
6. 必要に応じて `git_diff.patch`
7. 必要に応じて `evidence.json` / `ai_artifact.json` / `runtime.json`

理由:

- まず人間向け要約で全体把握する。
- 次にQA結果を見て、最低限の品質確認が通っているかを確認する。
- 次にPolicy違反がないかを見る。
- 次に承認状態を確認する。
- 最後に監査イベントやdiffで詳細確認する。

この順序により、JSONを最初から精読しなくても、全体像から詳細へ段階的にレビューできる。

## 8. QA / Policy / Approval の判断基準

| 観点 | 見るファイル | 進めてよい目安 | 止める目安 |
| --- | --- | --- | --- |
| QA | `qa_result.json` / `test_result.txt` | pytest green | pytest failed / 未実行 |
| Policy | `policy_decision.json` | `decision = pass` | `decision = fail` / warnings要確認 |
| Approval | `approval.json` | `approval_status = approved` または人間が明示判断 | `not_requested` / `denied` |
| Audit | `audit_event.jsonl` | 期待イベントが揃っている | 取り込み・変換イベント欠落 |
| Summary | `human_summary.md` | 次アクションが明確 | 判断材料不足 |

注意:

- Phase 1では `approval_status = not_requested` が通常である。
- その場合は、機械的に進めるのではなく、人間PMがこのChatGPTレビューや自分の判断で次へ進める。
- `not_requested` は失敗ではなく、未承認状態である。
- QA pass / Policy pass は Human Approval ではない。

補足として、表の「止める目安」に `not_requested` を置いているのは、自動的には前進条件にならないことを示すためである。Phase 1では、人間PMが明示的にレビューして進行判断を補う。

## 9. 次Cline指示文への反映方法

Governance出力を見た後、次Cline指示文には以下を反映する。

- 前回Taskの完了可否
- pytest結果
- Policy Decision結果
- Approval状態
- 未評価項目
- warning / failがあればその修正依頼
- 次Taskの範囲
- 変更してよいファイル
- 変更してはいけないファイル
- 実行すべき確認コマンド

テンプレート:

```markdown
## 前回Task確認結果
- QA:
- Policy:
- Approval:
- Audit:
- Human Summary:

## 次Taskの目的

## 変更してよいファイル

## 変更してはいけないファイル

## 実行してほしい確認

## 完了報告に含めてほしい内容
```

Phase 1では、Governance出力をそのまま自動で次指示文へ変換するのではなく、人間PMがこのテンプレートに転記・要約して、次Cline指示文へ反映する。

## 10. 止めるべきケース

以下のケースでは、次へ進めずに止めて原因確認または修正指示に戻す。

- pytest failed
- test未実行
- `policy_decision.decision = fail`
- forbidden key検出
- raw prompt / raw response / system prompt保存
- secret / token / password / `.env` 混入
- commit / push / merge / 実PR作成が検出された
- Azure / SaaS / DB / 本番操作が検出された
- `approval_status = denied`
- diffがTask範囲を大きく超えている
- 変更禁止ファイルが変更されている
- `audit_event.jsonl` に期待イベントがない

## 11. 進めてよいケース

以下の条件が揃っていれば、次へ進める判断材料になる。

- pytest green
- JSON構文確認済み
- `policy_decision.decision = pass`
- `approval_status = not_requested` だが、人間PMがレビューして次へ進むと判断した
- 変更範囲がTask指示内
- 禁止操作なし
- raw prompt / secret / tokenなし
- `human_summary.md` で次アクションが明確

注意:

- `approval_status = not_requested` のままでも、Phase 1では人間PMレビューにより次へ進める。
- ただし、これは自動承認ではない。
- 将来的には承認入力フローを別途設計する。

## 12. raw prompt / secret / tokenを保存しないための注意

- Clineの会話全文を保存しない。
- system promptを保存しない。
- raw LLM responseを保存しない。
- `.env` を保存しない。
- API key / token / password / secretを保存しない。
- diffにsecretらしき文字列がある場合は止める。
- 入力ファイルには作業結果・差分・テスト結果・人間メモのみを入れる。

この境界を守ることで、Phase 1でも安全性と説明可能性を崩さずに運用できる。

## 13. CLI化で自動化したい範囲

次Task以降のCLI化では、以下を自動化したい。

- 入力ディレクトリ存在確認
- 必須6入力ファイル存在確認
- outputディレクトリ作成
- converter実行
- 8ファイル生成確認
- 終了コードによる成功/失敗表現
- エラー時に人間が分かるメッセージ表示

## 14. まだ自動化しない範囲

- Cline会話全文の自動取得
- raw prompt / raw response保存
- 人間承認の自動付与
- `approval_status = approved` への自動変更
- 実API呼び出し
- LLM呼び出し
- Git commit / push / merge / PR作成
- Azure / SaaS / DB / 本番操作
- 複数Executor自動切替
- Workato / MCP連携

## 15. Phase 1 MVPへの接続

この手順書により、Phase 1 MVPの以下の完了条件に近づく。

- 入力: Cline作業結果を最小入力フォーマットに置ける
- 変換: converterで8ファイルGovernance出力を生成できる
- 判断: Human Summary / QA / Policy / Approvalを見て次アクションを判断できる
- 運用: Cline作業後に何を保存し、何を実行し、何を見るかが手順化される
- 再利用: Governance出力を次Cline指示文作成に使える

つまり、この文書はPoC成果物を単発検証で終わらせず、Phase 1の反復運用へつなぐ中間レイヤーである。

## 16. 完了判定

```text
Sprint 10 Task 10では、Phase 1 MVPに向けて、Cline等の外部AI開発ツールの実行結果をGovernance Layerへ取り込むための実行手順と運用導線を整理した。
これにより、CLI実装前でも人間PMが入力作成・converter実行・Governance出力確認・次Cline指示文反映の流れを理解できる状態になった。
次Taskでは、この手順をもとに最小CLI実装へ進める。
```
