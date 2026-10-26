# State and session study

One file holds every stored conversation. The store is local, plain and small. This study traces the write path, the schema, the resume path and the crash path. It closes with five behaviours to keep and five to cut.

## 1. Loop

A turn ends in one database write. The write starts at `xavani_state.py:1485`. The insert at `xavani_state.py:1532` names fourteen columns. Two counters move inside the same transaction at `xavani_state.py:1559`. The unit opens with a lock at `xavani_state.py:433`. A fault rolls the whole unit back at `xavani_state.py:439`. So a turn is stored in full or not at all. There is no half turn on disk.

That property carries the design. The loop may die at any point. The transcript keeps only the turns that committed. A reader never sees a partial tool batch.

## 2. Context management

The store keeps every message for a session. Bounds apply at read time, not at write time. The resume guard resolves a limit at `xavani_state.py:3434`. The fallback allows 20,000 rows at `xavani_state.py:3407`. A zero value disables the guard.

Rows also carry a preview. The list query cuts the first user message at 63 characters (`xavani_state.py:1412`). A short preview keeps the picker cheap. Compression forks a child session and leaves the parent with an empty tail. The child holds the live context. The resume path finds it later.

## 3. Prompt and caching

Each session stores a copy of its assembled prompt. The writer sits at `xavani_state.py:800` and the column at `xavani_state.py:212`. The list path reads the text back at `xavani_state.py:1394`. A missing prompt costs a rebuild on resume. A present prompt proves which prefix the session used.

The target schema moves this to a shared table. It declares a prompt table keyed by hash at `xavani_state_common.py:414`. It adds a hash column on the session row at `xavani_state_common.py:433`. Nothing inserts a prompt row in this tree. A hash key would collapse one prompt across many sessions. The design is sound and unimplemented.

## 4. Tool surface

Tool calls are message rows. The call payload lands as text in one column (`xavani_state.py:1532`). The tool name sits in the next field. The full-text index covers both, per `xavani_state.py:279`. The counter at `xavani_state.py:1560` adds the batch size, not one per row. A batch of five counts as five calls.

There is no tool table. A tool result is a row with a role and a name. That shape keeps replay simple. It also means a tool row costs the same space as a chat row.

## 5. Planning and subagents

Lineage is one nullable column. The parent link sits at `xavani_state.py:213`. The walk reads that link at `xavani_state.py:2020` and stops after 100 steps (`xavani_state.py:2014`). A child writes its own row through the insert at `xavani_state.py:737`.

Each child carries its own counters. The parent does not add them. Two children can spend a large budget while the parent row stays flat. Cost rollup is a caller duty today. No caller here performs it.

## 6. State and sessions

The store is one file. The path is built from the home directory at `xavani_state.py:50`. The home comes from an override or a default read at `xavani_constants.py:68`. The file runs in write-ahead mode at `xavani_state.py:168`. A network mount that refuses that mode falls back to a rollback journal at `xavani_state.py:176`. The directory is closed to other users at `xavani_state.py:357`. The file itself is owner-only at `xavani_state.py:362`.

Four tables carry the live schema. They are `schema_version` at `xavani_state.py:202`, `sessions` at `xavani_state.py:206`, `messages` at `xavani_state.py:242` and `state_meta` at `xavani_state.py:260`. Four indexes follow at `xavani_state.py:265`. Two full-text tables sit outside the block. The first is created at `xavani_state.py:272`. The second is created at `xavani_state.py:301`. A probe on this machine returned four tables, thirty-two session columns and two full-text tables.

A second schema exists. It declares thirteen tables, from `xavani_state_common.py:410` to `xavani_state_common.py:609`. It adds prompt storage, per-model usage, routing, heartbeats, compression locks, turn leases and delegation rows. Nothing executes it. The live module runs its own block at `xavani_state.py:604`. The common module supplies only two constants and five lock helpers. Its version is 30 at `xavani_state_common.py:357`. The live version is 11 at `xavani_state.py:52`.

Resume reads the row first. The lookup at `xavani_state.py:988` returns the metadata. The redirect function at `xavani_state.py:1871` tests for message rows (`xavani_state.py:1896`). An empty head of a compression chain walks forward to the child that holds text (`xavani_state.py:1911`). The transcript load follows at `xavani_state.py:1950`. The command path calls the same two steps at `xavani_cli/cli_agent_setup_mixin.py:439` and `xavani_cli/cli_agent_setup_mixin.py:468`.

Schema change happens at open. The entry point is `_init_schema` at `xavani_state.py:589`. It runs the block at `xavani_state.py:604`. It then calls the reconciler at `xavani_state.py:611`. The reconciler parses the block and diffs it against the live table at `xavani_state.py:558`. A missing column is added at `xavani_state.py:578`. A version gate remains for data rewrites at `xavani_state.py:629` and `xavani_state.py:645`. The version row is raised at `xavani_state.py:691`.

The session row holds 32 columns (`xavani_state.py:207`). It carries identity, source, a parent link and timestamps. Six token counters follow. It also holds five billing fields, two cost fields, a title, a handoff triple and a permanent flag. No live column is write-only. Each one has a reader in the tree. Three target columns have no writer and no reader: `title_source` at `xavani_state_common.py:458`, `git_branch` at `xavani_state_common.py:446` and `effect_disposition` at `xavani_state_common.py:490`. The reverse case is worse. A display filter reads a message field at `xavani_cli/cli_agent_setup_mixin.py:806`. The live message table has no such column (`xavani_state.py:242`). The insert never names it (`xavani_state.py:1532`). The filter can never fire on stored rows.

A crash leaves the row open. Nothing writes the end stamp. The ended_at value stays null. The next process clears the dead owner lease at `xavani_cli/active_sessions.py:566`. The liveness test behind it sits at `xavani_cli/active_sessions.py:451`. A stale compression child is closed by a sweep at `xavani_state.py:959`. A damaged file goes to the recovery path at `xavani_cli/session_recovery.py:1648`. That path copies the source and never edits it in place.

Encryption is absent. No state module names a cipher. The only at-rest control is the file mode at `xavani_state.py:362`. Integrity is a hash check, not secrecy. The open path runs a quick check at `xavani_state_integrity.py:141`. Anyone who copies the file reads the full transcript. That answer is no.

## 7. Telemetry and cost

Token counters are written per call. The update at `xavani_state.py:805` accepts six counters. Cost fields land in the same statement at `xavani_state.py:867`. Billing identity is stored per row at `xavani_state.py:854`. Nothing in this path leaves the machine. The file is local at `xavani_state.py:50`. Cost stays auditable offline. A per-model split waits for the table at `xavani_state_common.py:509`. That table has no writer.

## 8. Failure handling

Writes retry on contention. The loop at `xavani_state.py:430` allows 15 tries (`xavani_state.py:344`). The sleep is random between 20 and 150 ms (`xavani_state.py:345`). A damaged file is caught before schema work at `xavani_state.py:389`. A replaced file has a guard class at `xavani_state.py:3783`. Its classifier runs at `xavani_state.py:3699`. No raise site names it in this tree. A recovery run copies the source first and writes to a new path at `xavani_cli/session_recovery.py:1648`. It refuses to overwrite an existing output at `xavani_cli/session_recovery.py:143`.

One defect sits in the verifier. It compares the recovered version to the imported constant at `xavani_cli/session_recovery.py:1256`. The destination is opened through the live store at `xavani_cli/session_recovery.py:1716`. That store stamps 11 (`xavani_state.py:52`). The expected value is 30. A clean recovery therefore records a version error on every run. A probe on this machine confirmed the stamp.

## 9. Desktop or CLI surface

The command is `sessions` at `xavani_cli/main.py:12367`. It exposes list, export, delete, prune, stats, rename and browse. The prune verb sits at `xavani_cli/main.py:12405` with a 90 day default at `xavani_cli/main.py:12409`. The desktop surface reads the same rows at `tui_gateway/server.py:2291`. Open sessions are tracked in a separate registry file under the runtime directory (`xavani_cli/active_sessions.py:209`). Cold start cost is not measured in this study.

## 10. Licence and transplant decisions

The tree is MIT at `LICENSE:1`. The state module carries the same header at `xavani_state.py:4`. We keep the write path, the reconciler at `xavani_state.py:545` and the lease registry at `xavani_cli/active_sessions.py:566`. We rewrite the version story and the recovery verifier. The two schemas are the main transplant cost. A reader must hold 11 and 30 in mind at once.

## 11. Five things worth taking

1. Declarative column reconcile at `xavani_state.py:545`. A new column is one edit to the block. Startup adds it at `xavani_state.py:578`. There is no migration file and no ordering bug.
2. Fail-closed liveness at `xavani_cli/active_sessions.py:451`. The probe feeds a refusal at `xavani_cli/active_sessions.py:453`. Two writers cannot share one session.
3. Journal fallback at `xavani_state.py:176`. A network home keeps working at lower concurrency. The warning fires once per process.
4. Resume redirect at `xavani_state.py:1871`. A compressed session resumes at the child that holds text. The user sees a note, not an empty chat.
5. Jittered retry at `xavani_state.py:453`. A random sleep breaks the lock convoy at `xavani_state.py:457`.

## 12. Five things we refuse

1. We cut the split between `xavani_state.py:52` and `xavani_state_common.py:357`. One store reports 11 and the other expects 30. The risk is a migration gate we must write first.
2. We cut the verifier that cannot pass at `xavani_cli/session_recovery.py:1256`. Every recovery reports an unhealthy result today. The risk is a quiet acceptance of a broken path until a test lands.
3. We cut the dead target block at `xavani_state_common.py:409`. No module executes it. The risk is losing a good design note. The design therefore moves to a plan file first.
4. We cut the display filter with no column at `xavani_cli/cli_agent_setup_mixin.py:806`. The read targets a field the store never keeps (`xavani_state.py:242`). The risk is hidden rows reappearing in the transcript.
5. We cut file modes as the whole privacy story at `xavani_state.py:362`. A copied file is readable in full. The risk is key management and a recovery path that must survive a lost key.
