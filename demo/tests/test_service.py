import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from notes.service import NoteService


class NoteServiceTest(unittest.TestCase):
    def setUp(self):
        self.service = NoteService()

    def test_create_returns_note_with_id(self):
        note = self.service.create("Hello", body="World")
        self.assertEqual(note.id, 1)
        self.assertEqual(note.title, "Hello")

    def test_create_rejects_empty_title(self):
        with self.assertRaises(ValueError):
            self.service.create("   ")

    def test_search_is_case_insensitive(self):
        self.service.create("Buy Milk")
        self.assertEqual(len(self.service.search("milk")), 1)

    def test_by_tag(self):
        self.service.create("A", tags=["x"])
        self.service.create("B", tags=["y"])
        self.assertEqual([n.title for n in self.service.by_tag("x")], ["A"])

    def test_remove(self):
        note = self.service.create("Temp")
        self.assertTrue(self.service.remove(note.id))
        self.assertFalse(self.service.remove(note.id))


if __name__ == "__main__":
    unittest.main()
