# Sprint 9 Completion Summary: External Executor Import PoC

## 1. Sprint 9の目的

- 外部Executorの結果を Governance Layer に載せられることを、最小PoCとして確認する。
- Cline等の外部AI開発ツールの結果を raw のまま保存して終わらず、`runtime` / `evidence` / `audit_event` / `ai_artifact` / `qa_result` / `human_summary` へ正規化できる形にする。
- いきなりAPI連携やAdapter本実装へ進まず、**入力サンプル → 手動正規化 → converter実装 → テスト確認** の順で、安全なファイルベースPoCを閉じる。

Sprint 9の主張は、前Sprintから一貫して以下である。

```text
「自作Agentがコードを書ける」ではなく、
「既存AI開発ツールの結果をGovernance Layerに載せられる」
```

## 2. Sprint 9の結論

Sprint 9では、外部Executor取り込みPoCを **入力サンプル → 手動正規化 → converter実装 → テスト確認** の順で閉じることができた。

特に重要なのは、Cline等の外部AI開発ツールの結果を raw のまま保管して終わるのではなく、`runtime` / `evidence` / `audit_event` / `ai_artifact` / `qa_result` / `human_summary` へ責務分離して扱う最小導線を、ローカル・ファイルベースで実証できた点である。

また、外部Executorの `completed`、pytest成功、policy確認、人間承認を別の概念として扱う設計を、文書・サンプル・converter・テストの4層で揃えられた。これにより、Sprint 9の主張である「既存AI開発ツールの結果をGovernance Layerに載せられる」を、説明可能な形で示せた。

## 3. 完了したTask一覧

| Task    | 名称                                        | 主な成果                                                |
| ------- | ----------------------------------------- | --------------------------------------------------- |
| Task 1  | 外部Executor取り込みPoCの最小入力サンプル設計              | 入力ファイル構成を設計                                         |
| Task 2  | 外部Executor最小入力サンプルファイル作成                  | `examples/external_executor/minimal_cline_run/` を作成 |
| Task 3  | 外部Executor入力サンプルからGovernance出力サンプルへの手動正規化 | `examples/governance/external_executor_import/` を作成 |
| Task 4  | 外部Executor手動正規化サンプルの整合性確認テスト追加            | 入力・出力サンプルの健全性テストを追加                                 |
| Task 5  | 外部Executor入力からGovernance出力への写像方針整理        | 入力→出力の写像設計を整理                                       |
| Task 6  | 外部Executor取り込みPoCの変換ロジック最小実装計画            | converter実装計画を整理                                    |
| Task 7  | Converter最小実装                             | `governance/external_executor_converter.py` を追加     |
| Task 8  | Converter単体テスト追加                          | converterの成功系・失敗系・保護系テストを追加                         |
| Task 9  | 生成出力と手動正規化サンプルの意味的整合性確認テスト追加              | converter出力と手動サンプルの意味的整合性を確認                        |
| Task 10 | Sprint 9完了サマリ作成                           | Sprint 9の到達点を整理                                     |

## 4. 作成した成果物一覧

- `docs/governance/15_sprint9_external_executor_input_sample_design.md`

  - 外部Executor取り込みPoCで扱う最小入力サンプルを設計した。
  - `executor_metadata.json` / `executor_run.md` / `git_diff.patch` / `test_result.txt` / `human_approval_note.md` / `policy_check_note.md` を最小入力候補として整理した。

- `examples/external_executor/minimal_cline_run/`

  - Clineを想定した最小入力サンプルを配置した。
  - 外部接続なしでローカルに再現できるPoC入力セットを固定した。

- `examples/governance/external_executor_import/`

  - 手動正規化した Governance 出力サンプルを配置した。
  - `runtime.json` / `evidence.json` / `audit_event.jsonl` / `ai_artifact.json` / `qa_result.json` / `human_summary.md` の最小導線を明示した。

- `docs/governance/16_external_executor_mapping_strategy.md`

  - 入力サンプルから各Governance出力への写像方針を整理した。
  - 外部Executorの成功表示を QA / Policy / Approval と同一視しない方針を固定した。

- `docs/governance/17_external_executor_converter_implementation_plan.md`

  - converter最小実装のスコープ、関数構成、禁止事項、エラー方針を整理した。
  - 手動正規化サンプルを保護しつつ、自動生成先を分離する方針を明確化した。

- `governance/external_executor_converter.py`

  - 外部Executor入力サンプルを Governance 出力へ変換する最小converterを実装した。
  - 入力読み込み、禁止キー検査、flag検証、Governance出力構築、書き出しをローカル処理として実装した。

- `tests/test_external_executor_import_samples.py`

  - 入力サンプルと手動正規化サンプルの存在・構文・参照整合性を確認するテストを追加した。

- `tests/test_external_executor_converter.py`

  - converterの基本生成、失敗系、保護ディレクトリ上書き防止を確認する単体テストを追加した。

- `tests/test_external_executor_converter_semantic_consistency.py`

  - 自動生成出力が手動正規化サンプルと意味的に整合していることを確認するテストを追加した。

## 5. 外部Executor入力サンプル

Sprint 9では、外部Executor取り込みPoCの最小入力として、以下の6ファイルを扱った。

- `examples/external_executor/minimal_cline_run/executor_metadata.json`
- `examples/external_executor/minimal_cline_run/executor_run.md`
- `examples/external_executor/minimal_cline_run/git_diff.patch`
- `examples/external_executor/minimal_cline_run/test_result.txt`
- `examples/external_executor/minimal_cline_run/human_approval_note.md`
- `examples/external_executor/minimal_cline_run/policy_check_note.md`

この入力サンプルで表したかったのは、外部Executorの生ログ全文ではなく、Governance Layerで説明・監査・QA判断するための最小材料である。

- metadata: 実行主体、run_id、時刻、禁止操作関連flag
- run summary: 外部Executorが何を行ったかの安全な要約
- diff: 変更差分
- test result: pytest結果
- approval note: 人間PMが確認した範囲
- policy note: 禁止操作未実施などの統制確認

設計上の重要点は、raw prompt / raw response / secret / token / `.env` 内容をこの入力サンプルに含めないことだった。

## 6. 手動正規化サンプル

Task 3では、上記入力サンプルから以下のGovernance出力を人間が手動正規化して作成した。

- `examples/governance/external_executor_import/runtime.json`
- `examples/governance/external_executor_import/evidence.json`
- `examples/governance/external_executor_import/audit_event.jsonl`
- `examples/governance/external_executor_import/ai_artifact.json`
- `examples/governance/external_executor_import/qa_result.json`
- `examples/governance/external_executor_import/human_summary.md`

この手動正規化サンプルの役割は、converter実装前に「正しい出力の意味」を固定することにあった。

- `runtime.json`: 実行文脈
- `evidence.json`: 採用根拠・参照
- `audit_event.jsonl`: 時系列イベント
- `ai_artifact.json`: 成果物参照
- `qa_result.json`: QA観点の結果
- `human_summary.md`: 人間PM向け説明

特に重要なのは、外部Executor成功をそのまま Approval / Policy / QA pass と同一視せず、別責務として分離した状態を、手動サンプルで先に表現したことである。

## 7. Converter最小実装

Task 7では、`governance/external_executor_converter.py` を追加し、外部Executor入力サンプルから Governance 出力を生成する最小converterを実装した。

実装した主な内容は以下である。

- 入力ディレクトリの存在確認
- 必須6ファイルの存在確認
- `executor_metadata.json` のJSON読み込み
- 禁止キー検査
- 外部操作関連flagが false であることの検査
- `runtime.json` / `evidence.json` / `audit_event.jsonl` / `ai_artifact.json` / `qa_result.json` / `human_summary.md` の生成
- 手動正規化サンプル保護ディレクトリへの上書き防止

また、実装方針として以下を維持した。

- 外部接続しない
- 実API呼び出ししない
- LLM呼び出ししない
- workflow実行しない
- raw prompt / raw response / secret / token を扱わない
- 手動正規化サンプルを上書きしない

## 8. テスト整備

Sprint 9では、以下の3本で入力サンプル、手動正規化サンプル、converter実装を支えるテストを整備した。

- `tests/test_external_executor_import_samples.py`

  - 入力サンプルと手動正規化サンプルの存在・JSON/JSONL構文・参照整合性・禁止キー・Human Summary文字崩れ防止を確認

- `tests/test_external_executor_converter.py`

  - converterの成功系・失敗系・保護系を確認

- `tests/test_external_executor_converter_semantic_consistency.py`

  - converter生成出力と手動正規化サンプルの意味的整合性を確認

全体pytestの最新結果は以下のとおりである。

```text
全体pytest: 168 passed
```

また、converter関連の重点確認として以下も実施済みである。

```text
python -m pytest tests/test_external_executor_converter.py tests/test_external_executor_converter_semantic_consistency.py -q
14 passed in 0.19s
```

## 9. Sprint 9で確認できたこと

Sprint 9では、以下の順でPoCを進めた。

1. **入力サンプル設計**

   - 外部Executorから何を最小入力として受け取るかを定義した。
   - 生ログ丸ごと保存ではなく、説明・監査・QAに必要な最小情報へ絞る方針を整理した。

2. **入力サンプル作成**

   - `examples/external_executor/minimal_cline_run/` に安全なローカルサンプルを配置した。
   - 実API・実Executor連携なしで再現可能な入力セットを作った。

3. **手動正規化サンプル作成**

   - `examples/governance/external_executor_import/` に、人間が責務分離して作った期待値サンプルを置いた。
   - これにより、converter実装前に「何が正しい出力か」を固定できた。

4. **写像戦略・実装計画の整理**

   - Task 5 / Task 6で、入力→出力の写像、関数分割、失敗時の安全側方針を明文化した。
   - 「何を写すか」「何を写さないか」「何を別概念として扱うか」を先に固めた。

5. **converter実装**

   - `governance/external_executor_converter.py` でファイルベース変換を最小実装した。
   - 手動正規化サンプルを上書きしない保護を入れ、自動生成版は別出力先へ生成する構成にした。

6. **テスト確認**

   - 基本生成、入力不備、禁止キー、禁止flag、保護ディレクトリ保全を確認した。
   - さらに、自動生成出力が手動正規化サンプルと意味的に揃っていることを確認した。

この順序により、Sprint 9では「まずサンプルを作ってから変換する」のではなく、**期待値を先に固定し、その期待値に追従するconverterを実装・検証する** 進め方ができた。

加えて、PoCとして以下を確認できた。

- 入力サンプルからGovernance出力へローカル変換できること
- 手動正規化サンプルを実装・テストの基準にできること
- 外部Executor成功を Approval / Policy / QA と分離した設計を維持できること
- 禁止キー、禁止flag、保護ディレクトリ上書き防止など、安全側に倒す失敗条件を入れられること

## 10. Sprint 9で確認していないこと

- 外部Executor API連携
- Cline / Claude Code / Cursor / Codex / GitHub Copilot の実接続
- Adapter本実装
- `approval.json` の自動生成
- `policy_decision.json` の自動生成
- `jsonschema` による完全validation
- diff全文の高度解析
- workflow実行への統合
- 実LLM呼び出し
- commit / push / merge / 実PR作成
- Azure / SaaS / DB / 本番操作

Sprint 9は、あくまで **file-based external executor import PoC** の段階であり、接続・自動化・実運用統合の段階にはまだ進んでいない。

## 11. Governance Layerとしての意義

Sprint 9の意義は、外部Executorの結果を「そのまま信じて使う」のではなく、Governance Layerの責務に沿って再配置できることを示した点にある。

- Runtimeとして「どう実行されたか」を分ける
- Evidenceとして「なぜ参照できるか」を分ける
- Audit Eventとして「いつ何が起きたか」を分ける
- AI Artifactとして「何が成果物か」を分ける
- QA Resultとして「品質上どう見るか」を分ける
- Human Summaryとして「人間が何を読むか」を分ける

この分離により、外部Executorの `completed`、pytest成功、policy確認、人間承認を1つの曖昧な成功概念へ混ぜずに扱える。これは、将来 Cline 以外の外部Executorや Adapter 実装へ広げる際にも重要な土台になる。

## 12. 残課題・未決事項

- `approval.json` / `policy_decision.json` をPoC範囲へ広げるか
- 手動正規化サンプルと自動生成結果の差分比較方法をさらに厳密化するか
- Cline以外の外部Executorへ入力共通形式を広げるか
- converterをCLIやAdapter境界へ切り出すか
- schema完全validationを導入するか
- workflowや監査ストアとの統合をどう段階化するか
- diff全文をどこまで保持し、どこから参照化するか
- 任意入力と見ている approval note / policy note を将来どこまで厳格化するか

## 13. Sprint 10への引き継ぎ

Sprint 10以降では、Sprint 9で作った「入力サンプル」「手動正規化サンプル」「converter」「テスト」を基点として、以下へ段階的に進めるのが自然である。

- `approval.json` / `policy_decision.json` の追加検討
- converter出力のschema整合性確認強化
- Cline以外の外部Executorサンプル拡張
- CLI化またはAdapter境界への切り出し
- workflowや監査基盤との統合順序の整理

## 14. 完了判定

```text
Sprint 9は、External Executor Import PoC として完了。
入力サンプル設計、手動正規化サンプル作成、写像戦略整理、converter実装、
converter単体テスト、手動期待値との意味的整合性確認まで到達した。
これにより、既存AI開発ツールの結果を Governance Layer に載せられることを、
外部接続なし・ローカルファイルベースで説明可能な形で示せた。
```
