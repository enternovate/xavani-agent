---
name: risk-register
description: Use when a risk needs an owner.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Risk Register

## When to use

Use when a risk needs an owner.

## Rules

1. Give every risk a likelihood, an impact and an owner.
2. Review a risk at least every ninety days.
3. Close a risk with evidence, not with opinion.
4. Fail the audit on a stale risk.

## Verify

- Run the task that `risk-register` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
