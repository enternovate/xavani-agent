"""Tests for scripts/verify_citations.py."""

from __future__ import annotations

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "verify_citations.py"


def _load():
    spec = importlib.util.spec_from_file_location("_verify_citations_under_test", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_a_path_with_a_line_is_read():
    module = _load()
    found = module.citations("See `agent/turn_context.py:1`.")
    assert found == {("agent/turn_context.py", 1, None)}


def test_a_path_with_no_line_is_read():
    module = _load()
    found = module.citations("See `agent/turn_context.py`.")
    assert found == {("agent/turn_context.py", None, None)}


def test_a_path_cited_with_and_without_a_line_does_not_crash():
    module = _load()
    found = module.citations("See `agent/turn_context.py` and `agent/turn_context.py:1`.")
    assert len(found) == 2
    ordered = sorted(found, key=module.sort_key)
    assert ordered[0][1] is None


def test_a_cited_line_that_does_not_exist_is_reported(tmp_path, monkeypatch):
    module = _load()
    study = tmp_path / "turn_context.md"
    study.write_text("See `agent/turn_context.py:999999`.")
    monkeypatch.chdir(Path(__file__).resolve().parents[2])
    code = module.main(["verify", str(study)])
    assert code == 1
