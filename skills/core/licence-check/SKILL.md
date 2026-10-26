---
name: licence-check
description: Use when code arrives from elsewhere.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Licence Check

## When to use

Use when code arrives from elsewhere.

## Rules

1. Record the licence before you read the code.
2. Keep every notice for as long as the code stays.
3. Remove the notice only by removing the code.
4. State the risk in the pull request.

## Verify

- Run the task that `licence-check` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
