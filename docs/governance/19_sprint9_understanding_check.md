# Sprint 9 Understanding Check: Governance Layerとして何ができるようになったか

## 1. 一言でいうと

Sprint 9では、Cline等の既存AI開発ツールの実行結果を、直接信頼するのではなく、Governance Layer上で説明・証跡・QA・監査に載せる最小ルートを作った。

```text
作ったもの:
外部Executor結果をGovernance Layerに載せる入口

作っていないもの:
外部Executorそのもの、またはAIが自律的に開発を完了する仕組み
```

つまりSprint 9の到達点は、「外部Executorを作れた」ではなく、「外部Executorの結果をGovernance Layerの見方に載せ替え、人間が判断できる形へ整理する入口を作れた」という点にある。

## 2. Sprint 9で作った流れ

Sprint 9では、以下の流れを最小PoCとして閉じた。

1. 外部Executor入力サンプルを作る
2. 人間がGovernance出力へ手動正規化する
3. 入力から出力への写像方針を整理する
4. converterでGovernance出力を自動生成する
5. pytestでサンプル・converter・意味的整合性を確認する

重要なのは、いきなり実連携やAPI接続へ進んだのではなく、まず安全なローカルファイルを起点に、期待するGovernance出力の意味を固定してからconverterを作ったことです。

## 3. 1枚図: External Executor Import PoC

```mermaid
flowchart LR
    A[External Executor\n例: Cline] --> B[Safe Input Files\nexecutor_metadata / run summary / diff / test result / approval note / policy note]

    B --> C[Governance Converter\nlocal file-based converter]

    C --> D[Runtime\n実行文脈]
    C --> E[Evidence\n根拠・参照]
    C --> F[Audit Event\n時系列イベント]
    C --> G[AI Artifact\n成果物参照]
    C --> H[QA Result\n品質確認]
    C --> I[Human Summary\n人間PM向け説明]

    D --> J[Governance Layer\n説明・証跡・QA・監査]
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J

    J --> K[Human Decision\n次へ進めるか判断]
```

- External Executorの成功表示は、そのまま承認ではない
- Governance Converterは外部接続しない
- Runtime / Evidence / Audit / QA / Human Summary に分解することで、人間が判断しやすくなる

## 4. Governance Layerが受け取れるようになったもの

Governance Layerは、外部Executorから直接APIで受け取るのではなく、まず以下の安全なファイルを受け取れるようになった。

- `executor_metadata.json`

  - 実行主体、run_id、時刻、外部操作禁止に関するflagなど、実行の前提情報を表す。

- `executor_run.md`

  - 外部Executorが何を行ったかを、人間が読める安全な要約として表す。

- `git_diff.patch`

  - 実装変更の差分を表す。

- `test_result.txt`

  - pytest等の品質確認結果を表す。

- `human_approval_note.md`

  - 人間PMがどこまで確認し、どう判断したかのメモを表す。

- `policy_check_note.md`

  - 禁止操作未実施など、統制観点の確認内容を表す。

ここでのポイントは、raw prompt / raw response / secret / token / `.env` 内容のような危険な情報をそのまま受け取るのではなく、Governance Layerで説明に使える最小材料だけを扱う点にある。

## 5. Governance Layerが出せるようになったもの

converterにより、以下のGovernance出力を生成できるようになった。

- `runtime.json`

  - 実行主体、実行時刻、run_id、制約条件など、実行文脈を表す。

- `evidence.json`

  - どの入力ファイルや記述を根拠として参照したかを表す。

- `audit_event.jsonl`

  - 実行から確認までのイベントを時系列で表す。

- `ai_artifact.json`

  - 変更差分や成果物参照など、AI実行で生じた成果物を表す。

- `qa_result.json`

  - テスト結果やQA上の見方を、外部Executor成功とは別に表す。

- `human_summary.md`

  - 人間PMが短時間で状況を理解できる説明文を表す。

これにより、外部Executorの結果を「成功した/失敗した」の1つの見方に閉じず、説明・証跡・監査・QA・人間判断へ分けて扱えるようになった。

## 6. 何をまだやっていないか

Sprint 9では、以下はまだやっていない。

- Cline実ログの直接取得
- Claude Code / Cursor / Codex / GitHub Copilot 連携
- 外部Executor API連携
- 実Git操作
- 実PR作成
- Azure / SaaS / DB / 本番操作
- 実API呼び出し
- LLM呼び出し
- workflow統合
- `policy_decision.json` / `approval.json` の自動生成
- schema完全validation
- `jsonschema` 導入
- 実プロジェクト適用

つまりSprint 9は、実運用統合や本番接続の段階ではなく、外部Executor結果をGovernance Layerに載せる file-based PoC を成立させた段階である。

## 7. Sprint 10で優先度を決めるための見方

Sprint 10の候補は、以下のように見ると判断しやすい。

| 候補 | 目的 | 優先度の考え方 |
| --- | --- | --- |
| Policy Decision / Approval追加 | Governance Layerらしさを強める | 統制価値を高めたいなら優先 |
| schema validation強化 | 出力の信頼性を高める | 品質保証を固めたいなら優先 |
| 実Clineログ取り込み | 実運用に近づける | PoCを現実に寄せたいなら優先 |
| CLI化 | 使いやすくする | 手元で繰り返し実行したいなら優先 |
| secret/raw prompt検査強化 | 安全性を高める | セキュリティ観点を強めたいなら優先 |
| 理解用PowerPoint化 | 人間の理解を助ける | 説明・共有を優先するなら候補 |

Sprint 10では、いきなり全部やるのではなく、
「統制価値を高めるか」「実運用に近づけるか」「理解・説明を強めるか」のどれを優先するかで選ぶのがよい。

## 8. 理解確認チェック

- [ ] Sprint 9で作ったのは「外部Executorそのもの」ではなく「外部Executor結果をGovernance Layerに載せる入口」だと説明できる
- [ ] External Executorの成功表示と、人間承認・Policy許可・QA合格は別物だと説明できる
- [ ] 入力6ファイルと出力6ファイルの対応を説明できる
- [ ] converterは外部接続せず、ローカルファイルベースで動くと説明できる
- [ ] pytestで何を保証しているか説明できる
- [ ] Sprint 10候補のうち、どれを優先すべきか会話できる
