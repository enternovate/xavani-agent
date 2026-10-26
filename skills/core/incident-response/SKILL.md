---
name: incident-response
description: Use when production breaks.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Incident Response

## When to use

Use when production breaks.

## Rules

1. State the impact and the start time first.
2. Contain before you explain.
3. Rotate a leaked key within the hour.
4. Write the postmortem within two days.

## Verify

- Run the task that `incident-response` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
