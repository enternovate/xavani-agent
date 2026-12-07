"""Fail when a skill carries a reference file that its body never links.

A reference nobody links is a file that costs disk and teaches nothing.
"""

from __future__ import annotations

import sys
from pathlib import Path

SKILLS = Path("skills")
ALLOW = Path("skills/.orphan-allowlist.txt")


def allowlisted() -> set[str]:
    """Return the reference paths the allowlist permits."""
    if not ALLOW.is_file():
        return set()
    out = set()
    for line in ALLOW.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        out.add(line.split()[0])
    return out


def main() -> int:
    """Report every orphan reference file that is not allowlisted."""
    allowed = allowlisted()
    orphans = []
    for skill in SKILLS.rglob("SKILL.md"):
        refs = skill.parent / "references"
        if not refs.is_dir():
            continue
        body = skill.read_text(errors="ignore")
        for ref in refs.glob("*.md"):
            if ref.name not in body and str(ref) not in allowed:
                orphans.append(ref)
    for ref in orphans:
        print(f"orphan: {ref}")
    print(f"{len(orphans)} orphan reference files, {len(allowed)} allowlisted")
    return 1 if orphans else 0


if __name__ == "__main__":
    sys.exit(main())
