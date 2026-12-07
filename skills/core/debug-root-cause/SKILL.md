---
name: debug-root-cause
description: Use when a failure needs a cause and not a patch.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Debug Root Cause

## When to use

Use when a failure needs a cause and not a patch.

## Rules

1. Reproduce the failure with one command.
2. State the cause before you change a line.
3. Fix the cause, then prove the reproduction now passes.
4. Keep the reproduction as a test.

## Verify

- Run the task that `debug-root-cause` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
