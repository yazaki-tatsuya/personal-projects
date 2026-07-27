# Workato Recipe AI Foundation Harness Contract

## Harnessの目的

Workato recipeの新規作成と限定的なPUT更新について、スクリプトの実行順、ローカル専用の入力・出力、安全境界を固定する契約です。AI/Cline、人、スクリプトのいずれが作業しても、通信前検証と安全側停止が崩れないことを目的とします。

## 構成要素

| 構成要素 | 契約上の役割 |
|---|---|
| `scripts/_common.ps1` | Gitルート・設定・出力先の解決、JSON処理、API呼出し、PUT先制限などの共通処理 |
| `scripts/00_git_safety_check.ps1` | Git対象パスを許可リストと禁止規則で検査し、ローカル成果物や機密情報の混入を防止 |
| `scripts/workato-ai.ps1` | 利用者向けの共通CLI入口。状態確認と、既存Harnessへの安全な委譲だけを行う薄いラッパー |
| `scripts/01`〜`06` | 認証確認、配置先確認、検証領域準備、seed取得、検証用レシピ新規作成、generated codeの差分・validation・新規作成 |
| `scripts/07`〜`08` | PUT用の最小差分生成・validationと、停止中の検証用レシピへのガード付きPUT更新 |
| `.workato-local/.env` | Git管理外のローカル設定。内容は公開文書・ログ・会話へ出さない |
| `.workato-local/outputs` | Git管理外の入力、差分、validation、API実行成果物の隔離先 |
| `app/review_app.py` | ローカル成果物を安全に要約するread-only human review layer。API通信や変更操作を行わない |

## 入力

| 入力 | 用途 | 取扱い |
|---|---|---|
| `.workato-local/.env` | Harnessが必要とするローカル設定 | 内容を表示・Git登録しない |
| `generated_code.json` | seedを基にAIまたは人が最小変更した新規作成用code | ローカル専用。差分とvalidationを必須とする |
| `update_code.json` | 07がvalidation PASS時だけ生成するPUT用code | 手編集や別経路での置換を前提にしない |
| `.workato-local/change_profile.json` | 変更目的、単一input path、前後値、ユーザー価値、rollback値 | ローカル専用。ID、token、接続情報を含めない |
| validation md | generated codeまたはupdate codeの投入可否 | 明示的なPASSがない場合は通信しない |

実行成果物は既定で `.workato-local/outputs`、変更profileは `.workato-local` 直下に置き、Git管理対象へ移動しません。

## ユーザー向けCLI入口

- `scripts/workato-ai.ps1` を通常利用者向けの唯一の入口とします。01〜08の直接実行は初期セットアップまたはトラブルシュート用です。
- 利用者は原則として `scripts/workato-ai.ps1` から主要操作を実行します。
- `status` はローカル設定・成果物の存在だけを確認し、内容の表示やAPI通信を行いません。
- `prepare-basic` はローカルprofileを読み、単一mappingの差分生成・validationを既存の07へ委譲し、API通信を行いません。
- `apply-basic` は通信を伴うことを明示して確認した後、既存の08へ委譲します。対象判定、validation、停止状態、PUT先などの安全ガードは08を唯一の実装元として維持します。
- prepare後の人間レビューはStreamlit画面を主導線とします。機械判定の正本は既存validationであり、UIは判定を再実装・上書きしません。
- 既存01〜08は削除せず、詳細手順と `internal building blocks` として維持します。共通CLIは安全ロジックを複製・迂回しません。

## 出力

| 出力 | 内容 |
|---|---|
| `seed_recipe_detail.json` | 読み取り対象の詳細を保存するローカル成果物 |
| `seed_code.json` | 新規作成・差分比較の基準となるcode |
| `generated_recipe_created.json` | generated codeによる新規作成結果。08の対象決定元 |
| `update_target_before.json` | PUT前の対象状態とガード確認用詳細 |
| `update_recipe_result.json` | PUT実行結果 |
| `update_target_after.json` | PUT後の確認用詳細 |

上記のほか、差分md、validation md、config、新規作成結果など、Harnessが生成する実行成果物はすべてローカル専用です。

Streamlitはこれらをローカルから読み取るだけです。API通信は行わず、PUT / POST / DELETE / PATCH、start / stop / force_run / reset_triggerを実行するUIを提供しません。安全にマスクできない詳細成果物は内容を表示せず、存在状態だけを示します。

## Git管理対象と非対象

### Git管理対象

- `scripts/` の汎用Harnessと安全チェック。
- `README.md`、`docs/` の公開可能な説明・テンプレート。
- `skills/` のAI/Cline向け安全規約。

### Git管理対象外

- `.workato-local/` 全体と `.env`。
- recipe code/config、API実行成果物、差分・validationの実体。
- `docs/poc_result.md` と個別PoC結果。
- 認証値、接続情報、環境固有識別子、本番レシピを特定できる情報。

## API許可範囲

- 01〜08に実装済みの、認証確認、プロジェクト確認、検証用フォルダ新規作成、recipe読み取り、検証用recipe新規作成、限定PUTだけを対象とします。
- PUTは `/api/recipes/{正の数値ID}` に限定します。
- PUT対象は06の作成結果から一意に決定でき、検証用prefixに一致し、`running=false` で、validationがPASSのものだけです。
- PUT bodyは検証済みcodeだけに限定し、`name` / `folder_id` / `config` / `description` を送信しません。
- API通信は人の明示許可がある作業でのみ行います。

## 禁止操作

- start / stop / delete / force_run / reset_trigger。
- 本番レシピを対象とする読み替え、更新、retry。
- 手入力ID、環境設定、別成果物によるPUT対象の差替え。
- validationの迂回・改変、prefixやrunningガードの無効化。
- APIレスポンス、recipe実体、ローカル設定、個別PoC結果のGit登録・転載。
- 無断のAPI通信、stage、commit、push。

## 単一mapping変更profile

- 許可pathは `$.block[n].input.field` 形式の既存input 1項目だけです。
- profileは変更目的、期待する変更前値、変更後値、ユーザー価値、rollback値を必須とします。
- prepareは変更対象を元値へ戻したcodeが基準codeと完全一致することを確認し、trigger、step数・順序・識別子、provider、許可外input、output schema、connection、外部request先、認証関連の差分を拒否します。
- applyはGETした現在codeがprepare基準と一致することをPUT前に確認し、PUT後は停止状態、指定mapping、name / folder_id / config、全構造の不変性を再検証します。

## 失敗時の原則

1. 不明値、欠損、形式不一致、ガード不成立では安全側に停止します。
2. 対象が稼働中でもstopせず中止します。
3. retry時に対象を本番や別レシピへ向けません。
4. 成果物は削除・上書きせず退避し、人が状態を確認してから再開します。
5. エラーを理由に実行順やvalidationを飛ばしません。

## 今後拡張するときのルール

1. まずfixtureや公開可能なダミーデータで通信なし検証を追加します。
2. 新しい変更種別・API操作・出力ごとに安全チェックと停止条件を追加します。
3. 実行順、構成、到達点、安全ガードが変わる場合は `docs/local_overview.html` を更新します。
4. Phase、成功条件、優先順位が変わる場合は原本 `docs/backlog.md` を更新します。
5. SkillとHarness契約を先にレビューし、安全境界が合意されるまでAPI通信を行いません。
6. Phaseごとのapplyスクリプトは増やさず、変更内容はprepareで差分とvalidationを生成し、適用は共通applyへ集約します。
7. 新しいCLIコマンドを追加する前に、既存Harnessと共通入口の拡張で実現できるかを確認し、利用者が覚えるコマンド数を抑えます。
