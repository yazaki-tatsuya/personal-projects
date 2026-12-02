# AI Scrum Team Overview

## 1. このPoCの目的

このPoCは、**AI Scrum Teamを安全に段階導入するためのローカル検証基盤**です。

目的は、単にAIにコードを書かせることではなく、以下を一連で確認できるようにすることです。

- 人間PMがPBIを起点に判断できること
- Agentの提案内容が成果物として残ること
- 承認前後の境界が明確であること
- ローカル変更・レビュー・証跡保存までを安全に追えること
- 将来の実LLM接続やAzure DevOps連携に備えた差し替え境界を持つこと

現時点では、**ローカルPoCとしての安全運用と構造整理**が主目的であり、外部サービス自動操作はまだ対象外です。

## 2. Sprint 1〜4で何が増えたか

### Sprint 1

Sprint 1では、AI Scrum Teamの最小フローをローカルだけで成立させました。

- Work Item読取
- Task ID採番
- Task JSON生成
- Orchestrator Agentによるタスク分解
- Development Agentによる実装方針案生成
- Policy Checkerによる承認判定
- Human Approval入力
- Audit Log保存
- Human Summary生成

### Sprint 1.5

Sprint 1.5では、**人間PMが判断しやすい形に要約を改善**しました。

- Human Summaryの見出しと判断観点を整理
- リスク、確認事項、影響範囲の見やすさを改善
- Agent出力をそのまま見せるのではなく、PM判断向けに再構成

### Sprint 2

Sprint 2では、**承認後のみローカルコード変更へ進む流れ**を追加しました。

- approve時のみローカル修正を実施
- 修正対象のサンプルアプリを追加
- `git_diff.patch` を生成
- `pr_draft.md` を生成
- before / after snapshot により差分確認可能にした

### Sprint 2.5

Sprint 2.5では、**現行構造を理解しやすくする運用ドキュメント**を追加しました。

- Overview / How to Run / Module Map / Test Guide / Artifact Guide を整備
- PM兼メンバーが読む順番を明確化

### Sprint 3

Sprint 3では、**QA・レビュー・受け入れ条件確認**をローカルPoCに組み込みました。

- QA Agentを追加
- Code Review Agentを追加
- Acceptance Checkerを追加
- Test Runnerを追加
- Review Summary Generatorを追加
- workflowへQA / Review / AC確認を統合
- Human Summary / Audit Logにレビュー結果を反映

### Sprint 3.1

Sprint 3.1では、**Human Summaryの判断文言を安全側に補正**しました。

- 「進める」と断定しすぎない表現へ修正
- PMの最終判断を前提にした表現へ調整

### Sprint 4

Sprint 4では、**AgentRuntimeとLLM Adapterの土台**を追加しました。

- `LLMResponse` を追加
- `LLMClient` を追加
- `LLMConfig` を追加
- `AgentRuntime` を追加
- `create_agent_runtime_from_config()` を追加
- Orchestrator Agentに設定由来Runtimeを注入
- mock / llm / fallback の実行情報を Human Summary / Audit で可視化

## 3. 現在できていること

現在のPoCで実装済みなのは、主に以下です。

- サンプルWork Itemを起点としたローカル実行
- Task生成と成果物保存
- Orchestrator / Development / QA / Code Review の各Agent出力生成
- Policy判定とHuman Approvalの記録
- 承認後のみローカルコード修正
- ローカル差分生成とPRドラフト生成
- Acceptance Criteria確認、テスト実行、レビュー要約生成
- Audit Log / Human Summaryへの実行証跡出力
- Orchestrator AgentにおけるRuntime情報の可視化

## 4. まだできていないこと

以下は**未実装**または**今回のPoC範囲外**です。

- 実OpenAI API呼び出し
- 実Azure DevOps接続
- 実際のPull Request作成
- commit
- push
- merge
- ブランチ作成やブランチ運用の自動化
- Azure / SaaS / DB / 外部サービス操作
- 本番反映
- 秘密情報の自動管理

特にSprint 4時点の `llm` モードは、**本物のAPI呼び出しをまだ実装していない土台**です。

## 5. AI Scrum Team全体の現在位置

現在位置は、次のように整理できます。

- **PoCとしての主経路は成立済み**
- **人間承認を境界にした安全運用も成立済み**
- **レビュー・AC確認・テストのローカル検証も成立済み**
- **LLM差し替え境界も導入済み**
- ただし、**外部接続を伴う本番的な自動化は未着手**

つまり、今は「AI Scrum Teamの運用骨格をローカルで安全に回せる段階」にあります。

## 6. 人間PMが承認するポイント

このPoCでは、人間PMは少なくとも以下を判断します。

- 対象PBIの解釈が妥当か
- AIのタスク分解が安全か
- 実装方針案に過不足がないか
- ローカル修正へ進めてよいか
- QA / Code Review / AC確認の結果を踏まえて次へ進めるか
- 実LLM接続や外部連携に進む準備が整っているか

つまり、AIは提案と整理を行い、**最終判断は常に人間PMが持つ**構造です。

## 7. 安全制約

このPoCでは、以下を安全制約として維持しています。

- 承認前にコード変更しない
- 実API接続を前提にしない
- 実Azure DevOps PR作成をしない
- commit / push / merge をしない
- Azure / SaaS / DB / 外部サービスを操作しない
- APIキーや秘密情報をリポジトリへ保存しない
- 監査ログと要約で後追い確認できる状態を保つ

Sprint 4でもこの制約は維持されており、`external_api_called=false` で「今回は外部APIを呼んでいない」ことが見えるようになっています。

## 8. mock / llm / fallback の関係

Sprint 4時点のRuntime実行モードは次の関係です。

- `mock`: 固定応答ベースで安全にローカル実行する既定モード
- `llm`: 将来の実LLM接続を想定したモード
- `fallback_to_mock=true`: `llm` が失敗した場合に mock 相当の結果へ安全に戻す設定

そのため、`agent_runtime_mode=llm` でも、実際の処理結果は `actual_execution_mode=llm_fallback_to_mock` になる場合があります。

## 9. 次に本物のLLM接続へ進む場合の境界線

次に進む候補はありますが、まだ一足飛びに外部接続へ進む段階ではありません。境界線は以下です。

- `LLMClient.generate_text()` の実API呼び出し実装
- タイムアウト / リトライ / 例外時の失敗設計
- レスポンスを既存成果物形式へ安全に写像するルール固定
- 監査ログへの記録粒度の確認
- `.env` によるローカル秘密情報管理方針の運用確立
- Azure DevOps連携を始める前の承認ルール再確認

つまり、**Sprint 4は差し替え境界まで**、**実接続は次段階**です。

## 10. 次に進む候補

現実的な次候補は以下です。

1. `LLMClient` に実API接続を実装する
2. LLM応答を既存のAgent出力契約へ安全にマッピングする
3. Runtime情報を他Agentにも広げるか検討する
4. Azure DevOps連携前にPR入力/出力契約を固定する
5. commit / push / merge を含む運用境界を別Sprintで設計する

## 11. 開発ロードマップ

### A. AI Scrum Teamそのものを作る開発ロードマップ

```mermaid
flowchart LR
  P0[Phase 0\n構想整理] --> S1[Sprint 1\nPBI読取・承認・証跡]
  S1 --> S15[Sprint 1.5\nPM判断サマリ改善]
  S15 --> S2[Sprint 2\nローカルコード修正・PRドラフト]
  S2 --> S25[Sprint 2.5\n運用ドキュメント整理]
  S25 --> S3[Sprint 3\nQA・レビュー・AC判定]
  S3 --> S31[Sprint 3.1\n安全側の判断文言調整]
  S31 --> S4[Sprint 4\nAgentRuntime・LLM Adapter土台]
  S4 --> NEXT[Next\n実LLM接続・Azure DevOps連携]
```

### B. 完成したAI Scrum Teamが個別PBIを処理する流れ

```mermaid
flowchart TD
  PM[Human PM\nPBI指定] --> WI[Work Item読取]
  WI --> TASK[Task JSON生成]
  TASK --> ORCH[Orchestrator Agent\nタスク分解]
  ORCH --> PLAN[Development Agent\n実装方針案]
  PLAN --> POLICY[Policy Checker\n承認判定]
  POLICY --> APPROVAL[Human Approval]
  APPROVAL --> CODE[Local Code Change]
  CODE --> DIFF[git_diff.patch]
  DIFF --> PRDRAFT[pr_draft.md]
  PRDRAFT --> QA[QA / Code Review / AC Check]
  QA --> SUMMARY[Human Summary / Review Summary]
```
