"""A beginner-friendly command-line expense tracker."""

# AI DEVELOPMENT LOG
#
# Copilot Prompt 1: Include an prompt to categorize the expense as a monthly or yearly expense
#
# Copilot Prompt 2: Change the expense options to the following: 
# 1. Payroll
# 2. Rent
# 3. Utilities
# 4. Subscriptions
# 5. Supplies
#
# Copilot Prompt 3: Create prompt to enter date expense occurred
#
# Copilot Prompt 4: when monthly frequency is selected, please automatically create a reocurring charge for 11 months following the inputted date
#
# Copilot Prompt 5: when asking how often the expense should recur, add another option for a one time occurance
#
# One problem or bug I encountered: When setting a rule for monthly expenses, I realized some may change and there should be an option for a one time occurance even if it is a monthly expense
#
# How I fixed it: I added a one time occurance option to the frequency prompt
#
# One change I made myself without Copilot: I added a prompt to enter the date the expense occurred
#
# One feature of my project that I am most proud of: I am proud of the monthly recurring feature which was my own idea. It makes it more practical and requires less data entry for redundant info and automates some data entry for future months to save time. 
#
# 1. What does your program do? 
# This project tracks expenses, organizes and assists with a budget management, and also helps automate projected expenses for future months. Each expense is also categorized and creates an easy to view monthly sum of each category.  
# 2. Explain two important functions in your program. 
# The first important function is the main function which is the add expense function and the characterization of categories to further organize and easily summarize the info for analysis
# The secont important function is the occurance selection function. This helps easily automate, separate, and easily summarize different expenses easily. 
# 3. What was one problem you encountered while building the project? 
# When setting a rule for monthly expenses I realized some may change values even though it's a monthly expense
# I fixed this by adding an option for one time occurance to the frequency rule of the expense. 
# 4. What did Copilot help you with most? 
# Copilot helped tremendously with building a foundation which would have taken me much more time on my own. Also I would have had much more troubleshooting to do. 
# One example is Copilot incoorporating the calendar rule to avoid any monthly expenses being incorrectly pushed to another month or incorrect date. 


import calendar
import json
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path


FREQUENCIES = ("One-time", "Monthly", "Yearly")
EXPENSE_DESCRIPTIONS = ("Payroll", "Rent", "Utilities", "Subscriptions", "Supplies")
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


def add_months(expense_date, months):
    """Return a date the given number of months later, clamping at month end."""
    month_index = expense_date.year * 12 + expense_date.month - 1 + months
    year, month_index = divmod(month_index, 12)
    month = month_index + 1
    day = min(expense_date.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def add_expense(data, description, amount_cents, expense_date=None, frequency="Monthly"):
    """Add an expense record to the tracker."""
    description = description.strip()
    if not description:
        raise ValueError("Description cannot be empty.")
    if description not in EXPENSE_DESCRIPTIONS:
        raise ValueError("Choose an expense description from the list.")
    if frequency not in FREQUENCIES:
        raise ValueError("Choose One-time, Monthly, or Yearly.")
    if not isinstance(amount_cents, int) or amount_cents <= 0:
        raise ValueError("Amount must be greater than zero.")

    first_date = expense_date or date.today()
    occurrence_dates = [first_date]
    if frequency == "Monthly":
        try:
            occurrence_dates.extend(add_months(first_date, offset) for offset in range(1, 12))
        except ValueError:
            raise ValueError("Cannot create monthly charges beyond year 9999.") from None

    data["expenses"].extend(
        {
            "date": occurrence_date.isoformat(),
            "description": description,
            "amount_cents": amount_cents,
            "frequency": frequency,
        }
        for occurrence_date in occurrence_dates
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
            f"{expense['date']} | {expense.get('frequency', 'Unspecified')} | "
            f"{expense['description']} | {format_money(expense['amount_cents'])}"
        )


def show_monthly_summary(data, year=None, month=None):
    """Print this month's total, expense-description totals, and budget comparison."""
    today = date.today()
    year = year or today.year
    month = month or today.month
    expenses = get_monthly_expenses(data["expenses"], year, month)
    total_cents = sum(expense["amount_cents"] for expense in expenses)

    print(f"Spending for {year:04d}-{month:02d}: {format_money(total_cents)}")
    description_totals = {}
    for expense in expenses:
        description = expense["description"]
        description_totals[description] = (
            description_totals.get(description, 0) + expense["amount_cents"]
        )
    if description_totals:
        print("By description:")
        for description, amount_cents in sorted(description_totals.items()):
            print(f"  {description}: {format_money(amount_cents)}")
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
    """Ask repeatedly until the user selects an expense description."""
    while True:
        print("Choose an expense description:")
        for number, description in enumerate(EXPENSE_DESCRIPTIONS, start=1):
            print(f"  {number}. {description}")
        choice = input("Description number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(EXPENSE_DESCRIPTIONS):
            return EXPENSE_DESCRIPTIONS[int(choice) - 1]
        print("Please enter a number from the expense description list.")


def prompt_expense_date():
    """Ask repeatedly for the date the expense occurred."""
    while True:
        date_text = input("Date expense occurred (YYYY-MM-DD): ").strip()
        try:
            expense_date = date.fromisoformat(date_text)
        except ValueError:
            print("Please enter a valid date in YYYY-MM-DD format.")
            continue
        if expense_date.isoformat() == date_text:
            return expense_date
        print("Please enter a valid date in YYYY-MM-DD format.")


def prompt_frequency():
    """Ask repeatedly until the user selects a recurrence frequency."""
    while True:
        print("How often does this expense recur?")
        for number, frequency in enumerate(FREQUENCIES, start=1):
            print(f"  {number}. {frequency}")
        choice = input("Frequency number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(FREQUENCIES):
            return FREQUENCIES[int(choice) - 1]
        print("Please choose 1 for One-time, 2 for Monthly, or 3 for Yearly.")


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
            frequency = prompt_frequency()
            description = prompt_description()
            expense_date = prompt_expense_date()
            amount_cents = prompt_amount("Amount: $")
            add_expense(
                data,
                description,
                amount_cents,
                expense_date=expense_date,
                frequency=frequency,
            )
            save_data(data)
            if frequency == "Monthly":
                print("Expense saved with 11 recurring charges.")
            else:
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
