#!/usr/bin/env python3
"""Check required files exist and no obvious secret is committed in text files."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "README.md", "SECURITY.md", "pyproject.toml",
    "config/settings.example.yaml", "config/sources.yaml", "config/universe.yaml",
    "database/schema.sql", "docs/project-charter.md", "docs/architecture.md",
    "docs/roadmap.md", "src/gios/risk/metrics.py",
    "src/gios/options/black_scholes.py", "src/gios/quant/backtest.py",
]
SECRET_PATTERNS = [
    re.compile(r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"]{8,}['\"]"),
    re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]
SKIP_DIRS = {".git", "__pycache__", ".venv", "data", "private"}


def main() -> int:
    problems: list[str] = []
    for rel in REQUIRED:
        if not (ROOT / rel).is_file():
            problems.append(f"missing required file: {rel}")
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() not in {".py", ".md", ".yaml", ".yml", ".toml", ".sql", ".txt"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                problems.append(f"possible secret in {path.relative_to(ROOT)}")
    if problems:
        print("FAILED")
        for problem in problems:
            print("-", problem)
        return 1
    print("project check passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
