from __future__ import annotations

from sample_app.logging_utils import format_log


def run() -> str:
    return format_log("info", "Sample app started")


if __name__ == "__main__":
    print(run())
