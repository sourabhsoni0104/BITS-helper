from __future__ import annotations

import unittest

from recommender.services.course_catalog import (
    CatalogCourse, _facts, evaluation_table, marks_by_kind, parse_components, search_catalog,
)

PERCENT = """6. Evaluation Scheme:
Component              Weightage    Duration     Date and Time     Remarks
Quiz                   30%          30 mins      TBA               Best 5 out of 7, Open book
Project                30%          Throughout   TBA               Take home
Comprehensive          40%          3 hours      08/12 FN          Closed book
7. Consultation Hour: Friday 5 pm"""

BARE = """5. Evaluation Scheme:
Component              Duration     Weightage (%)    Date & Time       Remarks
Mid-Semester Test      90 min       30               07/10 AN1         CB
Lab                    2 hours      25               Weekly            OB
Comp. Exam             180 min      45               10/12 FN          CB"""


def course(code: str, title: str, table: str) -> CatalogCourse:
    components = parse_components(table)
    return CatalogCourse("DOC-1", code, title, "A. Teacher", 2, table, components, **_facts(table, components))


class CourseCatalogTests(unittest.TestCase):
    def test_reads_percent_rows_and_stops_at_the_next_heading(self):
        page, table = evaluation_table([(1, "Course Title: X"), (2, PERCENT)])
        self.assertEqual(page, 2)
        self.assertNotIn("Friday", table)
        self.assertEqual(parse_components(table), (("Quiz", 30.0), ("Project", 30.0), ("Comprehensive", 40.0)))

    def test_reads_the_weight_column_and_not_the_duration(self):
        item = course("CS F999", "Bare", BARE)
        self.assertEqual([weight for _, weight in item.components], [30.0, 25.0, 45.0])
        self.assertEqual(marks_by_kind(item), {"midsem": 30.0, "lab": 25.0, "compre": 45.0})
        self.assertTrue(item.midsem and item.compre)

    def test_rows_that_do_not_add_up_are_unknown_not_absent(self):
        item = course("CS F998", "Partial", PERCENT.replace("40%", "35%"))
        self.assertEqual(item.components, ())
        self.assertIsNone(item.midsem)
        self.assertEqual(search_catalog((item,), filters=("no_midsem",)), [])

    def test_search_matches_word_starts_and_filters_stated_facts(self):
        one, two = course("CS F999", "Data Storage", BARE), course("PHY F416", "Physics of Matter", PERCENT)
        self.assertEqual(search_catalog((one, two), "cs"), [one])
        self.assertEqual(search_catalog((one, two), "csf999"), [one])
        self.assertEqual(search_catalog((one, two), filters=("no_midsem",)), [two])
        self.assertEqual(search_catalog((one, two), order="exams"), [two, one])


if __name__ == "__main__":
    unittest.main()
