# Research corpus, Xavani 0.4

This directory holds the evidence the program rests on. Every rule in
`harness-rules.md` cites a path in our own tree or a numbered basis row.
A claim without a citation is deleted.

## Files

- `basis.md`, the basis register, B1 to B14 and P15 to P20. No product names.
- `dependency-licences.md`, the licence register for our own dependencies.
- `DOSSIER-TEMPLATE.md`, the 12-section schema every dossier follows.
- `dossiers/`, one study per subsystem.
- `harness-rules.md`, 60 numbered rules, each with a source and a home crate.
- `gap-map.md`, rule id, what Xavani has today, the task id that closes the gap.
- `decisions.md`, every major choice, the alternatives, what we choose.
- `desktop-study.md`, the desktop decisions with file citations.
- `history/`, commit timelines and the removed-symbol coverage table.
- `privacy/`, exposure, data map, history audit, allowlist.
- `provenance.md`, top-level directory to licence and notice.
- `skill-audit.md`, `tool-audit.md`, the keep, merge, port and archive tables.

## The 11 studies

Each study reads one of our own subsystems. A study cites our paths and our line
ranges. A claim without a path is deleted.

| # | Study | Entry path | Question it answers |
| --- | --- | --- | --- |
| 1 | loop | `agent/conversation_loop.py` | What drives one turn and where does it stop? |
| 2 | context | `agent/context_engine.py`, `agent/context_compressor.py` | What thresholds exist today and where is the pressure? |
| 3 | prompt | `agent/prompt_builder.py` | What sits in the prefix and what changes per turn? |
| 4 | tools | `tools/` | Which of the 131 modules carry a schema, a guard and a test? |
| 5 | planning | `xavani_cli/agent_hub.py`, `agent/background_review.py` | Where does the system plan and where does it delegate? |
| 6 | state | `xavani_cli/active_sessions.py` | What lands on disk and how does a session resume? |
| 7 | cost | `agent/budget_governor.py`, `agent/account_usage.py` | What leaves the machine and how is cost counted? |
| 8 | failure | `agent/error_classifier.py`, `agent/api_call_watchdog.py` | How does a stuck or failing turn end? |
| 9 | cli | `xavani_cli/`, `cli.py` | What is the command surface and the cold start cost? |
| 10 | tui | `ui-tui/` | What does the terminal UI own and what does it duplicate? |
| 11 | governance | `scripts/`, `.github/workflows/` | Which of the 21 workflows block a merge? |

Output files are `research/dossiers/<study>.md` with the slugs above.

## Freeze rule

After task 0.10 no study changes without a dated entry in `decisions.md`.

A change is allowed when a command proves the study wrong. It is not allowed to
make the prose read better.

## How to read a subsystem

Read in this order: entrypoint, loop, context, prompt, tools, state, cost.
Cite the path and the line for every claim. A claim without a path is deleted.

## The evidence standard

A citation is a claim about one line. A path that resolves proves nothing. The
cited line must say what the sentence says.

A count must carry the command that produced it. A number without a command is a
guess with a decimal point.

## Closing condition, task 0.10

Part 0 closes when all four hold at once:

1. 11 studies exist, each with 12 sections, 800 words and a clean citation check.
2. 60 rules exist, each with a source and a home crate.
3. The gap map holds 60 rows and every task id resolves in the plan.
4. The decision log holds 20 entries or more.

## Gate

```bash
bash scripts/check_toolchain.sh
ls research/dossiers/*.md | wc -l
grep -c '^[0-9]\+\.' research/harness-rules.md
```

Pass: `exit=0`, `11`, `60`.