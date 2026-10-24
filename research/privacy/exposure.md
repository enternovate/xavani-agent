# Exposure record

Measured 2026-10-24 with `gh api repos/enternovate/xavani-agent`.

## State

| Fact | Value | Source |
| --- | --- | --- |
| Visibility | public | `research/privacy/repo-state.json` |
| Created | 2026-05-19T12:33:08Z | `research/privacy/repo-state.json` |
| Stars | 2 | `research/privacy/repo-state.json` |
| Forks | 1 | `research/privacy/repo-state.json` |
| Size on disk at the host | 40579 KB | `research/privacy/repo-state.json` |
| Commits, all refs | 1316 | `git rev-list --all --count` |
| Open pull requests | 27, of which 25 are dependency bumps | `gh pr list --state open --limit 100` |

## The fork

One fork exists. Its record is in `research/privacy/forks.json`. It was created
on 2026-10-22 and last pushed on 2026-10-22. That fork holds a copy of the tree
and the history at that date.

## What this means

The repository has been public since 2026-05-19. Every one of the 1,316 commits
is readable by anyone. A fork of the full tree exists outside our control.

Prior clones cannot be recalled. No action in this program can remove a copy that
already exists on another host. The plan therefore claims no retraction and does
not describe the move to a private line as one.

The private 0.4 line starts from a new root commit. That commit carries the
working tree and not the old graph, so the new line never points at a public
issue, a public pull request or a contributor address.

## What is not exposed

- No secret is in the tree by design. Task A2 audits the history to confirm it.
- No telemetry endpoint exists in the product. Task A2.2 proves it with a test.
- No user data leaves the machine. Task A2.3 enforces it with an allowlist.

## Open pull requests at the start of the program

27 pull requests are open. 25 are dependency bumps from the automation account.
2 are ours: the closure wave and the reliability wave.

Task A5 expects `gh pr list --state open | wc -l` to print `0` before the public
line stops. That means closing 27 pull requests, not 1. The dependency bumps can
close as superseded because the private line takes a fresh tree. The two owned
pull requests need a decision each, and the closure wave is the one that carries
the 0.3.1 work.
