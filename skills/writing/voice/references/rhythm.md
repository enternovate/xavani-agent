# Rhythm

Rhythm is measured. A paragraph with ten sentences of ten words each is
flat, even when every sentence is correct. The fix is not decoration. The
fix is to let the important sentence be short and the explanation be long.

## Targets

| Metric | Target | Why |
| --- | --- | --- |
| Average sentence length | 9 to 12 words | Long enough to carry a claim, short enough to read once. |
| Standard deviation | 3.0 or more | Proves the length varies. |
| Sentences of 6 words or fewer | 1 in 5 or more | Gives the reader a place to breathe. |
| Top opener share | 40 percent or less | Stops the "The ... The ... The ..." drumbeat. |
| Sentences over 20 words | 0 | STE hard limit. |
| Runs of near-equal length | shorter than 4 sentences | Stops a monotone block. |

## How the filter measures it

`rhythm(text)` returns:

- `lengths`, the word count of every prose sentence.
- `average` and `stdev` over those lengths.
- `short_ratio`, the share of sentences at 6 words or fewer.
- `top_opener` and `top_opener_share`.
- `findings`, one per broken target.

Code, inline code, URLs, headings, table rows, and list markers are removed
before counting. A long command never inflates a sentence.

## Findings

| Code | Fires when | Severity |
| --- | --- | --- |
| `VOICE_RHYTHM_FLAT` | 5 or more sentences and spread under 3.0 | warn |
| `VOICE_NO_SHORT` | 5 or more sentences and none at 6 words or fewer | warn |
| `VOICE_OPENER_REPEAT` | one opener starts more than 40 percent | warn |
| `VOICE_MONOTONE_RUN` | 4 sentences in a row within 2 words of each other | warn |

## How to fix a flat paragraph

1. Find the one sentence that carries the decision. Cut it to six words.
2. Merge two sentences that describe one cause into one longer sentence.
3. Move the condition to the front: "If the cache is cold, the first call
   pays the cost."
4. Change the opening word of the third sentence. Start with the actor, the
   object, or a number.
5. Read the paragraph aloud. If every sentence lands on the same beat,
   rewrite the paragraph around its main point.

## What not to do

- Do not add a fake aside, a rhetorical question, or a dash to vary rhythm.
- Do not split a sentence just to lower the average. A 3-word fragment that
  repeats the point is tell 2.
- Do not pad. Rhythm comes from information density, not from length.
