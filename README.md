# FinTrack — Personal Expense & Budget Management System

FinTrack is a cloud-based expense tracking and financial analytics
application built using Python, FastAPI, Streamlit and TiDB Cloud.

## Live Application

- [FinTrack Web App](https://fintrack-tabish.streamlit.app/)
- [REST API Documentation](https://fintrack-o2it.onrender.com/docs)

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

## Technology Stack

| Component | Technology |
|---|---|
| Programming | Python, OOP |
| Frontend | Streamlit |
| Backend | FastAPI, REST API |
| Database | MySQL, TiDB Cloud |
| Analytics | SQL, Pandas |
| Visualization | Plotly |
| Authentication | Argon2, Bearer Tokens |
| Email Verification | Brevo API |
| Testing | unittest, GitHub Actions |
| Deployment | Render, Streamlit Community Cloud |
| Version Control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    U[User] --> F[Streamlit Frontend]
    F --> A[FastAPI Backend]
    A --> T[TiDB Cloud Database]
    A --> E[Brevo Email Service]
    F --> D[Temporary Demo Store]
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

## Security Features

- Argon2 password hashing
- Email OTP verification
- Expiring authentication sessions
- Rate limiting
- Parameterized SQL queries
- TLS database connections
- Restricted application database permissions
- Environment-based credential management

## Performance Optimization

- Database connection pooling
- SQL-side aggregation
- Indexed database queries
- Reduced redundant authentication requests
- Modular backend architecture

## Run Locally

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
- Automated CI using Python 3.12 and 3.14

## Limitations

- Free cloud hosting may introduce cold-start delays.
- Password recovery and receipt OCR are future improvements.
- This application is a portfolio project, not a banking platform.

## Developer

Tabish Ahmad

[GitHub](https://github.com/tabishahmad17)