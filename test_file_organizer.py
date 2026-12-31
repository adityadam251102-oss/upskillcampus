import tempfile
import unittest
from pathlib import Path

from file_organizer import organize_directory, plan_moves


class FileOrganizerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        (self.root / "photo.jpg").write_bytes(b"image")
        (self.root / "notes.pdf").write_bytes(b"pdf")
        (self.root / "movie.mp4").write_bytes(b"video")
        (self.root / "mystery.xyz").write_bytes(b"other")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_preview_does_not_move_files(self):
        moves = organize_directory(self.root, apply=False)
        self.assertEqual(len(moves), 4)
        self.assertTrue((self.root / "photo.jpg").exists())
        self.assertFalse((self.root / "Images").exists())

    def test_apply_moves_files_by_category(self):
        organize_directory(self.root, apply=True)
        self.assertTrue((self.root / "Images" / "photo.jpg").exists())
        self.assertTrue((self.root / "Documents" / "notes.pdf").exists())
        self.assertTrue((self.root / "Videos" / "movie.mp4").exists())
        self.assertTrue((self.root / "Others" / "mystery.xyz").exists())

    def test_name_collision_is_preserved(self):
        (self.root / "Images").mkdir()
        (self.root / "Images" / "photo.jpg").write_bytes(b"existing")
        moves = plan_moves(self.root)
        destinations = [destination.name for _origin, destination in moves]
        self.assertIn("photo_1.jpg", destinations)


if __name__ == "__main__":
    unittest.main()
