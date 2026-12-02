from __future__ import annotations

from datetime import datetime, timezone


APPROVAL_OPTIONS = {
    "1": "approve",
    "2": "reject",
    "3": "request_changes",
    "4": "deferred",
}


class ApprovalManager:
    def prompt(self, task_id: str) -> dict:
        print("実装方針案の作成が完了しました。")
        print("コード修正に進むには人間PMの承認が必要です。")
        print()
        print("承認しますか？")
        print("[1] approve")
        print("[2] reject")
        print("[3] request_changes")
        print("[4] deferred")

        selection = ""
        while selection not in APPROVAL_OPTIONS:
            selection = input("選択してください: ").strip()

        reason = input("判断理由を入力してください: ").strip()

        return {
            "task_id": task_id,
            "decision": APPROVAL_OPTIONS[selection],
            "reason": reason,
            "approved_by": "human_pm",
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

