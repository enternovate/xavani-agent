---
name: test-first
description: Use when a behaviour must be proven before it ships.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Test First

## When to use

Use when a behaviour must be proven before it ships.

## Rules

1. Write the failing test before the change.
2. Run it and read the failure, because a test that never failed proves nothing.
3. Make the smallest change that passes.
4. Run the test again and keep the command output.

## Verify

- Run the task that `test-first` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
