---
name: api-design
description: Use when a public surface is added.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Api Design

## When to use

Use when a public surface is added.

## Rules

1. Name the resource, then the verb, then the error shape.
2. Return one shape for one failure class.
3. Version a breaking change instead of hiding it.
4. Write the doc line before the handler.

## Verify

- Run the task that `api-design` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
