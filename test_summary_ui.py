import unittest
from datetime import datetime

from summary_ui import progress_bar, render_monthly_summary


class SummaryUiTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 7, 20, 14, 30)
        self.data = {
            "month": "July 2026",
            "income": 3000,
            "expenses": 850,
            "net": 2150,
            "categories": {"Food": 510, "Transport": 340},
        }

    def test_progress_bar_is_relative_and_capped(self):
        self.assertEqual(progress_bar(50, 100), "█████░░░░░")
        self.assertEqual(progress_bar(150, 100), "██████████")
        self.assertEqual(progress_bar(10, 0), "░░░░░░░░░░")

    def test_summary_prioritizes_budget_and_actionable_pacing(self):
        text = render_monthly_summary(self.data, 1000, self.now)
        self.assertIn("*BUDGET*", text)
        self.assertIn("*85%*", text)
        self.assertIn("*$150.00 left*", text)
        self.assertIn("Safe to spend: `$12.50/day`", text)
        self.assertIn("At this pace: `$1,317.50` by month-end", text)

    def test_category_breakdown_uses_share_of_total_spending(self):
        text = render_monthly_summary(self.data, 1000, self.now)
        self.assertIn("🍜 *Food*  `$510.00` · 60%", text)
        self.assertIn("🚆 *Transport*  `$340.00` · 40%", text)

    def test_over_budget_summary_is_unambiguous(self):
        self.data["expenses"] = 1200
        self.data["net"] = 1800
        text = render_monthly_summary(self.data, 1000, self.now)
        self.assertIn("🚨 *$200.00 over budget*", text)
        self.assertNotIn("Safe to spend:", text)

    def test_empty_summary_has_a_clear_empty_state(self):
        empty = {
            "month": "July 2026",
            "income": 0,
            "expenses": 0,
            "net": 0,
            "categories": {},
        }
        text = render_monthly_summary(empty, 1000, self.now)
        self.assertIn("_No expenses logged yet._", text)


if __name__ == "__main__":
    unittest.main()
