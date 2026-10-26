---
name: cost-control
description: Use when a run spends money.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Cost Control

## When to use

Use when a run spends money.

## Rules

1. Set a dollar cap per effort level.
2. Count tokens per phase and not per session only.
3. Price cached input at the provider rate, never at zero.
4. Stop the run at the cap and name the cap.

## Verify

- Run the task that `cost-control` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
