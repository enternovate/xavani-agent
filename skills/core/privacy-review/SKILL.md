---
name: privacy-review
description: Use when personal data enters a path.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Privacy Review

## When to use

Use when personal data enters a path.

## Rules

1. Name the data class and the lawful basis.
2. Record where it is written and how long it stays.
3. Redact it in every log and every transcript.
4. Give the owner a delete command.

## Verify

- Run the task that `privacy-review` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
