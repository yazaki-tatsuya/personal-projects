# Phase 1 MVP Definition and Roadmap

## 1. この文書の目的

- PoCの成果物がSprint 9からSprint 10にかけて積み上がってきたため、AI Development Governance Layer PoCをPhase 1 MVPまでどう持っていくかの見通しを整理する。
- 実用化に近づくタイミングを明確にし、As-Isの手作業中心の状態から、どの時点で脱却し始めたと言えるかを定義する。
- 次に何を優先し、何を深追いしないかを明確にする。
- 将来的な自律型エージェントチーム構想に向けて、今どの段階にいるか、どの段階で接続するかを整理する。

## 2. 現時点の到達点

- 外部Executor入力サンプルを定義済みである。
- Governance出力8ファイルを定義済みである。
- converterで8ファイルのGovernance出力を生成可能である。
- QA / Policy / Approval を分離済みである。
- Policy pass / QA pass / External Executor completed を Human Approval と同一視しない設計を実装済みである。
- pytestでサンプル・converter・semantic consistencyを確認可能である。
- 全体pytestは `172 passed` である。
- schema validation設計まで整理済みである。

ここまでで、外部AI開発ツールの結果を安全な最小入力として受け取り、Governance Layerの責務に沿って再配置するPoCとしては、かなり土台が揃ってきた。一方で、まだ「実開発で繰り返し使える最小運用」としては未完成であり、Phase 1 MVPではその差分を埋めることが主眼になる。

## 3. Phase 1 MVPの定義

Phase 1 MVPとは、以下の状態を指す。

```text
Cline等の外部AI開発ツールの実行結果を、
手元の決まった手順でGovernance Layerに取り込み、
QA / Policy / Approval / Audit / Human Summaryとして確認し、
次の開発判断や次のAI指示文作成に使える状態
```

この定義で重要なのは、Phase 1 MVPが「自律開発」そのものではなく、「人間PMが判断可能な形で外部AI実行結果を再利用できること」を目標にしている点である。

また、Phase 1 MVPは以下ではないことを明記する。

- 完全自律型エージェントチーム
- 複数AIが自動で要件・設計・実装・QA・レビューを完結する状態
- 実API連携済みの外部Executor基盤
- Workato / MCP / SaaS連携済みの状態
- 本番利用可能な承認ワークフロー

つまりPhase 1 MVPは、将来の大きな構想を一気に実現する段階ではなく、外部AI開発ツールの結果をGovernance Layer上の判断材料へ変換し、人間PMの次判断に接続できる最小運用段階である。

## 4. Phase 1 MVPの完了条件

| 項目 | 完了条件 |
| --- | --- |
| 入力 | 実際のCline作業結果を最小入力フォーマットに置ける |
| 変換 | converterで8ファイルのGovernance出力を生成できる |
| 品質 | pytestでサンプル・converter・semantic consistencyがgreen |
| 判断 | `human_summary.md`, `policy_decision.json`, `approval.json` を見て次アクションを判断できる |
| 運用 | Cline作業後に何を保存し、何を実行し、何を見るかが手順化されている |
| 安全 | raw prompt / raw response / secret / token / `.env` を保存しない |
| 再利用 | 生成されたGovernance出力を次のレビューやCline指示文作成に使える |

完了判定の本質は、「ファイルが生成できること」だけではない。人間PMがその出力を見て、次にレビューへ進むか、修正指示に戻すか、次のCline指示文へつなぐかを判断できる運用状態まで含めて完了とみなす。

## 5. As-Isから脱却し始めるタイミング

As-Isから脱却し始めるのは、以下ができたタイミングである。

```text
実際のCline作業結果をGovernance Layerに取り込み、
human_summary / policy_decision / approval / audit_event を見て、
次のレビュー判断や次のCline指示文に使える状態
```

具体的には、Sprint 11前半で以下ができれば、実用化に近づく。

- 実Cline作業結果の取り込みリハーサル
- converter実行手順
- Governance出力レビュー手順
- 次Cline指示文への反映手順

逆に言えば、PoCとして8ファイルが出せるだけでは、まだAs-Isからの脱却とは言い切れない。実際の作業結果を取り込み、出力を見て次アクションに使える運用導線ができて初めて、「手作業の断片」から「再利用可能な判断支援」へ移行し始めたと言える。

## 6. Phase 1 MVPまでに必要な残タスク

Phase 1 MVPまでに必要な残タスクは、以下の通りである。

- 最小schemaファイル案の作成
- schema validationテストの追加
- converter実行手順またはCLI化
- 実Cline作業結果の取り込みリハーサル
- Governance出力レビュー手順の作成
- 次Cline指示文作成への接続
- Phase 1 MVP運用手順書
- Phase 1 MVP完了サマリ

この並びは、単なる技術課題一覧ではなく、Phase 1 MVPへ向けた導線を意識している。前半は出力構造と利用導線を固めるタスクであり、後半は実運用に近づけるタスクである。

## 7. Sprint 10 / Sprint 11ロードマップ案

| Task | 内容 | 目的 |
| --- | --- | --- |
| Sprint 10 Task 8 | Phase 1 MVP定義とロードマップ整理 | 見通しと優先順位を固定 |
| Sprint 10 Task 9 | 最小schemaファイル案作成 | 8出力の構造品質を固定 |
| Sprint 10 Task 10 | schema validationテスト追加 | サンプルと生成出力の構造検証を追加 |
| Sprint 10 Task 11 | converter実行手順またはCLI化方針整理 | 実利用導線を作る |
| Sprint 11 Task 1 | 実Cline作業結果の取り込みリハーサル | 実開発への接続を開始 |
| Sprint 11 Task 2 | Governance出力レビュー手順作成 | 人間PMが使う判断手順を作る |
| Sprint 11 Task 3 | 次Cline指示文作成への接続 | Governance出力を次アクションに使う |
| Sprint 11 Task 4 | Phase 1 MVP運用手順書 | 継続利用可能にする |
| Sprint 11 Task 5 | Phase 1 MVP完了サマリ | Phase 1を閉じる |

注意:

- これは案であり、状況に応じて短縮してよい。
- 実用化を急ぐ場合は、schema validationを最小限にしてCLI/実Cline取り込みを優先してよい。

重要なのは、すべてを均等に進めることではなく、実用化に近づく導線を切らさないことである。特にSprint 11では、実Cline結果の取り込みと、その出力を次の指示文へつなぐ流れを優先したい。

## 8. 優先すべきタスク

### 優先度高

- Phase 1 MVP定義
- converter実行手順またはCLI化
- 実Cline作業結果取り込み
- Governance出力レビュー手順
- 次Cline指示文作成への接続

### 優先度中

- 最小schemaファイル案
- schema validationテスト
- secret/raw prompt検査強化

### 優先度低または後回し

- 複数Executor対応
- 外部API連携
- Workato / MCP連携
- 完全自律型エージェントチーム
- Approval UI
- diff全文の高度意味解析

優先度高のタスク群は、「PoCが実利用の手前で止まらない」ために必要である。逆に、優先度低のものは価値がないのではなく、Phase 1 MVPを成立させる前に着手すると、スコープが拡散して実用化が遅れる可能性が高い。

## 9. 深追いしない方がよい領域

| 領域 | 深追いしない理由 |
| --- | --- |
| 厳密すぎるJSON Schema | 実用導線より先に重くなりやすい |
| 複数Executor対応 | まずCline系1ルートでMVP化すべき |
| Workato / MCP / SaaS連携 | Phase 1では早い |
| 実API / LLM自動呼び出し | 安全境界が崩れやすい |
| 自律型マルチエージェント実装 | まず人間PM補助のMVPが先 |
| Approval UI | approval.jsonの設計・運用が固まってから |
| diff全文の高度意味解析 | 最小レビュー運用が回るまで後回し |

Phase 1で重要なのは、「まだ作らないこと」を明確にすることである。PoC終盤からMVP初期にかけては、できることを増やすより、判断可能な最小導線を崩さないことのほうが重要である。

## 10. 実開発作業への組み込み方針

Phase 1では、以下の流れで実開発に組み込む。

```text
Clineで実装
  ↓
Cline結果を最小入力フォーマットへ保存
  ↓
converter実行
  ↓
8ファイルGovernance出力生成
  ↓
human_summary / policy_decision / approval / audit_event を確認
  ↓
次のレビュー判断または次Cline指示文へ反映
```

最初は完全自動化しない。

理由:

- 安全性を保つため
- raw promptやsecretを保存しない境界を守るため
- 人間PMが判断しながら型を固めるため

Phase 1では、あくまで「手元で決まった手順で回せる」「毎回同じ観点で確認できる」ことを優先する。自動化は、その運用が繰り返し回ることを確認した後に進めるべきである。

## 11. 自律型エージェントチーム構想との接続

| Phase | 状態 |
| --- | --- |
| Phase 1 | 人間PM補助型Governance Layer MVP |
| Phase 2 | 半自動レビュー・次タスク生成 |
| Phase 3 | 複数AIロールによる分担実行 |
| Phase 4 | 自律型エージェントチーム運用 |

今回のPhase 1では、Phase 3以降を直接作らない。
ただし、以下の土台を作る。

- 実行結果の標準化
- Evidence / Auditの構造化
- QA / Policy / Approvalの分離
- Human Summaryによる人間判断支援
- 次AI指示文への接続

つまりPhase 1は、将来の自律化のための直接実装ではなく、自律化しても崩してはいけない判断構造を先に固定する段階である。ここで責務分離と監査可能性が曖昧なまま自律化へ進むと、後で制御不能になりやすい。

## 12. Phase 1以降の展望

Phase 2候補:

- Governance出力からレビューコメント自動生成
- Governance出力から次Cline指示文ドラフト生成
- warning / failケースに応じた指示文テンプレート
- CLI化・実行自動化
- 実Clineログ取り込みの改善

Phase 3候補:

- 要件整理AI
- 設計AI
- 実装AI
- QA AI
- レビューAI
- PM報告AI

ただし、Phase 3はPhase 1 MVPの運用が回ってから検討する。

特にPhase 2では、「Governance出力を読む」から「Governance出力を次のAIアクションへ変換する」への橋渡しが主眼になる。そのためにも、Phase 1で人間PMが見て使える出力構造を安定させることが前提になる。

## 13. リスクと注意点

- ドキュメントやschemaに寄りすぎると実用化が遅れる。
- 自律化を急ぐと安全境界が崩れる。
- 人間承認とAI判断を混同すると危険である。
- raw prompt / secret / tokenを保存しない方針を崩さない。
- 実API連携や外部Executor連携は段階的に進める。
- MVPでは「完璧な自動化」ではなく「繰り返し使える判断支援」を優先する。

このPoCで守るべき中心線は、説明可能性、安全境界、責務分離である。便利さを急ぐあまり、この3点を曖昧にすると、Governance Layerとしての価値が薄れてしまう。

## 14. 完了判定

```text
Sprint 10 Task 8では、AI Development Governance LayerのPhase 1 MVPを、外部AI開発ツール結果をGovernance Layerに取り込み、人間PMがQA / Policy / Approval / Audit / Human Summaryを確認して次アクションに使える状態として定義した。
また、Phase 1 MVPまでの残タスク、Sprint 10 / Sprint 11ロードマップ、優先すべきタスク、深追いしない領域、自律型エージェントチーム構想との接続を整理した。
これにより、以降のタスクを単なるPoC積み上げではなく、実用化に向けた優先順位に沿って進める前提ができた。
```
