# Decision log

Every major choice in 0.4 records the alternatives and the reason. A reviewer
reads this file before arguing with the architecture. A dated entry is the only
way a frozen dossier changes.

## 2026-10-24, The build stands on its own

Alternatives: keep a corpus of outside products and cite them, or study our own
system. Chosen: study our own system. The design targets survive as numbered rows
in `research/basis.md`. No product name, URL or foreign path enters the tree.
Reason: the owner directed an owned build. Attribution to a rival also invites a
comparison we do not control.

## 2026-10-24, Part 0 studies 11 of our own subsystems

Alternatives: delete Part 0, or retarget it. Chosen: retarget to 11 subsystem
studies, one per area that 0.4 rewrites. Reason: a rewrite with no study of the
current code repeats its faults.

## 2026-10-24, We author the skill pack

Alternatives: vendor 25 outside skills and a curated subset, or author our own.
Chosen: author 25 core skills with our front matter and cap the shipped index at
40. Reason: vendored skills freeze, carry foreign authorship and can name tools
we do not ship.

## 2026-10-24, We ship our own MCP servers

Alternatives: catalogue three outside servers, or ship three of ours. Chosen:
`xv-plan`, `xv-repo` and `xv-audit`. Reason: every outside server is a process we
do not control inside a privacy-first product.

## 2026-10-24, The brand gate reads an external denylist

Alternatives: keep the denylist in the repository, or hold it outside. Chosen:
outside, at `~/.xavani-private/brand-denylist.txt`. Reason: a denylist must
contain the names it forbids. Keeping it in the tree would put every name in the
tree. The gate exits 2 when the file is absent so a missing list cannot pass.

## 2026-10-24, Two brand checks, not one

Alternatives: replace the existing boundary script, or add a second check.
Chosen: keep both. `scripts/check_product_boundary.py` is the established gate and
already runs in CI. `scripts/check_brand.py` adds an external denylist and a
shipped-scope scan. Reason: replacing a working gate buys nothing and risks a
regression. The two overlap by design and both must pass.

## 2026-10-24, The plan-command check is read-only

Alternatives: run the plan snippet as written, or restrict it to read-only
commands. Chosen: read-only, with an explicit unsafe verdict. Reason: the snippet
in the plan would have executed `gh pr close 149`. A checker that can close a pull
request is a hazard, not a check.

## 2026-10-24, A pending command is not a failure

Alternatives: count every command whose target does not exist as failed, or
separate pending from broken. Chosen: three verdicts, `ok`, `pending`, `FAIL`.
Reason: at G0 most commands point at code that Part 7 has not built. A `failed=0`
that mixes the two hides a real break.

## 2026-10-24, Schedule re-based for 3 subagents per task

Alternatives: keep the 172 engineer-day basis, or apply a measured factor per
part. Chosen: a per-part factor, 1.46 overall, which gives 118 days and 14 to 17
weeks. Reason: the owner runs 3 subagents per task. A factor of 1.46 is honest:
the review pair costs time and coupled crates do not parallelise. Three parts do
not compress at all and they are named in the schedule.

## 2026-10-24, Every task keeps both reviews

Alternatives: drop the quality review on small tasks, or keep both on every task.
Chosen: keep both. Reason: the speed comes from 3 builders in flight. Removing
the reviews would trade the standard for the speed and the owner asked for both.

## 2026-10-24, The corpus stays outside the tree

Alternatives: delete the study material, or hold it outside as reference. Chosen:
hold it outside, in a private log. Reason: the knowledge is already used. The
requirement is that it never appears in the plan or the build, and an external
log satisfies that.

## 2026-10-24, MIT notices are a legal fact, not a branding choice

Alternatives: remove the notices to reach a clean tree, or keep them while the
code stays. Chosen: keep them, and reach a clean tree only by rewriting or
removing the derived code. Reason: removing a notice while the code remains is a
licence breach. The owner decides the scope in A6.

## 2026-10-24, LGPLv3 stays visible

Alternatives: ignore the licence register, or surface it. Chosen: surface it.
`edge-tts` carries LGPLv3 and 6 packages have no licence metadata. Reason: a
shipped proprietary artifact cannot carry LGPLv3 code without a review. Recorded
in `research/dependency-licences.md`.

## 2026-10-24, Rust waits for the lab

Alternatives: start the Rust workspace now, or hold it behind LAB6. Chosen: hold
it. Part 4 is the only Rust before the lab and it is tooling, not the harness.
Reason: B13 shows a Rust harness at 33.2. The language does not buy the score, so
the policy must prove +3 points first.

## 2026-10-24, The rival matrix keeps no command in the tree

Alternatives: ship the rival commands, or point at a private file. Chosen: ids in
`bench/suites/rivals.json` and commands in `~/.xavani-private/rivals.json`.
Reason: a shipped command line names its product.

## 2026-10-24, Depth-1 clones were not enough for history

Alternatives: accept a one-commit history, or unshallow without blobs. Chosen:
`git fetch --unshallow --filter=blob:none`. Reason: the commit graph is small and
the working tree is not. This kept full history for 11 trees on a full disk.

## 2026-10-24, Disk is a release risk

Alternatives: ignore 3.7 GiB free, or treat it as a gate. Chosen: treat it as a
blocker before G5. Reason: a 13-crate workspace with `lto=fat` and `codegen-units=1`
writes several GiB into `target/`. A failed link is a lost session.

## 2026-10-24, Voice runs for every provider

Alternatives: run the voice filter in the CLI, or in the provider adapter. Chosen:
in the adapter, asserted once. Reason: a per-call-site check gets skipped by the
next call site. One assertion in the adapter cannot be bypassed.

## 2026-10-24, The comma rule is a hard finding

Alternatives: warn on a comma before a conjunction, or fail. Chosen: fail, with a
serial list of three or more exempt. Reason: a warning in a corpus of 213 tests is
noise. A hard finding is a pass or a fail and nothing in between.

## 2026-10-24, No general-purpose subagent

Alternatives: one free-form subagent, or four typed ones. Chosen: four typed:
`repo-scout`, `test-runner`, `reviewer`, `migrator`. Reason: B3 and the paper
finding both say a general subagent hurts repository generation. A typed agent has
a tool subset, a step cap and a budget.

## 2026-10-24, The plan graph owns order, not the plan prose

Alternatives: track work in the markdown, or in a SQLite graph. Chosen: the graph,
with a mirror block inside the markdown. Reason: prose is for humans and a graph is
for order and evidence. The mirror keeps the file readable and the block machine
exact.

## 2026-10-24, Evidence closes a task, not a look

Alternatives: accept a task when the diff looks right, or require a command.
Chosen: a command with a stored output hash and exit code. Reason: `xv plan prove`
marks a task done only on exit 0. A task without evidence stays open.

## 2026-10-24, The public line stops

Alternatives: keep pushing to the public repository, or start a private root.
Chosen: a private root with one commit, and no further public commit. Reason: the
public graph stays readable as history and the private line carries no reference
to a public issue, pull request or contributor address. This is not a retraction
and the plan does not describe it as one.

## 2026-10-24, The voice filter skips table rows for sentence length

Alternatives: shorten every table row to 20 words, or stop treating a table row as
a sentence. Chosen: stop treating it as a sentence. Reason: a table row is
structural. The rule was flagging 29-word evidence rows that carry a number and a
source, and the fix belongs in the filter. Two tests guard it: a long table row
passes, a long prose sentence still fails. `tests/skills` moves from 213 to 215
passed, which is the G4 target.

## 2026-10-24, Five lost features and two causes

Alternatives: treat each of the five `must restore` rows as its own restoration,
or find the cause. Chosen: two tasks, RS1 and RS2. Reason: the skills hub is one
stub and the Weixin adapter is another. Five restorations would rebuild one
decision five times.

The check earned its keep twice. I suspected the `SkillSource` row was a false
positive because `OptionalSkillSource` and `WellKnownSkillSource` are alive. Then
I read `_StubSource.search` at `tools/skills_hub.py:152` and it returns an empty
list. The row was right and my suspicion was wrong.

## 2026-10-24, The close of G0 is a file count

Alternatives: accept G0 on a review, or on counts. Chosen: counts. 11 studies, 60
rules, 60 gap rows, 20 decisions. Reason: a count is a command and a review is an
opinion.