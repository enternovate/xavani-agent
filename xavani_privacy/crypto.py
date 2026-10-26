"""Authenticated encryption for Xavani state files.

The state key lives in the operating system keychain. The key never
lands in ``~/.xavani``. A missing keychain entry means the state is
unreadable, and Xavani must ask the user once. This module raises
:class:`KeyUnavailable` in that case. It never invents a key silently.
It never logs a key or puts one in an error message.

Encryption uses AES-256-GCM from the ``cryptography`` package. The
module does not hand-roll crypto when the package is missing. It fails
with a clear :class:`RuntimeError` instead.
"""

from __future__ import annotations

import os
import secrets
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except ModuleNotFoundError:  # pragma: no cover - depends on the install
    AESGCM = None  # type: ignore[assignment]
    InvalidTag = None  # type: ignore[assignment]


__all__ = [
    "DecryptionError",
    "KeyUnavailable",
    "decrypt",
    "decrypt_file",
    "encrypt",
    "encrypt_file",
    "get_or_create_key",
    "keychain_get",
    "keychain_set",
]


KEY_SIZE = 32
# Key size in bytes for AES-256.

_MAGIC = b"XVP1"
_NONCE_SIZE = 12
_TAG_SIZE = 16
_HEADER_SIZE = len(_MAGIC) + _NONCE_SIZE
_TIMEOUT = 10.0


class KeyUnavailable(Exception):
    """Raised when the OS keychain cannot give or keep the state key.

    Callers must treat this as "ask the user", not "make a new key".
    A new key makes the old state unreadable.
    """


class DecryptionError(Exception):
    """Raised when data is tampered, truncated, or read with a wrong key."""


def _require_aead() -> None:
    """Fail loudly when the ``cryptography`` package is not installed."""
    if AESGCM is None:
        raise RuntimeError(
            "The 'cryptography' package is required for Xavani state "
            "encryption and is not installed. Run: pip install cryptography"
        )


def _check_key(key: bytes) -> bytes:
    """Return the key as bytes after a size check."""
    if not isinstance(key, (bytes, bytearray, memoryview)):
        raise TypeError("key must be bytes")
    raw = bytes(key)
    if len(raw) != KEY_SIZE:
        raise ValueError(f"key must be {KEY_SIZE} bytes, got {len(raw)}")
    return raw


def _security(argv: list[str]) -> subprocess.CompletedProcess[str]:
    """Run the macOS ``security`` tool with a fixed argument array."""
    if sys.platform != "darwin":
        raise KeyUnavailable("The OS keychain is only supported on macOS.")
    try:
        return subprocess.run(
            ["security", *argv],
            capture_output=True,
            text=True,
            timeout=_TIMEOUT,
            check=False,
            shell=False,
        )
    except FileNotFoundError as exc:
        raise KeyUnavailable("The macOS 'security' tool was not found.") from exc
    except subprocess.TimeoutExpired as exc:
        raise KeyUnavailable("The keychain did not answer in time.") from exc


def keychain_get(service: str, account: str) -> bytes | None:
    """Read the secret of a keychain item.

    Returns None when the item does not exist, so the caller can create
    one. On a platform without the macOS keychain this also returns
    None, and the create path then raises. Raises
    :class:`KeyUnavailable` when the keychain fails or the stored value
    is not a valid key. It never invents a key.
    """
    if sys.platform != "darwin":
        return None
    result = _security(["find-generic-password", "-s", service, "-a", account, "-w"])
    if result.returncode == 44 or "could not be found" in result.stderr:
        return None
    if result.returncode != 0:
        detail = result.stderr.strip() or f"exit {result.returncode}"
        raise KeyUnavailable(f"Keychain read failed for {service}/{account}: {detail}")
    text = result.stdout.strip()
    if not text:
        return None
    try:
        return bytes.fromhex(text)
    except ValueError as exc:
        raise KeyUnavailable(
            f"Keychain item {service}/{account} does not hold a valid key."
        ) from exc


def keychain_set(service: str, account: str, secret: bytes) -> None:
    """Store raw bytes as a keychain item and replace any old value.

    The bytes go to the keychain as hex text, which is printable and
    round trips through the tool without loss. The value is passed in
    the tool argument vector, not through a shell string.
    """
    secret_hex = bytes(secret).hex()
    result = _security(
        [
            "add-generic-password",
            "-U",
            "-s",
            service,
            "-a",
            account,
            "-w",
            secret_hex,
        ]
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or f"exit {result.returncode}"
        # The value travelled in argv, so scrub it from any error text.
        if secret_hex in detail:
            detail = detail.replace(secret_hex, "<redacted>")
        raise KeyUnavailable(f"Keychain write failed for {service}/{account}: {detail}")


def get_or_create_key(
    service: str = "xavani-state", account: str = "default"
) -> bytes:
    """Return the state key, and create it once when it is absent.

    The new key is 32 random bytes from :func:`secrets.token_bytes`.
    Raises :class:`KeyUnavailable` when the keychain will not keep the
    key, because state written with an unkept key is lost state.
    """
    existing = keychain_get(service, account)
    if existing is not None:
        if len(existing) != KEY_SIZE:
            raise KeyUnavailable(
                f"Keychain item {service}/{account} holds {len(existing)} bytes, "
                f"expected {KEY_SIZE}. Refusing to replace it."
            )
        return existing

    key = secrets.token_bytes(KEY_SIZE)
    try:
        keychain_set(service, account, key)
    except OSError as exc:
        raise KeyUnavailable(
            "The keychain refused to store the new state key."
        ) from exc

    # Read back, because a write that did not land must not look like success.
    stored = keychain_get(service, account)
    if stored != key:
        raise KeyUnavailable("The keychain did not keep the new state key.")
    return key


def encrypt(data: bytes, key: bytes) -> bytes:
    """Encrypt bytes with AES-256-GCM.

    Returns magic (4 bytes), nonce (12 bytes), ciphertext and tag. The
    magic value is also the associated data, so the header is bound to
    the ciphertext and cannot be swapped.
    """
    _require_aead()
    assert AESGCM is not None  # guarded above
    raw_key = _check_key(key)
    nonce = os.urandom(_NONCE_SIZE)
    body = AESGCM(raw_key).encrypt(nonce, bytes(data), _MAGIC)
    return _MAGIC + nonce + body


def decrypt(blob: bytes, key: bytes) -> bytes:
    """Decrypt an AES-256-GCM blob.

    Raises :class:`DecryptionError` for tampered, truncated, or
    wrong-key data. It never returns partial or guessed plaintext.
    """
    _require_aead()
    assert AESGCM is not None and InvalidTag is not None  # guarded above
    raw_key = _check_key(key)
    raw_blob = bytes(blob)
    if len(raw_blob) < _HEADER_SIZE + _TAG_SIZE:
        raise DecryptionError("Ciphertext is too short to be valid.")
    if not raw_blob.startswith(_MAGIC):
        raise DecryptionError("Ciphertext header is not Xavani state data.")
    nonce = raw_blob[len(_MAGIC) : _HEADER_SIZE]
    body = raw_blob[_HEADER_SIZE:]
    try:
        return AESGCM(raw_key).decrypt(nonce, body, _MAGIC)
    except InvalidTag as exc:
        raise DecryptionError(
            "Authentication failed. The key is wrong or the data changed."
        ) from exc


def _atomic_write(path: Path, data: bytes) -> None:
    """Write bytes to a temp file, then replace the target atomically."""
    target = Path(path)
    parent = target.parent
    parent.mkdir(parents=True, exist_ok=True)
    # mkstemp creates the temp file with mode 0600, and replace keeps it.
    handle, temp_name = tempfile.mkstemp(
        prefix=f".{target.name}.", suffix=".tmp", dir=parent
    )
    temp_path = Path(temp_name)
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_path, target)
    except BaseException:
        temp_path.unlink(missing_ok=True)
        raise


def encrypt_file(path: Path, key: bytes) -> None:
    """Encrypt a file in place and replace it atomically.

    The plaintext leaves the path. A crash leaves the old file or the
    new file, never a half-written one. Raises ValueError when the file
    already holds ciphertext, so a second call cannot double encrypt.
    """
    target = Path(path)
    data = target.read_bytes()
    if data.startswith(_MAGIC):
        raise ValueError(f"{target} is already encrypted.")
    _atomic_write(target, encrypt(data, key))


def decrypt_file(path: Path, key: bytes) -> None:
    """Decrypt a file in place and replace it atomically.

    The decrypt runs before the write, so a wrong key leaves the
    encrypted file untouched.
    """
    target = Path(path)
    _atomic_write(target, decrypt(target.read_bytes(), key))
