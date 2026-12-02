from __future__ import annotations

import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path


ALLOWED_COMMAND = ["pytest", "-q"]


class TestRunner:
    __test__ = False

    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir

    def run(self) -> dict:
        command = list(ALLOWED_COMMAND)
        test_env = os.environ.copy()
        test_env.pop("AI_SCRUM_AGENT_MODE", None)
        test_env.pop("OPENAI_API_KEY", None)

        try:
            completed = subprocess.run(
                command,
                cwd=self.base_dir,
                env=test_env,
                capture_output=True,
                text=True,
                check=False,
            )
            exit_code = completed.returncode
            stdout = completed.stdout
            stderr = completed.stderr
            status = "passed" if exit_code == 0 else "failed"
        except FileNotFoundError as exc:
            exit_code = -1
            stdout = ""
            stderr = str(exc)
            status = "skipped"

        return {
            "command": " ".join(command),
            "exit_code": exit_code,
            "stdout": stdout,
            "stderr": stderr,
            "status": status,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

    def generate(self, task_dir: Path) -> tuple[dict, Path]:
        result = self.run()
        output_path = task_dir / "test_result.json"
        output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        return result, output_path