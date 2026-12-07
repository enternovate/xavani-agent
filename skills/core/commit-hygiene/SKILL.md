---
name: commit-hygiene
description: Use when a message must carry a task id.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Commit Hygiene

## When to use

Use when a message must carry a task id.

## Rules

1. Put the task id in the message.
2. Say what changed and why in the subject.
3. Keep one concern per commit.
4. Write the body for a reader with no context.

## Verify

- Run the task that `commit-hygiene` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
