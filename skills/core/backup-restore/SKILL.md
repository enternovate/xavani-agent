---
name: backup-restore
description: Use when state must survive loss.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Backup Restore

## When to use

Use when state must survive loss.

## Rules

1. Write the backup encrypted.
2. Verify the hash before you restore.
3. Restore into an empty target.
4. Time the restore and record it.

## Verify

- Run the task that `backup-restore` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
