# test_sitefile.py — parser kharab rows ko reason ke saath pakde
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from sitefile import parse_csv_text, parse_site_rows, tasks_note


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


# ek hi task — demo tasks use honge, note aana chahiye
ONE_TASK = """Name,Age,Work Type,Experience,Daily Wage,Heat Illness Before
Imran Ansari,36,heavy,experienced,650,no

Task Name,Work Type,Hours
Concrete pouring,heavy,4
"""

# koi task nahi — sirf workers
NO_TASK = """Name,Age,Work Type,Experience,Daily Wage,Heat Illness Before
Imran Ansari,36,heavy,experienced,650,no
"""


class TestTasksNote(unittest.TestCase):
    def test_two_tasks_no_note(self):
        out = parse_site_rows(parse_csv_text(GOOD))
        self.assertEqual(tasks_note(out), "")

    def test_one_task_gets_demo_note(self):
        out = parse_site_rows(parse_csv_text(ONE_TASK))
        self.assertEqual(len(out["task_names"]), 1)
        note = tasks_note(out)
        self.assertIn("Only 1 task", note)
        self.assertIn("demo tasks", note)

    def test_no_tasks_gets_demo_note(self):
        out = parse_site_rows(parse_csv_text(NO_TASK))
        self.assertEqual(len(out["task_names"]), 0)
        note = tasks_note(out)
        self.assertIn("No tasks found", note)
        self.assertIn("demo tasks", note)

    def test_parsed_data_matches_file(self):
        # echo me jo dikhega wo file jaisa hi hona chahiye
        out = parse_site_rows(parse_csv_text(GOOD))
        self.assertEqual([w["name"] for w in out["crew"]],
                         ["Imran Ansari", "Bhola Ram"])
        self.assertEqual(out["task_names"],
                         ["Concrete pouring", "Plaster"])
        self.assertEqual(out["task_hours"], [4, 3])


# sirf header, koi worker nahi — crash nahi hona chahiye
NO_WORKER = """Name,Age,Work Type,Experience,Daily Wage,Heat Illness Before
"""

# sirf tasks, koi worker nahi
ONLY_TASKS = """Task Name,Work Type,Hours
Plaster,light,3
Painting,light,2
"""


class TestEmptyWorkers(unittest.TestCase):
    def test_header_only_workers_no_crash(self):
        # khali workers list — crew khali, koi bad row nahi
        out = parse_site_rows(parse_csv_text(NO_WORKER))
        self.assertEqual(out["crew"], [])
        self.assertEqual(out["bad"], 0)

    def test_only_tasks_no_workers_no_crash(self):
        # workers nahi hain, par tasks sahi padhne chahiye
        out = parse_site_rows(parse_csv_text(ONLY_TASKS))
        self.assertEqual(out["crew"], [])
        self.assertEqual(out["task_names"], ["Plaster", "Painting"])


class TestCrewFields(unittest.TestCase):
    def test_wage_and_illness_are_parsed(self):
        # wage number me, illness yes/no se True/False me aana chahiye
        out = parse_site_rows(parse_csv_text(GOOD))
        self.assertEqual(out["crew"][0]["daily_wage_rs"], 650)
        self.assertEqual(out["crew"][0]["heat_illness"], False)
        self.assertEqual(out["crew"][1]["heat_illness"], True)


class TestTaskFields(unittest.TestCase):
    def test_task_hours_are_numbers(self):
        # task hours text nahi, number hone chahiye taaki roster jod sake
        out = parse_site_rows(parse_csv_text(GOOD))
        self.assertTrue(all(isinstance(h, int) for h in out["task_hours"]))
        self.assertEqual(sum(out["task_hours"]), 7)


# Hindi me haan/na likha ho to bhi illness sahi padhna chahiye
HINDI_ILLNESS = """Name,Age,Work Type,Experience,Daily Wage,Heat Illness Before
Imran Ansari,36,heavy,experienced,650,haan
Bhola Ram,54,heavy,experienced,700,na
"""


class TestHindiIllness(unittest.TestCase):
    def test_haan_na_illness_is_parsed(self):
        # haan matlab pehle heat illness hua tha, na matlab nahi hua
        out = parse_site_rows(parse_csv_text(HINDI_ILLNESS))
        self.assertEqual(out["bad"], 0)
        self.assertEqual(out["crew"][0]["heat_illness"], True)
        self.assertEqual(out["crew"][1]["heat_illness"], False)


if __name__ == "__main__":
    unittest.main()
