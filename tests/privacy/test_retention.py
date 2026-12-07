# Copyright (c) 2025-2026 Enternovate.
# MIT License -- See LICENSE file for full terms.
# Built by Enternovate -- Open source. Private. Local.

"""Tests for the retention limits and the purge guard."""

from __future__ import annotations

import os
import time
from pathlib import Path

from xavani_privacy import retention


def _write(path: Path, age_days: float) -> Path:
    """Write a small file and backdate its mtime."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("data", encoding="utf-8")
    stamp = time.time() - age_days * retention.DAY_SECONDS
    os.utime(path, (stamp, stamp))
    return path


def test_policy_defaults_and_class_globs():
    """The default policy states the 30, 7, and never limits."""
    classes = retention.Policy().classes()
    assert ("transcripts", "sessions/**/*", 30) in classes
    assert ("logs", "logs/**/*", 7) in classes
    assert ("memory", "memories/**/*", None) in classes


def test_purge_keeps_only_the_recent_transcript(tmp_path):
    """Three session files: two expire and one stays."""
    policy = retention.Policy()
    old = _write(tmp_path / "sessions" / "old.json", 40)
    stale = _write(tmp_path / "sessions" / "stale.json", 31)
    fresh = _write(tmp_path / "sessions" / "fresh.json", 1)

    counts = retention.purge(policy, root=tmp_path)

    assert counts["transcripts"] == 2
    assert counts["logs"] == 0
    assert not old.exists()
    assert not stale.exists()
    assert list((tmp_path / "sessions").iterdir()) == [fresh]


def test_dry_run_deletes_nothing(tmp_path):
    """A dry run reports the stale log and keeps it."""
    policy = retention.Policy()
    stale = _write(tmp_path / "logs" / "gateway.log", 30)
    fresh = _write(tmp_path / "logs" / "recent.log", 1)

    counts = retention.purge(policy, dry_run=True, root=tmp_path)

    assert counts["logs"] == 1
    assert stale.exists()
    assert fresh.exists()


def test_symlink_out_of_the_root_is_refused(tmp_path):
    """A symlink that points outside the root is never deleted."""
    root = tmp_path / "home"
    secret = _write(tmp_path / "outside" / "secret.json", 90)
    link = root / "sessions" / "leak.json"
    link.parent.mkdir(parents=True, exist_ok=True)
    link.symlink_to(secret)

    counts = retention.purge(retention.Policy(), root=root)

    assert counts["transcripts"] == 0
    assert secret.exists()
    assert link.is_symlink()


def test_find_expired_uses_each_class_limit(tmp_path):
    """Logs expire at 7 days, transcripts at 30, memory not at all."""
    policy = retention.Policy()
    stale_log = _write(tmp_path / "logs" / "old.log", 10)
    fresh_log = _write(tmp_path / "logs" / "new.log", 3)
    stale_tx = _write(tmp_path / "sessions" / "old.json", 31)
    fresh_tx = _write(tmp_path / "sessions" / "new.json", 20)
    memory = _write(tmp_path / "memories" / "MEMORY.md", 400)

    expired = set(retention.find_expired(policy, root=tmp_path))

    assert expired == {stale_log, stale_tx}
    assert fresh_log.exists()
    assert fresh_tx.exists()
    assert memory.exists()
