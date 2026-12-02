# Sprint 9 Task 6: External Executor Converter Implementation Plan

## 1. 目的

- 外部Executor入力サンプルをGovernance出力へ変換する最小実装計画を整理する。
- Task 3で手動正規化した内容を、将来ファイルベースで再現できるようにする。
- ただし今回は実装ではなく、実装前の計画策定に留める。
- 実API・LLM・外部Executor連携なしで動くローカル変換PoCを前提にする。

## 2. 前提

- 今回は設計ドキュメント作成のみとする。
- Python実装コードは作成しない。
- 変換ロジックはまだ実装しない。
- Adapter実装はしない。
- 外部Executor連携はしない。
- 外部接続、実API呼び出し、LLM呼び出しはしない。
- workflow実行はしない。
- 既存サンプルファイルは変更しない。
- 既存schemaは変更しない。
- `jsonschema` は導入しない。
- raw prompt / raw response / system prompt は保存しない。
- secret / token / password / `.env` 内容は保存しない。
- 外部Executorの成功表示を、QA合格・Policy許可・人間承認済みと同一視しない。

## 3. 実装対象の位置づけ

実装対象は、Cline等の外部Executorそのものを操作するものではない。

対象は以下である。

```text
外部Executorが出した安全な入力ファイル群
        ↓
ローカルのファイルベース変換
        ↓
Governance Layer向けの出力ファイル群
```

今回の変換PoCは、外部Executor API連携ではなく、**既に保存された安全な入力サンプルを読み、Governance出力を生成するローカル処理** である。
そのため、Sprint 9でまず実現したいのは「既存AI開発ツールの結果をGovernance Layerに載せられる」ことの最小再現であり、外部Executorの制御や接続ではない。

## 4. 最小変換ロジックのスコープ

最小スコープとして扱う入力は以下とする。

```text
examples/external_executor/minimal_cline_run/
  executor_metadata.json
  executor_run.md
  git_diff.patch
  test_result.txt
  human_approval_note.md
  policy_check_note.md
```

最小スコープとして扱う出力は以下とする。

```text
examples/governance/external_executor_import_generated/
  runtime.json
  evidence.json
  audit_event.jsonl
  ai_artifact.json
  qa_result.json
  human_summary.md
```

重要事項として、既存の `examples/governance/external_executor_import/` はTask 3の手動正規化サンプルとして残す。
将来の自動生成結果は、既存期待値を上書きせず、別ディレクトリ `external_executor_import_generated/` に出力する方針とする。

この方針の理由は以下である。

- 手動期待値と自動生成結果を比較しやすくするため
- 既存サンプルを上書きしないため
- 実装初期の試行錯誤を安全に行うため

## 5. 今回は実装しないこと

- 外部Executor API連携
- Clineログの直接取得
- Claude Code / Cursor / Codex / GitHub Copilot 連携
- git操作
- commit / push / merge / PR作成
- Azure / SaaS / DB / 本番操作
- 実API呼び出し
- LLM呼び出し
- workflow実行
- schema完全validation
- `jsonschema` 導入
- approval.json / policy_decision.json の自動生成
- diff全文の高度解析
- LLMによる要約生成

## 6. 入力仕様

| 入力ファイル | 必須/任意 | 読み込み形式 | 主な用途 | 不足時の扱い |
| --- | --- | --- | --- | --- |
| `executor_metadata.json` | 必須 | JSON | Runtime / 相関ID / flags | fail |
| `executor_run.md` | 必須 | text | Evidence / AI Artifact / Human Summary | fail |
| `git_diff.patch` | 必須 | text | AI Artifact / QA対象 / Evidence | failまたは警告 |
| `test_result.txt` | 必須 | text | QA Result / Evidence | fail |
| `human_approval_note.md` | 任意または準必須 | text | Evidence / Human Summary | missingとして記録 |
| `policy_check_note.md` | 任意または準必須 | text | QA / Evidence / Human Summary | missingとして記録 |

初期実装では6ファイルすべて存在する前提でfailしてもよい。
ただし、将来の拡張では `human_approval_note.md` と `policy_check_note.md` を任意入力として扱える余地を残す。
また、`git_diff.patch` は基本的には必須とするが、差分未取得ケースをwarningで扱うかどうかは後続実装時に再検討してよい。

## 7. 出力仕様

| 出力ファイル | 自動生成対象 | 主な内容 | 備考 |
| --- | --- | --- | --- |
| `runtime.json` | Yes | 実行文脈、executor、flags、status | metadata中心 |
| `evidence.json` | Yes | 入力ファイル参照、要約、確認根拠 | raw全文を入れすぎない |
| `audit_event.jsonl` | Yes | 変換開始、入力確認、出力生成、完了 | 1行1JSON |
| `ai_artifact.json` | Yes | 入力artifact群のmanifest | diffやrun summaryを参照 |
| `qa_result.json` | Yes | pytest結果、禁止操作未実施、整合性 | Executor成功とは分離 |
| `human_summary.md` | Yes | PM向け要約 | 自動生成初期版は定型テンプレート |

以下は当面自動生成対象外とする。

- `policy_decision.json`
- `approval.json`

理由は以下である。

- Sprint 9 Task 3時点ではEvidence / Human Summary中心に表現しているため
- Policy / Approvalは今後schemaと責務を再整理してから追加する方が安全なため

## 8. 変換処理の流れ

```text
1. input_dir を受け取る
2. output_dir を受け取る
3. 必須入力ファイルの存在確認
4. executor_metadata.json をJSONとして読み込む
5. Markdown / patch / txt 入力をテキストとして読み込む
6. 禁止キー・禁止文字列の簡易検査
7. run_id / executor_name / flags を抽出
8. runtime.json を生成
9. evidence.json を生成
10. audit_event.jsonl を生成
11. ai_artifact.json を生成
12. qa_result.json を生成
13. human_summary.md を生成
14. 生成結果を既存整合性テスト相当で確認
```

補足として、変換処理そのものは外部接続しない。
外部Executorの再実行、git操作、workflow実行、LLM補完は行わず、あくまでローカルに保存済みの安全な入力サンプルをファイルベースで読み替えるだけの処理とする。

## 9. モジュール構成案

第一候補は以下である。

```text
governance/external_executor_converter.py
```

理由は以下である。

- Governance Layerの文脈に閉じた変換処理であるため
- 既存Agent実装とは分離できるため
- 将来Adapter化する前のローカルconverterとして扱えるため

代替案として、以下もあり得る。

```text
tools/external_executor_converter.py
```

理由:

- ツール的な位置づけとして扱いやすい
- ただし既存 `tools/` の責務と混ざる可能性がある

```text
scripts/convert_external_executor_sample.py
```

理由:

- CLI実行しやすい
- ただしロジックがscriptに閉じるとテストしづらい

推奨方針は以下とする。

- ロジック本体は `governance/external_executor_converter.py`
- 将来CLIが必要なら `scripts/convert_external_executor_sample.py` から呼び出す

ただし、今回Task 6ではどのファイルも作成しない。

## 10. 関数構成案

以下のような関数候補を想定する。

```python
def load_external_executor_inputs(input_dir: Path) -> ExternalExecutorInputs:
    ...

def validate_external_executor_inputs(inputs: ExternalExecutorInputs) -> list[str]:
    ...

def build_runtime(inputs: ExternalExecutorInputs) -> dict:
    ...

def build_evidence(inputs: ExternalExecutorInputs) -> dict:
    ...

def build_audit_events(inputs: ExternalExecutorInputs) -> list[dict]:
    ...

def build_ai_artifact(inputs: ExternalExecutorInputs) -> dict:
    ...

def build_qa_result(inputs: ExternalExecutorInputs) -> dict:
    ...

def build_human_summary(inputs: ExternalExecutorInputs) -> str:
    ...

def write_governance_outputs(outputs: GovernanceOutputs, output_dir: Path) -> None:
    ...

def convert_external_executor_run(input_dir: Path, output_dir: Path) -> GovernanceOutputs:
    ...
```

補足:

- 型定義はdataclassまたはTypedDictのどちらでもよい
- 初期実装ではdict中心でもよい
- ただしテストしやすいように、読み込み・構築・書き出しは分離する

## 11. エラー・例外時の扱い

- 必須入力ファイルがない場合はfail
- `executor_metadata.json` がJSONとして読めない場合はfail
- JSONトップレベルがobjectでない場合はfail
- run_idがない場合はfail
- executor_nameがない場合はfail
- 禁止キーがある場合はfail
- secret / token / password / raw prompt 等を示す危険なキーがある場合はfail
- Markdownやpatch内の機密文字列検出は初期実装では簡易検査に留める
- 任意入力がない場合はwarning扱いも検討する
- 変換失敗時に部分出力を残すかどうかは未決事項とする

このfail方針は、変換PoCの初期段階で「とりあえず通す」よりも「安全に止める」を優先するためである。

## 12. 禁止情報・禁止操作の扱い

禁止情報:

- api_key
- secret
- password
- token
- raw_prompt
- system_prompt
- raw_response
- raw_text
- prompt_text
- response_text
- `.env` 内容

禁止操作:

- commit
- push
- merge
- 実PR作成
- Azure操作
- SaaS操作
- DB操作
- 本番操作
- 実API呼び出し
- LLM呼び出し
- workflow実行

方針は以下とする。

- 入力JSONのキー名検査は必須
- 入力テキストの全文検査は初期実装では簡易検査
- 禁止情報が見つかった場合、Governance出力へ写さずfailする
- 禁止操作が行われたことを示す入力の場合、Policy / QA上のblockedまたはfailedとして扱う設計を後続で検討する
- 現在のTask 2サンプルではすべて未実施の前提とする

## 13. テスト方針

将来追加するテスト候補は以下である。

- converterが入力サンプルを読み込めること
- converterが出力ディレクトリを作成できること
- converterが6つの出力ファイルを生成できること
- 生成JSON / JSONL が構文的に正しいこと
- 生成出力が `tests/test_external_executor_import_samples.py` と同等の整合性条件を満たすこと
- run_id / executor_name が入力から出力へ引き継がれること
- external_api_called / llm_called_by_governance_layer / workflow_executed がfalseとして引き継がれること
- 禁止キー混入時にfailすること
- 必須入力欠落時にfailすること
- human_summary.md に文字崩れがないこと

注意点は以下である。

- 初期実装では既存の手動サンプルと完全一致させる必要はない
- ただし、意味的に同じ情報が含まれることを確認する
- jsonschema完全validationは後続タスクで検討する

また、既存の `tests/test_external_executor_import_samples.py` は手動正規化サンプルの整合性確認として残し、自動生成版には別テストを足す方が比較しやすい。

## 14. 後続タスク分割案

- Sprint 9 Task 7: Converter最小実装

  - `governance/external_executor_converter.py` を追加
  - 入力読み込み、出力生成、書き出しを最小実装

- Sprint 9 Task 8: Converter単体テスト追加

  - 必須入力存在、JSON読込、出力生成、禁止キー検査を確認

- Sprint 9 Task 9: 生成出力と手動サンプルの意味的整合性確認

  - 完全一致ではなく主要項目一致を確認

- Sprint 9 Task 10: Sprint 9完了サマリ

  - 外部Executor取り込みPoCの到達点を整理

必要に応じて、Task番号は後で調整してよい。

## 15. 未決事項

- converterの配置場所を `governance/` にするか `tools/` にするか
- CLIを同時に作るか、後続に回すか
- 出力先を固定にするか引数で渡すか
- 手動サンプルと生成サンプルをどこまで一致させるか
- `policy_decision.json` / `approval.json` の生成をいつ追加するか
- Markdown入力の標準フォーマットをどこまで厳密にするか
- diffのサイズ制限
- 禁止情報検査をどこまで強くするか
- jsonschema導入タイミング
- 変換失敗時の部分出力扱い
- 将来のCline以外のExecutorへの拡張方式

## 16. 完了判定

```text
Sprint 9 Task 6では、外部Executor入力サンプルをGovernance出力へ変換する最小実装計画を整理した。
これにより、次のタスクでいきなり大きなAdapterや外部連携を作らず、
ローカルのファイルベースconverterとして安全に実装を始める前提が整った。
```
