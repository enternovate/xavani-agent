# Study template

Copy this file to `research/dossiers/<study>.md` and fill every section.
Minimum 800 words and 12 citations. A section with no citation is removed.

Every dossier must pass the voice check:

```bash
python3 skills/writing/voice/scripts/voice_filter.py --check research/dossiers/<study>.md
```

## 1. Loop

What drives one turn. Cite the entrypoint and the step limit in our code.

## 2. Context management

Thresholds, elision, summarization, tool caps. Cite the constants.

## 3. Prompt and caching

Prefix content, cache breakpoints, volatile data placement.

## 4. Tool surface

Tool count, schema shape, parallel dispatch, guard rules.

## 5. Planning and subagents

Where our engine plans, when, and what delegation exists.

## 6. State and sessions

Store format, resume behaviour, migration story.

## 7. Telemetry and cost

What leaves the machine. How cost is counted and capped.

## 8. Failure handling

Stuck detection, retries, stop reasons.

## 9. Desktop or CLI surface

Cite the command list, the pane model or both. Name the cold start cost if it is known.

## 10. Licence and transplant decisions

What we keep as is, what we rewrite, and the licence each area carries.

## 11. Five things worth taking

Five behaviours to carry into 0.4. Each with the citation that proves it works today.

## 12. Five things we refuse

Five behaviours to cut. Each with the reason and the risk of cutting it.
