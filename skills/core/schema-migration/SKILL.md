---
name: schema-migration
description: Use when stored data changes shape.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Schema Migration

## When to use

Use when stored data changes shape.

## Rules

1. Add a numbered migration with an up and a down.
2. Test the down path as well as the up path.
3. Backfill in a separate step from the schema change.
4. Never drop a column and the code that reads it in one release.

## Verify

- Run the task that `schema-migration` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
