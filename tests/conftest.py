
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, DATABASE_URL
from app.core.dependencies import get_db
from app.main import app

# Import every model so SQLAlchemy registers all tables and relationships.
from app.models.user import User
from app.models.account import Account
from app.models.category import Category
from app.models.transaction import Transaction
from app.models.budget import Budget


# Safety check: never run tests against the application database.
if not DATABASE_URL.endswith("/smart_expense_db"):
    raise RuntimeError(
        "Unexpected DATABASE_URL. Refusing to configure test database."
    )

TEST_DATABASE_URL = (
    DATABASE_URL.rsplit("/", 1)[0] + "/smart_expense_test"
)

test_engine = create_engine(
    TEST_DATABASE_URL,
    pool_pre_ping=True
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False
)


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    yield

    Base.metadata.drop_all(bind=test_engine)

@pytest.fixture
def db_session():
    # Clear data left by previous tests, respecting foreign keys.
    with test_engine.begin() as connection:
        connection.execute(Budget.__table__.delete())
        connection.execute(Transaction.__table__.delete())
        connection.execute(Account.__table__.delete())
        connection.execute(Category.__table__.delete())
        connection.execute(User.__table__.delete())

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()

@pytest.fixture
def client(db_session, monkeypatch):
    import app.main as main

    # Ensure application startup uses the test database.
    monkeypatch.setattr(main, "engine", test_engine)

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
