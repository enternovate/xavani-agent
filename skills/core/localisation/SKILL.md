---
name: localisation
description: Use when text leaves English.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Localisation

## When to use

Use when text leaves English.

## Rules

1. Keep English as the source text.
2. State the source commit on every translated page.
3. Never translate a legal page without review.
4. Keep numbers and paths untranslated.

## Verify

- Run the task that `localisation` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
