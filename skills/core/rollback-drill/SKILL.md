---
name: rollback-drill
description: Use when a release can be undone.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Rollback Drill

## When to use

Use when a release can be undone.

## Rules

1. Restore the previous release and the previous state.
2. Finish in under ten minutes.
3. Record both timings.
4. Run the drill once a quarter.

## Verify

- Run the task that `rollback-drill` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
