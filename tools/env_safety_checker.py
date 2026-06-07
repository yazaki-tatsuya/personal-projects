from __future__ import annotations

import os
from pathlib import Path


def _normalized_non_comment_lines(content: str) -> set[str]:
    return {
        line.strip()
        for line in content.splitlines()
        if line.strip() and not line.strip().startswith("#")
    }


def check_env_safety(project_root: str | Path = ".") -> dict:
    root = Path(project_root)
    env_example_path = root / ".env.example"
    gitignore_path = root / ".gitignore"
    local_env_path = root / ".env"

    env_example_exists = env_example_path.exists()
    env_example_has_openai_key = False
    if env_example_exists:
        env_example_has_openai_key = "OPENAI_API_KEY=" in env_example_path.read_text(encoding="utf-8")

    gitignore_exists = gitignore_path.exists()
    gitignore_ignores_env = False
    gitignore_allows_env_example = False
    if gitignore_exists:
        gitignore_lines = _normalized_non_comment_lines(gitignore_path.read_text(encoding="utf-8"))
        gitignore_ignores_env = ".env" in gitignore_lines or ".env.*" in gitignore_lines or "*.env" in gitignore_lines
        gitignore_allows_env_example = "!.env.example" in gitignore_lines

    local_env_exists = local_env_path.exists()
    openai_api_key_configured = bool(os.environ.get("OPENAI_API_KEY"))

    issues: list[str] = []
    if not env_example_exists:
        issues.append(".env.example is missing.")
    elif not env_example_has_openai_key:
        issues.append(".env.example does not contain OPENAI_API_KEY=.")

    if not gitignore_exists:
        issues.append(".gitignore is missing.")
    else:
        if not gitignore_ignores_env:
            issues.append(".gitignore does not ignore .env files.")
        if not gitignore_allows_env_example:
            issues.append(".gitignore does not allow .env.example.")

    if not openai_api_key_configured:
        issues.append("OPENAI_API_KEY is not configured in the environment.")

    safe_to_attempt_llm_connection = (
        env_example_exists
        and env_example_has_openai_key
        and gitignore_exists
        and gitignore_ignores_env
        and gitignore_allows_env_example
        and openai_api_key_configured
    )

    return {
        "env_example_exists": env_example_exists,
        "env_example_has_openai_key": env_example_has_openai_key,
        "gitignore_exists": gitignore_exists,
        "gitignore_ignores_env": gitignore_ignores_env,
        "gitignore_allows_env_example": gitignore_allows_env_example,
        "local_env_exists": local_env_exists,
        "openai_api_key_configured": openai_api_key_configured,
        "safe_to_attempt_llm_connection": safe_to_attempt_llm_connection,
        "issues": issues,
    }