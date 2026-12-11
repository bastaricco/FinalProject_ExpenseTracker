import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

import expense_tracker


class ExpenseTrackerTests(unittest.TestCase):
    def test_main_py_starts_the_tracker(self):
        project_directory = Path(__file__).parent
        with tempfile.TemporaryDirectory() as temporary_directory:
            result = subprocess.run(
                [sys.executable, str(project_directory / "main.py")],
                input="5\n",
                text=True,
                capture_output=True,
                cwd=temporary_directory,
                check=True,
            )
        self.assertIn("Expense Tracker", result.stdout)
        self.assertIn("Goodbye!", result.stdout)

    def test_parse_amount_validates_and_converts_to_cents(self):
        self.assertEqual(expense_tracker.parse_amount("12.34"), 1234)
        with self.assertRaises(ValueError):
            expense_tracker.parse_amount("0")
        with self.assertRaises(ValueError):
            expense_tracker.parse_amount("0.001")
        with self.assertRaises(ValueError):
            expense_tracker.parse_amount("not money")

    def test_description_prompt_retries_blank_input(self):
        with patch("builtins.input", side_effect=["  ", " Coffee "]):
            self.assertEqual(expense_tracker.prompt_description(), "Coffee")

    def test_monthly_expense_selection_and_summary(self):
        data = {"expenses": [], "budget_cents": 10000}
        expense_tracker.add_expense(data, "Groceries", "Food", 2500, date(2026, 3, 5))
        expense_tracker.add_expense(data, "Bus pass", "Transport", 2000, date(2026, 2, 5))
        march_expenses = expense_tracker.get_monthly_expenses(data["expenses"], 2026, 3)
        self.assertEqual(len(march_expenses), 1)

        with patch("builtins.print") as print_mock:
            expense_tracker.show_monthly_summary(data, 2026, 3)
        output = " ".join(str(call.args[0]) for call in print_mock.call_args_list)
        self.assertIn("$25.00", output)
        self.assertIn("$75.00", output)

    def test_monthly_summary_reports_overspending(self):
        data = {"expenses": [], "budget_cents": 1000}
        expense_tracker.add_expense(data, "Groceries", "Food", 2500, date(2026, 3, 5))

        with patch("builtins.print") as print_mock:
            expense_tracker.show_monthly_summary(data, 2026, 3)
        output = " ".join(str(call.args[0]) for call in print_mock.call_args_list)
        self.assertIn("Over budget by: $15.00", output)

    def test_data_round_trip(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "expenses.json"
            original = {"expenses": [], "budget_cents": 150000}
            expense_tracker.save_data(original, path)
            self.assertEqual(expense_tracker.load_data(path), original)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), original)

    def test_main_saves_expense_and_budget(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "expenses.json"
            data = {"expenses": [], "budget_cents": None}
            answers = iter(["1", "Lunch", "1", "8.50", "4", "300", "5"])
            with patch.object(expense_tracker, "DATA_FILE", path), patch.object(
                expense_tracker, "load_data", return_value=data
            ), patch("builtins.input", side_effect=lambda _prompt: next(answers)), patch(
                "builtins.print"
            ):
                expense_tracker.main()

            saved_data = expense_tracker.load_data(path)
            self.assertEqual(saved_data["budget_cents"], 30000)
            self.assertEqual(saved_data["expenses"][0]["description"], "Lunch")
            self.assertEqual(saved_data["expenses"][0]["amount_cents"], 850)


if __name__ == "__main__":
    unittest.main()
