---
name: observability
description: Use when a failure must be visible.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Observability

## When to use

Use when a failure must be visible.

## Rules

1. Emit one structured line per event.
2. Carry the session and the turn on every line.
3. Never log a secret or a full prompt body.
4. Add a metric before you add a dashboard.

## Verify

- Run the task that `observability` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
