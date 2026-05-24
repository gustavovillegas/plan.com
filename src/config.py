"""
Configuration management.
Loads settings from environment variables.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


class Config:
    """Configuration."""

    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", "3306"))
    DB_USER = os.getenv("DB_USER", "dataeng")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "dataeng123")
    DB_NAME = os.getenv("DB_NAME", "plancom_data")

    DATA_INCOMING_DIR = Path(os.getenv("DATA_INCOMING_DIR", "data/incoming"))

    @property
    def db_connection_string(self) -> str:
        return (
            f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )
