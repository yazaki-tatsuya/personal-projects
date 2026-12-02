from __future__ import annotations

from pathlib import Path

from agents.agent_runtime import MockAgentRuntime, create_agent_runtime_from_config
from agents.code_review_agent import CodeReviewAgent
from agents.development_agent import DevelopmentAgent
from agents.orchestrator_agent import OrchestratorAgent
from agents.qa_agent import QAAgent
from orchestrator.task_builder import build_task
from orchestrator.task_id import generate_task_id
from stores.audit_logger import AuditLogger
from stores.review_summary_generator import ReviewSummaryGenerator
from stores.summary_generator import SummaryGenerator
from stores.task_store import TaskStore
from tools.acceptance_checker import AcceptanceCriteriaChecker
from tools.approval_manager import ApprovalManager
from tools.code_modifier import CodeModifier
from tools.git_diff_tool import GitDiffTool
from tools.mock_azure_devops_client import MockAzureDevOpsClient
from tools.policy_checker import PolicyChecker
from tools.pr_draft_generator import PRDraftGenerator
from tools.test_runner import TestRunner


class Sprint1Workflow:
    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir
        self.artifacts_root = base_dir / "artifacts"
        self.logs_root = base_dir / "logs"
        self.examples_dir = base_dir / "examples"

        self.client = MockAzureDevOpsClient(self.examples_dir / "sample_work_item.json")
        self.task_store = TaskStore(self.artifacts_root)
        self.audit_logger = AuditLogger(self.logs_root)
        self.orchestrator_agent = OrchestratorAgent(runtime=self._create_orchestrator_runtime())
        self.development_agent = DevelopmentAgent()
        self.qa_agent = QAAgent()
        self.code_review_agent = CodeReviewAgent()
        self.policy_checker = PolicyChecker()
        self.approval_manager = ApprovalManager()
        self.summary_generator = SummaryGenerator()
        self.review_summary_generator = ReviewSummaryGenerator()
        self.code_modifier = CodeModifier(base_dir, self.task_store)
        self.git_diff_tool = GitDiffTool(base_dir)
        self.pr_draft_generator = PRDraftGenerator()
        self.acceptance_checker = AcceptanceCriteriaChecker()
        self.test_runner = TestRunner(base_dir)

    def _create_orchestrator_runtime(self):
        try:
            return create_agent_runtime_from_config()
        except Exception:
            return MockAgentRuntime()

    def run(self, work_item_id: int) -> dict:
        task_id = "UNKNOWN"
        code_change_result = self._build_skipped_code_change_result(reason="承認前")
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

            if approval_log["decision"] == "approve":
                code_change_result = self._execute_code_change_flow(
                    task_id=task_id,
                    task_dir=task_dir,
                    task=task,
                    work_item=work_item,
                    task_breakdown=task_breakdown,
                    implementation_plan=implementation_plan,
                )
                self._execute_review_flow(
                    task_id=task_id,
                    task_dir=task_dir,
                    task=task,
                    work_item=work_item,
                    implementation_plan=implementation_plan,
                    code_change_result=code_change_result,
                )
            else:
                code_change_result = self._build_skipped_code_change_result(
                    reason=f"approval decision: {approval_log['decision']}"
                )
                self.audit_logger.log(
                    task_id=task_id,
                    event_type="code_change_skipped",
                    actor="workflow",
                    action="skip_code_change_flow",
                    output_data=code_change_result,
                    result="success",
                )
                self.audit_logger.log(
                    task_id=task_id,
                    event_type="review_skipped",
                    actor="workflow",
                    action="skip_review_flow",
                    output_data={"reason": f"approval decision: {approval_log['decision']}"},
                    result="success",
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
                code_change_result=code_change_result,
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

    def _execute_code_change_flow(
        self,
        task_id: str,
        task_dir: Path,
        task: dict,
        work_item: dict,
        task_breakdown: dict,
        implementation_plan: dict,
    ) -> dict:
        modification_result = self.code_modifier.apply(task_id)
        self.audit_logger.log(
            task_id=task_id,
            event_type="code_change_planned",
            actor="code_modifier",
            action="plan_code_change",
            output_data={
                "target_files": modification_result["modified_files"],
                "plan_path": modification_result["plan_path"],
                "before_snapshot_path": modification_result["before_snapshot_path"],
                "after_snapshot_path": modification_result["after_snapshot_path"],
                "test_points": modification_result["test_points"],
            },
            related_artifacts=[
                modification_result["plan_path"],
                modification_result["before_snapshot_path"],
                modification_result["after_snapshot_path"],
            ],
        )
        self.audit_logger.log(
            task_id=task_id,
            event_type="code_modified",
            actor="code_modifier",
            action="modify_local_sample_code",
            output_data={
                "target_files": modification_result["modified_files"],
                "modified_files_path": modification_result["modified_files_path"],
                "change_summary": modification_result["change_summary"],
            },
            related_artifacts=[
                modification_result["modified_files_path"],
                modification_result["before_snapshot_path"],
                modification_result["after_snapshot_path"],
            ],
        )

        diff_result = self.git_diff_tool.generate(
            task_dir,
            before_snapshot_path=modification_result["before_snapshot_path"],
            after_snapshot_path=modification_result["after_snapshot_path"],
        )
        self.audit_logger.log(
            task_id=task_id,
            event_type="git_diff_generated",
            actor="git_diff_tool",
            action="generate_git_diff",
            output_data=diff_result,
            result="success" if diff_result["status"] == "success" else "warning",
            error=diff_result.get("error"),
            related_artifacts=[diff_result["diff_path"]],
        )

        risks = list(task_breakdown.get("risks", [])) + list(implementation_plan.get("risks", []))
        remaining_risks = risks + [
            "ローカル差分のみ確認しており、実PR作成やリモートCI確認は未実施",
            "sample_app 以外への影響確認は限定的",
        ]
        pr_draft_path = self.pr_draft_generator.generate(
            task_dir=task_dir,
            task=task,
            work_item=work_item,
            modified_files=modification_result["modified_files"],
            change_summary=modification_result["change_summary"],
            test_points=modification_result["test_points"],
            risks=remaining_risks,
        )
        self.audit_logger.log(
            task_id=task_id,
            event_type="pr_draft_generated",
            actor="pr_draft_generator",
            action="generate_pr_draft",
            output_data={"pr_draft_path": pr_draft_path.as_posix()},
            related_artifacts=[pr_draft_path.as_posix()],
        )

        return {
            "executed": True,
            "modified_files": modification_result["modified_files"],
            "change_summary": modification_result["change_summary"],
            "test_points": modification_result["test_points"],
            "diff_path": diff_result["diff_path"],
            "pr_draft_path": pr_draft_path.as_posix(),
            "remaining_risks": remaining_risks,
            "plan_path": modification_result["plan_path"],
            "modified_files_path": modification_result["modified_files_path"],
            "before_snapshot_path": modification_result["before_snapshot_path"],
            "after_snapshot_path": modification_result["after_snapshot_path"],
            "diff_status": diff_result["status"],
        }

    def _execute_review_flow(
        self,
        task_id: str,
        task_dir: Path,
        task: dict,
        work_item: dict,
        implementation_plan: dict,
        code_change_result: dict,
    ) -> None:
        qa_result, qa_report_path = self.qa_agent.generate_report(
            task_dir=task_dir,
            task=task,
            work_item=work_item,
            implementation_plan=implementation_plan,
            diff_path=code_change_result["diff_path"],
        )
        self.audit_logger.log(
            task_id=task_id,
            event_type="qa_report_generated",
            actor="qa_agent",
            action="generate_qa_report",
            output_data=qa_result,
            related_artifacts=[qa_report_path.as_posix()],
        )

        code_review_result, code_review_path = self.code_review_agent.generate_report(
            task_dir=task_dir,
            task=task,
            work_item=work_item,
            diff_path=code_change_result["diff_path"],
        )
        self.audit_logger.log(
            task_id=task_id,
            event_type="code_review_generated",
            actor="code_review_agent",
            action="generate_code_review",
            output_data=code_review_result,
            related_artifacts=[code_review_path.as_posix()],
        )

        acceptance_result, acceptance_check_path = self.acceptance_checker.generate(
            task_dir=task_dir,
            task_id=task_id,
            work_item=work_item,
            diff_path=code_change_result["diff_path"],
            pr_draft_path=code_change_result["pr_draft_path"],
        )
        self.audit_logger.log(
            task_id=task_id,
            event_type="acceptance_checked",
            actor="acceptance_checker",
            action="generate_acceptance_check",
            output_data=acceptance_result,
            related_artifacts=[acceptance_check_path.as_posix()],
        )

        test_result, test_result_path = self.test_runner.generate(task_dir)
        self.audit_logger.log(
            task_id=task_id,
            event_type="tests_executed",
            actor="test_runner",
            action="run_pytest",
            output_data=test_result,
            result="success" if test_result.get("status") in {"passed", "skipped"} else "warning",
            related_artifacts=[test_result_path.as_posix()],
        )

        review_summary_path = self.review_summary_generator.generate(
            task_dir=task_dir,
            task=task,
            work_item=work_item,
        )
        self.audit_logger.log(
            task_id=task_id,
            event_type="review_summary_generated",
            actor="review_summary_generator",
            action="generate_review_summary",
            related_artifacts=[review_summary_path.as_posix()],
        )

    def _build_skipped_code_change_result(self, reason: str) -> dict:
        return {
            "executed": False,
            "modified_files": [],
            "change_summary": [f"コード修正フローは未実施: {reason}"],
            "test_points": [],
            "diff_path": "なし",
            "pr_draft_path": "なし",
            "remaining_risks": ["コード修正が未実施のため、差分レビューは未実施"],
            "diff_status": "skipped",
        }



