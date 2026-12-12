
import re
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserCreate
from app.core.security import hash_password, verify_password


def generate_username(db: Session, name: str) -> str:
    """Generate a unique username from the user's name."""

    base = re.sub(r"[^a-zA-Z0-9]+", "-", name).strip("-").lower()

    if not base:
        base = "user"

    base = base[:41]

    while True:
        username = f"{base}-{uuid.uuid4().hex[:8]}"

        existing_user = db.scalar(
            select(User).where(User.username == username)
        )

        if not existing_user:
            return username


def register_user(
    db: Session,
    user_data: UserCreate,
) -> User:

    existing_user = db.scalar(
        select(User).where(User.email == user_data.email)
    )

    if existing_user:
        raise ValueError("Email already registered")

    new_user = User(
        username=generate_username(db, user_data.name),
        name=user_data.name,
        email=user_data.email,
        password_hash=hash_password(user_data.password),
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


def authenticate_user(
    db: Session,
    username: str,
    password: str,
) -> User | None:

    user = db.scalar(
        select(User).where(
            (User.username == username)
            | (User.email == username)
        )
    )

    if not user:
        return None

    if not verify_password(password, user.password_hash):
        return None

    if not user.is_active:
        return None

    return user
