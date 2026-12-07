"""Measure the skill index against the 2k token cap.

The index is the only skill text that enters the prompt prefix. A skill that is
not in the index is still loadable by name, so a drop costs discovery and not
capability.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

CAP_TOKENS = 2000
SKILLS = Path("skills")
DROP = Path("skills/core/index-drop.txt")
NAME = re.compile(r"^name:\s*(\S+)", re.M)
DESC = re.compile(r"^description:\s*(.+)$", re.M)


def entries() -> list[tuple[str, str]]:
    """Return (name, description) for every indexed skill, sorted by name.

    Uses the engine loader so an archived skill is excluded here in exactly the
    same way the prompt builder excludes it.
    """
    from agent.skill_utils import iter_skill_index_files

    rows = []
    for path in iter_skill_index_files(Path("skills"), "SKILL.md"):
        head = Path(path).read_text(encoding="utf-8", errors="ignore")[:400]
        name = NAME.search(head)
        if not name:
            continue
        desc = DESC.search(head)
        rows.append((name.group(1), (desc.group(1).strip() if desc else "")[:57]))
    return sorted(rows)


def dropped() -> set[str]:
    """Return the names the drop list excludes."""
    if not DROP.is_file():
        return set()
    return {
        line.strip()
        for line in DROP.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    }


def render(rows: list[tuple[str, str]]) -> str:
    """Render the index text for a set of rows."""
    return "\n".join(f"- {name}: {desc}" for name, desc in rows)


def main() -> int:
    """Print the capped index size and fail when it is over the cap."""
    rows = entries()
    skip = dropped()
    kept = [(n, d) for n, d in rows if n not in skip]
    text = render(kept)
    tokens = len(text) // 4
    print(f"skills total: {len(rows)}")
    print(f"dropped: {len(skip)}")
    print(f"index entries: {len(kept)}")
    print(f"index chars: {len(text)}")
    print(f"index tokens: {tokens}")
    print(f"cap: {CAP_TOKENS}")
    if tokens > CAP_TOKENS:
        over = tokens - CAP_TOKENS
        print(f"OVER by {over} tokens. Add names to {DROP}.")
        return 1
    print("under the cap")
    return 0


if __name__ == "__main__":
    sys.exit(main())
