---
name: plan-authoring
description: Use when a task set needs an ordered plan.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Plan Authoring

## When to use

Use when a task set needs an ordered plan.

## Rules

1. Write each task with a file path and a check.
2. Order a task after every task it depends on.
3. Keep one idea per task.
4. Name the gate that closes each group.

## Verify

- Run the task that `plan-authoring` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
