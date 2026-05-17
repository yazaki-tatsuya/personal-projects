from __future__ import annotations

from pathlib import Path

from agents.development_agent import DevelopmentAgent
from agents.orchestrator_agent import OrchestratorAgent
from orchestrator.task_builder import build_task
from orchestrator.task_id import generate_task_id
from stores.audit_logger import AuditLogger
from stores.summary_generator import SummaryGenerator
from stores.task_store import TaskStore
from tools.approval_manager import ApprovalManager
from tools.mock_azure_devops_client import MockAzureDevOpsClient
from tools.policy_checker import PolicyChecker


class Sprint1Workflow:
    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir
        self.artifacts_root = base_dir / "artifacts"
        self.logs_root = base_dir / "logs"
        self.examples_dir = base_dir / "examples"

        self.client = MockAzureDevOpsClient(self.examples_dir / "sample_work_item.json")
        self.task_store = TaskStore(self.artifacts_root)
        self.audit_logger = AuditLogger(self.logs_root)
        self.orchestrator_agent = OrchestratorAgent()
        self.development_agent = DevelopmentAgent()
        self.policy_checker = PolicyChecker()
        self.approval_manager = ApprovalManager()
        self.summary_generator = SummaryGenerator()

    def run(self, work_item_id: int) -> dict:
        task_id = "UNKNOWN"
        try:
            self.audit_logger.log(
                task_id=task_id,
                event_type="workflow_started",
                actor="workflow",
                action="start_sprint1_workflow",
                input_data={"work_item_id": work_item_id},
            )

            work_item = self.client.get_work_item(work_item_id)
            task_id = generate_task_id(self.artifacts_root)

            self.audit_logger.log(
                task_id=task_id,
                event_type="work_item_fetched",
                actor="mock_azure_devops_client",
                action="get_work_item",
                input_data={"work_item_id": work_item_id},
                output_data=work_item,
            )
            self.audit_logger.log(
                task_id=task_id,
                event_type="task_id_generated",
                actor="task_id_generator",
                action="generate_task_id",
                output_data={"task_id": task_id},
            )

            task = build_task(work_item, task_id, created_by="orchestrator.main")
            task_dir = self.task_store.ensure_task_dir(task_id)

            work_item_path = self.task_store.write_json(task_dir, "work_item_snapshot.json", work_item)
            task_path = self.task_store.write_json(task_dir, "task.json", task)
            self.audit_logger.log(
                task_id=task_id,
                event_type="task_created",
                actor="task_builder",
                action="build_task",
                input_data={"work_item_id": work_item_id},
                output_data=task,
                related_artifacts=[work_item_path.as_posix(), task_path.as_posix()],
            )

            task_breakdown = self.orchestrator_agent.execute(task, work_item)
            task_breakdown_path = self.task_store.write_json(task_dir, "task_breakdown.agent_output.json", task_breakdown)
            self.audit_logger.log(
                task_id=task_id,
                event_type="agent_executed",
                actor="orchestrator_agent",
                action="generate_task_breakdown",
                output_data=task_breakdown,
                related_artifacts=[task_breakdown_path.as_posix()],
            )

            implementation_plan = self.development_agent.execute(task, work_item)
            implementation_plan_path = self.task_store.write_json(task_dir, "implementation_plan.agent_output.json", implementation_plan)
            self.audit_logger.log(
                task_id=task_id,
                event_type="agent_executed",
                actor="development_agent",
                action="generate_implementation_plan",
                output_data=implementation_plan,
                related_artifacts=[implementation_plan_path.as_posix()],
            )

            policy_result = self.policy_checker.evaluate(task, implementation_plan)
            policy_result_path = self.task_store.write_json(task_dir, "policy_result.json", policy_result)
            self.audit_logger.log(
                task_id=task_id,
                event_type="policy_checked",
                actor="policy_checker",
                action="evaluate_policy",
                output_data=policy_result,
                related_artifacts=[policy_result_path.as_posix()],
            )

            approval_log = self.approval_manager.prompt(task_id)
            approval_log_path = self.task_store.write_json(task_dir, "approval_log.json", approval_log)
            self.audit_logger.log(
                task_id=task_id,
                event_type="approval_recorded",
                actor="human_pm",
                action="record_approval_decision",
                output_data=approval_log,
                related_artifacts=[approval_log_path.as_posix()],
            )

            summary_path = self.summary_generator.generate(
                task_dir=task_dir,
                task=task,
                work_item=work_item,
                task_breakdown=task_breakdown,
                implementation_plan=implementation_plan,
                policy_result=policy_result,
                approval_log=approval_log,
                audit_log_path=self.logs_root / task_id / "audit_log.jsonl",
            )
            self.audit_logger.log(
                task_id=task_id,
                event_type="summary_generated",
                actor="summary_generator",
                action="generate_human_summary",
                related_artifacts=[summary_path.as_posix()],
            )

            audit_log_path = self.audit_logger.log(
                task_id=task_id,
                event_type="workflow_completed",
                actor="workflow",
                action="complete_sprint1_workflow",
                output_data={
                    "artifacts_dir": task_dir.as_posix(),
                    "audit_log": (self.logs_root / task_id / 'audit_log.jsonl').as_posix(),
                },
                related_artifacts=[task_dir.as_posix()],
            )

            return {
                "task_id": task_id,
                "artifacts_dir": task_dir,
                "audit_log_path": audit_log_path,
            }
        except Exception as exc:
            self.audit_logger.log(
                task_id=task_id,
                event_type="workflow_failed",
                actor="workflow",
                action="fail_sprint1_workflow",
                result="failure",
                error=str(exc),
            )
            raise

