---
name: data-lifecycle
description: Use when data has a retention rule.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Data Lifecycle

## When to use

Use when data has a retention rule.

## Rules

1. Give every class a day count or a reason it never expires.
2. Delete by age, not by guess.
3. Prove the delete with a dry run first.
4. Keep a count per class after every purge.

## Verify

- Run the task that `data-lifecycle` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
