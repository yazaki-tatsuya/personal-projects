from __future__ import annotations

import json
from pathlib import Path


class MockAzureDevOpsClient:
    def __init__(self, sample_path: Path) -> None:
        self.sample_path = sample_path

    def get_work_item(self, work_item_id: int) -> dict:
        with self.sample_path.open("r", encoding="utf-8") as file:
            work_item = json.load(file)

        if work_item.get("id") != work_item_id:
            raise ValueError(f"Work item {work_item_id} is not available in Sprint 1 mock data.")

        return work_item

