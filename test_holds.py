import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().with_name("holds.py")


class HoldQueueTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.database = Path(folder.name) / "holds.sqlite"

    def run_cli(self, *args):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(self.database), *args],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def test_fifo_is_persistent_and_book_specific(self):
        self.run_cli("add", "BOOK-101", "PATRON-B")
        self.run_cli("add", "BOOK-202", "PATRON-C")
        self.run_cli("add", "BOOK-101", "PATRON-A")
        self.assertEqual(self.run_cli("serve", "BOOK-101"), "PATRON-B")
        self.assertEqual(self.run_cli("serve", "BOOK-101"), "PATRON-A")
        self.assertEqual(self.run_cli("serve", "BOOK-101"), "No holds")
        self.assertEqual(self.run_cli("serve", "BOOK-202"), "PATRON-C")

    def test_repeated_request_preserves_queue_position(self):
        self.run_cli("add", "BOOK-101", "PATRON-B")
        self.run_cli("add", "BOOK-101", "PATRON-A")
        self.assertEqual(
            self.run_cli("add", "BOOK-101", "PATRON-B"), "Hold already queued"
        )
        self.assertEqual(self.run_cli("serve", "BOOK-101"), "PATRON-B")
        self.assertEqual(self.run_cli("serve", "BOOK-101"), "PATRON-A")
        self.assertEqual(self.run_cli("serve", "BOOK-101"), "No holds")
