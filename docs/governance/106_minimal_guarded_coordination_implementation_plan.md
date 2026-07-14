# Minimal Guarded Coordination Implementation Plan

> この文書は Human PM 向けの日本語 canonical 文書です。
> Sprint 15 / Phase 4 Task 5 の docs-only 成果物として、Task 1〜4 で確定した coordination 設計を、Phase 4 後半の実装・検証サブフェーズへ移すための最小 guarded implementation plan に固定します。
> この文書自体は approval / execution authorization ではなく、Human PM final authority を置き換えません。

## 1. 文書の目的と status

この文書は Sprint 15 / Phase 4 Task 5 の docs-only 成果物です。

目的は次のとおりです。

* Sprint 15 Task 1〜4 の design / validation 結果を、Phase 4 後半で実装・検証可能な最小計画へ変換する。
* 何を最小実装とするか、どの順序で実装するか、どこで Human PM が必ず止めるかを固定する。
* 何をまだ自動化しないか、どの test で fail-closed を証明するか、Phase 4-B〜D をどの Task に分割するかを canonical planning document として確定する。

明示事項:

* 今回は実装しない。
* approval / execution authorization ではない。
* Human PM final authority を維持する。
* Task 1〜4 の vocabulary と boundary を再設計しない。
* この文書の完了により、Sprint 15 Task 1〜5 から成る `Phase 4-A` が完了可能な状態を作る。

## 2. Planning assumptions

本計画は次の前提を固定する。

* local filesystem only
* deterministic / no-LLM first
* no external SaaS
* no DB
* no production
* no actual parallel agent runtime
* no automatic retry execution
* no External Executor invocation
* manual Human PM input
* existing artifacts を最大限再利用
* append-only events + derived status
* Task 4 sample を first executable fixture 候補とする

補足:

* 上位 roadmap は、`Phase 4-A` = Sprint 15 Task 1〜5、`Phase 4-B` = 共通契約と検証機能、`Phase 4-C` = 安全な協調制御、`Phase 4-D` = 一連の協調フロー実行検証、`Phase 5` = Human PM が機長となる半自律 AI チームの最終マイルストーン、で固定する。
* 実装開始時点でも Task 4 sample bundle は fixture 扱いとし、LLM や real executor の代替にしない。
* `coordination_events.jsonl` 相当の event history を source of truth とし、`coordination_status.json` 相当は status projector による derived view とする。
* Schema、validator、writer、guard、controller、deterministic integration test は `Phase 4-B〜D` に属し、上位 `Phase 5` そのものではない。

## 3. Current repository capability map

以下は README、現行 module、限定的な source 確認に基づく observed status である。ファイル名だけではなく、確認できた関数・責務に基づいて分類する。

| Capability | Current file / module | Observed status | Reusable | Gap | Evidence | Confidence |
| --- | --- | --- | --- | --- | --- | --- |
| workflow entry point | `orchestrator/main.py`, `orchestrator/workflow.py` | implemented | yes | coordination 専用 entry point ではない | `Sprint1Workflow.run()` が実行フローを起動 | High |
| AgentRuntime / execution mode | `agents/agent_runtime.py` | implemented | yes | coordination-specific runtime abstraction は未分離 | `MockAgentRuntime`, `AgentRuntime`, `create_agent_runtime_from_config()` | High |
| artifact persistence | `stores/task_store.py` | implemented | partial | JSON の単純上書きのみ。atomic write / coordination family 未対応 | `TaskStore.write_json()` | High |
| evidence persistence | `governance/external_executor_converter.py` | partially implemented | partial | coordination evidence ref / validation / reference object 共通化がない | `build_evidence()`、converter 出力群 | Medium |
| audit append | `stores/audit_logger.py` | implemented | partial | coordination event vocabulary、projection、guard failure record がない | `AuditLogger.log()` が JSONL append を実施 | High |
| approval boundary | `tools/approval_manager.py` | partially implemented | partial | file-based controlled input ではなく、coordination decision ref と `approval.json` 分離が未実装 | `ApprovalManager.prompt()` | High |
| QA output | `governance/qa_review_note_generator.py`, `agents/qa_agent.py` | implemented | yes | coordination handoff / state 接続がない | `generate_qa_review_note()`, `QAAgent.generate_report()` | High |
| Policy output | `governance/policy_review_note_generator.py` | implemented | yes | coordination guard / escalation への直接接続がない | `generate_policy_review_note()` | High |
| Summary output | `governance/artifact_summary_generator.py` | implemented | yes | coordination summary とは別 artifact family | `generate_artifact_summary()` | High |
| PM briefing | `governance/pm_review_briefing_generator.py` | implemented | yes | coordination-specific PM checkpoint model は未接続 | `generate_pm_review_briefing()` | High |
| next prompt candidate | `governance/next_prompt_generator.py` | implemented | partial | coordination acceptance 後の guarded handoff model が未接続 | `generate_next_prompt_draft()` | High |
| coordination plan | docs only | design-only | as fixture only | machine-readable contract / writer / validator がない | `docs/governance/103...`, Task 4 sample `coordination_plan.json` | High |
| handoff history | docs only | design-only | as fixture only | JSONL writer / validator / requester-assignee guard がない | `docs/governance/103...`, Task 4 sample `handoff_records.jsonl` | High |
| coordination event history | `stores/audit_logger.py` + docs only | partially implemented | partial | coordination event type, cause chain, replay semantics がない | `audit_log.jsonl` append はあるが coordination event schema は未実装 | Medium |
| coordination status projection | docs only | design-only | as fixture only | status projector / replay / consistency validator がない | `docs/governance/103...`, Task 4 sample `coordination_status.json` | High |
| transition guard evaluation | docs only | design-only | no | guarded transition evaluator がない | `docs/governance/104...` に設計のみ | High |
| dependency evaluation | docs only | design-only | no | dependency taxonomy / evaluation engine がない | `docs/governance/104...` に設計のみ | High |
| retry / escalation evaluation | docs only | design-only | no | bounded retry policy evaluator / escalation recorder がない | `docs/governance/104...` に設計のみ | High |
| Human PM decision adapter | `tools/approval_manager.py` | partially implemented | limited | manual decision reference loader ではなく interactive approval prompt に寄っている | approve / reject / request_changes / deferred 入力のみ | Medium |
| External Executor boundary | `governance/external_executor_input_builder.py`, `governance/external_executor_converter.py` | partially implemented | partial | coordination handoff port / disabled NoOp / execution authorization 分離がない | input builder / converter はあるが起動境界の adapter はない | Medium |

現時点の結論:

* workflow、AgentRuntime、artifact/audit 保存、QA / Policy / Summary / PM briefing / next prompt draft は再利用可能な土台がある。
* coordination plan、handoff、event history、status projector、guard evaluator、dependency evaluator、retry / escalation evaluator は design-only であり、Phase 4-B〜D の実装対象である。
* Human PM decision と External Executor boundary は既存資産を参考にできるが、そのまま流用は不可である。

## 4. Minimal guarded vertical slice

Phase 4-B〜D で段階的に完成させる 1 本の minimal guarded vertical slice を次に固定する。

```text
Task 4 sample plan を入力
↓
contract / reference validation
↓
state_transition_requested event を append
↓
state transition guard 評価
↓
allow の場合:
  state_transition_applied event を append
block の場合:
  state_transition_blocked / escalation event を append
↓
append 済み event history から coordination_status を project
↓
Human PM checkpoint で停止
↓
manual decision reference 読込
↓
Human PM decision も request → guard → apply の順序で評価
↓
accepted_by_human_pm まで更新
↓
next prompt candidate reference を記録
↓
external_handoff_requested を記録
↓
External Executor は起動せず終了
```

固定条件:

* LLM を呼ばない。
* specialist AI を実行しない。
* Task 4 sample output を fixture として扱う。
* Human PM decision は manual test fixture / controlled input とする。
* External Executor は `not_started` とする。
* Formal Approval を扱わない。
* production side effect を起こさない。
* `state_transition_applied` を guard 成功前に append しない。
* guard failure を silent discard しない。
* request / applied / blocked を区別する。
* event append 失敗時は status を project しない。
* projector は applied event だけを state change として扱う。
* requested / blocked event だけで state を進めない。

この vertical slice の完了イメージ:

* event history から `accepted_by_human_pm` と post-acceptance informational event を両立して再生できる。
* `external_handoff_requested` を記録しても `current_state` は `accepted_by_human_pm` のまま維持できる。
* Human PM checkpoint を自動通過しない。
* NoOp / disabled executor boundary を越えない。

## 5. Minimum component set

最小構成は次の 15 component に固定する。`artifact writer`、`Append-only handoff writer`、`append-only event writer` は統合しない。Coordination Controller も万能 class にしない。

| Component | Single responsibility | Input | Output | Must not do | Depends on | Phase 4 task |
| --- | --- | --- | --- | --- | --- | --- |
| Coordination contract models | coordination artifact の machine-readable 形を表す | schema / fixture definition | typed in-memory model | runtime 実行、I/O | schema strategy | Phase 4-B Task 1 |
| Artifact loader | plan / handoff / status / decision fixture 読込 | file path | parsed artifact | state 判断、auto-fix | models | Phase 4-B Task 2 |
| Artifact writer | plan / status / summary 等の non-event artifact 書込 | artifact model | JSON / MD file | handoff/event append、state 遷移判断、append-only history overwrite、人手 decision input 更新 | models | Phase 4-C Task 1 |
| Append-only handoff writer | handoff status record を 1 record ずつ append する | validated handoff record | appended JSONL record | existing history rewrite、state transition 独断、Human PM acceptance / Formal Approval の handoff status 化 | models, handoff validator | Phase 4-C Task 1 |
| Append-only event writer | event history に 1 record ずつ追記 | event model | appended JSONL record | status overwrite、history rewrite、generic artifact overwrite | models | Phase 4-C Task 1 |
| Handoff validator | handoff contract / actor / status 整合確認 | handoff records, plan | validation result | Human PM decision 代行 | schema, reference validator | Phase 4-B Task 2 |
| Reference validator | reference object の妥当性確認 | reference objects | pass / fail + issue list | path 解決の自動補完、network access | schema | Phase 4-B Task 2 |
| State transition guard evaluator | allowed transition と guard 判定 | current state, event intent, evidence refs | allow / block result | state を黙って進める | models, validators | Phase 4-C Task 2 |
| Dependency evaluator | dependency の充足 / blocked / waived 候補判定 | plan dependencies, refs, decisions | dependency evaluation | retry 実行、waiver 推測 | reference validator | Phase 4-C Task 2 |
| Status projector | event / handoff history から current status を導出 | plan, events, handoffs | `coordination_status` view | event history を source 置換 | writer semantics | Phase 4-C Task 1 |
| Escalation recorder | escalation を event と evidence に落とす | validation / guard failures | escalation event / issue record | Human PM judgment 代筆 | event writer | Phase 4-C Task 3 |
| Manual Human PM decision adapter | file-based controlled decision input を検証して読む | decision input / decision reference | validated decision object | default proceed、timeout pass、approval.json 生成、decision input の生成 / 更新 | reference validator | Phase 4-C Task 3 |
| Coordination summary renderer | Human PM readable summary を render | plan, status, events, refs | `coordination_summary.md` | source of truth 化、judgment 代筆 | status projector | Phase 4-C Task 4 |
| Guarded coordination service / controller | vertical slice 全体の順序制御 | fixtures, validators, projector, adapter | deterministic coordination run result | specialist 実行、LLM 呼び出し、executor 起動 | above components | Phase 4-C Task 4 |
| Test fixtures and deterministic test harness | Task 4 sample と negative fixture 群を固定する | sample bundle, manual decisions | reproducible tests | live API / live runtime | all components | Phase 4-B Task 1 / Phase 4-D Task 1 |

### writer policy inheritance

* `coordination_plan`
  * Start Gate 後は in-place overwrite しない。
  * `revision` / `supersedes` で新 version を作る。
* `handoff_records.jsonl`
  * `Append-only handoff writer` のみが追記する。
  * generic Artifact writer で上書きしない。
  * Human PM acceptance や Formal Approval を handoff status へ混入させない。
* `coordination_events.jsonl`
  * append-only event writer だけが追記する。
  * rewrite を禁止する。
* `coordination_status`
  * derived view とする。
  * atomic replace 候補とする。
  * source of truth にしない。
* `coordination_summary`
  * derived view とする。
  * 再生成可能とする。
* Human PM decision input
  * `read-only controlled input` とする。
  * Artifact writer / Controller は生成・更新しない。

## 6. Proposed repository placement

既存 repo の naming convention を優先しつつ、flat module の増殖を避ける候補を次のように整理する。今回は候補のみで、directory / file は作らない。

### 推奨配置候補

| Area | Candidate placement | Rationale |
| --- | --- | --- |
| models | `governance/coordination/models.py` または `governance/coordination/models/` | 既存 `governance/` namespace を継承しつつ coordination concern を分離しやすい |
| validators | `governance/coordination/validators.py` または `governance/coordination/validators/` | 既存 generator 群と混在させずに safety layer を独立化できる |
| handoff writer | `governance/coordination/handoff_writer.py` | append-only handoff history の責務を event writer と分離できる |
| event writer | `governance/coordination/event_writer.py` | append-only 履歴責務を単独化できる |
| status projector | `governance/coordination/status_projector.py` | event history source-of-truth を明示しやすい |
| controller / service | `governance/coordination/service.py` または `controller.py` | Coordination Controller を狭い orchestration service として配置しやすい |
| fixtures | `examples/governance/coordination/` または `examples/coordination/` | 既存 `examples/governance/` 文脈との整合 |
| tests | `tests/test_coordination_*.py` または `tests/coordination/` | 既存 test naming を保ちつつ段階的追加が可能 |
| docs / samples | `docs/governance/` と `docs/governance/samples/` を継続利用 | canonical docs と sample fixture の既存導線を維持 |
| schemas | `schemas/governance/coordination/` | 既存 `schemas/governance/` 配下へ寄せるのが自然 |

推奨判断:

* Python 側は `governance/coordination/` の subpackage 候補を第一推奨とする。
* test は既存の flat `tests/test_*.py` でも開始可能だが、Phase 4-B〜D が 8 Task に分かれるため `tests/coordination/` への分離候補を併記する。
* fixture は Task 4 sample を first executable fixture として再利用し、複製を最小化する。

## 7. Contract and Schema strategy

推奨結論は次のとおりとする。

```text
Phase 4-B Task 1 で machine-readable contract / Schema を先に作る
↓
validator と Python model を Schema へ整合させる
```

判断理由:

* current capability gap の大半が coordination artifact contract 不在に起因する。
* state / handoff / event / status / reference object の vocabulary drift を最初に止める必要がある。
* deterministic / no-LLM first で進めるには、fixture・validator・projector が同じ contract を前提にする必要がある。

詳細方針:

| Topic | Recommendation |
| --- | --- |
| JSON Schema first か | **Yes**。Phase 4-B Task 1 で Schema first を採用する |
| Python model との関係 | Python 側は stdlib 中心の dataclass / TypedDict / manual validation を第一候補とし、Schema を canonical source にする。Pydantic 導入は今回必須ではない |
| artifact version | 各 machine-readable artifact に `schema_version` を持たせる |
| reference object の最小共通形 | Phase 4-B Task 1 で最小共通 field を固定し、全 artifact で再利用する |
| Human PM decision contract | `human_pm_decision_input` と `human_pm_decision_reference` を first-class Schema / fixture 対象とし、decision input の required field / primitive type / outcome enum / actor role field / timestamp / revision / source_kind の構造を固定する |
| enum 固定の範囲 | 102〜105 で使用・検証された state / handoff / Human PM outcome と event candidate を入力に、Phase 4-B Task 1 で v1 enum の最終固定範囲を決める |
| unknown field policy | minimal guarded slice では coordination artifact family に対して strict allowlist を基本とし、unknown field は validator failure とする |
| backwards compatibility | additive extension は将来 version bump 前提。Phase 4-B〜D では v1 strictness を優先する |
| JSONL record validation | line-by-line Schema validation + event_id uniqueness + append-order / cause-chain / source range consistency を標準化する |
| schema migration | 今回対象外 |

補足:

* unknown field を広く許すと、fail-closed より drift 許容が先に立つため、Phase 4-B〜D の最小 slice では採らない。
* referenced external artifact には strict schema を適用せず、coordination artifact family 側で reference-only validation を行う。
* 102〜105 の candidate vocabulary と、Phase 4-B Task 1 で final 固定する enum は同一語彙集合と決め打ちしない。
* `Schema上actor_roleがHuman PM ≠ Human PM authorityが証明された` を明示し、semantic proof は Phase 4-B Task 2 以降へ分離する。

### Task boundary split

| Area | Phase 4-B Task 1: Schema and fixtures | Phase 4-B Task 2: Validators |
| --- | --- | --- |
| Primary target | JSON Schema、fixture normalization、schema-aligned model candidate | reference resolution、semantic / cross-artifact validators |
| Covers | `schema_version`、required field、type、enum、`additionalProperties` / unknown field policy、structural format、schema-level positive / negative fixtures、`human_pm_decision_input`、`human_pm_decision_reference`、actor role field 構造、timestamp / revision / `source_kind` field 構造 | allowlisted root / path traversal / root confinement、Human PM controlled source provenance、cross-artifact ID 整合、handoff actor validation、decision reference existence / checkpoint 一致、event / status relationship |
| Can confirm | invalid enum、missing required field、invalid primitive type、forbidden additional field、malformed reference object structure、invalid decision input structure | missing decision ref、unsafe path、Human PM root 外、stale revision、cross-artifact mismatch |
| Must not do | semantic proof としての Human PM authority 確認、filesystem reference resolution、reference 先存在確認、root confinement / path traversal 判定、Human PM provenance 判定、cross-artifact ID 整合、decision ref と checkpoint の意味整合、OS permission / signature verification | schema vocabulary 再設計、fixture structure drift 許容 |

## 8. Reference object strategy

Task 4 の C finding を踏まえ、最小 reference object 候補を次に固定する。

`human_pm_decision_reference` は Phase 4-B Task 1 で machine-readable contract を固定し、semantic な provenance / root confinement 検証は Phase 4-B Task 2 で扱う。

### field candidate

```text
ref_id
ref_type
relative_path
artifact_id
revision
required
availability
source_kind
provenance_candidate
```

### reference object 原則

* reference path は normalize する
* `..` による base root 外への escape を拒否する
* absolute path を拒否する
* Windows drive-qualified path を拒否する
* UNC path を拒否する
* URI scheme / arbitrary URL を拒否する
* missing を表現可能にする
* Human PM reference と AI artifact reference を区別可能にする
* secret を含めない
* path だけを identity にしない
* ref_type ごとに allowlisted base root 候補を持つ
* resolve 後の path が allowlisted repository root / artifact root 内にあることを確認する
* symlink / junction を介した root 外 escape を拒否する候補を持つ
* missing path と unsafe path を別の validation result として扱う
* validator は path を自動補完・自動修正しない

### 推奨の意味分担

| Field | Purpose | Notes |
| --- | --- | --- |
| `ref_id` | 参照そのものの識別子 | path だけに依存しない |
| `ref_type` | `human_pm_decision_ref` / `ai_artifact_ref` / `source_artifact_ref` などの種別 | actor / authority 境界を分離しやすい |
| `relative_path` | repository root 基準または artifact root 基準の相対 path | normalize と root confinement 判定の入力。absolute path を禁止 |
| `artifact_id` | 参照先 artifact の論理 ID | file rename と identity を分離 |
| `revision` | stale 判定用 revision | sample fixture でも optional candidate |
| `required` | hard dependency かどうか | missing 時 fail-closed 判定に使用 |
| `availability` | `available` / `missing` / `unknown` / `not_applicable` 候補 | missing silent ignore を防ぐ |
| `source_kind` | `human_pm_controlled_input` / `artifact_directory` / `test_fixture` などの入力境界候補 | authority source を actor 文字列と分離する |
| `provenance_candidate` | controlled source, fixture, CLI injection 等の provenance 候補 | provenance 不明を fail-closed にしやすい |

### allowlisted base root candidate

| `ref_type` example | Allowed base root candidate | Notes |
| --- | --- | --- |
| `human_pm_decision_ref` | dedicated Human PM-controlled input root | 通常 artifact directory と分離する |
| `ai_artifact_ref` | coordination artifact root | AI / controller 生成 artifact 用 |
| `source_artifact_ref` | repository allowlisted docs / examples root | repo 内 fixture / docs 参照用 |

補足:

* Human PM decision reference は `ref_type` と controlled source の両方で AI artifact と区別する。
* `availability=missing` を許容することで、missing evidence を success へ丸めずに保持できる。
* `root confinement` と `path traversal` 防止は Phase 4-B Task 2 validator の責務とし、Phase 4-B Task 1 Schema では構造だけを固定する。
* 今回 Schema は作らないが、Phase 4-B Task 1 の first-class contract 候補として固定する。

## 9. State and event implementation strategy

実装戦略は次を推奨する。

### 基本方針

* event history が source of truth
* handoff history も append-only source として保持する
* status は event から projection
* state transition request / apply / block を論理的に分離する
* fail-closed guard を採用する
* deferred origin を保持する
* post-acceptance informational event を許可する
* terminal / non-terminal interpretation を run state と supplemental owner semantics で分離する
* replay candidate を前提にする
* duplicate event detection を行う
* stale revision handling を行う

### C finding に対する推奨確定

```text
accepted_by_human_pm は coordination decision state
external_handoff_requested は post-acceptance informational event
current_state は accepted_by_human_pm のまま
current_owner は Human PM または none に単純化せず、
owner semantics を別 field へ分ける候補を検討
```

候補 field:

```text
decision_owner
next_action_owner
```

### implementation notes

| Topic | Recommendation |
| --- | --- |
| handoff history | `handoff_records.jsonl` は `Append-only handoff writer` が 1 record ずつ追記し、requester / assignee / actor validation 済み record だけを受け取る |
| event history | append-only JSONL を維持し、訂正は correction / superseding event で表す |
| status projection | `latest_event_id`、`source_event_range`、handoff/event record の ID / reference traceability を必須候補とする |
| transition request / apply / block | Event vocabulary 上は `state_transition_requested` / `state_transition_applied` / `state_transition_blocked` を区別し、`state_transition_applied` は guard success 前に append しない |
| fail-closed guard | required decision ref 不足、confirmed forbidden action、non-waivable block では進行を止める |
| deferred origin | defer した checkpoint / source state を保持する |
| post-acceptance event | `external_handoff_requested` は accepted 後でも記録可能。ただし state 自体は進めない |
| current owner semantics | `current_owner` 1 field では曖昧なため、将来 `decision_owner` / `next_action_owner` の分離候補を残す |
| replay candidate | event history から status を deterministic に再生成できることを completion definition に含める |
| duplicate event detection | `event_id` uniqueness、same-caused-by duplication、same transition duplication を検出候補とする |
| stale revision handling | plan revision / referenced artifact revision と projector 入力を照合し、不一致なら block or revision 要求 |

### sequencing rule

```text
input plan / decision intent
↓
contract / reference validation
↓
state_transition_requested を append
↓
guard evaluation
↓
allow の場合のみ state_transition_applied を append
block の場合は state_transition_blocked / escalation を append
↓
append 成功済み event history から coordination_status を project
```

補足:

* requested / blocked event だけでは state を進めない。
* projector は applied event だけを state change として扱う。
* `Append-only handoff writer` は handoff status を append するが、Human PM acceptance や Formal Approval を handoff history に書かない。
* guard failure は event 化して残し、silent discard しない。
* event append が失敗した場合、status は project しない。
* Human PM decision 受理時も同じ request → guard → apply の順序を使う。

## 10. Human PM decision adapter

Human PM decision adapter は、意思決定を行うのではなく **明示入力を検証して読み込むだけ** とする。

前提 contract:

* adapter が読む `human_pm_decision_input` / `human_pm_decision_reference` の machine-readable structure は Phase 4-B Task 1 で固定する。
* authority の semantic proof、controlled root、provenance の意味検証は Phase 4-B Task 2 以降で扱う。

明示原則:

* `actor field validation alone is not proof of Human PM authority`

### 要件

* manual / file-based controlled input
* Human PM-controlled input channel / location から明示的に渡された入力だけを受理する
* dedicated Human PM-controlled input directory / explicit CLI injection / test-controlled fixture を最小候補とする
* accepted outcome vocabulary を固定
* decision reference validation
* actor validation
* timestamp / revision
* source kind / provenance candidate を保持する
* no inferred decision
* no default proceed
* timeout による自動通過禁止
* `approval.json` と分離
* External Executor authorization と分離
* cryptographic signature / OS permission enforcement は Phase 4-B〜D の対象外とし、`Phase 5 readiness` 後の deferred decision としてよい

### accepted outcome vocabulary

```text
proceed
proceed_with_conditions
request_revision
request_missing_evidence
defer
stop
reject
```

### adapter の責務境界

| Do | Must not do |
| --- | --- |
| relative-path decision ref を読み込む | Human PM judgement 本文を生成する |
| actor、timestamp、revision、decision vocabulary を検証する | actor 文字列だけで Human PM authority を証明済みとみなす |
| controlled source、allowlisted Human PM input root、provenance candidate を検証する | default で `proceed` 扱いする |
| provenance 不明 / AI 生成 / 通常 artifact directory 由来を fail-closed にする | timeout で自動通過させる |
| missing / malformed decision ref を fail-closed にする | `approval.json` を流用して coordination acceptance と混同する |
| `approval.json` と分離した decision input を扱う | External Executor authorization を兼ねる |

### controlled source boundary

* Coordination Controller、specialist AI、Artifact writer は Human PM decision input を生成・更新できない。
* decision reference は allowlisted Human PM input root だけを参照可能とする。
* valid actor でも controlled source を満たさない場合は fail-closed とする。
* provenance が不明・AI 生成・通常 artifact directory 由来なら fail closed とする。
* Human PM decision input は `approval.json` と引き続き分離し、External Executor authorization とも分離する。

## 11. External Executor boundary

minimal guarded slice では External Executor を呼ばない。到達点は handoff request artifact / event までとする。

### boundary rules

* implementation slice では External Executor を呼ばない
* handoff request artifact / event まで
* prompt 本文を自動送信しない
* execution token / credential を持たない
* production operation なし
* explicit Human PM action が別途必要
* future connector は port / adapter boundary 候補
* default implementation は NoOp / disabled 候補

### 推奨実装姿勢

* 初期実装では `NoOp executor boundary` または `disabled adapter` を明示し、意図的に `not_started` を返す。
* `external_handoff_requested` は informational event とし、authorization event ではない。
* next prompt candidate ref は記録できても、実送信 payload 生成は後続 phase へ送る。

## 12. Validation layers

以下の 8 層を最小 validation stack として採用する。A/B safety failure は fail closed とする。Phase 4-B Task 1 は主に Layer 2 まで、Phase 4-B Task 2 以降が Layer 3 以降を担う。

| Layer | Checks | Input | Failure result | Event / evidence | Blocks progression |
| --- | --- | --- | --- | --- | --- |
| 1. Syntax validation | JSON / JSONL / Markdown の読み取り可能性、UTF-8、基本 parse | raw files | parse error / invalid file | syntax error issue, invalid artifact ref | yes |
| 2. Schema validation | required fields、type、enum、schema_version、unknown field policy、reference object structure、`human_pm_decision_input` / `human_pm_decision_reference` structure | parsed artifacts | schema invalid | schema validation issue | yes |
| 3. Reference validation | path normalize、relative path、ref_type、required / availability、absolute path / drive path / UNC path / URI scheme 拒否、missing path と unsafe path の分離、root confinement、path traversal、防止、allowlisted root resolve、symlink / junction escape 候補 | reference objects | invalid reference / missing required ref / unsafe path | reference failure issue | yes |
| 4. Cross-artifact validation | IDs 一致、handoff/event/status 関係、latest_event_id、source_event_range、decision ref と checkpoint / revision 一致 | plan + handoff + events + status | cross-artifact inconsistency | inconsistency issue / evidence note | yes |
| 5. State-transition validation | allowed transition、required guard、decision ref presence、request / applied / blocked sequencing | current state + intended event | transition blocked | `state_transition_blocked` candidate | yes |
| 6. Authority validation | actor_role、requester / assignee、Human PM only transition、controlled source provenance | records + decision refs | authority mismatch | authority issue / escalation | yes |
| 7. Safety-boundary validation | no auto approval、no executor invocation、no silent substitution、non-waivable block | all coordination artifacts | stop-required / fail-closed | escalation / safety issue | yes |
| 8. Projection consistency validation | projector 出力と latest event / source range / external status / completion order 整合、applied event のみ state 変更として反映 | events + projected status | status divergence | projection inconsistency issue | yes |

補足:

* Phase 4-B Task 1 は malformed reference object structure と `human_pm_decision_input` の structural validation までは扱うが、filesystem resolution や provenance 判定は扱わない。
* Phase 4-B Task 2 は missing decision ref、unsafe path、Human PM root 外、stale revision、cross-artifact mismatch を fail-closed にする。

## 13. Test strategy

### Unit tests

* model / Schema validation
* ID uniqueness
* reference resolution
* handoff actor
* handoff history append
* transition guard
* dependency evaluation
* event append
* status projection
* Human PM actor validation
* Human PM controlled source provenance
* NoOp executor boundary

### Cross-artifact tests

* Task 4 sample bundle
* latest_event_id
* source_event_range
* completion / acceptance order
* post-acceptance event
* external status `not_started`

### Negative tests

### Task-boundary tests

* Phase 4-B Task 1 fixture では invalid enum、missing required field、invalid primitive type、forbidden additional field、malformed reference object structure、`human_pm_decision_input` / `human_pm_decision_reference` の positive / negative structural fixture を確認する。
* Phase 4-B Task 1 fixture では semantic proof としての Human PM authority 確認、filesystem reference resolution、reference 先存在確認、root confinement / path traversal 判定、Human PM provenance 判定、cross-artifact ID 整合、decision ref と checkpoint の意味整合を扱わない。
* Phase 4-B Task 2 validator では missing decision ref、unsafe path、Human PM root 外、stale revision、cross-artifact mismatch を確認する。

### Regression tests

* existing 292 tests を壊さない
* existing workflow behavior を変えない段階から始める

### test policy notes

* テスト数は固定しない。
* Phase 4-D Task 1 までは deterministic fixture-based test を中心にする。
* live network、LLM、real executor は test harness から外す。
* 現行 workflow への影響は feature flag / disabled-by-default path で隔離する。

## 14. Failure and rollback strategy

最小 slice の failure / rollback 方針は次のとおり。

* filesystem local artifact only
* atomic write 候補を採用
* append failure 時は state を進めない
* partial write 検出
* status 再生成
* event history を上書きしない
* invalid artifact quarantine 候補
* implementation feature flag
* existing workflow default unchanged
* rollback は新 coordination path の disable
* migration なし

補足:

* non-event artifact は temp file + replace の atomic write 候補を優先する。
* `coordination_plan` は Start Gate 後に in-place overwrite せず、revision / supersedes で新 version を作る。
* `handoff_records.jsonl` と `coordination_events.jsonl` は append-only history とし、generic writer による rewrite を禁止する。
* handoff append または event append が失敗した場合、status projector を走らせず、進行結果を採用しない。
* `coordination_status` は event history から再生成可能であることを rollback 前提とする。
* Human PM decision input は `read-only controlled input` とし、quarantine / 再検証の対象であっても controller や writer が更新しない。

## 15. Security and privacy plan

最小 slice でも次を厳守する。

* raw prompt 禁止
* raw response 禁止
* hidden chain-of-thought 禁止
* secret / token / `.env` 禁止
* unnecessary personal data 禁止
* relative path only では止めず、path normalization / root confinement / path traversal 防止を含める
* allowlist artifact types 候補
* output size limit 候補
* safe error message
* audit event redaction
* no network by default

### 実装指針

| Area | Plan |
| --- | --- |
| prohibited content | coordination artifacts へ `raw_prompt`, `raw_response`, `system_prompt`, `secret`, `token` 等の field を持ち込まない |
| path policy | reference validator で path normalize を行い、absolute path、drive-qualified path、UNC path、URI scheme を拒否し、`..`、symlink / junction による root 外 escape を防ぐ。validator は path を自動補完・自動修正しない |
| artifact allowlist | `coordination_plan`, `handoff_record`, `coordination_event`, `coordination_status`, `coordination_summary`, `human_pm_decision_ref` などを allowlist 候補とする |
| safe errors | validator / adapter は secret を含まない sanitized error だけを返す |
| audit redaction | event details には必要最小限の構造化理由のみ残し、本文や credential を複製しない |
| networking | default では無効。Phase 4-D 完了時点でも no network / no LLM を維持し、`Phase 5 readiness` でも再確認する |

補足:

* missing path と unsafe path は別種の validation result として記録する。
* decision reference は allowlisted Human PM-controlled input root のみを参照できるようにする。

## 16. Phase 4 Implementation Backlog

Phase 4-B〜D の backlog は依存順で次の 8 Task に固定する。

| Task | Goal | Files / components candidate | Entry criteria | Exit criteria | Primary tests | Safety boundary | Dependency | Estimated size |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Phase 4-B Task 1 | Coordination contract Schema and fixtures | schema candidates, models, Task 4 fixture normalization | Task 5 canonical plan 合意 | coordination artifact family の v1 contract、structural fixture、schema-aligned model candidate が固定される。`human_pm_decision_input` / `human_pm_decision_reference` を含む required field / type / enum / `additionalProperties` / malformed reference object structure を deterministic に判定できる | schema-level positive / negative fixtures | vocabulary drift を止める。semantic proof と filesystem resolution は実装しない | none | M |
| Phase 4-B Task 2 | Structural / reference / cross-artifact validators | artifact loader, reference validator, handoff validator | Phase 4-B Task 1 contract 固定 | reference resolution、allowlisted root / traversal、Human PM controlled source provenance、cross-artifact validation、decision reference existence / checkpoint 一致を deterministic に通す / fail させる | missing decision ref / unsafe path / stale revision / cross-artifact mismatch / Human PM root 外 tests | fail-closed validator、root confinement、path traversal 防止 | Phase 4-B Task 1 | M |
| Phase 4-C Task 1 | Append-only handoff / event writers and status projector | handoff writer, event writer, artifact writer, status projector | Phase 4-B Task 2 validator 完了 | `handoff_records.jsonl` を append-only で追記でき、`coordination_events.jsonl` を append-only で追記できる。generic Artifact writer が両 history を overwrite できず、append failure 時に derived status を進めない。handoff record と event record の ID / reference を追跡可能 | handoff history append / rewrite refusal / event append / projector / mutability tests | append-only writer 分離、history rewrite 禁止 | Phase 4-B Task 2 | M |
| Phase 4-C Task 2 | State transition guard and dependency evaluator | guard evaluator, dependency evaluator | Phase 4-C Task 1 projector 完了 | request → guard → applied / blocked の順序で allowed / blocked transition が deterministic に判定でき、`state_transition_applied` を guard success 前に append しない | guard / dependency / sequencing negative tests | stop-required fail-closed、requested / blocked だけで state を進めない | Phase 4-C Task 1 | M |
| Phase 4-C Task 3 | Manual Human PM decision adapter and escalation recording | decision adapter, escalation recorder | Phase 4-C Task 2 guard model 完了 | manual decision ref なしでは acceptance できず、actor だけでなく controlled source / provenance を検証し、Human PM decision input を read-only controlled input として扱う | actor / provenance / decision / escalation tests | no inferred decision、no authority spoofing | Phase 4-C Task 2 | S |
| Phase 4-C Task 4 | Minimal guarded coordination controller | controller / service, summary renderer, NoOp executor boundary | Phase 4-C Task 3 decision adapter 完了 | minimal guarded vertical slice が end-to-end で動き、request → guard → applied / blocked → projection の順序を守る。Human PM decision 受理も同順序で処理し、External Executor は起動しない | controller integration / ordering / projection tests | no specialist execution / no executor start | Phase 4-C Task 1-3 | M |
| Phase 4-D Task 1 | Task 4 scenario executable integration test | deterministic harness, sample bundle replay tests | Phase 4-C Task 4 vertical slice 完了 | Task 4 fixture を executable integration test として再生できる | end-to-end replay / negative overlays | no network / no LLM / no production | Phase 4-C Task 4 | M |
| Phase 4-D Task 2 | Phase 4 completion assessment and Phase 5 readiness | assessment doc / checklist candidate | Phase 4-D Task 1 test 成立 | Phase 4 completion definition と residual C findings を整理し、`Phase 5 readiness` Go / No-Go 材料を揃える | regression + assessment checks | 未解決 boundary を可視化 | Phase 4-B〜D | S |

## 17. Phase 4 Completion Definition

Phase 4-B〜D 完了と `Phase 5 readiness` 判断の最低条件は次のとおりとする。

* Task 4 fixture を deterministic に再生可能
* Human PM checkpoint で停止
* manual decision reference なしでは accept しない
* `accepted_by_human_pm` 後も External Executor を起動しない
* event history から status を再生成可能
* request → guard → applied / blocked → projection の順序を守る
* `state_transition_applied` を guard success 前に append しない
* requested / blocked event だけで state を進めない
* A/B negative test が fail closed
* existing tests 回帰なし
* no network / no LLM / no production
* audit / evidence traceability
* Formal Approval なし
* Phase 5 はまだ開始しない

## 18. First implementation task recommendation

最初に着手する Task は次の 1 つに固定する。

```text
Phase 4-B Task 1:
Coordination contract Schema and fixtures
```

### なぜ最初か

* capability gap の中心が contract 不在であるため。
* validator、event writer、status projector、decision adapter の全てが contract に依存するため。
* Task 4 sample を executable fixture に転換する最短経路だから。

### scope

* coordination plan / handoff record / coordination event / coordination status / reference object の machine-readable contract を固定する。
* `human_pm_decision_input` と `human_pm_decision_reference` を Schema / fixture 対象へ追加し、decision input の field structure を固定する。
* Task 4 sample bundle を contract 前提の fixture 候補として整理する。
* candidate vocabulary を入力に v1 final enum と versioning 方針を固定する。

### non-scope

* filesystem reference resolution
* reference 先存在確認
* root confinement / path traversal 判定
* Human PM provenance 判定
* cross-artifact ID 整合
* decision ref と checkpoint の意味整合
* semantic proof としての Human PM authority 確認
* Human PM-controlled root の確認
* provenance の意味検証
* OS permission / signature verification
* validator 実装
* controller 実装
* status projector 実装
* CLI / runtime / executor connector
* actual agent execution

### expected files candidate

* `schemas/governance/coordination/...` 候補
* `examples/governance/coordination/...` または Task 4 sample 連携候補
* `governance/coordination/models.py` 候補
* `tests/test_coordination_contract_*.py` 候補

### acceptance criteria

* 102〜105 で使用・検証された candidate vocabulary を入力に、Phase 4-B Task 1 で v1 final enum の固定範囲が決まる。
* reference object の最小共通形が固定される。
* `human_pm_decision_input` / `human_pm_decision_reference` の required field、primitive type、accepted outcome enum、actor role field、timestamp / revision / `source_kind` field structure、unknown field policy が固定される。
* JSONL validation 方針が記述だけでなく fixture 単位で確認できる。
* unknown field policy と backwards compatibility 方針が固定される。

### test criteria

* sample artifact が contract 上で parse / validate 可能である。
* invalid enum、missing required field、invalid primitive type、forbidden additional field、malformed reference object structure、invalid `human_pm_decision_input` / `human_pm_decision_reference` structure を弾ける test fixture を用意する。
* `Schema上actor_roleがHuman PM ≠ Human PM authorityが証明された` を fixture / note 上で明示する。

### Human PM review point

* Schema first 採用の最終確認
* strict unknown-field policy の受容確認
* reference object common shape の承認

この Task 5 文書内では、次 Task の Cline 指示文は作成しない。

## 19. Risk register

| Risk | Cause | Impact | Prevention | Detection | Response | Owner | Phase 4 task |
| --- | --- | --- | --- | --- | --- | --- | --- |
| state vocabulary drift | docs と実装で enum がずれる | guard / projector 不整合 | Schema first | schema / fixture tests | Phase 4-B Task 1 で vocab 固定 | Human PM + implementer | Phase 4-B Task 1 |
| artifact duplication | same info を複数 artifact に複製 | source-of-truth split | reference-first | cross-artifact validation | duplicate field 削減 | implementer | Phase 4-B Task 1-2 |
| source-of-truth split | status を履歴 source と誤用 | replay 不可能 | event-first 設計 | projector consistency tests | event history を canonical 化 | implementer | Phase 4-C Task 1 |
| current status divergence | projector bug / partial write | current view が誤る | replay / atomic write | latest_event_id / source range test | status 再生成 | implementer | Phase 4-C Task 1 |
| invalid Human PM attribution | actor 文字列だけで authority を誤認する | acceptance 偽装 | controlled source + provenance + actor 検証 | actor spoof / provenance mismatch tests | fail-closed | implementer + Human PM | Phase 4-C Task 3 |
| Human PM provenance spoofing | AI / Controller が `actor: Human PM` を付与した decision を置ける | Human PM authority 崩壊 | allowlisted Human PM-controlled input root + read-only controlled input | controlled source / allowlisted root tests | block + escalation | implementer + Human PM | Phase 4-C Task 3 |
| Human PM decision contract ambiguity | adapter が読む input contract が曖昧 | validator / adapter 接続ずれ | `human_pm_decision_input` / `human_pm_decision_reference` を Task 1 で固定 | schema / structural fixture tests | contract 修正後に validator へ受け渡す | implementer | Phase 4-B Task 1 |
| reference path escape | relative path だけでは root 外へ到達可能 | secret / 非対象 artifact 参照 | normalize + root confinement + path traversal 防止 + symlink/junction escape 拒否 | unsafe path tests | reject reference | implementer | Phase 4-B Task 2 |
| handoff history corruption | generic writer または invalid actor record が handoff history を汚染する | traceability / authority 崩壊 | `Append-only handoff writer` と validator 分離 | handoff append / rewrite refusal / actor mismatch tests | reject record / keep history append-only | implementer | Phase 4-C Task 1 |
| automatic executor invocation | controller 過剰責務 | boundary breach | NoOp / disabled default | executor status tests | disable path / remove trigger | implementer | Phase 4-C Task 4 |
| silent substitution | role unavailable を controller が代行 | authority 崩壊 | handoff / authority validation | negative test | blocked + escalation | implementer | Phase 4-B Task 2 / Phase 4-C Task 2 |
| non-waivable bypass | stop-required を same run で通す | safety breach | guard rule 固定 | forbidden-action tests | block + revision/new run | Human PM + implementer | Phase 4-C Task 2 |
| event ordering inconsistency | request / applied / blocked の順序が崩れる | replay failure / state 誤進行 | request → guard → applied / blocked を固定 | order / causality / projection tests | reject append / repair via new event | implementer | Phase 4-C Task 1-2 |
| stale reference | revision mismatch | 古い evidence で acceptance | revision field / validator | stale revision tests | request_revision / blocked | implementer | Phase 4-B Task 2 / Phase 4-C Task 2 |
| retry overreach | semantic issue に retry 適用 | false progress | no automatic semantic retry | retry negative tests | escalation | implementer | Phase 4-C Task 2 |
| existing workflow regression | shared module 変更の副作用 | 既存 292 tests 破壊 | feature flag / isolated package | full pytest | disable coordination path | implementer | Phase 4-C Task 4 / Phase 4-D Task 1-2 |
| test fixture overfitting | Task 4 sample にだけ最適化 | 実装一般性不足 | negative / variant fixture 追加 | broader validator tests | fixture 拡張 | implementer | Phase 4-D Task 1 |
| file corruption / partial write | write interruption | invalid artifact / broken replay | atomic write candidate | partial write detection | quarantine + regenerate | implementer | Phase 4-C Task 1 |
| artifact mutability breach | generic writer が plan / history / decision boundary を崩す | source-of-truth / authority 汚染 | artifact mutability policy と writer 分離 | mutability / writer authority tests | block overwrite / regenerate derived views | implementer | Phase 4-C Task 1 / Phase 4-C Task 3 / Phase 4-C Task 4 |

## 20. Implementation readiness gates

### Go 候補

* Task 4 A/B finding なし
* Phase 4-A docs-only planning が完了している
* canonical vocabulary 固定
* sample artifacts valid
* implementation backlog 合意
* first task scope 固定
* External Executor disabled
* Human PM boundary 明確
* actor field validation alone では authority を証明しない設計である
* Human PM-controlled input boundary と allowlisted root が明確
* root confinement / path traversal 防止方針が明確
* Phase 4-B Task 1 と Task 2 の責務が分離されている
* roadmap terminology が Phase 4-A〜D と Phase 5 readiness に整合している

### No-Go 候補

* unresolved A/B finding
* source of truth 未決
* Formal Approval 境界不明
* run / handoff state 混在
* executor boundary 未定義
* sample artifact 不整合
* current repo capability 不明で計画不能
* Human PM provenance が actor 文字列依存のまま
* path policy が relative path only に留まる
* request / guard / apply sequencing が曖昧
* 上位 Phase 5 と Phase 4 後半実装タスクの用語が混在している

最終 Go / No-Go 判断は Human PM が行う。

## 21. Task 5 validation findings

No unresolved A/B findings remain in the implementation planning review.

| Finding ID | Severity | Area | Description | Blocks Phase 4-B start | Status |
| --- | --- | --- | --- | --- | --- |
| F-B-001 | B | Human PM provenance | actor文字列だけではHuman PM-controlled inputを証明できない | yes until plan corrected | resolved_in_task5_plan |
| F-B-002 | B | reference path security | relative pathだけではtraversal / root escapeを防げない | yes until plan corrected | resolved_in_task5_plan |
| F-B-003 | B | event sequencing | guard前のevent作成がapplied eventと誤実装される余地 | yes until plan corrected | resolved_in_task5_plan |
| F-B-004 | B | Task boundary | Schema Taskとsemantic validator Taskの責務が一部混在 | yes until plan corrected | resolved_in_task5_plan |
| F-B-005 | B | artifact mutability | generic writerがplan / history / decision boundaryを崩す余地 | yes until plan corrected | resolved_in_task5_plan |
| F-B-006 | B | roadmap terminology | 上位Phase 5とPhase 4後半の実装段階が混在していた | yes until plan corrected | resolved_in_task5_plan |
| F-B-007 | B | Human PM decision contract | decision adapterが読むinput contractの実装Taskが明示不足 | yes until plan corrected | resolved_in_task5_plan |
| F-B-008 | B | handoff persistence | append-only handoff writerのcomponent / Task責務が不足 | yes until plan corrected | resolved_in_task5_plan |

参考として継続観察する C finding 候補:

| Finding ID | Severity | Area | Description | Impact | Recommended action | Blocks Phase 4-B start |
| --- | --- | --- | --- | --- | --- | --- |
| F-C-001 | C | post-acceptance informational event | `accepted_by_human_pm` 後も `external_handoff_requested` を記録できるため、state と informational event の関係を projector で明文化する必要がある | current state 解釈ぶれの恐れ | Phase 4-C Task 1 / 2 で projector と guard に反映 | no |
| F-C-002 | C | current owner semantics | `current_owner` 1 field では decision owner と next action owner が混ざりやすい | status 可読性低下 | Phase 4-B Task 1 / Phase 4-C Task 1 で owner semantics 候補を評価 | no |
| F-C-003 | C | reference object common shape | Human PM ref と AI artifact ref を同じ構造で安全に扱う最小共通形が必要 | validator / fixture ばらつき | Phase 4-B Task 1 で common reference object を固定 | no |
| F-C-004 | C | JSONL validation standardization | event / handoff JSONL の line-by-line validation と append-order ルールが必要 | replay / audit inconsistency | Phase 4-B Task 1 / Phase 4-B Task 2 で validation policy を標準化 | no |

## 22. Review conclusion

* minimal guarded vertical slice は実装可能である。
* Schema first を推奨する。
* No unresolved A/B findings remain in the implementation planning review.
* Sprint 15 Task 5 は完了可能であり、`Phase 4-A` は完了可能である。
* 次は Human PM Go / No-Go 後に `Phase 4-B Task 1: Coordination contract Schema and fixtures` へ進む。
* Phase 4 全体はまだ完了ではない。
* `Phase 5` は Human PM が機長となる半自律 AI チームの最終マイルストーンであり、まだ開始しない。
* remaining C findings は post-acceptance informational event、current owner semantics、reference object 最小共通形、JSONL validation standardization であり、Phase 4-B〜D の Task へ紐付けて追跡する。
* Human PM Go / No-Go 待ちとする。

## 23. Safety boundary / non-goals

以下を再掲する。

* Human PM を置き換えない
* 自動承認しない
* `approval.json` を生成・更新しない
* External Executor を起動しない
* next prompt を自動投入しない
* actual agent execution なし
* actual retry / parallel execution なし
* commit / push / merge / PR 作成なし
* Azure / SaaS / DB / production 操作なし
* 実 API / LLM 呼び出しなし
* docs-only planning として扱い、Schema / implementation / CLI / runtime を追加しない
* raw prompt / raw response / secret を保存しない

## 24. Completion criteria

本 Task 5 文書の完了条件は次のとおりである。

* `Phase 4-A` 完了位置づけがある
* current capability map がある
* minimal vertical slice が固定されている
* minimum component set が定義されている
* repository placement 候補がある
* Schema / contract strategy が決定している
* reference object strategy がある
* state / event implementation strategy がある
* Human PM adapter が定義されている
* Executor boundary が定義されている
* validation layers が定義されている
* test strategy が定義されている
* rollback / security plan がある
* `Phase 4-B` / `Phase 4-C` / `Phase 4-D` backlog が固定されている
* `Phase 5 readiness` を含む Phase 4 completion definition がある
* first implementation task が 1 つに決定している
* risk register がある
* readiness gates がある
* `human_pm_decision_input` / `human_pm_decision_reference` contract scope が定義されている
* Human PM provenance boundary が actor 文字列だけに依存していない
* path normalization / root confinement / path traversal 防止が定義されている
* request → guard → applied / blocked → projection の順序が固定されている
* `Append-only handoff writer` が定義されている
* Phase 4-B Task 1 と Task 2 の責務が分離されている
* artifact mutability / writer authority が定義されている
* A/B finding を隠していない
* `Phase 5` を半自律 AI チームの最終マイルストーンとしてのみ扱っている
* 実装していない
