# Coordination State Machine, Dependency, Retry, and Escalation Design

> この文書は Human PM 向けの日本語 canonical 文書です。
> Sprint 15 / Phase 4 Task 3 の design-only 成果物として、Task 1・Task 2 で定義した coordination design を coordination run 全体の state / dependency / retry / escalation へ詳細化します。
> この文書自体は approval でも execution authorization でもありません。

## 1. 文書の目的と status

この文書は Sprint 15 / Phase 4 Task 3 の design-only 成果物です。

目的は次のとおりです。

* Sprint 15 Task 1 で定義した multi-agent coordination の全体設計と、Sprint 15 Task 2 で定義した handoff contract / coordination artifact design を前提に、coordination run 全体の論理 state machine を詳細化する。
* coordination run がどの state を持ち、何が揃えば遷移でき、どの failure が retry 対象で、どの failure が escalation 対象かを定義する。
* 将来の state machine Schema、validator、coordination runtime、PM cockpit へ落とすための論理設計を、実装に踏み込まずに明文化する。

重要:

* handoff status は `docs/governance/103_handoff_contract_and_coordination_artifact_design.md` の定義を参照し、この文書の run state と混同しない。
* 今回は JSON Schema、Pydantic model、Python 実装、generator、CLI、runtime を追加しない。
* Human PM final authority を維持する。
* この文書自体は Formal Approval ではない。
* この文書自体は execution authorization でも External Executor 起動許可でもない。

維持する根本原則:

```text
機長はHuman PM
LLMは拡張知能
Agentは役割で統制する
AIを増やすほど重要になるのは性能ではなく管制設計
```

## 2. Scope / non-scope

### この文書で定義するもの

* coordination run state vocabulary
* state semantics
* transition guard
* transition actor
* required evidence
* Human PM checkpoint dependency
* dependency taxonomy
* dependency evaluation
* parallel / sequential execution principles
* retry taxonomy
* retry eligibility
* retry budget candidate
* retry exhaustion
* escalation taxonomy
* escalation severity
* escalation destination
* cancel / defer / blocked / revise / resume の区別
* conflict / missing evidence / policy block 時の遷移原則
* recovery / resume principles
* deadlock / livelock prevention principles
* event / status artifact への反映候補

### この文書で定義しないもの

* JSON Schema
* Pydantic model
* Python implementation
* state machine runtime
* workflow engine
* queue / event bus
* actual parallel execution
* actual retry execution
* External Executor 自動起動
* commit / push / merge / PR 作成
* Azure / SaaS / DB / production 操作
* PM cockpit UI
* 自動承認

## 3. State model layers

coordination を安全に扱うには、少なくとも次の 3 層を分離する。

### A. Coordination run state

coordination run 全体の論理状態を表す層。例: `draft`, `in_progress`, `blocked`, `accepted_by_human_pm`。

### B. Handoff status

個別 handoff 契約の状態を表す層。Task 2 の定義を参照する。例: `requested`, `accepted`, `completed_by_assignee`, `verified_by_requester`, `blocked`, `superseded`。

### C. Human PM decision / Formal Approval

Human PM の判断と Formal Approval を表す層。例: `proceed`, `proceed_with_conditions`, `request_revision`, `request_missing_evidence`, `defer`, `stop`, `reject`。`approval.json` による Formal Approval は別管理である。

必須原則:

* run state と handoff status を同じ field に混在させない。
* Human PM decision を AI が推測して run state へ書かない。
* `accepted_by_human_pm` と `approval.json` による Formal Approval を分離する。
* handoff completion だけで coordination run を completed にしない。
* coordination run accepted だけで External Executor を自動実行しない。

整理例:

| Layer | Example vocabulary | Meaning | Must not be confused with |
| --- | --- | --- | --- |
| Coordination run state | `draft`, `awaiting_human_start`, `in_progress`, `human_decision_required`, `completed_by_agent`, `accepted_by_human_pm`, `blocked`, `needs_revision`, `deferred`, `cancelled` | run 全体の current state | handoff 単位の status、Formal Approval |
| Handoff status | `requested`, `accepted`, `in_progress`, `completed_by_assignee`, `verified_by_requester`, `blocked`, `rejected`, `superseded` | requester / assignee 間の責務移譲状態 | run 完了、Human PM acceptance |
| Human PM decision | `proceed`, `proceed_with_conditions`, `request_revision`, `request_missing_evidence`, `defer`, `stop`, `reject` | Human PM の explicit judgment | AI の completion claim、automatic approval |

## 4. Coordination run state vocabulary

Task 1 の state candidate を基礎に、Task 3 では run-level state vocabulary を以下のように整理する。

### 採用方針

* `ready` と `assigned` は区別する。
* `deferred` は `blocked` と分ける。
* `completed_by_agent` は AI 側の completion claim を表す。
* `human_decision_required` は Human PM の gate を明示する。
* `accepted_by_human_pm` は coordination 成果物の受理であり、Formal Approval ではない。
* `superseded` は run の履歴保持候補として採用する。
* terminal state と resumable state を分ける。

### 採用・非採用メモ

* `draft`: 採用。run 初期状態として必要。
* `awaiting_human_start`: 採用。Start Gate 前の待機を明示できる。
* `ready`: 採用。実行可能準備完了と assignment 済みを分けるため必要。
* `assigned`: 採用。誰に何を渡したかを可視化できる。
* `in_progress`: 採用。実行中を示す基本状態。
* `handoff_pending`: 採用。handoff 完了待ちの run 視点を分離できる。
* `review_pending`: 採用。evidence / conflict / briefing 前後を分けられる。
* `completed_by_agent`: 採用。AI の completion claim と Human acceptance を分離できる。
* `human_decision_required`: 採用。Human PM gate を明示できる。
* `needs_revision`: 採用。blocked や defer と意味が異なる。
* `blocked`: 採用。dependency / guard failure を示す。
* `deferred`: 採用。Human PM が意図的に保留した状態を表す。
* `cancelled`: 採用。現 run を終了させる terminal state として必要。
* `accepted_by_human_pm`: 採用。ただし Formal Approval と分離する。
* `superseded`: 採用。新 run へ置換された履歴を保持できる。

| State | Meaning | Entry condition | Exit condition | Resumable | Terminal | Human PM required | Must not imply |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `draft` | run 定義作成中 | intake 直後 | plan draft と state request が成立 | yes | no | no | 開始許可、assignment 完了 |
| `awaiting_human_start` | Human PM Start Gate 待ち | plan draft が存在 | Human PM が start judgment を記録 | yes | no | yes | approval、specialist 開始許可済み |
| `ready` | required start inputs が揃い assignment 可能 | Start Gate で proceed / proceed_with_conditions | explicit assignment 実行、または block / defer | yes | no | conditional | 実行中、Human acceptance |
| `assigned` | role assignment と handoff 準備済み | assignment record 存在 | assignee 実行開始、または blocked / needs_revision | yes | no | no | handoff 完了、作業完了 |
| `in_progress` | specialist execution / coordination 実行中 | accepted handoff と satisfied dependency | outputs / blocked / revise condition | yes | no | no | evidence 充足、completion |
| `handoff_pending` | handoff completion / return 待ち | one or more handoff active | required handoff outputs が揃う、または block | yes | no | no | review 完了 |
| `review_pending` | evidence / conflict / briefing 統合作業待ち | specialist outputs または missing output 明示済み | review artefacts が揃う、または revise / block | yes | no | no | Human PM acceptance |
| `completed_by_agent` | AI 側で run 成果物が揃ったと主張 | required AI outputs と traceability candidate 存在 | human decision request または blocked | no | no | no | Human PM acceptance、Formal Approval |
| `human_decision_required` | Human PM の明示判断待ち | completion claim と briefing source が揃う | Human PM decision が記録される | yes | no | yes | approval.json、next execution authorization |
| `needs_revision` | plan / artifact / handoff の修正必要 | Human PM または guard failure が revision 要求 | revision reference 作成と再評価 | yes | no | conditional | blocked 解消済み、cancel |
| `blocked` | dependency / evidence / policy 等で進行停止 | required dependency unsatisfied、stop-level escalation、guard failure | cause 解消後の再評価 | yes | no | conditional | defer、cancel、revision 完了 |
| `deferred` | Human PM が意図的に保留 | Human PM defer reference | Human PM が再開判断 | yes | no | yes | blocked、cancel |
| `cancelled` | 現 run を終了 | Human PM stop / reject / cancel | なし。必要なら新 run | no | yes | yes | resume、supersede 自動化 |
| `accepted_by_human_pm` | coordination 成果物を Human PM が受理 | Human PM final decision checkpoint 通過 | なし。必要なら別 approval / next instruction 処理 | no | yes | yes | Formal Approval、merge authorization、production execution authorization |
| `superseded` | 新 run に置換済み | explicit superseding relation 存在 | なし。履歴として保持 | no | yes | conditional | cancel、acceptance、history deletion |

## 5. Canonical transition model

### 標準遷移の基本線

```text
draft
→ awaiting_human_start
→ ready
→ assigned
→ in_progress
→ handoff_pending
→ review_pending
→ completed_by_agent
→ human_decision_required
→ accepted_by_human_pm
```

### 例外遷移

```text
awaiting_human_start → cancelled
ready → blocked
assigned → blocked
in_progress → blocked
in_progress → needs_revision
handoff_pending → blocked
review_pending → needs_revision
review_pending → blocked
completed_by_agent → human_decision_required
human_decision_required → needs_revision
human_decision_required → deferred
human_decision_required → cancelled
needs_revision → ready または assigned
blocked → ready / assigned / in_progress（原因解消後の再評価）
deferred → awaiting_human_start / review_pending / human_decision_required
any active state → cancelled
any non-terminal state → superseded
```

必須原則:

* `completed_by_agent` を Human PM が trigger しない。
* `accepted_by_human_pm` は Human PM だけが trigger する。
* `accepted_by_human_pm` から自動で Formal Approval へ進まない。
* `blocked` から自動回復しない。
* `deferred` から期限だけで自動再開しない。
* `cancelled` は resume しない。必要なら new run / superseding run を作る。
* `superseded` は履歴を消さない。

Role separation reminder:

* `Coordination Controller only` が `review_pending → completed_by_agent` の run-level completion transition を適用する。
* `PM Assistant AI does not trigger run-level completion`。PM Assistant AI は PM briefing ref を生成する specialist であり、run-level state を直接進めない。
* Coordination Controller / Orchestrator は specialist output、conflict、traceability、PM briefing ref を確認した上で run-level completion claim を作る。
* これは Orchestrator が specialist output を代作してよいという意味ではない。

| Current state | Trigger | Next state candidate | Actor | Required evidence | Guard | Human PM required |
| --- | --- | --- | --- | --- | --- | --- |
| `draft` | coordination plan draft 作成 | `awaiting_human_start` | Coordination Controller / Orchestrator | plan draft、role assignment draft、required artifacts list | plan exists | no |
| `awaiting_human_start` | Start Gate で proceed / proceed_with_conditions | `ready` | Human PM | Human PM Start Gate reference | start guard satisfied | yes |
| `awaiting_human_start` | Start Gate で request_revision | `needs_revision` | Human PM | revision request reference | explicit Human PM decision | yes |
| `awaiting_human_start` | Start Gate で Human PM が defer | `deferred` | Human PM | defer reference、origin checkpoint ref | explicit Human PM defer decision | yes |
| `awaiting_human_start` | Start Gate で stop / reject | `cancelled` | Human PM | stop / reject reference | explicit Human PM decision | yes |
| `ready` | explicit assignment 実行 | `assigned` | Coordination Controller / Orchestrator | assignment record、handoff draft | assignee exists、dependency satisfied | no |
| `ready` | dependency / evidence 不足検知 | `blocked` | Controller / Specialist | blocked dependency record | missing hard dependency visible | no |
| `assigned` | assignee が accepted し execution 開始 | `in_progress` | Specialist / Controller | accepted handoff、input refs | required inputs exist | no |
| `assigned` | required input 欠落 / role unavailable | `blocked` | Specialist / Controller | blocked_reason、role availability issue | guard failure visible | no |
| `in_progress` | required output の一部 / 全部が返却待ち | `handoff_pending` | Specialist / Controller | output refs / active handoff refs | no unresolved stop-level escalation | no |
| `in_progress` | revision 必要性が明示 | `needs_revision` | Specialist / Controller / Human PM | revision rationale、conflict / evidence note | revision cause recorded | conditional |
| `in_progress` | hard dependency block / policy block | `blocked` | Specialist / Controller | escalation、dependency status | consequential transition blocked | conditional |
| `handoff_pending` | required handoff outputs が揃う | `review_pending` | Controller | completed handoff refs、known unknowns | required specialist outputs exist or are explicitly missing | no |
| `handoff_pending` | required specialist output 欠落が stop-level 化 | `blocked` | Controller | missing output record、escalation | review guard failed | conditional |
| `review_pending` | briefing source・conflict visibility・traceability が揃い、run-level completion claim を作成 | `completed_by_agent` | Coordination Controller / Orchestrator | specialist outputs、conflict record、PM briefing ref | review guards satisfied、かつ open non-waivable stop-required escalation がなく、confirmed forbidden action / non-waivable dependency block がない | no |
| `review_pending` | conflict / missing evidence checkpoint で `proceed_with_conditions` | `review_pending` | Human PM | checkpoint ref、conditions、unresolved item list | unresolved item が waivable であり、non-waivable boundary が開いていない | yes |
| `review_pending` | missing evidence / contradiction により revision 要求 | `needs_revision` | Controller / Human PM | conflict record、missing evidence record、revision request | unresolved review issue visible | yes |
| `review_pending` | Conflict / missing evidence checkpoint で Human PM が defer | `deferred` | Human PM | defer reference、origin checkpoint ref、open issue refs | explicit Human PM defer decision | yes |
| `review_pending` | unresolved stop-required conflict、confirmed forbidden action、non-waivable dependency block | `blocked` | Coordination Controller / Orchestrator | escalation record、conflict record、dependency status | open non-waivable stop-required escalation exists、または confirmed forbidden action / non-waivable dependency block が記録されている | no（block適用は即時。解除・revision・cancel判断にはHuman PMが必要） |
| `completed_by_agent` | Human PM review 依頼を起票 | `human_decision_required` | Controller | completion claim、PM briefing refs、source refs | human acceptance guard candidate met | no |
| `human_decision_required` | Human PM が受理 | `accepted_by_human_pm` | Human PM | Human PM decision reference | source traceability exists、approval.json not inferred | yes |
| `human_decision_required` | Human PM が request_revision / request_missing_evidence | `needs_revision` | Human PM | revision / missing evidence request | explicit Human PM decision | yes |
| `human_decision_required` | Human PM が defer | `deferred` | Human PM | defer reference | explicit Human PM decision | yes |
| `human_decision_required` | Human PM が stop / reject / cancel | `cancelled` | Human PM | stop / reject reference | explicit Human PM decision | yes |
| `needs_revision` | revision artifact と再評価準備が整う | `ready` または `assigned` | Controller / Human PM | revision reference、updated plan/output | revised inputs traceable | conditional |
| `blocked` | cause 解消後の再評価 | `ready` / `assigned` / `in_progress` | Controller / Human PM | resolution evidence | blocked cause resolved and guards re-evaluated | conditional |
| `deferred` | Human PM が再開判断 | `awaiting_human_start` / `review_pending` / `human_decision_required` | Human PM | resume reference、defer origin state / checkpoint reference | no automatic time-based resume、target state guards are re-evaluated、target state must match defer origin | yes |
| any non-terminal | new run に置換 | `superseded` | Controller / Human PM | superseding run ref | history preserved | conditional |
| any active | stop condition | `cancelled` | Human PM | cancellation reference | explicit stop condition | yes |

## 6. Transition guard model

state 遷移は explicit transition であり、guarded transition として扱う。

### Start guards

* coordination plan exists
* role assignment exists
* required artifacts identified
* forbidden actions declared
* Human PM Start Gate reference exists

### Execution guards

* assignee exists
* required handoff inputs exist
* dependency status is satisfied
* no unresolved stop-level escalation
* no Human PM hold

### Review guards

* required specialist outputs exist
* evidence references resolve
* missing evidence is explicitly recorded
* conflict status is visible
* PM briefing source references exist
* no open non-waivable stop-required escalation
* no confirmed forbidden action
* no non-waivable dependency block

### Human acceptance guards

* Human PM decision reference exists
* source artifact traceability exists
* open non-waivable stop-required escalation is absent
* `approval.json` is not inferred

必須原則:

* guard failure は silent fallback しない。
* guard failure 理由を event に残す。
* optional input 不足と required input 不足を分ける。
* guard bypass は Human PM explicit override 候補としてのみ扱う。
* override も Formal Approval ではない。
* override 理由と scope を残す。
* `non-waivable` boundary は同じ run のまま bypass しない。
* Human PM が最終権限を持つことは、同じ run 内で forbidden action を waive して続行できることを意味しない。

| Guard family | Representative guard | Failure handling | May be bypassed | Who may bypass | Evidence required |
| --- | --- | --- | --- | --- | --- |
| Start | Start Gate reference exists | `state_transition_blocked`、`blocked` または `awaiting_human_start` 維持 | no | n/a | checkpoint ref |
| Execution | required handoff inputs exist | `blocked` または `needs_revision` | conditional | Human PM | missing input record |
| Execution | no unresolved stop-level escalation | transition 中止、`blocked` | stop_recommended のみ conditional、stop_required / confirmed forbidden action は no | Human PM（stop_recommended のみ） | open escalation refs、conditions |
| Review | evidence references resolve | `review_pending` 維持または `needs_revision` | conditional | Human PM | missing evidence list |
| Review | conflict status is visible | transition 中止 | no | n/a | conflict record |
| Human acceptance | Human PM decision reference exists | `human_decision_required` 維持 | no | n/a | Human PM decision ref |
| Human acceptance | `approval.json` is not inferred | auto approval 禁止 | no | n/a | explicit absence of approval inference |

## 7. Dependency taxonomy

coordination run の dependency は少なくとも次の型に分類する。

| Dependency type | Meaning | Satisfied condition | Unsatisfied behavior | May be bypassed | Who may bypass | Evidence required |
| --- | --- | --- | --- | --- | --- | --- |
| hard dependency | ないと次へ進めない前提 | required input / prior output / checkpoint が存在 | 先へ進めない。`blocked` または `awaiting_*` 維持 | no by default | n/a | dependency record、why hard かの説明 |
| soft / optional dependency | quality を改善するが必須ではない前提 | optional input が取得済み | missing として可視化し、条件付き継続候補 | yes | Human PM | missing optional note、conditions |
| ordering dependency | 前後関係による依存 | prerequisite state / output 済み | out-of-order 実行禁止、`blocked` または `ready` 維持 | no by default | n/a | prior stage ref |
| evidence dependency | 根拠 artifact への依存 | evidence ref が解決し traceable | success 扱いしない。`review_pending` / `blocked` | conditional | Human PM | evidence refs、missing evidence record |
| Human PM approval dependency | Human PM checkpoint / decision 依存 | explicit Human PM reference 存在 | AI は充足扱いにしない | no by AI | Human PM | decision ref / checkpoint ref |
| resource / capability dependency | assignee / tool / artifact access 能力依存 | role available、read capability あり | `blocked`、role unavailable escalation | conditional | Human PM | capability / availability record |
| conflict-resolution dependency | unresolved contradiction の解消依存 | conflict resolved、または Human PM が waivable items に条件付き判断 | progress 停止、`review_pending` or `blocked` | conditional | Human PM | conflict record、resolution ref |
| external-system dependency | 外部境界に依存する前提 | required external reference が明示される | 今回は実行しない。boundary escalation | no automatic bypass | Human PM | external boundary note |

必須原則:

* hard dependency 不足は先へ進めない。
* soft dependency 不足は missing として可視化し、条件付き継続候補に留める。
* evidence dependency 不足を success 扱いしない。
* Human PM dependency は AI が充足扱いにしない。
* external-system dependency は今回実行しない。
* bypass は Human PM の明示判断候補である。
* bypass された dependency は消さずに記録する。

Waivable candidate:

* soft / optional dependency
* 一部の evidence 不足
* `stop_recommended` レベルの boundary concern
* 明示的に `waivable=true` 相当と設計された dependency

Non-waivable within the same run:

* confirmed forbidden action
* security / secret exposure concern の `stop_required`
* Human PM Start Gate
* Human PM Final Decision Gate
* role authority boundary
* no-silent-substitution boundary
* `approval.json` を必要とする Formal Approval 境界
* production / Azure / SaaS / DB 操作の禁止境界
* explicit `non_waivable` dependency 候補

補足原則:

* `waived_by_human_pm` は waivable dependency にだけ使う。
* confirmed forbidden action や explicit `non_waivable` dependency は、同じ run のまま waive / bypass しない。
* 必要なら `request_revision` で forbidden action を scope から除去するか、`stop / reject / cancel`、または Human PM 管理下の new run を検討する。

## 8. Dependency graph and execution order

Phase 3 / Task 1・2 の流れに即した標準 DAG 候補は次のとおり。

```mermaid
flowchart TD
    A[Coordination Plan]
    B[Human PM Start Gate]
    C[Governance artifact availability]
    D[Summary AI]
    E[QA AI]
    F[Policy AI]
    G[Cross-note / Conflict Check]
    H[PM briefing]
    I[completed_by_agent]
    J[Human PM Decision]
    K[Prompt作成AI]
    L[Human-controlled External Executor handoff]

    A --> B --> C
    C --> D
    C --> E
    C --> F
    D --> G
    E --> G
    F --> G
    G --> H --> I --> J --> K --> L
```

設計原則:

* Summary / QA / Policy は required input が揃えば parallelizable 候補である。
* PM briefing は required specialist output を置き換えない。
* missing specialist output を green にしない。
* conflict check は PM briefing 前の hard dependency 候補である。
* Prompt作成AI は Human PM decision reference を hard dependency とする。
* External Executor handoff は Human PM explicit action を hard dependency とする。
* parallel execution でも shared mutable state へ直接書き込まない。
* specialist outputs は個別 artifact として保持する。

## 9. Dependency evaluation result candidate

dependency 単位の current evaluation vocabulary 候補を次のように整理する。

```text
unknown
pending
satisfied
satisfied_with_conditions
unsatisfied
blocked
waived_by_human_pm
not_applicable
superseded
```

重要原則:

* `unknown` と `unsatisfied` を分ける。
* `not_applicable` を missing と混同しない。
* `waived_by_human_pm` を `satisfied` へ上書きしない。
* waiver は Human PM reference 必須である。
* `satisfied_with_conditions` の条件を残す。
* status current view と event history を分離する。
* confirmed forbidden action や `non_waivable` dependency は、同じ run では `waived_by_human_pm` にしない。

| Result | Meaning | Typical use |
| --- | --- | --- |
| `unknown` | 充足可否をまだ判定できない | evidence 不足、role response 待ち |
| `pending` | 判定待ちまたは upstream 実行中 | parallel specialist 待ち |
| `satisfied` | 条件なしで充足済み | required artifact / checkpoint あり |
| `satisfied_with_conditions` | 条件付きで進行可能 | optional input 欠落、warning 付き進行 |
| `unsatisfied` | 充足していないが block severity は未確定 | missing required input |
| `blocked` | stop-level により進行停止 | policy block、dependency stop |
| `waived_by_human_pm` | Human PM が明示 waive | waivable と設計された dependency のみ |
| `not_applicable` | この run / state では対象外 | Prompt作成前の external handoff dependency |
| `superseded` | 新しい評価に置換済み | revised plan、new run |

## 10. Parallelism and concurrency principles

parallelism は authority を増やす仕組みではなく、速度改善のための execution order 候補に過ぎない。

### 原則

* parallelizable step は、同じ required input set を read-only で参照できること。
* shared input は read-only とする。
* specialist artifact は独立して出力する。
* same artifact への concurrent write を禁止する。
* aggregation は completion order に依存しない。
* timeout / late result は自動採用しない。
* duplicate execution は別 result として検出する。
* stale result は source revision と照合する。
* cancellation propagation が発生したら新規実行を止める。
* Human PM hold 時は新規実行開始を停止する。

### 補足原則

* specialist 間で暗黙 shared memory を使わない。
* late result を自動的に最新採用しない。
* same task の duplicate result を平均化しない。
* conflict を隠すために last-write-wins を使わない。
* actual parallel execution は今回実装しない。

| Topic | Principle | Must not do |
| --- | --- | --- |
| Parallelizable condition | required inputs, scope, outputs が独立 | upstream dependency 未解決のまま開始 |
| Shared input | read-only | shared mutable note を同時更新 |
| Output isolation | one specialist, one artifact family | same artifact へ concurrent write |
| Completion order | order-independent aggregation | last finisher を自動採用 |
| Late result | stale / superseded か再評価 | 自動で current status を上書き |
| Duplicate execution | conflict / duplicate record を残す | 平均化、片方を黙って捨てる |
| Human PM hold | new start を停止 | hold 中に作業を進める |

## 11. Retry taxonomy

retry は意味上の不確実性を解消する手段ではなく、技術的・一時的 failure を bounded に再試行する候補である。

### Retryable candidate

* transient file read failure
* temporary process failure
* deterministic generator temporary failure
* safe read-only tool timeout
* idempotent artifact regeneration
* temporary lock / resource contention

### Non-retryable candidate

* required evidence missing
* scope ambiguity
* policy blocked
* forbidden action detected
* Human PM decision required
* agent-to-agent contradiction
* invalid role assignment
* silent substitution detected
* External Executor dangerous operation
* Azure / SaaS / DB / production operation
* Formal Approval required transition
* semantic validation failure

### Conditional retry candidate

* malformed but reparable derived artifact
* stale reference
* dependency expected to become available
* receiver temporarily unavailable
* non-authoritative network read failure

重要:

* 条件付き retry でも、意味上の不確実性を隠さない。
* retry does not resolve semantic uncertainty を維持する。

## 12. Retry policy candidate

### 基本方針

* retry eligibility は failure category ごとに定義する。
* retry owner は原則として Coordination Controller だが、role-local retry は assignee 候補もあり得る。
* retry budget は bounded とし、具体値は後続実装へ defer する。
* backoff candidate は fixed / incremental / exponential のいずれか候補とし、今回固定しない。
* idempotency requirement を満たす failure のみ automatic candidate とする。
* input fingerprint / revision check を行い、入力が変わった場合は retry ではなく new attempt / revision とみなす。
* retry event を append-only に残す。
* retry exhaustion は escalation へ接続する。
* cancellation during retry では retry を中止する。
* Human PM hold 中は retry を開始しない。
* retry result comparison を残し、同じ失敗を回数だけ重ねて success 扱いしない。
* retry 成功でも Human PM acceptance にはならない。

| Failure category | Retry allowed | Automatic candidate | Human PM required | Maximum policy | Escalation after exhaustion | Evidence required |
| --- | --- | --- | --- | --- | --- | --- |
| transient file read failure | yes | yes | no | bounded / deferred exact count | warning 以上 | error summary、input ref |
| temporary process failure | yes | conditional | no | bounded | warning 以上 | runtime error summary |
| deterministic generator temporary failure | yes | conditional | no | bounded | action_required | generator input fingerprint |
| safe read-only tool timeout | yes | yes | no | bounded | warning | timeout record |
| idempotent artifact regeneration | yes | conditional | no | bounded | warning | source artifact ref |
| temporary lock / resource contention | yes | conditional | no | bounded | action_required | lock / contention note |
| malformed but reparable derived artifact | conditional | no | conditional | bounded | action_required | malformed artifact ref |
| stale reference | conditional | no | conditional | bounded | action_required | source revision mismatch |
| dependency expected to become available | conditional | no | conditional | bounded wait policy | action_required | dependency pending record |
| receiver temporarily unavailable | conditional | no | conditional | bounded reassignment wait | action_required | availability record |
| required evidence missing | no | no | yes | no retry | missing evidence escalation | missing evidence record |
| scope ambiguity | no | no | yes | no retry | Human PM clarification | ambiguity record |
| policy blocked / forbidden action | no | no | yes | no retry | stop_required | policy note / escalation |
| Human PM decision required | no | no | yes | no retry | explicit wait state | checkpoint request ref |
| contradiction / semantic validation failure | no | no | yes | no retry | action_required 以上 | conflict / validation record |

## 13. Escalation taxonomy

coordination run で扱う escalation は、少なくとも次に分類する。

```text
information request
missing evidence
scope ambiguity
dependency blocked
conflict detected
policy / forbidden action
role unavailable
silent substitution detected
retry exhausted
stale / inconsistent artifact
Human PM decision required
external boundary reached
security / secret exposure concern
coordination deadlock
```

severity candidate:

```text
info
warning
action_required
stop_recommended
stop_required
```

重要原則:

* severity は Formal Approval 結果ではない。
* `stop_required` でも AI が最終 reject を確定しない。
* 危険操作は自動継続しない。
* escalation は責任転嫁ではなく decision boundary の可視化である。
* escalation を消して green へ丸めない。
* resolved escalation も履歴保持する。
* `stop_recommended` は Human PM 条件付き判断候補だが、`stop_required` は同じ run 内では waive しない。
* confirmed forbidden action は `stop_required` として扱い、同じ run の `proceed_with_conditions` で進めない。

| Escalation type | Typical severity | Meaning |
| --- | --- | --- |
| information request | `info` | 追加情報要求 |
| missing evidence | `action_required` | required evidence が不足 |
| scope ambiguity | `action_required` | scope が曖昧 |
| dependency blocked | `warning`〜`action_required` | dependency 未充足 |
| conflict detected | `action_required` | specialist 間矛盾 |
| policy / forbidden action | `stop_recommended`〜`stop_required` | dangerous boundary concern。confirmed forbidden action は non-waivable |
| role unavailable | `action_required` | assignee が存在しない / 応答不能 |
| silent substitution detected | `stop_required` | no silent substitution 違反 |
| retry exhausted | `action_required` | bounded retry 失敗 |
| stale / inconsistent artifact | `action_required` | source revision 不一致 |
| Human PM decision required | `info`〜`action_required` | AI が判断境界へ到達 |
| external boundary reached | `stop_recommended` | external execution / system boundary |
| security / secret exposure concern | `stop_required` | secret / token / unsafe content concern |
| coordination deadlock | `action_required`〜`stop_recommended` | progress 不能 |

運用メモ:

* `stop_recommended` は Human PM が条件・理由・scope を残した上で review continuation を判断できる候補である。
* `stop_required`、confirmed forbidden action、security / secret exposure concern は同じ run のまま waive しない。

## 14. Escalation routing and ownership

resolution authority と recommendation authority を分ける。

* Human PM だけが持つのは resolution authority である。
* specialist は recommendation authority を持つが、最終確定権は持たない。

| Escalation type | Raised by | Primary destination | Secondary destination | Automatic stop | Required evidence | Resolution authority |
| --- | --- | --- | --- | --- | --- | --- |
| missing evidence | Specialist / Controller | artifact producer / Coordination Controller | Human PM | no | missing evidence refs | Human PM / controller within scope |
| scope ambiguity | Specialist / Controller | Human PM | Coordination Controller | yes for consequential transition | ambiguity note | Human PM |
| policy / forbidden action | Policy AI / Controller | Human PM | Policy AI | yes | policy note、forbidden action refs | Human PM |
| QA contradiction | QA AI / Controller | Human PM | QA AI、Coordination Controller | conditional | contradiction refs | Human PM |
| role unavailable | Controller | Human PM | role owner candidate | no | availability record | Human PM |
| silent substitution detected | Controller / validator candidate | Human PM | Coordination Controller | yes | delegation evidence gap | Human PM |
| retry exhausted | Controller | Human PM | originating role | no | retry history | Human PM / controller with approval |
| stale / inconsistent artifact | Specialist / Controller | Coordination Controller | Human PM | conditional | source revision mismatch | Human PM if consequential |
| Human PM decision required | Controller | Human PM | none | yes for guarded transition | checkpoint request ref | Human PM |
| external boundary reached | Controller / Prompt作成AI | Human PM | none | yes | boundary note | Human PM |
| security / secret exposure concern | Specialist / Controller | Human PM / security owner 候補 | Policy AI | yes | security concern refs | Human PM |
| coordination deadlock | Controller | Human PM | involved roles | yes | deadlock indicators | Human PM |

補足:

* resolution authority が Human PM にあることは、同じ run で non-waivable boundary を解除できることを意味しない。
* confirmed forbidden action / `stop_required` の場合、許される候補は `request_revision` により forbidden action を scope から除去すること、または `stop / reject / cancel`、必要に応じた Human PM 管理下の new run 検討である。

## 15. Blocked / deferred / needs_revision / cancelled

4 状態を明確に分離する。

| State | Cause | Who sets | Resume allowed | Required record | Next action |
| --- | --- | --- | --- | --- | --- |
| `blocked` | 外部・内部 dependency 未充足、guard failure、policy block | Controller / Specialist / Human PM | yes, ただし自動ではない | blocked reason、dependency / escalation refs | cause 解消後に guard 再評価 |
| `deferred` | Human PM が意図的に判断・実行を保留 | Human PM | yes, Human PM reference 必須 | defer reference、defer reason | Human PM の再開判断待ち |
| `needs_revision` | artifact / plan / handoff / output の修正必要 | Human PM / Controller | yes | revision request、affected refs | revision 実施後に guard 再評価 |
| `cancelled` | 現 run を終了する明示判断 | Human PM | no | cancellation reference、reason | 必要なら new run / superseding run |

補足:

* `blocked` は dependency failure 起点であり、Human PM の意図的保留とは異なる。
* `deferred` は dependency failure とは限らない。
* `needs_revision` は直すべき対象がある。
* `cancelled` は原則 resume しない。

## 16. Resume and recovery principles

resume は blind restore ではなく guarded recovery として扱う。

### 原則

* blocked 原因解消後は guard を再評価する。
* needs_revision 後は revision reference を要求する。
* deferred 解除には Human PM reference が必要である。
* defer origin state / checkpoint reference を残す。
* cancelled は new run とする。
* superseded 関係は保持する。
* stale output の再利用を禁止する。
* source revision 一致確認を行う。
* retry と resume を区別する。
* partial completion は再利用候補だが traceability を要求する。
* orphaned handoff は resume 前に reconcile する。

### 詳細原則

* resume は元の state へ盲目的に戻さない。
* current status だけでなく event history を参照する。
* completed artifact が古い input に基づく場合は stale 扱いにする。
* Human PM hold 解除を AI が推測しない。
* pre-completion defer は `completed_by_agent` を迂回しない。

| Situation | Recovery principle |
| --- | --- |
| blocked dependency resolved | dependency_evaluated を再記録し、遷移 guard を再評価する |
| needs_revision completed | revision reference と source revision を確認して `ready` か `assigned` へ戻す |
| deferred lifted | Human PM resume reference と defer origin state / checkpoint reference により、`awaiting_human_start` / `review_pending` / `human_decision_required` の該当先へ guarded に戻す |
| cancelled run | 同じ run を再開せず、新 run または superseding run を作る |
| partial completion exists | current input と一致する場合のみ reuse 候補。なければ stale |
| orphaned handoff exists | close / supersede / reassign を明示してから再開 |

## 17. Conflict handling

conflict は保守的に可視化し、平均化しない。

### 対象ケース

* QA passed だが unresolved issue あり
* Policy ok だが approval boundary concern あり
* Summary が missing evidence を示す
* PM briefing が ready だが source artifact 不足
* QA / Policy / Summary 間で結論矛盾
* External Executor completion report と Git diff 不一致
* test result と completion claim 不一致
* role assignment と実際の producer 不一致
* duplicate execution result が不一致

### 原則

* conflict を平均化しない。
* last-write-wins にしない。
* Orchestrator が独断で勝者を決めない。
* conflict を state / event / escalation へ残す。
* stop-level conflict は pre-completion では `review_pending` または `blocked` に留め、final decision gate 前に解消または明示判断する。
* source artifact へ戻れるようにする。
* Formal Approval を AI が自動確定しない。

| Case | Handling principle | Typical state impact |
| --- | --- | --- |
| QA passed + unresolved issue | pass を green 完了に丸めず conflict visible。pre-completion では checkpoint 要求下の `review_pending` または `blocked` | `review_pending` or `blocked` |
| Policy ok + approval boundary concern | policy ok を acceptance 扱いしない。pre-completion では checkpoint 要求下の `review_pending` または `blocked` | `review_pending` or `blocked` |
| Summary shows missing evidence | briefing ready でも missing を保持 | `review_pending` or `needs_revision` |
| PM briefing ready but source missing | traceability 不足として block | `blocked` |
| QA / Policy / Summary contradiction | conflict_detected + escalation。pre-completion では `review_pending` または `blocked` に留める | `review_pending` or `blocked` |
| Executor report vs Git diff mismatch | self-report より source を優先 | `blocked` |
| test result vs completion claim mismatch | completed_by_agent へ自動進行しない | `review_pending` or `blocked` |
| role assignment mismatch | silent substitution 疑い | `blocked` or `cancelled` candidate |
| duplicate results differ | duplicate と conflict を残す。pre-completion では `review_pending` または `blocked` | `review_pending` or `blocked` |

## 18. Deadlock / livelock prevention

### 対象候補

* cyclic dependency 検出候補
* all roles waiting 状態
* repeated retry without progress
* repeated revision loop
* Human PM checkpoint 待ち
* orphaned handoff
* unavailable role
* stale dependency
* contradictory guards

### 設計原則

* dependency cycle を silent ignore しない。
* repeated no-progress event を検出候補とする。
* retry budget exhaustion で停止する。
* revision count を履歴化する。
* Human PM 待ちは deadlock ではなく explicit wait state として扱う。
* deadlock 検出時は escalation する。
* Orchestrator が scope を拡大して解消しない。
* actual detection logic は今回実装しない。

| Pattern | Prevention principle |
| --- | --- |
| cyclic dependency | dependency graph 上で cycle candidate を可視化し escalation |
| all roles waiting | waiting reason を列挙し、owner 不在なら escalation |
| repeated retry without progress | retry exhaustion で停止 |
| repeated revision loop | revision count を履歴化し Human PM へ上げる |
| Human PM checkpoint wait | explicit wait とし、自動 timeout pass を禁止 |
| orphaned handoff | owner / status reconciliation を要求 |
| unavailable role | silent substitution せず role unavailable escalation |
| contradictory guards | guard conflict を visible にし Human PM 判断へ |

## 19. Event and status artifact mapping

Task 2 の artifact family へ、Task 3 の設計を次のように反映する。

### `coordination_events.jsonl` の event candidate

* `state_transition_requested`
* `state_transition_applied`
* `state_transition_blocked`
* `dependency_evaluated`
* `dependency_waived_by_human_pm`
* `retry_requested`
* `retry_executed`
* `retry_succeeded`
* `retry_exhausted`
* `escalation_raised`
* `escalation_resolved`
* `conflict_detected`
* `resume_requested`
* `resume_applied`
* `run_deferred`
* `run_cancelled`
* `run_superseded`

### `coordination_status.json` の current field candidate

* `current_state`
* `blocked_dependencies`
* `open_conflicts`
* `pending_escalations`
* `retry_budget_status`
* `pending_human_pm_checkpoint`
* `resumable`
* `terminal`
* `latest_event_id`

重要:

* status は current view である。
* events は append-only history である。
* status だけで監査しない。
* Human PM decision を AI が捏造しない。
* event 名は候補であり、今回 Schema 化しない。

| Artifact | Mapping principle |
| --- | --- |
| `coordination_events.jsonl` | state / dependency / retry / escalation / resume の履歴 source |
| `coordination_status.json` | current state, open issue, resumable/terminal の current view |
| `handoff_records.jsonl` | handoff-level status source。run state と混同しない |
| `coordination_summary.md` | Human PM readable overview。history source にしない |

## 20. Human PM checkpoint mapping

| Checkpoint | Triggered when | What Human PM reviews | Possible outcomes | Transitions unlocked | Transitions still prohibited | Required references |
| --- | --- | --- | --- | --- | --- | --- |
| Start / scope checkpoint | plan draft 完了時 | coordination plan、scope、role assignment、forbidden actions | proceed / proceed_with_conditions / request_revision / defer / stop | `awaiting_human_start → ready` | specialist execution 開始、auto approval | plan ref、risk summary、required artifacts list |
| Risk / boundary checkpoint | dangerous action / boundary concern 検知時 | policy concern、forbidden action、least authority 違反、external boundary | stop_recommended concern のみ proceed_with_conditions 候補。confirmed forbidden action / stop_required では request_revision / stop / reject / cancel | 条件付き `review_pending` 維持または revise | consequential transition、自動 external handoff、same-run dangerous continuation | policy note、risk flags、boundary refs |
| Conflict / missing evidence checkpoint | conflict または missing evidence が unresolved のとき | conflict record、missing evidence list、source traceability gap | request_missing_evidence / request_revision / defer / stop / proceed_with_conditions | `review_pending` 維持、`needs_revision`、`deferred`、`cancelled`。`completed_by_agent` は guard再評価後に Controller のみが候補化 | green 化、自動 acceptance、final decision state への直行 | conflict refs、evidence refs |
| Final decision checkpoint | AI-side completion claim 後 | PM briefing、specialist outputs、source refs、open escalations | accept / request_revision / request_missing_evidence / defer / stop / reject | `human_decision_required → accepted_by_human_pm` | Formal Approval 自動化、External Executor 自動投入 | PM briefing ref、source refs、decision ref |
| Next External Executor instruction checkpoint | next prompt candidate 準備時 | next prompt candidate、scope、forbidden actions、prior decision consistency | adopt / revise / defer / reject | Human-controlled external handoff | automatic External Executor invocation | Human PM decision ref、next prompt ref |

必須原則:

* Start Gate 前に specialist execution 開始しない。
* conflict / missing evidence を Human PM 未確認のまま green にしない。
* Final decision checkpoint 前に `accepted_by_human_pm` へ進めない。
* Next instruction checkpoint 前に External Executor へ投入しない。
* checkpoint outcome を AI が代筆しない。
* Conflict checkpoint を要求することと、run state を `human_decision_required` にすることを混同しない。

## 21. Standard scenario

現在の PoC に即した正常系の標準例を次のように置く。

```text
Task intake
→ plan draft
→ Human PM Start Gate
→ Summary / QA / Policy assignment
→ parallel specialist execution
→ handoff completion
→ dependency evaluation
→ conflict check
→ PM briefing
→ completed_by_agent
→ Human PM decision
→ accepted_by_human_pm
→ next prompt candidate
→ Human-controlled Cline handoff
```

| Stage | Run state | Primary dependency | Event candidate | Human PM involvement |
| --- | --- | --- | --- | --- |
| Task intake | `draft` | task context available | `state_transition_requested` | optional |
| plan draft | `awaiting_human_start` | coordination plan exists | `state_transition_applied` | checkpoint review 準備 |
| Human PM Start Gate | `awaiting_human_start` | Human PM start dependency | `dependency_evaluated` | required |
| specialist assignment | `assigned` | explicit role assignment | `state_transition_applied` | conditions review if any |
| parallel specialist execution | `in_progress` | shared inputs available | `handoff_accepted` / `dependency_evaluated` | only if blocked |
| handoff completion | `handoff_pending` | required handoff outputs | `handoff_completed` | not yet final decision |
| dependency evaluation | `review_pending` | evidence / conflict dependency | `dependency_evaluated` | optional |
| conflict check | `review_pending` | required specialist outputs | `conflict_detected` or none | if conflict exists |
| PM briefing | `review_pending` | briefing source refs | `state_transition_applied` | briefing review |
| completed_by_agent | `completed_by_agent` | AI outputs complete | `state_transition_applied` | pending final gate |
| Human PM decision | `human_decision_required` | Human PM decision dependency | `human_decision_requested` | required |
| accepted_by_human_pm | `accepted_by_human_pm` | explicit Human PM acceptance | `state_transition_applied` | required |
| next prompt candidate | terminal run + next-step candidate | Human PM decision ref | `next_prompt_candidate_created` | required |
| Human-controlled Cline handoff | outside run completion boundary | Human PM explicit action | `external_handoff_requested` | required |

## 22. Exception scenarios

| Case | Detected condition | Retry? | Escalation? | Run state | Human PM required? | Next allowed action |
| --- | --- | --- | --- | --- | --- | --- |
| 1. `test_result` missing | QA input の required evidence 欠落 | no | yes | `blocked` または `review_pending` | yes | missing evidence request / revise |
| 2. QA / Policy recommendation conflict | specialist conclusions 矛盾 | no | yes | `review_pending` または `blocked` | yes | conflict / missing evidence checkpoint、request_revision、request_missing_evidence |
| 3. transient generator failure | deterministic derived artifact 生成の一時失敗 | yes, bounded | yes after exhaustion | `in_progress` | no unless exhausted | retry |
| 4. retry exhausted | bounded retry 終了 | no more automatic | yes | `blocked` | yes | decide revise / defer / stop |
| 5. role unavailable | assignee 不在 / 応答不能 | conditional | yes | `blocked` | yes | replan or defer |
| 6. Human PM defer | explicit defer decision | no | no additional by default | `deferred` | yes | wait for Human PM resume |
| 7. forbidden action detected | confirmed forbidden action または non-waivable boundary violation | no | yes, stop-required | `blocked` | yes | request_revision / stop / reject / cancel |
| 8. External Executor completion report と Git diff 不一致 | source inconsistency | no | yes | `blocked` | yes | investigate evidence |
| 9. Orchestrator silent substitution detected | delegation evidence mismatch | no | yes, stop-level | `blocked` | yes | explicit reassignment or cancel |
| 10. dependency cycle detected | cyclic dependency 候補 | no | yes | `blocked` | yes | break cycle via replan |

## 23. Anti-automation-overreach decisions

以下を明示 decision とする。

* retry 可能だから自動実行してよいとは限らない。
* dependency が満たされたから approval されたわけではない。
* state transition 可能だから External Executor を起動してよいわけではない。
* Human PM checkpoint を timeout で自動通過しない。
* blocked を AI 都合で waive しない。
* `non-waivable` boundary を same run のまま `proceed_with_conditions` で通さない。
* confirmed forbidden action を同じ run で waive しない。
* `stop_required` と `stop_recommended` を同じ扱いにしない。
* retry 回数増加で意味上の問題を隠さない。
* Orchestrator が role 不足を代行して解消しない。
* current status を履歴 source として扱わない。
* AI が Human PM outcome を推測しない。

## 24. Design decisions and deferred decisions

### 今回確定する design decisions

* run state / handoff status / Human PM decision の分離
* canonical run state vocabulary
* guarded transition
* dependency taxonomy
* dependency evaluation vocabulary
* parallelism principles
* retry eligibility principles
* bounded retry
* escalation taxonomy / severity / routing
* blocked / deferred / revision / cancelled 分離
* resume guard re-evaluation
* conflict visibility
* deadlock prevention principles
* event / status mapping

### Deferred decisions

* JSON Schema
* exact state enum の最終固定
* retry 回数
* timeout 値
* backoff algorithm
* workflow engine
* queue / event bus
* actual parallel runtime
* deadlock detection implementation
* transition validator
* dependency evaluator
* PM cockpit UI
* External Executor connector
* persistence backend

## 25. Recommended follow-up backlog

```text
Sprint 15 Task 4:
Manual coordination scenario and sample artifacts

Sprint 15 Task 5:
Minimal guarded coordination implementation plan
```

必要に応じて、次を挟む optional candidate もあり得る。

```text
Optional Task:
Coordination state / handoff / event Schema design
```

ただし、Task 番号・順序は Human PM が最終決定する。今回 Schema や sample artifact は作成しない。

## 26. Safety boundary / non-goals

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
* actual retry / parallel execution を行わない。
* raw prompt / raw response / system prompt / secret / token / `.env` を保存しない。
* unknown / missing evidence を low risk へ丸めない。
* AI の完了報告だけで完了扱いしない。
* Human PM final authority remains required.

承認境界の再確認:

* `ready` ≠ approval
* `completed_by_agent` ≠ Human PM acceptance
* `accepted_by_human_pm` ≠ Formal Approval
* `verified_by_requester` ≠ Formal Approval
* retry success ≠ approval
* dependency satisfied ≠ approval
* escalation resolved ≠ approval
* checkpoint referenced ≠ `approval.json`
* coordination run completed ≠ merge authorization
* coordination run accepted ≠ production execution authorization

## 27. Completion criteria

本設計文書の完了条件を次のとおり確認する。

* state model layers が分離されている。
* coordination run state vocabulary が定義されている。
* canonical transition model が定義されている。
* transition guards が定義されている。
* dependency taxonomy が定義されている。
* dependency evaluation vocabulary が定義されている。
* parallelism principles が定義されている。
* retry taxonomy / policy が定義されている。
* escalation taxonomy / routing が定義されている。
* blocked / deferred / needs_revision / cancelled が分離されている。
* resume / recovery principles が定義されている。
* conflict handling が定義されている。
* deadlock / livelock prevention principles がある。
* event / status artifact mapping がある。
* Human PM checkpoint mapping がある。
* normal / exception scenario がある。
* run-level completion transition を Coordination Controller だけが適用する。
* non-waivable boundary と waivable dependency が分離されている。
* confirmed forbidden action は同じ run で waive できない。
* pre-completion conflict と final `human_decision_required` state が分離されている。
* blocked transition の positive guard と completion transition の negative guard が分離されている。
* Start / Conflict / Final checkpoint から `deferred` へ入る遷移が明示されている。
* completion transition の negative guard と blocked transition の positive guard が mutually exclusive である。
* stop-required 条件では Human PM 待ちにせず fail closed で `blocked` へ入る。
* Human PM は block の解除・revision・終了判断を管理する。
* deferred resume 先が defer origin に応じて guarded に決まる。
* pre-completion defer が `completed_by_agent` を迂回しない。
* Human PM final authority と forbidden action waiver の関係が二重否定なく明記されている。
* 自動承認 / External Executor 自動起動を含まない。
* Schema / implementation を追加していない。

この文書は、Task 1 の coordination design と Task 2 の artifact / handoff design を置き換えるものではなく、state / dependency / retry / escalation の論理設計として接続する design-only 文書である。
