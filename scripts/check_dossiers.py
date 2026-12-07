"""Check every dossier against the 12-section schema and the evidence floor."""

from __future__ import annotations

import re
import sys
from pathlib import Path

SECTIONS = [
    "1. Loop",
    "2. Context management",
    "3. Prompt and caching",
    "4. Tool surface",
    "5. Planning and subagents",
    "6. State and sessions",
    "7. Telemetry and cost",
    "8. Failure handling",
    "9. Desktop or CLI surface",
    "10. Licence and transplant decisions",
    "11. Five things worth taking",
    "12. Five things we refuse",
]
MIN_WORDS = 800
MIN_CITATIONS = 12
CITATION = re.compile(
    r"`[^`\s]+\.(?:rs|ts|tsx|py|go|md|toml|json|yaml|yml|js)(?::\d+(?:-\d+)?)?`"
)


def check(path: Path) -> list[str]:
    """Return the findings for one dossier."""
    text = path.read_text(encoding="utf-8")
    problems = []
    for section in SECTIONS:
        if f"## {section}" not in text:
            problems.append(f"missing section: {section}")
    words = len(text.split())
    if words < MIN_WORDS:
        problems.append(f"words {words} below {MIN_WORDS}")
    cites = len(set(CITATION.findall(text)))
    if cites < MIN_CITATIONS:
        problems.append(f"citations {cites} below {MIN_CITATIONS}")
    return problems


def main(argv: list[str]) -> int:
    """Check every dossier and print one line per file."""
    root = Path(argv[1]) if len(argv) > 1 else Path("research/dossiers")
    files = sorted(root.glob("*.md"))
    if not files:
        print("no dossiers found")
        return 1
    bad = 0
    for path in files:
        problems = check(path)
        if problems:
            bad += 1
            print(f"FAIL {path}")
            for problem in problems:
                print(f"     {problem}")
        else:
            print(f"ok   {path}")
    print(f"\n{len(files)} dossiers, {bad} failing")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
