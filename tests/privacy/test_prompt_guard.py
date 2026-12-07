# Copyright (c) 2025-2026 Enternovate.
# MIT License -- See LICENSE file for full terms.
# Built by Enternovate -- Open source. Private. Local.

"""Tests for xavani_privacy.prompt_guard -- live secret block.

No test reads the real environment. Each test supplies a fake environ
or an explicit secret mapping.
"""

from __future__ import annotations

import pytest

from xavani_privacy.prompt_guard import MASK, PromptGuard, SecretLeak, known_secrets

RAW_KEY = "sk-or-v1-" + "7c1f2a9b4d3e5f60"


def test_environment_secret_is_blocked() -> None:
    """A key from a fake environ raises with its own name."""
    environ = {"OPENROUTER_API_KEY": RAW_KEY, "HOME": "/tmp", "PATH": "/bin"}
    secrets = known_secrets(environ=environ)
    assert secrets == {"OPENROUTER_API_KEY": RAW_KEY}

    guard = PromptGuard(secrets=secrets)
    prompt = f"Call the model with {RAW_KEY} please."

    with pytest.raises(SecretLeak) as caught:
        guard.check(prompt)

    assert caught.value.key_name == "OPENROUTER_API_KEY"
    assert RAW_KEY not in str(caught.value)
    assert RAW_KEY not in caught.value.text
    assert MASK in caught.value.text


def test_harmless_prompt_passes_unchanged() -> None:
    """A prompt without a secret comes back as the same object value."""
    guard = PromptGuard(secrets={"OPENROUTER_API_KEY": RAW_KEY})
    prompt = "Summarise the release notes for version 0.4."

    result = guard.check(prompt)

    assert result == prompt
    assert result is prompt
    assert guard.find(prompt) is None


def test_key_store_merges_and_wins() -> None:
    """The key store adds pairs and replaces an environment clash."""
    environ = {"SOME_TOKEN": "env-value-0001", "PLAIN": "not-a-secret"}
    store = {"vault_key": "store-value-9x8y", "SOME_TOKEN": "store-value-0002"}

    secrets = known_secrets(environ=environ, key_store=store)

    assert secrets["SOME_TOKEN"] == "store-value-0002"
    assert secrets["vault_key"] == "store-value-9x8y"
    assert "PLAIN" not in secrets


def test_short_value_is_not_matched() -> None:
    """A value below min_length does not block ordinary text."""
    guard = PromptGuard(secrets={"TINY_TOKEN": "abc"}, min_length=8)

    assert guard.find("abc is a common word") is None
    assert guard.check("abc is a common word") == "abc is a common word"

    strict = PromptGuard(secrets={"TINY_TOKEN": "abc"}, min_length=3)
    with pytest.raises(SecretLeak):
        strict.check("abc is a common word")


def test_name_suffixes_are_case_insensitive() -> None:
    """Lower case and mixed case names still count as secrets."""
    environ = {"openrouter_api_key": RAW_KEY, "github_token": "gh" + "p_" + "a" * 20}
    secrets = known_secrets(environ=environ)

    assert "openrouter_api_key" in secrets
    assert "github_token" in secrets


def test_min_length_must_be_positive() -> None:
    """A zero min_length is a programming error."""
    with pytest.raises(ValueError):
        PromptGuard(secrets={}, min_length=0)
