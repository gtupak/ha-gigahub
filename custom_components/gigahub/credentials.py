"""Read the modem password from a read-only secret mount."""

from pathlib import Path

PASSWORD_FILE = Path("/run/secrets/gigahub/password")


def read_password() -> str:
    """Preserve spaces and reject missing or malformed credentials."""
    try:
        password = PASSWORD_FILE.read_text(encoding="utf-8").rstrip("\n")
    except UnicodeDecodeError:
        raise OSError("Invalid modem password encoding") from None
    if not password or "\n" in password or "\x00" in password:
        raise OSError("Invalid modem password file")
    return password
