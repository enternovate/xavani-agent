#!/usr/bin/env python3

# Copyright (c) 2025-2026 Enternovate.
# MIT License -- See LICENSE file for full terms.
# Built by Enternovate -- Open source. Private. Local.

"""Generate SKILL.md files from a pack index.

The index is the only source of truth. One script writes every file, so the
pack cannot drift in shape.

Usage:
    .venv/bin/python scripts/scaffold_skills.py --check
    .venv/bin/python scripts/scaffold_skills.py --from skills/core/index.yaml --out .
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
SOURCE_REF = "skills/core/index.yaml"
VERSION = 1
AUTHOR = "Enternovate"
LICENSE_ID = "MIT"
DEFAULT_PACK = "core"
TRIGGER_LIMIT = 57
NAME_LIMIT = 64
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
TOP_KEYS = {"pack", "version", "skills"}
ENTRY_KEYS = {"name", "trigger", "rules"}


class SkillIndexError(ValueError):
    """Raised when an index breaks the pack schema."""


def _check_name(name: Any, where: str) -> str:
    """Validate a skill name and return it."""
    if not isinstance(name, str) or not NAME_RE.match(name):
        raise SkillIndexError(f"{where}: name must be a lowercase slug, got {name!r}")
    if len(name) > NAME_LIMIT:
        raise SkillIndexError(
            f"{where}: name {name!r} is {len(name)} characters, limit is {NAME_LIMIT}"
        )
    return name


def _check_entry(entry: Any, where: str) -> dict[str, Any]:
    """Validate one entry and return a normalised copy."""
    if not isinstance(entry, dict):
        raise SkillIndexError(
            f"{where}: entry must be a mapping, got {type(entry).__name__}"
        )
    unknown = sorted(set(entry) - ENTRY_KEYS)
    if unknown:
        raise SkillIndexError(
            f"{where}: unknown key(s) {', '.join(unknown)},"
            " allowed keys are name, trigger, rules"
        )
    name = _check_name(entry.get("name"), where)
    trigger = entry.get("trigger")
    if not isinstance(trigger, str) or not trigger.strip():
        raise SkillIndexError(f"{where}: {name} needs a trigger string")
    trigger = trigger.strip()
    if len(trigger) > TRIGGER_LIMIT:
        raise SkillIndexError(
            f"{where}: trigger for {name} is {len(trigger)} characters,"
            f" limit is {TRIGGER_LIMIT}"
        )
    rules = entry.get("rules")
    if not isinstance(rules, list) or not rules:
        raise SkillIndexError(f"{where}: {name} needs a non-empty rules list")
    clean_rules = []
    for position, rule in enumerate(rules, start=1):
        if not isinstance(rule, str) or not rule.strip():
            raise SkillIndexError(
                f"{where}: {name} rule {position} must be a non-empty string"
            )
        clean_rules.append(rule.strip())
    return {"name": name, "trigger": trigger, "rules": clean_rules}


def _check_pack(pack: Any, where: str) -> str:
    """Validate the pack name and return it."""
    if not isinstance(pack, str) or not NAME_RE.match(pack):
        raise SkillIndexError(f"{where}: pack must be a lowercase slug, got {pack!r}")
    return pack


def validate_index(data: Any, index_path: str | Path = SOURCE_REF) -> dict[str, Any]:
    """Validate a whole index and return a normalised copy."""
    where = str(index_path)
    if not isinstance(data, dict):
        raise SkillIndexError(
            f"{where}: index must be a mapping, got {type(data).__name__}"
        )
    unknown = sorted(set(data) - TOP_KEYS)
    if unknown:
        raise SkillIndexError(
            f"{where}: unknown key(s) {', '.join(unknown)},"
            " allowed keys are pack, version, skills"
        )
    pack = _check_pack(data.get("pack"), where)
    version = data.get("version")
    if version != VERSION:
        raise SkillIndexError(f"{where}: version must be {VERSION}, got {version!r}")
    skills = data.get("skills")
    if not isinstance(skills, list) or not skills:
        raise SkillIndexError(f"{where}: skills must be a non-empty list")
    seen: set[str] = set()
    entries = []
    for position, raw in enumerate(skills, start=1):
        entry = _check_entry(raw, f"{where} skills[{position}]")
        if entry["name"] in seen:
            raise SkillIndexError(f"{where}: duplicate skill name {entry['name']}")
        seen.add(entry["name"])
        entries.append(entry)
    return {"pack": pack, "version": VERSION, "skills": entries}


def load_index(index_path: str | Path) -> dict[str, Any]:
    """Read and validate one index file."""
    path = Path(index_path)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise SkillIndexError(f"{path}: cannot read index, {exc}") from exc
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise SkillIndexError(f"{path}: invalid YAML, {exc}") from exc
    return validate_index(data, path)


def _title(name: str) -> str:
    """Turn a slug into a title."""
    return " ".join(part.capitalize() for part in name.split("-"))


def build_front_matter(
    entry: dict[str, Any],
    pack: str = DEFAULT_PACK,
    source: str = SOURCE_REF,
) -> str:
    """Build the YAML front matter for one skill."""
    entry = _check_entry(entry, entry.get("name", "entry"))
    data = {
        "name": entry["name"],
        "description": entry["trigger"],
        "version": VERSION,
        "author": AUTHOR,
        "license": LICENSE_ID,
        "metadata": {
            "xavani": {"pack": _check_pack(pack, entry["name"]), "source": source}
        },
    }
    body = yaml.safe_dump(
        data,
        sort_keys=False,
        allow_unicode=True,
        default_flow_style=False,
        width=1000,
    )
    return f"---\n{body}---\n"


def render(
    entry: dict[str, Any],
    pack: str = DEFAULT_PACK,
    source: str = SOURCE_REF,
) -> str:
    """Render one full SKILL.md file from an entry."""
    entry = _check_entry(entry, entry.get("name", "entry"))
    name = entry["name"]
    lines = [build_front_matter(entry, pack=pack, source=source).rstrip("\n"), ""]
    lines += [f"# {_title(name)}", ""]
    lines += ["## When to use", "", entry["trigger"], ""]
    lines += ["## Rules", ""]
    lines += [
        f"{position}. {rule}" for position, rule in enumerate(entry["rules"], start=1)
    ]
    lines += ["", "## Verify", ""]
    lines += [
        f"- Run the task that `{name}` governs.",
        "- Check the result against every rule above.",
        f"- Run `python scripts/scaffold_skills.py --from {source} --check`"
        " and expect exit 0.",
    ]
    return "\n".join(lines) + "\n"


def _source_ref(index_path: Path) -> str:
    """Return the index path for the front matter source key."""
    try:
        return index_path.resolve().relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return str(index_path)


def _pack_base(out_root: Path, pack: str) -> Path:
    """Return the directory that holds the pack skill directories."""
    skills = out_root / "skills"
    if skills.is_dir():
        return skills / pack
    return out_root / pack


def write_pack(
    index_path: str | Path,
    out_root: str | Path,
    check: bool = False,
) -> int:
    """Write every skill file, or count the files that differ in check mode."""
    path = Path(index_path)
    index = load_index(path)
    source = _source_ref(path)
    base = _pack_base(Path(out_root), index["pack"])
    count = 0
    for entry in index["skills"]:
        target = base / entry["name"] / "SKILL.md"
        text = render(entry, pack=index["pack"], source=source)
        if check:
            current = target.read_text(encoding="utf-8") if target.is_file() else None
            if current != text:
                count += 1
                print(f"differs: {target}", file=sys.stderr)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        count += 1
    return count


def main(argv: list[str] | None = None) -> int:
    """Run the scaffold command."""
    parser = argparse.ArgumentParser(
        description="Generate SKILL.md files from a pack index."
    )
    parser.add_argument(
        "--from",
        dest="index",
        default=str(REPO_ROOT / SOURCE_REF),
        help="Path to the pack index YAML.",
    )
    parser.add_argument(
        "--out",
        dest="out",
        default=str(REPO_ROOT),
        help="Repo root or skills root for the output.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Report drift, write nothing, and exit 1 on a difference.",
    )
    args = parser.parse_args(argv)
    try:
        count = write_pack(args.index, args.out, check=args.check)
    except SkillIndexError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.check:
        if count:
            print(f"{count} file(s) differ from {args.index}", file=sys.stderr)
            return 1
        print(f"{args.index}: in sync")
        return 0
    print(f"wrote {count} file(s) from {args.index}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
