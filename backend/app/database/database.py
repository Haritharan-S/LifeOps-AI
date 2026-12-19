import os

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()


def build_database_url() -> URL:
    raw_url = os.getenv("DATABASE_URL")

    if raw_url and raw_url.strip():
        normalized = raw_url.strip()

        if normalized.startswith("postgres://"):
            normalized = "postgresql+psycopg2://" + normalized[len("postgres://"):]
        elif normalized.startswith("postgresql://"):
            normalized = "postgresql+psycopg2://" + normalized[len("postgresql://"):]

        return make_url(normalized)

    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_name = os.getenv("DB_NAME")

    if not all([db_user, db_password, db_name]):
        raise RuntimeError(
            "Database configuration is incomplete. "
            "Set DATABASE_URL or DB_USER, DB_PASSWORD, and DB_NAME."
        )

    return URL.create(
        drivername="postgresql+psycopg2",
        username=db_user,
        password=db_password,
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=db_name,
    )


DATABASE_URL = build_database_url()

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()