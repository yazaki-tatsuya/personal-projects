from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(slots=True)
class LLMResponse:
    text: str
    provider: str
    model: str
    mode: str
    success: bool
    error: str | None = None
    raw_response: Any = None