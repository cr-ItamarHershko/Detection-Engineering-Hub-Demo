"""
Initialize database tables.
Run this script to create all tables without Alembic.
Usage: python init_db.py
"""

from app.core.database import engine, Base
from app.models.models import (
    User, Engine as EngineModel, Repository, Release,
    ReleaseItem, PublishConfirmation, AuditLog,
)


def init():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Done. Tables created.")


if __name__ == "__main__":
    init()
