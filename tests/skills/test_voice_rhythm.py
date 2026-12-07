# Copyright (c) 2025-2026 Enternovate.
# MIT License -- See LICENSE file for full terms.
# Built by Enternovate -- Open source. Private. Local.

"""Rhythm tests for the Xavani voice filter.

Rhythm is measured, not judged: sentence length spread, opener share, and
runs of equal length.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[2]
    / "skills"
    / "writing"
    / "voice"
    / "scripts"
    / "voice_filter.py"
)


def _load():
    spec = importlib.util.spec_from_file_location("_voice_filter_rhythm", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


FLAT = (
    "The cache stores the key for later use by the client. "
    "The client reads the key before it sends the request. "
    "The server checks the key before it runs the job. "
    "The job writes the result into the local store. "
    "The store sends the result back to the client. "
)


def test_flat_prose_is_flagged():
    module = _load()
    metrics = module.rhythm(FLAT)
    assert metrics.stdev < 3.0
    assert any(f.code == "VOICE_RHYTHM_FLAT" for f in metrics.findings)


def test_varied_prose_passes():
    module = _load()
    text = (
        "The cache stores the key. "
        "A client reads that key before every request, and the server checks it again before the job runs. "
        "The job writes a result. "
        "Then the store returns it. "
        "Nothing else changes, and the path stays the same for every caller in the system. "
        "That is the whole design. "
    )
    metrics = module.rhythm(text)
    codes = {f.code for f in metrics.findings}
    assert "VOICE_RHYTHM_FLAT" not in codes


def test_sentence_lengths_are_reported():
    module = _load()
    metrics = module.rhythm("One two three. One two three four five six seven.")
    assert metrics.count == 2
    assert metrics.lengths == [3, 7]
    assert round(metrics.average, 1) == 5.0


def test_repeated_opener_is_flagged():
    module = _load()
    text = (
        "The cache stores the key. "
        "The client reads the key. "
        "The server checks the key. "
        "The job writes the result. "
        "The store returns the result. "
    )
    metrics = module.rhythm(text)
    assert any(f.code == "VOICE_OPENER_REPEAT" for f in metrics.findings)


def test_monotone_run_is_flagged():
    module = _load()
    text = (
        "One two three four five six seven. "
        "One two three four five six eight. "
        "One two three four five six nine. "
        "One two three four five six ten. "
        "A short tail follows here."
    )
    metrics = module.rhythm(text)
    assert any(f.code == "VOICE_MONOTONE_RUN" for f in metrics.findings)


def test_no_short_sentence_is_flagged():
    module = _load()
    text = (
        "The cache stores the key for the later use of the client. "
        "The client reads the key before it sends the request out. "
        "The server checks the key before it runs the waiting job. "
        "The job writes the result into the local store at once. "
        "The store sends the result back to the waiting client now. "
    )
    metrics = module.rhythm(text)
    assert any(f.code == "VOICE_NO_SHORT" for f in metrics.findings)


def test_code_is_not_counted_as_prose():
    module = _load()
    text = "Short. `a b c d e f g h i j k l m n o p q r s t u v w x y z` Done."
    metrics = module.rhythm(text)
    assert metrics.lengths == [1, 1]


def test_bullet_lists_are_not_counted_as_sentences():
    module = _load()
    text = "- Short item.\n- Another short item.\n\nThe paragraph has a longer sentence that carries the point."
    metrics = module.rhythm(text)
    assert metrics.count == 1
