"""Owner commands to export, delete and purge local Xavani data.

Export writes one zip.  Delete refuses to run without ``--yes``.  Delete
also refuses any path that falls outside the root it was given.
"""

from __future__ import annotations

import argparse
import inspect
import shutil
import sys
import zipfile
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from xavani_constants import get_xavani_home

__all__ = ["DATA_MAP", "RootGuardError", "build_parser", "main"]

# Data map paths that hold personal data, grouped by class.
DATA_MAP: dict[str, tuple[str, ...]] = {
    "sessions": ("sessions", "state.db", "state.db-wal", "state.db-shm"),
    "memory": ("memories",),
    "jobs": ("cron",),
    "logs": ("logs",),
    "snapshots": ("state-snapshots", "compress_checkpoints"),
    "settings": ("config.yaml", "SOUL.md", ".xavani_history"),
    "secrets": ("auth.json", ".env", ".signing_key"),
    "profiles": ("profiles",),
}

# Files and folders that the export archive holds.
EXPORT_SOURCES: tuple[str, ...] = (
    "sessions",
    "memories",
    "state.db",
    "config.yaml",
    "SOUL.md",
)

# Exit codes that main() returns.
EXIT_OK = 0
EXIT_REFUSED = 1
EXIT_USAGE = 2


class RootGuardError(Exception):
    """Raised when a path is unsafe or outside the data root."""


def _resolve_root(raw: str | Path | None) -> Path:
    """Return the data root and refuse a root that is unsafe to act on."""
    base = get_xavani_home() if raw is None else raw
    root = Path(base).expanduser().resolve()
    if not root.is_dir():
        raise RootGuardError(f"data root is not a directory: {root}")
    if root == Path(root.anchor):
        raise RootGuardError("refuse the filesystem root as the data root")
    home = Path.home().resolve()
    if root == home or root in home.parents:
        raise RootGuardError(f"refuse {root} as the data root")
    return root


def _resolve_within(root: Path, name: str) -> Path:
    """Return one path under the root and refuse any path that escapes."""
    candidate = root / name
    parent = candidate.parent.resolve()
    if parent != root and root not in parent.parents:
        raise RootGuardError(f"path is outside the data root: {name}")
    path = parent / candidate.name
    if path == root:
        raise RootGuardError("refuse to act on the data root itself")
    if path.is_symlink():
        target = path.resolve()
        if target != root and root not in target.parents:
            raise RootGuardError(f"symlink leaves the data root: {name}")
    return path


def _remove_path(path: Path) -> None:
    """Remove one file, symlink or directory tree."""
    if path.is_symlink() or path.is_file():
        path.unlink()
        return
    shutil.rmtree(path)


def _plan_delete(root: Path) -> list[tuple[str, str, Path]]:
    """Return every data map path that exists, checked before any removal."""
    plan: list[tuple[str, str, Path]] = []
    for class_name, names in DATA_MAP.items():
        for name in names:
            path = _resolve_within(root, name)
            if path.is_symlink() or path.exists():
                plan.append((class_name, name, path))
    return plan


def _cmd_purge(args: argparse.Namespace) -> int:
    """Apply the retention rules and print a count per class."""
    try:
        root = _resolve_root(args.root)
    except RootGuardError as exc:
        print(f"Refused: {exc}", file=sys.stderr)
        return EXIT_REFUSED
    try:
        from xavani_privacy import retention
    except ImportError:
        print("Purge needs xavani_privacy.retention.", file=sys.stderr)
        return EXIT_USAGE
    func = getattr(retention, "purge", None)
    if func is None:
        print("Purge needs xavani_privacy.retention.purge.", file=sys.stderr)
        return EXIT_USAGE
    try:
        report = _call_purge(retention, root, bool(args.dry_run))
    except Exception as exc:  # noqa: BLE001 - report any retention failure
        print(f"Purge failed: {exc}", file=sys.stderr)
        return EXIT_REFUSED
    _print_counts(report, bool(args.dry_run))
    return EXIT_OK


def _call_purge(module: Any, root: Path, dry_run: bool) -> Any:
    """Call purge with the arguments that the module accepts."""
    func = module.purge
    params = inspect.signature(func).parameters
    kwargs: dict[str, Any] = {"dry_run": dry_run}
    if "root" in params:
        kwargs["root"] = root
    required = params.get("policy")
    if required is not None and required.default is inspect.Parameter.empty:
        kwargs["policy"] = module.Policy()
    return func(**kwargs)


def _print_counts(report: Any, dry_run: bool) -> None:
    """Print one count per class."""
    counts = report if isinstance(report, Mapping) else getattr(report, "counts", {})
    label = "would purge" if dry_run else "purged"
    if not counts:
        print(f"{label} 0 path(s).")
        return
    for name in sorted(counts):
        value = counts[name]
        if isinstance(value, (list, tuple, set, frozenset)):
            value = len(value)
        print(f"{label} {str(name):<12} {value}")


def _cmd_export(args: argparse.Namespace) -> int:
    """Write one zip archive with sessions, memory and settings."""
    try:
        root = _resolve_root(args.root)
        sources = [(name, _resolve_within(root, name)) for name in EXPORT_SOURCES]
    except RootGuardError as exc:
        print(f"Refused: {exc}", file=sys.stderr)
        return EXIT_REFUSED
    out = Path(args.out).expanduser()
    if out == root or root in out.resolve().parents:
        print("Refused: --out must be outside the data root.", file=sys.stderr)
        return EXIT_USAGE
    if out.is_dir():
        print(f"Refused: --out is a directory: {out}", file=sys.stderr)
        return EXIT_USAGE
    out.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    try:
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
            for name, path in sources:
                if path.is_dir() and not path.is_symlink():
                    for item in sorted(path.rglob("*")):
                        if item.is_file():
                            archive.write(item, item.relative_to(root).as_posix())
                            written += 1
                elif path.is_file():
                    archive.write(path, name)
                    written += 1
    except OSError as exc:
        print(f"Export failed: {exc}", file=sys.stderr)
        return EXIT_REFUSED
    print(f"Wrote {written} file(s) to {out}.")
    return EXIT_OK


def _cmd_delete(args: argparse.Namespace) -> int:
    """Remove every data map path after the root and flag checks."""
    if not args.yes:
        print("Refused: delete needs --yes.", file=sys.stderr)
        return EXIT_USAGE
    try:
        root = _resolve_root(args.root)
        plan = _plan_delete(root)
    except RootGuardError as exc:
        print(f"Refused: {exc}", file=sys.stderr)
        return EXIT_REFUSED
    if not plan:
        print(f"Nothing to remove under {root}.")
        return EXIT_OK
    for class_name, name, path in plan:
        try:
            _remove_path(path)
        except OSError as exc:
            print(f"Failed to remove {name}: {exc}", file=sys.stderr)
            return EXIT_REFUSED
        print(f"removed {class_name:<9} {name}")
    print(f"Removed {len(plan)} path(s) under {root}.")
    return EXIT_OK


def _add_root(parser: argparse.ArgumentParser) -> None:
    """Add the --root option to one subcommand."""
    parser.add_argument(
        "--root",
        default=None,
        metavar="DIR",
        help="Data root to act on. Defaults to XAVANI_HOME or ~/.xavani.",
    )


def build_parser() -> argparse.ArgumentParser:
    """Build the parser for the privacy commands."""
    parser = argparse.ArgumentParser(
        prog="xv privacy",
        description="Owner commands to export, delete and purge local data.",
    )
    subs = parser.add_subparsers(dest="command", required=True)

    purge = subs.add_parser("purge", help="Delete expired data and print a count.")
    _add_root(purge)
    purge.add_argument(
        "--dry-run",
        action="store_true",
        help="List the expired data and delete nothing.",
    )
    purge.set_defaults(func=_cmd_purge)

    export = subs.add_parser(
        "export",
        help="Write one zip with sessions, memory and settings.",
    )
    _add_root(export)
    export.add_argument(
        "--out",
        required=True,
        metavar="FILE",
        help="Path of the zip to write.",
    )
    export.set_defaults(func=_cmd_export)

    delete = subs.add_parser("delete", help="Remove every path in the data map.")
    _add_root(delete)
    delete.add_argument(
        "--yes",
        action="store_true",
        help="Confirm the removal.",
    )
    delete.set_defaults(func=_cmd_delete)
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run one privacy command and return the exit code."""
    args = build_parser().parse_args(argv)
    return int(args.func(args))
