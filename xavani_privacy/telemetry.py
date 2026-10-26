# Copyright (c) 2025-2026 Enternovate.
# MIT License -- See LICENSE file for full terms.
# Built by Enternovate -- Open source. Private. Local.

"""Zero telemetry guard for the Xavani agent.

The agent makes no outbound connection of its own. This module proves
that rule with a spy and enforces it with a blocker.

The guard watches ``socket.socket.connect``, ``socket.socket.connect_ex``
and ``socket.create_connection``. A raw datagram send is out of scope.
Name resolution still runs in the C library, so a blocked call can
resolve a name before the guard stops it.
"""

from __future__ import annotations

import socket
import threading
from collections.abc import Callable
from typing import Any

__all__ = [
    "TelemetryDisabled",
    "assert_no_network",
    "blocker_active",
    "install_blocker",
    "uninstall",
]

_CONNECT_METHODS = ("connect", "connect_ex")

# Saved (function, owned) pairs. Owned means this module set the attribute.
_ORIGINALS: dict[str, tuple[Any, bool]] = {}
_ACTIVE = False
_LOCK = threading.Lock()


class TelemetryDisabled(Exception):
    """Raised when blocked code tries an outbound connection."""


def _call(original: Callable[..., Any], sock: Any, address: Any) -> Any:
    """Call a bound or unbound connect method with the right arguments."""
    if getattr(original, "__self__", None) is not None:
        return original(address)
    return original(sock, address)


def _refuse(address: Any) -> None:
    """Raise TelemetryDisabled for one address."""
    raise TelemetryDisabled(f"Outbound connection refused to {address!r}")


def _snapshot() -> dict[str, tuple[Any, bool]]:
    """Save the connect functions that are active now."""
    saved: dict[str, tuple[Any, bool]] = {}
    for name in _CONNECT_METHODS:
        saved[name] = (getattr(socket.socket, name), name in socket.socket.__dict__)
    saved["create_connection"] = (socket.create_connection, True)
    return saved


def _restore(saved: dict[str, tuple[Any, bool]]) -> None:
    """Put the saved connect functions back."""
    for name, (original, owned) in saved.items():
        if name == "create_connection":
            socket.create_connection = original
        elif owned:
            setattr(socket.socket, name, original)
        else:
            try:
                delattr(socket.socket, name)
            except AttributeError:
                pass


def assert_no_network(fn: Callable[..., Any], *args: Any, **kwargs: Any) -> list[Any]:
    """Run fn with a connect spy and return the addresses it tried."""
    # The spy records an address, then calls the real function. The
    # socket is restored even when fn raises. One create_connection
    # call can record two addresses, because it calls connect too.
    attempted: list[Any] = []
    saved = _snapshot()

    def spy_connect(sock: Any, address: Any) -> Any:
        """Record one address and pass the call through."""
        attempted.append(address)
        return _call(saved["connect"][0], sock, address)

    def spy_connect_ex(sock: Any, address: Any) -> Any:
        """Record one address and pass the call through."""
        attempted.append(address)
        return _call(saved["connect_ex"][0], sock, address)

    def spy_create_connection(address: Any, *rest: Any, **opts: Any) -> Any:
        """Record one address and pass the call through."""
        attempted.append(address)
        return saved["create_connection"][0](address, *rest, **opts)

    socket.socket.connect = spy_connect
    socket.socket.connect_ex = spy_connect_ex
    socket.create_connection = spy_create_connection
    try:
        fn(*args, **kwargs)
    finally:
        _restore(saved)
    return attempted


def install_blocker() -> None:
    """Patch the socket connect paths to refuse every outbound call."""
    global _ACTIVE, _ORIGINALS
    with _LOCK:
        if _ACTIVE:
            return
        saved = _snapshot()

        def blocked_connect(sock: Any, address: Any) -> Any:
            """Refuse one outbound connection."""
            _refuse(address)

        def blocked_connect_ex(sock: Any, address: Any) -> Any:
            """Refuse one outbound connection."""
            _refuse(address)

        def blocked_create_connection(address: Any, *rest: Any, **opts: Any) -> Any:
            """Refuse one outbound connection."""
            _refuse(address)

        socket.socket.connect = blocked_connect
        socket.socket.connect_ex = blocked_connect_ex
        socket.create_connection = blocked_create_connection
        _ORIGINALS = saved
        _ACTIVE = True


def uninstall() -> None:
    """Put the real connect functions back."""
    global _ACTIVE, _ORIGINALS
    with _LOCK:
        if not _ACTIVE:
            return
        saved = _ORIGINALS
        _ACTIVE = False
        _ORIGINALS = {}
        _restore(saved)


def blocker_active() -> bool:
    """Return True when the blocker is installed."""
    return _ACTIVE
