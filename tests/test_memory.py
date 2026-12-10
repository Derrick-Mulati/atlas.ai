import json
import os
import tempfile
import unittest
from pathlib import Path

from small_ai.memory import MemoryError, MemoryStore


class MemoryStoreTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.path = Path(self.directory.name) / "memory.json"

    def tearDown(self):
        self.directory.cleanup()

    def test_starts_empty_and_persists_approved_memory(self):
        memory = MemoryStore(self.path)
        self.assertEqual(memory.memories, [])
        self.assertTrue(memory.add("I prefer concise answers."))
        self.assertFalse(memory.add("i prefer concise answers."))
        loaded = MemoryStore(self.path)
        self.assertEqual(len(loaded.memories), 1)
        self.assertEqual(loaded.memories[0]["text"], "I prefer concise answers.")

    def test_removal_and_clear_are_persisted(self):
        memory = MemoryStore(self.path)
        memory.add("First")
        memory.add("Second")
        self.assertEqual(memory.remove(0), "First")
        self.assertEqual([item["text"] for item in MemoryStore(self.path).memories], ["Second"])
        memory.clear()
        self.assertEqual(MemoryStore(self.path).memories, [])

    def test_invalid_memory_is_reported_without_replacing_file(self):
        self.path.write_text(json.dumps({"not": "a list"}), encoding="utf-8")
        with self.assertRaises(MemoryError):
            MemoryStore(self.path)
        self.assertEqual(json.loads(self.path.read_text(encoding="utf-8")), {"not": "a list"})

    @unittest.skipUnless(os.name == "posix", "POSIX file permissions required")
    def test_memory_file_is_private(self):
        memory = MemoryStore(self.path)
        memory.add("Private fact")
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)


if __name__ == "__main__":
    unittest.main()
