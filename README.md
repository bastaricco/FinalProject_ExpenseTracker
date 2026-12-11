# Expense Tracker

## Program plan

1. Keep expenses as a list of records with a date, description, category, and amount.
2. Show a repeating menu so the user can add expenses, review them, see a monthly summary, or set a budget.
3. Check user input before saving it, including amounts and category choices.
4. Calculate monthly and per-category totals, then compare monthly spending with the budget.
5. Save the expenses and budget in a JSON file so they are available next time.

## Run the program

Use Python 3 to start the interactive tracker:

```sh
python3 expense_tracker.py
```

The program creates `expenses.json` in the current directory when data is first saved. It includes sample-free data: add your own expenses and set a monthly budget from the menu.

## Run tests

```sh
python3 -m unittest
```
