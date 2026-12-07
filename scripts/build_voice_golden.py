"""Generate the golden corpus for the voice port.

Every expected value comes from the Python module, which is the reference. The
Rust port must match it byte for byte.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

SCRIPT = Path("skills/writing/voice/scripts/voice_filter.py")
OUT = Path("rust/crates/xv-voice/tests/fixtures/golden.json")

SYNTHETIC = [
    "The build is green — and the tests pass.",
    "Use red, green, and blue.",
    "Certainly! Here is the answer.",
    "Hope this helps.",
    "The value is 1–5 units.",
    "We leverage a seamless paradigm.",
    "It's worth noting that the realm is intricate.",
    "The function reads the file; it then writes the result.",
    "Not only fast but also correct.",
    "The price is $0.80 and the time is 45 minutes.",
    "The path is agent/conversation_loop.py and the line is 765.",
    "See https://example.com/a?b=c for more.",
    "The result is 43.0 at $0.80 across 3 reps.",
    "He said \u201crun it\u201d and then left.",
    "The model\u2019s output is stable.",
    "A short line. A longer line follows it here.",
    "Test coverage is 85 percent. That is the floor we set.",
    "The lock file pins 155 packages and 7 need review.",
    "Nothing changed. The suite still passes after 4 hours.",
    "This sentence deliberately runs on for a while so that the length rule fires on it without any doubt at all.",
    "| a | b | this table row is long enough that a sentence rule would fire on it if the rule were wrong |",
    "`inline code — with a dash` stays whole.",
    "```python\nx = 1  # a comment — with a dash\n```",
    "The dash \u2014 here becomes a comma.",
    "No punctuation here at all",
]

DOCS = [
    "research/basis.md",
    "research/decisions.md",
    "research/harness-rules.md",
    "planning/status.md",
    "research/privacy/data-map.md",
]


def load():
    spec = importlib.util.spec_from_file_location("_vf", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    # A dataclass reads its own module from sys.modules while it is created.
    sys.modules["_vf"] = module
    spec.loader.exec_module(module)
    return module


def main() -> int:
    module = load()
    cases: list[dict] = []
    for text in SYNTHETIC:
        cases.append({"input": text, "expected": module.apply(text)[0]})

    paragraphs: list[str] = []
    for rel in DOCS:
        path = Path(rel)
        if not path.is_file():
            continue
        body = path.read_text(encoding="utf-8")
        for block in body.split("\n\n"):
            block = block.strip()
            if 20 <= len(block) <= 400:
                paragraphs.append(block)

    for block in paragraphs:
        if len(cases) >= 200:
            break
        cases.append({"input": block, "expected": module.apply(block)[0]})

    # Fill to exactly 200 with a deterministic word mix if the tree is short.
    index = 0
    while len(cases) < 200:
        base = SYNTHETIC[index % len(SYNTHETIC)]
        variant = f"{base} Variant {index}."
        cases.append({"input": variant, "expected": module.apply(variant)[0]})
        index += 1

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(cases, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {len(cases)} cases to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
