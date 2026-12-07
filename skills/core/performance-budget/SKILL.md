---
name: performance-budget
description: Use when latency or memory is a claim.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Performance Budget

## When to use

Use when latency or memory is a claim.

## Rules

1. Measure before you change anything and keep the number.
2. Set the budget as a number with a unit.
3. Fail the build when the budget is exceeded.
4. Measure on the slowest supported machine.

## Verify

- Run the task that `performance-budget` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
