# Copyright (c) 2025-2026 Enternovate.
# MIT License -- See LICENSE file for full terms.
# Built by Enternovate -- Open source. Private. Local.

"""Tests for xavani_privacy.audit -- hash chained log.

Every check reads the file back from disk. A chain that passes only in
memory is not a chain.
"""

from __future__ import annotations

import json
from pathlib import Path

from xavani_privacy.audit import AuditLog


def _build(path: Path) -> AuditLog:
    """Append three rows and return the log."""
    log = AuditLog(path)
    log.append("session_start", {"user": "local"})
    log.append("provider_call", {"host": "openrouter.ai", "port": 443})
    log.append("session_end", {"reason": "done"})
    return log


def test_three_rows_append_and_verify(tmp_path: Path) -> None:
    """Three rows chain and verify at line 0."""
    path = tmp_path / "audit.jsonl"
    log = _build(path)

    ok, line = log.verify()
    assert ok is True
    assert line == 0
    assert len(log.rows()) == 3

    on_disk = path.read_text(encoding="utf-8").splitlines()
    assert len(on_disk) == 3
    for text in on_disk:
        row = json.loads(text)
        assert set(row) == {"ts", "event", "detail", "prev", "hash"}
        assert row["ts"].endswith("Z")

    rows = log.rows()
    assert rows[0]["prev"] == ""
    assert rows[1]["prev"] == rows[0]["hash"]
    assert rows[2]["prev"] == rows[1]["hash"]
    assert log.head() == rows[2]["hash"]


def test_append_returns_the_row_hash(tmp_path: Path) -> None:
    """append returns the hash that lands on the last line."""
    path = tmp_path / "audit.jsonl"
    log = AuditLog(path)
    first = log.append("one", {"n": 1})
    second = log.append("two", {"n": 2})

    rows = log.rows()
    assert first == rows[0]["hash"]
    assert second == rows[1]["hash"]
    assert first != second


def test_deleted_middle_row_fails_at_line_two(tmp_path: Path) -> None:
    """A deleted interior row breaks the prev link at line 2."""
    path = tmp_path / "audit.jsonl"
    log = _build(path)

    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 3
    path.write_text(lines[0] + "\n" + lines[2] + "\n", encoding="utf-8")

    ok, line = log.verify()
    assert ok is False
    assert line == 2


def test_edited_row_fails_at_its_line(tmp_path: Path) -> None:
    """A changed detail value breaks the hash of that row."""
    path = tmp_path / "audit.jsonl"
    log = _build(path)

    lines = path.read_text(encoding="utf-8").splitlines()
    row = json.loads(lines[1])
    row["detail"]["port"] = 80
    lines[1] = json.dumps(row, sort_keys=True, separators=(",", ":"))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    ok, line = log.verify()
    assert ok is False
    assert line == 2


def test_broken_json_line_is_reported(tmp_path: Path) -> None:
    """A damaged line fails at its own line number."""
    path = tmp_path / "audit.jsonl"
    log = _build(path)

    lines = path.read_text(encoding="utf-8").splitlines()
    lines[2] = lines[2][:20]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    ok, line = log.verify()
    assert ok is False
    assert line == 3


def test_secret_in_detail_never_reaches_the_file(tmp_path: Path) -> None:
    """A secret value is redacted before the row is hashed and written."""
    path = tmp_path / "audit.jsonl"
    log = AuditLog(path)
    secret = "sk-or-v1-" + "9f8e7d6c5b4a32100123"

    digest = log.append(
        "provider_call",
        {
            "OPENROUTER_API_KEY": secret,
            "note": f"used {secret} for the call",
            "host": "openrouter.ai",
        },
    )

    text = path.read_text(encoding="utf-8")
    assert secret not in text
    assert "9f8e7d6c" not in text
    assert "[REDACTED]" in text
    assert log.verify() == (True, 0)
    assert log.rows()[-1]["hash"] == digest
    assert log.rows()[-1]["detail"]["host"] == "openrouter.ai"


def test_cut_tail_is_detected_with_a_saved_head(tmp_path: Path) -> None:
    """A saved head value turns a silent tail cut into a failed check."""
    path = tmp_path / "audit.jsonl"
    log = _build(path)
    anchor = log.head()

    lines = path.read_text(encoding="utf-8").splitlines()
    path.write_text("\n".join(lines[:2]) + "\n", encoding="utf-8")

    assert log.verify() == (True, 0)
    ok, line = log.verify(expected_head=anchor)
    assert ok is False
    assert line == 3


def test_empty_log_verifies(tmp_path: Path) -> None:
    """A missing file gives a True check and no rows."""
    log = AuditLog(tmp_path / "absent.jsonl")
    assert log.verify() == (True, 0)
    assert log.rows() == []
    assert log.head() == ""
