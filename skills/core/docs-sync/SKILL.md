---
name: docs-sync
description: Use when code and docs can drift.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Docs Sync

## When to use

Use when code and docs can drift.

## Rules

1. Extract every command in a doc and run it.
2. Fail the build on a stale command.
3. Keep one page for one task.
4. State the version a page applies to.

## Verify

- Run the task that `docs-sync` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
