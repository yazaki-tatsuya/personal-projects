from tools.policy_checker import PolicyChecker


def test_policy_checker_requires_approval_for_start_implementation() -> None:
    checker = PolicyChecker()
    task = {"task_id": "TASK-20260517-001"}
    implementation_plan = {
        "outputs": {
            "implementation_plan": {
                "next_action": "start_implementation"
            }
        }
    }

    result = checker.evaluate(task, implementation_plan)

    assert result["approval_required"] is True
    assert "start_implementation" in result["approval_required_for"]
    assert "modify_local_sample_code" in result["allowed_actions_on_approval"]
    assert "commit_changes" in result["prohibited_actions"]

