# test_sitefile.py — parser kharab rows ko reason ke saath pakde
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from sitefile import parse_csv_text, parse_site_rows


# sahi file — koi row kharab nahi
GOOD = """Name,Age,Work Type,Experience,Daily Wage,Heat Illness Before
Imran Ansari,36,heavy,experienced,650,no
Bhola Ram,54,heavy,experienced,700,yes

Task Name,Work Type,Hours
Concrete pouring,heavy,4
Plaster,light,3
"""

# kharab rows — age nahi hai, age bahut zyada, hours galat
BAD = """Name,Age,Work Type,Experience,Daily Wage,Heat Illness Before
Imran Ansari,36,heavy,experienced,650,no
Raju,abc,heavy,experienced,600,no
Old Man,95,heavy,experienced,600,no

Task Name,Work Type,Hours
Concrete pouring,heavy,4
Painting,light,twenty
Digging,heavy,15
"""


class TestBadRows(unittest.TestCase):
    def test_good_file_has_no_bad_rows(self):
        out = parse_site_rows(parse_csv_text(GOOD))
        self.assertEqual(out["bad"], 0)
        self.assertEqual(out["bad_rows"], [])
        self.assertEqual(len(out["crew"]), 2)
        self.assertEqual(len(out["task_names"]), 2)

    def test_bad_age_rows_have_reasons(self):
        out = parse_site_rows(parse_csv_text(BAD))
        self.assertEqual(len(out["crew"]), 1)
        reasons = [b["reason"] for b in out["bad_rows"]]
        self.assertIn("age missing or not a number", reasons)
        self.assertIn("age must be 14-80", reasons)

    def test_bad_task_hours_have_reasons(self):
        out = parse_site_rows(parse_csv_text(BAD))
        reasons = [b["reason"] for b in out["bad_rows"]]
        self.assertIn("hours missing or not a number", reasons)
        self.assertIn("hours must be 1-10", reasons)

    def test_bad_rows_carry_row_number_and_text(self):
        out = parse_site_rows(parse_csv_text(BAD))
        self.assertEqual(out["bad"], 4)
        self.assertEqual(len(out["bad_rows"]), 4)
        for b in out["bad_rows"]:
            self.assertIn("row", b)
            self.assertIn("text", b)
            self.assertIn("reason", b)
            self.assertTrue(b["text"])
        # Raju wali row file ki line 3 hai
        raju = [b for b in out["bad_rows"] if "Raju" in b["text"]]
        self.assertEqual(len(raju), 1)
        self.assertEqual(raju[0]["row"], 3)


if __name__ == "__main__":
    unittest.main()
