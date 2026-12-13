
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-this")

    DATABASE_URL = os.getenv("DATABASE_URL")

    if DATABASE_URL:
        # Support PostgreSQL URLs provided by hosting platforms
        if DATABASE_URL.startswith("postgres://"):
            DATABASE_URL = DATABASE_URL.replace(
                "postgres://",
                "postgresql://",
                1
            )

        SQLALCHEMY_DATABASE_URI = DATABASE_URL

    else:
        # Local development database
        SQLALCHEMY_DATABASE_URI = (
            "sqlite:///" +
            os.path.join(BASE_DIR, "instance", "productos.db")
        )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
