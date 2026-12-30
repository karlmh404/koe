import datetime as dt
import unittest
from zoneinfo import ZoneInfo
from unittest.mock import patch
import koe


class FastExtractionTest(unittest.TestCase):
    def setUp(self):
        self.c = koe.DEFAULTS.copy()
        self.c["intent_backend"] = "ollama"
        self.now = dt.datetime(
            2026, 12, 30, 12,
            tzinfo=ZoneInfo("Europe/Paris")
        )

    def extract(self, text):
        with patch.object(
            koe, "extract_ollama",
            side_effect=AssertionError("Unexpected LLM call")
        ):
            return koe.extract(text, self.c, self.now)

    def test_deadline(self):
        item = self.extract(
            "J'ai un rapport à rendre le 11 janvier, "
            "remind me two days before."
        )[0]

        self.assertEqual(item["kind"], "deadline")
        self.assertEqual(
            item["due"], "2027-01-11T09:00:00+01:00"
        )
        self.assertEqual(
            item["reminder"], "2027-01-09T09:00:00+01:00"
        )

    def test_relative_reminder(self):
        item = self.extract(
            "Remind me to call my doctor tomorrow morning."
        )[0]
        self.assertEqual(item["title"], "Call my doctor")

    def test_exam(self):
        item = self.extract(
            "I have an exam on 12 January, "
            "remind me three days before."
        )[0]
        self.assertEqual(item["kind"], "event")
        self.assertEqual(
            item["reminder"], "2027-01-09T09:00:00+01:00"
        )

    def test_multiple(self):
        items = self.extract(
            "Tomorrow I need to email my professor, "
            "and on Friday I have a meeting at 2 PM."
        )
        self.assertEqual(len(items), 2)
        self.assertEqual(
            items[1]["due"], "2027-01-01T14:00:00+01:00"
        )

    def test_note(self):
        item = self.extract(
            "Remember that the professor's office is B204."
        )[0]
        self.assertEqual(item["kind"], "note")
        self.assertIsNone(item["due"])

    def test_non_request(self):
        self.assertIsNone(
            koe.fast_extract("I have a dog", self.c, self.now)
        )


if __name__ == "__main__":
    unittest.main()
