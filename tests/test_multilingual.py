import datetime as dt
import unittest
from unittest.mock import patch
import koe


class MultilingualTest(unittest.TestCase):

    def setUp(self):
        self.c = dict(koe.DEFAULTS)
        self.c["intent_backend"] = "ollama"
        self.c["timezone"] = "Europe/Paris"
        self.reference = dt.datetime(
            2026, 12, 30, 21, 45,
            tzinfo=koe.timezone(self.c)
        )

    @patch("koe.extract_ollama", side_effect=AssertionError(
        "Unexpected slow fallback"
    ))
    def test_spoken_date(self, _):
        items = koe.extract(
            "OK, j'ai un rapport APAC à rendre le onze janvier, "
            "remind me two days before.",
            self.c, self.reference
        )

        self.assertEqual(len(items), 1)
        self.assertEqual(
            items[0]["due"], "2027-01-11T09:00:00+01:00"
        )
        self.assertEqual(
            items[0]["reminder"], "2027-01-09T09:00:00+01:00"
        )

    @patch("koe.extract_ollama", side_effect=AssertionError(
        "Unexpected slow fallback"
    ))
    def test_independent_tasks(self, _):
        items = koe.extract(
            "J'ai mon rapport AM25 à rendre le 15 janvier "
            "à 23 heures 30. And also remind me to email "
            "my professor tomorrow morning.",
            self.c, self.reference
        )

        self.assertEqual(len(items), 2)
        self.assertEqual(
            items[0]["due"], "2027-01-15T23:30:00+01:00"
        )
        self.assertEqual(
            items[1]["due"], "2026-12-31T09:00:00+01:00"
        )

    @patch("koe.extract_ollama", side_effect=AssertionError(
        "Unexpected slow fallback"
    ))
    def test_imperfect_transcript(self, _):
        items = koe.extract(
            "Ok, j'ai mon rapport AM25 à Londres le 15 janvier "
            "à 23h30. And also remind me to email my professor "
            "tomorrow morning.",
            self.c, self.reference
        )

        self.assertEqual(len(items), 2)
        self.assertTrue(items[0]["uncertainty"])
        self.assertIsNone(items[0]["reminder"])
        self.assertIsNotNone(items[1]["reminder"])
