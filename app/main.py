from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from app.core.database import Base, engine, test_connection
import app.models
from app.api.routes.auth import router as auth_router
from app.api.routes.accounts import router as accounts_router
from app.api.routes.categories import router as categories_router
from app.api.routes.transactions import router as transactions_router
from app.api.routes.dashboard import router as dashboard_router
from app.api.routes import budgets


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database tables when the application starts.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Smart Expense Management API",
    description="Backend API for managing income, expenses and budgets",
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(auth_router)
app.include_router(accounts_router)
app.include_router(categories_router)
app.include_router(transactions_router)
app.include_router(dashboard_router)
app.include_router(budgets.router)


@app.get("/")
def home():
    return {
        "message": "Smart Expense Management API is running"
    }


@app.get("/health")
def health_check():
    try:
        result = test_connection()

        if result != 1:
            raise RuntimeError("Database test failed")

        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )
