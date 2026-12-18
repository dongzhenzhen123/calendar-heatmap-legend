from datetime import date
from io import StringIO
from pathlib import Path
import unittest

from calendar_legend import DAYS, MAX_SAFE_INTEGER, calendar_rows, civil_date, read_counts, vega_spec


class CalendarTests(unittest.TestCase):
    def test_week_and_leap_day_with_missing_observations(self):
        with Path(__file__).with_name("counts.csv").open(newline="") as f:
            counts = read_counts(f)
        rows, labels = calendar_rows(counts, date(2028, 2, 26), date(2028, 3, 3), 3, 7)
        self.assertEqual([r["band"] for r in rows], ["0", "1–3", "4–7", "No data", "4–7", "8+", "No data"])
        self.assertEqual([r["week"] for r in rows], [1, 1, 2, 2, 2, 2, 2])
        self.assertEqual((rows[3]["date"], rows[3]["count"]), ("2028-02-29", None))
        spec = vega_spec(rows, labels)
        self.assertEqual(spec["encoding"]["color"]["scale"]["domain"], labels)
        self.assertEqual(spec["encoding"]["y"]["sort"], DAYS)
        self.assertEqual(spec["data"]["values"][0]["count"], 0)

    def test_adjacent_cutoffs_and_empty_window(self):
        day = date(2026, 12, 18)
        rows, labels = calendar_rows({}, day, day, 1, 2)
        self.assertEqual(labels, ["0", "1", "2", "3+", "No data"])
        self.assertEqual(rows[0]["band"], "No data")
        for low, medium in [(0, 7), (3, 3), (4, 3), (1, MAX_SAFE_INTEGER)]:
            with self.assertRaises(ValueError):
                calendar_rows({}, day, day, low, medium)
        with self.assertRaises(ValueError):
            calendar_rows({}, day, date(2026, 12, 17), 3, 7)

    def test_bad_rows_fail_before_output(self):
        for body in ["2027-02-29,1", "20280229,0", "2027-01-01,-1", "2027-01-01,1.5",
                     "2027-01-01", "2027-01-01,0,extra", "2027-01-01,0\n2027-01-01,2",
                     "2027-01-01,9007199254740992"]:
            with self.subTest(body=body), self.assertRaises(ValueError):
                read_counts(StringIO("date,count\n" + body))
        with self.assertRaises(ValueError):
            civil_date("2027-W01-2")


if __name__ == "__main__":
    unittest.main()
