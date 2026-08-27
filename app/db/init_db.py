from sqlalchemy import text
from app.db.base import Base
from app.db.session import engine
from app.models import document  # noqa: F401


def initialize_database() -> None:
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(bind=engine)
