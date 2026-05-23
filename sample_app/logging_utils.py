from __future__ import annotations

from datetime import datetime


def format_log(level: str, message: str) -> str:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    normalized_level = level.upper()
    return f"{timestamp} [{normalized_level}] {message}"
