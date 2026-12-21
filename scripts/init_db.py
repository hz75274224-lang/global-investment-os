#!/usr/bin/env python3
"""Create the local SQLite database from database/schema.sql."""
from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--path", default="data/processed/gios.sqlite3")
    args = parser.parse_args()
    db_path = (ROOT / args.path).resolve() if not Path(args.path).is_absolute() else Path(args.path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    schema = (ROOT / "database" / "schema.sql").read_text(encoding="utf-8")
    with sqlite3.connect(db_path) as conn:
        conn.executescript(schema)
        tables = [row[0] for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        )]
    print(f"database ready: {db_path}")
    print("tables:", ", ".join(tables))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
