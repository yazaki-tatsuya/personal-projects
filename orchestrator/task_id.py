from __future__ import annotations

from datetime import datetime
from pathlib import Path


def generate_task_id(artifacts_root: Path, now: datetime | None = None) -> str:
    current = now or datetime.now()
    date_part = current.strftime("%Y%m%d")
    prefix = f"TASK-{date_part}-"

    max_sequence = 0
    if artifacts_root.exists():
        for child in artifacts_root.iterdir():
            if not child.is_dir() or not child.name.startswith(prefix):
                continue
            try:
                sequence = int(child.name.rsplit("-", maxsplit=1)[-1])
            except ValueError:
                continue
            max_sequence = max(max_sequence, sequence)

    return f"{prefix}{max_sequence + 1:03d}"

