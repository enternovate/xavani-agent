# Copyright (c) 2025-2026 Enternovate.
# MIT License -- See LICENSE file for full terms.
# Built by Enternovate -- Open source. Private. Local.

"""Tests for the zero telemetry guard and the connect spy."""

from __future__ import annotations

import socket

import pytest

from xavani_privacy import telemetry


def _reset_class() -> None:
    """Uninstall the blocker and drop a leaked class attribute."""
    telemetry.uninstall()
    for name in telemetry._CONNECT_METHODS:
        if name in socket.socket.__dict__:
            delattr(socket.socket, name)


@pytest.fixture(autouse=True)
def _clean_blocker():
    """Remove any installed blocker before and after each test."""
    _reset_class()
    yield
    _reset_class()


def _read_config_entry_point() -> dict[str, object]:
    """Import the package and read the local config in process."""
    import xavani_privacy.egress  # noqa: F401
    import xavani_privacy.redact  # noqa: F401

    from xavani_cli import config as cli_config

    path = cli_config.get_config_path()
    data = cli_config.load_config()
    assert path.name == "config.yaml"
    return {"path": str(path), "keys": len(data)}


def test_config_entry_point_attempts_no_address():
    """A real import and config read attempts no connection."""
    attempted = telemetry.assert_no_network(_read_config_entry_point)
    assert attempted == []


def test_spy_records_a_local_connection():
    """The spy records a connection to a local listener."""
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    port = server.getsockname()[1]

    def connect_once() -> None:
        conn = socket.create_connection(("127.0.0.1", port), timeout=2.0)
        conn.close()

    try:
        attempted = telemetry.assert_no_network(connect_once)
    finally:
        server.close()

    assert ("127.0.0.1", port) in attempted
    assert len(attempted) >= 1


def test_spy_restores_the_socket_after_an_error():
    """The spy restores the real connect when the function raises."""
    original_connect = socket.socket.connect
    original_create = socket.create_connection

    def boom() -> None:
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError):
        telemetry.assert_no_network(boom)

    assert socket.socket.connect is original_connect
    assert socket.create_connection is original_create


def test_blocker_refuses_every_connect_path():
    """The blocker refuses connect, connect_ex, and create_connection."""
    original_connect = socket.socket.connect
    original_create = socket.create_connection
    telemetry.install_blocker()
    assert telemetry.blocker_active() is True
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        with pytest.raises(telemetry.TelemetryDisabled):
            sock.connect(("127.0.0.1", 9))
        with pytest.raises(telemetry.TelemetryDisabled):
            sock.connect_ex(("127.0.0.1", 9))
        with pytest.raises(telemetry.TelemetryDisabled):
            socket.create_connection(("127.0.0.1", 9), timeout=0.1)
    finally:
        sock.close()
        telemetry.uninstall()

    assert telemetry.blocker_active() is False
    assert socket.socket.connect is original_connect
    assert socket.create_connection is original_create
