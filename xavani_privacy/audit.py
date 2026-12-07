# Copyright (c) 2025-2026 Enternovate.
# MIT License -- See LICENSE file for full terms.
# Built by Enternovate -- Open source. Private. Local.

"""Append only audit log with a hash chain.

Each line is one JSON object with ``ts``, ``event``, ``detail``,
``prev`` and ``hash``. The hash covers the canonical JSON of the row
without ``hash``, plus the ``prev`` value. The next row names the hash
of the row before it. A changed row or a deleted interior row breaks
the chain, and :meth:`AuditLog.verify` reports the first bad line.

A cut tail leaves a valid chain, because no later row points at the
lost row. A caller that must detect a cut tail keeps the value from
:meth:`AuditLog.head` outside the file and passes it to
:meth:`AuditLog.verify` later.

Every ``detail`` mapping goes through
:func:`xavani_privacy.redact.redact_mapping` before the hash runs. The
file must never hold a secret.
"""

from __future__ import annotations

import hashlib
import json
import os
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from xavani_privacy.redact import redact, redact_mapping

__all__ = ["GENESIS", "AuditLog"]


# The prev value of the first row. No row comes before it.
GENESIS = ""

# Read size for the reverse scan of the file tail, in bytes.
_TAIL_BLOCK = 4096


def _utc_now() -> str:
    """Return the current UTC time as fixed precision ISO 8601 text."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _canonical(value: Any) -> str:
    """Return a stable JSON text for one value."""
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        default=str,
    )


def _row_hash(row: dict) -> str:
    """Return the sha256 hash of one row and its prev value."""
    body = dict(row)
    body.pop("hash", None)
    prev = body.get("prev")
    tail = prev if isinstance(prev, str) else ""
    return hashlib.sha256((_canonical(body) + tail).encode("utf-8")).hexdigest()


class AuditLog:
    """Append rows to a JSON lines file and check the chain."""

    def __init__(self, path: Path) -> None:
        """Store the log path and build one write lock."""
        self.path = Path(path)
        self._lock = threading.Lock()

    def _lines(self) -> list[tuple[int, str]]:
        """Return the non blank lines with their line numbers."""
        if not self.path.exists():
            return []
        lines: list[tuple[int, str]] = []
        with self.path.open("r", encoding="utf-8") as stream:
            for number, line in enumerate(stream, start=1):
                text = line.strip()
                if text:
                    lines.append((number, text))
        return lines

    def _tail_line(self) -> str:
        """Return the last non blank line, or an empty string."""
        if not self.path.exists():
            return ""
        with self.path.open("rb") as stream:
            stream.seek(0, os.SEEK_END)
            pos = stream.tell()
            data = b""
            while pos > 0:
                step = min(_TAIL_BLOCK, pos)
                pos -= step
                stream.seek(pos)
                data = stream.read(step) + data
                lines = [part for part in data.splitlines() if part.strip()]
                if len(lines) >= 2 or pos == 0:
                    if not lines:
                        return ""
                    return lines[-1].decode("utf-8", "replace")
        return ""

    def head(self) -> str:
        """Return the hash of the last row, or an empty string."""
        text = self._tail_line()
        if not text:
            return GENESIS
        try:
            row = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError("Audit log tail row is not valid JSON.") from exc
        value = row.get("hash") if isinstance(row, dict) else None
        if not isinstance(value, str):
            raise ValueError("Audit log tail row has no hash.")
        return value

    def append(self, event: str, detail: dict) -> str:
        """Redact the detail, add one row, and return its hash."""
        clean = redact_mapping(dict(detail or {}))
        with self._lock:
            prev = self.head()
            row = {
                "ts": _utc_now(),
                "event": redact(str(event)),
                "detail": clean,
                "prev": prev,
            }
            row["hash"] = _row_hash(row)
            line = _canonical(row)
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8", newline="\n") as stream:
                # codeql[py/clear-text-storage-sensitive-data] -- detail is redacted via redact_mapping (key-forced + pattern scrubbed) before writing
                stream.write(line + "\n")
                stream.flush()
                os.fsync(stream.fileno())
        return row["hash"]

    def verify(self, expected_head: str | None = None) -> tuple[bool, int]:
        """Return (True, 0), or (False, the first bad line number).

        A cut tail leaves a valid chain. Pass the head value kept
        outside the file to detect it. The check then reports one past
        the last line.
        """
        prev = GENESIS
        last = 0
        for number, text in self._lines():
            try:
                row = json.loads(text)
            except json.JSONDecodeError:
                return False, number
            if not isinstance(row, dict):
                return False, number
            if row.get("prev") != prev:
                return False, number
            stored = row.get("hash")
            if not isinstance(stored, str) or stored != _row_hash(row):
                return False, number
            prev = stored
            last = number
        if expected_head is not None and expected_head != prev:
            return False, last + 1
        return True, 0

    def rows(self) -> list[dict]:
        """Return every parsed row in file order."""
        rows: list[dict] = []
        for number, text in self._lines():
            try:
                row = json.loads(text)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Audit log line {number} is not valid JSON.") from exc
            rows.append(row)
        return rows
