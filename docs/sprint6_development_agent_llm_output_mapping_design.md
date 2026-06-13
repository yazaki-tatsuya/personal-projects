# Sprint 6: Development Agent LLM Output Mapping Design

## 1. 目的

- Development Agentで実LLMを使う前に、LLM応答を既存Agent Output構造へ安全に変換する設計を整理します。
- LLM自然文をそのまま `implementation_plan.agent_output.json` や `code_change_plan.json` へ混ぜ込みません。
- 実コード修正にLLM自然文を直接使いません。
- 既存のローカル安全圏のコード修正フローを壊しません。
- 失敗時は既存mock出力へfallbackする前提を置きます。
- 今回は設計のみであり、実装は行いません。

## 2. 現在の前提

- Sprint 5でOrchestratorAgentのLLM応答マッピングは完了済みです。
- workflow経路でOrchestratorAgentの実LLM呼び出しは成功済みです。
- Development AgentはまだLLM化していません。
- 現在のDevelopment Agentは既存のmock出力をもとに実装方針を生成しています。
- その後の処理は、ローカルコード修正、diff生成、PRドラフト、QA、Code Review、Acceptance Check、TestRunner、Review Summaryへ続きます。
- commit / push / merge / 実Azure DevOps PR作成は引き続き対象外です。

## 3. Development Agentで扱うべき出力

現在のDevelopment Agentは `outputs.implementation_plan` 配下に、既存のJSON構造として以下を出力しています。

- 実装方針 / 修正方針: `modification_policy`
- 対象ファイル候補: `target_file_candidates`
- 非対象範囲: `non_goals`
- テスト方針: `test_strategy`
  - 主な確認観点: `test_strategy.focus`
  - 候補テスト: `test_strategy.candidate_tests`
- リスク: `risks`
- 人間PM確認事項: `pm_confirmations`
- 次アクション: `next_action`

現行のmock出力イメージは次のとおりです。

```json
{
  "implementation_plan": {
    "target_file_candidates": ["string"],
    "modification_policy": ["string"],
    "non_goals": ["string"],
    "test_strategy": {
      "focus": ["string"],
      "candidate_tests": ["string"]
    },
    "risks": ["string"],
    "pm_confirmations": ["string"],
    "next_action": "start_implementation"
  }
}
```

Sprint 6では、この既存構造を維持したまま、将来のLLM応答を安全に寄せる設計を定義します。

## 4. LLMに任せてよい範囲

### LLMに任せてよいこと

- 実装方針案の文章化
- 対象ファイル候補の整理
- 修正方針案の構造化
- テスト観点の洗い出し
- リスクや人間PM確認事項の整理

### LLMに任せないこと

- 実コードの直接変更
- `tools/code_modifier.py` の実行判断
- commit / push / merge
- 実Azure DevOps PR作成
- Azure / SaaS / DB / 本番操作
- APIキーや秘密情報の扱い
- 人間PM承認の代替

Development AgentのLLM出力は、あくまで「実装方針案」を構造化するためにだけ利用し、実行責務は既存フローに残します。

## 5. 想定するLLM Output JSON構造

Development Agent向けには、LLMが返すJSONを既存の `implementation_plan` 構造に近づける方針を推奨します。Sprint 5のOrchestratorAgentと同様に、自由文ではなくJSON parse / validate / normalize を前提にします。

```json
{
  "summary": "string",
  "implementation_plan": {
    "target_file_candidates": ["string"],
    "modification_policy": ["string"],
    "non_goals": ["string"],
    "test_strategy": {
      "focus": ["string"],
      "candidate_tests": ["string"]
    },
    "risks": ["string"],
    "pm_confirmations": ["string"],
    "next_action": "start_implementation"
  }
}
```

補足:

- `summary` は人間向けの短い要約です。
- 既存Development Agent Output構造との矛盾を避けるため、主要データは `implementation_plan` 配下に集約します。
- ユーザー例にある `implementation_plan` のstep配列や、`target_files` / `change_policy` / `out_of_scope` / `human_review_points` のような別名表現は、将来LLMが返す可能性があります。
- ただし、保存時には既存構造へnormalizeし、最終的なAgent Outputでは `target_file_candidates` / `modification_policy` / `non_goals` / `pm_confirmations` など現在のキー名へ統一します。
- `next_action` は既存mockと同様に `start_implementation` を既定候補とし、危険な次アクションは採用しません。

## 6. Mapperの責務

将来追加する可能性がある `DevelopmentAgentOutputMapper` の責務は以下です。

- JSON parse
- 必須キー検証
- 型検証
- 空値・欠損値の補完
- 想定外キーの扱い
- 文字列長や配列長の制限
- 安全でない内容の除外
- 既存Agent Output構造へのnormalize
- 失敗時のfallback理由を短文で返す

詳細方針:

- JSON parse: LLM応答をまずJSONとして解釈し、失敗時は即fallbackします。
- 必須キー検証: `implementation_plan` の存在と、主要配列キーの有無を確認します。
- 型検証: 配列は配列、文字列は文字列、`test_strategy` はオブジェクトであることを確認します。
- 空値・欠損値の補完: 許容可能な場合のみ空配列や安全な既定値へ補完します。
- 想定外キーの扱い: 保存対象外キーは破棄し、必要であれば内部でのみ無害化して扱います。
- 文字列長や配列長の制限: 長すぎる文章や過剰な件数は切り詰め、保存サイズと監査可読性を守ります。
- 安全でない内容の除外: 実コード変更の直接指示、秘密情報、危険操作の指示は採用しません。
- normalize: たとえば `target_files` を `target_file_candidates` へ、`change_policy` を `modification_policy` へ、`out_of_scope` を `non_goals` へ、`human_review_points` を `pm_confirmations` へ正規化する余地を持たせます。
- fallback理由: `json_parse_failed`、`missing_required_keys`、`unsafe_content_detected` のような短文サニタイズ済み理由だけを返します。

## 7. fallback方針

### fallbackする条件

- LLM呼び出し失敗
- LLM応答が空
- JSON parse失敗
- 必須キー不足
- 型不一致
- 実コード変更を直接指示する危険な内容
- APIキーや秘密情報らしき文字列が含まれる
- prompt全文やraw text全文を保存しそうな内容

### fallback時の扱い

- 既存mock Development Agent Outputを使います。
- runtimeに `fallback_used` を記録します。
- `llm_error` は短文のSanitized errorにします。
- LLM raw text全文は保存しません。

補足:

- fallbackは異常系ではなく、安全性を優先するための既定動作として扱います。
- LLM成功時であってもMapperが安全判定を通過しなければ、採用せずfallbackします。

## 8. runtime / evidence設計

Development Agentでも、OrchestratorAgentと同様にruntime/evidenceで判断できる設計を取ります。

### runtimeに含めてよい情報

- `agent_runtime_mode`
- `actual_execution_mode`
- `llm_provider`
- `llm_model`
- `llm_success`
- `llm_error`
- `fallback_used`
- `external_api_called`
- `usage`
- `finish_reason`

### evidenceに含めてよい情報

- `development_llm_mapped:sprint6`
- `development_llm_fallback:sprint6`
- `llm_provider:*`
- `llm_model:*`
- `llm_mode:*`

### 含めてはいけない情報

- APIキー
- prompt全文
- system_prompt全文
- LLM raw text全文
- `.env` の中身
- 秘密情報

設計意図は、Development Agentがmock採用だったのか、LLM利用だったのか、fallbackしたのかを後から監査可能にしつつ、機微情報は保存しないことです。

## 9. Human Summary / Audit表示方針

- Development Agentのruntime情報は、必要最小限の安全メタ情報のみHuman Summaryに表示してよい方針とします。
- OrchestratorAgent実行情報とDevelopment Agent実行情報は、Agent単位で明確に分けて表示します。
- Audit Logにruntime情報を残す場合も、安全制約を優先します。
- `usage` / `finish_reason` は安全なメタ情報として残してよいものとします。
- `llm_error` はSanitized errorのみ表示します。
- raw text全文は表示しません。

表示方針の例:

- OrchestratorAgent: runtime/evidence
- Development Agent: runtime/evidence
- それぞれに `llm_success` / `fallback_used` / `llm_provider` / `llm_model` を分けて表示

これにより、workflow全体で複数Agentの状態が混線せず、どのAgentでfallbackしたかを追跡しやすくします。

## 10. 既存コード修正フローとの関係

- Development AgentのLLM出力は「実装方針案」であり、直接コードを変更しません。
- 実コード修正は引き続き既存の `tools/code_modifier.py` が担当します。
- `code_change_plan.json` や `modified_files.json` の構造は維持します。
- approve分岐後のみローカルコード修正へ進みます。
- 実Azure DevOps PR作成、commit、push、mergeは引き続き対象外です。

つまり、Sprint 6の設計はDevelopment Agentの出力整形境界だけを扱い、その後段の安全フローを変更しません。

## 11. テスト方針

### 自動テストで確認すること

- mock実行時は既存挙動維持
- llm成功 + Mapper成功時のみLLM由来Output採用
- LLM失敗時fallback
- Mapper失敗時fallback
- APIキー / prompt全文 / system_prompt全文 / raw text全文が保存されない
- runtime / evidenceが期待どおり
- workflow既存E2Eが壊れない

### 自動テストで行わないこと

- 実API呼び出し
- `.env` 読み込み
- Azure DevOps接続
- commit / push / merge

今回は設計のみのためpytest追加は不要ですが、将来の最小実装ではmock clientベースの単体テストを優先します。

## 12. 最小実装に進む場合のTask分解案

### Task 1: Development Agent Output Mapper追加

- mapperファイル追加
- 単体テスト追加
- 実API呼び出しなし

### Task 2: Development Agent接続前Diff Plan作成

- 変更対象を整理
- fallback方針を整理
- Human Summary / Audit表示方針を整理

### Task 3: Development AgentへMapper最小接続

- `mode="llm"` の場合のみLLM応答を取得
- LLM成功 + Mapper成功時のみ採用
- 失敗時fallback
- 自動テストではmock clientを使用

### Task 4: Human Summary / Audit表示拡張

- Development Agent runtime表示
- 安全メタ情報のみ表示

### Task 5: 手動LLMスモークテスト手順書作成

- 実行はまだしない
- Development Agent単体またはworkflow経路の確認範囲を整理

## 13. 安全制約

- 実API呼び出しは今回行いません。
- 実APIスモークテストは今回行いません。
- `.env` は作成・変更しません。
- APIキー実値を記録しません。
- prompt全文 / system_prompt全文 / raw text全文を記録しません。
- LLM自然文を直接実コード修正へ使いません。
- commit / push / merge は行いません。
- 実Azure DevOps PR作成は行いません。
- Azure / SaaS / DB / 本番操作は行いません。

## 14. 推奨する次アクション

- Sprint 6では、まずDevelopment Agent Output Mapper追加から始めます。
- その前に今回の設計ドキュメントを人間PMが確認します。
- 実API呼び出しは、Mapper実装・接続・テスト後に別途手順書を作ってから判断します。
- いきなりworkflow全体で複数AgentのLLM実API呼び出しには進みません。
