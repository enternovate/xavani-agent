"""Prove the secret scanner still catches a planted credential.

A scanner that passes because its allowlist is blind is worse than no scanner.
This test plants a fake key outside the tree, scans it, and requires a hit.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

FAKE = """aws_access_key_id = AKIAZ7Q2XK4M9PLR3TWV
aws_secret_access_key = 8fJ2mQx7LpR4vN1cY6bT9wK3sD5gH0aE2uI8oP4
github_token = ghp_9fK2mQ7xLp4vN1cY6bT9wK3sD5gH0aE2uI8o
"""


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="gitleaks is not installed")
def test_a_planted_key_is_detected(tmp_path):
    leak = tmp_path / "leak.txt"
    leak.write_text(FAKE)
    result = subprocess.run(
        ["gitleaks", "detect", "--source", str(leak), "--no-git", "--no-banner", "--redact"],
        capture_output=True, text=True,
    )
    assert "leaks found" in (result.stdout + result.stderr), result.stdout + result.stderr
    assert "no leaks found" not in (result.stdout + result.stderr)
