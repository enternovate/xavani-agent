# Data map

Measured 2026-10-26 from `~/.xavani`. Every path that holds personal data is
listed with what it holds, its class, its retention rule and who can read it.

Classes follow `docs/legal/data-classification.md`: public, internal, personal,
secret.

The root directory is mode 0700, so only the owner can list it.

## Size at measurement

| Path | Size | Files |
| --- | --- | --- |
| `state-snapshots/` | 1.2 GB | snapshots taken before an update |
| `xavani-agent/` | 1.0 GB | a full repository checkout inside the state directory |
| `sessions/` | 325 MB | request dumps |
| `state.db` | 268 MB | the session store |
| `state.db-wal` | 269 MB | the write-ahead log for the store |
| `lsp/` | 107 MB | language server binaries |
| `compress_checkpoints/` | 65 MB | compression snapshots |
| `cron/` | 26 MB | job definitions and output |
| `logs/` | 22 MB | the agent log and rotations |
| `skills/` | 21 MB | installed skills |
| `bin/` | 18 MB | installed binaries |
| `profiles/` | 16 MB | a second profile |

Total: about 3.3 GB.

## Every path

| Path | Holds | Class | Retention | Who can read |
| --- | --- | --- | --- | --- |
| `state.db` | Sessions, messages, todos, usage counters, the memory table | personal | 30 days for transcripts | The owner. Mode 0600. |
| `state.db-wal` | Uncommitted pages of the same data | personal | Same as the store | The owner. |
| `sessions/request_dump_*.json` | Full request and response payloads, one file per dump | secret | 7 days | The owner. This is the highest risk path. |
| `logs/agent.log*` | Run log with tool names and truncated text | personal | 7 days | The owner. Redaction applies from A2.4. |
| `cron/jobs.json` | Job definitions, prompts and schedules | personal | Until deleted | The owner. |
| `cron/output/` | Job output, which can contain model text | personal | 30 days | The owner. |
| `state-snapshots/` | A copy of the store before an update | personal | 30 days | The owner. |
| `compress_checkpoints/` | Conversation snapshots taken during compression | personal | 30 days | The owner. |
| `auth.json` | Provider credentials and tokens | secret | Until rotated | The owner. Mode 0600. |
| `.env` | Environment secrets | secret | Until rotated | The owner. Mode 0600. |
| `.signing_key` | The key that signs local state | secret | Until rotated | The owner. Mode 0600. |
| `config.yaml` | Settings, which can include a model id and a path | internal | Until changed | The owner. Mode 0600. |
| `.xavani_history` | The command line history | personal | 30 days | The owner. |
| `SOUL.md` | The operator voice and persona text | internal | Until changed | The owner. |
| `xavani-agent/` | A full repository checkout, 1.0 GB | internal | Should not live here | The owner. See below. |
| `profiles/` | A second profile with its own skills and memory | personal | Per that profile | The owner. |
| `lsp/`, `bin/`, `skills/`, `cache/` | Binaries and installed content, no personal data | internal | Until reinstalled | The owner. |
| `.update_check` | A timestamp and a revision count | internal | Overwritten each run | The owner. |
| `.clean_shutdown`, `auth.lock`, `.restart_last_processed.json` | Run markers, no personal data | internal | Overwritten each run | The owner. |

## Three findings

1. **A repository checkout lives inside the state directory.** `~/.xavani/xavani-agent`
   is 1.0 GB and holds `AGENTS.md` and `CHANGELOG.md`. A state directory should
   hold state. It moves out at 0.4 and task A2.6 owns the move.
2. **The request dumps are the highest risk path.** `sessions/request_dump_*.json`
   holds full payloads. They are class secret, they are 325 MB, and nothing in the
   tree currently expires them.
3. **The WAL is as large as the store.** 269 MB of write-ahead log against a 268 MB
   database suggests a checkpoint is not completing, which is a disk risk and a
   purge risk. A command proves it: `sqlite3 ~/.xavani/state.db 'PRAGMA wal_checkpoint;'`.

## Retention defaults this map sets

| Class | Days |
| --- | --- |
| transcripts | 30 |
| logs | 7 |
| request dumps | 7 |
| memory | until deleted |
| secrets | until rotated |

`xavani_privacy/retention.py` implements these. `xv privacy purge` applies them and
prints a count per class.

## What the owner can do today

| Command | Effect |
| --- | --- |
| `xv privacy purge --dry-run` | List what would go, delete nothing |
| `xv privacy purge` | Delete expired data and print a count per class |
| `xv privacy export --out FILE` | Write one archive with sessions, memory and settings |
| `xv privacy delete --yes` | Remove every path in this map and report it |

A command that refuses without `--yes` is the only safe form for a delete.
