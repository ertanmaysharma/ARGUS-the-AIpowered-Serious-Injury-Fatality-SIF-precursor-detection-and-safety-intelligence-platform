import os
from datetime import timedelta
from dotenv import load_dotenv

# Load .env from backend directory (only in local dev)
_env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
if os.path.exists(_env_path):
    load_dotenv(_env_path)


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-me-in-production")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "change-me-in-production")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=int(os.environ.get("JWT_ACCESS_EXPIRES_MINUTES", "60")))
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=int(os.environ.get("JWT_REFRESH_EXPIRES_DAYS", "30")))

    DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///argus.db")
    SQLALCHEMY_DATABASE_URI = DATABASE_URL
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER", os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "uploads"))
    REPORT_FOLDER = os.environ.get("REPORT_FOLDER", os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "reports"))
    MAX_UPLOAD_SIZE = int(os.environ.get("MAX_UPLOAD_SIZE", str(100 * 1024 * 1024)))  # 100MB

    LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "demo")
    LLM_API_KEY = os.environ.get("LLM_API_KEY", "")
    LLM_MODEL = os.environ.get("LLM_MODEL", "gpt-4")

    EMBEDDING_PROVIDER = os.environ.get("EMBEDDING_PROVIDER", "demo")
    VECTOR_DB_URL = os.environ.get("VECTOR_DB_URL", "")

    REDIS_URL = os.environ.get("REDIS_URL", "")

    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")
    FLASK_ENV = os.environ.get("FLASK_ENV", "development")

    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp", "mp4", "avi", "mov", "mkv", "webm", "pdf", "csv", "json", "txt", "log", "xml"}


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
