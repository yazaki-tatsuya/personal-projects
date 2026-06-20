# Sprint 6.5: Sprint 7 Candidate Plan

## 1. 目的

- Sprint 6.5後に進むべきSprint 7候補を整理する。
- 自作Agentを賢くするのではなく、既存AI開発ツールの実行結果をGovernance Layerへ取り込む方向へ移る。

Sprint 6.5 では再定義に集中し、Sprint 7 以降でようやく最小限の実装検証へ進む。その際も、中心は自作Agent拡張ではなく、既存ExecutorやCI結果をどう統制スキーマへ落とし込むかに置く。

## 2. Sprint 7候補

### 候補A: Cline実行結果取り込みPoC

- Clineが生成した差分、実行ログ、要約を取り込む
- Governance LayerのRuntime / Evidence / Audit / Human Summaryへ変換する

#### 狙い

個人PoCで使いやすい Cline を対象に、AI実行ツールの結果を共通スキーマへ取り込めるかを最小構成で検証する。Executor Adapter の最初の参照実装としても位置づけやすい。

### 候補B: Claude Code実行結果取り込みPoC

- Claude Codeの実行結果やhooks等を使い、Governance Layerへ取り込む
- Clineとの比較対象にする

#### 狙い

Claude Code を別系統の Executor として扱い、Cline と比較しながら共通化できる項目・吸収すべき差分を整理する。複数Executor対応の現実性を確認するうえで有効である。

### 候補C: GitHub Actions結果取り込みPoC

- GitHub Actionsのテスト結果をEvidence / Audit Eventに変換する
- QA Gateとの接続を検証する

#### 狙い

AI実行そのものではなく、CI結果を工程ゲートとして扱えるかを検証する。QA / Acceptance Check を Governance Layer の重要要素として実証しやすい候補である。

### 候補D: Schema first化

- runtime.schema.json
- evidence.schema.json
- approval.schema.json
- audit_event.schema.json
- ai_artifact.schema.json
  を作る

#### 狙い

どの Executor / Connector / DevOps 実装より先に、受け皿となるスキーマを定義する。これにより、以後のPoCがツール依存ではなく、共通成果物依存で進められるようになる。

## 3. 推奨候補

- Sprint 7では候補DのSchema first化を優先
- その後、候補AまたはBとしてCline / Claude Codeの結果取り込みPoCへ進む
- 理由は、先にスキーマを固めることで、どのExecutorにも依存しにくくなるため

### 推奨理由の補足

- Schema が曖昧なまま Executor 連携を先に始めると、最初につないだツールの形式に全体設計が引きずられやすい。
- Runtime / Evidence / Approval / Audit Event / AI Artifact の定義を先に固めることで、Cline と Claude Code のどちらを先に繋いでも比較しやすくなる。
- 個人PoC段階では、機能数よりも「境界と共通言語が明確であること」の方が後々の拡張価値が高い。

## 4. Sprint 7でまだやらないこと

- Workato接続
- Azure DevOps接続
- 実PR作成
- 自作Development Agentの拡張
- workflow.pyの大改造
- 本番操作

## 5. 進め方のイメージ

Sprint 7 の現実的な進め方としては、以下の順番が考えやすい。

1. Schema first で共通成果物定義を作る。
2. Cline か Claude Code のどちらか一方を選び、最小の Executor Adapter PoC を作る。
3. GitHub Actions の結果取り込みを追加し、QA Gate と紐づける。
4. その時点で repo分離や enterprise向け差し替え境界の再評価を行う。

## 6. まとめ

Sprint 7 Candidate Plan の結論は、まず Schema first で Governance Layer の中核を定義し、その後に Cline / Claude Code のような既存AI開発ツールの結果取り込みPoCへ進むのが最も筋が良いということである。これにより、自作Agent強化ではなく、既存ツール活用を前提とした AI Development Governance Layer PoC へ実装の重心を移せる。
