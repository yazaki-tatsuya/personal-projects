from __future__ import annotations

import argparse
from pathlib import Path

from orchestrator.workflow import Sprint1Workflow


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AI Scrum PoC Sprint 1 orchestrator")
    parser.add_argument("--work-item-id", required=True, type=int, help="Work Item ID")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    workflow = Sprint1Workflow(Path(__file__).resolve().parent.parent)
    result = workflow.run(args.work_item_id)
    print(f"Task ID: {result['task_id']}")
    print(f"Artifacts: {result['artifacts_dir']}")
    print(f"Audit Log: {result['audit_log_path']}")


if __name__ == "__main__":
    main()

