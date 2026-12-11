# Expense Tracker project instructions

* This repository is a beginner-friendly Python 3 command-line expense tracker.
* Keep reusable tracker behavior in `expense_tracker.py` and keep `main.py` limited to launching `expense_tracker.main()`.
* Use only the Python standard library unless a dependency is explicitly requested.
* Preserve the interactive menu and the existing JSON-on-disk behavior. Runtime data belongs in `expenses.json`; do not commit generated expense data.
* Store monetary values in integer cents, validate them with `Decimal`, and return the existing user-facing `ValueError` messages. Do not introduce floating-point money calculations.
* Keep the category source in `CATEGORIES` and use existing helpers for parsing, prompting, summaries, loading, and saving data.
* Treat malformed or incomplete JSON as empty tracker data. Preserve validation for types, ranges, and required fields.
* Put behavior changes in focused `unittest` tests in `test_expense_tracker.py`.
* Use temporary directories and patch `DATA_FILE`, `input`, or `print` where tests need isolation. Do not depend on a real `expenses.json` file or on interactive input.
* Run `python3 -m unittest` after code or test changes. For manual verification, run `python main.py` and exercise the menu.
