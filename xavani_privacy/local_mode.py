"""Local only mode.

A session in local mode never reaches a remote host. It refuses a remote
provider, refuses a remote MCP server and disables every web tool. The session
record states the mode so a later reader can prove which rules applied.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from ipaddress import ip_address
from urllib.parse import urlparse

LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1", "0.0.0.0"})
# Names that are local even though they are not loopback addresses.
LOCAL_HOST_NAMES = frozenset({"localhost", "0.0.0.0"})
LOCAL_PROVIDERS = frozenset({"ollama", "llamacpp", "local", "llama-cpp"})
WEB_TOOLS = frozenset({
    "web_search",
    "web_extract",
    "browser_navigate",
    "browser_click",
    "browser_vision",
    "browser_console",
    "browser_get_images",
})


class LocalModeViolation(Exception):
    """Raised when local mode is asked to reach a remote host."""

    def __init__(self, kind: str, name: str) -> None:
        """Store the kind of violation and the name that caused it."""
        safe_name = "".join(" " if ch in "\r\n\t" else ch for ch in str(name))
        super().__init__(f"local mode blocks this {kind}: {safe_name}")
        self.kind = kind
        self.name = name


@dataclass
class LocalSession:
    """The record a local session writes."""

    mode: str = "local"
    provider: str = "local"
    model: str = ""
    web_tools: list[str] = field(default_factory=list)
    mcp_hosts: list[str] = field(default_factory=list)

    def as_record(self) -> dict:
        """Return the record as a plain dict."""
        return {
            "mode": self.mode,
            "provider": self.provider,
            "model": self.model,
            "web_tools": list(self.web_tools),
            "mcp_hosts": list(self.mcp_hosts),
        }


def _extract_hostname(raw: str) -> str:
    """Return the bare hostname from a host, host:port, or URL string.

    ``urlparse`` strips userinfo, port, and IPv6 brackets, and lowercases
    the result. Bare hosts get a ``//`` prefix so they parse as a netloc.
    """
    try:
        hostname = urlparse(raw).hostname or urlparse(f"//{raw}").hostname
    except ValueError:
        return ""
    return (hostname or "").rstrip(".").lower()


def is_local_host(host: str) -> bool:
    """Return True when the host is a loopback name or address.

    The hostname is parsed out of whatever shape the caller supplied
    (bare name, ``host:port``, bracketed IPv6, userinfo, or a full URL),
    so a lookalike such as ``localhost.evil.com`` or ``127.0.0.1.nip.io``
    never matches: only the exact name ``localhost``/``0.0.0.0`` or a
    loopback IP address (``127.0.0.0/8``, ``::1``) qualifies.
    """
    raw = (host or "").strip()
    if not raw:
        return False
    # A bare IP (including unbracketed ::1) needs no URL parsing.
    try:
        return ip_address(raw).is_loopback or raw in LOCAL_HOST_NAMES
    except ValueError:
        pass
    name = _extract_hostname(raw)
    if not name:
        return False
    if name in LOCAL_HOST_NAMES:
        return True
    try:
        return ip_address(name).is_loopback
    except ValueError:
        return False


def enforce_local(
    provider: str,
    model: str = "",
    provider_host: str = "",
    mcp_hosts: list[str] | None = None,
) -> LocalSession:
    """Build a local session record or raise when a remote target is present.

    Raises LocalModeViolation for a remote provider, for a remote provider host
    and for any MCP host that is not loopback.
    """
    name = (provider or "").strip().lower()
    if name not in LOCAL_PROVIDERS:
        raise LocalModeViolation("provider", provider or "unset")
    if provider_host and not is_local_host(provider_host):
        raise LocalModeViolation("provider host", provider_host)
    for host in mcp_hosts or []:
        if not is_local_host(host):
            raise LocalModeViolation("mcp host", host)
    return LocalSession(provider=name, model=model, mcp_hosts=list(mcp_hosts or []))
