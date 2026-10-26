# Copyright (c) 2025-2026 Enternovate.
# MIT License -- See LICENSE file for full terms.
# Built by Enternovate -- Open source. Private. Local.

"""Retention limits for Xavani data files.

Transcripts expire after 30 days. Logs expire after 7 days. Memory
has no limit and stays until the user deletes it.

A purge removes a file only when the file is a real file inside the
root. A symlink is refused. A path that resolves outside the root is
refused. The check runs again just before the unlink.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from pathlib import Path

__all__ = [
    "DAY_SECONDS",
    "LOGS_DAYS",
    "TRANSCRIPTS_DAYS",
    "Policy",
    "find_expired",
    "purge",
]

DAY_SECONDS = 86400.0
TRANSCRIPTS_DAYS = 30
LOGS_DAYS = 7


@dataclass(frozen=True)
class Policy:
    """Retention limits in days for each data class."""

    transcripts_days: int | None = TRANSCRIPTS_DAYS
    logs_days: int | None = LOGS_DAYS

    def __post_init__(self) -> None:
        """Refuse a negative or non-integer limit."""
        pairs = (
            ("transcripts_days", self.transcripts_days),
            ("logs_days", self.logs_days),
        )
        for name, days in pairs:
            if days is None:
                continue
            if isinstance(days, bool) or not isinstance(days, int):
                raise TypeError(f"{name} must be an int or None")
            if days < 0:
                raise ValueError(f"{name} must not be negative")

    def classes(self) -> list[tuple[str, str, int | None]]:
        """Return (name, path_glob, days) for each data class."""
        return [
            ("transcripts", "sessions/**/*", self.transcripts_days),
            ("logs", "logs/**/*", self.logs_days),
            ("memory", "memories/**/*", None),
        ]


def _default_root() -> Path:
    """Return the Xavani home from the environment or the user home."""
    env_home = os.environ.get("XAVANI_HOME")
    if env_home:
        return Path(env_home).expanduser()
    return Path.home() / ".xavani"


def _root_path(root: Path | str | None) -> Path:
    """Return the root directory for one scan."""
    if root is None:
        return _default_root()
    return Path(root)


def _resolved_root(root: Path) -> Path:
    """Return the real path of the root directory."""
    try:
        return root.resolve(strict=False)
    except (OSError, RuntimeError):
        return root.absolute()


def _safe_target(path: Path, root: Path) -> Path | None:
    """Return the real path when it is a file inside the root."""
    if path.is_symlink():
        return None
    try:
        resolved = path.resolve(strict=True)
    except (OSError, RuntimeError):
        return None
    if not resolved.is_relative_to(root):
        return None
    if not resolved.is_file():
        return None
    return resolved


def _is_safe(path: Path, root: Path) -> bool:
    """Return True when path is a real file inside the root."""
    return _safe_target(path, root) is not None


def _expired_by_class(
    policy: Policy,
    now: float | None,
    root: Path | str | None,
) -> dict[str, list[Path]]:
    """Return expired files grouped by class name."""
    base = _resolved_root(_root_path(root))
    reference = time.time() if now is None else float(now)
    expired: dict[str, list[Path]] = {}
    seen: set[Path] = set()
    for name, pattern, days in policy.classes():
        expired[name] = []
        if days is None:
            continue
        cutoff = reference - days * DAY_SECONDS
        for path in sorted(base.glob(pattern)):
            if path in seen:
                continue
            seen.add(path)
            if not _is_safe(path, base):
                continue
            try:
                mtime = path.stat().st_mtime
            except OSError:
                continue
            if mtime < cutoff:
                expired[name].append(path)
    return expired


def find_expired(
    policy: Policy,
    now: float | None = None,
    root: Path | str | None = None,
) -> list[Path]:
    """Return the expired files, sorted by path."""
    groups = _expired_by_class(policy, now, root)
    files = [path for paths in groups.values() for path in paths]
    return sorted(files, key=str)


def purge(
    policy: Policy,
    dry_run: bool = False,
    now: float | None = None,
    root: Path | str | None = None,
) -> dict[str, int]:
    """Delete expired files and return the count for each class."""
    base = _resolved_root(_root_path(root))
    groups = _expired_by_class(policy, now, base)
    counts: dict[str, int] = {
        name: 0 for name, _pattern, _days in policy.classes()
    }
    for name, paths in groups.items():
        for path in paths:
            # Check again. A swap can land between the scan and the delete.
            target = _safe_target(path, base)
            if target is None:
                continue
            if dry_run:
                counts[name] += 1
                continue
            try:
                target.unlink()
            except OSError:
                continue
            counts[name] += 1
    return counts
