
# Personal Finance Manager (Project ID: UY6758GH)

Command-line Personal Finance Management Application built with Python and SQLite.

## Features
- User registration & authentication
- Add / update / delete income & expenses with categories
- Monthly & yearly reports (total income, expenses, savings)
- Budgeting per category with notifications when exceeded
- Data persistence using SQLite; backup & restore
- Unit tests (pytest)

## Requirements
- Python 3.8+
- modules: sqlite3 (standard), tabulate, pytest (for tests)

## Install
```bash
python -m venv .venv
source .venv/bin/activate      # macOS / Linux
.venv\Scripts\activate       # Windows (PowerShell)
pip install -r requirements.txt
```

## Run
```bash
python main.py --help
# or run interactive menu
python main.py
```

## Project layout
- main.py           # CLI entrypoint / interactive menu
- db.py             # DB connection & migrations
- auth.py           # user registration/login helpers
- models.py         # transaction & budget functions
- backup_restore.py # backup & restore functions
- cli.py            # command-line utilities for non-interactive usage
- tests/            # pytest unit tests
- requirements.txt  # pip dependencies
- README.md         # this file

## Notes
This is a simple, educational app. Don't use for real production storage of secrets.
