from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.user import User


def get_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email))


def create(db: Session, email: str, hashed_password: str) -> User:
    user = User(
        email=email,
        hashed_password=hashed_password,
        role='user',
    )
    db.add(user)
    return user


def get_by_id(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)