# Governance Schema Drafts

このディレクトリは、Governance出力の最小schema案を置く場所です。

- 現時点では validation 実装自体はまだ行っていません。
- `audit_event.schema.json` は `audit_event.jsonl` 全体用ではなく、**各行の JSON object** 用です。
- `human_summary.md` は Markdown のため JSON schema 対象外です。
- `review_result.schema.json` - 人間PMによるGovernanceレビュー結果
- Phase 1 MVP では schema を厳格化しすぎず、後続Taskで段階的に validation へ接続する前提です。
