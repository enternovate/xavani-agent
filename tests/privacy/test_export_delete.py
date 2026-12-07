"""Tests for the privacy export and delete commands."""

from __future__ import annotations

import sys
import types
import zipfile
from pathlib import Path

import pytest

import xavani_privacy
from xavani_cli import privacy_cmd


def _seed_home(root: Path) -> None:
    """Create one file for each class that the commands touch."""
    (root / "sessions").mkdir(parents=True)
    (root / "sessions" / "chat.json").write_text('{"turn": 1}\n', encoding="utf-8")
    (root / "memories").mkdir()
    (root / "memories" / "note.md").write_text("remember this\n", encoding="utf-8")
    (root / "logs").mkdir()
    (root / "logs" / "agent.log").write_text("ran a tool\n", encoding="utf-8")
    (root / "profiles" / "second").mkdir(parents=True)
    (root / "profiles" / "second" / "state.db").write_bytes(b"profile")
    (root / "state.db").write_bytes(b"sqlite bytes")
    (root / "config.yaml").write_text("model: local\n", encoding="utf-8")
    (root / "SOUL.md").write_text("calm voice\n", encoding="utf-8")
    (root / "auth.json").write_text('{"token": "secret"}\n', encoding="utf-8")
    (root / ".xavani_history").write_text("status\n", encoding="utf-8")


def test_export_then_delete_removes_the_data(tmp_path):
    root = tmp_path / "home"
    root.mkdir()
    _seed_home(root)
    out = tmp_path / "out" / "export.zip"

    assert privacy_cmd.main(["export", "--root", str(root), "--out", str(out)]) == 0

    with zipfile.ZipFile(out) as archive:
        names = set(archive.namelist())
        assert archive.testzip() is None
        assert archive.read("sessions/chat.json") == b'{"turn": 1}\n'
        assert archive.read("memories/note.md") == b"remember this\n"
        assert archive.read("config.yaml") == b"model: local\n"
    assert names == {
        "sessions/chat.json",
        "memories/note.md",
        "state.db",
        "config.yaml",
        "SOUL.md",
    }
    assert not any("auth" in name for name in names)

    assert privacy_cmd.main(["delete", "--root", str(root), "--yes"]) == 0

    for name in privacy_cmd.EXPORT_SOURCES:
        assert not (root / name).exists()
    assert not (root / "logs").exists()
    assert not (root / "profiles").exists()
    assert not (root / "auth.json").exists()
    assert not (root / ".xavani_history").exists()
    assert root.is_dir()

    with zipfile.ZipFile(out) as archive:
        assert archive.testzip() is None


def test_delete_without_yes_removes_nothing(tmp_path, capsys):
    root = tmp_path / "home"
    root.mkdir()
    _seed_home(root)

    rc = privacy_cmd.main(["delete", "--root", str(root)])

    assert rc != 0
    assert (root / "sessions" / "chat.json").exists()
    assert (root / "state.db").exists()
    assert (root / "config.yaml").exists()
    assert (root / "auth.json").exists()
    assert "--yes" in capsys.readouterr().err


def test_delete_refuses_a_path_outside_the_root(tmp_path, capsys):
    root = tmp_path / "home"
    root.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    keep = outside / "keep.txt"
    keep.write_text("do not remove\n", encoding="utf-8")
    (root / "sessions").symlink_to(outside, target_is_directory=True)
    (root / "logs").mkdir()
    (root / "logs" / "agent.log").write_text("ran a tool\n", encoding="utf-8")
    (root / "config.yaml").write_text("model: local\n", encoding="utf-8")

    with pytest.raises(privacy_cmd.RootGuardError):
        privacy_cmd._resolve_within(root, str(outside / "keep.txt"))

    rc = privacy_cmd.main(["delete", "--root", str(root), "--yes"])

    assert rc != 0
    assert keep.exists()
    assert (root / "sessions").is_symlink()
    assert (root / "logs" / "agent.log").exists()
    assert (root / "config.yaml").exists()
    assert "data root" in capsys.readouterr().err


def test_purge_calls_the_retention_module(tmp_path, monkeypatch, capsys):
    root = tmp_path / "home"
    root.mkdir()
    calls = {}

    def purge(root=None, dry_run=False):
        calls["root"] = root
        calls["dry_run"] = dry_run
        return {"logs": 2, "transcripts": 1}

    fake = types.ModuleType("xavani_privacy.retention")
    fake.purge = purge
    monkeypatch.setitem(sys.modules, "xavani_privacy.retention", fake)
    monkeypatch.setattr(xavani_privacy, "retention", fake, raising=False)

    rc = privacy_cmd.main(["purge", "--root", str(root), "--dry-run"])

    assert rc == 0
    assert calls == {"root": root.resolve(), "dry_run": True}
    out = capsys.readouterr().out
    assert "would purge logs" in out
    assert "would purge transcripts" in out


def test_parser_has_the_three_commands():
    parser = privacy_cmd.build_parser()
    action = parser._subparsers._group_actions[0]
    assert sorted(action.choices) == ["delete", "export", "purge"]
