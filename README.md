# Smart Expense & Budget Management System

A web-based expense and budget management application built with **FastAPI, PostgreSQL, SQLAlchemy, and Streamlit**. It helps users manage their accounts, track income and expenses, organize transactions, and monitor monthly budgets.

## Features

- **User Authentication:** Secure user registration and login using JWT authentication.
- **Account Management:** Create and manage multiple financial accounts.
- **Category Management:** Organize income and expenses using categories.
- **Transaction Management:** Record and track income and expense transactions.
- **Budget Management:** Set monthly budgets for expense categories and monitor spending.
- **Dashboard:** View financial summaries, including total income, expenses, savings, and account balances.
- **User Data Isolation:** Ensure users can access only their own financial records.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Authentication | JWT |
| Password Security | pwdlib |
| Language | Python |

## Project Structure

```text
smart-expense-manager/
├── app/
│   ├── api/
│   │   └── routes/
│   ├── core/
│   ├── models/
│   ├── schemas/
│   └── main.py
├── frontend/
│   ├── api.py
│   └── dashboard.py
├── .streamlit/
│   └── config.toml
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Chaitanya0512/smart-expense-manager.git
cd smart-expense-manager
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using the example:

```bash
cp .env.example .env
```

Configure your PostgreSQL connection and generate a secure JWT secret.

### 5. Start the FastAPI backend

```bash
uvicorn app.main:app --reload
```

Backend API: `http://127.0.0.1:8000`

Interactive API documentation: `http://127.0.0.1:8000/docs`

### 6. Start the Streamlit frontend

Open another terminal, activate the virtual environment, and run:

```bash
streamlit run frontend/dashboard.py
```

Frontend: `http://localhost:8501`

## Environment Variables

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL database connection URL |
| `SECRET_KEY` | Secret key used for JWT authentication |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT token expiration time |

## Current Project Status

- Backend API implemented.
- PostgreSQL database integration configured.
- JWT authentication implemented.
- Streamlit frontend implemented.
- Core account, category, transaction, budget, and dashboard workflows tested.
- Deployment preparation in progress.

## Author

**Chaitanya Vardhan Telukutla**

GitHub: [Chaitanya0512](https://github.com/Chaitanya0512)
