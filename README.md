# Smart Expense & Budget Management System

![Python](https://img.shields.io/badge/Python-3.12%2B-blue)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)
![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-FF4B4B)
![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-336791)
![Tests](https://img.shields.io/badge/Tests-53%20Passed-success)
![CI](https://github.com/Chaitanya0512/smart-expense-manager/actions/workflows/tests.yml/badge.svg)

A full-stack personal finance management application built using **Python, FastAPI, Streamlit, PostgreSQL, and SQLAlchemy**.

The application helps users manage financial accounts, track income and expenses, organize transactions, and monitor monthly budgets through an interactive dashboard.

## Features

- **User Authentication:** Secure registration and login using JWT authentication.
- **Account Management:** Create and manage multiple financial accounts.
- **Category Management:** Organize income and expenses using custom categories.
- **Transaction Management:** Record, view, and track income and expense transactions.
- **Budget Management:** Set monthly budgets for expense categories and monitor spending.
- **Interactive Dashboard:** View income, expenses, net savings, account balances, and budget utilization.
- **Data Isolation:** Ensure users can access only their own financial records.
- **Input Validation:** Validate financial data and prevent invalid transactions and budgets.

## Dashboard Screenshots

### 1. Dashboard Overview
![Dashboard Overview](assets/screenshots/01-dashboard-overview.png)

### 2. Account Balances
![Account Balances](assets/screenshots/02-account-balances.png)

### 3. Monthly Financial Insights
![Monthly Financial Insights](assets/screenshots/03-monthly-financial-insights.png)

### 4. Financial Analytics
![Financial Analytics](assets/screenshots/04-financial-analytics.png)

### 5. Category-wise Expenses
![Category-wise Expenses](assets/screenshots/05-category-wise-expenses.png)

### 6. Daily Spending Trend
![Daily Spending Trend](assets/screenshots/06-daily-spending-trend.png)

### 7. Budget Insights
![Budget Insights](assets/screenshots/07-budget-insights.png)

## Architecture

The application follows a frontend-backend-database architecture.

```mermaid
flowchart TD
    A[User] --> B[Streamlit Frontend]
    B --> C[FastAPI Backend]
    C --> D[JWT Authentication]
    C --> E[SQLAlchemy ORM]
    E --> F[(PostgreSQL Database)]
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Authentication | JWT |
| Password Security | pwdlib |
| Data Visualization | Plotly |
| Containerization | Docker |
| Container Orchestration | Docker Compose |
| Automated Testing | Pytest |
| Continuous Integration | GitHub Actions |
| Version Control | Git and GitHub |

## Project Structure

```text
smart-expense-manager/
│
├── app/
│   ├── api/
│   │   └── routes/
│   ├── core/
│   ├── models/
│   ├── schemas/
│   └── main.py
│
├── frontend/
│   ├── api.py
│   ├── dashboard.py
│   └── Dockerfile
│
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_accounts_categories.py
│   └── test_transactions_budgets.py
│
├── .github/
│   └── workflows/
│       └── tests.yml
│
├── .streamlit/
├── Dockerfile
├── compose.yaml
├── .dockerignore
├── .env.example
├── requirements.txt
├── pytest.ini
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.12 or later
- PostgreSQL
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Chaitanya0512/smart-expense-manager.git

cd smart-expense-manager
```

### 2. Create a virtual environment

```bash
python3 -m venv venv

source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create your environment file:

```bash
cp .env.example .env
```

Configure the following variables:

```env
DATABASE_URL=postgresql://username:password@localhost:5432/smart_expense_db

SECRET_KEY=your_secure_secret_key

ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Generate a secure JWT secret instead of using the example value.

Ensure PostgreSQL is running and the configured database exists.

### 5. Start the FastAPI backend

```bash
uvicorn app.main:app --reload
```

Backend:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### 6. Start the Streamlit frontend

Open another terminal, activate the virtual environment, and run:

```bash
streamlit run frontend/dashboard.py
```

Frontend:

`http://localhost:8501`

## Docker Setup

The project includes Dockerfiles for the backend and frontend, along with Docker Compose configuration.

Configure `.env.docker` with the required database connection and JWT environment variables. For a PostgreSQL database running on the host, configure the database host so the API container can reach it.

Build and start the application:

```bash
docker compose up -d --build
```

Access the services:

| Service | URL |
|---|---|
| FastAPI Backend | http://localhost:8001 |
| FastAPI Swagger Docs | http://localhost:8001/docs |
| Streamlit Frontend | http://localhost:8502 |

Check running containers:

```bash
docker compose ps
```

Stop the containers:

```bash
docker compose down
```

## Automated Testing

The project includes automated tests using **Pytest**.

The test suite covers:

- User registration and authentication.
- Duplicate account and category validation.
- Invalid financial data.
- User data isolation.
- Transaction creation and retrieval.
- Budget creation and duplicate prevention.
- Budget utilization calculations.

Run the complete test suite:

```bash
python -m pytest tests/ -v
```

**Current test results: 53 passed.**

## Continuous Integration

GitHub Actions automatically executes the automated test suite when code is pushed to the `main` branch or a pull request targets it.

The CI workflow:

1. Checks out the repository.
2. Sets up Python 3.12.
3. Starts a PostgreSQL service.
4. Installs project dependencies.
5. Creates a separate test database.
6. Executes the Pytest suite.

Workflow configuration:

`.github/workflows/tests.yml`

## Environment Variables

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL database connection URL |
| `SECRET_KEY` | Secret key used for JWT authentication |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT token expiration duration |

Never commit `.env` or `.env.docker` files containing credentials or secrets.

## Project Status

- [x] Backend REST API development
- [x] PostgreSQL database integration
- [x] JWT authentication
- [x] Account and category management
- [x] Income and expense tracking
- [x] Monthly budget management
- [x] Interactive Streamlit dashboard
- [x] Docker containerization
- [x] Automated testing (51 tests passed)
- [x] GitHub Actions CI pipeline

## Author

**Chaitanya Vardhan Telukutla**

- GitHub: [Chaitanya0512](https://github.com/Chaitanya0512)
- Project Repository: [Smart Expense & Budget Management System](https://github.com/Chaitanya0512/smart-expense-manager)
