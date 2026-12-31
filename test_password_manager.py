import tempfile
import unittest
from pathlib import Path

from password_manager import PasswordVault, decrypt_vault, encrypt_vault, generate_password


class PasswordManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = Path(self.temp_dir.name) / "vault.json"
        self.master = "Correct-Horse-Battery-Staple-2026!"

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_encrypt_decrypt_and_wrong_password(self):
        envelope = encrypt_vault({"entries": []}, self.master)
        data, _key = decrypt_vault(envelope, self.master)
        self.assertEqual(data, {"entries": []})
        with self.assertRaises(ValueError):
            decrypt_vault(envelope, "wrong password")

    def test_vault_crud_persists_encrypted_data(self):
        vault = PasswordVault.create(self.path, self.master)
        vault.add("Email", "alice", "Example-Password-123!")
        self.assertEqual(vault.get("email", "ALICE"), "Example-Password-123!")
        self.assertEqual(len(vault.list_entries()), 1)
        self.assertNotIn("Example-Password-123!", self.path.read_text(encoding="utf-8"))
        reopened = PasswordVault.unlock(self.path, self.master)
        self.assertEqual(reopened.get("Email", "alice"), "Example-Password-123!")
        reopened.delete("Email", "alice")
        self.assertEqual(reopened.list_entries(), [])

    def test_generated_password_has_required_length_and_character_groups(self):
        password = generate_password(24)
        self.assertEqual(len(password), 24)
        self.assertTrue(any(ch.islower() for ch in password))
        self.assertTrue(any(ch.isupper() for ch in password))
        self.assertTrue(any(ch.isdigit() for ch in password))
        self.assertTrue(any(ch in "!@#$%^&*()-_=+[]{}?" for ch in password))


if __name__ == "__main__":
    unittest.main()
