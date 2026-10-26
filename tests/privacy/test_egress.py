"""Tests for the egress allowlist and the socket guard."""

from __future__ import annotations

import logging
import socket

import pytest

from xavani_privacy import egress


def _reset_class() -> None:
    """Uninstall the guard and drop a leaked class attribute."""
    egress.uninstall()
    for name in egress._GUARDED_METHODS:
        if name in socket.socket.__dict__:
            delattr(socket.socket, name)


@pytest.fixture(autouse=True)
def _clean_guard():
    """Remove any installed guard before and after each test."""
    _reset_class()
    yield
    _reset_class()


def test_allowed_provider_host_passes():
    policy = egress.EgressPolicy(provider_hosts=["api.provider.test"])
    assert policy.allows("api.provider.test") is True
    policy.check("api.provider.test", 443)


def test_unlisted_host_raises_and_logs_the_host(caplog):
    policy = egress.EgressPolicy(provider_hosts=["api.provider.test"])
    with caplog.at_level(logging.WARNING, logger="xavani_privacy.egress"):
        with pytest.raises(egress.EgressBlocked) as excinfo:
            policy.check("blocked.example", 8443)
    assert excinfo.value.host == "blocked.example"
    assert excinfo.value.port == 8443
    assert "blocked.example" in caplog.text
    assert "8443" in caplog.text


def test_installed_guard_refuses_before_socket_opens():
    calls = []

    def spy_connect(sock, address):
        calls.append((sock, address))

    policy = egress.EgressPolicy(provider_hosts=["api.provider.test"])
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    socket.socket.connect = spy_connect
    try:
        egress.install(policy)
        with pytest.raises(egress.EgressBlocked):
            sock.connect(("example.com", 443))
        assert calls == []
        sock.connect(("api.provider.test", 443))
        assert calls == [(sock, ("api.provider.test", 443))]
    finally:
        egress.uninstall()
        _reset_class()
        sock.close()


def test_subdomain_is_not_the_allowed_host():
    policy = egress.EgressPolicy(provider_hosts=["provider.test"])
    assert policy.allows("provider.test") is True
    assert policy.allows("api.provider.test") is False
    with pytest.raises(egress.EgressBlocked):
        policy.check("api.provider.test")


def test_localhost_and_loopback_follow_the_flag():
    policy = egress.EgressPolicy()
    assert policy.allows("localhost") is True
    assert policy.allows("LOCALHOST") is True
    assert policy.allows("127.0.0.1") is True
    assert policy.allows("::1") is True
    strict = egress.EgressPolicy(allow_localhost=False)
    assert strict.allows("localhost") is False
    assert strict.allows("127.0.0.1") is False
    assert strict.allows("::1") is False


def test_mcp_host_is_allowed_and_match_ignores_case():
    policy = egress.EgressPolicy(mcp_hosts=["MCP.Provider.Test"])
    assert policy.allows("mcp.provider.test") is True
    assert policy.allows("MCP.Provider.Test.") is True


def test_guard_checks_the_host_of_an_ipv6_tuple():
    policy = egress.EgressPolicy(provider_hosts=["2001:db8::1"])

    def fake_connect(sock, address):
        return "connected"

    guarded = policy.guard_socket(fake_connect)
    assert guarded(object(), ("2001:db8::1", 443, 0, 0)) == "connected"
    with pytest.raises(egress.EgressBlocked):
        guarded(object(), ("2001:db8::2", 443, 0, 0))


def test_install_guards_connect_ex_too():
    calls = []

    def spy_connect_ex(sock, address):
        calls.append(address)
        return 0

    policy = egress.EgressPolicy(provider_hosts=["api.provider.test"])
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    socket.socket.connect_ex = spy_connect_ex
    try:
        egress.install(policy)
        with pytest.raises(egress.EgressBlocked):
            sock.connect_ex(("example.com", 80))
        assert calls == []
        assert sock.connect_ex(("api.provider.test", 80)) == 0
        assert calls == [("api.provider.test", 80)]
    finally:
        egress.uninstall()
        _reset_class()
        sock.close()


def test_install_and_uninstall_restore_connect():
    original = socket.socket.connect
    policy = egress.EgressPolicy(provider_hosts=["api.provider.test"])
    egress.install(policy)
    assert socket.socket.connect is not original
    egress.uninstall()
    assert socket.socket.connect is original
    egress.uninstall()
    assert socket.socket.connect is original
