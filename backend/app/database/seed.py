import os

from sqlalchemy import text

from app.database.database import SessionLocal
from app.database.models import UserDB

DEFAULT_USER_ID = 1


def ensure_default_user() -> bool:
    """Ensure the default user (id=1) exists without modifying existing rows.

    Returns True if a new user record was created, False if it already existed.
    """
    db = SessionLocal()

    try:
        existing_by_id = db.query(UserDB).filter(
            UserDB.id == DEFAULT_USER_ID
        ).first()

        if existing_by_id is not None:
            return False

        default_name = os.getenv("DEFAULT_USER_NAME", "LifeOps User")
        default_email = os.getenv("DEFAULT_USER_EMAIL", "default@lifeops.local")

        existing_by_email = db.query(UserDB).filter(
            UserDB.email == default_email
        ).first()

        if existing_by_email is not None:
            raise RuntimeError(
                "Cannot seed default user with id=1 because a user with "
                "DEFAULT_USER_EMAIL already exists."
            )

        user = UserDB(
            id=DEFAULT_USER_ID,
            name=default_name,
            email=default_email,
        )

        db.add(user)
        db.flush()

        # Keep PostgreSQL's sequence aligned after inserting an explicit id.
        bind = db.get_bind()
        if bind.dialect.name == "postgresql":
            db.execute(
                text(
                    "SELECT setval("
                    "pg_get_serial_sequence('users', 'id'), "
                    "COALESCE((SELECT MAX(id) FROM users), 1), "
                    "true"
                    ")"
                )
            )

        db.commit()
        return True

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    created = ensure_default_user()
    if created:
        print("Created default user (id=1).")
    else:
        print("Default user (id=1) already exists; no changes made.")
