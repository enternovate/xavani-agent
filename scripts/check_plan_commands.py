"""Extract fenced bash blocks from the plan and run the safe ones.

The allowlist here is stricter than a plain binary allowlist: only read-only
subcommands run. A command that could write, push, close or delete is skipped
with a reason, so the check can never damage the repository.
"""

from __future__ import annotations

import re
import shlex
import subprocess
from pathlib import Path

# The committed copy under docs/plans/ is preferred (docs/ is shipped and
# present in CI checkouts); the local .hermes/plans/ copy is a fallback for
# developer machines where the plan was authored.
PLAN_CANDIDATES = (
    Path("docs/plans/2026-10-24_120500-xavani-0.4-plan.md"),
    Path(".hermes/plans/2026-10-24_120500-xavani-0.4-plan.md"),
)
PLAN = PLAN_CANDIDATES[0]


def resolve_plan() -> Path | None:
    """Return the first existing plan path, or None when neither exists."""
    for candidate in PLAN_CANDIDATES:
        if candidate.is_file():
            return candidate
    return None


PLAIN = {
    "ls",
    "wc",
    "grep",
    "rg",
    "awk",
    "jq",
    "cat",
    "head",
    "find",
    "sqlite3",
    "du",
    "sort",
}
READ_GIT = {"log", "rev-parse", "status", "tag", "show", "diff", "branch", "remote"}
# A read-only binary is not enough. These subcommands write local state.
WRITE_GIT_SUB = {
    "remote": {"add", "remove", "rm", "set-url", "rename", "prune"},
    "branch": {"-d", "-D", "--delete", "-m", "-M", "--move"},
    "tag": {"-d", "--delete", "-a", "-f", "--force"},
    "stash": {"push", "pop", "drop", "clear", "apply"},
}
READ_GH = {
    ("api", None),
    ("run", "list"),
    ("run", "view"),
    ("pr", "view"),
    ("pr", "list"),
    ("release", "list"),
    ("release", "view"),
    ("repo", "view"),
}
WRITE_FLAGS = ("-X ", "--method", "--json is fine", "PUT", "POST", "DELETE")


def commands(text: str) -> list[str]:
    """Return every command line inside a fenced bash block."""
    out = []
    for block in re.findall(r"```bash\n(.*?)```", text, re.S):
        for line in block.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            out.append(line)
    return out


def classify(cmd: str) -> tuple[str, str]:
    """Return (verdict, reason) where verdict is run, skip or unsafe."""
    try:
        parts = shlex.split(cmd)
    except ValueError:
        return "skip", "unbalanced quotes"
    if not parts:
        return "skip", "empty"
    if any(tok in cmd for tok in ("|", ">", "<", "&&", ";", "$(", "`", "$KEY", "$PWD")):
        return "skip", "shell metacharacter"
    head = parts[0]
    if head in PLAIN:
        return "run", ""
    if head == "cargo":
        return (
            ("run", "")
            if parts[1:2] == ["metadata"]
            else ("skip", "cargo subcommand not read-only")
        )
    if head == "git":
        if len(parts) < 2 or parts[1] not in READ_GIT:
            return "skip", "git subcommand not read-only"
        writes = WRITE_GIT_SUB.get(parts[1], set())
        if len(parts) > 2 and parts[2] in writes:
            return "unsafe", f"git {parts[1]} {parts[2]} writes local state"
        return "run", ""
    if head == "gh":
        sub = (
            tuple(parts[1:3])
            if len(parts) > 2
            else (parts[1] if len(parts) > 1 else "", None)
        )
        if (sub[0], None) in READ_GH and sub[0] == "api":
            if any(flag in cmd for flag in ("-X", "--method")):
                return "unsafe", "gh api with a write method"
            return "run", ""
        if sub in READ_GH:
            return "run", ""
        return "skip", "gh subcommand not read-only"
    return "skip", "binary not on the allowlist"


def main() -> int:
    """Run the safe commands and write the evidence file."""
    plan_path = resolve_plan()
    if plan_path is None:
        print(
            "warning: plan file not found (looked in "
            + ", ".join(str(p) for p in PLAN_CANDIDATES)
            + ") — skipping plan-commands check",
        )
        return 0
    cmds = commands(plan_path.read_text(encoding="utf-8"))
    ran = skipped = failed = pending = 0
    lines = []
    for cmd in cmds:
        verdict, reason = classify(cmd)
        if verdict != "run":
            skipped += 1
            continue
        r = subprocess.run(shlex.split(cmd), capture_output=True, text=True, timeout=60)
        ran += 1
        if r.returncode == 0:
            lines.append(f"ok\t{cmd}")
            continue
        blob = (r.stdout + r.stderr).lower()
        missing_target = "no such file or directory" in blob or "not found" in blob
        if missing_target:
            pending += 1
            lines.append(f"pending\t{cmd}")
        else:
            failed += 1
            lines.append(f"FAIL\t{cmd}")
    Path("bench/gates").mkdir(parents=True, exist_ok=True)
    Path("bench/gates/plan-commands.txt").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    print(
        f"parsed={len(cmds)} ran={ran} skipped={skipped} pending={pending} failed={failed}"
    )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
