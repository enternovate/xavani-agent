# Program status, Xavani 0.4

Plan: `.hermes/plans/2026-10-24_120500-xavani-0.4-plan.md`
Started: 2026-10-24

## Gate board

| Gate | Parts | State | Evidence |
| --- | --- | --- | --- |
| G0 | Part 0 | **CLOSED** 2026-10-26 | `bench/gates/g0.txt`: toolchain 0, 11 studies, 60 rules, 60 gap rows |
| G1 | Part 1 | **CLOSED** 2026-10-26 | `bench/gates/g1.txt`: 90 privacy tests against a target of 27 |
| G2 | Parts 2, 3, 5 | **CLOSED** 2026-10-26 | `bench/gates/g2.txt`: 229 skill tests, 3 pinned MCP entries, index 1959 of 2000 tokens |
| G3 | Part 4 | **CLOSED** 2026-10-26 | `bench/gates/g3.txt`: 10 graph tests, clippy and format clean, 245 tasks imported |
| G4 | Part 6 | **CLOSED** 2026-10-26 | `bench/gates/g4.txt`: 229 skill tests, Rust parity over 200 cases |
| G4B | Part 6.5 | blocked, needs bench budget | |
| G5 | Part 7 | open | |
| G6 | Part 8 | open | |
| G7 | Part 9 | open | |
| G8 | Part 10 | open | |
| G9 | Parts 11, 12 | open | |
| G10 | Parts 13, 15 | open | |
| G11 | Parts 14, 16 | open | |
| G12 | Parts 17, 18 | open | |
| G13 | Parts 19, 20 | open | |
| G14 | Parts 21, 22 | open | |

## Measured start state, 2026-10-24

| Fact | Value | Command |
| --- | --- | --- |
| Branch | `release/0.3.1-closure` | `git branch --show-current` |
| Head | `437ba996` | `git log --oneline -1` |
| Commits, all refs | 1316 | `git rev-list --all --count` |
| Untracked or ignored paths | 295 | `git status --porcelain --ignored=matching \| wc -l` |
| Skills in index | 112 | `iter_skill_index_files('skills','SKILL.md')` |
| Skills suite | 213 passed | `pytest tests/skills -q` |
| Free disk | 5.8 GiB | `df -h /System/Volumes/Data` |
| `hyperfine` | installed 2.0.0 | `command -v hyperfine` |

## Measured progress, 2026-10-24

| Task | Result | Command |
| --- | --- | --- |
| T1 toolchain | 12 tools ok, `fail=0` | `bash scripts/check_toolchain.sh` |
| 0.1 basis register | B1 to B14 present | `grep -c '^| B' research/basis.md` |
| 0.2 study paths | `rows=11 missing=0` | `python3 scripts/check_study_paths.py` |
| 0.3 licence register | 155 packages, 7 review, LGPLv3 present | `python3 scripts/dependency_licences.py` |
| 0.5 studies | **11 of 11 clean**, 801 citations | `python3 scripts/check_dossiers.py research/dossiers` |
| 0.6 rules | 60 rules, 25 hold and 35 gap | `grep -c '^[0-9]\+\.' research/harness-rules.md` |
| 0.7 gap map | 60 rows, every task id exists in the plan | `awk 'NR>2 && NF' research/gap-map.md \| wc -l` |
| 0.8 decisions | 26 entries | `grep -c '^## ' research/decisions.md` |
| 0.9 desktop study | 10 decisions, every path exists | `grep -c '^| [0-9]' research/desktop-study.md` |
| 0.11 own timeline | 5 dated rows | `python3 scripts/mine_own_history.py` |
| 0.12 plan commands | `ran=14 pending=5 failed=0` | `python3 scripts/check_plan_commands.py` |
| 0.13 restoration queue | 2 tasks from 5 rows | `grep -c 'must restore' research/history/coverage.md` |
| H1.1 commits | 1316 rows, 0 malformed | `wc -l research/history/all-commits.tsv` |
| H1.2 removals | 58 commits | `wc -l research/history/removals.tsv` |
| H1.3 removed symbols | 527 rows | `wc -l research/history/removed-symbols.tsv` |
| H1.4 classification | 513 rows: 146 kept, 362 dropped, 5 restore | `awk -F'\t' 'NF<4' research/history/coverage.md \| wc -l` |
| A1 exposure | public, 1 fork, 27 open PRs | `gh api repos/enternovate/xavani-agent` |
| A3 provenance | 40 source dirs, 3 generated | `research/provenance.md` |
| B1 file inventory | 141 paths, every one with a verdict | `python3 scripts/local_files_inventory.py` |
| Defect register | 18 verified, 12 high, 2 rejected | `grep -c '^| D[0-9]' research/defect-register.md` |
| Voice suite | **215 passed** | `pytest tests/skills -q` |
| Scripts suite | **106 passed** | `pytest tests/scripts -q` |
| Brand gate | 118 hits, 0 in 0.4 files | `python3 scripts/check_brand.py --scope shipped` |

## Incident, 2026-10-24

The subagent provider returned HTTP 402 for six tasks in one batch. No work was
lost: every finished edit was on disk and every partial edit was verified before
it was kept. The owner restored the balance and the queue resumed. Lesson: a
subagent writes to disk as it goes, so an interrupted run leaves reviewable work
and not a blank page.

## Known debt

| Item | Count | Owner task |
| --- | --- | --- |
| Plan prose style findings, long sentences and semicolons | 62 | P5V.T7 |
| Brand hits in bundled skill and site pages | 118 | P9.T6 |
| Packages with no licence metadata | 6 | CMP4 |
| Files in `agent/` with no MIT header | 8 | CMP4 |
| An Apache-2.0 skill pack that carries its own notice | 1 | A6, owner decision |

## Blockers that need the owner

1. **Private repository push.** Task A4 creates `enternovate/xavani-agent-private`
 and pushes the root commit. Task A5 closes the public line. Both need an
 explicit go. Nothing pushes before that.
2. **Bench spend.** The policy lab caps at $150 and the effort gate needs paid
 runs. Part 6.5 does not start without an approved budget and model ids.
3. **Disk.** 3.7 GiB free. The Rust workspace with `lto=fat` needs several GiB
 for `target/`. Free space or move the target directory before G5.
4. **Licence notices against a clean brand tree.** `research/dependency-licences.md`
 shows 7 packages needing review, and `edge-tts` carries LGPLv3. Separately,
 any code derived from an MIT source must keep that notice while the code stays.
 The only route to a tree with zero outside names is to rewrite or remove the
 derived code. That is a scope decision for the owner, and A6 records it.

## Corpus decision, 2026-10-24

The owner directed that the build stand on its own. The external corpus left the
repository. Part 0 now studies our own 11 subsystems, the design targets live in
`research/basis.md` as numbered rows with no product names, and
`scripts/check_brand.py` fails the build on any outside name in shipped scope.
The private research log stays outside the tree as reference only.

## Decisions taken without the owner, recorded for review

| # | Question | Default taken | Why |
| --- | --- | --- | --- |
| D1 | Model ids for the efforts gate | Pending owner | Needs a key and a budget |
| D2 | The desktop study source | Our own `ui-tui/` and Part 8 | Disk limit. The build is ours. |
| D3 | Skill authorship | We author the core pack, `author: Enternovate` | The build is ours |
| D4 | Does the Python tool host survive 0.4 | Yes, behind the JSON-RPC bridge | Plan architecture section |
| D5 | `xv` replaces `xavani` at 0.4.0 | Yes, `xavani` stays as `xavani-legacy` | Plan task P9.T2 |

## Next task

G0. The corpus, the pins, the licences and the dossiers.