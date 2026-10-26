"""Egress control for the Xavani agent.

A policy permits connections to the provider hosts, the MCP hosts, and
localhost. All other connections are refused before the socket opens.
"""

from __future__ import annotations

import logging
import socket
from collections.abc import Callable, Iterable
from typing import Any

_LOGGER = logging.getLogger(__name__)

_LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})

_GUARDED_METHODS = ("connect", "connect_ex")


class EgressBlocked(Exception):
    """Raised when a connection target is not on the allowlist."""

    def __init__(self, host: str, port: int | None = None) -> None:
        """Store the refused host and build the message."""
        self.host = host
        self.port = port
        if port is None:
            message = f"Egress blocked to host {host!r}"
        else:
            message = f"Egress blocked to host {host!r} on port {port}"
        super().__init__(message)


def _normalize_host(host: str) -> str:
    """Return a lower-case host without one trailing dot."""
    name = host.strip().lower()
    if name.endswith("."):
        name = name[:-1]
    return name


def _split_address(address: Any) -> tuple[str | None, int | None]:
    """Return the host and port from a socket connect address."""
    if isinstance(address, (str, bytes)):
        # AF_UNIX paths stay on the local host.
        return None, None
    if not isinstance(address, tuple) or len(address) < 2:
        return None, None
    raw_host, raw_port = address[0], address[1]
    if isinstance(raw_host, bytes):
        host = raw_host.decode("ascii", "replace")
    elif isinstance(raw_host, str):
        host = raw_host
    else:
        host = str(raw_host)
    port = raw_port if isinstance(raw_port, int) else None
    return host, port


def _call_original(original: Callable[..., Any], sock: Any, address: Any) -> Any:
    """Call an unbound or bound connect method with the right arguments."""
    if getattr(original, "__self__", None) is not None:
        return original(address)
    return original(sock, address)


class EgressPolicy:
    """Decide which hosts may receive a connection."""

    def __init__(
        self,
        provider_hosts: Iterable[str] = (),
        mcp_hosts: Iterable[str] = (),
        allow_localhost: bool = True,
    ) -> None:
        """Build the allowlist from the provider and MCP hosts."""
        allowed: set[str] = set()
        for host in provider_hosts:
            allowed.add(_normalize_host(host))
        for host in mcp_hosts:
            allowed.add(_normalize_host(host))
        allowed.discard("")
        self._allowed_hosts = frozenset(allowed)
        self._allow_localhost = allow_localhost

    def allows(self, host: str) -> bool:
        """Return True when the policy permits the host."""
        if not isinstance(host, str):
            return False
        name = _normalize_host(host)
        if not name:
            return False
        if name in self._allowed_hosts:
            return True
        return self._allow_localhost and name in _LOCAL_HOSTS

    def check(self, host: str, port: int | None = None) -> None:
        """Raise EgressBlocked when the policy denies the host."""
        if self.allows(host):
            return
        _LOGGER.warning("Refused egress connection to host=%s port=%s", host, port)
        raise EgressBlocked(host, port)

    def guard_socket(self, original_connect: Callable[..., Any]) -> Callable[..., Any]:
        """Return a connect wrapper that checks the host first."""

        def guarded_connect(sock: Any, address: Any) -> Any:
            host, port = _split_address(address)
            if host is not None:
                self.check(host, port)
            # A local path address cannot leave the host.
            return _call_original(original_connect, sock, address)

        return guarded_connect


_POLICY: EgressPolicy | None = None
_ORIGINAL_METHODS: dict[str, tuple[Callable[..., Any], bool]] = {}


def install(policy: EgressPolicy) -> None:
    """Patch the socket connect methods to enforce the policy."""
    global _POLICY, _ORIGINAL_METHODS
    if _POLICY is not None:
        uninstall()
    originals: dict[str, tuple[Callable[..., Any], bool]] = {}
    for name in _GUARDED_METHODS:
        originals[name] = (getattr(socket.socket, name), name in socket.socket.__dict__)
    for name, (original, _owned) in originals.items():
        setattr(socket.socket, name, policy.guard_socket(original))
    _ORIGINAL_METHODS = originals
    _POLICY = policy


def uninstall() -> None:
    """Restore the original socket connect methods."""
    global _POLICY, _ORIGINAL_METHODS
    if _POLICY is None:
        return
    originals = _ORIGINAL_METHODS
    _POLICY = None
    _ORIGINAL_METHODS = {}
    for name, (original, owned) in originals.items():
        if owned:
            setattr(socket.socket, name, original)
            continue
        try:
            delattr(socket.socket, name)
        except AttributeError:
            pass
