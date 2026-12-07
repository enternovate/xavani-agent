"""The skill index must stay under the prompt cap."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "check_skill_index_cap.py"


def test_the_index_is_under_the_cap():
    result = subprocess.run([sys.executable, str(SCRIPT)], cwd=ROOT,
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "under the cap" in result.stdout


def test_every_indexed_skill_has_a_description():
    from agent.skill_utils import iter_skill_index_files
    import re

    for path in iter_skill_index_files(ROOT / "skills", "SKILL.md"):
        head = Path(path).read_text(errors="ignore")[:400]
        assert re.search(r"^name:\s*\S+", head, re.M), path
        assert re.search(r"^description:\s*\S+", head, re.M), path


def test_no_two_indexed_skills_share_a_name():
    from agent.skill_utils import iter_skill_index_files
    import collections
    import re

    seen = collections.Counter()
    for path in iter_skill_index_files(ROOT / "skills", "SKILL.md"):
        match = re.search(r"^name:\s*(\S+)", Path(path).read_text(errors="ignore")[:400], re.M)
        if match:
            seen[match.group(1)] += 1
    duplicates = {name: count for name, count in seen.items() if count > 1}
    assert not duplicates, duplicates
