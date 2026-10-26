# Copyright (c) 2025-2026 Enternovate.
# MIT License -- See LICENSE file for full terms.
# Built by Enternovate -- Open source. Private. Local.

"""Tests for the core skill pack generator.

Every write lands under tmp_path. The real pack stays untouched.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "scaffold_skills.py"

ENTRY = {
    "name": "test-first",
    "trigger": "Use when a behaviour must be proven before it ships.",
    "rules": [
        "Write the failing test before the change.",
        "Run it and read the failure.",
        "Make the smallest change that passes.",
    ],
}

SECOND = {
    "name": "code-review",
    "trigger": "Use when a diff needs a quality verdict.",
    "rules": ["Read the whole diff.", "Name the line for every finding."],
}


@pytest.fixture(scope="module")
def scaffold():
    """Load the scaffold script as a module."""
    spec = importlib.util.spec_from_file_location("scaffold_skills", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _write_index(path: Path, skills: list[dict], pack: str = "core") -> Path:
    """Write a small pack index under tmp_path."""
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"pack": pack, "version": 1, "skills": skills}
    path.write_text(
        yaml.safe_dump(data, sort_keys=False),
        encoding="utf-8",
    )
    return path


def _front_matter(text: str) -> dict:
    """Split the front matter out of a rendered file."""
    return yaml.safe_load(text.split("---\n")[1])


def test_front_matter_has_author_and_pack(scaffold):
    text = scaffold.build_front_matter(ENTRY)
    assert text.startswith("---\n")
    assert text.endswith("---\n")
    data = _front_matter(text)
    assert data["author"] == "Enternovate"
    assert data["license"] == "MIT"
    assert data["version"] == 1
    assert data["name"] == "test-first"
    assert data["description"] == ENTRY["trigger"]
    assert data["metadata"]["xavani"]["pack"] == "core"
    assert data["metadata"]["xavani"]["source"] == "skills/core/index.yaml"


def test_render_has_sections_and_numbered_rules(scaffold):
    text = scaffold.render(ENTRY)
    assert "# Test First" in text
    assert "## When to use" in text
    assert ENTRY["trigger"] in text
    assert "1. Write the failing test before the change." in text
    assert "3. Make the smallest change that passes." in text
    assert "## Verify" in text


def test_long_trigger_is_rejected_with_name_and_length(scaffold, tmp_path):
    trigger = "Use when " + "a" * 49
    assert len(trigger) == 58
    entry = {**ENTRY, "trigger": trigger}
    index = _write_index(tmp_path / "index.yaml", [entry])
    with pytest.raises(ValueError) as excinfo:
        scaffold.write_pack(index, tmp_path / "out")
    message = str(excinfo.value)
    assert "test-first" in message
    assert "58" in message


def test_trigger_at_the_limit_is_allowed(scaffold):
    trigger = "Use when " + "a" * 48
    assert len(trigger) == 57
    text = scaffold.render({**ENTRY, "trigger": trigger})
    assert trigger in text


def test_duplicate_name_is_rejected(scaffold, tmp_path):
    index = _write_index(tmp_path / "index.yaml", [ENTRY, dict(ENTRY)])
    with pytest.raises(ValueError) as excinfo:
        scaffold.load_index(index)
    message = str(excinfo.value)
    assert "duplicate" in message
    assert "test-first" in message


def test_unknown_entry_key_is_rejected(scaffold, tmp_path):
    entry = {**ENTRY, "triggers": ENTRY["trigger"]}
    index = _write_index(tmp_path / "index.yaml", [entry])
    with pytest.raises(ValueError) as excinfo:
        scaffold.load_index(index)
    assert "triggers" in str(excinfo.value)


def test_write_pack_writes_one_file_per_entry(scaffold, tmp_path):
    index = _write_index(tmp_path / "core" / "index.yaml", [ENTRY, SECOND])
    out = tmp_path / "out"
    assert scaffold.write_pack(index, out) == 2
    files = sorted((out / "core").rglob("SKILL.md"))
    assert len(files) == 2
    assert {path.parent.name for path in files} == {"test-first", "code-review"}
    text = (out / "core" / "test-first" / "SKILL.md").read_text(encoding="utf-8")
    assert "## Rules" in text


def test_check_mode_clean_pack_returns_zero(scaffold, tmp_path):
    index = _write_index(tmp_path / "index.yaml", [ENTRY])
    out = tmp_path / "out"
    assert scaffold.write_pack(index, out) == 1
    assert scaffold.write_pack(index, out, check=True) == 0


def test_check_mode_counts_an_edited_file(scaffold, tmp_path):
    index = _write_index(tmp_path / "index.yaml", [ENTRY])
    out = tmp_path / "out"
    scaffold.write_pack(index, out)
    target = out / "core" / "test-first" / "SKILL.md"
    target.write_text("stale copy\n", encoding="utf-8")
    assert scaffold.write_pack(index, out, check=True) == 1
    assert target.read_text(encoding="utf-8") == "stale copy\n"


def test_check_mode_counts_a_missing_file(scaffold, tmp_path):
    index = _write_index(tmp_path / "index.yaml", [ENTRY])
    out = tmp_path / "out"
    scaffold.write_pack(index, out)
    (out / "core" / "test-first" / "SKILL.md").unlink()
    assert scaffold.write_pack(index, out, check=True) == 1


def test_cli_check_exits_one_on_drift(scaffold, tmp_path):
    index = _write_index(tmp_path / "index.yaml", [ENTRY])
    out = tmp_path / "out"
    command = [sys.executable, str(SCRIPT), "--from", str(index), "--out", str(out)]
    assert subprocess.run(command, capture_output=True, text=True).returncode == 0
    first = subprocess.run(command + ["--check"], capture_output=True, text=True)
    assert first.returncode == 0
    target = out / "core" / "test-first" / "SKILL.md"
    target.write_text("stale copy\n", encoding="utf-8")
    second = subprocess.run(command + ["--check"], capture_output=True, text=True)
    assert second.returncode == 1
