import os
from datetime import timedelta
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def build_database_uri() -> str:
    """Resolve the database connection URI.

    Prioritizes explicit DATABASE_URL, then MySQL environment variables
    (MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE), and falls
    back to a local SQLite database when MySQL variables are absent.
    """
    database_url = os.environ.get("DATABASE_URL", "").strip()
    if database_url:
        if database_url.startswith("mysql://"):
            return database_url.replace("mysql://", "mysql+pymysql://", 1)
        return database_url

    mysql_host = os.environ.get("MYSQL_HOST", "").strip()
    if mysql_host:
        user = quote_plus(os.environ.get("MYSQL_USER", "root"))
        password = quote_plus(os.environ.get("MYSQL_PASSWORD", ""))
        port = os.environ.get("MYSQL_PORT", "3306")
        db_name = os.environ.get("MYSQL_DATABASE", "college_events")
        return f"mysql+pymysql://{user}:{password}@{mysql_host}:{port}/{db_name}?charset=utf8mb4"

    sqlite_path = os.path.join(BASE_DIR, "college_events.db")
    return f"sqlite:///{sqlite_path}"


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-in-production")
    SQLALCHEMY_DATABASE_URI = build_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
    }
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = timedelta(hours=4)
    AUTO_SEED_DEMO_DATA = os.environ.get("AUTO_SEED_DEMO_DATA", "true").lower() == "true"


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    AUTO_SEED_DEMO_DATA = False
