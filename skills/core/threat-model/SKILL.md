---
name: threat-model
description: Use when a surface faces a network.
version: 1
author: Enternovate
license: MIT
metadata:
  xavani:
    pack: core
    source: skills/core/index.yaml
---

# Threat Model

## When to use

Use when a surface faces a network.

## Rules

1. Walk trust, entry, storage, exit and recovery.
2. Give every threat a control and a test path.
3. Assume the input is hostile until a schema says otherwise.
4. Record the risk you accept, and the owner.

## Verify

- Run the task that `threat-model` governs.
- Check the result against every rule above.
- Run `python scripts/scaffold_skills.py --from skills/core/index.yaml --check` and expect exit 0.
