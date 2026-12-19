from frontend.api_store import APIStore
from datetime import date
from decimal import Decimal

import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px

from backend.models import Expense

from backend.utils import (
    validate_amount,
    validate_category,
    validate_description,
    validate_date,
    parse_expense_date,
    is_duplicate
)

from backend.demo_store import DemoStore


def make_local_store():
    """Use the real MySQL backend only for the original local application."""
    from types import SimpleNamespace
    from backend.storage import load_budget, save_budget
    from backend.database import insert_expense, load_expenses, update_expense, delete_expense
    from backend.sql_analytics import (
        sql_expense_statistics, sql_category_spending, sql_monthly_spending,
        sql_median_expense, sql_mom_growth
    )

    return SimpleNamespace(
        load_expenses=load_expenses,
        insert_expense=insert_expense,
        update_expense=update_expense,
        delete_expense=delete_expense,
        load_budget=load_budget,
        save_budget=save_budget,
        expense_statistics=sql_expense_statistics,
        category_spending=sql_category_spending,
        monthly_spending=sql_monthly_spending,
        median_expense=sql_median_expense,
        mom_growth=sql_mom_growth
    )


# Dashboard

def dashboard(store):

    st.title("Financial Overview")

    st.caption("All recorded expenses")

    stats = store.expense_statistics()

    category_data = store.category_spending()

    monthly_data = store.monthly_spending()

    # KPI Cards

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Spending",
        f"₹{stats['total_spending']:,.2f}"
    )

    col2.metric(
        "Transactions",
        stats["total_transactions"]
    )

    col3.metric(
        "Average Expense",
        f"₹{(stats['average_expense'] or 0):,.2f}"
    )

    col4.metric(
        "Highest Expense",
        f"₹{(stats['highest_expense'] or 0):,.2f}"
    )

    st.divider()

    left, right = st.columns([3, 2])

    # Monthly Trend

    with left:

        with st.container(border=True):

            st.subheader("Spending Trend")

            if monthly_data:

                monthly_df = pd.DataFrame(
                    list(monthly_data.items()),
                    columns=["Month", "Amount"]
                )

                monthly_df = monthly_df.sort_values("Month")
                monthly_df["Amount"] = monthly_df["Amount"].astype(float)

                fig = px.area(
                    monthly_df,
                    x="Month",
                    y="Amount",
                    color_discrete_sequence=["#0F766E"]
                )

                fig.update_traces(
                    mode="lines+markers",
                    line=dict(width=3),
                    fillcolor="rgba(15,118,110,0.12)"
                )

                fig.update_layout(
                    height=320,
                    margin=dict(l=10, r=10, t=15, b=10),
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                    xaxis_title=None,
                    yaxis_title="Spending (₹)",
                    font=dict(color="#475569")
                )

                st.plotly_chart(
                    fig,
                    theme=None,
                    config={"displayModeBar": False}
                )

            else:

                st.info("No expenses available")

    # Category Breakdown

    with right:

        with st.container(border=True):

            st.subheader("Spending Breakdown")

            if category_data:

                category_df = pd.DataFrame(
                    list(category_data.items()),
                    columns=["Category", "Amount"]
                )

                category_df["Amount"] = category_df["Amount"].astype(float)

                fig = px.pie(
                    category_df,
                    names="Category",
                    values="Amount",
                    hole=0.65,

                    color_discrete_sequence=[
                        "#0F766E",
                        "#0891B2",
                        "#6366F1",
                        "#F59E0B",
                        "#94A3B8",
                        "#EC4899"
                    ]
                )

                fig.update_traces(
                    textposition="inside",
                    textinfo="percent"
                )

                fig.update_layout(
                    height=320,
                    margin=dict(l=10, r=10, t=15, b=10),
                    paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#475569"),
                    legend=dict(
                        orientation="h",
                        y=-0.1
                    )
                )

                st.plotly_chart(
                    fig,
                    theme=None,
                    config={"displayModeBar": False}
                )

            else:

                st.info("No expenses available")

    # Recent Transactions

    st.subheader("Recent Transactions")

    expenses = store.load_expenses()

    if expenses:

        df = pd.DataFrame([
            expense.to_dict()
            for expense in expenses
        ])

        df["date"] = df["date"].map(parse_expense_date)

        df = df.sort_values(
            "date",
            ascending=False
        ).head(5)

        df["date"] = df["date"].map(lambda value: value.strftime("%d-%m-%Y"))
        df["amount"] = df["amount"].astype(float)

        st.dataframe(
            df[[
                "date",
                "category",
                "description",
                "amount"
            ]],

            hide_index=True,

            column_config={
                "date": "Date",
                "category": "Category",
                "description": "Description",
                "amount": st.column_config.NumberColumn(
                    "Amount",
                    format="₹%.2f"
                )
            }
        )

    else:

        st.info("No transactions available")


# Add Expense

def add_expense_page(store):

    st.title("Add Expense")

    with st.form("add_expense_form"):
        
        expense_date = st.date_input(
        "Expense Date",
        min_value=date(1000, 1, 1),
        max_value=date(9999, 12, 31),
        format="DD-MM-YYYY"
)

        category = st.text_input("Category")

        description = st.text_area("Description")

        amount = st.text_input("Amount (₹)")

        allow_duplicate = st.checkbox(
            "Allow saving a possible duplicate"
        )

        submitted = st.form_submit_button(
            "Save Expense"
        )

    if submitted:

        try:

            date_text = validate_date(
                expense_date.strftime("%d-%m-%Y")
            )

            category = validate_category(category)

            description = validate_description(
                description
            )

            amount = validate_amount(amount)

            expense = Expense(
                date_text,
                category,
                description,
                amount
            )

            expenses = store.load_expenses()

            if is_duplicate(expense, expenses):

                if not allow_duplicate:

                    st.warning(
                        "Possible duplicate expense detected"
                    )

                    return

            if isinstance(store, APIStore):

                store.insert_expense(
                  expense,
                  allow_duplicate=allow_duplicate
    )

            else:

                store.insert_expense(expense)

            st.success("Expense added successfully")

        except ValueError as e:

            st.error(str(e))


# View and Search Expenses

def view_expenses_page(store):

    st.title("Expense Transactions")

    expenses = store.load_expenses()

    if not expenses:

        st.info("No expenses available")
        return

    data = [
        expense.to_dict()
        for expense in expenses
    ]

    df = pd.DataFrame(data)

    df["date"] = df["date"].map(parse_expense_date)

    st.subheader("Filter Expenses")

    col1, col2, col3 = st.columns(3)

    # Date filter

    with col1:

        date_range = st.date_input(
            "Select Date Range",

            value=(
                df["date"].min(),
                df["date"].max()
            ),
            min_value=min(df["date"].min(), date.today()),
            max_value=max(df["date"].max(), date.today())
        )

    # Category filter

    with col2:

        categories = st.multiselect(
            "Select Categories",

            options=sorted(
                df["category"].unique()
            )
        )

    # Search filter

    with col3:

        search = st.text_input(
            "Search Expenses"
        ).strip().lower()

    col4, col5 = st.columns(2)

    with col4:

        minimum_amount = st.number_input(
            "Minimum Amount",
            min_value=0.0,
            value=0.0
        )

    with col5:

        maximum_amount = st.number_input(
            "Maximum Amount",
            min_value=0.0,

            value=float(df["amount"].max())
        )

    if minimum_amount > maximum_amount:

        st.warning(
            "Minimum amount cannot exceed maximum amount"
        )

        return

    # Apply filters

    filtered_df = df.copy()

    if len(date_range) == 2:

        start_date, end_date = date_range

        filtered_df = filtered_df[
            (filtered_df["date"] >= start_date)
            &
            (filtered_df["date"] <= end_date)
        ]

    if categories:

        filtered_df = filtered_df[
            filtered_df["category"].isin(categories)
        ]

    if search:

        filtered_df = filtered_df[
            filtered_df["category"].str.contains(
                search, case=False, regex=False, na=False
            )
            |
            filtered_df["description"].str.contains(
                search, case=False, regex=False, na=False
            )
        ]

    filtered_df = filtered_df[
        (filtered_df["amount"] >= Decimal(str(minimum_amount)))
        &
        (filtered_df["amount"] <= Decimal(str(maximum_amount)))
    ]

    # Display filtered KPIs

    st.divider()

    first, second = st.columns(2)

    first.metric(
        "Matching Transactions",
        len(filtered_df)
    )

    second.metric(
        "Filtered Spending",
        f"₹{filtered_df['amount'].sum():,.2f}"
    )

    if filtered_df.empty:

        st.info("No matching expenses found")
        return

    # Display transactions

    display_df = filtered_df.copy()

    display_df["date"] = display_df["date"].map(
        lambda value: value.strftime("%d-%m-%Y")
    )
    display_df["amount"] = display_df["amount"].astype(float)

    st.dataframe(
        display_df,
        hide_index=True
    )

    # CSV Export

    export_df = display_df.copy()
    export_df["amount"] = filtered_df["amount"].map(lambda amount: f"{amount:.2f}")

    for column in ["id", "category", "description"]:

        export_df[column] = export_df[column].map(
            lambda value: "'" + value
            if isinstance(value, str)
            and value.lstrip().startswith(
                ("=", "+", "-", "@")
            )
            else value
        )

    csv_data = export_df.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="Download CSV Report",
        data=csv_data,
        file_name="expense_report.csv",
        mime="text/csv"
    )
    

# Select Expense

def select_expense(expenses):

    expense_map = {
        expense.id: expense
        for expense in expenses
    }

    selected_id = st.selectbox(

        "Select Expense",

        options=list(expense_map.keys()),

        format_func=lambda expense_id: (
            f"{expense_map[expense_id].date} | "
            f"{expense_map[expense_id].category} | "
            f"₹{expense_map[expense_id].amount:.2f} | "
            f"{expense_id}"
        )
    )

    return expense_map[selected_id]


# Edit Expense

def edit_expense_page(store):

    st.title("Edit Expense")

    expenses = store.load_expenses()

    if not expenses:

        st.info("No expenses available")

        return

    expense = select_expense(expenses)

    st.write(f"Category: {expense.category}")

    st.write(f"Description: {expense.description}")

    st.write(f"Current Amount: ₹{expense.amount:.2f}")

    with st.form(f"edit_{expense.id}"):

        new_amount = st.text_input(
            "New Amount",
            value=f"{expense.amount:.2f}"
        )

        submitted = st.form_submit_button(
            "Update Expense"
        )

    if submitted:

        try:

            new_amount = validate_amount(new_amount)

            affected_rows = store.update_expense(
                expense.id,
                new_amount
            )

            if affected_rows == 0:

                st.warning(
                    "Expense not found or amount unchanged"
                )

            else:

                st.session_state["notice"] = (
                    "Expense updated successfully"
                )

                st.rerun()

        except ValueError as e:

            st.error(str(e))


# Delete Expense

def delete_expense_page(store):

    st.title("Delete Expense")

    expenses = store.load_expenses()

    if not expenses:

        st.info("No expenses available")

        return

    expense = select_expense(expenses)

    st.write(f"Category: {expense.category}")

    st.write(f"Description: {expense.description}")

    st.write(f"Amount: ₹{expense.amount:.2f}")

    st.warning(
        "Deleting this expense cannot be undone."
    )

    with st.form(f"delete_{expense.id}"):

        confirm = st.checkbox(
            "I confirm that I want to delete this expense"
        )

        submitted = st.form_submit_button(
            "Delete Expense"
        )

    if submitted:

        if not confirm:

            st.warning("Please confirm the deletion")

            return

        affected_rows = store.delete_expense(expense.id)

        if affected_rows == 0:

            st.warning("Expense not found")

        else:

            st.session_state["notice"] = (
                "Expense deleted successfully"
            )

            st.rerun()
# Budget Management

def budget_history(store, budgets):

    st.subheader("Budget History")

    if not budgets:
        st.info("No budget history yet.")
        return

    target = st.selectbox(
        "Select budget to delete",
        sorted(budgets, reverse=True),
        format_func=lambda month: f"{month} — ₹{budgets[month]:,.2f}",
        key="budget_delete_month"
    )

    st.caption("Deleting a budget removes only its monthly limit. Recorded expenses are not deleted.")

    with st.form(f"delete_budget_{target}", clear_on_submit=True):

        confirm = st.checkbox(
            f"I confirm that I want to delete the budget for {target}"
        )

        cancel_col, delete_col = st.columns(2)

        with cancel_col:
            st.form_submit_button("Cancel")

        with delete_col:
            submitted = st.form_submit_button("Delete Budget")

    if not submitted:
        return

    if not confirm:
        st.warning("Please confirm the budget deletion")
        return

    if hasattr(store, "delete_monthly_budget"):
        affected_rows = store.delete_monthly_budget(target)
    else:
        # Demo and original local storage both save a complete budget mapping.
        updated_budgets = dict(budgets)
        del updated_budgets[target]
        store.save_budget(updated_budgets)
        affected_rows = 1

    if affected_rows == 0:
        st.warning("Budget not found. Refresh to see the latest budget history.")
        return

    st.session_state["notice"] = f"Budget for {target} deleted successfully"
    st.rerun()


def budget_page(store):

    st.title("Monthly Budget Management")

    budgets = store.load_budget()

    selected_date = st.date_input(
        "Select Budget Month", min_value=date(1000, 1, 1),
        max_value=date(9999, 12, 31)
    )

    month = selected_date.strftime("%Y-%m")

    with st.form("budget_form"):

        budget_amount = st.text_input(
            "Monthly Budget Amount (₹)"
        )

        submitted = st.form_submit_button(
            "Save Monthly Budget"
        )

    if submitted:

        try:

            amount = validate_amount(budget_amount)

            if hasattr(store, "save_monthly_budget"):

               store.save_monthly_budget(month, amount)
               budgets = store.load_budget()

            else:

               updated_budgets = {**budgets, month: amount}
               store.save_budget(updated_budgets)
               budgets = updated_budgets
            
            st.success("Monthly budget saved successfully")
            
        except ValueError as e:
    
            st.error(str(e))

        except OSError as e:

            st.error(f"Unable to save budget: {e}")

    st.divider()

    budget_history(store, budgets)

    st.divider()

    st.subheader(f"Budget Report - {month}")

    if month not in budgets:

        st.info("No budget set for this month")

        return

    monthly_spending = store.monthly_spending()

    budget = budgets[month]

    if budget <= 0:

        st.error("Saved budget must be greater than zero")

        return

    spent = monthly_spending.get(month, Decimal("0.00"))

    remaining = budget - spent

    usage = (spent / budget) * 100

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Monthly Budget",
        f"₹{budget:,.2f}"
    )

    col2.metric(
        "Total Spent",
        f"₹{spent:,.2f}"
    )

    col3.metric(
        "Remaining Budget",
        f"₹{remaining:,.2f}"
    )

    col4.metric(
        "Budget Utilization",
        f"{usage:.2f}%"
    )

    st.progress(float(min(usage / 100, Decimal("1"))))

    if spent > budget:

        st.error("Over Budget")

    elif spent == budget:

        st.warning("Budget Fully Utilized")

    elif usage >= 80:

        st.warning("Approaching Budget Limit")

    else:

        st.success("Within Budget")


# Advanced Analytics

def advanced_analytics_page(store):

    st.title("Advanced Expense Analytics")

    stats = store.expense_statistics()

    if stats["total_transactions"] == 0:

        st.info("No expenses available")

        return

    median = store.median_expense()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Median Expense",
        f"₹{median:,.2f}"
    )

    col2.metric(
        "Lowest Expense",
        f"₹{stats['lowest_expense']:,.2f}"
    )

    col3.metric(
        "Spending Range",
        f"₹{stats['spending_range']:,.2f}"
    )

    st.divider()

    st.subheader("Month-over-Month Growth")

    results = store.mom_growth()

    if not results:

        st.info("At least two months are required")

        return

    df = pd.DataFrame(results)

    df["growth"] = pd.to_numeric(df["growth"])
    for column in ["current_spending", "previous_spending"]:
        df[column] = pd.to_numeric(df[column])

    st.dataframe(
        df,
        hide_index=True
    )

    chart_data = df.dropna(subset=["growth"])

    if not chart_data.empty:

        st.bar_chart(
            chart_data,
            x="current_month",
            y="growth",
            y_label="Growth (%)"
        )

    else:

        st.info("No valid consecutive-month comparisons")


def main(demo=False, configure_page=True, store=None):

    if configure_page:
        st.set_page_config(
            page_title="FinTrack",
            page_icon="💰",
            layout="wide"
        )
    st.markdown("""
    <style>

        .block-container {
            max-width: 1450px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        [data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 16px;
            padding: 20px;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
        }

        [data-testid="stMetricValue"] {
            color: #0F172A;
            font-weight: 700;
        }

        [data-testid="stSidebar"] {
            border-right: 1px solid #E2E8F0;
        }

        [data-testid="stForm"] {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 16px;
            padding: 24px;
        }

        .stButton > button,
        .stDownloadButton > button,
        .stFormSubmitButton > button {
            border-radius: 10px;
            font-weight: 600;
        }

    </style>
    """, unsafe_allow_html=True)

    # Sidebar navigation

    st.sidebar.title("💰 FinTrack")

    st.sidebar.divider()

    if store is not None:

       st.sidebar.caption("Personal Workspace")

    elif demo:
        st.sidebar.caption("Portfolio demo • synthetic data")
        if "fintrack_demo_store" not in st.session_state:
            st.session_state["fintrack_demo_store"] = DemoStore()
        if st.sidebar.button("Reset sample data"):
            st.session_state["fintrack_demo_store"] = DemoStore()
            st.session_state.pop("notice", None)
        store = st.session_state["fintrack_demo_store"]
        st.info("Sample-data demo. Explore all features using fictional records. "
                "Changes are temporary and isolated to your session; do not enter private information.")
    else:
        store = make_local_store()


    page = st.sidebar.radio(
        "Navigation",
        [
            "Dashboard",
            "Add Expense",
            "View Expenses",
            "Edit Expense",
            "Delete Expense",
            "Budget Management",
            "Advanced Analytics"
        ]
    )


    if "notice" in st.session_state:
        st.success(st.session_state.pop("notice"))

    # Application Navigation

    try:

        if page == "Dashboard":
            dashboard(store)

        elif page == "Add Expense":
            add_expense_page(store)

        elif page == "View Expenses":
            view_expenses_page(store)

        elif page == "Edit Expense":
            edit_expense_page(store)

        elif page == "Delete Expense":
            delete_expense_page(store)

        elif page == "Budget Management":
            budget_page(store)

        elif page == "Advanced Analytics":
            advanced_analytics_page(store)

    except mysql.connector.Error as e:

        st.error(f"Database operation failed: {e}")

    except (ValueError, OSError) as e:
        st.error(f"Unable to load or process data: {e}")


if __name__ == "__main__":
    main()

