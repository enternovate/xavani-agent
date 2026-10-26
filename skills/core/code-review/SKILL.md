---
name: code-review
description: Use when a diff needs a quality verdict.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Code Review

## When to use

Use when a diff needs a quality verdict.

## Rules

1. Read the whole diff before you comment on a line.
2. Name the file and the line for every finding.
3. Separate a defect from a preference.
4. Approve only when every finding is closed or recorded.

## Verify

- Run the task that `code-review` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
