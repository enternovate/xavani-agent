"""Confirm every path in the study table exists."""

from __future__ import annotations

import re
import sys
from pathlib import Path

README = Path("research/README.md")
ROW = re.compile(r"^\| \d+ \|")


def main() -> int:
    """Print the missing paths and a summary line."""
    text = README.read_text(encoding="utf-8")
    in_table = False
    rows = 0
    missing = []
    for line in text.splitlines():
        if line.startswith("## The 11 studies"):
            in_table = True
            continue
        if in_table and line.startswith("## "):
            break
        if not in_table or not ROW.match(line):
            continue
        rows += 1
        cells = [c.strip() for c in line.split("|")]
        paths = re.findall(r"`([^`]+)`", cells[3])
        for path in paths:
            target = Path(path.rstrip("/"))
            if not target.exists():
                missing.append(path)
    print(f"rows={rows}")
    for path in missing:
        print(f"missing {path}")
    print(f"missing={len(missing)}")
    return 1 if missing or rows != 11 else 0


if __name__ == "__main__":
    sys.exit(main())
