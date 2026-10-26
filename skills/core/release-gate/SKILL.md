---
name: release-gate
description: Use when a version must ship.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Release Gate

## When to use

Use when a version must ship.

## Rules

1. Run every gate and store the output under the gate file.
2. Sign the artifact before you publish it.
3. Publish to the private target only.
4. Write the changelog entry before the tag.

## Verify

- Run the task that `release-gate` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
