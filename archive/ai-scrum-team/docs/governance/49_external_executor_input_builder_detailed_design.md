# External Executor Input Builder Detailed Design

## 1. この文書の目的

この文書は、Sprint 13 Task 1で整理した External Executor入力6ファイル作成支援の概要設計を、Task 3で最小実装へ進めるための詳細設計へ落とし込むことを目的とする。

本詳細設計では、将来utility `governance.external_executor_input_builder` の関数構成、入出力、validation、warning / error 方針、test方針を整理する。

到達点は以下である。

* 将来utilityの責務と非責務を明確にする。
* 何を入力にし、何を出力するかを明確にする。
* 6入力ファイルごとの生成ロジック案を明確にする。
* validation / safety check / forbidden content check を具体化する。
* Task 3で最小実装する範囲と、まだ実装しない範囲を切り分ける。

なお、今回は実装変更ではなく詳細設計である。`governance/` 配下の実装追加、CLI変更、tests変更、schema変更、converter変更は行わない。

## 2. 前提と対象範囲

本Taskの対象範囲は以下である。

* External Executor完了後の入力6ファイル作成支援
* テンプレート生成
* ファイル配置支援
* safety check / validation
* Human PM確認前提のdraft生成

本Taskの対象外は以下である。

* Formal Approval自動化
* policy pass自動化
* Cline自動投入
* converter自動実行
* 実API / LLM呼び出し
* 実runへの自動確定保存
* 複数Executor adapter

重要方針:

* 入力6ファイル作成支援は Human PM判断の代替ではない。
* `human_approval_note.md` は自動承認しない。
* `approval_status = approved` を自動付与しない。
* `policy_check_note.md` は自動passにしない。
* policy pass の確定はしない。
* Cline完了報告をそのまま無検証で正式記録化しない。
* `git_diff.patch` は実際のdiffを元にする。
* `test_result.txt` は実際のテスト結果を元にする。
* raw prompt / raw response / system prompt / secret / token / `.env` を保存しない。
* 実API / LLM呼び出しはしない。
* commit / push / merge / PR作成はしない。
* Azure / SaaS / DB / 本番操作はしない。
* converter実行は別ステップとする。
* Cline自動投入はしない。

## 3. utility名と位置づけ

推奨utility名は以下とする。

```text
governance.external_executor_input_builder
```

補足候補として以下もあり得る。

```text
governance.input_file_builder
```

位置づけは以下である。

* External Executor完了報告とローカル成果物から、converter向け入力6ファイルのdraftを作る補助utility
* converterの前段に位置する
* Governance出力を直接作らない
* Human PM確認を前提とする

## 4. utilityの責務

本utilityの責務は以下とする。

* `executor_metadata.json` draft生成
* `executor_run.md` draft生成
* `git_diff.patch` 保存支援
* `test_result.txt` 保存支援
* `human_approval_note.md` 未承認テンプレート生成
* `policy_check_note.md` checklist draft生成
* 入力値の簡易validation
* forbidden content check
* warning / error返却
* 出力ディレクトリ作成
* 6ファイルの存在確認

## 5. utilityの非責務

本utilityの非責務は以下とする。

* Human PM判断
* Formal Approval
* `approval_status = approved` の付与
* policy pass確定
* テスト実行そのもの
* git diff生成そのもの
* Cline完了報告の自動取得
* converter実行
* Cline自動投入
* commit / push / merge / PR作成
* 実API / LLM呼び出し
* secretの取得・保存

## 6. 想定する利用フロー

想定する利用フローは以下である。

```text
1. Cline作業完了
2. Human PMがCline完了報告を保存または貼り付ける
3. git diff または changes.diff を用意する
4. pytest結果を用意する
5. input builder を実行する
6. builderが入力6ファイルdraftを生成する
7. builderがwarnings/errorsを返す
8. Human PMが6ファイルを確認・必要なら編集する
9. 問題なければconverter CLIを実行する
10. Governance出力をレビューする
```

このフローは Human PM確認前提であり、builderが承認・Policy・QA・converter実行を自動確定するものではない。

## 7. 入力6ファイルの生成方針

| ファイル | 生成方針 | Human PM確認 |
| --- | --- | --- |
| `executor_metadata.json` | 引数・既定値からdraft生成 | 必須 |
| `executor_run.md` | 完了報告からmarkdown draft生成 | 必須 |
| `git_diff.patch` | 指定されたdiff内容を保存 | 必須 |
| `test_result.txt` | 指定されたtest結果を保存 | 必須 |
| `human_approval_note.md` | 未承認テンプレート生成 | 必須 |
| `policy_check_note.md` | checklist draft生成 | 必須 |

## 8. 入力データの種類

必須候補は以下とする。

* `run_id`
* `executor_name`
* `task_title`
* `executor_report`
* `output_dir`

任意候補は以下とする。

* `diff_text`
* `diff_path`
* `test_result_text`
* `test_result_path`
* `source_prompt_reference`
* `previous_next_prompt_path`
* `policy_checklist`
* `created_at`

方針:

* `diff_text` と `diff_path` はどちらか一方でよい。
* `test_result_text` と `test_result_path` はどちらか一方でよい。
* 初期実装ではpath入力を優先してもよい。
* raw prompt本文は保存しない。
* `source_prompt_reference` は参照名やパスのみでよい。

## 9. 出力ファイル構成

出力先配下には以下の6ファイルを作る想定とする。

```text
executor_metadata.json
executor_run.md
git_diff.patch
test_result.txt
human_approval_note.md
policy_check_note.md
```

方針は以下である。

* 出力先は初期実装では明示指定する。
* 既存ファイル上書きは初期実装では避ける。
* 将来 `--overwrite` を検討する。
* 生成後にconverterへ渡せる構成にする。

## 10. 保存場所の方針

初期推奨は以下である。

```text
.tmp/external_executor_input_builder/<RUN_ID>/
```

Human PM確認後の候補は以下である。

```text
runs/external_executor/<RUN_ID>/input/
```

既存サンプル互換の候補は以下である。

```text
runs/external_executor/<RUN_ID>/
```

方針は以下である。

* 初期実装は `.tmp/` を基本にする。
* 実run配下保存はHuman PM確認後。
* 既存converterがどの構成を期待するかをTask 3前に確認する。
* 実run配下保存の自動化は初期実装では行わない。

## 11. データ構造案

以下のdataclass案を採用候補とする。

```python
@dataclass(frozen=True)
class InputBuildRequest:
    run_id: str
    executor_name: str
    task_title: str
    executor_report: str
    output_dir: Path
    diff_text: str | None = None
    diff_path: Path | None = None
    test_result_text: str | None = None
    test_result_path: Path | None = None
    source_prompt_reference: str | None = None
    previous_next_prompt_path: Path | None = None
    created_at: str | None = None
```

```python
@dataclass(frozen=True)
class InputBuildResult:
    output_dir: Path
    created_files: list[Path]
    warnings: list[ValidationIssue]
    errors: list[ValidationIssue]
```

```python
@dataclass(frozen=True)
class ValidationIssue:
    severity: str
    code: str
    field: str
    message: str
```

```python
@dataclass(frozen=True)
class ValidationResult:
    warnings: list[ValidationIssue]
    errors: list[ValidationIssue]
```

`policy_checklist` をTask 3で直接持つかどうかは未決でもよいが、将来拡張では request に追加できる余地を残す。

## 12. InputBuildRequest

`InputBuildRequest` は buildに必要な入力をまとめる構造であり、Human PMまたはCLIから渡される想定とする。

設計方針:

* `diff_text` / `diff_path` は排他またはどちらか優先で扱う。
* `test_result_text` / `test_result_path` は排他またはどちらか優先で扱う。
* 初期実装では、両方指定時は `*_path` 優先またはvalidation warning とする案がある。
* raw prompt本文は保持しない。
* secretを含めない。

## 13. InputBuildResult

`InputBuildResult` は build結果を構造化して返すための型であり、以下を含む。

* 出力先
* 作成ファイル一覧
* warnings
* errors

方針:

* errorsがある場合は原則ファイル生成しない、または安全なテンプレートのみ生成するかをTask 3で判断する。
* 初期方針は「error時は生成しない」が安全である。

## 14. ValidationIssue / ValidationResult

`ValidationIssue` / `ValidationResult` は warning / error を構造化して返すための型とする。

設計方針:

* warning/errorを構造化して返す。
* CLIでもtestでも扱いやすくする。
* `code` は安定した文字列にする。
* `severity` は `warning` / `error` とする。
* `field` は対象項目名またはファイル名とする。
* `message` はHuman PM向け説明とする。

## 15. 主要関数構成案

主要関数候補は以下である。

```python
def load_text_from_path(path: Path) -> str:
    ...

def validate_input_build_request(request: InputBuildRequest) -> ValidationResult:
    ...

def build_executor_metadata(request: InputBuildRequest) -> str:
    ...

def build_executor_run_markdown(request: InputBuildRequest) -> str:
    ...

def build_git_diff_patch(request: InputBuildRequest) -> str:
    ...

def build_test_result_text(request: InputBuildRequest) -> str:
    ...

def build_human_approval_note(request: InputBuildRequest) -> str:
    ...

def build_policy_check_note(request: InputBuildRequest) -> str:
    ...

def check_forbidden_content(file_name: str, text: str) -> ValidationResult:
    ...

def validate_generated_inputs(output_dir: Path) -> ValidationResult:
    ...

def write_input_files(request: InputBuildRequest) -> InputBuildResult:
    ...

def build_external_executor_inputs(request: InputBuildRequest) -> InputBuildResult:
    ...
```

補足方針:

* `build_external_executor_inputs` を上位関数とする。
* CLIは将来この上位関数を呼ぶ。
* converterは呼ばない。

## 16. build_executor_metadata の設計

`build_executor_metadata` は JSON文字列を返す関数とする。

含める候補:

* `run_id`
* `executor_name`
* `task_title`
* `created_at`
* `source_type`
* `source_prompt_reference`
* `external_api_called: false`
* `llm_called_by_governance_layer: false`

設計方針:

* 不明値は `unknown` または null とする。
* raw prompt / secret は含めない。
* JSONは安定したindentで出力する。
* 初期実装では必要最小フィールドでよい。

## 17. build_executor_run_markdown の設計

`build_executor_run_markdown` は Cline完了報告を Human PM確認用markdown に整形する関数とする。

セクション例:

* 概要
* Executor
* Task
* 実施内容
* 変更ファイル
* テスト結果
* 未実施事項
* Human PM確認欄

設計方針:

* Clineの主張を事実確定扱いしない注意書きを入れる。
* raw prompt / raw response は保存しない。
* `executor_report` はそのまま全文埋め込みではなく、必要に応じて見出し付きで安全に配置する。

## 18. build_git_diff_patch の設計

`build_git_diff_patch` は `diff_text` または `diff_path` から内容を取得して文字列を返す関数とする。

設計方針:

* `diff_text` または `diff_path` から内容を取得する。
* 自動でgitコマンドを実行しない初期方針も検討する。
* diffが空ならwarningまたはerror候補とする。
* `.tmp/` 混入をwarning / error候補にする。
* forbidden files混入をerror候補にする。
* diffを捏造しない。

## 19. build_test_result_text の設計

`build_test_result_text` は `test_result_text` または `test_result_path` から内容を取得して文字列を返す関数とする。

設計方針:

* `test_result_text` または `test_result_path` から内容を取得する。
* 自動でpytestを実行しない初期方針も検討する。
* 未実行なら `not_run` と明記する。
* `passed`, `failed`, `skipped` を読み取れる可能性を考慮する。
* 失敗結果でも保存は可能だがHuman PM確認必須とする。
* テスト結果を捏造しない。

## 20. build_human_approval_note の設計

`build_human_approval_note` は未承認テンプレートを生成する関数とする。

設計方針:

* 未承認テンプレートを生成する。
* `approval_status: not_requested` を基本にする。
* `approved` は自動で出さない。
* QA pass / policy pass / decision ok と正式承認を混同しない注意書きを入れる。
* Human PM記入欄を用意する。

## 21. build_policy_check_note の設計

`build_policy_check_note` は checklist draft を生成する関数とする。

設計方針:

* checklist draftを生成する。
* secret / raw prompt / `.env` / 実API / 本番操作 / commit push merge PR などの確認欄を含める。
* `policy_decision: unknown` または `requires_human_review` など安全側の初期値にする。
* `pass` を自動確定しない。
* Human PM確認欄を含める。

## 22. validate_input_build_request の設計

`validate_input_build_request` は build開始前の入力を検証する。

validation例:

* `run_id` が空でない
* `executor_name` が空でない
* `task_title` が空でない
* `executor_report` が空でない
* `output_dir` が指定されている
* `diff_text` と `diff_path` の扱いが矛盾していない
* `test_result_text` と `test_result_path` の扱いが矛盾していない
* pathが存在する
* output_dirが危険な場所ではない
* raw prompt / secretらしきkeyが含まれていない

## 23. validate_generated_inputs の設計

`validate_generated_inputs` は生成後の6ファイルを検証する。

validation例:

* 6ファイルが存在する
* `executor_metadata.json` がJSONとして読める
* `git_diff.patch` が空でないか
* `.tmp/` がdiffに混入していないか
* forbidden filesがdiffに含まれていないか
* `test_result.txt` が空でないか
* `human_approval_note.md` が自動approvedになっていないか
* `policy_check_note.md` が自動passになっていないか
* raw prompt / raw response / system prompt / secret / token / `.env` が含まれていないか

## 24. warning / error 方針

error候補:

* 必須入力欠落
* path不存在
* JSON生成不能
* secret / token / `.env` 検出
* raw prompt / system prompt 検出
* forbidden files混入
* `approval_status: approved` 自動生成
* policy pass自動生成

warning候補:

* diffが空
* test_resultがnot_run
* pytest失敗
* executor_reportが短すぎる
* metadataにunknownがある
* Human PM note未記入
* policy checklist未確認
* output_dirが `.tmp/` ではない

基本方針として、errorは生成停止または是正必須、warningはHuman PM確認必須の状態とする。

## 25. forbidden content check 方針

検出候補は以下とする。

* `raw_prompt`
* `raw_response`
* `system_prompt`
* `api_key`
* `access_token`
* `refresh_token`
* `secret`
* `password`
* `.env`
* `OPENAI_API_KEY`
* `AZURE_OPENAI_API_KEY`

方針:

* key名検出をまず実装候補にする。
* 値の中身を深追いしすぎない。
* false positiveはwarning / PM確認でもよい。
* 明確なsecret keyはerrorにする。
* 実装時は既存のnext_prompt_generatorのforbidden key思想と整合させる。

## 26. CLI設計案

将来CLI案は以下である。

```powershell
python -m governance.external_executor_input_builder --run-id RUN-XXX --executor-name Cline --task-title "Sprint 13 Task 3" --executor-report path\to\executor_report.md --diff changes.diff --test-result test_result.txt --output-dir .tmp\external_executor_input_builder\RUN-XXX
```

初期CLI方針:

* Task 3ではCLIはまだ実装しない可能性が高い。
* 実装する場合も最小引数に限定する。
* converter実行はしない。
* Cline自動投入はしない。
* output-dirは明示指定。
* `.tmp/` を基本とする。

## 27. Task 3で実装する最小範囲

Task 3候補としては以下を想定する。

* `governance/external_executor_input_builder.py` を新規作成
* dataclass最小定義
* `build_executor_metadata`
* `build_executor_run_markdown`
* `build_human_approval_note`
* `build_policy_check_note`
* `build_git_diff_patch`
* `build_test_result_text`
* `build_external_executor_inputs`
* 最小validation
* tests追加

ただし、Task 3でCLIまで入れるかは慎重に判断し、最初は関数実装＋testsでもよい。

## 28. Task 3で実装しない範囲

Task 3で実装しない範囲は以下とする。

* CLI本格実装
* `--run-dir`
* `--overwrite`
* converter自動実行
* schema追加
* 実run配下への保存
* Cline完了報告の自動取得
* gitコマンド自動実行
* pytest自動実行
* Formal Approval自動化
* policy pass自動化
* 実API / LLM呼び出し

## 29. test方針

新規テスト候補:

```text
tests/test_external_executor_input_builder.py
```

テスト観点:

* 6ファイルを生成できる
* `human_approval_note.md` が自動approvedにならない
* `policy_check_note.md` が自動passにならない
* forbidden keyを検出できる
* `.tmp/` 混入diffをwarning / errorにできる
* missing required fieldをerrorにできる
* output_dirにファイルを書ける
* existing file上書きを防ぐ、またはTask 3では未対応として明記する
* converterは呼ばない
* 実API / LLM呼び出しをしない

## 30. sample run方針

sample run方針は以下である。

* 初期sample runは `.tmp/external_executor_input_builder/<RUN_ID>/` に出力する。
* 既存run配下は汚さない。
* sample run後にconverterへ渡せるかを別Taskで確認する。
* `.tmp/` はcommitしない。
* sample用の小さなfixtureを将来検討する。

## 31. converterとの接続方針

接続方針は以下である。

* input builderはconverterの前段
* converterの仕様は変更しない
* input builderが生成した6ファイルをconverterへ渡す
* converter実行は別ステップ
* 接続確認はTask 4またはTask 5で行う
* 既存の `examples/external_executor/minimal_cline_run/` との互換性を意識する

## 32. Human PM確認ポイント

Human PM確認ポイントは以下とする。

- [ ] Cline完了報告が正しい
- [ ] 変更ファイル一覧が妥当
- [ ] diffが最新
- [ ] diffに対象外ファイルが混入していない
- [ ] test_resultが最新
- [ ] test_resultの失敗有無を確認した
- [ ] human_approval_note.md が自動承認になっていない
- [ ] policy_check_note.md が自動passになっていない
- [ ] raw prompt / raw response / system prompt / secret / token / `.env` が含まれていない
- [ ] converterへ渡してよい

## 33. Phase 3への接続

Phase 3への接続は以下である。

* input builderは人間PM補助型AIチームの前処理を支える。
* PM補助AIが入力draft作成を支援できる。
* QA AIがtest_result解釈を支援できる。
* Policy AIがpolicy_check_note確認を支援できる。
* Summary AIがexecutor_run.md整理を支援できる。
* ただしHuman PMが最終確認する。

## 34. 残課題

残課題は以下である。

* 既存converter入力構成との最終整合
* `.tmp/` と `runs/` の保存方針
* CLIをいつ追加するか
* 上書きポリシー
* diff/test_resultのpath入力とtext入力の優先順位
* forbidden file一覧の定義
* warning/errorの厳格度
* 実run sampleでの検証
* 複数Executor対応

## 35. 完了判定

```text
Sprint 13 Task 2では、External Executor入力6ファイル作成支援utilityの詳細設計を整理した。
これにより、Task 3で最小実装へ進む前提が整った。
```
