# FinTrack — Personal Expense & Budget Management System

FinTrack is a Python application for recording expenses, tracking monthly budgets and analyzing spending patterns. It provides a Streamlit web dashboard and a command-line interface backed by a shared MySQL expense database.

## Features

- Add, view, search, edit the amount of, and delete expenses using unique IDs.
- Validate dates, categories, descriptions and monetary amounts; warn about possible duplicate expenses.
- Track monthly budgets, remaining budget and utilization.
- Calculate total, mean, median, minimum, maximum, range and monthly growth.
- Execute SQL-based reports using aggregation, CTEs and window functions.
- Filter expense records by date, category, amount and search text; export filtered reports as CSV.
- Migrate legacy CSV or JSON records into MySQL.
- Run unit, mock and database integration tests.

## Technology stack

| Layer | Technology |
| --- | --- |
| Web interface | Streamlit, Plotly |
| Application logic | Python, OOP |
| Database | MySQL 8.0+ |
| Database connectivity | mysql-connector-python |
| Analysis and filters | SQL, Pandas |
| Legacy files and budgets | CSV, JSON |
| Configuration | python-dotenv |
| Testing | unittest, unittest.mock |

## Architecture

```mermaid
flowchart TD
    A[Streamlit app.py] --> D[database.py]
    A --> E[sql_analytics.py]
    A --> F[utils.py]
    A --> S[storage.py]
    B[CLI main.py] --> C[operations.py]
    B --> E
    B --> G[budget.py]
    C --> F
    C --> D
    G --> S
    G --> H[analytics.py]
    D --> M[(MySQL expenses)]
    E --> D
    S --> J[Budget JSON]
    S --> L[Legacy CSV and JSON]
    S --> O[Expense model]
    D --> O
```

The database layer uses parameterized statements, commits, rollback and resource cleanup. SQL-based analytics reduce application-side aggregation. The local web filters currently load records and use Pandas.

## Project structure

FinTrack/
│
├── backend/
│   ├── __init__.py
│   ├── analytics.py
│   ├── budget.py
│   ├── database.py
│   ├── models.py
│   ├── operations.py
│   ├── sql_analytics.py
│   ├── storage.py
│   └── utils.py
│
├── tests/
│   ├── __init__.py
│   ├── test_analytics.py
│   ├── test_database.py
│   ├── test_models.py
│   ├── test_operations.py
│   └── test_utils.py
│
├── scripts/
│   ├── __init__.py
│   └── migrate_data.py
│
├── sql/
│   ├── schema.sql
│   └── test_schema.sql
│
├── data/
│   ├── expense.csv
│   ├── expense.json
│   └── budget.json
│
├── .streamlit/
│   └── config.toml
│
├── app.py
├── main.py
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md

Local files such as `.env`, `expense.csv`, `expense.json` and `budget.json` are intentionally excluded from version control.

## Local setup

1. Install a supported Python version and MySQL Server 8.0 or later. Use the Python version compatible with the packages in your environment.
2. Open the project folder in a terminal. Optionally create and activate a virtual environment (Windows PowerShell):

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```

   If PowerShell blocks activation, use `.venv\Scripts\python.exe` directly. If requirements are missing, install the direct dependencies:

   ```powershell
   python -m pip install mysql-connector-python python-dotenv streamlit pandas plotly
   ```

   Pin the actual installed versions in `requirements.txt` before sharing the repository.

3. In MySQL Workbench, execute `schema.sql` from an administrative connection. Create a dedicated local user (if it does not already exist) and grant only the required permissions. Replace the password placeholder privately before executing:

   ```sql
   CREATE USER 'expense_user'@'localhost' IDENTIFIED BY 'REPLACE_WITH_STRONG_PASSWORD';
   GRANT SELECT, INSERT, UPDATE, DELETE
   ON expense_management.* TO 'expense_user'@'localhost';
   ```

   For an existing user, skip CREATE USER and grant the required permissions if necessary.

4. Copy `.env.example` to `.env` and fill in your own credentials:

   ```dotenv
   DB_HOST=localhost
   DB_USER=expense_user
   DB_PASSWORD="your_private_password"
   DB_NAME=expense_management
   ```

   Never commit `.env` or actual credentials.

5. Run the web application from the project directory:

   ```powershell
   python -m streamlit run app.py
   ```

   Open the local URL printed in the terminal (typically http://localhost:8501).

   To use the CLI instead:

   ```powershell
   python main.py
   ```

## Legacy data migration (optional)

Back up existing CSV and JSON expense files. Confirm that source records have stable, saved IDs. The migration script prefers JSON when available and otherwise reads CSV. Existing database IDs are skipped rather than overwritten.

```powershell
python migrate_data.py
```

Check the migration output and source/target records in MySQL before using the new database. The script commits individual inserts; a partially completed migration can be restarted if IDs are stable.

## Analytical metrics

| Metric | Calculation |
| --- | --- |
| Total spending | SUM(amount) |
| Total transactions | COUNT(*) |
| Average expense | AVG(amount) |
| Median | Average of the one or two middle ranked amounts |
| Spending range | MAX(amount) - MIN(amount) |
| Monthly growth | (Current - Previous) / Previous × 100 |
| Budget utilization | Monthly spending / budget × 100 |

MoM growth is unavailable when the previous calendar month is missing or its total is zero.

## Testing

For unit and mock tests (no database changes):

```powershell
python -m unittest test_utils test_models test_analytics test_operations -v
```

For actual database integration, execute `test_schema.sql` using an administrative connection. It creates a separate test database and grants access to the existing local expense user.

```powershell
python -m unittest test_database -v
```

The integration tests temporarily select the test database and clean up their generated records. Verify the complete suite locally:

```powershell
python -m unittest test_utils test_models test_analytics test_operations test_database -v
```

The planned suite contains 28 tests. The two database integration tests were observed to pass during development; the full suite and end-to-end Streamlit workflows should be rechecked before publication.

## Limitations and future improvements

- Designed for local, single-user use; no authentication or user-level isolation is implemented. Do not expose the current app publicly with real financial data.
- Expenses are stored in MySQL; monthly budgets are stored in a local JSON file.
- Amount editing is supported; editing other fields is a future improvement.
- Input validation uses Decimal for precision checks, but the existing Python model and some analytics use floats; a consistent Decimal representation is a future improvement.
- Deployment requires a reachable database, secure credentials, access controls and a persistent budget storage strategy.
- Future extensions: authentication, multi-user architecture, SQL-side filtering, receipt OCR and REST API.

## Author

Tabish Ahmad — Python development and data analytics portfolio project.

GitHub: https://github.com/tabishahmad17
