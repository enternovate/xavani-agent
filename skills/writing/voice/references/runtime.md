# Runtime: how Xavani applies the voice

The voice layer is not a skill the model may skip. It is a stage in the
harness. Every provider response passes through it before the UI sees a
token.

## Three stages

```
provider stream
  → 1. protect   mask code, inline code, URLs, paths, numbers
  → 2. repair    deterministic fixes (dashes, quotes, emoji, chat wrap)
  → 3. rewrite   model pass, strict mode only, fact check after
  → 4. verify    invariants: no lost number, path, span, or length
  → UI
```

Stage 2 always runs. Stage 3 is off by default in `filter` mode and on in
`strict` mode. Stage 4 runs after stage 3 and restores the stage 2 text when
it fails.

## Stage 1: protect

Mask these and never edit inside them:

- fenced code blocks
- inline code
- URLs
- file paths and commands
- numbers and currency
- quoted text from a user

A mask is a placeholder, not a deletion. The text is restored byte for byte.

## Stage 2: repair

| Tell | Fix |
| --- | --- |
| Em dash | Replace with a comma and a space. |
| En dash between digits | Replace with " to ". |
| Curly quotes and apostrophes | Replace with the straight form. |
| Emoji | Remove. |
| Chat prefix | Remove "Certainly", "Absolutely", "Great question". |
| Chat tail | Remove "Let me know if", "Hope this helps". |
| Zero-width characters | Remove. |
| Double space | Collapse. |
| Three or more blank lines | Collapse to one blank line. |

Stage 2 is idempotent. A second pass changes nothing.

## Stage 3: rewrite

One call to a small model with the paragraph, the findings, and the rules.
Constraints:

- Return the paragraph only. No preamble.
- Keep every number, path, and code span. The caller checks.
- Do not add a fact.
- Maximum output tokens: 1.5 times the input length.

The rewrite runs per paragraph, not per token, so streaming stays smooth.

## Stage 4: verify

`verify_invariants(before, after)` returns a list of problems:

- a number in the source that is missing from the rewrite
- a number in the rewrite that is not in the source
- a path or code span that disappeared
- a rewrite shorter than 40 percent of the source

One problem is enough to reject the rewrite. The repaired text ships instead.
The failure is logged with the model id and the paragraph hash.

## Streaming

`ParagraphFilter` buffers the stream. It emits a paragraph as soon as a blank
line arrives, and `flush()` emits the tail. The output equals the output of a
single whole-text pass, so a test can assert equality.

Stage 3 runs on the buffered paragraph before the emit. A slow rewrite adds
latency to the paragraph, not to the first token.

## Config

```yaml
voice:
  mode: filter          # off | filter | strict
  rewrite_model: aux    # aux | same
  max_rewrite_ratio: 1.5
  protect_code: true
  langs: [en]
```

- `off` for machine output and tests that compare raw provider bytes.
- `filter` is the default. Deterministic repairs, no model cost.
- `strict` for documents and release notes. Adds one small call per flagged
  paragraph.

## Cost and latency

- Stage 2 costs no tokens. It runs in microseconds.
- Stage 3 costs about 1 small call per flagged paragraph. At 3 percent of
  paragraphs, the cost stays under 1 percent of a turn.
- A strict-mode document rewrite of 2,000 words adds about 3 seconds.

## Where it lives

| Layer | Path |
| --- | --- |
| Rules and checker | `skills/writing/voice/` |
| Python filter | `skills/writing/voice/scripts/voice_filter.py` |
| Rust stage | `rust/crates/xv-voice/` (planned, task P5V.T2) |
| Config | `config.yaml` under `voice:` |

## Tests

| Test | Asserts |
| --- | --- |
| `test_voice_filter.py` | repairs, protection, idempotency, invariants, streaming |
| `test_voice_rhythm.py` | spread, openers, monotone runs |
| `voice_golden` (planned) | 200 before and after pairs, no hard finding |

Rule: a voice change lands with a test. No exceptions.
