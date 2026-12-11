# Expense Tracker project instructions

* This repository is a beginner-friendly Python 3 command-line expense tracker.
* Keep reusable tracker behavior in `expense_tracker.py` and keep `main.py` limited to launching `expense_tracker.main()`.
* Use only the Python standard library unless a dependency is explicitly requested.
* Preserve the interactive menu and the existing JSON-on-disk behavior. Runtime data belongs in `expenses.json`; do not commit generated expense data.
* Store monetary values in integer cents, validate them with `Decimal`, and return the existing user-facing `ValueError` messages. Do not introduce floating-point money calculations.
* Use `EXPENSE_DESCRIPTIONS` as the sole expense classification and `FREQUENCIES` for recurrence choices; do not add a separate category field or prompt.
* Save each new expense's recurrence frequency as `One-time`, `Monthly`, or `Yearly`; Monthly creates 11 additional records over the following 11 calendar months, while One-time and Yearly save one record. Keep older records without a frequency readable.
* Prompt for each expense's occurrence date in `YYYY-MM-DD` format and reject invalid dates.
* Treat malformed or incomplete JSON as empty tracker data. Preserve validation for types, ranges, and required fields.
* Put behavior changes in focused `unittest` tests in `test_expense_tracker.py`.
* Use temporary directories and patch `DATA_FILE`, `input`, or `print` where tests need isolation. Do not depend on a real `expenses.json` file or on interactive input.
* Run `python3 -m unittest` after code or test changes. For manual verification, run `python main.py` and exercise the menu.
