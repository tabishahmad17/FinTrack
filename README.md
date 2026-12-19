# FinTrack — Personal Expense & Budget Management System

[![CI tests](https://github.com/tabishahmad17/FinTrack/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/tabishahmad17/FinTrack/actions/workflows/tests.yml)

FinTrack is a cloud-based expense tracking and financial analytics
application built using Python, FastAPI, React, Streamlit and TiDB Cloud.
It provides a modern React web interface and retains the original Streamlit application,
both connected to the same backend.

## Live Application

- **[FinTrack Web App (React)](https://fintrack-web-six-omega.vercel.app/)** — modern interface with light/dark themes
- [Original Streamlit App](https://fintrack-tabish.streamlit.app/) — retained Python-based interface
- [REST API Documentation](https://fintrack-o2it.onrender.com/docs)

## Application Screenshots

### React Dashboard

Screenshots use fictional records and a simulated login, not real personal records.

![FinTrack React dashboard](web-ui/docs/dashboard.jpg)

### React Dark Mode

![FinTrack React dark dashboard](web-ui/docs/dark-dashboard.jpg)

[More React screenshots and setup instructions](web-ui/README.md)

### Original Streamlit Financial Overview

Screenshots from the original public demo using fictional records.

![FinTrack financial overview dashboard](docs/images/financial-overview.jpg)

### Monthly Budget Management

![FinTrack monthly budget report](docs/images/monthly-budget.jpg)

## Core Features

- Email OTP verification and user authentication
- Personal workspace with user-level data isolation
- Expense creation, editing, deletion and searching
- Duplicate expense detection
- Monthly budget management
- Category-wise and monthly spending analysis
- Expense statistics and month-over-month growth
- Interactive dashboards and CSV export
- Public demo with fictional data
- Responsive React dashboard with animations, chart filters, transaction pagination and light/dark modes

## Technology Stack

| Component | Technology |
|---|---|
| Programming | Python, OOP |
| Frontend | React, Vite, JavaScript, CSS; original Streamlit interface |
| Backend | FastAPI, REST API |
| Database | MySQL, TiDB Cloud |
| Analytics | SQL, Pandas |
| Visualization | Recharts (React), Plotly (Streamlit) |
| UI & Animation | Lucide Icons, Motion |
| Authentication | Argon2, Bearer Tokens |
| Email Verification | Brevo API |
| Testing | unittest, Node.js test runner, Playwright, GitHub Actions |
| Deployment | Vercel (React), Render (API), Streamlit Community Cloud |
| Version Control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    U[User] --> R[React Frontend - Vercel]
    U --> F[Streamlit Frontend - Community Cloud]
    R -->|Same-origin API proxy| A[FastAPI Backend - Render]
    F -->|REST API| A
    A --> T[TiDB Cloud Database]
    A --> E[Brevo Email Service]
    R --> D[In-memory demo data]
    F --> S[Temporary demo store]
```

## Database Design

- users
- user_expenses
- user_budgets
- auth_sessions
- auth_rate_limits
- email_verifications

The workspace uses relational tables, foreign keys, indexes
and user-specific queries to isolate personal records.


### Entity Relationship Diagram

```mermaid
erDiagram
    users ||--o{ user_expenses : owns
    users ||--o{ user_budgets : sets
    users ||--o{ auth_sessions : has
    users {
        bigint user_id PK
        varchar email UK
        varchar password_hash
        timestamp created_at
    }
    user_expenses {
        varchar id PK
        bigint user_id FK
        date expense_date
        varchar category
        varchar description
        decimal amount
    }
    user_budgets {
        bigint user_id PK, FK
        date budget_month PK
        decimal amount
    }
    auth_sessions {
        binary token_hash PK
        bigint user_id FK
        datetime created_at
        datetime expires_at
    }
    auth_rate_limits {
        binary bucket_key PK
        bigint window_start PK
        int attempts
    }
    email_verifications {
        varchar email PK
        binary token_hash
        datetime created_at
        datetime expires_at
        int failed_attempts
    }
```

Rate-limit and email-verification records are independent tables without foreign-key relationships in the workspace schema.

## Security Features

- Argon2 password hashing
- Email OTP verification
- Expiring authentication sessions
- Rate limiting
- Parameterized SQL queries
- TLS database connections
- Restricted application database permissions
- Environment-based credential management
- Automatic cleanup of expired sessions, OTP records and old rate-limit records
- React bearer tokens held in memory; page reload requires signing in again

## Performance Optimization

- Database connection pooling
- SQL-side aggregation
- Indexed database queries
- Reduced redundant authentication requests
- Modular backend architecture
- SQL-based duplicate detection using `EXISTS` instead of loading all user expenses

## API Monitoring & Reliability

- [Health endpoint](https://fintrack-o2it.onrender.com/health) for backend availability
- [Readiness endpoint](https://fintrack-o2it.onrender.com/ready) for database connectivity
- Database cleanup at backend startup and every 24 hours while running
- Version-pinned direct dependencies
- Centralized API error handling and simplified frontend request exception handling

## Run Locally

### React frontend

Requires Node.js 22.12 or newer. From the repository root:

```bash
cd web-ui
npm ci
npm run dev
```

The demo uses local sample data. The personal workspace calls the deployed Render API through Vite's proxy. No database credentials or email API keys are needed in the React frontend. See [web-ui/README.md](web-ui/README.md) for details.

### Python backend and original Streamlit frontend

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

For the personal workspace, configure the database using
`sql/workspace_schema.sql` and the environment variables
documented in `.env.example`.

Start the backend:

```bash
python -m uvicorn backend.api:app --port 8000
```

Start the frontend in a separate terminal:

```bash
python -m streamlit run demo_app.py
```

The public demo can also run without database credentials.

The original local MySQL dashboard, CLI and CSV/JSON
migration utilities remain available.

## Testing

- Unit testing
- Database integration testing
- Streamlit smoke testing
- Session validation and user isolation checks
- 51 existing automated tests passed locally
- Automated Python CI has passed on Python 3.12 and 3.14
- React: 5 unit tests and 4 Playwright browser tests passed locally; authentication API responses are mocked in automated browser tests
- React production build passed; live demo and personal workspace login verified

## Limitations

- Free cloud hosting may introduce cold-start delays; initial API requests can fail until the backend wakes up.
- React frontend is currently deployed manually; Git-based automatic deployment is not yet configured.
- Password recovery and receipt OCR are future improvements.
- This application is a portfolio project, not a banking platform.

## Developer

Tabish Ahmad

[GitHub](https://github.com/tabishahmad17)
