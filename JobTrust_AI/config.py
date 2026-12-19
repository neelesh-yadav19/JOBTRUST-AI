import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))


def _db_uri():
    if os.getenv("USE_SQLITE", "0") == "1":
        return "sqlite:///" + os.path.join(BASE_DIR, "jobtrust.db")
    return "mysql+pymysql://{u}:{p}@{h}:{port}/{n}?charset=utf8mb4".format(
        u=os.getenv("DB_USER", "root"),
        p=quote_plus(os.getenv("DB_PASSWORD", "")),
        h=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "3306"),
        n=os.getenv("DB_NAME", "jobtrust_ai"),
    )


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = _db_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("COOKIE_SECURE", "0") == "1"  # set 1 on HTTPS hosting
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 8
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB upload limit
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads", "resumes")
    REPORT_FOLDER = os.path.join(BASE_DIR, "reports")
    MODEL_PATH = os.path.join(BASE_DIR, "models", "fake_job_model.joblib")


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    SECRET_KEY = "test"
