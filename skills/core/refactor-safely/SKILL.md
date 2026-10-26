---
name: refactor-safely
description: Use when behaviour must not change.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Refactor Safely

## When to use

Use when behaviour must not change.

## Rules

1. Run the suite and record the pass count first.
2. Make one change and run the suite again.
3. Revert any change that moves the pass count down.
4. Never mix a refactor with a feature.

## Verify

- Run the task that `refactor-safely` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
