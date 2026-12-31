import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing
from unittest.mock import patch
import koe


class EditTest(unittest.TestCase):

    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)

        override = patch.object(
            koe, "DATA_DIR", Path(temporary.name)
        )
        override.start()
        self.addCleanup(override.stop)

        self.c = dict(koe.DEFAULTS)
        self.c["timezone"] = "Europe/Paris"

        with closing(koe.connect()) as db, db:
            db.execute("""
                INSERT INTO items
                (title,kind,due,reminder,created,original,
                 uncertainty,notified)
                VALUES (?,?,?,?,?,?,?,?)
            """, (
                "Incorrect title", "deadline",
                "2027-01-15T22:30:00+00:00",
                "2027-01-13T22:30:00+00:00",
                "2026-12-31T00:00:00+00:00",
                "Original spoken transcript",
                "Needs review", 1
            ))

    def item(self):
        return koe.list_items(self.c, True)[0]

    def test_edit_preserves_transcript(self):
        koe.edit_item(
            1, "Correct title", "deadline",
            "2027-01-15 23:30", "2027-01-13 23:30",
            self.c
        )

        row = self.item()
        self.assertEqual(row["title"], "Correct title")
        self.assertEqual(row["uncertainty"], "")
        self.assertEqual(
            row["original"], "Original spoken transcript"
        )
        self.assertEqual(row["notified"], 1)

    def test_changed_reminder_rearms(self):
        koe.edit_item(
            1, "Report", "deadline",
            "2027-01-15 23:30", "2027-01-12 09:00",
            self.c
        )

        self.assertEqual(self.item()["notified"], 0)

    def test_invalid_reminder(self):
        with self.assertRaises(ValueError):
            koe.edit_item(
                1, "Report", "deadline",
                "2027-01-15 23:30",
                "2027-01-16 09:00", self.c
            )

        self.assertEqual(
            self.item()["title"], "Incorrect title"
        )

    def test_delete(self):
        koe.delete_item(1)
        self.assertEqual(koe.list_items(self.c, True), [])

    def test_convert_to_note(self):
        koe.edit_item(1, "Personal note", "note", "", "", self.c)
        row = self.item()

        self.assertEqual(row["kind"], "note")
        self.assertIsNone(row["due"])
        self.assertIsNone(row["reminder"])
