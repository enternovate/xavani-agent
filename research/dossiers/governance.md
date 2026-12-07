# Governance and continuous integration

Measured at commit b296f402 on 26 October 2026. Each count sits beside the command that produced it.

## 1. Loop

A change enters as a pull request and meets fifteen workflows. The test workflow listens on push and on pull request (`.github/workflows/tests.yml:10`). It ignores markdown and documentation paths (`.github/workflows/tests.yml:6`). A merge to main repeats that suite. A tag push starts the publish path (`.github/workflows/upload_to_pypi.yml:6`).

The brief names 21 workflows (`research/README.md:39`). The measured tree holds 22. `git ls-tree --name-only HEAD .github/workflows/ | wc -l` prints 22. Fifteen files watch a pull request. `git grep -l '^  pull_request:' HEAD -- .github/workflows | wc -l` prints 15.

No workflow blocks a merge. The ruleset for main enforces three rules. `gh api repos/:owner/:repo/rulesets/16698232 --jq '.rules | length'` prints 3. It requires linear history. It forbids deletion and force pushes. It lists no required status check. The classic protection endpoint returns 404 "Branch not protected". The ruleset endpoint returns the three rules. Review discipline carries the blocking duty today.

That gap has a cost. A comment in the lint workflow promises a required-check gate (`.github/workflows/lint.yml:187`). The repository does not carry one.

## 2. Context management

Path filters decide what each workflow reads. Two workflows exclude documentation and markdown (`.github/workflows/tests.yml:6`, `.github/workflows/lint.yml:14`). `git grep -l 'docs/\*\*' HEAD -- .github/workflows | wc -l` prints 2.

A documentation-only pull request still reaches the history check and the reproducible build. It also reaches the publish-target guard, the performance gate and the security scans. It reaches no test run. That is a serious gap. A docs change can go stale and no job checks it.

One test checks that paths named in the docs index exist (`tests/docs/test_docs_index.py:20`). It runs in the advisory suite. A docs-only pull request skips that suite.

Permissions are narrow by default. Every workflow asks for read access (`.github/workflows/security.yml:23`). The supply chain job asks for write access on pull requests so it can comment (`.github/workflows/supply-chain-audit.yml:17`). Two workflows cancel superseded runs (`.github/workflows/lint.yml:31`, `.github/workflows/tests.yml:21`).

## 3. Prompt and caching

The stable prefix is the action set. Pinning decides how stable it is. The workflows carry 115 action lines. `grep -rh "uses:" .github/workflows | wc -l` prints 115. Ninety-two pin a full commit hash. `grep -rhE "uses: [^ ]+@[0-9a-f]{40}" .github/workflows | wc -l` prints 92. Seventeen pin a version tag. `grep -rhE "uses: [^ ]+@v[0-9]" .github/workflows | wc -l` prints 17. The rest name a local action.

Mixed pinning sits in neighbouring workflows. The test job pins checkout by hash (`.github/workflows/tests.yml:32`). The eval gate takes a moving tag (`.github/workflows/eval-gate.yml:33`). The docs build caches its site packages (`.github/workflows/docs-site-checks.yml:25`). Cache keys follow the lockfile beside the site.

## 4. Tool surface

The surface has 22 files and 23 timeout declarations. `grep -rh "timeout-minutes:" .github/workflows | wc -l` prints 23. Fifteen files run on a pull request. Five run on a schedule. `git grep -l '^  schedule:' HEAD -- .github/workflows | wc -l` prints 5. Three run on a release. `git grep -l '^  release:' HEAD -- .github/workflows | wc -l` prints 3.

The gates call a small command set. Lint runs a rule set with no exit override (`.github/workflows/lint.yml:169`). The lock gate runs a resolver check (`.github/workflows/uv-lockfile-check.yml:89`). The performance gate measures startup against a five second ceiling (`.github/workflows/perf-regression.yml:59`). The edit gate runs three modes and fails on a shortfall (`.github/workflows/edit-benchmark.yml:24`). The image gate builds and smoke tests one platform (`.github/workflows/docker-publish.yml:70`).

The shape is repetitive on purpose. Each gate owns one command and one failure line.

One workflow listens only for a release and a manual run (`.github/workflows/homebrew-refresh.yml:8`). No workflow is release only.

Six checker scripts have no workflow caller. A loop over the checker names and the tracked workflow tree prints them:

```bash
for f in scripts/check_*.py scripts/check-windows-footguns.py scripts/verify_citations.py; do b=$(basename "$f"); git grep -q "$b" HEAD -- .github/workflows || echo "$f"; done
```

The six are `scripts/check_brand.py`, `scripts/check_dossiers.py`, `scripts/check_plan_commands.py`, `scripts/check_product_boundary.py`, `scripts/check_study_paths.py` and `scripts/verify_citations.py`.

## 5. Planning and subagents

Five workflows run on a schedule (`git grep -l '^  schedule:' HEAD -- .github/workflows | wc -l` prints 5). The nightly run starts at 02:00 (`.github/workflows/nightly.yml:6`). The index rebuild runs at 06:00 and 18:00 (`.github/workflows/skills-index.yml:6`). The freshness check runs every four hours (`.github/workflows/skills-index-freshness.yml:6`). It reports and does not block. Security scans weekly (`.github/workflows/security.yml:20`). The dependency scan follows on Monday (`.github/workflows/osv-scanner.yml:47`).

Delegation takes several forms. The nightly job promotes a channel after a green suite (`.github/workflows/nightly.yml:106`). The freshness job opens one issue and stops (`.github/workflows/skills-index-freshness.yml:41`). A bot answers a comment on a pull request (`.github/workflows/nix-lockfile-fix.yml:17`). One workflow calls a shared reusable definition (`.github/workflows/osv-scanner.yml:59`).

## 6. State and sessions

The repository keeps state in a few places. The lockfile is the dependency truth and a gate compares it to the manifest (`.github/workflows/uv-lockfile-check.yml:89`). A benchmark baseline is committed (`scripts/benchmark-baseline.json`). The published skill index is an artifact (`.github/workflows/skills-index.yml:39`). A release tag marks a shipped version (`.github/workflows/upload_to_pypi.yml:37`).

Retention is short. The nightly summary expires in seven days (`.github/workflows/nightly.yml:89`). The index artifact also expires in seven days (`.github/workflows/skills-index.yml:44`).

Version lockstep is real but narrow. The blocking job compares the project version, the registry manifest and the package pin (`.github/workflows/tests.yml:224`). That covers one manifest pair. No gate compares the changelog or the documentation version.

## 7. Telemetry and cost

Runner minutes are the main cost. The full suite gets 90 minutes (`.github/workflows/tests.yml:29`). The core gate gets 10 (`.github/workflows/tests.yml:190`). Cancellation keeps stale runs from burning time (`.github/workflows/tests.yml:21`). The timeout count above is the only visible budget.

Egress is narrow. Workflows ask for read access (`.github/workflows/security.yml:23`). Tests blank the provider keys (`.github/workflows/tests.yml:72`). Logs, artifacts and scan results still leave the machine. Artifacts expire in seven days (`.github/workflows/nightly.yml:89`).

## 8. Failure handling

Fifteen steps opt out of failure. `git grep 'continue-on-error: true' HEAD -- .github/workflows | wc -l` prints 15. They sit in eight files. `git grep -c 'continue-on-error: true' HEAD -- .github/workflows | wc -l` prints 8. The full suite is advisory (`.github/workflows/tests.yml:62`). Every security job is advisory (`.github/workflows/security.yml:36`). The dependency scan passes on a known vulnerability (`.github/workflows/osv-scanner.yml:67`). One arm build tolerates a fourth failure (`.github/workflows/docker-publish.yml:170`).

Two workflows sit red. The formula refresh listens for a release (`.github/workflows/homebrew-refresh.yml:8`). Its last run failed on 23 August. The publish run failed on 21 August. Both stay red. No rerun follows.

The command for each row is `gh run list --workflow=<file> --limit 1`.

| Workflow | Trigger | Last run | Check fails the job | Merge block |
| --- | --- | --- | --- | --- |
| contributor-check.yml | pull_request | success | yes | no |
| deploy-site.yml | release, push | success | yes | no |
| docker-publish.yml | push, pull_request, release | success | yes | no |
| docs-site-checks.yml | pull_request | success | yes | no |
| edit-benchmark.yml | pull_request, push | success | yes | no |
| eval-gate.yml | pull_request | success | yes | no |
| history-check.yml | pull_request | success | yes | no |
| homebrew-refresh.yml | release | failure | yes | no |
| lint.yml | push, pull_request | success | yes | no |
| nightly.yml | schedule | cancelled | no | no |
| nix-lockfile-fix.yml | push, comment | success | yes | no |
| nix.yml | push, pull_request | success | yes | no |
| no-public-publish.yml | pull_request, push | not on default branch | yes | no |
| osv-scanner.yml | pull_request, push, schedule | success | no | no |
| perf-regression.yml | pull_request, push | success | yes | no |
| security.yml | push, pull_request, schedule | success | no | no |
| skills-index-freshness.yml | schedule | success | yes | no |
| skills-index.yml | schedule, push | success | yes | no |
| supply-chain-audit.yml | pull_request | success | yes | no |
| tests.yml | push, pull_request | cancelled | yes | no |
| upload_to_pypi.yml | tag push, manual | failure | yes | no |
| uv-lockfile-check.yml | push, pull_request | success | yes | no |

Three workflows have no check that fails their job. Four workflows ended their last run without a pass. Two failed and two were cancelled. Cancellation hides the test result on the two largest suites.

## 9. Desktop or CLI surface

The local surface is the commit hook set. It carries 13 hooks. `grep -c '      - id:' .pre-commit-config.yaml` prints 13. Hygiene hooks trim whitespace and reject large files (`.pre-commit-config.yaml:16`). A local hook keeps model calls out of detection paths (`.pre-commit-config.yaml:40`). A scrub hook greps staged files against a denylist (`.pre-commit-config.yaml:51`). A lockfile guard blocks a staged lockfile (`.pre-commit-config.yaml:58`).

The shell gate names its tool list and fails when one is missing (`scripts/check_toolchain.sh`). No workflow calls it. `git grep -l "check_toolchain" HEAD -- .github/workflows` returns no match.

Cold start is not a useful figure here. Each hook adds one process. The remote path adds a queue.

## 10. Licence and transplant decisions

The project licence is MIT (`pyproject.toml:12`). Our scanners carry the same header (`scripts/check_product_boundary.py:2`). Third-party notices sit in one register (`THIRD_PARTY_NOTICES.md:1`). The dependency register classifies each licence against an allow list (`scripts/dependency_licences.py:9`).

Transplant choices follow the evidence. We keep the path filters, the pinned actions and the version sync. We rewrite the advisory gates into required checks. We keep the scanner scripts and we wire them into one job.

The scanner family is reusable. Each one prints a clear failure and exits non zero. A gate that cannot fail is a report.

One check lives as a test rather than a workflow. The dossier voice gate runs in the advisory suite (`tests/research/test_dossiers_voice.py:8`).

## 11. Five things worth taking

1. Version lockstep inside a blocking job (`.github/workflows/tests.yml:224`).
2. A lint rule that fails the build (`.github/workflows/lint.yml:169`).
3. A startup ceiling of five seconds (`.github/workflows/perf-regression.yml:59`).
4. A history guard against an orphan branch (`.github/workflows/history-check.yml:33`).
5. One issue per stale index (`.github/workflows/skills-index-freshness.yml:41`).

## 12. Five things we refuse

1. An advisory full suite (`.github/workflows/tests.yml:62`). Reason: a red run cannot stop a merge. Risk: a real regression lands and the gate looks green.
2. Security jobs that cannot fail (`.github/workflows/security.yml:36`). Reason: every step opts out. Risk: the report gives false assurance.
3. A gate named in a comment but absent from the ruleset (`.github/workflows/lint.yml:187`). Reason: no required check exists. Risk: reviewers trust a promise the forge does not keep.
4. Documentation excluded from tests and lint (`.github/workflows/tests.yml:6`). Reason: docs rot without a check. Risk: the index drifts from the tree.
5. Mixed action pinning (`.github/workflows/eval-gate.yml:33`). Reason: a tag can move. Risk: an upstream change enters without review.
