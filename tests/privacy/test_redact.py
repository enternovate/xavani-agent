# Copyright (c) 2025-2026 Enternovate.
# MIT License -- See LICENSE file for full terms.
# Built by Enternovate -- Open source. Private. Local.

"""Tests for xavani_privacy.redact -- log and transcript redaction.

Every test asserts that the raw value is absent.  A placeholder alone
is not enough, because a leak can sit next to a placeholder.
"""

import logging
import re

import pytest

from xavani_privacy.redact import (
    EMAIL_PLACEHOLDER,
    IP_PLACEHOLDER,
    PATTERN_API_KEY,
    PATTERN_BEARER,
    PATTERN_EMAIL,
    PATTERN_GHP_TOKEN,
    PATTERN_HOME_PATH,
    PATTERN_PRIVATE_IP,
    PATTERN_SECRET_KEY_NAME,
    PATTERN_SK_KEY,
    REDACTED,
    REDACTION_FAILED,
    RedactionFilter,
    redact,
    redact_mapping,
)

PATTERNS = [
    PATTERN_API_KEY,
    PATTERN_BEARER,
    PATTERN_EMAIL,
    PATTERN_GHP_TOKEN,
    PATTERN_HOME_PATH,
    PATTERN_PRIVATE_IP,
    PATTERN_SECRET_KEY_NAME,
    PATTERN_SK_KEY,
]


class TestRedactPatterns:
    def test_sk_key_is_masked(self):
        raw = "sk-" + "a1b2c3d4e5f6g7h8"
        result = redact(f"key {raw} loaded")

        assert raw not in result
        assert raw[3:] not in result
        assert "sk-" in result
        assert "..." in result

    def test_ghp_token_is_redacted(self):
        raw = "ghp_" + "Zx9Qw8Er7Ty6Ui5Op4"
        result = redact(f"leaked {raw} today")

        assert raw not in result
        assert raw[4:] not in result
        assert "ghp_" in result
        assert "..." in result

    def test_bearer_token_is_redacted(self):
        raw = "AbCdEf0123456789GhIjKlMnOp"
        result = redact(f"header Bearer {raw} sent")

        assert raw not in result
        assert raw[:12] not in result
        assert "Bearer" in result
        assert "..." in result

    def test_email_becomes_placeholder(self):
        raw = "alice.wong@internal.example.com"
        result = redact(f"contact {raw} now")

        assert raw not in result
        assert "alice.wong" not in result
        assert EMAIL_PLACEHOLDER in result

    def test_home_path_loses_user_name(self):
        raw = "/Users/testuser/secret.txt"
        result = redact(f"read {raw} first")

        assert raw not in result
        assert "testuser" not in result
        assert "secret.txt" in result
        assert "/Users/" in result

    def test_linux_home_path_loses_user_name(self):
        raw = "/home/testuser/.ssh/id_rsa"
        result = redact(f"cat {raw}")

        assert raw not in result
        assert "testuser" not in result
        assert "/home/" in result
        assert "id_rsa" in result

    def test_private_ip_is_redacted_and_public_ip_survives(self):
        result = redact("host 192.168.1.14 dns 8.8.8.8")

        assert "192.168.1.14" not in result
        assert "8.8.8.8" in result
        assert IP_PLACEHOLDER in result

    def test_api_key_assignment_is_masked(self):
        raw = "AK9f2Lm4Qp7Rs1TuXy3Z"
        result = redact(f"apikey: {raw}")

        assert raw not in result
        assert "apikey" in result
        assert "..." in result

    def test_secret_key_name_in_text_is_replaced(self):
        raw = "hunter2value"
        result = redact(f"db_password: {raw} used")

        assert raw not in result
        assert "db_password" in result
        assert REDACTED in result

    def test_quoted_json_secret_with_spaces_is_replaced(self):
        raw = "correct horse battery staple"
        result = redact(f'{{"db_password": "{raw}", "user": "bob"}}')

        assert raw not in result
        assert "horse battery" not in result
        assert '"db_password"' in result
        assert '"user": "bob"' in result
        assert REDACTED in result

    def test_quoted_api_key_is_masked(self):
        raw = "Zy9Xw8Vu7Ts6Rq5Po4Lm3"
        result = redact(f'{{"apikey": "{raw}"}}')

        assert raw not in result
        assert '"apikey"' in result
        assert "***" in result

    def test_global_switch_off_does_not_disable_redact(self, monkeypatch):
        monkeypatch.setattr("agent.redact._REDACT_ENABLED", False)
        raw = "sk-" + "q7w8e9r0t1y2u3i4"

        result = redact(f"key {raw}")

        assert raw not in result
        assert "sk-" in result


class TestRedactMapping:
    def test_secret_keys_are_replaced_and_keys_survive(self):
        data = {
            "db_password": "hunter2value",
            "db_host": "localhost",
            "nested": {"api_token": "tok_live_9f8e7d6c", "note": "ok"},
            "items": [
                {"client_secret": "s3cr3tvalue"},
                {"user_key": "k-1234"},
            ],
        }

        result = redact_mapping(data)

        assert result["db_password"] == REDACTED
        assert "db_password" in result
        assert result["nested"]["api_token"] == REDACTED
        assert "api_token" in result["nested"]
        assert result["items"][0]["client_secret"] == REDACTED
        assert result["items"][1]["user_key"] == REDACTED
        assert "hunter2value" not in str(result)
        assert "tok_live_9f8e7d6c" not in str(result)
        assert "s3cr3tvalue" not in str(result)
        assert result["db_host"] == "localhost"
        assert result["nested"]["note"] == "ok"

    def test_authorization_cookie_session_and_hyphen_keys_are_forced(self):
        data = {
            "Authorization": "rawtokenvalue123456",
            "cookie": "session=abc123secretvalue",
            "session_id": "sess-xyz-secret-value",
            "x-api-key": "rawkeyvalue123456",
            "credentials": "userpassvalue123456",
            "session_cookie": "cookievalue123456",
        }

        result = redact_mapping(data)

        for key in data:
            assert result[key] == REDACTED, key
        for raw in data.values():
            assert raw not in str(result)

    def test_bytes_and_set_values_are_scrubbed(self):
        raw = "sk-" + "a1b2c3d4e5f6g7h8"
        result = redact_mapping({"blob": raw.encode(), "tags": {raw}})

        assert raw not in str(result)
        assert isinstance(result["blob"], bytes)

    def test_benign_lookalike_keys_survive(self):
        data = {
            "token_count": 3,
            "session_name": "morning-run",
            "key_id": "key-123",
            "author": "alice",
            "host": "localhost",
        }

        result = redact_mapping(data)

        assert result["token_count"] == 3
        assert result["session_name"] == "morning-run"
        assert result["key_id"] == "key-123"
        assert result["author"] == "alice"
        assert result["host"] == "localhost"

    def test_input_mapping_is_not_changed(self):
        data = {"api_key": "plainvalue123", "host": "localhost"}

        result = redact_mapping(data)

        assert result["api_key"] == REDACTED
        assert data["api_key"] == "plainvalue123"
        assert data["host"] == "localhost"


class TestRedactionFilter:
    def test_filter_redacts_message_and_args(self):
        raw_email = "bob.smith@example.org"
        raw_token = "ghp_" + "Ab1Cd2Ef3Gh4Ij5Kl6"
        record = logging.LogRecord(
            name="privacy.test",
            level=logging.INFO,
            pathname=__file__,
            lineno=42,
            msg="mail %s about %s",
            args=(raw_email, raw_token),
            exc_info=None,
        )

        keep = RedactionFilter().filter(record)

        assert keep is True
        assert raw_email not in str(record.args)
        assert raw_token not in str(record.args)
        message = record.getMessage()
        assert raw_email not in message
        assert raw_token not in message
        assert EMAIL_PLACEHOLDER in message

    def test_filter_redacts_dict_args(self):
        raw = "hunter2value"
        record = logging.LogRecord(
            name="privacy.test",
            level=logging.INFO,
            pathname=__file__,
            lineno=7,
            msg="login %(db_password)s",
            args=({"db_password": raw},),
            exc_info=None,
        )

        RedactionFilter().filter(record)

        message = record.getMessage()
        assert raw not in message
        assert raw not in str(record.args)
        args = record.args
        if isinstance(args, tuple):
            args = args[0]
        assert isinstance(args, dict)
        assert "db_password" in args
        assert REDACTED in message

    def test_filter_fails_safe(self, monkeypatch):
        record = logging.LogRecord(
            name="privacy.test",
            level=logging.ERROR,
            pathname=__file__,
            lineno=11,
            msg="raw " + "sk-" + "m1n2b3v4c5x6z7l8",
            args=(),
            exc_info=None,
        )

        def boom(_text):
            raise RuntimeError("redactor failed")

        monkeypatch.setattr("xavani_privacy.redact.redact", boom)

        assert RedactionFilter().filter(record) is True
        assert record.msg == REDACTION_FAILED
        assert "sk-" not in record.msg


class TestPatternConstants:
    @pytest.mark.parametrize("pattern", PATTERNS)
    def test_pattern_constants_compile(self, pattern):
        assert isinstance(pattern, str)
        assert pattern
        re.compile(pattern)

    def test_private_ip_pattern_matches_private_only(self):
        assert re.search(PATTERN_PRIVATE_IP, "192.168.1.14")
        assert re.search(PATTERN_PRIVATE_IP, "10.0.0.7")
        assert not re.search(PATTERN_PRIVATE_IP, "8.8.8.8")

    def test_email_pattern_matches_address(self):
        assert re.search(PATTERN_EMAIL, "a.b@c.co")
        assert not re.search(PATTERN_EMAIL, "not-an-address")
