import datetime as dt
import unittest
from unittest.mock import patch
import koe


class SpokenTimeTest(unittest.TestCase):

    @patch("koe.extract_ollama", side_effect=AssertionError(
        "Unexpected slow fallback"
    ))
    def test_times(self, _):
        c = dict(koe.DEFAULTS)
        c["timezone"] = "Europe/Paris"
        c["intent_backend"] = "ollama"

        reference = dt.datetime(
            2026, 12, 31, 1, 0,
            tzinfo=koe.timezone(c)
        )

        cases = [
            ("I have an appointment with the doctor tomorrow at twelve.", "12:00"),
            ("Remind me to call my doctor tomorrow at two thirty PM.", "14:30"),
            ("I have an exam tomorrow at nine AM.", "09:00"),
            ("J'ai un examen demain à quatorze heures trente.", "14:30"),
            ("I have an assignment due tomorrow at 11.30pm.", "23:30")
        ]

        for text, expected in cases:
            with self.subTest(text=text):
                items = koe.extract(text, c, reference)
                self.assertEqual(len(items), 1)
                self.assertEqual(
                    dt.datetime.fromisoformat(
                        items[0]["due"]
                    ).strftime("%H:%M"),
                    expected
                )
