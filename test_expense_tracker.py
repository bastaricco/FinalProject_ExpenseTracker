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

    def test_description_prompt_shows_options_and_retries_invalid_choice(self):
        with patch("builtins.input", side_effect=["0", "5"]), patch(
            "builtins.print"
        ) as print_mock:
            description = expense_tracker.prompt_description()

        self.assertEqual(description, "Supplies")
        output = " ".join(str(call.args[0]) for call in print_mock.call_args_list)
        for option in ("Payroll", "Rent", "Utilities", "Subscriptions", "Supplies"):
            self.assertIn(option, output)

    def test_frequency_prompt_retries_invalid_choice(self):
        with patch("builtins.input", side_effect=["0", "1"]):
            self.assertEqual(expense_tracker.prompt_frequency(), "One-time")

    def test_expense_date_prompt_retries_invalid_dates(self):
        with patch(
            "builtins.input",
            side_effect=["2026-02-30", "20260305", "2026-03-05"],
        ):
            self.assertEqual(
                expense_tracker.prompt_expense_date(),
                date(2026, 3, 5),
            )

    def test_add_expense_stores_frequency(self):
        data = {"expenses": [], "budget_cents": None}

        expense_tracker.add_expense(data, "Subscriptions", 5000, frequency="Yearly")

        self.assertEqual(len(data["expenses"]), 1)
        self.assertEqual(data["expenses"][0]["frequency"], "Yearly")
        self.assertNotIn("category", data["expenses"][0])

    def test_one_time_frequency_creates_one_occurrence(self):
        data = {"expenses": [], "budget_cents": None}
        expense_date = date(2026, 3, 5)

        expense_tracker.add_expense(
            data,
            "Supplies",
            1250,
            expense_date,
            frequency="One-time",
        )

        self.assertEqual(len(data["expenses"]), 1)
        self.assertEqual(data["expenses"][0]["date"], "2026-03-05")
        self.assertEqual(data["expenses"][0]["frequency"], "One-time")

    def test_monthly_frequency_creates_eleven_monthly_occurrences(self):
        data = {"expenses": [], "budget_cents": None}
        start_date = date(2026, 1, 31)

        expense_tracker.add_expense(data, "Rent", 5000, start_date, frequency="Monthly")

        self.assertEqual(
            [expense["date"] for expense in data["expenses"]],
            [
                "2026-01-31",
                "2026-02-28",
                "2026-03-31",
                "2026-04-30",
                "2026-05-31",
                "2026-06-30",
                "2026-07-31",
                "2026-08-31",
                "2026-09-30",
                "2026-10-31",
                "2026-11-30",
                "2026-12-31",
            ],
        )
        self.assertTrue(all(expense["frequency"] == "Monthly" for expense in data["expenses"]))

    def test_add_expense_rejects_unlisted_description(self):
        data = {"expenses": [], "budget_cents": None}

        with self.assertRaisesRegex(ValueError, "Choose an expense description from the list."):
            expense_tracker.add_expense(data, "Internet", 5000)

    def test_monthly_expense_selection_and_summary(self):
        data = {"expenses": [], "budget_cents": 10000}
        expense_tracker.add_expense(data, "Payroll", 2500, date(2026, 3, 5), frequency="Yearly")
        expense_tracker.add_expense(data, "Rent", 2000, date(2026, 2, 5), frequency="Yearly")
        march_expenses = expense_tracker.get_monthly_expenses(data["expenses"], 2026, 3)
        self.assertEqual(len(march_expenses), 1)

        with patch("builtins.print") as print_mock:
            expense_tracker.show_monthly_summary(data, 2026, 3)
        output = " ".join(str(call.args[0]) for call in print_mock.call_args_list)
        self.assertIn("$25.00", output)
        self.assertIn("$75.00", output)
        self.assertIn("By description:", output)
        self.assertIn("Payroll", output)

    def test_monthly_summary_reports_overspending(self):
        data = {"expenses": [], "budget_cents": 1000}
        expense_tracker.add_expense(data, "Payroll", 2500, date(2026, 3, 5), frequency="Yearly")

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
            answers = iter(["1", "3", "1", "2026-03-05", "8.50", "4", "300", "5"])
            with patch.object(expense_tracker, "DATA_FILE", path), patch.object(
                expense_tracker, "load_data", return_value=data
            ), patch("builtins.input", side_effect=lambda _prompt: next(answers)), patch(
                "builtins.print"
            ):
                expense_tracker.main()

            saved_data = expense_tracker.load_data(path)
            self.assertEqual(saved_data["budget_cents"], 30000)
            self.assertEqual(saved_data["expenses"][0]["description"], "Payroll")
            self.assertEqual(saved_data["expenses"][0]["date"], "2026-03-05")
            self.assertEqual(saved_data["expenses"][0]["amount_cents"], 850)
            self.assertEqual(saved_data["expenses"][0]["frequency"], "Yearly")
            self.assertNotIn("category", saved_data["expenses"][0])

    def test_main_saves_monthly_recurring_charges(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "expenses.json"
            data = {"expenses": [], "budget_cents": None}
            answers = iter(["1", "2", "2", "2026-01-31", "50", "5"])
            with patch.object(expense_tracker, "DATA_FILE", path), patch.object(
                expense_tracker, "load_data", return_value=data
            ), patch("builtins.input", side_effect=lambda _prompt: next(answers)), patch(
                "builtins.print"
            ):
                expense_tracker.main()

            saved_data = expense_tracker.load_data(path)
            self.assertEqual(len(saved_data["expenses"]), 12)
            self.assertEqual(saved_data["expenses"][1]["date"], "2026-02-28")
            self.assertEqual(saved_data["expenses"][-1]["date"], "2026-12-31")
            self.assertTrue(
                all(expense["frequency"] == "Monthly" for expense in saved_data["expenses"])
            )


if __name__ == "__main__":
    unittest.main()
