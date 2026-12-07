"""Fail the build when a file names an outside product.

The denylist lives outside the repository, in `~/.xavani-private/brand-denylist.txt`,
one term per line. The repository therefore carries no copy of the names it
forbids. When the file is absent the check prints a clear message and exits 2,
because a brand gate that silently passes is worse than no gate.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

DENYLIST = Path.home() / ".xavani-private" / "brand-denylist.txt"
SHIPPED = ["research", "planning", "scripts", "docs", "skills/core", "website/docs",
           ".hermes/plans", "optional-mcps", "rust", "xtask"]
SKIP_DIRS = {".git", "node_modules", ".venv", "target", "__pycache__", "build", ".next"}
# A file whose job is to detect a name has to contain it. Nothing else may.
DETECTORS = {"brand-inventory.md", "check_product_boundary.py", "contributor_audit.py",
             "check_brand.py"}
SKIP_FILES = DETECTORS


def load_terms() -> list[str]:
    """Return the denylist terms, longest first so the longest wins."""
    if not DENYLIST.is_file():
        print(f"brand gate: denylist missing at {DENYLIST}", file=sys.stderr)
        raise SystemExit(2)
    terms = [line.strip() for line in DENYLIST.read_text().splitlines()
             if line.strip() and not line.startswith("#")]
    return sorted(terms, key=len, reverse=True)


def walk(roots: list[str], skip_archive: bool) -> list[Path]:
    """Return every text file under the given roots."""
    out = []
    for root in roots:
        base = Path(root)
        if base.is_file():
            out.append(base)
            continue
        if not base.is_dir():
            continue
        for path in base.rglob("*"):
            if not path.is_file() or path.suffix not in {".md", ".py", ".rs", ".ts", ".tsx",
                                                         ".json", ".yaml", ".yml", ".toml",
                                                         ".sh", ".txt", ".html"}:
                continue
            if SKIP_DIRS & set(path.parts) or path.name in SKIP_FILES:
                continue
            if skip_archive and "archive" in path.parts:
                continue
            out.append(path)
    return out


def main() -> int:
    """Scan the chosen scope and print every hit."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--scope", default="shipped", choices=["shipped", "repo"])
    parser.add_argument("--include-archive", action="store_true")
    args = parser.parse_args()

    terms = load_terms()
    pattern = re.compile("|".join(re.escape(t) for t in terms), re.IGNORECASE)
    roots = SHIPPED if args.scope == "shipped" else ["."]
    files = walk(roots, skip_archive=not args.include_archive)

    hits = 0
    for path in files:
        try:
            text = path.read_text(errors="ignore")
        except OSError:
            continue
        for number, line in enumerate(text.splitlines(), 1):
            if pattern.search(line):
                hits += 1
                print(f"{path}:{number}: {line.strip()[:110]}")
    print(f"\n{hits} hits across {len(files)} files")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
