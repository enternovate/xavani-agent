# Brand inventory

Measured 2026-10-24 with `python3 scripts/check_brand.py --scope shipped`.
The denylist lives outside this repository, in `~/.xavani-private/brand-denylist.txt`.

## Result

118 hits across 1228 scanned files. Every hit is pre-existing site or skill
documentation. No file authored for 0.4 carries a hit.

| Area | Files | Hits | What it is | Action |
| --- | --- | --- | --- | --- |
| `website/docs/user-guide/skills/bundled/` | 12 | 68 | Bundled skill pages that document third-party command line tools | Rewrite each page against our own tools, or archive the skill |
| `website/docs/user-guide/features/` | 5 | 13 | Feature pages that name a legacy runtime | Rewrite against the owned runtime |
| `website/docs/integrations/` and `reference/` | 5 | 17 | Provider and reference pages | Rewrite the naming, keep the facts |
| `website/docs/guides/`, `getting-started/`, `developer-guide/` | 6 | 6 | Guide pages | Rewrite |
| `docs/` release notes and closure | 2 | 3 | Historical release records | Leave as history, or scrub at the 0.4 notes |
| Detection scripts | 0 | 0 | Files whose job is to detect a name | Excluded by design |

## Order of work

1. The 68 bundled-skill hits. Each page either documents a tool we do not ship,
 or documents one we will replace. Archive the first class, rewrite the second.
2. The 13 feature pages. These describe a runtime we are replacing, so the page
 text changes with the runtime.
3. The 17 provider and reference pages. The facts stay, the naming changes.
4. The 6 guide pages.
5. The 3 historical records. A release note is a record of what shipped. Scrub
 it only if the owner wants a clean tree, and record the decision.

## Gate

```bash
python3 scripts/check_brand.py --scope shipped
```

Pass: `0 hits`. The count goes down as each row above closes.

## Why the denylist is external

A denylist has to contain the names it forbids. Keeping it in the repository
would put every name in the tree. The file lives in `~/.xavani-private/` and the
check exits 2 when that file is absent, so a missing list can never pass as clean.