"""Load the optional-mcps catalog of our own MCP servers."""

from __future__ import annotations

import sys

from pathlib import Path
from typing import Any

import yaml

_MANIFEST_NAME = "manifest.yaml"
_REQUIRED_KEYS = ("name", "description", "transport", "command", "args", "pinned")
_TEXT_KEYS = ("name", "description", "transport", "command")


def catalog_dir() -> Path:
    """Return the optional-mcps directory at the repository root."""
    return Path(__file__).resolve().parent.parent / "optional-mcps"


def _load_manifest(path: Path) -> dict[str, Any]:
    """Read one manifest and validate its keys."""
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ValueError(f"{path}: invalid YAML: {exc}") from exc
    if not isinstance(raw, dict):
        raise ValueError(f"{path}: manifest must be a mapping")
    for key in _REQUIRED_KEYS:
        if key not in raw:
            raise ValueError(f"{path}: missing required key '{key}'")
    for key in _TEXT_KEYS:
        value = raw[key]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{path}: key '{key}' must be a non-empty string")
    if not isinstance(raw["args"], list):
        raise ValueError(f"{path}: key 'args' must be a list")
    if raw["pinned"] is not True:
        raise ValueError(f"{path}: key 'pinned' must be true")
    return raw


def list_catalog(root: str | Path | None = None) -> list[dict]:
    """Return one entry per manifest, sorted by name."""
    base = Path(root) if root is not None else catalog_dir()
    if not base.is_dir():
        return []
    entries: list[dict] = []
    for path in sorted(base.glob(f"*/{_MANIFEST_NAME}")):
        manifest = _load_manifest(path)
        entries.append(
            {"name": manifest["name"], "path": path, "manifest": manifest}
        )
    return sorted(entries, key=lambda entry: entry["name"])


def get(name: str, root: str | Path | None = None) -> dict | None:
    """Return the named catalog entry or None."""
    for entry in list_catalog(root):
        if entry["name"] == name:
            return entry
    return None


def _main(argv: list[str]) -> int:
    """Print the catalog. This stands in for the xv mcp catalog verb."""
    command = argv[1] if len(argv) > 1 else "list"
    if command != "list":
        print(f"unknown command: {command}", file=sys.stderr)
        return 2
    for entry in list_catalog():
        manifest = entry["manifest"]
        args = " ".join(manifest.get("args", []))
        print(f"{entry['name']}\t{manifest.get('command', '')} {args}\tpinned={manifest.get('pinned')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv))
