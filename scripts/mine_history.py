"""List every symbol deleted by a commit."""

import re
import subprocess
import sys
from pathlib import Path


def removed_symbols(commit: str) -> list[tuple[str, str]]:
    """Return the (path, symbol) pairs a commit deletes."""
    diff = subprocess.run(
        ["git", "show", "--format=", "--unified=0", commit],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    out = []
    path = ""
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            path = line[6:]
        m = re.match(r"^-{1}(?:async )?def (\w+)|^-class (\w+)", line)
        if m:
            out.append((path, m.group(1) or m.group(2)))
    return out


def main() -> int:
    """Read the removals table and write one row per removed symbol."""
    rows = []
    for line in (
        Path("research/history/removals.tsv").read_text(encoding="utf-8").splitlines()
    ):
        if not line.strip():
            continue
        commit, date, subject = line.split("\t")
        for path, symbol in removed_symbols(commit):
            rows.append((commit[:8], date, subject[:60], path, symbol))
    header = "commit\tdate\tsubject\tpath\tsymbol\n"
    body = "\n".join("\t".join(r) for r in rows)
    Path("research/history/removed-symbols.tsv").write_text(
        header + body + "\n", encoding="utf-8"
    )
    print(len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
