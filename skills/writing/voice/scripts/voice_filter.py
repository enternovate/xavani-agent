#!/usr/bin/env python3
"""Deterministic voice filter for Xavani output.

Stage 1 of the voice layer. It repairs the safe tells and reports the rest.
Every model that a provider returns passes through this filter.

Usage:
    python3 voice_filter.py --check FILE
    python3 voice_filter.py --fix FILE
    python3 voice_filter.py --check --json FILE

Exit codes: 0 clean, 1 findings, 2 usage error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

# A span that must never change: code, inline code, URLs.
PROTECTED = [
    re.compile(r"```.*?```", re.S),
    re.compile(r"`[^`\n]+`"),
    re.compile(r"https?://[^\s)\]>\"']+"),
]

CHATBOT_PREFIX = re.compile(
    r"^(?:Certainly!|Absolutely!|Of course!|Sure thing!|Great question!|"
    r"I'd be happy to help[.!]?|Happy to help[.!]?)\s*",
    re.I | re.M,
)
CHATBOT_TAIL = re.compile(
    r"\s*(?:Let me know if[^.!?\n]*[.!?]|Hope this helps[.!]*|"
    r"Feel free to [^.!?\n]*[.!?]|I hope this helps[.!]*)\s*$",
    re.I,
)
EM_DASH = re.compile(r"\s*—\s*")
EN_RANGE = re.compile(r"(?<=\d)–(?=\d)")
CURLY = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'", "–": "-"})
EMOJI = re.compile("[\U0001f300-\U0001faff\u2600-\u27bf\u2b00-\u2bff]")
ZERO_WIDTH = re.compile("[\u200b-\u200d\ufeff]")
DOUBLE_SPACE = re.compile(r"[ \t]{2,}")

AI_WORDS = {
    "delve", "landscape", "tapestry", "testament", "underscore", "seamless",
    "leverage", "pivotal", "meticulous", "realm", "navigate", "holistic",
    "myriad", "vibrant", "foster", "showcase", "interplay", "intricate",
    "crucial", "comprehensive", "paradigm", "synergy", "elevate",
}
DEEP_SAYINGS = (
    "at its core", "what really matters", "the real question is",
    "in reality", "the heart of the matter", "the deeper issue",
    "it's worth noting", "it is worth noting", "let's dive", "let us dive",
    "here's what you need to know", "here is what you need to know",
    "let that sink in", "the thing is", "here's the thing",
)
CONTRACTIONS = re.compile(
    r"\b(?:it|that|here|what|he|she|there|who|where|how)'s\b|\b\w+'(?:t|re|ve|ll|d|m)\b",
    re.I,
)
NEGATIVE_PARALLEL = re.compile(r"\b(?:not only|not just|not merely)\b[^.]{0,120}?\bbut\b", re.I)
SEMICOLON = re.compile(r";")
NUMBER = re.compile(r"\d+(?:\.\d+)?")
PATHLIKE = re.compile(r"\b[\w.-]+/[\w./-]+\b")


@dataclass
class Finding:
    code: str
    line: int
    message: str
    severity: str = "error"


def _protect(text: str) -> tuple[str, list[str]]:
    spans: list[str] = []

    def stash(match: re.Match) -> str:
        spans.append(match.group(0))
        return f"\x00{len(spans) - 1}\x00"

    for pattern in PROTECTED:
        text = pattern.sub(stash, text)
    return text, spans


def _restore(text: str, spans: list[str]) -> str:
    for index, span in enumerate(spans):
        text = text.replace(f"\x00{index}\x00", span)
    return text


def _sentences(text: str) -> list[str]:
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+", text) if part.strip()]


def lint(text: str) -> list[Finding]:
    """Return every voice finding. No changes to the text."""
    findings: list[Finding] = []
    masked, _ = _protect(text)
    for number, line in enumerate(masked.splitlines(), start=1):
        lowered = line.lower()
        if CHATBOT_PREFIX.match(line) or CHATBOT_TAIL.search(line):
            findings.append(Finding("VOICE_CHATBOT", number, "Remove the chat wrapper."))
        if EM_DASH.search(line) or EN_RANGE.search(line):
            findings.append(Finding("VOICE_DASH", number, "No em dash or en dash in prose."))
        if SEMICOLON.search(line):
            findings.append(Finding("VOICE_SEMICOLON", number, "Use a full stop, not a semicolon."))
        if CONTRACTIONS.search(line):
            findings.append(Finding("VOICE_CONTRACTION", number, "Write the full form.", "warn"))
        if NEGATIVE_PARALLEL.search(line):
            findings.append(Finding("VOICE_NEGATIVE_PARALLEL", number, "State the point, not a contrast."))
        for word in AI_WORDS:
            if re.search(rf"\b{word}\b", lowered):
                findings.append(Finding("VOICE_AI_WORD", number, f"Replace the stock word: {word}."))
        for saying in DEEP_SAYINGS:
            if saying in lowered:
                findings.append(Finding("VOICE_DEEP_SAYING", number, f"Cut the saying: {saying}."))
        # A markdown table row is not a prose sentence. Its length is structural.
        if not line.lstrip().startswith("|"):
            for sentence in _sentences(line):
                words = [w for w in re.split(r"\s+", sentence) if w]
                if len(words) > 20:
                    findings.append(Finding("VOICE_LONG_SENTENCE", number, f"{len(words)} words in one sentence."))
    return findings


def apply(text: str) -> tuple[str, list[Finding]]:
    """Apply the safe repairs and return the text with its findings."""
    findings = lint(text)
    masked, spans = _protect(text)

    cleaned = CHATBOT_PREFIX.sub("", masked)
    cleaned = CHATBOT_TAIL.sub("", cleaned)
    cleaned = EN_RANGE.sub(" to ", cleaned)
    cleaned = EM_DASH.sub(", ", cleaned)
    cleaned = cleaned.translate(CURLY)
    cleaned = EMOJI.sub("", cleaned)
    cleaned = ZERO_WIDTH.sub("", cleaned)
    cleaned = DOUBLE_SPACE.sub(" ", cleaned)
    cleaned = re.sub(r"[ \t]+\n", "\n", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()

    return _restore(cleaned, spans), findings


def _prose_sentences(text: str) -> list[str]:
    """Return prose sentences, with code masked and markdown markers removed."""
    masked, _ = _protect(text)
    lines: list[str] = []
    for line in masked.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(("|", "#", ">", "```")):
            continue
        if re.match(r"^(?:[-*+]|\d+\.)\s+", stripped):
            continue
        lines.append(stripped)
    joined = " ".join(lines)
    sentences: list[str] = []
    for part in re.split(r"(?<=[.!?])\s+", joined):
        words = [
            word for word in re.split(r"\s+", part.strip())
            if word and not re.fullmatch(r"\x00\d+\x00", word)
        ]
        if words:
            sentences.append(" ".join(words))
    return sentences


def _opener(sentence: str) -> str:
    word = re.split(r"\s+", sentence.strip(), maxsplit=1)[0]
    return re.sub(r"[^A-Za-z']", "", word).lower()


@dataclass
class Rhythm:
    lengths: list[int]
    average: float
    stdev: float
    short_ratio: float
    top_opener: str
    top_opener_share: float
    findings: list[Finding]

    @property
    def count(self) -> int:
        return len(self.lengths)


def rhythm(text: str) -> Rhythm:
    """Measure sentence rhythm and report flat or repetitive prose."""
    import statistics
    from collections import Counter

    sentences = _prose_sentences(text)
    lengths = [len(sentence.split()) for sentence in sentences]
    if not lengths:
        return Rhythm([], 0.0, 0.0, 0.0, "", 0.0, [])

    average = statistics.fmean(lengths)
    spread = statistics.pstdev(lengths) if len(lengths) > 1 else 0.0
    short_ratio = sum(1 for value in lengths if value <= 6) / len(lengths)
    openers = Counter(_opener(sentence) for sentence in sentences)
    top_opener, top_count = openers.most_common(1)[0]
    top_share = top_count / len(sentences)

    findings: list[Finding] = []
    if len(lengths) >= 5 and spread < 3.0:
        findings.append(Finding("VOICE_RHYTHM_FLAT", 0, f"Sentence spread {spread:.1f}; target 3.0 or more.", "warn"))
    if len(lengths) >= 5 and short_ratio == 0:
        findings.append(Finding("VOICE_NO_SHORT", 0, "No sentence of six words or fewer.", "warn"))
    if len(lengths) >= 5 and top_share > 0.4:
        findings.append(Finding("VOICE_OPENER_REPEAT", 0, f"'{top_opener}' starts {top_share:.0%} of sentences.", "warn"))
    run = 1
    for previous, current in zip(lengths, lengths[1:]):
        run = run + 1 if abs(current - previous) <= 2 else 1
        if run >= 4:
            findings.append(Finding("VOICE_MONOTONE_RUN", 0, "Four or more sentences of near-equal length.", "warn"))
            break

    return Rhythm(lengths, average, spread, short_ratio, top_opener, top_share, findings)


def verify_invariants(before: str, after: str) -> list[str]:
    """Return the facts that the rewrite dropped or invented."""
    def facts(text: str) -> tuple[set[str], set[str], set[str]]:
        masked, spans = _protect(text)
        return (
            set(NUMBER.findall(masked)),
            set(spans),
            set(PATHLIKE.findall(masked)),
        )

    before_numbers, before_spans, before_paths = facts(before)
    after_numbers, after_spans, after_paths = facts(after)

    problems: list[str] = []
    problems += [f"dropped number: {item}" for item in sorted(before_numbers - after_numbers)]
    problems += [f"new number: {item}" for item in sorted(after_numbers - before_numbers)]
    problems += [f"dropped path or code: {item}" for item in sorted(before_paths - after_paths)]
    problems += [f"dropped span: {item[:40]}" for item in sorted(before_spans - after_spans)]
    if before and len(after) < len(before) * 0.4:
        problems.append("text lost more than 60% of its length")
    return problems


class ParagraphFilter:
    """Apply the filter to a stream, one paragraph at a time."""

    def __init__(self) -> None:
        self._buffer = ""

    def feed(self, chunk: str) -> str:
        self._buffer += chunk
        out: list[str] = []
        while "\n\n" in self._buffer:
            paragraph, self._buffer = self._buffer.split("\n\n", 1)
            cleaned, _ = apply(paragraph)
            out.append(cleaned + "\n\n")
        return "".join(out)

    def flush(self) -> str:
        paragraph, self._buffer = self._buffer, ""
        cleaned, _ = apply(paragraph)
        return cleaned


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--fix", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    if not args.check and not args.fix:
        parser.error("choose --check or --fix")

    original = args.path.read_text(encoding="utf-8")
    cleaned, findings = apply(original)

    if args.fix:
        problems = verify_invariants(original, cleaned)
        if problems:
            for problem in problems:
                print(f"BLOCKED: {problem}", file=sys.stderr)
            return 1
        args.path.write_text(cleaned, encoding="utf-8")

    if args.json:
        print(json.dumps([asdict(f) for f in findings], indent=2))
    else:
        for finding in findings:
            print(f"{finding.code}\tline {finding.line}\t{finding.message}")

    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
