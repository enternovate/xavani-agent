# Copyright (c) 2025-2026 Enternovate.
# MIT License -- See LICENSE file for full terms.
# Built by Enternovate -- Open source. Private. Local.

"""Tests for the Xavani voice filter.

The filter must rewrite prose without touching code, paths, numbers, or URLs.
"""

from __future__ import annotations

import importlib.util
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
    import sys

    spec = importlib.util.spec_from_file_location("_voice_filter_under_test", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    # dataclasses resolves annotations through sys.modules; register first.
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_code_fence_is_untouched():
    module = _load()
    source = "Run this:\n\n```bash\necho a — b  # keep this\n```\n"
    cleaned, _ = module.apply(source)
    assert "echo a — b  # keep this" in cleaned


def test_inline_code_and_paths_are_untouched():
    module = _load()
    source = "Edit `src/a—b.py` and `agent/context_compressor.py` now."
    cleaned, _ = module.apply(source)
    assert "`src/a—b.py`" in cleaned
    assert "`agent/context_compressor.py`" in cleaned


def test_em_dash_becomes_a_comma():
    module = _load()
    cleaned, findings = module.apply("The cache is hot — it returns fast.")
    assert "—" not in cleaned
    assert "The cache is hot, it returns fast." == cleaned
    assert any(f.code == "VOICE_DASH" for f in findings)


def test_en_dash_range_becomes_to():
    module = _load()
    cleaned, _ = module.apply("The window is 32–128 tokens.")
    assert cleaned == "The window is 32 to 128 tokens."


def test_curly_quotes_are_straightened():
    module = _load()
    cleaned, _ = module.apply("He said “go” and it’s fine.")
    assert "“" not in cleaned and "”" not in cleaned
    assert "He said \"go\" and it's fine." == cleaned


def test_chatbot_residue_is_removed():
    module = _load()
    cleaned, findings = module.apply("Certainly! The build passes. Let me know if you need more.")
    assert cleaned == "The build passes."
    assert any(f.code == "VOICE_CHATBOT" for f in findings)


def test_numbers_and_urls_survive():
    module = _load()
    source = "Version 0.3.1 costs $0.80. See https://example.com/a—b for details."
    cleaned, _ = module.apply(source)
    assert "0.3.1" in cleaned
    assert "$0.80" in cleaned
    assert "https://example.com/a—b" in cleaned


def test_ai_word_is_reported():
    module = _load()
    _, findings = module.apply("We delve into the landscape of robust agents.")
    codes = {f.code for f in findings}
    assert "VOICE_AI_WORD" in codes


def test_long_sentence_is_reported():
    module = _load()
    long_sentence = " ".join(["word"] * 25) + "."
    _, findings = module.apply(long_sentence)
    assert any(f.code == "VOICE_LONG_SENTENCE" for f in findings)


def test_apply_is_idempotent():
    module = _load()
    source = "Certainly! The cache is hot — it returns fast. Let me know if you need more."
    once, _ = module.apply(source)
    twice, _ = module.apply(once)
    assert once == twice


def test_invariants_catch_a_dropped_number():
    module = _load()
    problems = module.verify_invariants("Cost is $0.80 and 3 retries.", "Cost is low.")
    assert "0.80" in " ".join(problems)


def test_invariants_pass_on_a_safe_rewrite():
    module = _load()
    problems = module.verify_invariants("The cache is hot — it returns fast.", "The cache is hot. It returns fast.")
    assert problems == []


def test_streaming_paragraph_filter_matches_whole_text():
    module = _load()
    source = "The cache is hot — it returns fast.\n\nSecond paragraph — with a dash."
    whole, _ = module.apply(source)

    flt = module.ParagraphFilter()
    chunks = ["The cache is h", "ot — it returns fast.\n", "\nSecond paragraph — with a dash."]
    out = "".join(flt.feed(chunk) for chunk in chunks) + flt.flush()
    assert out == whole


def test_possessive_is_not_a_contraction():
    module = _load()
    _, findings = module.apply("The model's output is stable.")
    assert not any(f.code == "VOICE_CONTRACTION" for f in findings)


def test_contraction_is_flagged():
    module = _load()
    _, findings = module.apply("It's stable and we're done.")
    codes = [f.code for f in findings]
    assert codes.count("VOICE_CONTRACTION") == 1


def test_the_skill_passes_its_own_filter():
    module = _load()
    skill = SCRIPT.parents[1] / "SKILL.md"
    _, findings = module.apply(skill.read_text(encoding="utf-8"))
    hard = [f for f in findings if f.severity == "error"]
    assert hard == [], hard


def test_the_skill_has_a_varied_rhythm():
    module = _load()
    skill = SCRIPT.parents[1] / "SKILL.md"
    metrics = module.rhythm(skill.read_text(encoding="utf-8"))
    assert metrics.stdev >= 3.0, metrics.stdev


def test_a_long_table_row_is_not_a_sentence():
    module = _load()
    row = ("| B2 | A measured hybrid harness carries 76 MB of TypeScript plus 11 MB of Rust "
           "and it offers 60+ providers, 31 tools, 14 LSP ops and 28 DAP ops in total. |")
    _, findings = module.apply(row)
    assert not any(f.code == "VOICE_LONG_SENTENCE" for f in findings)


def test_a_long_prose_sentence_is_still_flagged():
    module = _load()
    prose = ("The function reads every file in the tree and it then writes a summary of the "
             "result to a second file that the next stage reads from disk again.")
    _, findings = module.apply(prose)
    assert any(f.code == "VOICE_LONG_SENTENCE" for f in findings)
