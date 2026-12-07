# Copyright (c) 2025-2026 Enternovate.
# MIT License -- See LICENSE file for full terms.
# Built by Enternovate -- Open source. Private. Local.

"""Redaction for logs and transcripts.

This module wraps :func:`agent.redact.redact_sensitive_text` and adds
patterns for emails, home paths, private IP addresses, and secret key
names.  The wrapper forces redaction, even when the global logging
switch is off, because log files and transcripts leave the process.

Public entry points are :func:`redact`, :func:`redact_mapping`, and
:class:`RedactionFilter`.
"""

from __future__ import annotations

import logging
import re
from typing import Any

from agent.redact import mask_secret, redact_sensitive_text

__all__ = [
    "EMAIL_PLACEHOLDER",
    "HOME_USER_PLACEHOLDER",
    "IP_PLACEHOLDER",
    "PATTERN_API_KEY",
    "PATTERN_BEARER",
    "PATTERN_EMAIL",
    "PATTERN_GHP_TOKEN",
    "PATTERN_HOME_PATH",
    "PATTERN_PRIVATE_IP",
    "PATTERN_SECRET_KEY_NAME",
    "PATTERN_SK_KEY",
    "REDACTED",
    "SECRET_KEY_NAMES",
    "SECRET_KEY_SUFFIXES",
    "RedactionFilter",
    "redact",
    "redact_mapping",
]

# Placeholders used when the whole value is removed.
REDACTED = "[REDACTED]"
EMAIL_PLACEHOLDER = "[REDACTED EMAIL]"
HOME_USER_PLACEHOLDER = "[REDACTED]"
IP_PLACEHOLDER = "[REDACTED IP]"
REDACTION_FAILED = "[REDACTION FAILED]"

# A mapping value is replaced when its key ends in one of these suffixes.
SECRET_KEY_SUFFIXES = (
    "_key",
    "_token",
    "_secret",
    "_password",
    "_passwd",
    "_session",
    "_cookie",
    "_auth",
)

# Bare names that carry one secret.  These have no suffix to match.
SECRET_KEY_NAMES = frozenset({
    "key",
    "apikey",
    "token",
    "secret",
    "password",
    "passwd",
    "authorization",
    "cookie",
    "cookies",
    "session",
    "session_id",
    "sessionid",
    "credentials",
    "credential",
})

# Private IPv4 octet.  The bound stops matches inside longer addresses.
_OCTET = r"(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)"

# Vendor key with the OpenAI style prefix.
PATTERN_SK_KEY = r"(?<![A-Za-z0-9_-])sk-[A-Za-z0-9_-]{10,}"

# GitHub personal access token, classic style.
PATTERN_GHP_TOKEN = r"(?<![A-Za-z0-9_])ghp_[A-Za-z0-9]{10,}"

# Generic API key assignment.  Quotes are kept by groups 2 and 4.
PATTERN_API_KEY = (
    r"(?i)\b(api[_-]?key)(['\"]?)(\s*[:=]\s*)"
    r"(['\"]?)([A-Za-z0-9._-]{8,})\4"
)

# Bearer token.  The word "Bearer" stays for context.
PATTERN_BEARER = r"(?i)\bBearer\s+([A-Za-z0-9._~+/=-]+)"

# Email address.
PATTERN_EMAIL = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"

# POSIX home path.  Group 1 is the root, for example "Users" or "home".
PATTERN_HOME_PATH = r"/(Users|home)/[^/\s:'\"<>]+"

# Private, loopback, and link-local IPv4 addresses.  Public IPs pass.
PATTERN_PRIVATE_IP = (
    r"(?<![\d.])(?:"
    rf"10\.{_OCTET}\.{_OCTET}\.{_OCTET}"
    rf"|172\.(?:1[6-9]|2\d|3[01])\.{_OCTET}\.{_OCTET}"
    rf"|192\.168\.{_OCTET}\.{_OCTET}"
    rf"|127\.{_OCTET}\.{_OCTET}\.{_OCTET}"
    rf"|169\.254\.{_OCTET}\.{_OCTET}"
    r")(?![\d.])"
)

# Assignment to a key that ends in a secret suffix.
# Groups are the key, key quote, separator, value quote, and value.
PATTERN_SECRET_KEY_NAME = (
    r"(?i)([A-Za-z][A-Za-z0-9_.-]*(?:_key|_token|_secret|_password))"
    r"(['\"]?)(\s*[:=]\s*)"
    r"(?:"
    r"(['\"])([^'\"]*)\4"
    r"|"
    r"([^\s'\",}]+)"
    r")"
)

_SK_KEY_RE = re.compile(PATTERN_SK_KEY)
_GHP_TOKEN_RE = re.compile(PATTERN_GHP_TOKEN)
_API_KEY_RE = re.compile(PATTERN_API_KEY)
_BEARER_RE = re.compile(PATTERN_BEARER)
_EMAIL_RE = re.compile(PATTERN_EMAIL)
_HOME_PATH_RE = re.compile(PATTERN_HOME_PATH)
_PRIVATE_IP_RE = re.compile(PATTERN_PRIVATE_IP)
_SECRET_KEY_NAME_RE = re.compile(PATTERN_SECRET_KEY_NAME)


def _mask(value: str) -> str:
    """Mask one token and keep a short prefix and suffix."""
    return mask_secret(value, head=6, tail=4, floor=18)


def _redact_with_parent(text: str) -> str:
    """Run the shared redactor and survive a pattern failure."""
    try:
        return redact_sensitive_text(text, force=True)
    except Exception:
        # A parent failure must not block the patterns below.
        return text


def _replace_api_key(match: re.Match) -> str:
    """Mask an API key and keep its name, separator, and quotes."""
    name, key_quote, sep, value_quote, value = match.group(1, 2, 3, 4, 5)
    return f"{name}{key_quote}{sep}{value_quote}{_mask(value)}{value_quote}"


def _replace_bearer(match: re.Match) -> str:
    """Mask a bearer token and keep the scheme word."""
    return f"Bearer {_mask(match.group(1))}"


def _replace_home_path(match: re.Match) -> str:
    """Remove the user name from a home path."""
    return f"/{match.group(1)}/{HOME_USER_PLACEHOLDER}"


def _replace_secret_assignment(match: re.Match) -> str:
    """Replace a secret value and keep the key and quotes."""
    name, key_quote, sep, value_quote = match.group(1, 2, 3, 4)
    if value_quote:
        return f"{name}{key_quote}{sep}{value_quote}{REDACTED}{value_quote}"
    return f"{name}{key_quote}{sep}{REDACTED}"


def redact(text: str) -> str:
    """Redact secrets and personal data from one text value.

    The shared redactor runs first.  The extra patterns in this module
    run after it.  Redaction is forced, so a global opt-out cannot
    leak secrets into a log or a transcript.

    Args:
        text: Any text.  ``None`` and empty text pass through.

    Returns:
        The redacted text.
    """
    if text is None:
        return text
    if not isinstance(text, str):
        text = str(text)
    if not text:
        return text

    out = _redact_with_parent(text)
    out = _SECRET_KEY_NAME_RE.sub(_replace_secret_assignment, out)
    out = _API_KEY_RE.sub(_replace_api_key, out)
    out = _SK_KEY_RE.sub(lambda m: _mask(m.group(0)), out)
    out = _GHP_TOKEN_RE.sub(lambda m: _mask(m.group(0)), out)
    out = _BEARER_RE.sub(_replace_bearer, out)
    out = _EMAIL_RE.sub(EMAIL_PLACEHOLDER, out)
    out = _HOME_PATH_RE.sub(_replace_home_path, out)
    out = _PRIVATE_IP_RE.sub(IP_PLACEHOLDER, out)
    return out


def _is_secret_key(key: Any) -> bool:
    """Return True when a mapping key names a secret.

    Hyphens count as underscores, so header-style names such as
    ``x-api-key`` match the ``_key`` suffix just like ``api_key``.
    """
    if not isinstance(key, str):
        return False
    lowered = key.strip().lower()
    normalized = lowered.replace("-", "_")
    return (
        lowered.endswith(SECRET_KEY_SUFFIXES)
        or normalized.endswith(SECRET_KEY_SUFFIXES)
        or lowered in SECRET_KEY_NAMES
        or normalized in SECRET_KEY_NAMES
    )


def _redact_node(node: Any, *, forced: bool) -> Any:
    """Redact one node of a nested structure."""
    if isinstance(node, dict):
        return {
            key: _redact_node(value, forced=forced or _is_secret_key(key))
            for key, value in node.items()
        }
    if isinstance(node, list):
        return [_redact_node(value, forced=forced) for value in node]
    if isinstance(node, tuple):
        return tuple(_redact_node(value, forced=forced) for value in node)
    if isinstance(node, (set, frozenset)):
        return type(node)(_redact_node(value, forced=forced) for value in node)
    if forced:
        return REDACTED
    if isinstance(node, (bytes, bytearray)):
        # Bytes must not pass through raw: pattern scrubbing is text, so
        # decode, redact, and re-encode. Undecodable bytes are replaced.
        try:
            text = bytes(node).decode("utf-8")
        except UnicodeDecodeError:
            return REDACTED
        redacted = redact(text).encode("utf-8")
        return bytearray(redacted) if isinstance(node, bytearray) else redacted
    if isinstance(node, str):
        return redact(node)
    return node


def redact_mapping(data: dict) -> dict:
    """Return a redacted copy of a nested mapping.

    A value is replaced when its key ends in a secret suffix
    (``_key``, ``_token``, ``_secret``, ``_password``, ``_passwd``,
    ``_session``, ``_cookie``, ``_auth``; hyphens count as underscores)
    or is a bare secret name such as ``password``, ``apikey``,
    ``authorization``, ``cookie``, ``session`` or ``credentials``.
    The key stays in place.  Nested dicts, lists, tuples, sets, and
    bytes values are walked.  Other string values still pass
    through :func:`redact`.

    Args:
        data: A mapping, usually parsed JSON or a log payload.

    Returns:
        A new mapping.  The input is not changed.
    """
    return _redact_node(data, forced=False)


def _redact_log_args(args: Any) -> Any:
    """Redact the argument payload of a log record."""
    return _redact_node(args, forced=False)


class RedactionFilter(logging.Filter):
    """Redact log record messages and arguments in place.

    Attach this filter to a handler or a logger before formatting::

        logger.addFilter(RedactionFilter())
    """

    def filter(self, record: logging.LogRecord) -> bool:
        """Redact one record and always keep it.

        On an unexpected error the record becomes a fixed placeholder.
        A raw message must never reach a handler after a failure.

        Args:
            record: The log record to clean.

        Returns:
            True, so the record continues to the handlers.
        """
        try:
            if isinstance(record.msg, str):
                record.msg = redact(record.msg)
            if record.args:
                record.args = _redact_log_args(record.args)
        except Exception:
            record.msg = REDACTION_FAILED
            record.args = ()
        return True
