"""Classify every removed symbol as present or absent in the current tree.

Method: one pass over the four product trees to collect identifier tokens, then
intersect with the removed-symbol table. This is stricter than a substring
search because a whole-token match cannot be a coincidence inside a longer name.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

TREES = ["agent", "tools", "gateway", "xavani_cli"]
TOKEN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def live_tokens() -> set[str]:
    """Return every identifier that exists in the product trees today."""
    out = subprocess.run(
        [
            "rg",
            "--no-messages",
            "-o",
            "-N",
            "--no-filename",
            r"[A-Za-z_][A-Za-z0-9_]*",
            *TREES,
        ],
        capture_output=True,
        text=True,
    ).stdout
    tokens = set()
    for line in out.splitlines():
        match = TOKEN.match(line)
        if match:
            tokens.add(match.group(0))
    return tokens


def main() -> int:
    """Write the coverage table with one row per unique symbol and path."""
    rows = (
        Path("research/history/removed-symbols.tsv")
        .read_text(encoding="utf-8")
        .splitlines()[1:]
    )
    live = live_tokens()
    seen = {}
    for row in rows:
        if not row.strip():
            continue
        commit, date, subject, path, symbol = row.split("\t")
        key = (symbol, path)
        if key in seen:
            continue
        seen[key] = (commit, date, subject, "present" if symbol in live else "absent")
    out = ["symbol\tpath\tstate\tcommit\tsubject\tdecision"]
    counts = {"present": 0, "absent": 0}
    for (symbol, path), (commit, date, subject, state) in sorted(seen.items()):
        counts[state] += 1
        decision = "kept" if state == "present" else "review"
        out.append(f"{symbol}\t{path}\t{state}\t{commit}\t{subject}\t{decision}")
    Path("research/history/coverage.tsv").write_text(
        "\n".join(out) + "\n", encoding="utf-8"
    )
    print(f"unique={len(seen)} present={counts['present']} absent={counts['absent']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
