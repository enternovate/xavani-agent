"""Confirm that every path a study cites exists in our tree.

A citation is a backticked path such as `agent/conversation_loop.py:412`.
The script checks the file exists and that the cited line exists.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

CITATION = re.compile(r"`([A-Za-z0-9_./@+-]+\.[A-Za-z0-9]+)(?::(\d+)(?:-(\d+))?)?`")
ROOT = Path(".")


def citations(text: str) -> set[tuple[str, int | None, int | None]]:
    """Return every (path, start, end) citation in one dossier."""
    out = set()
    for match in CITATION.finditer(text):
        path, start, end = match.group(1), match.group(2), match.group(3)
        out.add((path, int(start) if start else None, int(end) if end else None))
    return out


SEARCH_ROOTS = ["agent", "tools", "gateway", "xavani_cli", "scripts", "rust", "tests", "ui-tui", "docs"]


def resolve(repo_root: Path, rel: str) -> Path | None:
    """Find a cited path in our tree, tolerating a bare basename."""
    direct = repo_root / rel
    if direct.is_file():
        return direct
    for root in SEARCH_ROOTS:
        base = repo_root / root
        if not base.is_dir():
            continue
        hits = [h for h in base.rglob(Path(rel).name) if "node_modules" not in h.parts]
        if len(hits) == 1:
            return hits[0]
    return None


def sort_key(citation: tuple[str, int | None, int | None]) -> tuple[str, int]:
    """Order a citation so a path with no line sorts before the same path with one."""
    path, start, _end = citation
    return (path, -1 if start is None else start)


def main(argv: list[str]) -> int:
    """Check one dossier or every dossier."""
    args = argv[1:]
    if not args:
        files = sorted(Path("research/dossiers").glob("*.md"))
    else:
        files = [Path(args[0])]
    bad = 0
    for dossier in files:
        repo = ROOT
        text = dossier.read_text()
        missing = []
        for rel, start, _end in sorted(citations(text), key=sort_key):
            target = resolve(repo, rel)
            if target is None:
                missing.append(rel)
                continue
            if start:
                try:
                    lines = target.read_text(errors="ignore").splitlines()
                except OSError:
                    missing.append(rel)
                    continue
                if start > len(lines):
                    missing.append(f"{rel}:{start} beyond {len(lines)} lines")
        total = len(citations(text))
        state = "ok  " if not missing else "FAIL"
        if missing:
            bad += 1
        print(f"{state} {dossier.stem}: {total} citations, {len(missing)} unresolved")
        for rel in missing[:12]:
            print(f"     missing {rel}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
