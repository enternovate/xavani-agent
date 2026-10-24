# Sources and attribution

The Xavani voice is built on two MIT-licensed projects and one standard.

| Source | Pinned | Licence | What we took |
| --- | --- | --- | --- |
| `blader/humanizer` | `8c307f36` (v3.1.0) | MIT | The 26-tell catalogue and the removal rules |
| `museumofmodels/dehumanizer` | `a82c12fb` | MIT | The inverse table, used as a list of things never to add |
| ASD-STE100 Issue 9 | standard | Restricted | The controlled-language rules, restated in `ste100.md` |

## What we did not take

- No code from either project. The filter is original Python and Rust.
- No prompt text. The rules are restated in our own words.
- No examples. Our examples come from this repository.

## Attribution

The 26 tells derive from Wikipedia's "Signs of AI writing", via
`blader/humanizer`. The inversion derives from `museumofmodels/dehumanizer`.
Both projects are MIT licensed. The source commits are pinned above so a
reviewer can diff our catalogue against them.

ASD-STE100 is a trademark and a restricted standard. We cite the rule
numbers we follow. We do not redistribute the standard.

## Dehumanizer is a parody

`museumofmodels/dehumanizer` is a joke project that puts the tells back. We
use it only as a negative checklist. A rewrite that adds any pattern from its
table is a bug.

## Update policy

1. When Humanizer adds a tell, add a row to `tells.md` and a check when the
   check can be deterministic.
2. Re-pin the commit in this file.
3. Run the golden corpus. No regression is allowed.
