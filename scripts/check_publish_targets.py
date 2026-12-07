"""Fail when a workflow can publish outside the private repository.

A workflow may build anywhere. A workflow may publish only when the repository is
the private one, or when the push target is an environment secret.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

WORKFLOWS = Path(".github/workflows")
ALLOW = Path("research/privacy/allowlist.txt")
# A publish puts a product artifact where a user can get it.
PUBLISH = re.compile(
    r"\b(gh release create|gh api .*repos/.*/releases|twine upload|"
    r"docker push|npm publish|cargo publish|brew bump-formula-pr)\b"
)
# A branch or tag push is a write to a repository, not a release.
PUSH = re.compile(r"\bgit push\b")
COMMENT_OR_ECHO = re.compile(r"^\s*(#|echo\b|//)")
PRIVATE_HOST = "xavani-agent-private"


def allowlisted(path: Path) -> str:
    """Return the reason a workflow is allowed to publish, or an empty string."""
    if not ALLOW.is_file():
        return ""
    for line in ALLOW.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, _sep, reason = line.partition(" ")
        if path.name == name:
            return reason.strip()
    return ""


def main() -> int:
    """Scan every workflow and report a publish outside the private target."""
    findings = 0
    pushes = 0
    files = sorted(WORKFLOWS.glob("*.yml")) + sorted(WORKFLOWS.glob("*.yaml"))
    for path in files:
        text = path.read_text(errors="ignore")
        allowed = allowlisted(path)
        for number, line in enumerate(text.splitlines(), 1):
            if COMMENT_OR_ECHO.match(line):
                continue
            if PUSH.search(line):
                pushes += 1
                print(
                    f"{path}:{number}: push to a repository, not a release: {line.strip()[:80]}"
                )
            if not PUBLISH.search(line):
                continue
            if allowed:
                continue
            if PRIVATE_HOST in line or "env." in line or "secrets." in line:
                continue
            findings += 1
            print(
                f"{path}:{number}: publish without a private target: {line.strip()[:90]}"
            )
    print(
        f"{len(files)} workflows, {findings} publishes without a private target, {pushes} plain pushes"
    )
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
