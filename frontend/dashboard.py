import streamlit as st
import requests
import pandas as pd
from datetime import date
from decimal import Decimal

from api import login, api_request, API_URL


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Smart Expense Manager",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------- CUSTOM STYLING ----------------



st.markdown("""
<style>
    /* Main background */
    .stApp {
        background-color: #EAF0F8;
        color: #172554;
    }

    .main .block-container {
        color: #172554;
        padding-top: 2rem;
    }

    /* Headings */
    .main h1, .main h2, .main h3 {
        color: #172554 !important;
    }

    .main p, .main label {
        color: #334155;
    }

    /* Navy sidebar */
    [data-testid="stSidebar"] {
        background-color: #172554;
    }

    [data-testid="stSidebar"] * {
        color: white !important;
    }


    /* Sidebar buttons */
    [data-testid="stSidebar"] .stButton button {
        background-color: #FFFFFF !important;
        color: #172554 !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 9px;
        font-weight: 600;
    }

    /* Make button text visible */
    [data-testid="stSidebar"] .stButton button p,
    [data-testid="stSidebar"] .stButton button span {
        color: #172554 !important;
    }

    /* Button hover effect */
    [data-testid="stSidebar"] .stButton button:hover {
        background-color: #DBEAFE !important;
        border-color: #2563EB !important;
    }


    /* Financial metric cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(
            135deg, #FFFFFF, #E0EBFF
        );
        border: 1px solid #C7D8F5;
        border-left: 5px solid #2563EB;
        padding: 22px;
        border-radius: 14px;
        box-shadow: 0 4px 12px rgba(23, 37, 84, 0.06);
        min-height: 120px;
    }

    div[data-testid="stMetricLabel"] {
        color: #475569 !important;
    }

    div[data-testid="stMetricValue"] {
        color: #172554 !important;
        font-weight: 700;
    }

    /* Account and information containers */
    div[data-testid="stAlert"] {
        border-radius: 12px;
    }

    /* Buttons */
    .stButton button {
        border-radius: 9px;
        font-weight: 600;
    }

    /* Dividers */
    hr {
        border-color: #CBD5E1;
    }
</style>
""", unsafe_allow_html=True)


# ---------------- SESSION STATE ----------------

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False


# ---------------- HELPER FUNCTIONS ----------------

def format_currency(value):
    return f"₹{Decimal(str(value)):,.2f}"


# ---------------- AUTHENTICATION PAGE ----------------

def authentication_page():

    st.title("💰 Smart Expense Manager")
    st.caption("Manage your money. Track your spending. Reach your goals.")

    login_tab, register_tab = st.tabs(["Login", "Register"])

    with login_tab:
        st.subheader("Welcome Back")

        with st.form("login_form"):
            email = st.text_input("Email Address")
            password = st.text_input("Password", type="password")

            login_button = st.form_submit_button(
                "Login",
                use_container_width=True,
            )

        if login_button:
            if not email or not password:
                st.warning("Please enter your email and password.")
            else:
                result = login(email, password)

                if result:
                    st.session_state.access_token = result["access_token"]
                    st.session_state.logged_in = True
                    st.rerun()
                else:
                    st.error("Invalid email or password, or API unavailable.")

    with register_tab:
        st.subheader("Create Your Account")

        with st.form("register_form"):
            username = st.text_input("Username")
            reg_email = st.text_input("Email Address")
            reg_password = st.text_input("Password", type="password")
            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
            )

            register_button = st.form_submit_button(
                "Create Account",
                use_container_width=True,
            )

        if register_button:
            if not username or not reg_email or not reg_password:
                st.warning("Please fill in all fields.")
            elif len(username) < 3:
                st.warning("Username must contain at least 3 characters.")
            elif len(reg_password) < 8:
                st.warning("Password must contain at least 8 characters.")
            elif reg_password != confirm_password:
                st.error("Passwords do not match.")
            else:
                try:
                    response = requests.post(
                        f"{API_URL}/auth/register",
                        json={
                            "username": username,
                            "email": reg_email,
                            "password": reg_password,
                        },
                        timeout=10,
                    )

                    if response.status_code == 201:
                        st.success(
                            "Account created successfully! Please log in."
                        )
                    elif response.status_code == 409:
                        st.error("This email is already registered.")
                    else:
                        try:
                            detail = response.json().get(
                                "detail",
                                "Registration failed.",
                            )
                        except ValueError:
                            detail = "Registration failed."

                        st.error(str(detail))

                except requests.RequestException:
                    st.error("Unable to connect to the backend API.")


# ---------------- DASHBOARD ----------------


def show_analytics():

    st.divider()
    st.header("Financial Analytics")
    st.caption("Understand your income and spending patterns.")

    # Select analytics period
    period = st.selectbox(
        "Select time period",
        ["Last 6 Months", "Last 12 Months", "All Time"],
    )

    # Fetch transactions and categories
    transactions = api_request("GET", "/transactions/")
    categories = api_request("GET", "/categories/")

    if transactions is None or categories is None:
        st.error("Unable to load financial analytics.")
        return

    if not transactions:
        st.info(
            "No transactions available yet. "
            "Add some transactions to see your financial analytics."
        )
        return

    # Create category lookup
    category_lookup = {
        category["category_id"]: {
            "name": category["name"],
            "type": category["type"],
        }
        for category in categories
    }

    # Prepare transaction records
    records = []

    for transaction in transactions:

        category = category_lookup.get(transaction["category_id"])

        if category is None:
            continue

        records.append({
            "Date": transaction["transaction_date"],
            "Amount": float(transaction["amount"]),
            "Category": category["name"],
            "Type": category["type"],
        })

    if not records:
        st.info("No categorized transactions available.")
        return

    df = pd.DataFrame(records)

    df["Date"] = pd.to_datetime(df["Date"])

    # Apply selected time period
    today = pd.Timestamp.today().normalize()

    if period == "Last 6 Months":
        start_date = today - pd.DateOffset(months=6)
        df = df[df["Date"] >= start_date]

    elif period == "Last 12 Months":
        start_date = today - pd.DateOffset(months=12)
        df = df[df["Date"] >= start_date]

    if df.empty:
        st.info("No transactions found in this period.")
        return

    # ---------------- INCOME VS EXPENSES ----------------

    st.subheader("Income vs Expenses")

    monthly_data = df.copy()

    monthly_data["Month"] = (
        monthly_data["Date"].dt.to_period("M").astype(str)
    )

    monthly_summary = (
        monthly_data.groupby(["Month", "Type"])["Amount"]
        .sum()
        .unstack(fill_value=0)
    )

    for transaction_type in ["income", "expense"]:
        if transaction_type not in monthly_summary.columns:
            monthly_summary[transaction_type] = 0.0

    monthly_summary = monthly_summary.sort_index()

    monthly_summary = monthly_summary.rename(
        columns={
            "income": "Income",
            "expense": "Expenses",
        }
    )

    st.bar_chart(
        monthly_summary[["Income", "Expenses"]],
        color=["#16A34A", "#DC2626"],
        height=350,
        stack=False,
    )

    # ---------------- CATEGORY-WISE EXPENSES ----------------

    st.divider()
    st.subheader("Category-wise Expenses")

    expense_data = df[df["Type"] == "expense"]

    if not expense_data.empty:

        category_summary = (
            expense_data.groupby("Category")["Amount"]
            .sum()
            .sort_values(ascending=False)
        )

        col1, col2 = st.columns([3, 2])

        with col1:
            st.bar_chart(
                category_summary,
                horizontal=True,
                color="#2563EB",
                height=350,
            )

        with col2:
            st.markdown("**Spending Breakdown**")

            for category, amount in category_summary.items():
                st.write(f"**{category}**")
                st.write(f"₹{amount:,.2f}")

    else:
        st.info("No expenses recorded in this period.")

    # ---------------- MONTHLY EXPENSE TREND ----------------

    st.divider()
    st.subheader("Monthly Expense Trend")

    if not expense_data.empty:

        expense_trend = (
            expense_data.assign(
                Month=expense_data["Date"].dt.to_period("M").astype(str)
            )
            .groupby("Month")["Amount"]
            .sum()
            .sort_index()
        )
        if len(expense_trend) == 1:
            st.info(
                "You currently have transaction data for only one month. "
                "Add transactions in other months to see your spending trend."
            )

            month = expense_trend.index[0]
            amount = expense_trend.iloc[0]

            st.metric(
                f"Expenses in {month}",
                format_currency(amount)
            )

        else:
            st.line_chart(
                expense_trend,
                color="#DC2626",
                height=300,
            )

    else:
        st.info("No expense history available.")

    # ---------------- ANALYTICS SUMMARY ----------------

    st.divider()
    st.subheader("Period Summary")

    total_income = df.loc[
        df["Type"] == "income", "Amount"
    ].sum()

    total_expenses = df.loc[
        df["Type"] == "expense", "Amount"
    ].sum()

    net_savings = total_income - total_expenses

    col1, col2, col3 = st.columns(3)

    col1.metric("Income", f"₹{total_income:,.2f}")
    col2.metric("Expenses", f"₹{total_expenses:,.2f}")
    col3.metric("Net Savings", f"₹{net_savings:,.2f}")

def show_dashboard(profile):

    st.title("Dashboard")
    st.caption("Here's an overview of your financial activity.")

    # Retrieve dashboard summary from FastAPI.
    summary = api_request("GET", "/dashboard/summary")

    if summary is None:
        st.warning("Unable to load dashboard information.")
        return

    # ---------------- SUMMARY CARDS ----------------

    st.subheader("Financial Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="Total Balance",
            value=format_currency(summary["total_balance"]),
        )

    with col2:
        st.metric(
            label="Total Income",
            value=format_currency(summary["total_income"]),
        )

    with col3:
        st.metric(
            label="Total Expenses",
            value=format_currency(summary["total_expenses"]),
        )

    with col4:
        st.metric(
            label="Net Savings",
            value=format_currency(summary["net_savings"]),
            delta=format_currency(summary["net_savings"]),
        )

    st.divider()

    # ---------------- ACCOUNT BALANCES ----------------

    st.subheader("Your Accounts")

    accounts = summary.get("accounts", [])

    if accounts:
        account_columns = st.columns(min(len(accounts), 3))

        for index, account in enumerate(accounts):
            with account_columns[index % len(account_columns)]:
                st.markdown(f"**{account['account_name']}**")
                st.metric(
                    label="Current Balance",
                    value=format_currency(account["current_balance"]),
                )
                st.caption(
                    f"Initial balance: "
                    f"{format_currency(account['initial_balance'])}"
                )
    else:
        st.info(
            "You haven't created any accounts yet. "
            "Your account balances will appear here."
        )

    st.divider()

    # ---------------- QUICK INFORMATION ----------------

    st.subheader("Quick Overview")

    info_col1, info_col2 = st.columns(2)

    with info_col1:
        st.markdown("**Income and Expenses**")
        if Decimal(str(summary["total_income"])) == 0 and Decimal(str(summary["total_expenses"])) == 0:
            st.info("No financial transactions recorded yet.")
        else:
            st.write(f"Income: {format_currency(summary['total_income'])}")
            st.write(f"Expenses: {format_currency(summary['total_expenses'])}")

    with info_col2:
        st.markdown("**Savings Performance**")
        savings = Decimal(str(summary["net_savings"]))

        if savings > 0:
            st.success(f"You have saved {format_currency(savings)}.")
        elif savings < 0:
            st.warning(
                f"Your expenses exceed your income by "
                f"{format_currency(abs(savings))}."
            )
        else:
            st.info("Your net savings are currently zero.")

    st.caption(
        f"Logged in as {profile['username']} "
        f"({profile['email']})"
    )

    show_analytics()

# ---------------- ACCOUNTS PAGE ----------------

def show_accounts():

    st.title("💳 Accounts")
    st.caption("Manage your bank accounts, wallets and savings.")

    # Fetch account information
    accounts = api_request("GET", "/accounts/")
    summary = api_request("GET", "/dashboard/summary")

    if accounts is None or summary is None:
        st.error("Unable to load account information.")
        return

    # Map account IDs to their calculated current balances
    balance_lookup = {
        account["account_id"]: account["current_balance"]
        for account in summary.get("accounts", [])
    }

    # ---------------- ACCOUNT SUMMARY ----------------

    st.subheader("Your Accounts")

    if accounts:

        columns = st.columns(min(len(accounts), 3))

        for index, account in enumerate(accounts):

            current_balance = balance_lookup.get(
                account["account_id"],
                account["initial_balance"] or 0
            )

            with columns[index % len(columns)]:

                st.markdown(
                    f"**{account['account_name']}**"
                )

                st.metric(
                    "Current Balance",
                    format_currency(current_balance)
                )

                st.caption(
                    f"Initial Balance: "
                    f"{format_currency(account['initial_balance'] or 0)}"
                )

    else:
        st.info("You haven't created any accounts yet.")

    st.divider()

    # ---------------- CREATE ACCOUNT ----------------

    st.subheader("➕ Add New Account")

    with st.form("create_account_form"):

        account_name = st.text_input(
            "Account Name",
            placeholder="Example: Savings Account"
        )

        initial_balance = st.number_input(
            "Initial Balance (₹)",
            min_value=0.0,
            value=0.0,
            step=100.0,
            format="%.2f"
        )

        submitted = st.form_submit_button(
            "Create Account",
            use_container_width=True
        )

        if submitted:

            if not account_name.strip():
                st.warning("Please enter an account name.")

            elif len(account_name.strip()) < 2:
                st.warning("Account name must contain at least 2 characters.")

            else:

                result = api_request(
                    "POST",
                    "/accounts/",
                    json={
                        "account_name": account_name.strip(),
                        "initial_balance": initial_balance
                    }
                )

                if result is not None:
                    st.success(
                        f"Account '{result['account_name']}' "
                        "created successfully!"
                    )
                    st.rerun()

# ---------------- CATEGORIES PAGE ----------------

def show_categories():

    st.title("🏷️ Categories")
    st.caption("Organize your income and expenses.")

    categories = api_request("GET", "/categories/")

    if categories is None:
        st.error("Unable to load categories.")
        return

    # Display existing categories
    st.subheader("Your Categories")

    income_categories = [
        c for c in categories if c["type"] == "income"
    ]

    expense_categories = [
        c for c in categories if c["type"] == "expense"
    ]

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🟢 Income")

        if income_categories:
            for category in income_categories:
                st.markdown(f"- {category['name']}")
        else:
            st.info("No income categories yet.")

    with col2:
        st.markdown("### 🔴 Expenses")

        if expense_categories:
            for category in expense_categories:
                st.markdown(f"- {category['name']}")
        else:
            st.info("No expense categories yet.")

    st.divider()

    # Create category
    st.subheader("➕ Add New Category")

    with st.form("create_category_form"):

        category_name = st.text_input(
            "Category Name",
            placeholder="Example: Food"
        )

        category_type = st.selectbox(
            "Category Type",
            ["expense", "income"],
            format_func=lambda x: x.capitalize()
        )

        submitted = st.form_submit_button(
            "Create Category",
            use_container_width=True
        )

        if submitted:

            if not category_name.strip():
                st.warning("Please enter a category name.")

            elif len(category_name.strip()) < 2:
                st.warning("Category name must contain at least 2 characters.")

            else:

                result = api_request(
                    "POST",
                    "/categories/",
                    json={
                        "name": category_name.strip(),
                        "type": category_type
                    }
                )

                if result is not None:
                    st.success(
                        f"Category '{result['name']}' created successfully!"
                    )
                    st.rerun()


# ---------------- TRANSACTIONS PAGE ----------------

def show_transactions():

    st.title("💸 Transactions")
    st.caption("Record and manage your income and expenses.")

    # Display transaction success message
    if "transaction_success" in st.session_state:
        st.success(st.session_state["transaction_success"])
        del st.session_state["transaction_success"]

    # Fetch required data
    accounts = api_request("GET", "/accounts/")
    categories = api_request("GET", "/categories/")
    transactions = api_request("GET", "/transactions/")

    if accounts is None or categories is None or transactions is None:
        st.error("Unable to load transaction information.")
        return

    # ---------------- ADD TRANSACTION ----------------

    st.subheader("➕ Add New Transaction")

    transaction_type = st.radio(
        "Transaction Type",
        ["expense", "income"],
        horizontal=True,
        format_func=lambda x: x.capitalize(),
    )

    available_categories = [
        c for c in categories
        if c["type"] == transaction_type
    ]

    if not accounts:
        st.warning("Please create an account before adding transactions.")

    elif not available_categories:
        st.warning(
            f"Please create an {transaction_type} category first."
        )

    else:

        with st.form("create_transaction_form", clear_on_submit=True):

            category_options = {
                c["name"]: c["category_id"]
                for c in available_categories
            }

            account_options = {
                a["account_name"]: a["account_id"]
                for a in accounts
            }

            selected_category = st.selectbox(
                "Category",
                list(category_options.keys()),
            )

            selected_account = st.selectbox(
                "Account",
                list(account_options.keys()),
            )

            amount = st.text_input(
                "Amount (₹)",
                placeholder="Example: 1500.00",
            )

            description = st.text_input(
                "Description",
                placeholder="Example: Monthly grocery shopping",
            )

            transaction_date = st.date_input(
                "Transaction Date",
                value=date.today(),
            )

            submitted = st.form_submit_button(
                "Save Transaction",
                use_container_width=True,
            )

            if submitted:

                try:
                    transaction_amount = Decimal(amount.strip())

                    if not transaction_amount.is_finite():
                        st.error("Enter a valid amount.")
                    elif transaction_amount <= 0:
                        st.error("Amount must be greater than zero.")
                    elif transaction_amount.as_tuple().exponent < -2:
                        st.error("Amount can have at most 2 decimal places.")
                    elif transaction_amount >= Decimal("10000000000"):
                        st.error("Amount exceeds the allowed limit.")
                    else:
                        result = api_request(
                            "POST",
                            "/transactions/",
                            json={
                                "category_id": category_options[selected_category],
                                "account_id": account_options[selected_account],
                                "amount": str(transaction_amount),
                                "description": description.strip() or None,
                                "transaction_date": transaction_date.isoformat(),
                            },
                        )

                        if result is not None:
                            st.session_state["transaction_success"] = (
                                "Transaction added successfully! "
                                "Your transaction has been saved."
                            )
                            st.rerun()

                except Exception:
                    st.error("Please enter a valid amount.")

    st.divider()

    # ---------------- TRANSACTION HISTORY ----------------

    st.subheader("📋 Transaction History")

    # Prepare category and account lookups
    category_lookup = {
        c["category_id"]: c
        for c in categories
    }

    account_lookup = {
        a["account_id"]: a["account_name"]
        for a in accounts
    }

    # Filters
    filter_col1, filter_col2 = st.columns(2)

    with filter_col1:
        selected_filter = st.selectbox(
            "Filter by Type",
            ["All", "Income", "Expense"],
        )

    with filter_col2:
        selected_account_filter = st.selectbox(
            "Filter by Account",
            ["All"] + list(account_lookup.values()),
        )

    filtered_transactions = []

    for transaction in transactions:

        category = category_lookup.get(
            transaction["category_id"]
        )

        if category is None:
            continue

        if (
            selected_filter != "All"
            and category["type"] != selected_filter.lower()
        ):
            continue

        account_name = account_lookup.get(
            transaction["account_id"],
            "Unknown",
        )

        if (
            selected_account_filter != "All"
            and account_name != selected_account_filter
        ):
            continue

        filtered_transactions.append({
            "Date": transaction["transaction_date"],
            "Category": category["name"],
            "Account": account_name,
            "Description": transaction["description"] or "-",
            "Type": category["type"].capitalize(),
            "Amount (₹)": float(transaction["amount"]),
        })

    if filtered_transactions:

        df = pd.DataFrame(filtered_transactions)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

        total_income = sum(
            row["Amount (₹)"]
            for row in filtered_transactions
            if row["Type"] == "Income"
        )

        total_expenses = sum(
            row["Amount (₹)"]
            for row in filtered_transactions
            if row["Type"] == "Expense"
        )

        col1, col2 = st.columns(2)

        col1.metric("Filtered Income", format_currency(total_income))
        col2.metric("Filtered Expenses", format_currency(total_expenses))

    else:
        st.info("No transactions found for the selected filters.")

# ---------------- BUDGETS PAGE ----------------

def show_budgets():

    st.title("🎯 Monthly Budgets")
    st.caption("Plan your spending and stay within your financial limits.")

    # Display success message after page rerun
    if "budget_success" in st.session_state:
        st.success(st.session_state["budget_success"])
        del st.session_state["budget_success"]

    # Fetch categories and existing budgets
    categories = api_request("GET", "/categories/")
    budgets = api_request("GET", "/budgets/")

    if categories is None or budgets is None:
        st.error("Unable to load budget information.")
        return

    expense_categories = [
        category for category in categories
        if category["type"] == "expense"
    ]

    # ---------------- BUDGET SUMMARY ----------------

    st.subheader("Your Budgets")

    if budgets:

        total_budget = sum(
            (Decimal(str(b["amount"])) for b in budgets),
            Decimal("0.00")
        )

        total_spent = sum(
            (Decimal(str(b["spent"])) for b in budgets),
            Decimal("0.00")
        )

        total_remaining = total_budget - total_spent

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Budget",
            format_currency(total_budget)
        )

        col2.metric(
            "Total Spent",
            format_currency(total_spent)
        )

        if total_remaining < 0:
            col3.metric(
                "Overspent",
                format_currency(abs(total_remaining)),
                delta="Budget exceeded",
                delta_color="inverse"
            )
        else:
            col3.metric(
                "Remaining",
                format_currency(total_remaining)
            )

        st.divider()

        # ---------------- INDIVIDUAL BUDGETS ----------------

        st.subheader("Budget Progress")

        for budget in budgets:

            with st.container(border=True):

                st.markdown(
                    f"### {budget['category_name']}"
                )

                st.caption(
                    f"Month: {budget['budget_month']}"
                )

                col1, col2 = st.columns(2)

                col1.metric(
                    "Budget Amount",
                    format_currency(budget["amount"])
                )

                col2.metric(
                    "Amount Spent",
                    format_currency(budget["spent"])
                )

                percentage = Decimal(
                    str(budget["percentage_used"])
                )

                st.progress(
                    min(max(float(percentage) / 100, 0), 1)
                )

                st.write(
                    f"**{percentage:.2f}% used**"
                )

                remaining = Decimal(
                    str(budget["remaining"])
                )

                if budget["status"] == "exceeded":

                    st.error(
                        f"Budget exceeded! "
                        f"You have overspent by "
                        f"{format_currency(abs(remaining))}."
                    )

                elif budget["status"] == "warning":

                    st.warning(
                        f"Approaching your budget limit. "
                        f"Remaining: {format_currency(remaining)}"
                    )

                else:

                    st.success(
                        f"Within budget. "
                        f"Remaining: {format_currency(remaining)}"
                    )

    else:
        st.info(
            "No budgets created yet. "
            "Create your first monthly budget below."
        )

    st.divider()

    # ---------------- CREATE BUDGET ----------------

    st.subheader("➕ Create New Budget")

    if not expense_categories:

        st.warning(
            "Create at least one expense category "
            "before creating a budget."
        )

    else:

        category_options = {
            category["name"]: category["category_id"]
            for category in expense_categories
        }

        with st.form(
            "create_budget_form",
            clear_on_submit=True
        ):

            selected_category = st.selectbox(
                "Expense Category",
                list(category_options.keys())
            )

            amount = st.text_input(
                "Monthly Budget Amount (₹)",
                placeholder="Example: 5000.00"
            )

            budget_month = st.date_input(
                "Budget Month",
                value=date.today()
            )

            submitted = st.form_submit_button(
                "Create Budget",
                use_container_width=True
            )

            if submitted:

                try:

                    budget_amount = Decimal(amount.strip())

                    if not budget_amount.is_finite():
                        st.error("Enter a valid budget amount.")

                    elif budget_amount <= 0:
                        st.error(
                            "Budget amount must be greater than zero."
                        )

                    elif budget_amount.as_tuple().exponent < -2:
                        st.error(
                            "Budget amount can have at most "
                            "2 decimal places."
                        )

                    elif budget_amount >= Decimal("10000000000"):
                        st.error("Budget amount exceeds the allowed limit.")

                    else:

                        result = api_request(
                            "POST",
                            "/budgets/",
                            json={
                                "category_id": category_options[
                                    selected_category
                                ],
                                "amount": str(budget_amount),
                                "budget_month": budget_month.isoformat()
                            }
                        )

                        if result is not None:

                            st.session_state["budget_success"] = (
                                "Monthly budget created successfully!"
                            )

                            st.rerun()

                except Exception:
                    st.error("Please enter a valid budget amount.")



# ---------------- MAIN APPLICATION ----------------

def main():

    if not st.session_state.logged_in:
        authentication_page()
        return

    # Verify the user's authentication token.
    profile = api_request("GET", "/auth/me")

    if profile is None:
        return

    # ---------------- SIDEBAR ----------------

    st.sidebar.title("💰 Expense Manager")
    st.sidebar.write(f"Welcome, **{profile['username']}**")

    st.sidebar.divider()

    selected_page = st.sidebar.radio(
        "Navigation",
        [
            "Dashboard",
            "Accounts",
            "Categories",
            "Transactions",
            "Budgets",
        ]
    )


    st.sidebar.divider()

    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state.access_token = None
        st.session_state.logged_in = False
        st.rerun()

    # ---------------- PAGE ROUTING ----------------

    if selected_page == "Dashboard":
        show_dashboard(profile)

    elif selected_page == "Accounts":
        show_accounts()

    elif selected_page == "Categories":
        show_categories()

    elif selected_page == "Transactions":
        show_transactions()

    elif selected_page == "Budgets":
        show_budgets()



if __name__ == "__main__":
    main()
