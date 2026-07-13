# Multi-Agent Coordination Design

> この文書は Human PM 向けの日本語 canonical 文書です。
> Sprint 15 / Phase 4 Task 1 の design-only 成果物として、Phase 3 で整備した specialist AI role と artifact を、Human PM 統制下で安全に接続する coordination layer を定義します。
> `docs/governance/102_multi_agent_coordination_design.md` 自体は approval でも execution authorization でもありません。

## 1. 文書の目的と status

この文書は、Sprint 15 / Phase 4 Task 1 の design-only 成果物です。

目的は次のとおりです。

* Phase 3 で整備した PM Assistant AI、QA AI、Policy AI、Summary AI、Prompt作成AI の役割と artifact を、安全に協調させる全体設計を定義する。
* 誰が何を読み、何を出し、どの順番で動き、どこで Handoff し、どこで止まり、どこで Human PM が go / no-go を判断するかを明文化する。
* 「AI が成果物なしに完了報告する」「Orchestrator が specialist を呼ばず全部やる」「approval 境界を誤読する」といった失敗を防ぐ coordination 原則を定義する。

この文書で明確に維持すること:

```text
機長はHuman PM
LLMは拡張知能
Agentは役割で統制する
AIを増やすほど重要になるのは性能ではなく管制設計
```

重要:

* Human PM final authority を維持する。
* この文書は coordination runtime や自動実行を実装する文書ではない。
* この文書は Formal Approval ではない。
* この文書は External Executor への execution authorization ではない。

## 2. Scope / non-scope

### この文書で定義するもの

* role assignment
* coordination lifecycle
* execution order
* agent-to-agent Handoff
* dependency categories
* retry / escalation principles
* evidence retention
* conflict visibility
* Human PM checkpoints
* guarded External Executor handoff の境界
* Orchestrator が勝手に全部行うことを防ぐ原則

### この文書で定義しないもの

* Python 実装
* JSON Schema
* generator / CLI
* 実際の agent invocation
* 実 API / LLM 呼び出し
* External Executor 自動起動
* commit / push / merge / PR 作成
* Azure / SaaS / DB / production operation
* 自動承認
* 具体的な UI 実装

## 3. 用語定義

### Human PM

最終責任者。開始判断、停止判断、revision 指示、Formal Approval、next instruction の採否を行う唯一の role。

### Coordination Controller / Orchestrator

Phase 4 における論理的な管制責務。assignment、ordering、dependency 確認、Handoff、blocked 判定、escalation 集約を担当する。

重要:

```text
この文書の Coordination Controller / Orchestrator は、
Phase 4 における論理的な管制責務を表す。
既存の agents/orchestrator_agent.py が、
この設計をすでに実装済みであることを意味しない。
```

### Specialist Agent

特定観点だけを担当する agent。自分の専門 scope を超えて判断を確定しない。

### PM Assistant AI

specialist note を束ね、Human PM 向け briefing を作る specialist integrator。最終判断者ではない。

### QA AI

品質、テスト、scope と test evidence の整合を扱う specialist。

### Policy AI

policy、approval boundary、forbidden content、危険操作境界を扱う specialist。

### Summary AI

artifact inventory、要点整理、missing / unknown visibility を扱う specialist。

### Prompt作成AI

Human PM judgment 後に、次 instruction の candidate を作る specialist。candidate を自動投入しない。

### External Executor

Cline 等の外部実行主体。指示を実行するが、その completed 報告は approval ではない。

### Coordination Plan

coordination run の開始前に、roles、inputs、expected outputs、dependency、checkpoint、forbidden actions を宣言する計画。

### Handoff

ある role が、明示された objective と required inputs を添えて次 role へ責務を移す行為。free-text の「よろしく」ではない。

### Dependency

次の stage や role が開始する前に満たす必要がある前提。hard / soft / evidence / Human PM approval / ordering の区別を持つ。

### Evidence

主張の根拠となる artifact reference。AI の自己申告ではなく、Git 差分、テスト結果、ログ、Governance artifact、note reference などの一次情報を含む。

### Escalation

AI が安全に進められない、または意味上の判断が必要なときに Human PM へ戻すこと。retry の代替ではない。

### Human PM Checkpoint

重要遷移の前に Human PM が go / no-go / revise / defer を判断する明示的な gate。

## 4. Role and authority model

| Role | Primary responsibility | Reads | Produces | May recommend | Must not do | Escalates when |
| --- | --- | --- | --- | --- | --- | --- |
| Human PM | 最終判断、開始可否、停止、Formal Approval、next instruction 採否 | coordination plan、specialist outputs、source artifact、approval.json | Human judgment、正式な proceed / stop / reject、採用済み next instruction | proceed、proceed_with_conditions、request_revision、request_missing_evidence、defer、stop、reject | 権限境界を AI に暗黙委譲しない | evidence 不足、矛盾、危険操作、境界越え、重要判断時 |
| Coordination Controller / Orchestrator | plan 宣言、role assignment、dependency 確認、Handoff、conflict visibility、checkpoint 集約 | task context、Governance artifacts、role definitions、specialist outputs | coordination plan draft、assignment record、handoff record、dependency status、conflict summary | assignment、next review stage、blocked / needs_revision candidate | specialist のふりをして成果物を代作しない、approval しない、自動実行を閉ループ化しない | required input 欠落、role 未割当、矛盾、Human PM gate 未通過、dangerous transition |
| PM Assistant AI | specialist note を統合し PM briefing を作る | QA / Policy / Summary notes、Governance outputs、source references | PM briefing、decision support、attention summary | Human PM 向け next action recommendation | Formal Approval しない、specialist note を置換しない | specialist note 欠落、cross-note conflict、source traceability 不足 |
| QA AI | quality / test / scope specialist review | qa_result、test_result、git diff、human summary、evidence | QA note、test risk summary、missing test / evidence note | qa_ok_candidate、qa_needs_fix_candidate、qa_unknown_candidate | approval しない、Policy 判断しない、次 prompt を作らない | test evidence missing、不一致、scope 外変更、not_run / failed |
| Policy AI | policy / approval boundary / forbidden content specialist review | policy_decision、approval boundary artifacts、audit、git diff、human summary | Policy note、boundary concern、stop recommendation candidate | policy_ok_candidate、needs_human_review、stop recommendation | approval しない、QA 判断しない、自動 retry で危険操作を進めない | forbidden content 疑い、approval boundary concern、dangerous operation、required evidence missing |
| Summary AI | artifact inventory と missing / unknown visibility の整理 | Governance artifacts、specialist outputs、source references | artifact summary、missing / unknown evidence list、change overview | review attention の優先順 | approval しない、矛盾を消さない | source artifact 不足、unknown 多発、specialist output 欠落 |
| Prompt作成AI | 次 instruction の candidate 作成 | finalized Human PM decision、review result、constraints、allowed / forbidden scope | next prompt candidate、prompt checklist、instruction risk note | 次 instruction wording | 自動投入しない、scope を勝手に拡大しない、approval と混同しない | finalized Human PM decision 不足、scope ambiguity、dependency 未充足 |
| External Executor | Human が投入した instruction の実行 | Human が明示投入した instruction、allowed local context | 実行結果、diff、test output、completion report | 実行完了報告 | approval claim しない、自動的に次 run を開始しない | 実行不能、権限不足、危険操作、想定外変更 |

必須原則:

* Orchestrator は coordination を担当し、専門成果物を specialist のふりをして代作しない。
* Specialist Agent は自分の担当 scope を越えない。
* Prompt作成AI は次の指示文 candidate を作るだけで、自動投入しない。
* External Executor の completed 報告を approval として扱わない。
* Human PM だけが最終判断する。

## 5. Coordination principles

### 5.1 Artifact-first

会話上の印象ではなく、artifact reference と evidence reference を中心に coordination する。

### 5.2 Explicit assignment

誰がどの role を担当するかを plan と assignment record に明示する。

### 5.3 Plan before execution

specialist execution より先に coordination plan を宣言し、Human PM Start Gate を通す。

### 5.4 Explicit handoff

次 role に何を依頼するか、required inputs と expected outputs を付けて明示する。

### 5.5 No hidden shared memory

```text
エージェントが同じマシン、同じLLM、同じconversation context上に存在していても、
自動的に知識共有されたとはみなさない。
共有は artifact / handoff record / evidence reference を通じて明示する。
```

### 5.6 Least authority

各 role は必要最小限の責務だけを持ち、approval や危険操作を暗黙に引き受けない。

### 5.7 Source traceability

PM briefing や summary から source artifact に戻れる構造を維持する。

### 5.8 Unknown remains unknown

missing / unknown evidence は low risk に丸めず、そのまま visible にする。

### 5.9 Contradiction remains visible

QA / Policy / Summary / PM briefing 間の矛盾は消さず、Human PM へそのまま上げる。

### 5.10 Escalation over silent fallback

意味上の問題は fallback でごまかさず、Human PM へ escalate する。

### 5.11 Bounded retry

retry は設計候補として bounded に扱い、無限 retry をしない。

### 5.12 Human PM checkpoint before consequential transition

specialist 開始前、最終判断前、External Executor handoff 前などの重要遷移では Human PM checkpoint を必須にする。

### 5.13 Producer and reviewer separation

生成役と sole reviewer を同じ role にしない。特に Orchestrator が producer と reviewer を兼ねて完了扱いしない。

### 5.14 No automatic external execution

next prompt candidate は candidate のままとし、External Executor へ自動投入しない。

## 6. Coordination lifecycle

標準 lifecycle は、0〜10の11段階を候補とする。

### 0. Intake

* owner: Coordination Controller / Orchestrator
* required input: task context、External Executor output または Governance input/output、既知の constraints
* expected output: intake summary、required / optional input classification
* entry condition: 新しい coordination run を扱う必要がある
* exit condition: required input 候補と不足項目が整理される
* escalation condition: repository root 不明、required artifact 不在、scope ambiguity
* Human PM involvement: 必要に応じて task scope の初期確認

### 1. Coordination Plan Draft

* owner: Coordination Controller / Orchestrator
* required input: intake summary、role definitions、known constraints
* expected output: coordination plan draft、role assignment draft、dependency draft
* entry condition: intake 完了
* exit condition: 誰が何をするかが明示される
* escalation condition: role ambiguity、delegation evidence 不足、forbidden transition 懸念
* Human PM involvement: plan draft を確認可能な形にする

### 2. Human PM Start Gate

* owner: Human PM
* required input: coordination plan draft、risk / boundary summary
* expected output: proceed / proceed_with_conditions / request_revision / defer / stop
* entry condition: plan draft 完了
* exit condition: specialist assignment を始めてよいかが明示される
* escalation condition: required input 不足、risk 未整理、scope 過大
* Human PM involvement: 必須

重要:

* Human PM Start Gate 前に specialist AI の実行を開始しない。

### 3. Specialist Assignment

* owner: Coordination Controller / Orchestrator
* required input: Human PM Start Gate outcome、coordination plan
* expected output: assignment record、handoff record draft
* entry condition: Human PM が開始条件を許可または条件付き許可
* exit condition: 各 specialist への scope、inputs、expected outputs が明示される
* escalation condition: role 未割当、required inputs 欠落、条件付き proceed の条件未反映
* Human PM involvement: 条件付き proceed の監視

### 4. Specialist Execution

* owner: 各 Specialist Agent
* required input: accepted handoff、required artifacts、constraints
* expected output: specialist output reference、known unknowns、risk / issue summary
* entry condition: assignment 済み、required input 充足
* exit condition: specialist output 生成または blocked / clarification 要求
* escalation condition: required input 欠落、scope ambiguity、forbidden content 疑い、dangerous boundary
* Human PM involvement: blocked や clarification が発生した場合に介入

### 5. Evidence Collection

* owner: Coordination Controller / Orchestrator
* required input: specialist outputs、source artifact refs
* expected output: evidence status、missing / unknown evidence list
* entry condition: specialist output が返る
* exit condition: output と source traceability が整理される
* escalation condition: primary evidence 欠落、AI self-report のみ、reference 切れ
* Human PM involvement: high / unknown risk のとき確認

### 6. Cross-note / Conflict Check

* owner: Coordination Controller / Orchestrator
* required input: QA / Policy / Summary outputs、evidence status
* expected output: conflict record、conservative aggregation summary
* entry condition: specialist outputs が少なくとも一通り揃う、または欠落が明示される
* exit condition: conflict が visible になり、隠れた矛盾がない
* escalation condition: contradictory conclusions、approval boundary confusion、missing specialist note
* Human PM involvement: conflict / missing evidence がある場合に必須

### 7. PM Briefing Integration

* owner: PM Assistant AI
* required input: specialist notes、evidence status、conflict record
* expected output: PM briefing integrated view
* entry condition: specialist outputs と conflict visibility が整理済み
* exit condition: Human PM が source artifact に戻れる briefing が作られる
* escalation condition: source artifact traceability 不足、missing specialist note、briefing の green 化傾向
* Human PM involvement: integrated view を入口として確認

### 8. Human PM Decision Gate

* owner: Human PM
* required input: PM briefing、specialist notes、source artifact references、conflict record
* expected output: proceed / proceed_with_conditions / request_revision / request_missing_evidence / defer / stop / reject
* entry condition: PM briefing と source references が提示されている
* exit condition: Human judgment が明示される
* escalation condition: evidence 不足、矛盾未解消、dangerous boundary、approval ambiguity
* Human PM involvement: 必須

重要:

* Human PM Decision Gate 前に Formal Approval を確定しない。
* coordination 完了と Human PM acceptance を分ける。

### 9. Next Prompt Candidate

* owner: Prompt作成AI
* required input: finalized Human PM decision、constraints、allowed / forbidden scope
* expected output: next prompt candidate
* entry condition: Human PM Decision Gate により次 instruction 候補作成が許可される
* exit condition: Human PM が採用・修正・保留・却下できる candidate がある
* escalation condition: finalized decision 不足、scope 拡大、required inputs 欠落
* Human PM involvement: candidate 採否を必ず判断する

重要:

* Next Prompt Candidate 作成後も External Executor へ自動投入しない。

### 10. Human-controlled External Executor Handoff

* owner: Human PM
* required input: next prompt candidate、Human PM final choice
* expected output: Human が明示的に投入した next instruction、または保留 / 却下
* entry condition: next prompt candidate が存在し、Human PM が確認可能
* exit condition: Human が採用・修正・保留・却下のいずれかを選ぶ
* escalation condition: approval と instruction adoption の混同、dangerous action、evidence 不足
* Human PM involvement: 必須

重要:

* missing evidence があれば先に進んだように見せない。
* optional input 不足と required input 不足を区別する。

## 7. Coordination state model candidate

今回の state model は将来の state machine 候補であり、実装ではありません。
この state model candidate は、個別の specialist task ではなく、coordination run全体 の状態を表す論理モデルです。
個別 specialist の詳細状態は後続 Task で別途設計候補とします。

### 状態語彙候補

```text
draft
awaiting_human_start
ready
assigned
in_progress
handoff_pending
review_pending
human_decision_required
needs_revision
blocked
cancelled
completed_by_agent
accepted_by_human_pm
```

必須要件:

* `completed_by_agent` と `accepted_by_human_pm` を別状態にする。
* `blocked` と `needs_revision` を分ける。
* `human_decision_required` を明示する。
* 状態遷移は設計候補であり、今回実装しない。
* 自動的に `accepted_by_human_pm` へ遷移しない。

| Current state | Trigger | Next state candidate | Who may trigger | Required evidence | Human PM required |
| --- | --- | --- | --- | --- | --- |
| draft | coordination plan draft 作成 | awaiting_human_start | Coordination Controller / Orchestrator | intake summary、plan draft | no |
| awaiting_human_start | Start Gate で proceed | ready | Human PM | plan draft、boundary summary | yes |
| awaiting_human_start | Start Gate で request_revision | needs_revision | Human PM | revision request | yes |
| ready | specialist を明示 assignment | assigned | Coordination Controller / Orchestrator | assignment record、Handoff draft | no |
| assigned | specialist が受領し開始 | in_progress | Specialist Agent | accepted Handoff、required inputs | no |
| assigned | required input 欠落を検知 | blocked | Specialist Agent / Orchestrator | missing required inputs list | no |
| in_progress | specialist output 生成 | handoff_pending | Specialist Agent | output refs、known unknowns | no |
| handoff_pending | evidence / conflict check 完了 | review_pending | Coordination Controller / Orchestrator | evidence status、conflict record | no |
| review_pending | AI-side coordination outputs が揃う | completed_by_agent | Coordination Controller / Orchestrator | specialist outputs、evidence status、conflict record、PM briefing | no |
| completed_by_agent | Human PM review を要求 | human_decision_required | Coordination Controller / Orchestrator | completion claim、source refs、PM briefing | no |
| human_decision_required | Human PMがproceed / proceed_with_conditions | accepted_by_human_pm | Human PM | Human judgment reference | yes |
| human_decision_required | Human PM が request_revision / request_missing_evidence | needs_revision | Human PM | revision / missing evidence request | yes |
| human_decision_required | Human PM が defer | blocked | Human PM | defer reason | yes |
| human_decision_required | Human PM が stop / reject | cancelled | Human PM | stop / reject reason | yes |
| blocked | clarification / missing evidence 補完 | ready / assigned | Human PM / Orchestrator | added evidence、clarification result | conditional |
| needs_revision | revision plan 再作成 | awaiting_human_start / assigned | Orchestrator / Human PM | updated plan or output | conditional |
| any active state | stop / reject / cancel | cancelled | Human PM | stop / reject reason | yes |

accepted_by_human_pmは、
この coordination run の成果物を Human PM が受理した状態を表す。

これは必ずしも `approval.json` による Formal Approval、
merge 承認、production execution authorization を意味しない。

したがって、次を維持する。

* accepted_by_human_pm ≠ automatic Formal Approval
* accepted_by_human_pm ≠ merge authorization
* accepted_by_human_pm ≠ production execution authorization

## 8. Handoff contract candidate

将来の handoff artifact / schema の logical field 候補を以下に整理する。

```text
coordination_run_id
task_id
handoff_id
from_role
to_role
objective
scope
allowed_inputs
required_inputs
optional_inputs
expected_outputs
acceptance_checks
dependencies
constraints
forbidden_actions
evidence_refs
known_unknowns
risk_flags
escalation_conditions
status
created_at
completed_at
```

設計原則:

* 今回 JSON Schema は作らない。
* raw prompt / raw response / system prompt / secret / token / `.env` は handoff へ保存しない。
* free-text の「よろしく」だけで handoff しない。
* `expected_outputs` と `acceptance_checks` を必須概念にする。
* handoff receiver が scope を勝手に拡大しない。
* required input が不足する場合、受領したふりをせず `blocked` または clarification へ戻す。

推奨 logical contract:

| Field | Purpose |
| --- | --- |
| objective | 何を達成する handoff か |
| scope | 対象範囲と対象外範囲 |
| required_inputs | これがなければ開始できない入力 |
| optional_inputs | なくても開始できるが quality に影響する入力 |
| expected_outputs | receiver が返すべき artifact / note / record |
| acceptance_checks | completion claim の前に満たす確認項目 |
| dependencies | ordering / evidence / Human PM gate 依存 |
| constraints | design-only、no hidden execution などの拘束条件 |
| forbidden_actions | approval、auto-execution、scope expansion などの禁止 |
| evidence_refs | source artifact 参照 |
| known_unknowns | 既知の欠落や曖昧さ |
| escalation_conditions | どの条件で Human PM へ戻すか |

## 9. Dependency and execution order design

### dependency の種類

* hard dependency: ないと次へ進めない依存
* soft / optional dependency: なくても進めるが warning と quality 低下を伴う依存
* evidence dependency: 根拠 artifact が必要な依存
* Human PM approval dependency: Human PM checkpoint の結果を必要とする依存
* ordering dependency: 手順上の前後関係による依存

### 推奨 DAG

```text
External Executor output
        ↓
Governance input / output available
        ↓
Coordination Plan Draft
        ↓
Human PM Start Gate
        ↓
Summary AI ─┐
QA AI      ├─> Cross-note / Conflict Check
Policy AI  ┘
                ↓
PM Assistant AI / PM briefing
                ↓
Human PM Judgment
                ↓
Prompt作成AI
                ↓
Human-controlled next instruction
```

説明:

* QA / Policy / Summary は required input が揃えば並行候補にできる。
* PM briefing は specialist note を置き換えない。
* missing specialist note を green として扱わない。
* Prompt作成AI は finalized Human PM decision を dependency とする。
* PM briefing だけを根拠に next prompt を自動確定しない。
* External Executor 再実行は Human PM の明示操作に依存する。

### dependency 原則

1. External Executor output があるだけでは specialist review を始めない。
2. Coordination Plan と Human PM Start Gate が hard dependency になる。
3. specialist output の completed claim は evidence dependency を満たさなければ review_pending に進めない。
4. Human PM Decision Gate は Formal Approval dependency と next instruction candidate dependency を分ける。

## 10. Retry / escalation design

retry と escalation は別概念として扱う。

### Retry 候補

* transient read error
* 一時的な file access failure
* deterministic generator の一時失敗
* 同じ入力で安全に再実行できる処理

### Retry してはいけないもの

* policy blocked
* forbidden content 疑い
* required evidence missing
* scope ambiguity
* Human PM 判断が必要
* AI 間の結論矛盾
* External Executor の危険操作
* Azure / SaaS / DB / production 操作
* approval が必要な遷移

### 設計原則

* retry は bounded である。
* 無限 retry をしない。
* retry 回数を増やして意味上の問題を隠さない。
* retry exhaust 後は Human PM へ escalate する。
* dangerous / consequential action は自動 retry しない。
* retry 回数の具体値は今回の文書では design candidate として扱い、固定しない。

### 区別の目安

| Situation | Retry? | Escalate? | Reason |
| --- | --- | --- | --- |
| file access が一時的に失敗 | candidate | after bounded retry if unresolved | 技術的 transient 問題 |
| test_result.txt が missing | no | yes | required / evidence 問題 |
| Policy AI が blocked を示す | no | yes | 意味上の stop recommendation |
| QA と Policy の推奨が矛盾 | no | yes | conflict を Human PM が判断すべき |
| next prompt candidate の wording 微修正 | conditional | conditional | Human PM decision 依存 |

## 11. Conflict resolution and conservative aggregation

以下のケースは conservative aggregation で扱う。

### QA passed だが QA note に unresolved issue がある

`passed` を green 完了に丸めず、「QA status positive だが unresolved issue あり」として conflict visible にする。

### Policy ok だが approval boundary concern がある

Policy ok を approval と誤読せず、approval boundary concern を stop recommendation candidate として残す。

### Summary が missing evidence を示す

PM briefing が ready でも、missing evidence を unresolved のまま visible にし、ready を acceptance と混同しない。

### PM briefing が ready に見えるが source artifact が不足している

briefing convenience より source traceability を優先し、evidence 不足として Human PM に戻す。

### Specialist Agent 間で結論が矛盾する

平均化しない。Orchestrator が独断で勝者を決めない。conflict record を作成し Human PM に上げる。

### External Executor 報告と Git 差分・テスト結果が一致しない

AI completion claim を優先しない。source artifact 不一致として blocked または human_decision_required に戻す。

### 原則

* 矛盾を消さない。
* 平均化しない。
* green へ丸めない。
* Orchestrator が独断で勝者を決めない。
* conflict として Human PM へ上げる。
* source artifact へ戻れるようにする。
* Policy blocked / forbidden content 疑いは stop recommendation として可視化する。
* ただし AI が Formal Approval や最終 reject を自動確定しない。

## 12. Evidence and audit trail design

coordination で残すべき証跡候補は以下のとおり。

* coordination plan
* declared role assignment
* handoff record
* dependency status
* specialist output references
* missing / unknown evidence
* retry history
* escalation record
* conflict record
* Human PM checkpoint result reference
* next prompt candidate reference
* source artifact traceability

設計原則:

* AI の自己申告だけを evidence としない。
* Git 差分、テスト結果、ログ、artifact を一次情報として扱う。
* raw prompt / raw response / system prompt / secret / token / `.env` を保存しない。
* Human PM judgment そのものを AI が勝手に生成しない。
* `approval.json` は Human PM controlled artifact のままとする。

### audit trail candidate

| Record | Why it matters |
| --- | --- |
| coordination plan reference | 何を誰に任せたかを後から検証できる |
| role execution record | Orchestrator の self-execution を検知しやすくする |
| handoff record | 入出力と scope を明示できる |
| dependency status | 何を満たして進んだかを説明できる |
| conflict record | 矛盾を消していないことを示せる |
| Human PM checkpoint result reference | go / no-go の責任境界を保持できる |
| retry / escalation history | 技術的失敗と意味上の停止を区別できる |

## 13. Anti-self-execution controls

「Orchestrator が勝手に全部ひとりでやる」問題を防ぐための制御候補を定義する。

### 必須制御

* work 開始前の coordination plan declaration
* role assignment の明示
* role ごとの allowed responsibility の明示
* specialist artifact は担当 specialist の出力として追跡する
* Orchestrator が specialist のふりをして出力しない
* specialist unavailable 時に silent substitution しない
* substitution が必要なら Human PM approval を要求する
* producer と sole reviewer を同一 role にしない
* no delegation evidence の場合は coordination incomplete として扱う
* task scope の無断拡大を禁止する
* 「効率が良いから自分で全部行った」を許可理由にしない

### 将来 artifact 候補

* delegation evidence
* role execution record
* substitution request record
* coordination incomplete record

重要:

* これらは将来 artifact 候補であり、今回ファイルや schema は追加しない。

## 14. Human PM checkpoints

Human PM checkpoint は数を増やすためではなく、重要遷移に絞って設ける。

| Checkpoint | What Human PM reviews | Possible Human PM outcomes | What cannot proceed without it | Evidence required |
| --- | --- | --- | --- | --- |
| Start / scope checkpoint | coordination plan、role assignment、scope、constraints | proceed / proceed_with_conditions / request_revision / defer / stop | specialist assignment と specialist execution | plan draft、required / optional input classification、boundary summary |
| Risk / boundary checkpoint | dangerous action、approval boundary、forbidden content concern、least authority 違反 | proceed_with_conditions / request_revision / request_missing_evidence / stop / reject | consequential transition、dangerous handoff、boundary 越え | policy concerns、risk flags、forbidden actions list |
| Conflict / missing evidence checkpoint | conflict record、missing / unknown evidence、cross-note discrepancy | request_missing_evidence / request_revision / defer / stop / proceed_with_conditions | PM briefing の green 化、next decision 進行 | conflict summary、evidence status、source refs |
| Final decision checkpoint | PM briefing、specialist notes、source artifacts、decision options | proceed / proceed_with_conditions / request_revision / request_missing_evidence / defer / stop / reject | Human PM acceptance、next prompt candidate 作成 | PM briefing、QA / Policy / Summary outputs、traceability refs |
| Next External Executor instruction checkpoint | next prompt candidate、scope、forbidden actions、decision consistency | adopt / revise / defer / reject | External Executor への instruction handoff | finalized Human PM decision、next prompt candidate、scope / boundary checks |

明示事項:

* これらは Human PM の選択肢であり、AI が自動確定しない。
* `approved next instruction` と Formal Approval を混同しない。

## 15. Standard flow example

### 標準例

```text
Cline が Task を完了報告
→ input builder / converter で Governance artifact を準備
→ Coordination Controller が plan draft を作成
→ Human PM が開始可否を確認
→ Summary / QA / Policy へ明示 assignment
→ 各 specialist が artifact ベースで note を生成
→ conflict / missing evidence を整理
→ PM Assistant AI が PM briefing を作成
→ Human PM が source artifact も確認して判断
→ Prompt作成AI が次指示文 candidate を作成
→ Human PM が採用・修正・保留を判断
→ Human が Cline へ投入
```

### 例外ケース

#### `test_result.txt` が missing

QA AI は `qa_result.json` だけで判定したふりをせず、evidence dependency 不足として `qa_unknown_candidate` または missing evidence を返す。Orchestrator は green にしない。

#### Policy AI が blocked を示す

retry ではなく escalation。Human PM が boundary を確認するまで次の consequential transition に進まない。

#### QA と Policy の推奨が矛盾する

conflict record を作成し、PM briefing に埋もれさせず Human PM Attention へ上げる。

#### Orchestrator が specialist を呼ばずに自分で完了しようとする

delegation evidence 不足として coordination incomplete 扱いにし、Human PM approval なしの substitution を禁止する。

## 16. Guarded External Executor handoff boundary

今回の前提は External Executor を自動実行しないことである。ここでは境界だけを定義する。

* next prompt は candidate である。
* Human PM が採用・修正・保留・却下する。
* approved next instruction と Formal Approval を混同しない。
* Human が明示的に Cline 等へ投入する。
* External Executor completed 後は再び Governance artifact へ戻す。
* 自動 loop closure は未実装である。
* commit / push / merge / PR 作成は今回対象外である。

重要:

* External Executor completed ≠ approval
* Agent task completed ≠ Human PM acceptance
* Coordination run completed ≠ Formal Approval

## 17. Design decisions and deferred decisions

### 今回確定する design decisions

* artifact-first coordination
* explicit assignment
* Human PM checkpoints
* no silent substitution
* `completed_by_agent` と `accepted_by_human_pm` の分離
* bounded retry / escalation
* no automatic External Executor invocation
* contradiction remains visible
* unknown remains unknown
* Coordination Controller / Orchestrator を logical role として定義し、既存 `OrchestratorAgent` 実装と混同しない

### 後続 Task へ送る deferred decisions

* handoff JSON Schema の具体形式
* state machine の実装
* coordination artifact の file naming
* CLI / generator
* retry 回数の具体値
* orchestration runtime
* PM cockpit UI
* agent SDK / model selection
* actual parallel execution
* External Executor connector

## 18. Recommended follow-up backlog

過度に固定しすぎず、次の候補を整理する。

```text
Sprint 15 Task 2:
Handoff contract and coordination artifact design

Sprint 15 Task 3:
Coordination state machine, dependency, retry, and escalation design

Sprint 15 Task 4:
Manual coordination scenario and sample artifacts

Sprint 15 Task 5:
Minimal guarded coordination implementation plan
```

注記:

* Task 番号・名称は Human PM が最終決定する。
* Task 1 の文書内では、次 Task の実装を開始しない。
* 自動実行や production operation へ飛ばない。

## 19. Safety boundary / non-goals

以下を再掲する。

* Human PM を置き換えない。
* 自動承認しない。
* `approval.json` を AI が生成・更新しない。
* External Executor を自動起動しない。
* next prompt を自動投入しない。
* commit / push / merge / PR 作成を行わない。
* Azure / SaaS / DB / production operation を行わない。
* 実 API / LLM 呼び出しを行わない。
* raw prompt / raw response / system prompt / secret / token / `.env` を保存しない。
* unknown / missing evidence を low risk へ丸めない。
* AI の完了報告だけで完了扱いしない。
* Git 差分・テスト・ログ・artifact・evidence を確認する。

承認境界の再確認:

* External Executor completed ≠ approval
* Agent task completed ≠ Human PM acceptance
* QA pass ≠ approval
* Policy pass ≠ approval
* Review ok ≠ approval
* Summary generated ≠ approval
* Artifact summary ≠ Formal Approval
* PM briefing generated ≠ approval
* PM briefing integrated view ≠ approval
* Next prompt readiness ≠ approval
* Coordination run completed ≠ Formal Approval
* Human PM final authority remains required

## 20. Completion criteria

Task 1 の完了条件を次のとおり整理する。

* coordination role と authority が定義されている。
* standard lifecycle が定義されている。
* state model 候補が定義されている。
* handoff contract 候補が定義されている。
* dependency / ordering が定義されている。
* retry / escalation が区別されている。
* conflict を Human PM へ上げる原則がある。
* evidence / audit trail が定義されている。
* Orchestrator の self-execution 防止策がある。
* Human PM checkpoints が定義されている。
* External Executor 自動起動を含まない。
* 実装・schema・CLI に踏み込んでいない。

この文書は、Phase 3 role design を置き換えるものではなく、coordination layer として接続するための設計である。
