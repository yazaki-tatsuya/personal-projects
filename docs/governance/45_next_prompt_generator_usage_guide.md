# Next Prompt Generator Usage Guide

## 1. この文書の目的

* `governance.next_prompt_generator` のCLI利用手順を整理する。
* `review_result.json` から `next_cline_prompt_draft.md` を作る方法を説明する。
* 生成物をHuman PMが確認してからClineへ貼る流れを整理する。
* 今回は usage guide であり、実装変更ではない。

## 2. next prompt generator の位置づけ

* Human PM確認前のdraft生成支援である。
* Clineへ自動投入するものではない。
* Formal Approvalではない。
* Human PM判断の代替ではない。
* `review_result.json` を次Cline指示文へつなげる補助機能である。
* 生成支援はHuman PM判断の代替ではない。
* 生成物はCline投入前のdraftである。
* Human PMが確認・必要なら編集してからClineへ貼る。
* `decision = ok` は正式承認ではない。
* `approval_status = approved` を自動付与しない。

## 3. 利用前提

* 確定版 `review_result.json` が存在すること。
* `review_result.decision` が `ok` / `needs_fix` / `stop` のいずれかであること。
* `decision` と `next_action` が整合していること。
* `next_prompt_inputs` が含まれていること。
* Python環境で `python -m governance.next_prompt_generator` を実行できること。
* 生成先はまず `.tmp/` 配下にすること。

## 4. 入力ファイル

入力は以下である。

```text
review_result.json
```

* Human PMレビュー後の確定版を使う。
* `review_result_template.md` ではない。
* `review_result.md` ではなく、初期CLIでは `review_result.json` を使う。
* `approval.json` ではない。

## 5. 出力ファイル

出力は以下である。

```text
next_cline_prompt_draft.md
```

* draftであり、そのまま承認済み指示ではない。
* Human PM確認後に必要なら編集してClineへ貼る。
* `next_cline_prompt.md` とは区別する。
* 初期運用では `.tmp/` 配下に出力する。

## 6. 基本コマンド

PowerShell例:

```powershell
python -m governance.next_prompt_generator --review-result runs/external_executor/RUN-S11-T1-TASK11-CLI-REHEARSAL/review/review_result.json --output .tmp/next_prompt_generator/RUN-S11-T1-TASK11-CLI-REHEARSAL/next_cline_prompt_draft.md
```

`.venv` を使う場合の例:

```powershell
.venv\Scripts\python.exe -m governance.next_prompt_generator --review-result runs/external_executor/RUN-S11-T1-TASK11-CLI-REHEARSAL/review/review_result.json --output .tmp/next_prompt_generator/RUN-S11-T1-TASK11-CLI-REHEARSAL/next_cline_prompt_draft.md
```

補足:

* CLI引数は `--review-result` と `--output` の2つである。
* 成功時は終了コード `0`。
* 失敗時は終了コード `1`。
* warning がある場合でも、error がなければdraftが生成されることがある。

## 7. 実用手順

1. 前TaskのGovernance出力とchanges.diffを確認する
2. Human PMがreview_result.jsonを確定する
3. next prompt generatorを実行し、.tmp配下にdraftを生成する
4. 生成されたnext_cline_prompt_draft.mdを開く
5. Human PM確認欄を確認する
6. allowed_files / forbidden_files / required_checks を確認する
7. 安全境界を確認する
8. 必要に応じてdraftを編集する
9. 問題なければClineへ貼る
10. Cline完了後、再びGovernance出力化する

## 8. sample run 手順

Task 10で使用したsample runの例として、以下の `review_result.json` を入力にできる。

```text
runs/external_executor/RUN-S11-T1-TASK11-CLI-REHEARSAL/review/review_result.json
```

手順例:

1. sample run の `review_result.json` が確定版であることを確認する。
2. 次のコマンドで `.tmp/` 配下へ draft を生成する。

   ```powershell
   python -m governance.next_prompt_generator --review-result runs/external_executor/RUN-S11-T1-TASK11-CLI-REHEARSAL/review/review_result.json --output .tmp/next_prompt_generator/RUN-S11-T1-TASK11-CLI-REHEARSAL/next_cline_prompt_draft.md
   ```

3. 生成された `.tmp/next_prompt_generator/RUN-S11-T1-TASK11-CLI-REHEARSAL/next_cline_prompt_draft.md` を開いて確認する。
4. Human PMが必要なら修正してからClineへ貼る。

補足:

* sample runは `.tmp/` へ出力する。
* `.tmp/` はcommit対象にしない。
* 実run配下にはまだ保存しない。
* 生成後は必要に応じて削除してよい。

## 9. 生成物の確認観点

以下を確認する。

* `# Next Cline Prompt Draft` があるか。
* `## Human PM確認` があるか。
* `## 安全境界` があるか。
* `decision` と内容が一致しているか。
* `allowed_files` が広すぎないか。
* `forbidden_files` が消えていないか。
* `required_checks` が弱くなっていないか。
* `approval_status = approved` を意味する表現がないか。
* `stop` なのに Patch Task 化されていないか。
* `needs_fix` なのに次Task化されていないか。

## 10. Human PM確認欄の扱い

* Human PM確認欄は削除しない。
* この確認欄は正式承認ではない。
* Cline投入前の最終確認欄である。
* 自動生成された内容をHuman PMが確認・編集する。
* チェックが完了してからClineへ貼る。

## 11. decision別の確認ポイント

| decision    | 確認ポイント                                      |
| ----------- | ------------------------------------------- |
| `ok`        | 次Taskとして妥当か、変更対象が広すぎないか                     |
| `needs_fix` | Patch Taskになっているか、追加実装を禁止しているか              |
| `stop`      | Investigation Taskになっているか、実装変更・自動修正を禁止しているか |

* `ok` は正式承認ではない。
* `needs_fix` は次Taskではない。
* `stop` はPatch Taskではない。

## 12. warning が出た場合

* warning があってもdraftは生成される場合がある。
* warningはHuman PMが必ず確認する。
* 例:
  * `allowed_files` が空
  * `forbidden_files` が空
  * `required_checks` が空
  * `ok` で `next_task_candidate` が null
  * `stop` で `allowed_files` が指定されている
* warning がある場合はClineへ貼る前に補正・追記する。

## 13. error が出た場合

* error がある場合、draftは生成されない。
* 例:
  * JSONが読めない
  * 必須フィールドがない
  * decisionが未知
  * next_actionが未知
  * decision / next_action が不整合
  * forbidden key が含まれる
* error時は `review_result.json` を見直す。
* errorを無視してClineへ貼らない。

## 14. .tmp 出力の扱い

* `.tmp/` は確認用の一時出力先。
* commit対象にしない。
* `changes.diff` に含めない。
* 必要に応じて削除してよい。
* 実run配下保存を始めるかどうかは次Task以降で判断する。

## 15. 実run配下に保存しない理由

* 初期段階ではdraftの品質確認が必要。
* draftはHuman PM確認前であり、確定成果物ではない。
* run artifactとして保存するには保存条件・命名・上書き方針が必要。
* その判断は次Task以降で行う。

## 16. Clineへ貼る前の最終確認

- [ ] `review_result.json` は確定版である
- [ ] draft の decision と review_result の decision が一致している
- [ ] Human PM確認欄を確認した
- [ ] allowed_files が妥当である
- [ ] forbidden_files が維持されている
- [ ] required_checks が弱くなっていない
- [ ] 安全境界が維持されている
- [ ] `approval_status = approved` を意味する表現がない
- [ ] `needs_fix` を次Task化していない
- [ ] `stop` をPatch Task化していない
- [ ] Clineへ貼る前に必要な編集を行った

## 17. やってよいこと

* `.tmp/` にdraftを生成する。
* draftをHuman PMが確認する。
* draftをHuman PMが編集する。
* 確認後にClineへ貼る。
* `.tmp/` を削除する。
* warningを見て `review_result.json` またはdraftを見直す。

## 18. やってはいけないこと

* draftを正式承認として扱う。
* draftを無確認でClineへ貼る。
* `approval_status = approved` を付与したものとして扱う。
* `.tmp/` をcommitする。
* `.tmp/` をchanges.diffに含める。
* 実run配下へ勝手に保存する。
* `needs_fix` を次Task化する。
* `stop` をPatch Task化する。
* commit / push / merge / PR作成。
* Azure / SaaS / DB / 本番操作。
* 実API / LLM呼び出し。

## 19. トラブルシューティング

* `ModuleNotFoundError` が出る場合
  * repo root で実行しているか確認する。
  * `.venv\Scripts\python.exe -m ...` を使う。
* `review_result.json` が見つからない場合
  * pathを確認する。
* `decision_next_action_mismatch` が出る場合
  * `decision` と `next_action` の組み合わせを確認する。
  * 対応は `ok -> proceed_to_next_task`、`needs_fix -> create_patch_task`、`stop -> stop_and_investigate` である。
* `missing_required_field` が出る場合
  * schemaまたは `review_result.json` を確認する。
* `forbidden_key_detected` が出る場合
  * raw prompt / secret / token 系のkeyを削除する。
* output directory がない場合
  * 現行実装では出力先の親ディレクトリはCLIが作成する。
  * それでも失敗する場合は、指定pathの誤り、権限、または無効な出力先がないか確認する。

## 20. 今回の対象外

* CLI機能追加
* `--run-dir`
* `--overwrite`
* `--strict`
* `--dry-run`
* converter統合
* schema変更
* tests変更
* 実run配下への自動保存
* usage guide以外の実装変更

## 21. 次Taskへの接続

次Task候補:

```text
Sprint 12 Task 12: 実run手順への組込み判断
```

目的:

* `.tmp/` 出力で確認した draft を、どの条件で run artifact として保存するか判断する。
* `next_cline_prompt_draft.md` と `next_cline_prompt.md` の役割を整理する。
* Human PM確認後の保存場所・命名・上書き方針を決める。
* Phase 2後半を完了扱いにできるか判断する。

## 22. 完了判定

Sprint 12 Task 11では、next prompt generator のCLI利用手順を文書化した。
これにより、review_result.json から .tmp 配下へ next_cline_prompt_draft.md を生成し、Human PMが確認してからClineへ貼る運用手順が整理された。
