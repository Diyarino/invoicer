"""Generate a PBKDF2 password hash for ``[auth] password_hash``."""

from __future__ import annotations

import getpass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from invoicer.auth import hash_password  # noqa: E402


def main() -> None:
    """Prompt for a password and print its hash."""
    first = getpass.getpass("Password: ")
    if first != getpass.getpass("Repeat: "):
        raise SystemExit("Passwords do not match.")
    if len(first) < 12:
        raise SystemExit("Use at least 12 characters.")
    print(hash_password(first))


if __name__ == "__main__":
    main()
