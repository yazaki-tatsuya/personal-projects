from __future__ import annotations

import difflib
import subprocess
from pathlib import Path


class GitDiffTool:
    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir

    def generate(self, task_dir: Path, before_snapshot_path: str | None = None, after_snapshot_path: str | None = None) -> dict:
        diff_path = task_dir / "git_diff.patch"
        command = ["git", "diff", "--", "sample_app/logging_utils.py", "sample_app/app.py"]

        try:
            completed = subprocess.run(
                command,
                cwd=self.base_dir,
                capture_output=True,
                text=True,
                check=False,
            )
        except FileNotFoundError:
            diff_path.write_text("diff_unavailable\n", encoding="utf-8")
            return {
                "status": "diff_unavailable",
                "diff_path": diff_path.as_posix(),
                "command": " ".join(command),
                "error": "git executable not available",
            }

        if completed.returncode not in (0, 1):
            diff_path.write_text("diff_unavailable\n", encoding="utf-8")
            return {
                "status": "diff_unavailable",
                "diff_path": diff_path.as_posix(),
                "command": " ".join(command),
                "error": completed.stderr.strip() or f"git diff exited with {completed.returncode}",
            }

        diff_content = completed.stdout or ""
        used_fallback = False
        if not diff_content.strip() and before_snapshot_path and after_snapshot_path:
            before_lines = Path(before_snapshot_path).read_text(encoding="utf-8").splitlines(keepends=True)
            after_lines = Path(after_snapshot_path).read_text(encoding="utf-8").splitlines(keepends=True)
            diff_content = "".join(
                difflib.unified_diff(
                    before_lines,
                    after_lines,
                    fromfile="before_logging_utils.py",
                    tofile="after_logging_utils.py",
                )
            )
            used_fallback = True
        if not diff_content.strip():
            diff_content = "# no diff\n"
        diff_path.write_text(diff_content, encoding="utf-8")
        return {
            "status": "success",
            "diff_path": diff_path.as_posix(),
            "command": " ".join(command),
            "used_fallback": used_fallback,
            "error": None,
        }
