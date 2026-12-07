"""Tests for xavani_privacy.crypto.

No test touches the real OS keychain. Each test that needs a key
monkeypatches ``keychain_get`` and ``keychain_set`` first.
"""

from __future__ import annotations

import os
import stat
import sys

import pytest

from xavani_privacy import crypto


@pytest.fixture
def fake_keychain(monkeypatch: pytest.MonkeyPatch) -> dict[tuple[str, str], bytes]:
    """Replace the keychain with an in-memory dict."""
    store: dict[tuple[str, str], bytes] = {}

    def get(service: str, account: str) -> bytes | None:
        return store.get((service, account))

    def put(service: str, account: str, secret: bytes) -> None:
        store[(service, account)] = secret

    monkeypatch.setattr(crypto, "keychain_get", get)
    monkeypatch.setattr(crypto, "keychain_set", put)
    return store


@pytest.fixture
def key(fake_keychain: dict[tuple[str, str], bytes]) -> bytes:
    return crypto.get_or_create_key("test-service", "test-account")


def test_round_trip(key: bytes) -> None:
    """Encrypt then decrypt returns the original bytes."""
    payloads = [b"", b"x", b"session cookie: abc-123", os.urandom(4096)]
    for payload in payloads:
        blob = crypto.encrypt(payload, key)
        assert crypto.decrypt(blob, key) == payload
    hidden = crypto.encrypt(b"session cookie: abc-123", key)
    assert b"session cookie" not in hidden


def test_round_trip_uses_a_fresh_nonce(key: bytes) -> None:
    """The same plaintext gives different ciphertext each time."""
    first = crypto.encrypt(b"same input", key)
    second = crypto.encrypt(b"same input", key)
    assert first != second
    assert crypto.decrypt(first, key) == crypto.decrypt(second, key)


def test_wrong_key_raises(key: bytes) -> None:
    """A wrong key raises and does not return garbage."""
    blob = crypto.encrypt(b"top secret state", key)
    other = os.urandom(crypto.KEY_SIZE)
    with pytest.raises(crypto.DecryptionError):
        crypto.decrypt(blob, other)


@pytest.mark.parametrize("index", [0, 5, 16, -16, -1])
def test_tampered_ciphertext_raises(key: bytes, index: int) -> None:
    """One flipped byte makes decryption fail."""
    blob = bytearray(crypto.encrypt(b"state that must not change", key))
    position = index if index >= 0 else len(blob) + index
    blob[position] ^= 0x01
    with pytest.raises(crypto.DecryptionError):
        crypto.decrypt(bytes(blob), key)


def test_truncated_ciphertext_raises(key: bytes) -> None:
    """A short blob fails cleanly, not with IndexError."""
    blob = crypto.encrypt(b"state", key)
    with pytest.raises(crypto.DecryptionError):
        crypto.decrypt(blob[:10], key)
    with pytest.raises(crypto.DecryptionError):
        crypto.decrypt(b"", key)


def test_encrypt_file_hides_plaintext_on_disk(
    tmp_path, key: bytes, fake_keychain: dict[tuple[str, str], bytes]
) -> None:
    """The known string is absent from the raw file after encrypt_file."""
    known = b"SESSION-COOKIE-abc123-do-not-leak"
    path = tmp_path / "session.json"
    path.write_bytes(b'{"cookie": "' + known + b'"}')

    crypto.encrypt_file(path, key)

    raw = path.read_bytes()
    assert known not in raw
    assert b"cookie" not in raw
    assert raw.startswith(b"XVP1")
    assert list(tmp_path.glob(".session.json.*.tmp")) == [], "temp file left behind"

    crypto.decrypt_file(path, key)
    assert known in path.read_bytes()


def test_encrypt_file_refuses_double_encryption(tmp_path, key: bytes) -> None:
    """A second encrypt_file call cannot double encrypt."""
    path = tmp_path / "state.bin"
    path.write_bytes(b"plain")
    crypto.encrypt_file(path, key)
    once = path.read_bytes()
    with pytest.raises(ValueError):
        crypto.encrypt_file(path, key)
    assert path.read_bytes() == once


def test_decrypt_file_with_wrong_key_keeps_ciphertext(tmp_path, key: bytes) -> None:
    """A failed decrypt leaves the encrypted file intact."""
    path = tmp_path / "state.bin"
    path.write_bytes(b"plain state")
    crypto.encrypt_file(path, key)
    blob = path.read_bytes()
    with pytest.raises(crypto.DecryptionError):
        crypto.decrypt_file(path, os.urandom(crypto.KEY_SIZE))
    assert path.read_bytes() == blob


def test_missing_keychain_entry_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    """A keychain that cannot store a key makes get_or_create_key raise."""

    def absent(service: str, account: str) -> bytes | None:
        return None

    def refuse(service: str, account: str, secret: bytes) -> None:
        raise crypto.KeyUnavailable("keychain is locked")

    monkeypatch.setattr(crypto, "keychain_get", absent)
    monkeypatch.setattr(crypto, "keychain_set", refuse)

    with pytest.raises(crypto.KeyUnavailable) as excinfo:
        crypto.get_or_create_key("test-service", "test-account")
    assert "keychain" in str(excinfo.value).lower()


def test_keychain_os_error_becomes_key_unavailable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A raw OS error from the keychain is wrapped, never swallowed."""

    def boom(service: str, account: str, secret: bytes) -> None:
        raise OSError("no login keychain")

    monkeypatch.setattr(crypto, "keychain_get", lambda s, a: None)
    monkeypatch.setattr(crypto, "keychain_set", boom)

    with pytest.raises(crypto.KeyUnavailable):
        crypto.get_or_create_key()


def test_get_or_create_key_is_stable(
    key: bytes, fake_keychain: dict[tuple[str, str], bytes]
) -> None:
    """A second call returns the same key and does not rotate it."""
    again = crypto.get_or_create_key("test-service", "test-account")
    assert again == key
    assert len(key) == crypto.KEY_SIZE
    assert fake_keychain[("test-service", "test-account")] == key


def test_bad_keychain_value_is_not_replaced(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A short stored key raises instead of being overwritten."""
    store = {("test-service", "test-account"): b"short"}
    monkeypatch.setattr(crypto, "keychain_get", lambda s, a: store.get((s, a)))
    monkeypatch.setattr(
        crypto, "keychain_set", lambda s, a, v: pytest.fail("key was replaced")
    )

    with pytest.raises(crypto.KeyUnavailable):
        crypto.get_or_create_key("test-service", "test-account")
    assert store[("test-service", "test-account")] == b"short"


def test_key_size_is_enforced(key: bytes) -> None:
    """A wrong-size key is rejected before any crypto runs."""
    with pytest.raises(ValueError):
        crypto.encrypt(b"data", b"short")
    with pytest.raises(ValueError):
        crypto.decrypt(b"data", key + b"extra")


def test_encrypted_file_is_owner_only(tmp_path, key: bytes) -> None:
    """The atomic replace leaves an owner-only file."""
    path = tmp_path / "state.bin"
    path.write_bytes(b"plain")
    crypto.encrypt_file(path, key)
    assert stat.S_IMODE(path.stat().st_mode) == 0o600


def test_missing_cryptography_raises_a_clear_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A missing package fails loud and names the package."""
    monkeypatch.setattr(crypto, "AESGCM", None)
    with pytest.raises(RuntimeError, match="cryptography"):
        crypto.encrypt(b"data", b"k" * crypto.KEY_SIZE)
    with pytest.raises(RuntimeError, match="cryptography"):
        crypto.decrypt(b"x" * 64, b"k" * crypto.KEY_SIZE)


@pytest.mark.skipif(sys.platform != "darwin", reason="macOS keychain only")
def test_keychain_uses_a_fixed_argument_array(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The security tool receives a list and no shell string."""
    calls: list[tuple[list[str], dict]] = []

    class Result:
        returncode = 0
        stdout = ""
        stderr = ""

    def fake_run(argv: list[str], **kwargs) -> Result:
        calls.append((argv, kwargs))
        return Result()

    monkeypatch.setattr(crypto.subprocess, "run", fake_run)

    assert crypto.keychain_get("svc", "acct") is None
    secret = b"\x00\xff\x10" * 11
    crypto.keychain_set("svc", "acct", secret)

    get_argv, _ = calls[0]
    assert get_argv == [
        "security",
        "find-generic-password",
        "-s",
        "svc",
        "-a",
        "acct",
        "-w",
    ]
    set_argv, _ = calls[1]
    assert set_argv == [
        "security",
        "add-generic-password",
        "-U",
        "-s",
        "svc",
        "-a",
        "acct",
        "-w",
        secret.hex(),
    ]
    for _, kwargs in calls:
        assert kwargs["shell"] is False
        assert isinstance(kwargs.get("timeout"), float)


@pytest.mark.skipif(sys.platform != "darwin", reason="macOS keychain only")
def test_keychain_write_error_does_not_leak_the_secret(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A tool error that echoes the value cannot leak it."""
    secret = bytes(range(32))

    class Result:
        returncode = 1
        stdout = ""
        stderr = f"failed for -w {secret.hex()}"

    monkeypatch.setattr(crypto.subprocess, "run", lambda argv, **kw: Result())

    with pytest.raises(crypto.KeyUnavailable) as excinfo:
        crypto.keychain_set("svc", "acct", secret)
    message = str(excinfo.value)
    assert secret.hex() not in message
    assert "<redacted>" in message
