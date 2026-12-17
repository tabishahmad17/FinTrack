# FinTrack — Personal Expense & Budget Management System

FinTrack is a Python application for recording expenses, tracking monthly budgets and analyzing spending patterns. It provides a Streamlit web dashboard and a command-line interface backed by a shared MySQL expense database.

## Public portfolio demo

The Community Cloud entrypoint is `demo_app.py`. It uses fictional expenses
and a fresh, isolated in-memory store for each visitor, including working add,
edit, delete, filters, charts, monthly budgets and CSV export. It uses the
existing Python analytics for demo data; the local `app.py` and CLI still
use MySQL and the original SQL analytics. No cloud database or credentials
are required for the demo. Changes are temporary and the sidebar reset button
restores the sample data. Do not enter real personal financial information.

Run the demo locally:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run demo_app.py
```

For Streamlit Community Cloud deployment, select this repository, branch
`main`, main file path `demo_app.py`, and Python 3.12. No database secrets are
needed. Use `app.py` only for the private MySQL-backed installation.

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

The database layer uses parameterized statements, commits, rollback and resource cleanup. SQL-based analytics reduce application-side aggregation. The local web filters currently load records and use Pandas. The CLI reloads the shared MySQL data on each relevant action so dashboard edits are reflected.

## Project structure

```text
FinTrack/
├── backend/
│   ├── __init__.py
│   ├── analytics.py
│   ├── budget.py
│   ├── database.py
│   ├── demo_store.py
│   ├── models.py
│   ├── operations.py
│   ├── sql_analytics.py
│   ├── storage.py
│   └── utils.py
├── tests/
│   ├── __init__.py
│   ├── test_analytics.py
│   ├── test_budget.py
│   ├── test_cli.py
│   ├── test_database.py
│   ├── test_demo_app.py
│   ├── test_demo_store.py
│   ├── test_migration.py
│   ├── test_models.py
│   ├── test_operations.py
│   ├── test_storage.py
│   └── test_utils.py
├── scripts/
│   ├── __init__.py
│   └── migrate_data.py
├── sql/
│   ├── schema.sql
│   └── test_schema.sql
├── .github/workflows/tests.yml
├── .streamlit/config.toml
├── app.py
├── demo_app.py
├── main.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

Local files such as `.env` and the entire `data/` directory (`expense.csv`, `expense.json`, `budget.json` and migration backups) are intentionally excluded from version control. The application creates `data/` automatically.

## Local setup

1. Install Python 3.12 or 3.14 and MySQL Server 8.0.16 or later. The CI workflow targets both Python versions.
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

   The requirements specify supported major-version ranges; for an exact reproducible local environment, save a lock file from a verified working installation.

3. In MySQL Workbench, execute `sql/schema.sql` from an administrative connection. Create a dedicated local user (if it does not already exist) and grant only the required permissions. Replace the password placeholder privately before executing:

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

Place legacy records in `data/expense.json` or `data/expense.csv` and back them up. Migration prefers JSON when available and otherwise CSV. Missing IDs are generated and saved to the selected source (with an automatic backup) before database writes; duplicate source IDs are rejected. Existing database IDs are skipped rather than overwritten. Do not reorder or change IDs between migration attempts.

```powershell
python -m scripts.migrate_data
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
python -m unittest tests.test_utils tests.test_models tests.test_analytics tests.test_operations tests.test_storage tests.test_budget tests.test_migration tests.test_cli tests.test_demo_store tests.test_demo_app -v
```

For actual database integration, execute `sql/test_schema.sql` using an administrative connection. It creates a separate test database and grants access to the existing local expense user.

```powershell
python -m unittest tests.test_database -v
```

The integration tests temporarily select the test database and clean up their generated records. Verify the complete suite locally:

```powershell
python -m unittest discover -s tests -v
```

The suite contains 51 tests: 48 non-database tests (including demo store and Streamlit UI smoke tests) and three live MySQL integration tests. GitHub Actions is configured to run the full suite against a disposable MySQL service on Python 3.12 and 3.14. Local integration testing requires the isolated test schema and valid local database credentials. Test status must be confirmed from the actual run; the Streamlit workflows should also be checked manually.

## Limitations and future improvements

- Designed for local, single-user use; no authentication or user-level isolation is implemented. Do not expose the current app publicly with real financial data.
- Expenses are stored in MySQL; monthly budgets are stored in a local JSON file.
- Amount editing is supported; editing other fields is a future improvement.
- Money uses Decimal for validation, persistence and calculations. JSON stores exact decimal strings (older numeric files remain readable); the dashboard converts money to float only for numeric display/chart rendering. Local JSON budgets are written atomically but are not designed for concurrent multi-user writes.
- Deployment requires a reachable database, secure credentials, access controls and a persistent budget storage strategy.
- Future extensions: authentication, multi-user architecture, SQL-side filtering, receipt OCR and REST API.

## Author

Tabish Ahmad — Python development and data analytics portfolio project.

GitHub: https://github.com/tabishahmad17
