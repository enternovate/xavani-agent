---
name: voice-check
description: Use when text ships to a user.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Voice Check

## When to use

Use when text ships to a user.

## Rules

1. Run the voice filter and fix every hard finding.
2. Keep every number and every path unchanged.
3. Write one sentence for one idea.
4. Do not use a dash where a full stop will do.

## Verify

- Run the task that `voice-check` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
