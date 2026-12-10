import os


class Config:
    """All settings come from environment variables (set by Docker Compose)."""
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", "5432"))
    DB_NAME = os.getenv("DB_NAME", "appointments")
    DB_USER = os.getenv("DB_USER", "appuser")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    REPO_BACKEND = os.getenv("REPO_BACKEND", "postgres")  # postgres | memory
