"""Tests for local only mode."""

from __future__ import annotations

import pytest

from xavani_privacy.local_mode import LocalModeViolation, enforce_local, is_local_host


def test_a_local_provider_passes_and_records_the_mode():
    session = enforce_local("ollama", model="qwen3:8b")
    record = session.as_record()
    assert record["mode"] == "local"
    assert record["provider"] == "ollama"
    assert record["web_tools"] == []


def test_a_remote_provider_is_refused_and_named():
    with pytest.raises(LocalModeViolation) as caught:
        enforce_local("openrouter", model="gpt-class")
    assert caught.value.kind == "provider"
    assert caught.value.name == "openrouter"


def test_a_remote_provider_host_is_refused():
    with pytest.raises(LocalModeViolation) as caught:
        enforce_local("ollama", provider_host="api.example.com")
    assert caught.value.kind == "provider host"
    assert caught.value.name == "api.example.com"


def test_a_remote_mcp_host_is_refused():
    with pytest.raises(LocalModeViolation) as caught:
        enforce_local("ollama", mcp_hosts=["localhost", "mcp.example.com"])
    assert caught.value.kind == "mcp host"
    assert caught.value.name == "mcp.example.com"


def test_local_hosts_are_recognised():
    for host in ("localhost", "127.0.0.1", "::1", "LOCALHOST"):
        assert is_local_host(host), host
    for host in ("example.com", "api.provider.test", ""):
        assert not is_local_host(host), host


@pytest.mark.parametrize(
    "host",
    (
        "localhost.",
        "localhost:8080",
        "[::1]",
        "[::1]:8080",
        "127.0.0.2",
        "user@localhost:11434",
        "0.0.0.0",
        "http://localhost:11434",
        "http://127.0.0.1:11434/v1",
    ),
)
def test_local_host_parses_port_brackets_and_userinfo(host):
    assert is_local_host(host), host


@pytest.mark.parametrize(
    "host",
    (
        "localhost.evil.com",
        "127.0.0.1.nip.io",
        "2130706433",
        "0.0.0.0.evil.com",
        "evil-localhost.com",
        "http://localhost.evil.com",
    ),
)
def test_lookalike_hosts_are_not_local(host):
    assert not is_local_host(host), host


def test_newline_in_host_is_remote_and_sanitized_in_message():
    host = "evil.example\nINJECTED"
    assert not is_local_host(host)
    with pytest.raises(LocalModeViolation) as caught:
        enforce_local("ollama", provider_host=host)
    assert all(ord(ch) >= 32 for ch in str(caught.value))
