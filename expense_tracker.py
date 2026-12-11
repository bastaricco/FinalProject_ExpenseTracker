"""A beginner-friendly command-line expense tracker."""

import json
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path


CATEGORIES = ("Food", "Transport", "Housing", "Utilities", "Entertainment", "Other")
DATA_FILE = Path("expenses.json")


def load_data(file_path=None):
    """Load saved expenses and budget, or return an empty tracker."""
    file_path = file_path or DATA_FILE
    try:
        with file_path.open(encoding="utf-8") as data_file:
            data = json.load(data_file)
    except (OSError, json.JSONDecodeError):
        return {"expenses": [], "budget_cents": None}

    if not isinstance(data, dict):
        return {"expenses": [], "budget_cents": None}

    expenses = data.get("expenses", [])
    budget_cents = data.get("budget_cents")
    if not isinstance(expenses, list):
        expenses = []
    if not isinstance(budget_cents, int) or isinstance(budget_cents, bool) or budget_cents < 0:
        budget_cents = None
    return {"expenses": expenses, "budget_cents": budget_cents}


def save_data(data, file_path=None):
    """Write tracker data to a JSON file."""
    file_path = file_path or DATA_FILE
    with file_path.open("w", encoding="utf-8") as data_file:
        json.dump(data, data_file, indent=2)


def parse_amount(amount_text):
    """Convert a positive dollar amount to integer cents."""
    try:
        amount = Decimal(amount_text.strip())
    except (InvalidOperation, AttributeError):
        raise ValueError("Enter a valid amount, such as 12.50.") from None

    if not amount.is_finite() or amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    amount_cents = int((amount * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    if amount_cents <= 0:
        raise ValueError("Amount must be at least one cent.")
    return amount_cents


def format_money(amount_cents):
    """Format integer cents as a dollar amount."""
    return f"${amount_cents / 100:,.2f}"


def add_expense(data, description, category, amount_cents, expense_date=None):
    """Add an expense record to the tracker."""
    description = description.strip()
    if not description:
        raise ValueError("Description cannot be empty.")
    if category not in CATEGORIES:
        raise ValueError("Choose a category from the list.")
    if not isinstance(amount_cents, int) or amount_cents <= 0:
        raise ValueError("Amount must be greater than zero.")

    data["expenses"].append(
        {
            "date": (expense_date or date.today()).isoformat(),
            "description": description,
            "category": category,
            "amount_cents": amount_cents,
        }
    )


def get_monthly_expenses(expenses, year, month):
    """Return expenses recorded in the given year and month."""
    month_prefix = f"{year:04d}-{month:02d}-"
    return [expense for expense in expenses if expense.get("date", "").startswith(month_prefix)]


def show_expenses(expenses):
    """Print all saved expenses."""
    if not expenses:
        print("No expenses have been recorded.")
        return

    for expense in expenses:
        print(
            f"{expense['date']} | {expense['category']} | "
            f"{expense['description']} | {format_money(expense['amount_cents'])}"
        )


def show_monthly_summary(data, year=None, month=None):
    """Print this month's total, category totals, and budget comparison."""
    today = date.today()
    year = year or today.year
    month = month or today.month
    expenses = get_monthly_expenses(data["expenses"], year, month)
    total_cents = sum(expense["amount_cents"] for expense in expenses)

    print(f"Spending for {year:04d}-{month:02d}: {format_money(total_cents)}")
    category_totals = {}
    for expense in expenses:
        category = expense["category"]
        category_totals[category] = category_totals.get(category, 0) + expense["amount_cents"]
    if category_totals:
        print("By category:")
        for category, amount_cents in sorted(category_totals.items()):
            print(f"  {category}: {format_money(amount_cents)}")
    else:
        print("No expenses recorded this month.")

    budget_cents = data["budget_cents"]
    if budget_cents is None:
        print("No monthly budget set.")
    elif total_cents <= budget_cents:
        print(f"Budget remaining: {format_money(budget_cents - total_cents)}")
    else:
        print(f"Over budget by: {format_money(total_cents - budget_cents)}")


def prompt_amount(prompt):
    """Ask repeatedly until the user enters a valid positive amount."""
    while True:
        try:
            return parse_amount(input(prompt))
        except ValueError as error:
            print(error)


def prompt_description():
    """Ask repeatedly until the user enters a non-empty description."""
    while True:
        description = input("Description: ").strip()
        if description:
            return description
        print("Description cannot be empty.")


def prompt_category():
    """Ask repeatedly until the user selects a listed category."""
    while True:
        print("Choose a category:")
        for number, category in enumerate(CATEGORIES, start=1):
            print(f"  {number}. {category}")
        choice = input("Category number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(CATEGORIES):
            return CATEGORIES[int(choice) - 1]
        print("Please enter a number from the category list.")


def main():
    """Run the interactive expense tracker."""
    data = load_data()
    while True:
        print("\nExpense Tracker")
        print("1. Add an expense")
        print("2. View all expenses")
        print("3. View this month's summary")
        print("4. Set monthly budget")
        print("5. Quit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            description = prompt_description()
            category = prompt_category()
            amount_cents = prompt_amount("Amount: $")
            add_expense(data, description, category, amount_cents)
            save_data(data)
            print("Expense saved.")
        elif choice == "2":
            show_expenses(data["expenses"])
        elif choice == "3":
            show_monthly_summary(data)
        elif choice == "4":
            data["budget_cents"] = prompt_amount("Monthly budget: $")
            save_data(data)
            print("Budget saved.")
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Please choose an option from 1 to 5.")


if __name__ == "__main__":
    main()
