# Copyright (c) 2025-2026 Enternovate.
# MIT License -- See LICENSE file for full terms.
# Built by Enternovate -- Open source. Private. Local.

"""Block an outgoing prompt that holds a live secret.

The guard reads secret values from the environment and from a supplied
key store. It looks for each value in the text before the request
leaves the process. A hit raises :class:`SecretLeak`, and the raised
message carries the text with the value masked.

A value shorter than ``min_length`` is not matched. A short value
matches too much text and blocks an innocent prompt.
"""

from __future__ import annotations

import os
from collections.abc import Mapping

__all__ = [
    "DEFAULT_MIN_LENGTH",
    "MASK",
    "PromptGuard",
    "SECRET_NAME_SUFFIXES",
    "SecretLeak",
    "known_secrets",
]

# Placeholder that replaces one live secret in a message.
MASK = "[REDACTED]"

# An environment name with one of these endings names a secret.
SECRET_NAME_SUFFIXES = ("_API_KEY", "_TOKEN", "_SECRET", "_PASSWORD")

# Shortest value the guard will match.
DEFAULT_MIN_LENGTH = 8


class SecretLeak(Exception):
    """Raised when outgoing text holds a live secret."""

    def __init__(self, key_name: str, text: str = MASK) -> None:
        """Store the key name and the text with the value masked."""
        self.key_name = key_name
        self.text = text
        super().__init__(f"Blocked secret from {key_name} in message: {text}")


def _is_secret_name(name: str) -> bool:
    """Return True when an environment name looks like a secret."""
    return name.upper().endswith(SECRET_NAME_SUFFIXES)


def _usable(name: object, value: object) -> bool:
    """Return True when a pair can be matched with safety."""
    return isinstance(name, str) and isinstance(value, str) and bool(value.strip())


def known_secrets(
    environ: Mapping[str, str] | None = None,
    key_store: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Return key name to secret value pairs.

    The environment gives names that end in ``_API_KEY``, ``_TOKEN``,
    ``_SECRET`` or ``_PASSWORD``. The key store adds its own pairs and
    wins on a name clash.
    """
    source = os.environ if environ is None else environ
    found: dict[str, str] = {}
    for name in sorted(source, key=str):
        value = source[name]
        if not _usable(name, value) or not _is_secret_name(name):
            continue
        found[name] = value
    for name, value in (key_store or {}).items():
        if _usable(name, value):
            found[name] = value
    return found


class PromptGuard:
    """Find and block a live secret in outgoing text."""

    def __init__(
        self,
        secrets: Mapping[str, str] | None = None,
        min_length: int = DEFAULT_MIN_LENGTH,
    ) -> None:
        """Keep the usable secrets, longest value first.

        ``secrets`` defaults to :func:`known_secrets` with no arguments,
        which reads the live environment.
        """
        if min_length < 1:
            raise ValueError("min_length must be at least 1.")
        self.min_length = min_length
        pairs = known_secrets() if secrets is None else secrets
        kept = {
            name: value
            for name, value in pairs.items()
            if _usable(name, value) and len(value) >= min_length
        }
        self._secrets = dict(
            sorted(kept.items(), key=lambda item: len(item[1]), reverse=True)
        )

    def find(self, text: str) -> str | None:
        """Return the key name of the first leaked secret, or None."""
        if not isinstance(text, str) or not text:
            return None
        for name, value in self._secrets.items():
            if value in text:
                return name
        return None

    def redact(self, text: str) -> str:
        """Replace every known secret value in the text."""
        if not isinstance(text, str) or not text:
            return text
        out = text
        for value in self._secrets.values():
            if value in out:
                out = out.replace(value, MASK)
        return out

    def check(self, text: str) -> str:
        """Return the text, or raise SecretLeak when a value is present.

        The raised message holds the text with the value masked. The
        raw value never reaches the exception.
        """
        name = self.find(text)
        if name is None:
            return text
        raise SecretLeak(name, self.redact(text))
