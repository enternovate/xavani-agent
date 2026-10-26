"""Tests for the optional-mcps catalog loader."""

from __future__ import annotations

from pathlib import Path

import pytest

from xavani_cli.mcp_catalog import catalog_dir, get, list_catalog

_EXPECTED_NAMES = ["xv-audit", "xv-plan", "xv-repo"]


def test_catalog_holds_exactly_the_three_own_servers():
    names = [entry["name"] for entry in list_catalog()]
    assert names == _EXPECTED_NAMES


def test_every_entry_is_pinned_and_has_args():
    for entry in list_catalog():
        manifest = entry["manifest"]
        assert manifest["pinned"] is True
        assert isinstance(manifest["args"], list)
        assert manifest["args"]


def test_every_entry_runs_our_own_command():
    for entry in list_catalog():
        manifest = entry["manifest"]
        assert manifest["transport"] == "stdio"
        assert manifest["command"] == "xv"
        assert manifest["args"] == [entry["name"].removeprefix("xv-"), "mcp"]


def test_get_returns_an_entry_or_none():
    entry = get("xv-plan")
    assert entry is not None
    assert entry["name"] == "xv-plan"
    assert entry["path"] == catalog_dir() / "xv-plan" / "manifest.yaml"
    assert entry["manifest"]["args"] == ["plan", "mcp"]
    assert get("xv-missing") is None


def test_catalog_dir_does_not_depend_on_cwd(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    assert catalog_dir() == Path(__file__).resolve().parents[2] / "optional-mcps"
    assert [entry["name"] for entry in list_catalog()] == _EXPECTED_NAMES


def test_missing_command_key_names_file_and_key(tmp_path):
    entry_dir = tmp_path / "xv-broken"
    entry_dir.mkdir()
    manifest = entry_dir / "manifest.yaml"
    manifest.write_text(
        "name: xv-broken\n"
        "description: Broken manifest for the loader test.\n"
        "transport: stdio\n"
        'args: ["broken", "mcp"]\n'
        "pinned: true\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError) as excinfo:
        list_catalog(tmp_path)
    message = str(excinfo.value)
    assert str(manifest) in message
    assert "command" in message
