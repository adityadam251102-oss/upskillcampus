"""Encrypted command-line password manager using Scrypt and Fernet."""

from __future__ import annotations

import argparse
import base64
import getpass
import json
import os
import secrets
import string
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

VAULT_VERSION = 1
DEFAULT_VAULT = Path.home() / ".uct_python_projects" / "vault.json"


def derive_fernet_key(master_password: str, salt: bytes) -> bytes:
    if not master_password:
        raise ValueError("Master password cannot be empty.")
    kdf = Scrypt(salt=salt, length=32, n=2**14, r=8, p=1)
    return base64.urlsafe_b64encode(kdf.derive(master_password.encode("utf-8")))


def encrypt_vault(data: dict[str, Any], master_password: str, salt: bytes | None = None) -> dict[str, Any]:
    salt = salt or secrets.token_bytes(16)
    key = derive_fernet_key(master_password, salt)
    token = Fernet(key).encrypt(json.dumps(data, ensure_ascii=False).encode("utf-8"))
    return {
        "version": VAULT_VERSION,
        "kdf": "scrypt",
        "salt": base64.b64encode(salt).decode("ascii"),
        "token": token.decode("ascii"),
    }


def decrypt_vault(envelope: dict[str, Any], master_password: str) -> tuple[dict[str, Any], bytes]:
    try:
        if not isinstance(envelope, dict):
            raise ValueError("Vault file is invalid or damaged.")
        if envelope.get("version") != VAULT_VERSION or envelope.get("kdf") != "scrypt":
            raise ValueError("Unsupported vault format.")
        salt = base64.b64decode(envelope["salt"], validate=True)
        if len(salt) != 16:
            raise ValueError("Invalid vault salt.")
        token = envelope["token"].encode("ascii")
        key = derive_fernet_key(master_password, salt)
        plaintext = Fernet(key).decrypt(token)
        payload = json.loads(plaintext.decode("utf-8"))
        if not isinstance(payload, dict) or not isinstance(payload.get("entries"), list):
            raise ValueError("Vault data has an invalid structure.")
        for entry in payload["entries"]:
            if not isinstance(entry, dict) or not all(
                isinstance(entry.get(field), str)
                for field in ("service", "username", "password", "created_at")
            ):
                raise ValueError("Vault data has an invalid entry.")
        return payload, key
    except InvalidToken as exc:
        raise ValueError("Incorrect master password or damaged vault.") from exc
    except (KeyError, TypeError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError("Vault file is invalid or damaged.") from exc


def atomic_write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        try:
            os.chmod(temp_name, 0o600)
        except OSError:
            # Windows and some managed filesystems do not support POSIX modes.
            pass
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
    except Exception:
        try:
            os.unlink(temp_name)
        except OSError:
            pass
        raise


class PasswordVault:
    def __init__(self, path: str | Path, master_password: str, data: dict[str, Any], salt: bytes):
        self.path = Path(path).expanduser()
        self.master_password = master_password
        self.data = data
        self.salt = salt

    @classmethod
    def create(cls, path: str | Path, master_password: str) -> "PasswordVault":
        vault_path = Path(path).expanduser()
        if vault_path.exists():
            raise FileExistsError(f"Vault already exists: {vault_path}")
        data = {"entries": []}
        envelope = encrypt_vault(data, master_password)
        atomic_write_json(vault_path, envelope)
        salt = base64.b64decode(envelope["salt"])
        return cls(vault_path, master_password, data, salt)

    @classmethod
    def unlock(cls, path: str | Path, master_password: str) -> "PasswordVault":
        vault_path = Path(path).expanduser()
        try:
            envelope = json.loads(vault_path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            raise FileNotFoundError(f"Vault not found: {vault_path}")
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError("Could not read the vault file.") from exc
        data, _key = decrypt_vault(envelope, master_password)
        salt = base64.b64decode(envelope["salt"])
        return cls(vault_path, master_password, data, salt)

    def _save(self) -> None:
        envelope = encrypt_vault(self.data, self.master_password, self.salt)
        atomic_write_json(self.path, envelope)

    def add(self, service: str, username: str, password: str) -> None:
        service, username = service.strip(), username.strip()
        if not service or not username or not password:
            raise ValueError("Service, username and password are all required.")
        duplicate = any(
            entry["service"].casefold() == service.casefold()
            and entry["username"].casefold() == username.casefold()
            for entry in self.data["entries"]
        )
        if duplicate:
            raise ValueError("An entry for this service and username already exists.")
        self.data["entries"].append({
            "service": service,
            "username": username,
            "password": password,
            "created_at": datetime.now(timezone.utc).isoformat(),
        })
        self._save()

    def list_entries(self) -> list[dict[str, str]]:
        return [
            {key: entry[key] for key in ("service", "username", "created_at")}
            for entry in self.data["entries"]
        ]

    def get(self, service: str, username: str) -> str:
        for entry in self.data["entries"]:
            if entry["service"].casefold() == service.casefold() and entry["username"].casefold() == username.casefold():
                return entry["password"]
        raise KeyError("No matching service and username were found.")

    def delete(self, service: str, username: str) -> None:
        before = len(self.data["entries"])
        self.data["entries"] = [
            entry for entry in self.data["entries"]
            if not (entry["service"].casefold() == service.casefold() and entry["username"].casefold() == username.casefold())
        ]
        if len(self.data["entries"]) == before:
            raise KeyError("No matching service and username were found.")
        self._save()


def generate_password(length: int = 20) -> str:
    if length < 12 or length > 128:
        raise ValueError("Password length must be between 12 and 128 characters.")
    groups = [string.ascii_lowercase, string.ascii_uppercase, string.digits, "!@#$%^&*()-_=+[]{}?"]
    characters = [secrets.choice(group) for group in groups]
    alphabet = "".join(groups)
    characters.extend(secrets.choice(alphabet) for _ in range(length - len(characters)))
    secrets.SystemRandom().shuffle(characters)
    return "".join(characters)


def main() -> None:
    parser = argparse.ArgumentParser(description="Store passwords in an encrypted local vault.")
    parser.add_argument("--vault", type=Path, default=DEFAULT_VAULT, help=f"Vault file (default: {DEFAULT_VAULT})")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init", help="Create a new encrypted vault.")
    add_parser = sub.add_parser("add", help="Add a password entry.")
    add_parser.add_argument("service")
    add_parser.add_argument("username")
    add_parser.add_argument("--generate", action="store_true", help="Generate a strong password instead of prompting.")
    list_parser = sub.add_parser("list", help="List saved services and usernames (not passwords).")
    get_parser = sub.add_parser("get", help="Retrieve one saved password.")
    get_parser.add_argument("service")
    get_parser.add_argument("username")
    delete_parser = sub.add_parser("delete", help="Delete one saved entry.")
    delete_parser.add_argument("service")
    delete_parser.add_argument("username")
    gen_parser = sub.add_parser("generate", help="Generate a strong password without storing it.")
    gen_parser.add_argument("--length", type=int, default=20)
    args = parser.parse_args()

    try:
        if args.command == "generate":
            print(generate_password(args.length))
            return
        if args.command == "init":
            first = getpass.getpass("Choose a master password (12+ characters recommended): ")
            second = getpass.getpass("Confirm master password: ")
            if first != second:
                raise ValueError("The master passwords do not match.")
            if len(first) < 12:
                raise ValueError("Use a master password of at least 12 characters.")
            PasswordVault.create(args.vault, first)
            print(f"Encrypted vault created: {args.vault}")
            return

        master = getpass.getpass("Master password: ")
        vault = PasswordVault.unlock(args.vault, master)
        if args.command == "add":
            password = generate_password() if args.generate else getpass.getpass("Password to store: ")
            vault.add(args.service, args.username, password)
            print("Entry saved.")
            if args.generate:
                print(f"Generated password (save it now): {password}")
        elif args.command == "list":
            entries = vault.list_entries()
            if not entries:
                print("The vault is empty.")
            else:
                for entry in entries:
                    print(f"{entry['service']}  |  {entry['username']}")
        elif args.command == "get":
            print(vault.get(args.service, args.username))
        elif args.command == "delete":
            vault.delete(args.service, args.username)
            print("Entry deleted.")
    except (ValueError, KeyError, FileExistsError, FileNotFoundError, OSError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
