---
name: accessibility
description: Use when a surface has a UI.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Accessibility

## When to use

Use when a surface has a UI.

## Rules

1. Every control takes keyboard focus.
2. Every colour carries a second signal.
3. Every image has text.
4. Test at 200 percent zoom.

## Verify

- Run the task that `accessibility` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
