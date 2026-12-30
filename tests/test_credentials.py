"""Verify secret-file handling without importing Home Assistant."""

import importlib.util
from pathlib import Path

import pytest

_PATH = Path(__file__).parents[1] / "custom_components" / "gigahub" / "credentials.py"
_spec = importlib.util.spec_from_file_location("credentials", _PATH)
assert _spec and _spec.loader
credentials = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(credentials)


def test_password_rotation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Read each new secret and fail closed if the mount disappears or is malformed."""
    path = tmp_path / "password"
    monkeypatch.setattr(credentials, "PASSWORD_FILE", path)
    with pytest.raises(FileNotFoundError):
        credentials.read_password()
    for data in (b"", b"\n", b"two\nlines", b"\xff", b"nul\0"):
        path.write_bytes(data)
        with pytest.raises(OSError):
            credentials.read_password()
    path.write_text(" spaces \n")
    assert credentials.read_password() == " spaces "
    path.write_text("rotated")
    assert credentials.read_password() == "rotated"
