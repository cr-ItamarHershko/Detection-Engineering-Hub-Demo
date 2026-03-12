"""
Test fixtures using SQLite in-memory database.
No PostgreSQL required for unit tests.
"""

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.core.database import Base, get_db
from app.main import app
from app.models.models import User, UserRole
from app.services.auth import hash_password, create_access_token


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh in-memory SQLite database for each test."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    # SQLite doesn't enforce FK by default
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


def _create_test_user(db_session, role: UserRole = UserRole.ADMIN) -> tuple[User, str]:
    """Create a test user and return (user, jwt_token)."""
    user = User(
        username=f"test_{role.value}",
        email=f"test_{role.value}@example.com",
        display_name=f"Test {role.value.title()}",
        password_hash=hash_password("testpass123"),
        role=role,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    token = create_access_token(user.id, user.username, user.role.value)
    return user, token


@pytest.fixture(scope="function")
def client(db_session):
    """FastAPI test client with DB override and admin auth."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    # Create a default admin user for backward-compatible tests
    user, token = _create_test_user(db_session, UserRole.ADMIN)

    with TestClient(app) as c:
        # Inject auth header into all requests
        c.headers["Authorization"] = f"Bearer {token}"
        yield c
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def auth_client(db_session):
    """Factory fixture: returns a function that creates an authenticated client for a given role."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    def make_client(role: UserRole) -> TestClient:
        user, token = _create_test_user(db_session, role)
        c = TestClient(app)
        c.headers["Authorization"] = f"Bearer {token}"
        return c

    yield make_client
    app.dependency_overrides.clear()
