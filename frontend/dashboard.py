import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from datetime import date
from decimal import Decimal, InvalidOperation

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
        ["Last 6 Months", "Last 12 Months", "All Time", "Custom Range"],
    )

    if period == "Custom Range":
        date_col1, date_col2 = st.columns(2)

        with date_col1:
            custom_start_date = st.date_input(
                "Start Date",
                value=date.today().replace(day=1),
                key="analytics_start_date"
            )

        with date_col2:
            custom_end_date = st.date_input(
                "End Date",
                value=date.today(),
                key="analytics_end_date"
            )

        if custom_start_date > custom_end_date:
            st.warning("Start date cannot be later than end date.")
            return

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

    elif period == "Custom Range":
        df = df[
            (df["Date"] >= pd.Timestamp(custom_start_date)) &
            (df["Date"] <= pd.Timestamp(custom_end_date))
        ]

    if df.empty:
        st.info("No transactions found in this period.")
        return

    # ---------------- INCOME VS EXPENSES ----------------

    st.subheader("Income vs Expenses")

    monthly_data = df.copy()

    monthly_data["Month"] = (
        monthly_data["Date"].dt.to_period("M")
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

    # Convert month labels into a readable format
    monthly_summary.index = monthly_summary.index.strftime("%b %Y")

    # ---------------- PLOTLY INCOME VS EXPENSES ----------------

    chart_data = monthly_summary[
        ["Income", "Expenses"]
    ].reset_index()

    fig = px.bar(
        chart_data,
        x="Month",
        y=["Income", "Expenses"],
        barmode="group",
        color_discrete_map={
            "Income": "#16A34A",
            "Expenses": "#DC2626",
        },
        labels={
            "Month": "Month",
            "value": "Amount (₹)",
            "variable": "Transaction Type",
        },
        title="Monthly Income vs Expenses",
        text_auto=False,
    )

    fig.update_layout(
        height=420,
        template="plotly_white",
        plot_bgcolor="#F8FAFC",
        paper_bgcolor="#F8FAFC",
        font=dict(
            family="Arial",
            color="#172554",
        ),
        xaxis=dict(
            title="Month",
            tickangle=0,
            type="category",
        ),
        yaxis=dict(
            title="Amount (₹)",
            tickformat=",.0f",
            rangemode="tozero",
        ),
        legend_title_text="",
        margin=dict(l=30, r=30, t=70, b=40),
        hovermode="x unified",
    )

    fig.update_traces(
        texttemplate="₹%{y:,.0f}",
        textposition="outside",
        cliponaxis=False,
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )

    # ---------------- MONTHLY SAVINGS TREND ----------------

    st.divider()
    st.subheader("Monthly Savings Trend")

    monthly_summary["Savings"] = (
        monthly_summary["Income"] - monthly_summary["Expenses"]
    )

    if len(monthly_summary) >= 2:
        st.line_chart(
            monthly_summary["Savings"],
            color="#2563EB",
            height=300,
        )
    elif len(monthly_summary) == 1:
        st.info(
            "You currently have transaction data for only one month. "
            "Add transactions in other months to see your savings trend."
        )
    else:
        st.info("No savings data available for this period.")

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

    # ---------------- DAILY SPENDING TREND ----------------

    st.divider()
    st.subheader("📅 Daily Spending Trend")

    daily_expenses = df[df["Type"] == "expense"].copy()

    if not daily_expenses.empty:

        daily_summary = (
            daily_expenses.groupby(
                daily_expenses["Date"].dt.date
            )["Amount"]
            .sum()
            .reset_index()
        )

        daily_summary.columns = ["Date", "Expenses"]

        daily_summary["Date"] = pd.to_datetime(
            daily_summary["Date"]
        ).dt.strftime("%d %b %Y")

        if len(daily_summary) == 1:
            daily_fig = px.bar(
                daily_summary,
                x="Date",
                y="Expenses",
                title="Daily Expenses",
                text_auto=",.2f",
                labels={
                    "Date": "Date",
                    "Expenses": "Amount (₹)",
                },
            )
            daily_fig.update_traces(
                marker_color="#2563EB",
                hovertemplate=(
                    "%{x}<br>"
                    "Expenses: ₹%{y:,.2f}"
                    "<extra></extra>"
                ),
            )
        else:
            daily_fig = px.line(
                daily_summary,
                x="Date",
                y="Expenses",
                markers=True,
                title="Daily Expenses",
                labels={
                    "Date": "Date",
                    "Expenses": "Amount (₹)",
                },
            )
            daily_fig.update_traces(
                line=dict(color="#2563EB", width=3),
                marker=dict(size=7),
                hovertemplate=(
                    "%{x}<br>"
                    "Expenses: ₹%{y:,.2f}"
                    "<extra></extra>"
                ),
            )

        daily_fig.update_layout(
            height=380,
            template="plotly_white",
            plot_bgcolor="#F8FAFC",
            paper_bgcolor="#F8FAFC",
            font=dict(
                family="Arial",
                color="#172554",
            ),
            xaxis_title="Date",
            yaxis_title="Amount (₹)",
            yaxis=dict(
                tickformat=",.0f",
                rangemode="tozero",
            ),
            hovermode="x unified",
            margin=dict(l=30, r=30, t=70, b=40),
        )

        st.plotly_chart(
            daily_fig,
            use_container_width=True,
        )

    else:
        st.info("No daily expenses available for this period.")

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
    st.caption("A snapshot of your overall financial position.")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="💰 Total Balance",
            value=format_currency(summary["total_balance"]),
            help="Combined current balance across all your accounts."
        )

    with col2:
        st.metric(
            label="📈 Total Income",
            value=format_currency(summary["total_income"]),
            help="Total income recorded for the selected dashboard period."
        )

    with col3:
        st.metric(
            label="📉 Total Expenses",
            value=format_currency(summary["total_expenses"]),
            help="Total expenses recorded for the selected dashboard period."
        )

    with col4:
        st.metric(
            label="💎 Net Savings",
            value=format_currency(summary["net_savings"]),
            help="Total income minus total expenses."
        )

    st.divider()

    # ---------------- ACCOUNT BALANCES ----------------

    st.subheader("🏦 Your Accounts")
    st.caption("Track the current balance of each account.")

    accounts = summary.get("accounts", [])

    if accounts:
        account_columns = st.columns(3)

        for index, account in enumerate(accounts):
            with account_columns[index % 3]:
                with st.container(border=True):
                    st.markdown(f"**🏦 {account['account_name']}**")

                    st.metric(
                        label="Current Balance",
                        value=format_currency(account["current_balance"]),
                    )

    else:
        st.info(
            "You haven't created any accounts yet. "
            "Your account balances will appear here."
        )

    st.divider()

    # ---------------- RECENT TRANSACTIONS ----------------

    st.subheader("📋 Recent Transactions")

    transactions = api_request("GET", "/transactions/")
    categories = api_request("GET", "/categories/")

    if transactions is None or categories is None:
        st.warning("Unable to load recent transactions.")

    elif not transactions:
        st.info("No transactions recorded yet.")

    else:
        category_lookup = {
            category["category_id"]: category
            for category in categories
        }

        account_lookup = {
            account["account_id"]: account["account_name"]
            for account in accounts
        }

        recent_rows = []

        for transaction in transactions:
            category = category_lookup.get(
                transaction["category_id"]
            )

            if category is None:
                continue

            transaction_type = category["type"].capitalize()
            amount = Decimal(str(transaction["amount"]))

            formatted_amount = format_currency(amount)

            if transaction_type == "Expense":
                formatted_amount = f"-{formatted_amount}"
            else:
                formatted_amount = f"+{formatted_amount}"

            recent_rows.append({
                "Date": transaction["transaction_date"],
                "Description": transaction["description"] or "-",
                "Category": category["name"],
                "Account": account_lookup.get(
                    transaction["account_id"],
                    "Unknown"
                ),
                "Type": transaction_type,
                "Amount": formatted_amount
            })

        recent_rows.sort(
            key=lambda row: row["Date"],
            reverse=True
        )

        if recent_rows:
            recent_df = pd.DataFrame(recent_rows[:5])

            st.dataframe(
                recent_df,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No recent transactions available.")

    st.divider()

    # ---------------- MONTHLY FINANCIAL INSIGHTS ----------------

    st.subheader("📊 Monthly Financial Insights")
    st.caption("A snapshot of your financial activity this month.")

    if transactions is None or categories is None:
        st.warning("Unable to calculate monthly insights.")

    else:
        category_lookup = {
            category["category_id"]: category
            for category in categories
        }

        current_month = date.today().month
        current_year = date.today().year

        monthly_income = Decimal("0")
        monthly_expenses = Decimal("0")
        category_expenses = {}

        for transaction in transactions:
            transaction_date = date.fromisoformat(
                str(transaction["transaction_date"])
            )

            if (
                transaction_date.month != current_month
                or transaction_date.year != current_year
            ):
                continue

            category = category_lookup.get(
                transaction["category_id"]
            )

            if category is None:
                continue

            amount = Decimal(str(transaction["amount"]))

            if category["type"] == "income":
                monthly_income += amount

            elif category["type"] == "expense":
                monthly_expenses += amount

                category_name = category["name"]
                category_expenses[category_name] = (
                    category_expenses.get(
                        category_name,
                        Decimal("0")
                    ) + amount
                )

        monthly_savings = monthly_income - monthly_expenses

        savings_rate = (
            (monthly_savings / monthly_income) * Decimal("100")
            if monthly_income > 0
            else Decimal("0")
        )

        highest_category = (
            max(category_expenses, key=category_expenses.get)
            if category_expenses
            else "No expenses yet"
        )

        insight_col1, insight_col2, insight_col3, insight_col4 = st.columns(4)

        with insight_col1:
            st.metric(
                "💰 Monthly Income",
                format_currency(monthly_income)
            )

        with insight_col2:
            st.metric(
                "💸 Monthly Expenses",
                format_currency(monthly_expenses)
            )

        with insight_col3:
            st.metric(
                "📈 Savings Rate",
                f"{savings_rate:.1f}%"
            )

        with insight_col4:
            st.metric(
                "🏷️ Top Spending Category",
                highest_category
            )

    # ---------------- RECENT SPENDING HIGHLIGHTS ----------------

    st.divider()
    st.subheader("💡 Recent Spending Highlights")
    st.caption("A closer look at your spending this month.")

    if transactions is not None and categories is not None:

        today = date.today()

        category_lookup = {
            category["category_id"]: category
            for category in categories
        }

        monthly_expenses = []
        monthly_transaction_count = 0

        for transaction in transactions:

            transaction_date = date.fromisoformat(
                str(transaction["transaction_date"])
            )

            if (
                transaction_date.month != today.month
                or transaction_date.year != today.year
            ):
                continue

            monthly_transaction_count += 1

            category = category_lookup.get(
                transaction["category_id"]
            )

            if category and category["type"] == "expense":

                monthly_expenses.append({
                    "amount": Decimal(str(transaction["amount"])),
                    "description": transaction["description"] or "Expense",
                    "category": category["name"],
                })

        total_monthly_expenses = sum(
            (item["amount"] for item in monthly_expenses),
            Decimal("0")
        )

        average_daily_spending = (
            total_monthly_expenses / Decimal(str(today.day))
        )

        highest_expense = (
            max(monthly_expenses, key=lambda item: item["amount"])
            if monthly_expenses
            else None
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "🔥 Highest Expense",
                format_currency(
                    highest_expense["amount"]
                    if highest_expense
                    else Decimal("0")
                )
            )

            if highest_expense:
                st.caption(
                    f"{highest_expense['description']} "
                    f"({highest_expense['category']})"
                )

        with col2:
            st.metric(
                "📅 Average Daily Spending",
                format_currency(average_daily_spending)
            )

        with col3:
            st.metric(
                "🧾 Transactions This Month",
                monthly_transaction_count
            )

    else:
        st.warning("Unable to calculate spending highlights.")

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

    # ---------------- BUDGET INSIGHTS ----------------

    st.divider()

    st.subheader("🎯 Budget Insights")
    st.caption("Monitor your spending against this month's budgets.")

    dashboard_budgets = api_request(
        "GET",
        "/budgets/",
        params={
            "budget_month": date.today().replace(day=1).isoformat()
        }
    )

    if dashboard_budgets is None:
        st.warning("Unable to load budget insights.")

    elif not dashboard_budgets:
        st.info(
            "No budgets created for this month yet. "
            "Visit the Budgets page to set your monthly limits."
        )

    else:
        total_budget = sum(
            (
                Decimal(str(budget["amount"]))
                for budget in dashboard_budgets
            ),
            Decimal("0.00")
        )

        total_spent = sum(
            (
                Decimal(str(budget["spent"]))
                for budget in dashboard_budgets
            ),
            Decimal("0.00")
        )

        remaining_budget = total_budget - total_spent

        # Additional budget statistics
        active_budget_count = len(dashboard_budgets)

        budget_utilization = (
            (total_spent / total_budget) * Decimal("100")
            if total_budget > 0
            else Decimal("0")
        )

        at_risk_count = sum(
            1 for budget in dashboard_budgets
            if budget["status"] in ["warning", "exceeded"]
        )

        st.markdown("**Budget Performance**")

        stat_col1, stat_col2, stat_col3 = st.columns(3)

        stat_col1.metric(
            "📁 Active Budgets",
            active_budget_count
        )

        stat_col2.metric(
            "📊 Budget Utilization",
            f"{budget_utilization:.1f}%"
        )

        stat_col3.metric(
            "⚠️ At-Risk Budgets",
            at_risk_count
        )

        st.divider()

        budget_col1, budget_col2, budget_col3 = st.columns(3)

        with budget_col1:
            st.metric(
                "💰 Total Budget",
                format_currency(total_budget)
            )

        with budget_col2:
            st.metric(
                "💸 Total Spent",
                format_currency(total_spent)
            )

        with budget_col3:
            st.metric(
                "📊 Remaining",
                format_currency(remaining_budget),
                delta=(
                    "Overspent"
                    if remaining_budget < 0
                    else None
                ),
                delta_color="inverse"
            )

        warning_budgets = [
            budget for budget in dashboard_budgets
            if budget["status"] == "warning"
        ]

        exceeded_budgets = [
            budget for budget in dashboard_budgets
            if budget["status"] == "exceeded"
        ]

        if exceeded_budgets:
            st.error(
                f"⚠️ You have exceeded "
                f"{len(exceeded_budgets)} budget(s)."
            )

        if warning_budgets:
            st.warning(
                f"⚠️ {len(warning_budgets)} budget(s) "
                f"are approaching their limits."
            )

        st.markdown("**Category Budget Progress**")

        for budget in dashboard_budgets:
            percentage = Decimal(
                str(budget["percentage_used"])
            )

            st.write(
                f"**{budget['category_name']}** — "
                f"{percentage:.1f}% used"
            )

            st.progress(
                min(max(float(percentage) / 100, 0), 1)
            )

# ---------------- ACCOUNTS PAGE ----------------

def show_accounts():

    st.title("💳 Accounts")
    st.caption("Manage your bank accounts, wallets and savings.")

    # Display success message after rerun
    if "account_success" in st.session_state:
        st.success(st.session_state["account_success"])
        del st.session_state["account_success"]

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

    # ---------------- CREATE ACCOUNT ----------------

    st.subheader("➕ Add New Account")

    form_version = st.session_state.get("account_form_version", 0)

    with st.form(f"create_account_form_{form_version}"):

        account_name = st.text_input(
            "Account Name",
            placeholder="Example: Savings Account",
            key=f"account_name_{form_version}"
        )

        initial_balance = st.text_input(
            "Initial Balance (₹)",
            value="0.0",
            placeholder="Example: 25000.00",
            key=f"initial_balance_{form_version}"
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
                try:
                    balance_value = Decimal(initial_balance.strip())

                    if not balance_value.is_finite() or balance_value < 0:
                        raise ValueError

                    if balance_value.as_tuple().exponent < -2:
                        raise ValueError

                    if balance_value > Decimal("9999999999.99"):
                        raise ValueError

                except (InvalidOperation, ValueError):
                    st.error(
                        "Enter a valid non-negative balance with "
                        "up to 2 decimal places."
                    )
                else:
                    result = api_request(
                        "POST",
                        "/accounts/",
                        json={
                            "account_name": account_name.strip(),
                            "initial_balance": str(balance_value)
                        }
                    )

                    if result is not None:
                        st.session_state["account_success"] = (
                            f"Account '{result['account_name']}' "
                            "created successfully!"
                        )
                        st.session_state["account_form_version"] = (
                            st.session_state.get("account_form_version", 0) + 1
                        )
                        st.rerun()

    # ---------------- EDIT ACCOUNT ----------------

    st.divider()
    st.subheader("✏️ Edit Account")


    if accounts:
        account_lookup = {
            account["account_id"]: account["account_name"]
            for account in accounts
        }

        selected_account_id = st.selectbox(
            "Select Account to Edit",
            options=list(account_lookup.keys()),
            format_func=lambda account_id: account_lookup[account_id],
            index=None,
            placeholder="Select an account",
            key="edit_account_select"
        )

        if selected_account_id is not None:
            selected_account = next(
                account for account in accounts
                if account["account_id"] == selected_account_id
            )

            edit_version = st.session_state.get("edit_form_version", 0)

            with st.form(
                f"edit_account_form_{selected_account_id}_{edit_version}"
            ):
                updated_name = st.text_input(
                    "Account Name",
                    value=selected_account["account_name"],
                    key=f"edit_account_name_{selected_account_id}_{edit_version}"
                )

                updated_balance = st.text_input(
                    "Initial Balance (₹)",
                    value=str(selected_account["initial_balance"]),
                    placeholder="Example: 25000.00",
                    key=f"edit_account_balance_{selected_account_id}_{edit_version}"
                )

                update_submitted = st.form_submit_button(
                    "Update Account",
                    use_container_width=True
                )

                if update_submitted:
                    if len(updated_name.strip()) < 2:
                        st.warning(
                            "Account name must contain at least 2 characters."
                        )
                    else:
                        try:
                            balance_value = Decimal(updated_balance.strip())

                            if not balance_value.is_finite() or balance_value < 0:
                                raise ValueError

                            if balance_value.as_tuple().exponent < -2:
                                raise ValueError

                            if balance_value > Decimal("9999999999.99"):
                                raise ValueError

                        except (InvalidOperation, ValueError):
                            st.error(
                                "Enter a valid non-negative balance with "
                                "up to 2 decimal places."
                            )
                        else:
                            result = api_request(
                                "PATCH",
                                f"/accounts/{selected_account_id}",
                                json={
                                    "account_name": updated_name.strip(),
                                    "initial_balance": str(balance_value)
                                }
                            )

                            if result is not None:
                                st.session_state["account_success"] = (
                                    f"Account '{result['account_name']}' "
                                    "updated successfully!"
                                )
                                st.session_state["edit_form_version"] = (
                                    st.session_state.get("edit_form_version", 0) + 1
                                )
                                st.rerun()

    else:
        st.info("Create an account before trying to edit it.")

    # ---------------- DELETE ACCOUNT ----------------

    st.divider()
    st.subheader("🗑️ Delete Account")

    if accounts:
        delete_account_id = st.selectbox(
            "Select Account to Delete",
            options=[account["account_id"] for account in accounts],
            format_func=lambda account_id: next(
                account["account_name"]
                for account in accounts
                if account["account_id"] == account_id
            ),
            index=None,
            placeholder="Select an account",
            key="delete_account_select"
        )

        if delete_account_id is not None:
            delete_version = st.session_state.get("delete_version", 0)

            confirm_delete = st.checkbox(
                "I confirm that I want to delete this account.",
                key=f"confirm_delete_account_{delete_version}"
            )

        if delete_account_id is not None and st.button(
            "Delete Account",
            type="primary"
        ):
            if not confirm_delete:
                st.warning("Please confirm before deleting the account.")
            else:
                result = api_request(
                    "DELETE",
                    f"/accounts/{delete_account_id}"
                )

                if result is not None:
                    st.session_state["account_success"] = (
                        "Account deleted successfully!"
                    )
                    st.session_state["delete_version"] = (
                        st.session_state.get("delete_version", 0) + 1
                    )
                    st.rerun()
    else:
        st.info("No accounts available to delete.")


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
    filter_col3, filter_col4 = st.columns(2)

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

    with filter_col3:
        start_date = st.date_input(
            "From Date",
            value=date.today().replace(day=1),
            key="transaction_start_date"
        )

    with filter_col4:
        end_date = st.date_input(
            "To Date",
            value=date.today(),
            key="transaction_end_date"
        )

    search_query = st.text_input(
        "Search Transactions",
        placeholder="Search description or category...",
    )

    filtered_transactions = []

    if start_date > end_date:
        st.warning("Start date cannot be later than end date.")
        return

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

        search_text = search_query.strip().lower()

        description = transaction["description"] or ""

        if search_text and (
            search_text not in description.lower()
            and search_text not in category["name"].lower()
        ):
            continue

        # Apply date filter before adding the transaction
        transaction_date = date.fromisoformat(
            transaction["transaction_date"]
        )

        if transaction_date < start_date or transaction_date > end_date:
            continue

        filtered_transactions.append({
            "transaction_id": transaction["transaction_id"],
            "category_id": transaction["category_id"],
            "account_id": transaction["account_id"],
            "original_amount": str(transaction["amount"]),
            "Date": transaction["transaction_date"],
            "Category": category["name"],
            "Account": account_name,
            "Description": transaction["description"] or "-",
            "Type": category["type"].capitalize(),
            "Amount (₹)": Decimal(str(transaction["amount"])),
        })

    if filtered_transactions:

        export_df = pd.DataFrame(filtered_transactions).drop(
            columns=[
                "transaction_id",
                "category_id",
                "account_id",
                "original_amount"
            ]
        )

        csv_data = export_df.to_csv(index=False).encode("utf-8-sig")

        st.download_button(
            label="📥 Download Transactions as CSV",
            data=csv_data,
            file_name=f"transactions_{date.today().isoformat()}.csv",
            mime="text/csv",
            use_container_width=True
        )

        df = pd.DataFrame(filtered_transactions).drop(
            columns=["transaction_id", "category_id", "account_id", "original_amount"]
        )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

        total_income = sum(
            (
                row["Amount (₹)"]
                for row in filtered_transactions
                if row["Type"] == "Income"
            ),
            Decimal("0.00")
        )

        total_expenses = sum(
            (
                row["Amount (₹)"]
                for row in filtered_transactions
                if row["Type"] == "Expense"
            ),
            Decimal("0.00")
        )

        col1, col2 = st.columns(2)

        col1.metric("Filtered Income", format_currency(total_income))
        col2.metric("Filtered Expenses", format_currency(total_expenses))
        st.divider()
        st.subheader("✏️ Edit Transaction")

        transaction_options = {
            (
                f"#{row['transaction_id']} | "
                f"{row['Date']} | "
                f"{row['Category']} | "
                f"₹{row['Amount (₹)']:,.2f}"
            ): row
            for row in filtered_transactions
        }

        selected_transaction_label = st.selectbox(
            "Select a transaction to edit",
            list(transaction_options.keys()),
            key="edit_transaction_select"
        )

        selected_transaction = transaction_options[
            selected_transaction_label
        ]

        with st.form("edit_transaction_form"):
            edit_col1, edit_col2 = st.columns(2)

            with edit_col1:
                edit_amount = st.text_input(
                    "Amount (₹)",
                    value=selected_transaction["original_amount"],
                    key=f"edit_amount_{selected_transaction['transaction_id']}"
                )

                edit_account = st.selectbox(
                    "Account",
                    list(account_lookup.keys()),
                    index=list(account_lookup.keys()).index(selected_transaction["account_id"]),
                    format_func=lambda account_id: account_lookup[account_id],
                    key=f"edit_account_{selected_transaction['transaction_id']}"
                )

            with edit_col2:
                edit_date = st.date_input(
                    "Transaction Date",
                    value=date.fromisoformat(selected_transaction["Date"]),
                    key=f"edit_date_{selected_transaction['transaction_id']}"
                )

                edit_description = st.text_input(
                    "Description",
                    value=selected_transaction["Description"]
                    if selected_transaction["Description"] != "-"
                    else "",
                    key=f"edit_description_{selected_transaction['transaction_id']}"
                )

            edit_category_options = {
                category["name"]: category["category_id"]
                for category in categories
                if category["type"].capitalize()
                == selected_transaction["Type"]
            }

            current_category_name = selected_transaction["Category"]

            edit_category = st.selectbox(
                "Category",
                list(edit_category_options.keys()),
                index=list(edit_category_options.keys()).index(current_category_name),
                key=f"edit_category_{selected_transaction['transaction_id']}"
            )

            update_transaction = st.form_submit_button(
                "Update Transaction",
                use_container_width=True
            )

            if update_transaction:
                try:
                    new_amount = Decimal(edit_amount.strip())

                    if not new_amount.is_finite() or new_amount <= 0:
                        st.error("Enter a valid amount greater than zero.")

                    elif new_amount.as_tuple().exponent < -2:
                        st.error("Maximum 2 decimal places are allowed.")

                    elif new_amount >= Decimal("10000000000"):
                        st.error("Amount exceeds the allowed limit.")

                    else:
                        result = api_request(
                            "PATCH",
                            f"/transactions/{selected_transaction['transaction_id']}",
                            json={
                                "amount": str(new_amount),
                                "account_id": edit_account,
                                "category_id": edit_category_options[edit_category],
                                "description": edit_description.strip() or None,
                                "transaction_date": edit_date.isoformat()
                            }
                        )

                        if result is not None:
                            st.session_state["transaction_success"] = (
                                "Transaction updated successfully!"
                            )
                            st.rerun()

                except Exception:
                    st.error("Please enter a valid transaction amount.")
        st.divider()

        with st.popover("🗑️ Delete Selected Transaction"):
            st.warning(
                f"Are you sure you want to delete transaction "
                f"#{selected_transaction['transaction_id']}?"
            )

            if st.button(
                "Confirm Delete",
                key=f"delete_transaction_{selected_transaction['transaction_id']}",
                type="primary",
                use_container_width=True
            ):
                result = api_request(
                    "DELETE",
                    f"/transactions/{selected_transaction['transaction_id']}"
                )

                if result is not None:
                    st.session_state["transaction_success"] = (
                        "Transaction deleted successfully!"
                    )
                    st.rerun()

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

    # Fetch categories
    categories = api_request("GET", "/categories/")

    # Select the month to display
    selected_month = st.date_input(
        "Filter budgets by month",
        value=date.today().replace(day=1),
        key="budget_filter_month"
    )

    # Fetch budgets for the selected month
    budgets = api_request(
        "GET",
        "/budgets/",
        params={
            "budget_month": selected_month.replace(day=1).isoformat()
        }
    )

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

                # ---------------- EDIT BUDGET ----------------

                with st.expander("✏️ Edit Budget"):

                    with st.form(f"edit_budget_{budget['budget_id']}"):

                        updated_amount = st.text_input(
                            "New Monthly Budget Amount (₹)",
                            value=str(budget["amount"])
                        )

                        update_submitted = st.form_submit_button(
                            "Update Budget",
                            use_container_width=True
                        )

                        if update_submitted:

                            try:
                                new_amount = Decimal(updated_amount.strip())

                                if not new_amount.is_finite() or new_amount <= 0:
                                    st.error("Enter a valid amount greater than zero.")

                                elif new_amount.as_tuple().exponent < -2:
                                    st.error("Maximum 2 decimal places are allowed.")

                                elif new_amount >= Decimal("10000000000"):
                                    st.error("Budget amount exceeds the allowed limit.")

                                else:
                                    result = api_request(
                                        "PATCH",
                                        f"/budgets/{budget['budget_id']}",
                                        json={
                                            "amount": str(new_amount)
                                        }
                                    )

                                    if result is not None:
                                        st.session_state["budget_success"] = (
                                            "Budget updated successfully!"
                                        )
                                        st.rerun()

                            except Exception:
                                st.error("Please enter a valid budget amount.")

                # ---------------- DELETE BUDGET ----------------

                with st.popover("🗑️ Delete Budget"):

                    st.warning(
                        f"Are you sure you want to delete the "
                        f"{budget['category_name']} budget?"
                    )

                    if st.button(
                        "Confirm Delete",
                        key=f"delete_budget_{budget['budget_id']}",
                        type="primary"
                    ):

                        result = api_request(
                            "DELETE",
                            f"/budgets/{budget['budget_id']}"
                        )

                        if result is not None:
                            st.session_state["budget_success"] = (
                                "Budget deleted successfully!"
                            )
                            st.rerun()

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
