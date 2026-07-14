# Handoff Contract and Coordination Artifact Design

> この文書は Human PM 向けの日本語 canonical 文書です。
> Sprint 15 / Phase 4 Task 2 の design-only 成果物として、Task 1 で定義した multi-agent coordination design を handoff contract と coordination artifact layer に具体化します。
> この文書自体は approval でも execution authorization でもありません。

## 1. 文書の目的と status

この文書は Sprint 15 / Phase 4 Task 2 の design-only 成果物です。

目的は次のとおりです。

* Sprint 15 Task 1 で定義した coordination design を、handoff contract と coordination artifact family の論理設計へ落とし込む。
* 将来の Schema / generator / runtime の入力設計として使える粒度まで、artifact の責務・参照関係・記録境界を明確化する。
* 「誰から誰へ何を渡すか」「何を source of truth にするか」「何を append-only にするか」「何を Human PM controlled のまま残すか」を定義する。

重要:

* 今回は Schema も実装も作らない。
* JSON Schema / Pydantic model / Python class / generator / CLI / runtime は追加しない。
* Human PM final authority を維持する。
* coordination artifact generated は approval でも execution authorization でもない。

維持する根本原則:

```text
機長はHuman PM
LLMは拡張知能
Agentは役割で統制する
AIを増やすほど重要になるのは性能ではなく管制設計
```

## 2. Scope / non-scope

### この文書で定義するもの

* handoff contract の論理構造
* coordination artifact family
* artifact ごとの source of truth
* producer / reader / owner
* required / optional field 候補
* immutable / append-only / mutable / derived の区別
* identifier / reference strategy
* lifecycle との対応
* evidence / conflict / retry / escalation の記録境界
* Human PM controlled artifact との分離
* validation principles
* versioning / compatibility principles
* retention / privacy principles

### この文書で定義しないもの

* JSON Schema
* Pydantic model
* Python class
* generator / CLI
* runtime
* database
* event bus
* queue
* actual agent invocation
* External Executor 自動起動
* commit / push / merge / PR 作成
* Azure / SaaS / DB / production 操作
* PM cockpit UI 実装
* 自動承認

## 3. Design goals

本設計の目標は次のとおりです。

1. handoff を曖昧な自然文だけにしない。
2. specialist が scope を勝手に拡大しない。
3. required input 不足を明示できる。
4. source artifact へ戻れる。
5. delegation evidence を残せる。
6. Orchestrator の self-execution を検出できる。
7. conflict / unknown / blocked を失わない。
8. Human PM checkpoint を AI 判断と分離する。
9. existing Governance artifact を重複コピーしない。
10. 将来の Schema 化・generator 化が可能である。
11. append-only audit と current state view を分離する。
12. 人間が読める summary を生成可能にする。

## 4. Artifact design principles

coordination artifact layer は、既存 Governance artifact 群を置き換えるのではなく、安全な接続層として最小限に追加する。

原則:

* One purpose per artifact
* Reference, do not duplicate
* Canonical source vs derived view
* Immutable identity
* Append-only history
* Explicit mutability
* Explicit ownership
* Explicit provenance
* Stable identifiers
* Forward-compatible versioning
* Human-readable derived output
* No raw prompt / raw response persistence
* No secret persistence
* Unknown / missing / not-applicable の区別
* Timestamp だけでなく trigger / actor を保持
* Current status と historical event を混同しない

特に重要な原則:

```text
同じ情報を複数artifactへコピーしてsource of truthを増やさない。
coordination artifactは既存Governance artifactをreferenceで参照し、
内容の再解釈や再保存を最小化する。
```

補足:

* runtime / evidence / audit / QA / Policy / Summary / PM briefing / approval は既存 artifact family として尊重する。
* coordination artifact は、それらへの handoff・依存・checkpoint・current view を扱う。
* `approval.json` を coordination artifact へ統合しない。

## 5. Core coordination artifact family

artifact sprawl を避けるため、まず minimal core set を定義し、それで表現しきれない場合のみ future optional set を検討する。

### 5.1 Minimal core set

採用する minimal core set は次の 5 つとする。

* `coordination_plan.json`
* `handoff_records.jsonl`
* `coordination_events.jsonl`
* `coordination_status.json`
* `coordination_summary.md`

採用理由:

* plan declaration
* append-only handoff history
* append-only event history
* current state view
* Human PM readable derived view

これにより、宣言・履歴・状態・要約を分離しつつ、最小限の core で coordination を表現できる。

### 5.2 Future optional artifact candidates

将来候補:

* `role_execution_records.jsonl`
* `conflict_records.jsonl`
* `retry_records.jsonl`
* `escalation_records.jsonl`
* `dependency_status.json`
* `checkpoint_requests.jsonl`

ただし、まずは `handoff_records.jsonl` または `coordination_events.jsonl` で表現できるかを優先確認する。独立 artifact 化は、所有者・更新頻度・retention・validation が明確に異なる場合だけ検討する。

### 5.3 Artifact matrix

| Artifact | Purpose | Producer | Primary readers | Mutability | Source of truth level | Human PM controlled | Lifecycle timing | Must not contain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `coordination_plan.json` | run 開始前の objective / scope / role assignment / dependency / checkpoint 宣言 | Coordination Controller / Orchestrator draft | Human PM, specialist roles | 原則 immutable。変更時は supersede で扱う | plan declaration の canonical source | 部分的。Start Gate 判定自体は別管理 | intake 後、実行前 | raw prompt、raw response、secret、approval 本文代替 |
| `handoff_records.jsonl` | agent 間 handoff の append-only 記録 | sender role / receiver role / controller | Orchestrator, specialist, Human PM | append-only | handoff history の canonical source | no | assignment 以後、run 中 | approval 代筆、秘密情報、system prompt |
| `coordination_events.jsonl` | state change / retry / escalation / conflict / checkpoint reference の履歴 | controller または該当 role | Human PM, Orchestrator, validator 候補 | append-only | coordination 履歴 source of truth | Human PM judgement 本文は別管理 | run 全体 | 長文本文複製、raw prompt、secret |
| `coordination_status.json` | coordination run の current state view | derived generator 候補、または guarded updater | Human PM, Orchestrator, cockpit view | mutable / regenerate 可能 | historical source ではない current view | Human PM acceptance は reference のみ | run 中随時 | 履歴本体、approval 擬制、raw response |
| `coordination_summary.md` | Human PM 向け derived readable summary | summary generator 候補 | Human PM | derived / 再生成可能 | human-readable derived view | no | review 前後 | approval 擬制、source の無断上書き、secret |

## 6. Artifact relationship and source-of-truth model

coordination artifact と既存 Governance artifact の関係は、単純な直列ではなく reference-first の層構造として扱う。

```mermaid
flowchart TD
    A[coordination_plan.json]
    B[handoff_records.jsonl]
    C[coordination_events.jsonl]
    D[coordination_status.json]
    E[coordination_summary.md]
    X[Existing Governance artifacts\nruntime / evidence / audit / QA / Policy / Summary / PM briefing]
    H[Human PM judgment / approval.json]

    A --> B
    B --> C
    C --> D
    A -. artifact_refs .-> X
    B -. artifact_refs / evidence_refs .-> X
    C -. references .-> X
    C -. human_pm_reference .-> H
    D --> E
    X --> E
    H --> E
```

明示事項:

* `coordination_events.jsonl` が履歴 source である。
* `coordination_status.json` は current view である。
* `coordination_summary.md` は derived human-readable view である。
* Human PM judgment / approval は別管理である。
* `approval.json` を coordination artifact へ統合しない。

補足:

* `coordination_plan.json` は run 開始前の宣言 source である。
* `handoff_records.jsonl` は delegation evidence の source である。
* existing Governance artifact は内容を複製せず reference で接続する。

## 7. Identifier and reference strategy

必要な識別子候補:

* `coordination_run_id`
* `task_id`
* `handoff_id`
* `event_id`
* `role_execution_id` 候補
* `artifact_ref`
* `evidence_ref`
* `checkpoint_ref`
* `parent_handoff_id`
* `caused_by_event_id`

設計原則:

* ID は run 内で一意とする。
* Human-readable label と stable ID を分ける。
* file path だけを identity にしない。
* reference 先が存在しない場合を表現できる。
* circular reference を避ける。
* timestamp だけを ID にしない。
* 外部システム ID をそのまま秘密情報として保存しない。
* path traversal や任意 URL 参照を前提にしない。
* relative reference 候補を優先する。
* missing reference を silent ignore しない。

推奨の意味分担:

| Identifier / Reference | Purpose | Notes |
| --- | --- | --- |
| `coordination_run_id` | coordination run 全体の主識別子 | task と 1:1 とは限らない |
| `task_id` | 元 task / work item 文脈との接続 | 人間向け表示名とは分離可能 |
| `handoff_id` | 1 handoff 契約の識別 | JSONL record key 候補 |
| `event_id` | 1 event record の識別 | append-only log key 候補 |
| `role_execution_id` | 将来の role execution 単位を識別 | optional artifact 化は deferred |
| `artifact_ref` | 既存 artifact 参照 | 相対 path + artifact type 候補 |
| `evidence_ref` | evidence artifact 参照 | evidence.json 内 ID または file ref 候補 |
| `checkpoint_ref` | Human PM checkpoint の結果参照 | approval や decision record そのものではない |
| `parent_handoff_id` | handoff chain / supersede / subtask 関係 | 再 handoff の追跡に使う |
| `caused_by_event_id` | event causality | correction / escalation / retry 連鎖を表す |

ID 形式の具体値、UUID / ULID 採用は後続 Schema 設計へ defer する。

## 8. Handoff contract candidate

handoff は free-text の依頼ではなく、required input・expected output・acceptance check を持つ明示 contract として扱う。

この文書では、handoff request を作る `from_role` を requester、handoff を受領して専門作業を実行する `to_role` を assignee と呼ぶ。

### 8.1 Field catalog

| Field | Required / Optional | Type candidate | Meaning | Producer | Validation principle | Must not contain |
| --- | --- | --- | --- | --- | --- | --- |
| `schema_version` | Required | string | contract version | requester / generator 候補 | 空でない | 実装依存内部情報 |
| `coordination_run_id` | Required | string | run 識別子 | requester | run 内整合 | secret |
| `task_id` | Required | string | task 文脈 | requester | plan と一致 | secret |
| `handoff_id` | Required | string | handoff 識別子 | requester | 一意 | timestamp 単独 ID |
| `parent_handoff_id` | Optional | string / null | 親 handoff | requester / controller | 参照可能または missing 明示 | 循環参照 |
| `from_role` | Required | string | requester role | requester | declared role であること | 匿名 actor |
| `to_role` | Required | string | assignee role | requester | declared role であること | 匿名 actor |
| `objective` | Required | string | handoff の達成目的 | requester | 空でない | 曖昧な「よろしく」だけ |
| `scope` | Required | object / list / text block | 対象範囲 / 非対象 | requester | non-scope を含め得る | 無制限委任 |
| `allowed_inputs` | Optional | array | 読み込み可入力 | requester / controller | plan 制約と矛盾しない | 秘密参照 |
| `required_inputs` | Required | array | ないと開始不可の入力 | requester | 空配列でも rationale 必要 | 暗黙依存 |
| `optional_inputs` | Optional | array | quality 向上の補助入力 | requester | required と混同しない | required の隠蔽 |
| `expected_outputs` | Required | array | assignee が返すべき成果物 | requester | 空にしない | approval claim |
| `acceptance_checks` | Required | array | completion claim 前の確認項目 | requester / controller | 空にしない | Human PM judgment 代替 |
| `dependencies` | Optional | array | ordering / evidence / human gate 依存 | requester / controller | 参照可能 | 循環依存の隠蔽 |
| `constraints` | Optional | array | 守るべき制約 | requester / controller | policy / plan と矛盾しない | 実行許可の擬制 |
| `forbidden_actions` | Required concept | array | してはいけない行為 | requester / controller | 少なくとも空でない説明可能性 | approval 更新指示 |
| `artifact_refs` | Optional | array | source artifact 参照 | requester | 参照形式妥当 | 任意 URL |
| `evidence_refs` | Optional | array | evidence 参照 | requester | 参照可能または missing 明示 | raw response |
| `known_unknowns` | Optional | array | 既知の不明点 | requester / assignee | 空強制しない | low risk への丸め |
| `risk_flags` | Optional | array | risk signal | requester / assignee | 説明可能 | secret |
| `escalation_conditions` | Optional | array | Human PM へ戻す条件 | requester / controller | 空でも policy 既定あり | 自動承認条件 |
| `status` | Required | enum candidate | handoff 現在状態 | requester / assignee / controller | allowed vocabulary | approval 状態語彙 |
| `created_at` | Required | timestamp string | 作成時刻 | requester | format 妥当 | ID 代替 |
| `accepted_at` | Optional | timestamp string / null | assignee 受領時刻 | assignee / `to_role` | accepted 系 status と整合 | Human PM acceptance |
| `completed_at` | Optional | timestamp string / null | assignee の completion claim 時刻 | assignee / `to_role` | completed 系 status と整合 | Formal Approval |
| `blocked_reason` | Optional | string / structured object | block 理由 | assignee / controller | blocked 時に必要 | 空の握りつぶし |
| `completion_claim` | Optional | object / string | assignee 側の完了主張 | assignee / `to_role` | Human PM acceptance と分離 | approval / formal sign-off |

### 8.2 Handoff contract の重要原則

* `completion_claim` は agent 側の主張であり、Human PM acceptance ではない。
* `status=completed` だけで Formal Approval にしない。
* required input 不足時は accepted 扱いにしない。
* free-text の objective だけで scope を決めない。
* `expected_outputs` と `acceptance_checks` を必須概念にする。
* `forbidden_actions` を明示できる。
* `known_unknowns` を空にすることを強制しない。
* `blocked_reason` を握りつぶさない。
* Human PM judgment を handoff record へ代筆しない。
* raw prompt / raw response / system prompt を保存しない。

## 9. Handoff status candidate

この文書では、`from_role` を requester、`to_role` を assignee として扱い、handoff status の actor semantics もこの定義に合わせる。

handoff 単位の status 候補は次のとおりとする。

```text
draft
requested
awaiting_receiver
accepted
rejected
blocked
in_progress
completed_by_assignee
verified_by_requester
cancelled
superseded
```

重要原則:

* coordination run の state と handoff status を混同しない。
* `accepted` は assignee が contract を受領した状態であり、Human PM acceptance ではない。
* `completed_by_assignee` は to_role / assignee が expected output を作成し、`completion_claim` を提出した状態である。Human PM acceptance ではない。
* `verified_by_requester` は from_role / requester または明示された Coordination Controller が、contract の `acceptance_checks` と output references を確認した状態である。Formal Approval ではない。
* 自動的に Human PM acceptance へ遷移しない。
* `blocked` と `rejected` を分ける。
* `superseded` で履歴を消さない。
* status transition 候補は今回実装しない。

| Current status | Trigger | Next status candidate | Actor | Required record | Human PM required |
| --- | --- | --- | --- | --- | --- |
| `draft` | handoff 要求作成 | `requested` | requester / `from_role` | handoff record created | no |
| `requested` | assignee 通知待ち | `awaiting_receiver` | controller | event / routing record | no |
| `awaiting_receiver` | assignee が必要入力確認の上で受領 | `accepted` | assignee / `to_role` | accept record | no |
| `awaiting_receiver` | required input 不足を検知 | `blocked` | assignee / `to_role` | blocked_reason | no |
| `awaiting_receiver` | scope / role 不整合で拒否 | `rejected` | assignee / `to_role` | reject reason | conditional |
| `accepted` | assignee が実作業開始 | `in_progress` | assignee / `to_role` | execution start event | no |
| `in_progress` | assignee が出力を返し完了主張 | `completed_by_assignee` | assignee / `to_role` | completion_claim, output refs | no |
| `completed_by_assignee` | requester または明示された controller が contract 充足を確認 | `verified_by_requester` | requester / `from_role` または controller | verification event | no |
| `accepted` / `in_progress` | Human PM or controller が停止 | `cancelled` | Human PM / controller | cancellation event | conditional |
| any active | 新しい handoff で置換 | `superseded` | controller | superseding record | conditional |

## 10. Coordination plan contract candidate

`coordination_plan.json` は実行前に作る宣言 artifact である。

### 10.1 Field candidate

```text
schema_version
coordination_run_id
task_id
objective
scope
non_goals
declared_roles
role_assignments
dependencies
execution_order
parallelizable_steps
human_pm_checkpoints
required_artifacts
forbidden_actions
risk_flags
known_unknowns
start_gate_status
created_at
revision
supersedes
```

### 10.2 Field notes

| Field | Required / Optional | Meaning | Notes |
| --- | --- | --- | --- |
| `schema_version` | Required | plan version | artifact 名とは別 |
| `coordination_run_id` | Required | run 識別 | status / event と結ぶ |
| `task_id` | Required | task 文脈 | task source と結ぶ |
| `objective` | Required | run の目的 | 空にしない |
| `scope` | Required | 対象範囲 | non-scope と対にする |
| `non_goals` | Required concept | やらないこと | scope expansion 防止 |
| `declared_roles` | Required | 使用 role 一覧 | role 不足を可視化 |
| `role_assignments` | Required | 誰が何を担当するか | explicit assignment |
| `dependencies` | Optional | hard / soft / evidence / human gate 依存 | future schema 候補 |
| `execution_order` | Optional | 直列順序 | DAG 候補 |
| `parallelizable_steps` | Optional | 並列候補 | 無理に parallel にしない |
| `human_pm_checkpoints` | Required concept | start / risk / conflict / final 等 | checkpoint は別判断 artifact 参照 |
| `required_artifacts` | Required | 最低限必要な source | missing 検出に使う |
| `forbidden_actions` | Required | 禁止行為 | least authority を明文化 |
| `risk_flags` | Optional | 既知 risk | 空でも可 |
| `known_unknowns` | Optional | 未解決事項 | unknown remains unknown |
| `start_gate_status` | Required | Start Gate の状態 | AI が勝手に proceed へ変更しない |
| `created_at` | Required | plan 作成時刻 | audit 補助 |
| `revision` | Required | plan revision | overwrite を避ける |
| `supersedes` | Optional | 前版参照 | plan history 用 |

### 10.3 Plan contract 原則

* plan は実行前に作る。
* declared role assignment を残す。
* Orchestrator が specialist を代行しない。
* role 不足時は silent substitution しない。
* plan 変更時は上書きだけで履歴を失わない。
* Human PM Start Gate 前に実行開始しない。
* `start_gate_status` を AI が `proceed` へ勝手に変更しない。
* Human PM judgment の実体は別 artifact / reference として扱う。

## 11. Coordination event contract candidate

`coordination_events.jsonl` は coordination 履歴の append-only source である。

### 11.1 Event type candidate

```text
plan_created
plan_revised
start_gate_requested
start_gate_referenced
role_assigned
handoff_requested
handoff_accepted
handoff_blocked
handoff_completed
evidence_added
dependency_satisfied
dependency_blocked
retry_requested
retry_executed
retry_exhausted
conflict_detected
escalation_raised
human_decision_requested
human_decision_referenced
next_prompt_candidate_created
external_handoff_requested
coordination_completed_by_agent
coordination_accepted_by_human_pm
coordination_cancelled
```

### 11.2 Common field candidate

```text
schema_version
event_id
coordination_run_id
task_id
event_type
actor_role
occurred_at
caused_by_event_id
handoff_id
artifact_refs
evidence_refs
details
risk_flags
human_pm_reference
```

### 11.3 Event field notes

| Field | Required / Optional | Meaning | Validation principle |
| --- | --- | --- | --- |
| `schema_version` | Required | event schema version | 空でない |
| `event_id` | Required | event 識別子 | append-only 一意 |
| `coordination_run_id` | Required | run 識別 | status / plan と整合 |
| `task_id` | Required | task 文脈 | plan と整合 |
| `event_type` | Required | event 種別 | allowed vocabulary |
| `actor_role` | Required | 誰が起こしたか | 匿名 actor 不可 |
| `occurred_at` | Required | 発生時刻 | format 妥当 |
| `caused_by_event_id` | Optional | 原因 event | 存在確認可能または missing 明示 |
| `handoff_id` | Optional | handoff 関連付け | handoff 存在確認 |
| `artifact_refs` | Optional | 参照 artifact | 任意 URL 前提にしない |
| `evidence_refs` | Optional | 根拠参照 | missing silent ignore 禁止 |
| `details` | Optional | 短い構造化説明 | 長文原文複製を避ける |
| `risk_flags` | Optional | risk signal | explanation 可能 |
| `human_pm_reference` | Optional | Human PM judgment 参照 | AI 生成 event だけを指さない |

### 11.4 Event contract 原則

* event history は append-only である。
* 過去 event を上書きしない。
* correction は新しい correction event 候補で表現する。
* Human PM 判断内容を AI が捏造しない。
* `human_pm_reference` は存在確認可能な reference 候補とする。
* event generated ≠ approval。
* secret / raw prompt / raw response を保存しない。

## 12. Coordination status contract candidate

`coordination_status.json` は current view 候補であり、履歴 source ではない。

### 12.1 Field candidate

```text
schema_version
coordination_run_id
task_id
current_state
current_owner
active_handoff_ids
blocked_dependencies
open_conflicts
known_unknowns
pending_human_pm_checkpoint
latest_event_id
latest_updated_at
completion_claim_status
human_acceptance_status
source_event_range
```

### 12.2 Field notes

| Field | Required / Optional | Meaning | Notes |
| --- | --- | --- | --- |
| `schema_version` | Required | status view version | machine-readable artifact なので必須 |
| `coordination_run_id` | Required | run 識別 | plan / event と整合 |
| `task_id` | Required | task 文脈 | run 外連携 |
| `current_state` | Required | run current state | state model candidate 語彙 |
| `current_owner` | Optional | 現在の主担当 role | Human PM required 状態も明示可 |
| `active_handoff_ids` | Optional | 進行中 handoff | 履歴本体は handoff_records |
| `blocked_dependencies` | Optional | 未充足依存 | derived view |
| `open_conflicts` | Optional | 未解消 conflict | derived view |
| `known_unknowns` | Optional | current unknowns | event / handoff 由来 |
| `pending_human_pm_checkpoint` | Optional | 次に必要な checkpoint | Human PM controlled result とは別 |
| `latest_event_id` | Required | 最後に反映した event | source traceability |
| `latest_updated_at` | Required | view 更新時刻 | event 発生時刻とは別可 |
| `completion_claim_status` | Required concept | AI 側完了主張の状態 | Human acceptance と分離 |
| `human_acceptance_status` | Required concept | Human PM 受理状態 | Formal Approval とも分離 |
| `source_event_range` | Optional | どの event 範囲から導いた view か | replay / validation 補助 |

### 12.3 Status contract 原則

* current status は derived view 候補である。
* event history を置き換えない。
* `completion_claim_status` と `human_acceptance_status` を分離する。
* `accepted_by_human_pm` と Formal Approval を分離する。
* status file だけを監査 source にしない。
* source event へ戻れるようにする。
* Human PM acceptance を AI が自動生成しない。

## 13. Human PM controlled artifact boundary

### AI 生成・更新候補

* coordination plan draft
* handoff request
* event record
* current status candidate
* coordination summary
* checkpoint request

### Human PM controlled

* start / scope decision
* proceed / proceed_with_conditions
* request_revision
* request_missing_evidence
* defer
* stop
* reject
* Formal Approval
* `approval.json`
* External Executor への最終投入判断

### 境界原則

* AI は Human PM の判断を推測して記録しない。
* Human PM decision は reference で接続する。
* AI が `approval.json` を生成・更新しない。
* checkpoint request と checkpoint result を分離する。
* Human PM acceptance と Formal Approval を分離する。
* coordination artifact の `ready` を approval と扱わない。

承認境界の再確認:

* Handoff accepted by receiver ≠ Human PM acceptance
* Handoff completed ≠ coordination accepted
* Coordination artifact generated ≠ Formal Approval
* Coordination status ready ≠ Formal Approval
* Human PM checkpoint reference ≠ approval.json
* Next prompt candidate ≠ execution authorization
* Human PM final authority remains required

## 14. Validation principles

今回 validation code は作らないが、Schema 化前の validation 原則は明文化する。

### 14.1 Structural validation 候補

* required field presence
* type candidate consistency
* ID uniqueness
* valid reference format
* timestamp format
* allowed status vocabulary
* schema version presence

### 14.2 Semantic validation 候補

* `from_role` と `to_role` が同一ではない、または例外理由がある。
* `required_inputs` が揃う前に `accepted` へ進まない。
* `expected_outputs` が空でない。
* `acceptance_checks` が空でない。
* `forbidden_actions` が明示される。
* `completed_by_assignee` 前に expected output reference がある。
* Human PM dependent transition に checkpoint reference がある。
* scope と artifact output の逸脱を検出する。
* silent substitution を検出する。
* missing evidence を success へ丸めない。

### 14.3 Cross-artifact validation 候補

* plan の role assignment と handoff role が一致する。
* handoff ID が event から参照可能である。
* status の `latest_event_id` が存在する。
* summary の source ref が存在する。
* Human PM reference が AI 生成 event だけを指していない。
* existing Governance artifact reference が存在する。

## 15. Versioning and compatibility

原則:

* `schema_version` を各 machine-readable artifact に持つ。
* version の具体形式は候補として扱う。
* breaking / non-breaking change の考え方を分ける。
* unknown field を読者側で安全に無視または保持できる余地を残す。
* required field 追加は old reader 互換性へ影響する。
* old reader / new writer 互換を意識する。
* migration は後続 Task へ defer する。
* artifact name と schema version を混同しない。
* historical JSONL record を書き換えない。

整理:

| Topic | Principle |
| --- | --- |
| breaking change | required field 削除、意味変更、status 語彙破壊など |
| non-breaking change | optional field 追加、details の拡張、metadata 的拡張など |
| unknown field | reader は即失敗より保守的 read を優先候補とする |
| JSONL history | 過去 record は immutable とし migration rewrite しない |
| artifact name | `coordination_events.jsonl` という名前と `schema_version` は独立に扱う |

## 16. Mutability and retention matrix

| Artifact | Create timing | Update policy | Append-only | Derived | Retention expectation | Deletion / cleanup rule |
| --- | --- | --- | --- | --- | --- | --- |
| `coordination_plan.json` | run 開始前 | 原則不変。改訂時は superseding revision | no | no | run trace として保持 | cleanup は Human PM controlled operation 候補 |
| `handoff_records.jsonl` | handoff 発生時 | 新規行追加のみ | yes | no | delegation / block / supersede 履歴を保持 | 成功だけ残して削除しない |
| `coordination_events.jsonl` | event 発生時 | 新規行追加のみ | yes | no | audit / replay / validation 用に保持 | correction でも過去行削除しない |
| `coordination_status.json` | 初回 derived 時 | 上書き可。再生成可能にする | no | yes / current view | current state 把握用 | source event から再生成可能なら cleanup 可能候補 |
| `coordination_summary.md` | review 向けに生成時 | 再生成 / 更新可 | no | yes | Human PM 読解用に保持 | source artifact から再生成可能にする |

必須原則:

* audit event を上書きしない。
* handoff history を削除して成功だけ残さない。
* superseded record も保持する。
* current view は再生成可能にする。
* derived Markdown は source artifact から再生成可能にする。
* secret や raw response を retention 対象にしない。
* cleanup は Human PM-controlled operation 候補とする。
* production retention policy は今回決めない。

## 17. Privacy and prohibited content

artifact へ保存しないもの:

* raw prompt
* raw response
* system prompt
* API token
* secret
* `.env`
* password
* private key
* unnecessary personal data
* unrestricted external URL
* production credential
* hidden chain-of-thought
* model-internal reasoning

保存可能候補:

* short human-readable rationale
* structured decision reason
* source artifact reference
* evidence summary
* known unknown
* risk flag
* retry / escalation reason

重要原則:

* reasoning summary と raw chain-of-thought を区別する。
* 必要最小限の説明だけを保存する。
* reference 先にも秘密情報を置かない。

## 18. Standard handoff example

現在の PoC に即した概念例を示す。

### 18.1 coordination_plan 上の role assignment 例

```json
{
  "coordination_run_id": "coord-run-001",
  "task_id": "TASK-20260714-001",
  "role_assignments": [
    {
      "role": "Coordination Controller",
      "responsibility": "plan declaration, handoff, checkpoint orchestration"
    },
    {
      "role": "QA AI",
      "responsibility": "diff and test evidence review, QA review note creation"
    }
  ],
  "human_pm_checkpoints": [
    "start_gate",
    "final_decision_gate"
  ]
}
```

### 18.2 handoff request 例

```json
{
  "handoff_id": "handoff-qa-001",
  "from_role": "Coordination Controller",
  "to_role": "QA AI",
  "objective": "External Executor の変更差分とテスト結果を確認し、QA review note を作成する",
  "scope": {
    "in_scope": [
      "git diff reference review",
      "test result reference review",
      "QA review note draft"
    ],
    "out_of_scope": [
      "code change",
      "approval judgment",
      "next prompt adoption"
    ]
  },
  "required_inputs": [
    "runtime reference",
    "evidence reference",
    "git diff reference",
    "test result reference",
    "acceptance criteria"
  ],
  "expected_outputs": [
    "qa_review_note reference",
    "unresolved issues",
    "missing evidence",
    "completion_claim"
  ],
  "acceptance_checks": [
    "source artifact traceability exists",
    "missing test evidence is not hidden",
    "QA note does not claim approval"
  ],
  "forbidden_actions": [
    "code modification",
    "approval.json update",
    "next prompt injection",
    "Formal Approval"
  ],
  "status": "requested"
}
```

### 18.3 receiver accept / blocked 例

* accept 例: assignee である QA AI が required input を確認し、`accepted` に進む
* blocked 例: assignee である QA AI が `test result reference` の欠落を検知し、`blocked` として `blocked_reason="required test evidence missing"` を記録する

### 18.4 completion claim 例

```json
{
  "handoff_id": "handoff-qa-001",
  "status": "completed_by_assignee",
  "completion_claim": {
    "claim": "QA review note draft completed",
    "artifact_refs": [
      "qa_review_note.md"
    ],
    "unresolved_issues": [
      "integration test evidence missing"
    ]
  }
}
```

この例では、QA AI が assignee として `completion_claim` を作成し、Coordination Controller 側の requester または明示された controller が必要に応じて `verified_by_requester` へ進める。

### 18.5 event 記録と status view 反映

* `coordination_events.jsonl` に `handoff_requested` → `handoff_accepted` → `handoff_completed` を append-only 記録する。
* `coordination_status.json` には `active_handoff_ids` から handoff を外し、`known_unknowns` と `open_conflicts` を current view として反映する。
* これは Human PM acceptance ではない。

### 18.6 承認境界

* QA AI の `completion_claim` は assignee 側完了主張にすぎない。
* assignee accept は Human PM acceptance ではない。
* QA note 生成は Formal Approval ではない。

## 19. Anti-artifact-sprawl decision

artifact を増やしすぎないため、次を判断基準とする。

* minimal core set を優先する。
* role_execution / retry / conflict などは、まず `handoff_records.jsonl` または `coordination_events.jsonl` で表現可能か確認する。
* 独立 artifact 化は、所有者・更新頻度・retention・validation が明確に異なる場合だけ行う。
* Human PM 向け summary は derived とする。
* existing Governance artifact を複製しない。
* 将来の DB 化を理由に今から細分化しすぎない。

## 20. Design decisions and deferred decisions

### 20.1 今回確定する design decisions

* minimal core artifact family
* source of truth / derived view 分離
* append-only history
* handoff field catalog
* event field catalog
* status view field catalog
* Human PM controlled boundary
* reference-first design
* no raw prompt / response
* no silent substitution
* completion claim と Human acceptance の分離

### 20.2 Deferred decisions

* JSON Schema
* exact type
* UUID / ULID 等の ID 形式
* directory structure
* file naming の最終確定
* generator / CLI
* cross-file validator
* event replay
* migration
* database
* message queue
* runtime SDK
* retry 回数
* retention 期間
* PM cockpit UI

## 21. Recommended follow-up backlog

推奨の follow-up 候補:

```text
Sprint 15 Task 3:
Coordination state machine, dependency, retry, and escalation design

Sprint 15 Task 4:
Manual coordination scenario and sample artifacts

Sprint 15 Task 5:
Minimal guarded coordination implementation plan
```

必要に応じて、次を挟む候補もある。

```text
Optional Task:
Handoff / coordination artifact schema design
```

ただし、Task 番号・順序は Human PM が最終決定する。今回 Schema は作成しない。

## 22. Safety boundary / non-goals

以下を再掲する。

* Human PM を置き換えない。
* 自動承認しない。
* `approval.json` を AI が生成・更新しない。
* External Executor を自動起動しない。
* next prompt を自動投入しない。
* commit / push / merge / PR 作成を行わない。
* Azure / SaaS / DB / production operation を行わない。
* 実 API / LLM 呼び出しを行わない。
* Schema / generator / CLI / runtime を追加しない。
* raw prompt / raw response / system prompt / secret / token / `.env` を保存しない。
* unknown / missing evidence を low risk へ丸めない。
* AI の完了報告だけで完了扱いしない。
* Human PM final authority remains required。

## 23. Completion criteria

本設計文書の完了条件を次のとおり確認する。

* handoff contract candidate が定義されている。
* coordination plan contract candidate が定義されている。
* coordination event contract candidate が定義されている。
* coordination status contract candidate が定義されている。
* minimal core artifact family が定義されている。
* source of truth と derived view が分離されている。
* append-only と mutable が区別されている。
* Human PM controlled artifact boundary が明確である。
* identifier / reference strategy が定義されている。
* validation principles が定義されている。
* versioning / compatibility が定義されている。
* mutability / retention が定義されている。
* prohibited content が定義されている。
* anti-artifact-sprawl decision がある。
* requester / assignee の actor semantics が、handoff status、field producer、標準例で一貫している。
* JSON Schema / implementation を追加していない。
* External Executor 自動起動を含まない。
* 自動承認を含まない。

この文書は、Task 1 の coordination design を置き換えるものではなく、将来の handoff Schema / coordination artifact Schema / generator / runtime の入力設計として接続する design-only 文書である。
