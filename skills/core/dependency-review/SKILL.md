---
name: dependency-review
description: Use when a package enters the tree.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Dependency Review

## When to use

Use when a package enters the tree.

## Rules

1. Read the licence before the code.
2. Pin an exact version.
3. Check the advisory feed for that version.
4. Name the owner who updates it.

## Verify

- Run the task that `dependency-review` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
