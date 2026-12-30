import datetime as dt
import unittest
from zoneinfo import ZoneInfo
import koe


class StructuredExtractionTest(unittest.TestCase):
    def setUp(self):
        self.c = koe.DEFAULTS.copy()
        self.now = dt.datetime(
            2026, 12, 30, 12,
            tzinfo=ZoneInfo("Europe/Paris")
        )
        self.text = (
            "J'ai un rapport APAC à rendre le 11 janvier 2027, "
            "remind me two days before."
        )

    def test_reminder_offset(self):
        self.assertEqual(
            koe.reminder_offset("two days before"),
            dt.timedelta(days=2)
        )

    def test_french_offset(self):
        self.assertEqual(
            koe.reminder_offset("trois jours avant"),
            dt.timedelta(days=3)
        )

    def test_deadline_recovery(self):
        items = [{
            "title": "Rapport APAC",
            "kind": "deadline",
            "source": self.text,
            "deadline_phrase": "2027",
            "reminder_phrase": "two days before"
        }]

        result = koe.resolve_structured(
            items, self.text, self.c, self.now
        )[0]

        self.assertEqual(
            result["due"],
            "2027-01-11T09:00:00+01:00"
        )
        self.assertEqual(
            result["reminder"],
            "2027-01-09T09:00:00+01:00"
        )

    def test_translated_month(self):
        self.assertTrue(
            koe.mentioned("11 January 2027", self.text)
        )


if __name__ == "__main__":
    unittest.main()
