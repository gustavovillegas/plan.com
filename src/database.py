"""
Database connection utilities.
"""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from src.config import Config

config = Config()
engine = create_engine(
    config.db_connection_string,
    echo=False,
    connect_args={
        "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
    },
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(bind=engine)


def get_db_engine():
    return engine


def get_db_session():
    return SessionLocal()


def execute_sql(query: str, params: dict = None):
    with engine.connect() as conn:
        result = conn.execute(text(query), params or {})
        conn.commit()
        return result
